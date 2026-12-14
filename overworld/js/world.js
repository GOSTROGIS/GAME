// Unified world map: every baked region in ONE scene, one shared metre
// frame anchored at Hearthmere (Squamish). Regions sit at their real
// relative geography; faction territory weights are computed globally
// across all settlements, so skins blend seamlessly across region seams.
// Terrain edges skirt down to the base plane so patches merge into the
// world instead of floating as cut-outs. New regions: add one entry to
// REGIONS and they stitch in.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import earcut from 'earcut';
import { territoryField, skinFor, noiseTexture } from './skins.js?v=14';

const WORLD_ORIGIN = { lat: 49.6980743, lon: -123.155861 }; // Hearthmere
// Stability: overview loads only the 18 KB index + base landmass.
// Region detail (78 MB of skeletons total) streams in on approach
// and is disposed when left behind. Never load the whole world at once.
const kxW = 111320 * Math.cos(WORLD_ORIGIN.lat * Math.PI / 180), kyW = 110540;
const worldXY = (lat, lon) => [(lon - WORLD_ORIGIN.lon) * kxW, (lat - WORLD_ORIGIN.lat) * kyW];
const index = await fetch('data/index.json?v=1').then(x => x.json());
const loaded = index.map(r => {
  const [ox, oy] = worldXY(r.origin.lat, r.origin.lon);
  return { ...r, ox, oy, group: null, loading: false };
});
const settlements = [];
for (const r of loaded) r.settlements.forEach((s, i) =>
  settlements.push({ ...s, x: s.x + r.ox, y: s.y + r.oy, primary: i === 0, slug: r.slug }));
const territory = territoryField(settlements);
const grain = noiseTexture();

const box = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.setSize(box.clientWidth, box.clientHeight);
box.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x10181d);
scene.fog = new THREE.Fog(0x10181d, 90000, 520000); // rescaled per-frame below
const camera = new THREE.PerspectiveCamera(55, box.clientWidth / box.clientHeight, 20, 9000000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.maxPolarAngle = Math.PI * 0.49;
scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x2c2418, 1.15));
const sun = new THREE.DirectionalLight(0xffe3b3, 2.2);
sun.position.set(-60000, 90000, 30000);
scene.add(sun);

// base terrain: one continuous real landmass under every region patch,
// territory-blended, so regions merge seamlessly instead of floating in void
{
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(6000000, 6000000),
    new THREE.MeshLambertMaterial({ color: 0x14333d }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -25;
  scene.add(sea);
  try {
    const hm = await fetch('data/base-heightmap.json?v=1').then(x => x.json());
    const [S, W, N, E] = hm.bbox, G = hm.grid;
    const raw = Uint8Array.from(atob(hm.data), c => c.charCodeAt(0));
    const grid = new Int16Array(raw.buffer);
    const pos = [], col = [], idx = [], uv = [], tint = new THREE.Color(), tmp = new THREE.Color();
    const cLow = new THREE.Color(0x39543a), cForest = new THREE.Color(0x24402c),
          cRock = new THREE.Color(0x6b6259), cSnow = new THREE.Color(0xe8e4da),
          cShore = new THREE.Color(0x8a7a5c), cSea = new THREE.Color(0x1d4a5a);
    const patchRects = loaded.map(r => r.bbox);
    for (let r = 0; r < G; r++) for (let c = 0; c < G; c++) {
      const lat = N - (N - S) * r / (G - 1), lon = W + (E - W) * c / (G - 1);
      const [x, y] = worldXY(lat, lon);
      let h = grid[r * G + c];
      // coarse base must never bury a detailed patch (mountain towns)
      if (patchRects.some(([ps, pw, pn, pe]) => lat >= ps && lat <= pn && lon >= pw && lon <= pe)) h -= 220;
      pos.push(x, h < 2 ? -500 : h - 3, -y); // sea cells under sea plane; land just under patches
      if (h < 0.5) tmp.copy(cSea);
      else if (h < 2) tmp.copy(cShore).lerp(cLow, (h - 0.5) / 1.5);
      else if (h < 350) tmp.copy(cLow).lerp(cForest, h / 350);
      else if (h < 1400) tmp.copy(cForest).lerp(cRock, (h - 350) / 1050);
      else tmp.copy(cRock).lerp(cSnow, Math.min(1, (h - 1400) / 700));
      territory.groundAt(x, y, tint);
      const skinW = h < 2 ? 0 : Math.max(0, 0.88 - Math.max(0, h - 300) / 900);
      tmp.lerp(tint, skinW);
      col.push(tmp.r, tmp.g, tmp.b);
      uv.push(c / 6, r / 6);
    }
    for (let r = 0; r < G - 1; r++) for (let c = 0; c < G - 1; c++) {
      const a = r * G + c, b = a + 1, d = a + G, e = d + 1;
      idx.push(a, d, b, b, d, e);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx); geo.computeVertexNormals();
    { // flat sea normals: no row banding on water
      const nrm = geo.attributes.normal;
      for (let r = 0; r < G; r++) for (let c = 0; c < G; c++)
        if (grid[r * G + c] < 2) nrm.setXYZ(r * G + c, 0, 1, 0);
    }
    scene.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })));
  } catch { /* base not baked yet */ }
}

