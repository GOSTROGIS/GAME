// Seals the published records of finished character and bestiary art.
//
// A record is finished when its maturity says runtime_integrated. For each
// finished record this removes how the image was made (the generating tool,
// prompts and prompt hashes, source references and post-processing notes) and
// marks the direction as withheld. The integrity data stays: path, hash, byte
// size, dimensions, colour space, alpha policy, rights and the content-hash
// lineage.
//
// Images re-saved without a visible change get their new hash and size: the
// reviewed version is taken from git history and the two must be the same size
// and under 3 of 255 apart on average. Anything else is reported and left.
//
// A prompt packet file whose every record is finished is deleted and dropped
// from its provenance file.
//
//   node tools/assets/seal-finished-art.mjs          report only
//   node tools/assets/seal-finished-art.mjs --write  apply
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile, unlink} from 'node:fs/promises';
import sharp from 'sharp';

const write = process.argv.includes('--write');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const git = (...args) => execFileSync('git', args, {maxBuffer: 256 * 1024 * 1024});
const made = ['prompt', 'promptSha256', 'promptSource', 'promptRecordId', 'sourceReferences', 'postprocess', 'postProcess'];

function reviewed(path, hash) {
  for (const commit of git('log', '--format=%H', '--', path).toString().trim().split('\n').filter(Boolean)) {
    let bytes;
    try { bytes = git('show', commit + ':' + path); } catch { continue; }
    if (sha(bytes) === hash) return bytes;
  }
  return null;
}
async function apart(a, b) {
  const read = bytes => sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject: true});
  const [x, y] = await Promise.all([read(a), read(b)]);
  if (x.info.width !== y.info.width || x.info.height !== y.info.height) return Infinity;
  let sum = 0;
  for (let i = 0; i < x.data.length; i++) sum += Math.abs(x.data[i] - y.data[i]);
  return sum / x.data.length;
}

const files = git('ls-files').toString().split('\n')
  .filter(f => /^assets\/(characters|bestiary)\/.*provenance\.json$/.test(f));
let sealed = 0, refreshed = 0, deleted = 0, left = 0;
for (const file of files) {
  const doc = JSON.parse(await readFile(file, 'utf8'));
  if (!Array.isArray(doc.records)) continue;
  let changed = false;
  for (const r of doc.records) {
    if (!r || typeof r.path !== 'string' || !r.path.endsWith('.png')) continue;
    let now;
    try { now = await readFile(r.path); } catch { continue; }
    if (now.subarray(0, 7).toString() !== 'version' && sha(now) !== r.sha256) {
      const before = reviewed(r.path, r.sha256);
      const gap = before ? await apart(before, now) : Infinity;
      if (gap < 3) {
        const next = sha(now);
        if (r.generation?.outputSha256 === r.sha256) r.generation.outputSha256 = next;
        if (r.lineage?.contentSha256 === r.sha256) r.lineage.contentSha256 = next;
        if (r.contentSha256 === r.sha256) r.contentSha256 = next;
        r.sha256 = next; r.bytes = now.length;
        refreshed++; changed = true;
      } else {
        left++;
        console.log('needs a person ' + r.path + (before ? ' (' + gap.toFixed(2) + ' apart)' : ' (recorded version not in history)'));
      }
    }
    if (r.maturity?.runtime_integrated !== true) continue;
    const had = made.some(k => k in r) || (r.generation && Object.keys(r.generation).some(k => k !== 'outputSha256')) || r.promptAvailability !== 'withheld';
    if (!had) continue;
    for (const k of made) delete r[k];
    if (r.generation) r.generation = r.generation.outputSha256 ? {outputSha256: r.generation.outputSha256} : {};
    r.promptAvailability = 'withheld';
    sealed++; changed = true;
  }
  // A packet whose every record in this file is finished goes.
  if (Array.isArray(doc.promptPackets) && doc.records.every(r => r?.maturity?.runtime_integrated === true)) {
    for (const p of doc.promptPackets) {
      console.log((write ? 'deleted ' : 'would delete ') + p.path);
      if (write) await unlink(p.path).catch(() => {});
      deleted++;
    }
    delete doc.promptPackets; changed = true;
  }
  if (changed && write) await writeFile(file, JSON.stringify(doc, null, 2) + '\n');
}
console.log((write ? '' : 'would have ') + 'sealed ' + sealed + ' finished records, refreshed ' + refreshed + ' hashes, removed ' + deleted + ' prompt packets');
if (left) process.exitCode = 1;
