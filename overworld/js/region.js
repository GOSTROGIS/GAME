// Generic region viewer: real GIS skeleton in Three.js, ?r=<slug>.
// Data: data/regions/<slug>-skeleton.json (OSM, ODbL) +
// data/regions/<slug>-heightmap.json (terrarium DEM) +
// data/regions/<slug>.json manifest. Local metres -> three (x, h, -y).
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import earcut from 'earcut';
import { territoryField, skinFor, noiseTexture } from './skins.js?v=14';

const slug = new URLSearchParams(location.search).get('r') || 'gloamharbor';
const [skel, hm, manifest] = await Promise.all([
  fetch(`data/regions/${slug}-skeleton.json?v=1`).then(r => r.json()),
  fetch(`data/regions/${slug}-heightmap.json?v=1`).then(r => r.json()),
  fetch(`data/regions/${slug}.json?v=1`).then(r => r.json()).catch(() => null),
]);
document.title = `${skel.title} · The Hollow March Overworld`;
document.getElementById('region-title').textContent = skel.title;
document.getElementById('manifest-link').href = `data/regions/${slug}.json`;

const [S, W, N, E] = skel.bbox, lat0 = skel.origin.lat, lon0 = skel.origin.lon;
const kx = 111320 * Math.cos(lat0 * Math.PI / 180), ky = 110540;
const xMin = (W - lon0) * kx, xMax = (E - lon0) * kx;
const yMin = (S - lat0) * ky, yMax = (N - lat0) * ky;
const G = hm.grid;
const raw = Uint8Array.from(atob(hm.data), c => c.charCodeAt(0));
const grid = new Int16Array(raw.buffer);
function heightAt(x, y) {
  const col = Math.min(G - 1, Math.max(0, (x - xMin) / (xMax - xMin) * (G - 1)));
  const row = Math.min(G - 1, Math.max(0, (yMax - y) / (yMax - yMin) * (G - 1)));
  const c0 = Math.floor(col), r0 = Math.floor(row);
  const c1 = Math.min(G - 1, c0 + 1), r1 = Math.min(G - 1, r0 + 1);
  const fx = col - c0, fy = row - r0;
  const a = grid[r0 * G + c0], b = grid[r0 * G + c1], c = grid[r1 * G + c0], d = grid[r1 * G + c1];
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
}

const territory = territoryField(skel.settlements);
const grain = noiseTexture();
const box = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(box.clientWidth, box.clientHeight);
box.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x10181d);
scene.fog = new THREE.Fog(0x10181d, 22000, 75000);
const camera = new THREE.PerspectiveCamera(55, box.clientWidth / box.clientHeight, 10, 120000);
const spanX = xMax - xMin, spanY = yMax - yMin, span = Math.max(spanX, spanY);
camera.position.set((xMin + xMax) / 2 - span * 0.42, span * 0.30, -(yMin + yMax) / 2 + span * 0.62);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set((xMin + xMax) / 2, 100, -(yMin + yMax) / 2);
controls.maxPolarAngle = Math.PI * 0.49;
scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x2c2418, 1.15));
const sun = new THREE.DirectionalLight(0xffe3b3, 2.2);
sun.position.set(-12000, 18000, 6000);
scene.add(sun);