let totalTrees = 0;
const totalBuildings = loaded.reduce((a, r) => a + r.counts.buildings, 0);
const lodGroups = []; // {mesh, cx, cy, range}
const bounds = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9 };

async function buildRegion(r) {
  if (r.group || r.loading) return;
  r.loading = true;
  let skel, hm;
  try {
    [skel, hm] = await Promise.all([
      fetch(r.skeleton + '?v=1').then(x => x.json()),
      fetch(r.heightmap + '?v=1').then(x => x.json())]);
  } catch (e) { r.loading = false; document.getElementById('hud').textContent = 'stream failed: ' + e.message; return; }
  const { ox, oy } = r;
  const group = new THREE.Group(); r.group = group; scene.add(group);
  try {
  const [S, W, N, E] = skel.bbox, lat0 = skel.origin.lat, lon0 = skel.origin.lon;
  const kx = 111320 * Math.cos(lat0 * Math.PI / 180), ky = 110540;
  const xMin = (W - lon0) * kx + ox, xMax = (E - lon0) * kx + ox;
  const yMin = (S - lat0) * ky + oy, yMax = (N - lat0) * ky + oy;
  const G = hm.grid;
  const raw = Uint8Array.from(atob(hm.data), c => c.charCodeAt(0));
  const grid = new Int16Array(raw.buffer);
  const heightAt = (x, y) => { // world coords
    const col = Math.min(G - 1, Math.max(0, (x - xMin) / (xMax - xMin) * (G - 1)));
    const row = Math.min(G - 1, Math.max(0, (yMax - y) / (yMax - yMin) * (G - 1)));
    const c0 = Math.floor(col), r0 = Math.floor(row);
    const c1 = Math.min(G - 1, c0 + 1), r1 = Math.min(G - 1, r0 + 1);
    const fx = col - c0, fy = row - r0;
    const a = grid[r0 * G + c0], b = grid[r0 * G + c1], c = grid[r1 * G + c0], d = grid[r1 * G + c1];
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
  };

  // terrain with skirted, fading edges
  {
    const step = 2, n = Math.floor((G - 1) / step) + 1;
    const pos = [], col = [], idx = [], uv = [], tint = new THREE.Color(), tmp = new THREE.Color();
    const cLow = new THREE.Color(0x39543a), cForest = new THREE.Color(0x24402c),
          cRock = new THREE.Color(0x6b6259), cSnow = new THREE.Color(0xe8e4da),
          cShore = new THREE.Color(0x8a7a5c), cBase = new THREE.Color(0x1a2c30);
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
      const x = xMin + (xMax - xMin) * c / (n - 1);
      const y = yMax - (yMax - yMin) * r / (n - 1);
      let h = heightAt(x, y);
      // edge fade: last 6% of the patch sinks to the base plane
      const ex = Math.min(c, n - 1 - c) / n, ey = Math.min(r, n - 1 - r) / n;
      const wob = Math.sin(x * 0.00035 + Math.sin(y * 0.00027) * 2.1) *
                  Math.cos(y * 0.00031 + Math.sin(x * 0.00023) * 1.7);
      const edge = Math.min(1, Math.max(0, (Math.min(ex, ey) + wob * 0.06) / 0.24));
      const fade = edge * edge * (3 - 2 * edge);
      h = 0.2 + (Math.max(h, -8) - 0.2) * fade;
      pos.push(x, h, -y);
      if (h < 0.5) tmp.copy(cBase).lerp(new THREE.Color(0x1d4a5a), 0.6);
      else if (h < 2) tmp.copy(cShore).lerp(cLow, (h - 0.5) / 1.5);
      else if (h < 350) tmp.copy(cLow).lerp(cForest, h / 350);
      else if (h < 1400) tmp.copy(cForest).lerp(cRock, (h - 350) / 1050);
      else tmp.copy(cRock).lerp(cSnow, Math.min(1, (h - 1400) / 700));
      territory.groundAt(x, y, tint);
      const skinW = h < 0.5 ? 0.08 : h < 2 ? 0.85 : Math.max(0, 0.88 - Math.max(0, h - 300) / 900);
      tmp.lerp(tint, skinW * Math.max(fade, 0.35));
      col.push(tmp.r, tmp.g, tmp.b);
      uv.push((x - xMin) / 420, (y - yMin) / 420);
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
    group.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide })));
  }

  // buildings, skin palette by global territory
  {
    const pos = [], col = [], idx = [], uv = []; let vi = 0;
    const cache = new Map();
    const palFor = skin => { if (!cache.has(skin)) cache.set(skin, skin.roof.map(h => new THREE.Color(h))); return cache.get(skin); };
    skel.buildings.forEach((b, bi) => {
      const pts = b.p; if (pts.length < 3) return;
      const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length + ox;
      const cy = pts.reduce((s, p) => s + p[1], 0) / pts.length + oy;
      if (cx < xMin + (xMax - xMin) * 0.13 || cx > xMax - (xMax - xMin) * 0.13 ||
          cy < yMin + (yMax - yMin) * 0.13 || cy > yMax - (yMax - yMin) * 0.13) return;
      const base = Math.max(heightAt(cx, cy), 0.5), top = base + Math.max(b.h * 3.2, 48);
      const pal = palFor(territory.dominantAt(cx, cy));
      const c = pal[bi % pal.length];
      const bw = Math.max(...pts.map(p => p[0])) - Math.min(...pts.map(p => p[0]));
      const bs = bw < 30 ? 2.4 : 1; // rural massing legibility
      const sp = pts.map(p => [cx - ox + (p[0] - (cx - ox)) * bs, cy - oy + (p[1] - (cy - oy)) * bs]);
      const flat = []; sp.forEach(p => flat.push(p[0], p[1]));
      const tris = earcut(flat);
      const roofStart = vi;
      sp.forEach(p => { pos.push(p[0] + ox, top, -(p[1] + oy)); col.push(c.r * 0.72, c.g * 0.72, c.b * 0.72); uv.push(p[0] / 55, p[1] / 55); });
      vi += sp.length;
      for (let t = 0; t < tris.length; t += 3) idx.push(roofStart + tris[t], roofStart + tris[t + 2], roofStart + tris[t + 1]);
      for (let i = 0; i < sp.length; i++) {
        const p = sp[i], q = sp[(i + 1) % sp.length];
        const gb = Math.max(heightAt(p[0] + ox, p[1] + oy), 0.5) - 1;
        pos.push(p[0] + ox, gb, -(p[1] + oy), q[0] + ox, gb, -(q[1] + oy),
                 q[0] + ox, top, -(q[1] + oy), p[0] + ox, top, -(p[1] + oy));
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
    const bMesh = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true, map: grain, side: THREE.DoubleSide }));
    bMesh.frustumCulled = false;
    group.add(bMesh);
    lodGroups.push({ slug: r.slug, mesh: bMesh, cx: (xMin + xMax) / 2, cy: (yMin + yMax) / 2, range: 110000 });
  }

  // water polygon surfaces
  {
    const pos = [], idx = []; let vi = 0;
    for (const poly of skel.waterPolygons) {
      if (poly.length < 3) continue;
      const flat = []; poly.forEach(p => flat.push(p[0], p[1]));
      const tris = earcut(flat);
      poly.forEach(p => pos.push(p[0] + ox, 1.1, -(p[1] + oy)));
      for (let t = 0; t < tris.length; t += 3) idx.push(vi + tris[t], vi + tris[t + 2], vi + tris[t + 1]);
      vi += poly.length;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx); geo.computeVertexNormals();
    group.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x14506e })));
  }

  // roads + water lines
  const lines = (list, color, lift, filter) => {
    const pos = [], lcol = [], base = new THREE.Color(0x10181d), lc = new THREE.Color(color);
    for (const item of list) {
      const pts = item.p || item;
      if (filter && !filter(item)) continue;
      const mx = (xMax - xMin) * 0.26, my = (yMax - yMin) * 0.26;
      for (let i = 0; i + 1 < pts.length; i++) {
        const a = pts[i], b = pts[i + 1];
        if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 90) continue;
        const inside = p => p[0] + ox > xMin + mx && p[0] + ox < xMax - mx &&
                            p[1] + oy > yMin + my && p[1] + oy < yMax - my;
        if (!inside(a) || !inside(b)) continue;
        for (const p of [a, b]) {
          pos.push(p[0] + ox, Math.max(heightAt(p[0] + ox, p[1] + oy), 0.8) + lift, -(p[1] + oy));
          const exx = Math.min(p[0] + ox - xMin, xMax - (p[0] + ox)) / (xMax - xMin);
          const eyy = Math.min(p[1] + oy - yMin, yMax - (p[1] + oy)) / (yMax - yMin);
          const lf = Math.min(1, Math.max(0, (Math.min(exx, eyy) - 0.20) / 0.10));
          const c = lc.clone().lerp(base, 1 - lf);
          lcol.push(c.r, c.g, c.b);
        }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(lcol, 3));
    group.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ vertexColors: true })));
  };
  lines(skel.roads, 0xd8c9a3, 2.5, r => ['motorway', 'trunk', 'primary', 'secondary'].includes(r.c));
  lines(skel.roads, 0x8f8574, 2, r => !['motorway', 'trunk', 'primary', 'secondary'].includes(r.c));
  // water ribbons: channels as filled strips, not dashes
  {
    const pos = [], idx = []; let vi = 0;
    for (const item of skel.waterLines) {
      const pts = item.p || item;
      for (let i = 0; i + 1 < pts.length; i++) {
        const a = pts[i], b = pts[i + 1];
        const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
        if (len < 60) continue;
        const nx = -dy / len * 22, ny = dx / len * 22;
        pos.push(a[0] + nx + ox, 1.0, -(a[1] + ny + oy), a[0] - nx + ox, 1.0, -(a[1] - ny + oy),
                 b[0] - nx + ox, 1.0, -(b[1] - ny + oy), b[0] + nx + ox, 1.0, -(b[1] + ny + oy));
        idx.push(vi, vi + 1, vi + 2, vi, vi + 2, vi + 3); vi += 4;
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx); geo.computeVertexNormals();
    group.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0x1a5a7c })));
  }
  lines(skel.coastline, 0xd8c9a3, 1.5);

  // trees inside real forest polygons, territory-coloured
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
    const polys = skel.forest.map(p => {
      const xs = p.map(q => q[0]), ys = p.map(q => q[1]);
      return { p, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
    }).filter(o => o.p.length > 3);
    const spots = [];
    for (let attempt = 0; polys.length && attempt < 70000 && spots.length < 12000; attempt++) {
      const o = polys[Math.floor(rnd() * polys.length)];
      const x = o.x0 + rnd() * (o.x1 - o.x0), y = o.y0 + rnd() * (o.y1 - o.y0);
      const h = heightAt(x + ox, y + oy);
      if (h < 3 || h > 1350) continue;
      if (Math.abs(heightAt(x + ox + 40, y + oy) - h) + Math.abs(heightAt(x + ox, y + oy + 40) - h) > 55) continue;
      if (inPoly(x, y, o.p)) spots.push([x + ox, h, y + oy]);
    }
    totalTrees += spots.length;
    const cone = new THREE.ConeGeometry(9, 34, 5); cone.translate(0, 17, 0);
    const trees = new THREE.InstancedMesh(cone, new THREE.MeshLambertMaterial({ color: 0xffffff }), spots.length);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sv = new THREE.Vector3();
    spots.forEach(([x, h, y], i) => {
      const sc = 0.7 + rnd() * 0.9;
      m.compose(new THREE.Vector3(x, h - 1, -y), q, sv.set(sc, sc, sc));
      trees.setMatrixAt(i, m);
      trees.setColorAt(i, territory.treeAt(x, y, new THREE.Color()));
    });
    if (trees.instanceColor) trees.instanceColor.needsUpdate = true;
    group.add(trees);
    lodGroups.push({ slug: r.slug, mesh: trees, cx: (xMin + xMax) / 2, cy: (yMin + yMax) / 2, range: 80000 });
  }
  } catch (e) { document.getElementById('hud').textContent = 'build failed ' + r.slug + ': ' + e.message; dropRegion(r); }
  r.loading = false;
}
function dropRegion(r) {
  if (!r.group) return;
  r.group.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); });
  scene.remove(r.group); r.group = null;
  for (let i = lodGroups.length - 1; i >= 0; i--) if (lodGroups[i].slug === r.slug) lodGroups.splice(i, 1);
}
for (const r of loaded) { const [S,W,N,E] = r.bbox;
  const [x0,y0] = worldXY(S,W), [x1,y1] = worldXY(N,E);
  bounds.x0=Math.min(bounds.x0,x0); bounds.x1=Math.max(bounds.x1,x1);
  bounds.y0=Math.min(bounds.y0,y0); bounds.y1=Math.max(bounds.y1,y1); }

