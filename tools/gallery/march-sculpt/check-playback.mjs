// Exercise exported March actions through the client dependency loader.
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { chromium } from 'playwright';

const files = process.argv.slice(2);
// The bundled player has a dedicated evade animation in addition to the six
// shared clips. Opt in explicitly so other submissions retain their exact gate.
const warden = files[0] === '--warden';
if (warden) files.shift();
const expected = warden ? 'Attack,Dodge,Hit,Idle,Move,Victory,Yield' : 'Attack,Hit,Idle,Move,Victory,Yield';
let receipt, joints, directory;
if (files[0] === '--joints') {
  if (files.length !== 4) throw Error('Pass --joints FIRST SECOND DRAFT_DIRECTORY');
  joints = files.slice(1, 3);
  directory = files[3];
  files.splice(0, 4, join(directory, 'model.glb'));
}
if (files[0] === '--receipt') {
  if (files.length !== 3) throw Error('Pass --receipt JOINT_RECEIPT MODEL.glb');
  [, receipt] = files.splice(0, 2);
}
if (!files.length) throw Error('Pass at least one animated March GLB');
const models = new Map();
for (const file of files) {
  const bytes = await readFile(file);
  const id = 'actor-' + models.size;
  const path = 'assets/3d/runtime/bridge/review/' + id + '.glb';
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  models.set('/' + path, { file, bytes, dependency: { id, path, kind: 'glb', encodedBytes: bytes.length, sha256 } });
}
const server = await createServer({
  root: fileURLToPath(new URL('../../../apps/client/', import.meta.url)),
  configFile: false,
  logLevel: 'error',
  server: { host: '127.0.0.1', port: 0, hmr: false },
  plugins: [{
    name: 'serve-march-review',
    configureServer(vite) {
      vite.middlewares.use((req, res, next) => {
        if (models.has(req.url)) {
          res.setHeader('Content-Type', 'model/gltf-binary');
          res.end(models.get(req.url).bytes);
        } else if (req.url === '/review.html') {
          res.setHeader('Content-Type', 'text/html');
          res.end('<!doctype html><canvas></canvas>');
        } else next();
      });
    },
  }],
});
let browser;
try {
  await server.listen();
  browser = await chromium.launch({
    executablePath: process.env.ACTOR_REVIEW_BROWSER || undefined,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage();
  for (const { file, dependency } of models.values()) {
    await page.goto(new URL('review.html', server.resolvedUrls.local[0]).href);
    const { changes, poses } = await page.evaluate(async ({ dependency, expected, joints }) => {
      const { createGltfDependencyLoader } = await import('/src/world/AssetResidencyManager.ts');
      const T = await import('/node_modules/three/build/three.module.js');
      const asset = await createGltfDependencyLoader()(dependency, new AbortController().signal);
      const names = asset.animations.map(clip => clip.name).sort().join(',');
      if (names !== expected) throw Error('Unexpected clips ' + names);
      const root = asset.scene;
      const scene = new T.Scene();
      scene.background = new T.Color(0x302e30);
      scene.add(root, new T.HemisphereLight(0xfff4d9, 0x747077, 2.4));
      const key = new T.DirectionalLight(0xffe6c1, 2.7);
      key.position.set(-2, 3, 4);
      scene.add(key);
      const bounds = new T.Box3().setFromObject(root, true);
      const center = bounds.getCenter(new T.Vector3());
      const span = bounds.getSize(new T.Vector3()).length();
      const radius = span * 0.63;
      const camera = new T.OrthographicCamera(-radius, radius, radius, -radius, span * 0.01, span * 8);
      camera.position.copy(center).add(new T.Vector3(0.45, 0.35, 1).normalize().multiplyScalar(span * 2));
      camera.lookAt(center);
      const renderer = new T.WebGLRenderer({ canvas: document.querySelector('canvas'), antialias: true });
      renderer.setSize(256, 256);
      const gl = renderer.getContext();
      function capture() {
        renderer.render(scene, camera);
        const pixels = new Uint8Array(256 * 256 * 4);
        gl.readPixels(0, 0, 256, 256, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
        return pixels;
      }
      // Use the same bind pose and camera for both perturbations. Check actual
      // skinned vertices as well as the image, so invisible joints fail.
      function checkJoints() {
        const meshes = [],
          bones = [];
        root.traverse((node) => {
          if (node.isSkinnedMesh) meshes.push(node);
          if (node.isBone) bones.push(node);
        });
        const chosen = joints.map((name) => {
          const match = bones.filter((b) => b.name === T.PropertyBinding.sanitizeNodeName(name));
          if (match.length !== 1) throw Error('Expected one joint named ' + name);
          return match[0];
        });
        if (chosen[0] === chosen[1]) throw Error('Choose two different joints');
        function sample() {
          const points = [];
          for (const mesh of meshes) {
            const count = mesh.geometry.attributes.position.count;
            for (let i = 0; i < count; i += Math.max(1, Math.floor(count / 4096))) {
              points.push(mesh.getVertexPosition(i, new T.Vector3()).applyMatrix4(mesh.matrixWorld));
            }
          }
          return points;
        }
        const baseline = capture(),
          rest = sample();
        let modelPixels = 0;
        for (let i = 0; i < baseline.length; i += 4) {
          if ([0, 1, 2].some((k) => Math.abs(baseline[i + k] - baseline[k]) > 12)) modelPixels++;
        }
        if (modelPixels < 170) throw Error('Insufficient visible geometry');
        return chosen.map((bone) => {
          const rotation = bone.quaternion.clone();
          bone.rotateY(0.43);
          const pixels = capture(),
            posed = sample();
          bone.quaternion.copy(rotation);
          root.updateMatrixWorld(true);
          let movedVertices = 0,
            peakTravelInModelDiagonals = 0,
            changedPixels = 0;
          for (let i = 0; i < posed.length; i++) {
            const travel = rest[i].distanceTo(posed[i]) / span;
            if (!Number.isFinite(travel)) throw Error('Nonfinite joint movement');
            if (travel > 0.0001) movedVertices++;
            peakTravelInModelDiagonals = Math.max(peakTravelInModelDiagonals, travel);
          }
          for (let i = 0; i < pixels.length; i += 4) {
            if ([0, 1, 2].some((k) => Math.abs(pixels[i + k] - baseline[i + k]) > 3)) changedPixels++;
          }
          if (!changedPixels || !movedVertices || movedVertices === rest.length)
            throw Error(bone.name + ' must visibly move a proper subset of the actor');
          return {
            joint: bone.name,
            bones: bones.length,
            meshes: meshes.length,
            animationClips: asset.animations.length,
            sampledVertices: rest.length,
            movedVertices,
            peakTravelInModelDiagonals,
            changedPixels,
            modelPixels,
          };
        });
      }
      const poses = joints ? checkJoints() : [];
      const mixer = new T.AnimationMixer(root);
      const changes = {};
      for (const clip of asset.animations) {
        const action = mixer.clipAction(clip);
        action.setLoop(T.LoopOnce, 1).play();
        // Compare to this action's own first pose. A static offset from rest must fail.
        let first;
        let peak = 0;
        for (const fraction of [0, 0.22, 0.46, 0.66, 0.85]) {
          mixer.setTime(fraction * clip.duration);
          const pixels = capture();
          root.traverse(node => {
            if (node.isBone && !node.matrixWorld.elements.every(Number.isFinite)) {
              throw Error(clip.name + ' invalid transform on ' + node.name);
            }
          });
          first ??= pixels;
          let changed = 0;
          for (let i = 0; i < pixels.length; i += 4) {
            if (Math.abs(pixels[i] - first[i]) > 6) changed++;
          }
          peak = Math.max(peak, changed);
        }
        action.stop();
        if (peak < 30) throw Error(clip.name + ' lacks visible motion, changed pixels ' + peak);
        changes[clip.name] = peak;
      }
      renderer.dispose();
      renderer.forceContextLoss();
      return { changes, poses };
    }, { dependency, expected, joints });
    if (joints) {
      for (const [index, name] of ['webgl.json', 'clips.json'].entries()) {
        const proof = { sha256: dependency.sha256, ...poses[index], stats: changes };
        await writeFile(join(directory, name), JSON.stringify(proof, null, 2) + '\n');
      }
    }
    if (receipt) {
      const joint = JSON.parse(await readFile(receipt, 'utf8'));
      if (joint.sha256 !== dependency.sha256 || !joint.joint || !joint.changedPixels)
        throw Error('Use a pose receipt for this exact GLB');
      await writeFile(receipt, JSON.stringify({...joint,stats:changes},null,2)+'\n');
    }
    console.log(file, dependency.sha256, changes);
  }
} finally {
  await browser?.close();
  await server.close();
}
