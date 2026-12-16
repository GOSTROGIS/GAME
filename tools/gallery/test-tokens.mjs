import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,readdirSync} from 'node:fs';

// The published site carries copies of the design-system tokens and the fonts
// they load, made by tools/gallery/publish-tokens.mjs. Each copy must match
// its source byte for byte.
const at=p=>readFileSync(new URL('../../'+p,import.meta.url));
const fix='run node tools/gallery/publish-tokens.mjs';
for(const name of ['colors','typography','spacing','effects','screen','fonts'])
  test(`the published ${name} tokens match the design system`,()=>{
    assert.ok(at(`site/design-system/tokens/${name}.css`).equals(at(`design-system/tokens/${name}.css`)),fix);
  });
test('the published fonts match the vendored fonts',()=>{
  const files=readdirSync(new URL('../../assets/fonts/',import.meta.url));
  assert.ok(files.length>=14);
  for(const f of files)assert.ok(at(`site/assets/fonts/${f}`).equals(at(`assets/fonts/${f}`)),f+': '+fix);
});
test('every font the font sheet names is vendored',()=>{
  const css=at('design-system/tokens/fonts.css').toString();
  for(const [,f] of css.matchAll(/url\(\.\.\/\.\.\/assets\/fonts\/([^)]+)\)/g))at(`assets/fonts/${f}`);
});