// settlement markers, labels, fly-to (all regions, one map)
const labels = [], markers = [];
const APPROACH = { 'Last Bed Hospice': [-500, 2600, 3600], 'Hearthmere': [-1900, 2400, 3400], 'Ninth Mile Inn': [-600, 1700, 2500], 'Mirror-Salt Court': [-900, 2100, 1700, 1400], 'Smothered Kiln': [-900, 1100, 1700, 300] };
const label = s => s.inworld ? `${s.inworld} · ${s.name}` : s.name;
for (const s of settlements) {
  const marker = new THREE.Mesh(new THREE.SphereGeometry(420, 12, 12),
    new THREE.MeshBasicMaterial({ color: skinFor(s).accent }));
  marker.position.set(s.x, (s.h || 0) + 320, -s.y);
  scene.add(marker); markers.push(marker);
  const el = document.createElement('div');
  el.className = 'label';
  el.style.borderColor = '#' + skinFor(s).accent.toString(16).padStart(6, '0');
  el.textContent = label(s);
  box.appendChild(el);
  labels.push({ el, pos: marker.position.clone(), primary: s.primary });
  const btn = document.createElement('button');
  btn.textContent = label(s);
  btn.onclick = () => { buildRegion(loaded.find(r => r.slug === s.slug));
    const ap = APPROACH[s.inworld] || [-340, (s.h || 0) + 300, 560, (s.h || 0) - 30];
    camera.position.set(s.x + ap[0], ap[1], -s.y + ap[2]);
    controls.target.set(s.x, ap[3] || 100, -s.y);
  };
  document.getElementById('fly').appendChild(btn);
}