// --- terrain ---
{
  const step = 2, n = Math.floor((G - 1) / step) + 1;
  const pos = [], col = [], idx = [], uv = [], tint = new THREE.Color();
  const cLow = new THREE.Color(0x39543a), cForest = new THREE.Color(0x24402c),
        cRock = new THREE.Color(0x6b6259), cSnow = new THREE.Color(0xe8e4da),
        cShore = new THREE.Color(0x8a7a5c), tmp = new THREE.Color();
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
    const x = xMin + (xMax - xMin) * c / (n - 1);
    const y = yMax - (yMax - yMin) * r / (n - 1);
    const h = heightAt(x, y);
    pos.push(x, Math.max(h, -8), -y);
    if (h < 2) tmp.copy(cShore);
    else if (h < 350) tmp.copy(cLow).lerp(cForest, h / 350);
    else if (h < 1400) tmp.copy(cForest).lerp(cRock, (h - 350) / 1050);
    else tmp.copy(cRock).lerp(cSnow, Math.min(1, (h - 1400) / 700));
    // faction area skin: ground tint blended across territory edges,
    // strongest in the lowlands where the faction actually lives
    territory.groundAt(x, y, tint);
    const skinW = h < 2 ? 0.35 : Math.max(0, 0.88 - Math.max(0, h - 300) / 900);
    tmp.lerp(tint, skinW);
    col.push(tmp.r, tmp.g, tmp.b);
    uv.push(x / 420, y / 420);
  }
  for (let r = 0; r < n - 1; r++) for (let c = 0; c < n - 1; c++) {
    const a = r * n + c, b = a + 1, d = a + n, e = d + 1;
    idx.push(a, d, b, b, d, e);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  scene.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide })));
  const water = new THREE.Mesh(new THREE.PlaneGeometry(xMax - xMin, yMax - yMin),
    new THREE.MeshLambertMaterial({ color: 0x14333d, transparent: true, opacity: 0.92 }));
  water.rotation.x = -Math.PI / 2; water.position.y = 0.6;
  water.position.x = (xMin + xMax) / 2; water.position.z = -(yMin + yMax) / 2;
  scene.add(water);
}

// --- buildings: extruded massing, merged ---
{
  const pos = [], col = [], idx = [], uv = []; let vi = 0;
  const paletteCache = new Map();
  const paletteFor = skin => { if (!paletteCache.has(skin)) paletteCache.set(skin, skin.roof.map(h => new THREE.Color(h))); return paletteCache.get(skin); };
  skel.buildings.forEach((b, bi) => {
    const pts = b.p; if (pts.length < 3) return;
    const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length;
    const cy = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    const base = Math.max(heightAt(cx, cy), 0.5), top = base + Math.max(b.h * 3.2, 48);
    const pal = paletteFor(territory.dominantAt(cx, cy));
    const c = pal[bi % pal.length];
    const flat = []; pts.forEach(p => flat.push(p[0], p[1]));
    const tris = earcut(flat);
    const roofStart = vi;
    pts.forEach(p => { pos.push(p[0], top, -p[1]); col.push(c.r * 0.72, c.g * 0.72, c.b * 0.72); uv.push(p[0] / 55, p[1] / 55); });
    vi += pts.length;
    for (let t = 0; t < tris.length; t += 3) idx.push(roofStart + tris[t], roofStart + tris[t + 2], roofStart + tris[t + 1]);
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i], q = pts[(i + 1) % pts.length];
      const gb = Math.max(heightAt(p[0], p[1]), 0.5) - 1;
      pos.push(p[0], gb, -p[1], q[0], gb, -q[1], q[0], top, -q[1], p[0], top, -p[1]);
      for (let k = 0; k < 4; k++) col.push(c.r, c.g, c.b);
      uv.push(p[0] / 55, gb / 55, q[0] / 55, gb / 55, q[0] / 55, top / 55, p[0] / 55, top / 55);
      idx.push(vi, vi + 1, vi + 2, vi, vi + 2, vi + 3); vi += 4;
    }
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  scene.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide })));
}

// --- roads + water lines, draped ---
function lines(list, color, lift, filter) {
  const pos = [];
  for (const item of list) {
    const pts = item.p || item;
    if (filter && !filter(item)) continue;
    for (let i = 0; i + 1 < pts.length; i++) {
      for (const p of [pts[i], pts[i + 1]])
        pos.push(p[0], Math.max(heightAt(p[0], p[1]), 0.8) + lift, -p[1]);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  scene.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color })));
}
lines(skel.roads, 0xd8c9a3, 2.5, r => ['motorway','trunk','primary','secondary'].includes(r.c));
lines(skel.roads, 0x8f8574, 2, r => !['motorway','trunk','primary','secondary'].includes(r.c));
lines(skel.waterLines, 0x3d7ea6, 1.5);
lines(skel.coastline, 0xd8c9a3, 1.5);

