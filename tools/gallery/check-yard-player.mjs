// Run against the gallery root, optionally using ACTOR_PRODUCTION for local GLBs.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { chromium } from 'playwright';
import { marchOpponents } from '../../site/fight/march-opponents.mjs';
import { battleStats } from '../../site/fight/stats.mjs';

const base=new URL('fight/',process.argv[2]);
const {ACTOR_PRODUCTION:local,GALLERY_SCREENSHOT_DIR:proof}=process.env;
const warden='bell-warden',boss='the_unentered',beast='cinder_snout',smith='perrin_lark';
const name=id=>id===warden?'Bell Warden':marchOpponents[id].name;
const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']
});

async function check(mobile){
  const page=await browser.newPage({
    viewport:mobile?{width:390,height:844}:{width:1080,height:840},
    deviceScaleFactor:Number(process.env.YARD_TEST_SCALE??1),hasTouch:mobile
  });
  page.setDefaultTimeout(300000);
  const errors=[];
  page.on('pageerror',e=>{errors.push(e.message); console.error(e.message);});
  page.on('console',m=>{
    if(m.type()==='error'&&/shader|WebGL|unavailable/i.test(m.text()))errors.push(m.text());
  });
  // Keep verification in the real loader, including the hash and clip durations.
  if(local)for(const {url} of Object.values(marchOpponents)){
    await page.route(url,r=>r.fulfill({
      path:resolve(local,url.split('/actor-production/')[1]),
      headers:{'Access-Control-Allow-Origin':'*'}
    }));
  }
  const el=selector=>page.locator(selector);
  const act=selector=>mobile?el(selector).tap():el(selector).click();
  const select=(selector,value)=>el(selector).selectOption(String(value));
  const capture=async label=>{
    console.log('Verified',label);
    if(proof)await page.screenshot({path:resolve(proof,'yard-player-'+label+'.png')});
  };
  const open=params=>page.goto(new URL('?'+new URLSearchParams(params),base).href);
  const hp=async (p,e)=>{
    await page.waitForFunction(([p,e])=>document.querySelector('#warden').max===p&&
      document.querySelector('#crab').max===e,[p,e]);
  };
  const ready=async (p,e)=>{
    console.log('Loading',p,'vs',e);
    await page.getByRole('button',{name:'Enter the yard'}).waitFor();
    await page.waitForFunction(([p,e])=>{
      const {dataset:d}=document.querySelector('#stage');
      return d.phase==='ready'&&d.player===p&&d.opponent===e;
    },[p,e]);
    assert.equal(await el('#player').inputValue(),p);
    assert.equal(await el('#opponent').inputValue(),e);
    assert.equal(await el('#player-name').textContent(),name(p));
    assert.equal(await el('#foe-name').textContent(),name(e));
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  };
  const clip=async (logical,motion=logical)=>{
    await page.waitForFunction(([logical,motion])=>{
      const d=document.querySelector('#stage').dataset;
      return d.phase==='playing'&&d.playerClip===logical&&d.playerMotion===motion;
    },[logical,motion]);
  };
  if(!mobile){
    await open({player:boss,opponent:beast,tier:2,region:'Cinderward'});
    await ready(boss,beast);
    const options=id=>el(id+' option').evaluateAll(nodes=>nodes.map(n=>n.value).sort());
    const roster=['knucklelatch','vesper-cant',...Object.keys(marchOpponents)];
    assert.deepEqual(await options('#opponent'),roster.sort());
    assert.deepEqual(await options('#player'),[warden,...roster].sort());
    assert(await el('#player-region').isHidden());
    assert.equal(await el('#region').inputValue(),'Cinderward');
    const enemy=battleStats(beast,{tier:2});
    const caster=battleStats(boss,{controlled:true});
    await hp(caster.hp,enemy.hp);
    await capture('boss');
    await act('#start');
    await page.keyboard.press('Space');
    await clip('Attack');
    await page.waitForFunction(()=>document.querySelector('#crab').value<document.querySelector('#crab').max);
    assert.equal(await el('#crab').evaluate(n=>n.value),enemy.hp-caster.damage);
    await capture('boss-hit');

    // Swap the two actors via a mirror, then reverse their tier and region controls.
    await select('#player',beast);
    await ready(beast,beast);
    await hp(battleStats(beast).hp,enemy.hp);
    await select('#opponent',boss);
    await ready(beast,boss);
    await select('#player-region','Cinderward');
    await select('#player-tier',2);
    await select('#tier',4);
    await ready(beast,boss);
    await hp(enemy.hp,battleStats(boss,{tier:4}).hp);
    assert(await el('#region').isHidden());
    const params=new URL(page.url()).searchParams;
    assert.equal(params.get('player'),beast);
    assert.equal(params.get('player-region'),'Cinderward');
    assert.equal(params.get('player-tier'),'2');
    assert.equal(params.get('tier'),'4');
    assert(!params.has('region'));
    await page.reload();
    await ready(beast,boss);
    await hp(enemy.hp,battleStats(boss,{tier:4}).hp);
    assert.equal(await el('#player-region').inputValue(),'Cinderward');
    await capture('beast');
    await act('#start');
    await page.keyboard.press('Shift');
    await clip('Dodge','Move');
    await capture('evade');
    await open({opponent:boss});
    await ready(beast,boss);
    await open({player:warden,opponent:boss});
    await ready(warden,boss);
    await act('#start');
    await page.keyboard.press('Shift');
    await clip('Dodge');
  }else{
    // Seed one legitimate rank in a fresh context. Reload must use the edited save.
    await page.addInitScript(()=>{
      const key='hollow-march:yard-growth:v1:perrin_lark';
      if(!localStorage.getItem(key))localStorage.setItem(key,JSON.stringify({earned:120,growth:{}}));
    });
    await open({player:smith,opponent:smith});
    await ready(smith,smith);
    await hp(100,100);
    await act('#growth');
    await act('[data-up=vigor]');
    await hp(104,100);
    await act('#practice-mode');
    await el('[data-practice=vigor]').fill('14');
    await hp(116,100);
    await act('#earned-mode');
    await hp(104,100);
    await act('#yard-growth button[type=submit]');
    for(const [side,head] of [['player','chalk'],['enemy','epitaph']]){
      await act('#wardrobe button');
      await select('#yard-gear [name=wearer]',side+':'+smith);
      await select('#yard-gear [name=head]',head);
      await act('#yard-gear .equip');
    }
    await hp(107,113);
    await page.reload();
    await ready(smith,smith);
    await hp(107,113);
    await capture('mirror-mobile');
    await act('#start');
    await act('[data-act=attack]');
    await clip('Attack');
    assert(await el('#growth').isDisabled());
    await select('#player',warden);
    await ready(warden,smith);
    await hp(100,113);
    await select('#player',smith);
    await ready(smith,smith);
    await hp(107,113);
  }
  assert.deepEqual(errors,[]);
  await page.close();
  console.log(mobile?'Mobile player gear, independent mirror and growth passed.':'Player swaps, roster parity, beast and boss tiers, impact, dodge and persistence passed.');
}

try{
  if(!process.argv.includes('--mobile'))await check(false);
  if(!process.argv.includes('--desktop'))await check(true);
}finally{await browser.close();}