const discs = [];
for (const s of settlements) if (s.primary) {
  const disc = new THREE.Mesh(new THREE.CircleGeometry(30000, 40),
    new THREE.MeshBasicMaterial({ color: skinFor(s).accent, transparent: true, opacity: 0.38, depthWrite: false }));
  disc.rotation.x = -Math.PI / 2; disc.position.set(s.x, 900, -s.y);
  scene.add(disc); discs.push(disc);
}
// dungeon mouth landmarks: gold gate arches at baked mouth settlements
const MOUTHS = ['Dunmire Ferry', 'Hollow Abbey', 'Innermost Village', 'Smothered Kiln', 'Mirror-Salt Court'];
for (const s of settlements) if (MOUTHS.includes(s.inworld)) {
  const gate = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({ color: 0xd8b36a, emissive: 0x664d18 });
  for (const dx of [-380, 380]) {
    const pillar = new THREE.Mesh(new THREE.BoxGeometry(130, 1050, 130), mat);
    pillar.position.set(dx, 525, 0); gate.add(pillar);
  }
  const arch = new THREE.Mesh(new THREE.TorusGeometry(380, 70, 8, 20, Math.PI), mat);
  arch.position.y = 1050; gate.add(arch);
  const dark = new THREE.Mesh(new THREE.CircleGeometry(340, 24),
    new THREE.MeshBasicMaterial({ color: 0x05080a }));
  dark.position.y = 525; gate.add(dark);
  gate.position.set(s.x + 180, 0, -s.y + 700);
  gate.rotation.y = -Math.PI / 5;
  scene.add(gate);
}
// corridor ribbon chaining region primaries north->south: the march road
const primaries = settlements.filter(s => s.primary).sort((a, b) => b.y - a.y);
if (primaries.length > 1) {
  const pts = primaries.map(s => new THREE.Vector3(s.x, 1200, -s.y));
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.BufferGeometry().setFromPoints(curve.getPoints(240));
  const ribbon = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xd8b36a, transparent: true, opacity: 0.55 }));
  ribbon.name = 'corridor';
  scene.add(ribbon);
  discs.push(ribbon); // shares overview-only visibility
}
const cx = (bounds.x0 + bounds.x1) / 2, cy = (bounds.y0 + bounds.y1) / 2;
const spanY = bounds.y1 - bounds.y0;
let dist = spanY * 0.8;
const corners = [];
for (const s of settlements) if (s.primary) corners.push(new THREE.Vector3(s.x, 700, -s.y));
for (let i = 0; i < 60; i++) {
  camera.position.set(cx, dist * 0.92, -cy + dist * 0.42);
  controls.target.set(cx, 0, -cy);
  camera.lookAt(controls.target); camera.updateMatrixWorld();
  let worst = 0;
  for (const v of corners) {
    const p = v.clone().project(camera);
    worst = Math.max(worst, Math.abs(p.x) / 1.55, p.y > 0 ? p.y / 0.92 : -p.y / 0.99);
  }
  if (worst <= 1.001) break;
  dist *= Math.max(1.02, worst);
}
camera.position.set(cx, dist * 0.92, -cy + dist * 0.42);
controls.target.set(cx, 0, -cy);
document.getElementById('stats').innerHTML =
  `<strong>The Hollow March — one world</strong><br>` +
  `${loaded.length} regions stitched · ${settlements.length} faction areas · ` +
  `${totalBuildings.toLocaleString()} buildings · detail streams in as you travel`;
