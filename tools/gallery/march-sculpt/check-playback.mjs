// Exercise exported March actions through the client dependency loader.
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { chromium } from 'playwright';

const files = process.argv.slice(2);
// The bundled player has a dedicated evade animation in addition to the six
// shared clips. Opt in explicitly so other submissions retain their exact gate.
const warden = files[0] === '--warden';
if (warden) files.shift();
const expected = warden ? 'Attack,Dodge,Hit,Idle,Move,Victory,Yield' : 'Attack,Hit,Idle,Move,Victory,Yield';
let receipt;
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
    const changes = await page.evaluate(async ({dependency, expected}) => {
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
          renderer.render(scene, camera);
          root.traverse(node => {
            if (node.isBone && !node.matrixWorld.elements.every(Number.isFinite)) {
              throw Error(clip.name + ' invalid transform on ' + node.name);
            }
          });
          const pixels = new Uint8Array(256 * 256 * 4);
          gl.readPixels(0, 0, 256, 256, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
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
      return changes;
    }, {dependency, expected});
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
