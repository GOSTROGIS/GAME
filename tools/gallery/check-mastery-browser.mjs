// Exercise the sheet against source modules without a WebGL fight or gallery build.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined});
try {
  const page=await browser.newPage({viewport:{width:350,height:694}});
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  await page.route('https://yard.test/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    if(path==='/')return route.fulfill({contentType:'text/html',body:`
      <!doctype html><meta charset="utf-8">
      <link rel="stylesheet" href="/site/fight/fight.css">
      <link rel="stylesheet" href="/site/fight/growth.css">
      <button id="growth"></button>
      <script type="module">
        import {createGrowth} from '/site/fight/growth.mjs';
        import {battleStats} from '/site/fight/stats.mjs';
        const key='hollow-march:yard-growth:v1';
        if(!localStorage.getItem(key))localStorage.setItem(key,JSON.stringify({earned:120,growth:{vigor:1}}));
        window.sheet=createGrowth({onChange(){
          sheet.update(battleStats('bell-warden',{growth:sheet.growth,custom:sheet.custom}));
        }});
        window.world={phase:'won',playerId:'bell-warden',opponent:'knucklelatch',region:'original',usage:{magic:10}};
      </script>`});
    return route.fulfill({path:fileURLToPath(new URL('../..'+path,import.meta.url))});
  });
  await page.goto('https://yard.test');
  const el=selector=>page.locator(selector);
  const open=async()=>{
    await el('#growth').click();
    assert(await el('#yard-growth').evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  };
  await open();
  assert.equal(await el('[data-rank=vigor]').textContent(),'11');
  await el('#practice-mode').click();
  await el('[data-level=magic]').fill('999');
  await page.keyboard.press('Tab');
  await el('[data-train=melee]').fill('543');
  assert.deepEqual(await page.evaluate(()=>sheet.skills),{melee:543,ranged:1,magic:999});
  assert.equal(await page.evaluate(()=>sheet.award(world.opponent,world)),0);
  await page.reload();
  await open();
  assert.equal(await el('[data-level=magic]').inputValue(),'999');
  await el('#earned-mode').click();
  assert.deepEqual(await page.evaluate(()=>sheet.skills),{melee:1,ranged:1,magic:1});
  assert.deepEqual(await page.evaluate(()=>[sheet.award(world.opponent,world),sheet.award(world.opponent,world)]),[120,0]);
  await el('[data-up=strength]').click();
  await page.reload();
  await open();
  assert.equal(await el('[data-rank=strength]').textContent(),'11');
  assert.equal(await el('[data-skill=magic] b').textContent(),'2');
  await el('#practice-mode').click();
  await el('#practice-reset').click();
  assert.equal(await el('[data-level=magic]').inputValue(),'2');
  await page.evaluate(()=>sheet.select('knucklelatch'));
  assert.deepEqual(await page.evaluate(()=>sheet.skills),{melee:1});
  assert.equal(await el('[data-skill]:visible').count(),1);
  assert.deepEqual(errors,[]);
  console.log('Mobile sheet, practice, victory, persistence, reset and fighter isolation passed.');
}finally{
  await browser.close();
}