document.getElementById('notes').textContent =
  'Every baked region on one map at real relative geography, anchored at Hearthmere. ' +
  'Faction skins blend across region seams; terrain edges fade into the unbuilt world. ' +
  'New regions stitch in by adding one entry to the region list.';

addEventListener('resize', () => {
  camera.aspect = box.clientWidth / box.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(box.clientWidth, box.clientHeight);
});
let streamTick = 0;
renderer.setAnimationLoop(() => {
  controls.update();
  if (++streamTick % 45 === 0) { // stream detail near target, drop far detail
    const cd = camera.position.distanceTo(controls.target);
    for (const r of loaded) {
      const d = Math.hypot(controls.target.x - r.ox, controls.target.z + r.oy);
      if (cd < 200000 && d < 170000) buildRegion(r);
      else if (d > 420000) dropRegion(r);
    }
  }
  const camDist = camera.position.distanceTo(controls.target);
  if (location.search.includes('debug')) document.getElementById('hud').textContent =
    `v70 cam ${camera.position.x|0},${camera.position.y|0},${camera.position.z|0} tgt ${controls.target.x|0},${controls.target.y|0},${controls.target.z|0} dist ${camDist|0} lod ${lodGroups.filter(g=>g.mesh.visible).length}/${lodGroups.length} built ${loaded.filter(r=>r.group).map(r=>r.slug).join(',')}`;
  scene.fog.near = camDist * 2.4; scene.fog.far = camDist * 7;
  const wantFar = Math.max(300000, camDist * 30);
  if (Math.abs(camera.far - wantFar) / wantFar > 0.25) { camera.far = wantFar; camera.near = Math.max(2, camDist / 500); camera.updateProjectionMatrix(); }
  const ms = Math.min(1, Math.max(0.06, camDist / 260000));
  for (const mk of markers) mk.scale.setScalar(ms);
  for (const d of discs) d.visible = camDist > 120000;
  for (const g of lodGroups) {
    const dx = camera.position.x - g.cx, dz = camera.position.z + g.cy;
    g.mesh.visible = dx * dx + dz * dz < g.range * g.range || camDist < 40000;
  }
  const shown = [];
  for (const { el, pos, primary } of labels) {
    const v = pos.clone().project(camera);
    const sy = (-v.y * 0.5 + 0.5) * box.clientHeight;
    const near = pos.distanceTo(controls.target) < Math.max(60000, camDist * 2.4);
    const half = el.offsetWidth / 2 + 4;
    const lx = Math.min(box.clientWidth - half, Math.max(half, (v.x * 0.5 + 0.5) * box.clientWidth));
    let show = v.z < 1 && (primary || camDist < 130000) && sy > 96 && near;
    if (show && camDist >= 130000) { // overview declutter: no stacked labels
      if (shown.some(([sx, syy]) => Math.abs(sx - lx) < 230 && Math.abs(syy - sy) < 46)) show = false;
      else shown.push([lx, sy]);
    }
    el.style.display = show ? 'block' : 'none';
    el.style.left = lx + 'px';
    el.style.top = sy + 'px';
  }
  renderer.render(scene, camera);
});
