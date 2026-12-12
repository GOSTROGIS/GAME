// Reuse an optimized painting or front tile only when both the source and
// the existing output match the last build. Keep this ledger off Pages.
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { dirname, resolve } from 'node:path';
import sharp from 'sharp';

const ledger = resolve(import.meta.dirname, '../../dist/gallery-images.json');
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const versions = JSON.stringify(sharp.versions);
const previous = await readFile(ledger, 'utf8').then(JSON.parse).catch(() => ({}));
const current = Object.create(null);

export async function renderWebp(input, destination, transform, options) {
  const source = await readFile(input);
  const key = digest(versions + JSON.stringify([transform, options]) + digest(source));
  const known = previous[key];
  if (known && await readFile(destination).then(digest).catch(() => null) === known) {
    current[key] = known;
    return;
  }
  const image = sharp(source);
  if (transform.extract) image.extract(transform.extract);
  else image.rotate().resize(transform.resize);
  const bytes = await image.webp(options).toBuffer();
  await writeFile(destination, bytes);
  current[key] = digest(bytes);
}

export async function saveImageLedger() {
  await mkdir(dirname(ledger), {recursive:true});
  await writeFile(ledger, JSON.stringify(current));
}
