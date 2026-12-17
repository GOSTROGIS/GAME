// Carries recorded hashes and byte sizes forward when PNGs are re-saved
// without a visible change.
//
// For every PNG that differs from its version at the base commit, the two are
// compared: same size and under 3 of 255 apart on average counts as unchanged.
// Each tracked JSON, JS, MJS or Markdown file that records the old hash then gets the new
// one, and the old byte size beside it the new size. Anything further apart is
// reported and left for a person.
//
//   node tools/assets/refresh-art-hashes.mjs <base-commit>          report only
//   node tools/assets/refresh-art-hashes.mjs <base-commit> --write  apply
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import sharp from 'sharp';

const base = process.argv[2];
if (!base || base.startsWith('--')) throw Error('Name the base commit');
const write = process.argv.includes('--write');
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const git = (...args) => execFileSync('git', args, {maxBuffer: 256 * 1024 * 1024});
async function apart(a, b) {
  const read = bytes => sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject: true});
  const [x, y] = await Promise.all([read(a), read(b)]);
  if (x.info.width !== y.info.width || x.info.height !== y.info.height) return Infinity;
  let sum = 0;
  for (let i = 0; i < x.data.length; i++) sum += Math.abs(x.data[i] - y.data[i]);
  return sum / x.data.length;
}

const changed = git('diff', '--name-only', '--diff-filter=M', base, '--', '*.png').toString().split('\n').filter(Boolean);
const swaps = [];
let left = 0;
for (const path of changed) {
  let before = git('show', base + ':' + path);
  const now = await readFile(path);
  if (now.subarray(0, 7).toString() === 'version') continue;
  // An LFS file: fetch the base version's object and read it through LFS.
  if (before.subarray(0, 7).toString() === 'version') {
    try {
      git('lfs', 'fetch', 'origin', base, '--include=' + path);
      before = execFileSync('git', ['lfs', 'smudge', path], {input: before, maxBuffer: 256 * 1024 * 1024});
    } catch { continue; }
    if (before.subarray(0, 7).toString() === 'version') continue;
  }
  const gap = await apart(before, now);
  if (gap < 3) swaps.push({path, from: sha(before), to: sha(now), fromBytes: before.length, toBytes: now.length});
  else { left++; console.log('needs a person ' + path + ' (' + gap.toFixed(2) + ' apart)'); }
}
const texts = git('ls-files', '*.json', '*.js', '*.mjs', '*.md').toString().split('\n')
  .filter(f => f && !f.startsWith('node_modules/') && !f.startsWith('site/fight/vendor/'));
for (const file of texts) {
  let text;
  try { text = await readFile(file, 'utf8'); } catch { continue; }
  let out = text;
  for (const s of swaps) {
    if (!out.includes(s.from)) continue;
    out = out.replaceAll(s.from, s.to);
    // The byte size recorded with the old hash, in either JSON or JS form.
    out = out.replace(new RegExp('("?bytes"?\\s*:\\s*)' + s.fromBytes + '(?!\\d)', 'g'), '$1' + s.toBytes);
  }
  if (out !== text) {
    console.log((write ? 'updated ' : 'would update ') + file);
    if (write) await writeFile(file, out);
  }
}
console.log(swaps.length + ' images carried forward');
if (left) process.exitCode = 1;
