import {dungeons} from "../../site/fight/expeditions.mjs";
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {opponents} from '../../site/fight/encounter.mjs';
import {hasBeastVariants} from '../../site/fight/stats.mjs';
import {beastRegions} from '../../site/fight/beast-variants.mjs';
import {registers,registerPath} from './factions.mjs';

const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined});
try{
  const page=await browser.newPage({viewport:{width:1090,height:815}});
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  await page.addInitScript(()=>localStorage.setItem('hollow-march:yard-growth:v1:alma_tern',
    JSON.stringify({earned:120,growth:{},mastery:{regions:['Dunmire']}})));
  await page.goto(new URL('fight/journal/?player=alma_tern&place=Dunmire&dungeon=reed-tithe',process.argv[2]).href);
  const current=page.locator('article:visible');
  assert.equal(await current.locator('h1').textContent(),'Dunmire');
  assert.equal(await page.locator('#tally').textContent(),'1 / 22 visited');
  assert.match(await page.locator('#back').getAttribute('href'),/dungeon=reed-tithe/);
  await page.click('#unseen');
  assert.equal(await current.locator('h1').textContent(),'Gloamharbor');
  if(process.env.JOURNAL_PROOF)await page.screenshot({path:process.env.JOURNAL_PROOF,quality:94});
  await page.setViewportSize({width:350,height:700});
  const targets=new Set(),leaders=new Set(),routes=new Set();
  for(const {id} of beastRegions.slice(1)){
    await page.selectOption('#place',id);
    assert.equal(await current.locator('h1').textContent(),id);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),350,id);
    const img=current.locator('img');
    await img.scrollIntoViewIfNeeded();
    await img.evaluate(i=>i.decode());
    const entry=new URL(await current.locator('.hunt').getAttribute('href'));
    const foe=entry.searchParams.get('opponent');
    assert.equal(entry.searchParams.get('player'),'alma_tern');
    assert.equal(entry.searchParams.get('region'),id);
    assert(opponents[foe]&&hasBeastVariants(foe));
    targets.add(foe);
    const expected=new Set(registers.filter(h=>h.region===id).map(h=>
      new URL('../../'+registerPath(h.id)+'#leadership',page.url()).href));
    for(const link of await current.locator('.accounts a').all()){
      const href=await link.evaluate(a=>a.href);
      assert(expected.delete(href),'Unexpected or duplicate account in '+id+': '+href);
      const response=await page.request.get(href);
      assert(response.ok()&&(await response.text()).includes('id="leadership"'),href);
      leaders.add(href);
    }
    assert.equal(expected.size,0,'Missing accounts in '+id+': '+[...expected].join(', '));
    for(const link of await current.locator('.paths a:not(.hunt)').all()){
      routes.add(new URL(await link.getAttribute('href')).searchParams.get('dungeon'));
    }
  }
  assert.deepEqual([targets.size,leaders.size,routes.size],[22,registers.length,dungeons.length]);
  assert.deepEqual(routes,new Set(dungeons.map(d=>d.id)));
  assert.deepEqual(errors,[]);
  console.log(`Journal passed for all ${targets.size} regions, ${leaders.size} leaders and ${routes.size} dungeons on a 350px screen.`);
}finally{await browser.close()}
