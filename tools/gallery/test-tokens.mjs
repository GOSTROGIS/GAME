import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

// The published site carries a copy of the design-system tokens so pages can
// load them. Each copy must match its source byte for byte.
for(const name of ['colors','spacing','typography','effects'])
  test(`the published ${name} tokens match the design system`,()=>{
    const at=p=>readFileSync(new URL('../../'+p,import.meta.url),'utf8');
    assert.equal(at(`site/design-system/${name}.css`),at(`design-system/tokens/${name}.css`),
      `copy design-system/tokens/${name}.css to site/design-system/${name}.css`);
  });