// --- instanced trees inside real forest polygons ---
{
  let seed = 1234567;
  const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const inPoly = (x, y, poly) => {
    let inside = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i], [xj, yj] = poly[j];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  };
  const spots = [];
  const polys = skel.forest.map(p => {
    const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
    return { p, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
  }).filter(o => o.p.length > 3);
  for (let attempt = 0; polys.length && attempt < 90000 && spots.length < 16000; attempt++) {
    const o = polys[Math.floor(rnd() * polys.length)];
    const x = o.x0 + rnd() * (o.x1 - o.x0), y = o.y0 + rnd() * (o.y1 - o.y0);
    const h = heightAt(x, y);
    if (h < 3 || h > 1350) continue;
    const slope = Math.abs(heightAt(x + 40, y) - h) + Math.abs(heightAt(x, y + 40) - h);
    if (slope > 55) continue;
    if (inPoly(x, y, o.p)) spots.push([x, h, y]);
  }
  const cone = new THREE.ConeGeometry(9, 34, 5);
  cone.translate(0, 17, 0);
  const trees = new THREE.InstancedMesh(cone,
    new THREE.MeshLambertMaterial({ color: 0xffffff }), spots.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3();
  spots.forEach(([x, h, y], i) => {
    const sc = 0.7 + rnd() * 0.9;
    m.compose(new THREE.Vector3(x, h - 1, -y), q, s.set(sc, sc, sc));
    trees.setMatrixAt(i, m);
    trees.setColorAt(i, territory.treeAt(x, y, new THREE.Color()));
  });
  if (trees.instanceColor) trees.instanceColor.needsUpdate = true;
  scene.add(trees);
  document.getElementById('notes').textContent =
    `${spots.length.toLocaleString()} instanced trees scattered inside ${skel.counts.forestPolygons} real forest polygons (slope/elevation masked). ` +
    `Skeleton: ${skel.counts.buildings.toLocaleString()} buildings, ${skel.counts.roads.toLocaleString()} roads, ` +
    `${skel.counts.waterLines.toLocaleString()} waterways, heightmap ${hm.min}…${hm.max} m.`;
}

// --- settlement markers + fly-to ---
const labels = [];
const label = s => s.inworld ? `${s.inworld} · ${s.name}` : s.name;
for (const s of skel.settlements) {
  const h = Math.max(heightAt(s.x, s.y), 2);
  const marker = new THREE.Mesh(new THREE.SphereGeometry(55, 12, 12),
    new THREE.MeshBasicMaterial({ color: skinFor(s).accent }));
  marker.position.set(s.x, h + 160, -s.y);
  scene.add(marker);
  const el = document.createElement('div');
  el.className = 'label'; el.style.borderColor = '#' + skinFor(s).accent.toString(16).padStart(6, '0'); el.textContent = label(s);
  box.appendChild(el);
  labels.push({ el, pos: marker.position.clone() });
  const btn = document.createElement('button');
  btn.textContent = label(s);
  btn.onclick = () => {
    camera.position.set(s.x - 2600, h + 1500, -s.y + 3400);
    controls.target.set(s.x, h, -s.y);
  };
  document.getElementById('fly').appendChild(btn);
}
document.getElementById('stats').innerHTML =
  `<strong>${skel.title}</strong> — real GIS skeleton, original world.<br>` +
  `${skel.counts.buildings.toLocaleString()} buildings · ${skel.counts.roads.toLocaleString()} roads · ` +
  `${skel.counts.forestPolygons} forest polygons`;

addEventListener('resize', () => {
  camera.aspect = box.clientWidth / box.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(box.clientWidth, box.clientHeight);
});
renderer.setAnimationLoop(() => {
  controls.update();
  for (const { el, pos } of labels) {
    const v = pos.clone().project(camera);
    el.style.display = v.z < 1 ? 'block' : 'none';
    el.style.left = (v.x * 0.5 + 0.5) * box.clientWidth + 'px';
    el.style.top = (-v.y * 0.5 + 0.5) * box.clientHeight + 'px';
  }
  renderer.render(scene, camera);
});
