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
  await page.addInitScript(()=>localStorage.getItem('hollow-march:yard-growth:v1:alma_tern')||localStorage.setItem('hollow-march:yard-growth:v1:alma_tern',
    JSON.stringify({earned:120,growth:{},mastery:{regions:['Dunmire']}})));
  await page.goto(new URL('fight/journal/?player=alma_tern&place=Dunmire&dungeon=reed-tithe',process.argv[2]).href);
  const current=page.locator('article:visible');
  assert.equal(await current.locator('h1').textContent(),'Dunmire');
  assert.equal(await page.locator('#tally').textContent(),'1 / 22 visited');
  assert.match(await page.locator('#back').getAttribute('href'),/^\.\.\/courtyard\/$/);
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
    const entry=new URL(await current.locator('.hunt').evaluate(a=>a.href));
    const foe=entry.searchParams.get('duel');
    assert.match(entry.pathname,/\/fight\/courtyard\/$/);
    assert(Number(entry.searchParams.get('tier'))>=1);
    assert(opponents[foe]&&hasBeastVariants(foe));
    targets.add(foe);
    const expected=new Set(registers.filter(h=>h.region===id).map(h=>
      new URL('../../'+registerPath(h.id)+'#leadership',page.url()).href));
    for(const link of await current.locator('.account a:not(.duel)').all()){
      const href=await link.evaluate(a=>a.href);
      assert(expected.delete(href),'Unexpected or duplicate account in '+id+': '+href);
      const response=await page.request.get(href);
      assert(response.ok()&&(await response.text()).includes('id="leadership"'),href);
      leaders.add(href);
    }
    assert.equal(expected.size,0,'Missing accounts in '+id+': '+[...expected].join(', '));
    for(const link of await current.locator('.paths a:not(.hunt)').all()){
      routes.add(await link.getAttribute('data-route'));
      assert.match(await link.getAttribute('href'),/^\.\.\/hub\/\?at=/);
    }
  }
  assert.deepEqual([targets.size,leaders.size,routes.size],[22,registers.length,dungeons.length]);
  assert.deepEqual(routes,new Set(dungeons.map(d=>d.id)));
  const foes=await page.locator('.duel').evaluateAll(links=>links.map(a=>a.dataset.foe));
  assert.equal(new Set(foes).size,foes.length);
  assert.equal(foes.length,registers.length);
  assert(foes.includes('vesper-cant'));
  assert.equal(await page.locator('#defeated').textContent(),`0 / ${foes.length} leaders beaten`);
  const seen=new Set();
  for(const _ of foes){
    await page.click('#rival');
    const rival=current.locator('.duel:focus');
    const key=await rival.getAttribute('data-foe');
    const url=new URL(await rival.evaluate(a=>a.href));
    assert(opponents[key]&&!seen.has(key));
    assert.match(url.pathname,/\/fight\/courtyard\/$/);
    assert.equal(url.searchParams.get('duel'),key);
    seen.add(key);
  }
  // Growth lives in the save slot, so it is written into the slot record.
  // This context has one save, the one the journal adopted on first boot.
  // The write happens from the site's home page, which runs no game, so the
  // journal cannot save its own copy over it on the way out.
  const journalUrl=page.url();
  await page.goto(new URL('.',process.argv[2]).href);
  await page.evaluate(async foes=>{
    const {openSlots}=await import(new URL('fight/platform/slots.mjs',location.href).href);
    const {db}=openSlots();
    for(const {id} of await db.list()){
      const record=await db.read(id);
      record.entries['hollow-march:yard-growth:v1:alma_tern']=JSON.stringify({mastery:{foes:[...foes,foes[0],'unrelated']}});
      await db.write(record);
    }
  },foes);
  await page.goto(journalUrl);
  // The journal reads the save after boot opens it, which can finish after
  // the load event, so the check waits for the marks instead of reading once.
  await page.waitForFunction(n=>document.querySelectorAll('.duel.won').length===n,foes.length,{timeout:30000});
  assert(await page.isDisabled('#rival'));
  assert.equal(await page.locator('#defeated').textContent(),`${foes.length} / ${foes.length} leaders beaten`);
  await page.goto(new URL('fight/journal/?player=bell-warden',process.argv[2]).href);
  await page.waitForFunction(n=>document.getElementById('defeated')?.textContent===`0 / ${n} leaders beaten`,foes.length,{timeout:30000});
  assert.equal(await page.locator('.duel.won').count(),0);
  assert.deepEqual(errors,[]);
  console.log(`Journal passed for all ${targets.size} regions, ${leaders.size} leaders and ${routes.size} dungeons on a 350px screen.`);
}finally{await browser.close()}
