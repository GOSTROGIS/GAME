// The peoples page: every released actor grouped by faction, with its painting,
// its orbitable model and a Yard link. The page lives in site/peoples. This step
// publishes it with the files it links to and fails the build when any link
// would be dead.
import { access, copyFile, cp, mkdir, readFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { renderWebp } from './derived-webp.mjs';

const exists = path => access(path).then(() => true, () => false);

export async function publishPeoples({ root, out, base, comparisons }) {
  const html = await readFile(resolve(root, 'site/peoples/index.html'), 'utf8');
  await mkdir(resolve(out, 'peoples'), { recursive: true });
  await copyFile(resolve(root, 'site/peoples/index.html'), resolve(out, 'peoples/index.html'));
  await cp(resolve(root, 'site/march-roster/portraits'), resolve(out, 'march-roster/portraits'), { recursive: true });
  for (const name of ['forms.css', 'forms.js']) {
    await copyFile(resolve(root, 'tools/gallery/forms', name), resolve(out, 'models', name));
  }

  // Painting thumbnails, as tools/gallery/forms/export.mjs makes them: the
  // concept art shown beside each model, fitted inside 280 by 420.
  const portraits = new Set([...html.matchAll(/"\.\.\/models\/portraits\/([^"]+\.webp)"/g)].map(m => m[1]));
  for (const fileName of portraits) {
    const destination = resolve(out, 'models/portraits', fileName);
    if (await exists(destination)) continue;
    const dash = fileName.indexOf('-');
    const key = fileName.slice(0, dash) + '/' + fileName.slice(dash + 1, -'.webp'.length);
    const pair = comparisons.get(key);
    if (!pair) throw Error('The peoples page shows ' + key + ' but the model gallery has no painting for it');
    const src = pair.match(/<img src="([^"]+)"/)[1].replaceAll('&amp;', '&');
    if (!src.startsWith(base)) throw Error('Unexpected painting path for ' + key + ': ' + src);
    await mkdir(dirname(destination), { recursive: true });
    await renderWebp(resolve(out, src.slice(base.length)), destination,
      { resize: { width: 280, height: 420, fit: 'inside' } }, { quality: 76, effort: 5 });
  }

  // The page is arranged by hand, so a newly catalogued actor waits for its
  // card. Name each one in the build log rather than stop the deploy.
  const shown = new Set([...html.matchAll(/<article data-key="([^"]+)"/g)].map(m => m[1]));
  const catalog = JSON.parse(await readFile(resolve(root, 'site/model-catalog/catalog.json'), 'utf8')).actors;
  const unshown = Object.keys(catalog).filter(key => !shown.has(key));
  if (unshown.length) console.warn('The peoples page does not show ' + unshown.length + ' catalog actors yet: ' + unshown.join(', '));

  const links = new Set([...html.matchAll(/(?:src|href)="\.\.\/([^"#?]+)"/g)].map(m => m[1]));
  links.add('models/viewer.js');
  const dead = [];
  for (const link of links) {
    const path = resolve(out, link.endsWith('/') ? link + 'index.html' : link);
    if (!await exists(path)) dead.push(link);
  }
  if (dead.length) throw Error('The peoples page links to ' + dead.length + ' missing files, first ' + dead.slice(0, 5).join(', '));
  return { portraits: portraits.size, links: links.size };
}
