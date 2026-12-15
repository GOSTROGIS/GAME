// Export just The forms. The live site has its own homepage, world and Yard.
import { chromium } from 'playwright';
import sharp from 'sharp';
import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile, copyFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';

const root = resolve(import.meta.dirname, '../../..');
const gallery = resolve(root, 'dist/gallery');
const output = resolve(root, 'dist/forms/models');
const base = '/HOLLOW-MARCH-WEB/';
const catalog = JSON.parse(await readFile(resolve(root, 'site/model-catalog/catalog.json')));
const html = await readFile(resolve(gallery, 'models/index.html'), 'utf8');
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
const entries = await (async () => {
  try {
    const page = await browser.newPage();
    await page.route('**/*', route => route.abort());
    await page.setContent(html.replace(/<script[^>]*><\/script>/g, ''));
    return await page.locator('[data-model-card]').evaluateAll(cards => cards.map(card => ({
      ...card.dataset,
      name: card.querySelector('h2').textContent,
      group: card.querySelector('.eyebrow').textContent,
      image: card.querySelector('.actor-comparison img').getAttribute('src'),
      url: card.querySelector('[data-model-file]').getAttribute('href'),
      sha: card.querySelector('[data-model-file]').dataset.sha256
    })));
  } finally {
    await browser.close();
  }
})();
assert.deepEqual(entries.map(x => x.key).sort(), Object.keys(catalog.actors).sort());
assert.equal(new Set(entries.map(x => x.image)).size, entries.length);
await mkdir(resolve(output, 'portraits'), {recursive:true});
const digest = name => createHash('sha256').update(name).digest('hex').slice(0,16);
for (const entry of entries) {
  const {key,image,sha,url} = entry;
  const actor = catalog.actors[key];
  assert.equal(sha, actor.sha256);
  assert.equal(url, 'https://media.githubusercontent.com/media/GOSTROGIS/HOLLOW-MARCH/' +
    (actor.archiveRevision ?? catalog.revision) + '/actor-production/' + actor.model);
  assert(entry.yard.startsWith(base + 'fight/'));
  entry.yard = '../' + entry.yard.slice(base.length);
  const id = key.split('/')[1];
  const filename = key.replace('/', '-') + '.webp';
  if (image === base + 'models/portraits/' + filename) {
    entry.art = 'portraits/' + filename;
  } else if (image === base + 'images/' + digest('site/march-roster/portraits/' + id + '.webp') + '.webp') {
    entry.art = '../march-roster/portraits/' + id + '.webp';
  } else {
    assert(image.startsWith(base + 'images/'));
    entry.art = 'portraits/' + filename;
    await sharp(resolve(gallery, image.slice(base.length))).resize({width:280, height:420, fit:'inside'})
      .webp({quality:76,effort:5}).toFile(resolve(output,entry.art));
  }
}
const escape = s => s.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;');
const cards = entries.map(({key,name,group,art,beast,yard,url,sha,roster}) => {
  const slug = key.replace('/', '-');
  return `<article data-key="${key}" data-roster="${roster}" data-beast="${beast}" data-yard="${escape(yard)}">
<div class="pair"><a href="${art}" target="_blank" rel="noopener"><img loading="lazy" decoding="async" src="${art}" alt="${escape(name)} painting"><span>Illustration</span></a>
<button type="button" aria-label="View ${escape(name)} in 3D"><img loading="lazy" decoding="async" src="thumbs/${slug}.webp" alt=""><span>View in 3D</span></button></div>
<footer><div><small>${escape(group)}</small><h2>${escape(name)}</h2></div><a href="views/${slug}.webp">Four views</a><a href="${escape(yard)}">Fight</a></footer>
<a hidden data-model-file href="${url}" data-sha256="${sha}" data-bytes="${catalog.actors[key].bytes}">GLB</a></article>`;
});
const template = await readFile(resolve(import.meta.dirname,'index.html'),'utf8');
await writeFile(resolve(output,'index.html'),template.replace('<!-- forms -->', () => cards.join('\n')));
for (const name of ['forms.css','forms.js']) await copyFile(resolve(import.meta.dirname,name),resolve(output,name));
await copyFile(resolve(gallery,'models/viewer.js'),resolve(output,'viewer.js'));
console.log('Exported', entries.length, 'verified pairs to',output);
