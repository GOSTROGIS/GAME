// Copies the design-system token sheets and the fonts they load into site/,
// keeping the same relative layout so every url() resolves in both places.
//   node tools/gallery/publish-tokens.mjs
import {cpSync,mkdirSync,readdirSync} from 'node:fs';
const repo=new URL('../../',import.meta.url);
export const sheets=['colors','typography','spacing','effects','screen','fonts'];
mkdirSync(new URL('site/design-system/tokens/',repo),{recursive:true});
for(const name of sheets)cpSync(new URL(`design-system/tokens/${name}.css`,repo),new URL(`site/design-system/tokens/${name}.css`,repo));
mkdirSync(new URL('site/assets/fonts/',repo),{recursive:true});
for(const file of readdirSync(new URL('assets/fonts/',repo)))cpSync(new URL(`assets/fonts/${file}`,repo),new URL(`site/assets/fonts/${file}`,repo));
console.log('Published',sheets.length,'token sheets and the fonts to site/.');
