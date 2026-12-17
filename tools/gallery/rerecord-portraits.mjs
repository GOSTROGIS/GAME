// After portraits are re-saved without a visible change, find each review
// whose portrait hash no longer matches, take the reviewed version from git
// history, and record the new hash only if the two images match to the eye:
// same size, and on average under 3 of 255 apart on every channel. Anything
// else is left for a person to review. Run from the repository root:
//   node tools/gallery/rerecord-portraits.mjs          report only
//   node tools/gallery/rerecord-portraits.mjs --write  record the matches
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import sharp from 'sharp';
import {marchArt} from './march-roster.mjs';

const write = process.argv.includes('--write');
const files = ['site/model-catalog/action-reviews.json', 'site/march-roster/model-reviews.json'];
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const git = (...args) => execFileSync('git', args, {maxBuffer: 256 * 1024 * 1024});

// The bytes of path at the commit where its hash was the reviewed one.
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

let left = 0;
for (const file of files) {
  const text = await readFile(file, 'utf8'), reviews = JSON.parse(text);
  let out = text;
  for (const [key, review] of Object.entries(reviews)) {
    if (!review.portraitSha256) continue;
    const path = review.portrait ?? marchArt(key.split('/')[1]);
    if (!path?.endsWith('.png')) continue;
    let now;
    try { now = await readFile(path); } catch { continue; }
    if (sha(now) === review.portraitSha256 || now.subarray(0, 7).toString() === 'version') continue;
    const before = reviewed(path, review.portraitSha256);
    const gap = before ? await apart(before, now) : Infinity;
    if (gap < 3) {
      console.log((write ? 'recorded ' : 'would record ') + key + ' (' + gap.toFixed(2) + ' apart)');
      out = out.replace(review.portraitSha256, sha(now));
    } else {
      left++;
      console.log('needs a person ' + key + (before ? ' (' + gap.toFixed(2) + ' apart)' : ' (reviewed version not in history)'));
    }
  }
  if (write && out !== text) await writeFile(file, out);
}
if (left) process.exitCode = 1;
