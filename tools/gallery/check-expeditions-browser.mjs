// Use an isolated browser profile with an earned late-game character.
// Usage: CHROME_PATH=/usr/bin/chromium node tools/gallery/check-expeditions-browser.mjs http://localhost:8344/
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import {threshold} from '../../site/fight/mastery.mjs';
import {cost} from '../../site/fight/growth.mjs';
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
  const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:.4});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.setDefaultTimeout(240000);
  await page.addInitScript(({earned,ranged})=>{
    const key='hollow-march:yard-growth:v1';
    if(!localStorage.getItem(key))localStorage.setItem(key,JSON.stringify({earned,mastery:{xp:{ranged}},growth:{strength:989,focus:989,dexterity:989}}));
  },{earned:cost(2967),ranged:threshold(300)});
  const start=page.locator('#start:enabled');
  const ready=async()=>{
    await start.waitFor();
    assert.notEqual(await page.locator('#title').textContent(),'Fighter unavailable');
  };
  const room=page.locator('#room');
  await page.goto(new URL('fight/?player=bell-warden&dungeon=reed-tithe',process.argv[2]).href);
  await ready();
  assert.equal(await room.textContent(),'The Empty Seat');
  assert.equal(await page.locator('#opponent').inputValue(),'ferry_pike');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390);
  await start.evaluate(b=>b.click());
  await page.keyboard.press('e');
  await page.waitForFunction(()=>document.getElementById('stage').dataset.phase==='won');
  await page.getByRole('button',{name:'Continue to floor 2'}).evaluate(b=>b.click());
  await ready();
  assert.equal(await room.textContent(),'The Sail Loft');
  await page.reload();
  await ready();
  assert.equal(await room.textContent(),'The Sail Loft');
  await page.getByRole('button',{name:'Free duel'}).evaluate(b=>b.click());
  await ready();
  assert.equal(await page.locator('#opponent').isEnabled(),true);
  assert.equal(await page.locator('#opponent').inputValue(),'knucklelatch');
  // Fight the complete coastal route on the same save. The mimic and three
  // officeholders use different rigs and cross two regional borders.
  await page.getByRole('button',{name:'The Third Knot'}).evaluate(b=>b.click());
  const coast=['brackish_mimic','bessie_surl','harlowe_nitt','liria_whelp'];
  for(const [i,id] of coast.entries()){
    await ready();
    assert.equal(await page.locator('#opponent').inputValue(),id);
    await start.evaluate(b=>b.click());
    await page.keyboard.press('e');
    await page.waitForFunction(()=>document.getElementById('stage').dataset.phase==='won');
    const next=i===3?'Begin another descent':'Continue to floor '+(i+2);
    await page.getByRole('button',{name:next}).evaluate(b=>b.click());
  }
  await ready();
  assert.equal(await room.textContent(),'A Harbour in Miniature');
  const record=await page.evaluate(()=>JSON.parse(localStorage.getItem('hollow-march:yard-growth:v1')).mastery);
  assert.deepEqual(record.foes,['ferry_pike',...coast]);
  assert.deepEqual(record.regions,['Dunmire','Veil Coast','Gloamharbor','Veil Coast Frontier']);
  assert.deepEqual(record.floors,['third-knot/4']);
  assert.deepEqual(errors,[]);
  console.log('Mobile advance, reload, free duel, four coastal victories and guardian credit passed.');
}finally{await browser.close()}
