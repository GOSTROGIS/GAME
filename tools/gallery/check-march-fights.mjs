// Pass the gallery root URL. Optionally mirror actor-production locally to
// avoid downloading the whole roster repeatedly on a development machine.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { chromium } from 'playwright';
import { marchOpponents } from '../../site/fight/march-opponents.mjs';
import { battleStats } from '../../site/fight/stats.mjs';

const base=process.argv[2];
const local=process.env.ACTOR_PRODUCTION;
const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']
});
try {
  for(const mobile of [false,true]){
    const page=await browser.newPage({
      viewport:mobile?{width:390,height:844}:{width:1100,height:768},
      deviceScaleFactor:Number(process.env.YARD_TEST_SCALE??1), hasTouch:mobile
    });
    page.setDefaultTimeout(120000);
    const errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.on('console',message=>{
      if(message.type()==='error'&&/shader|WebGL/i.test(message.text()))errors.push(message.text());
    });
    if(local){
      for(const {url} of Object.values(marchOpponents)){
        await page.route(url,r=>r.fulfill({
          path:resolve(local,url.split('/actor-production/')[1]),
          headers:{'access-control-allow-origin':'*'}
        }));
      }
    }
    const first=mobile?'alma_tern':'cinder_snout';
    const path='fight/?opponent='+first+(mobile?'':'&region=Cinderward&tier=3');
    const ready=page.getByRole('button',{name:'Enter the yard'});
    const capture=async label=>{
      const dir=process.env.GALLERY_SCREENSHOT_DIR;
      if(dir)await page.screenshot({path:resolve(dir,'yard-'+label+'.png')});
    };
    const loaded=async id=>{
      await ready.waitFor();
      await page.waitForFunction(key=>document.querySelector('#stage').dataset.opponent===key,id);
      assert.equal(await page.locator('#foe-name').textContent(),marchOpponents[id].name);
      assert.equal(await page.locator('#variants').isVisible(),!!battleStats(id).anatomy);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    };
    await page.goto(new URL(path,base).href);
    await loaded(first);
    assert.deepEqual(await page.locator('optgroup option').evaluateAll(nodes=>nodes.map(n=>n.value).sort()),Object.keys(marchOpponents).sort());
    if(!mobile){
      assert.equal(await page.locator('#region').inputValue(),'Cinderward');
      assert.equal(await page.locator('#tier').inputValue(),'3');
      assert.equal(await page.locator('#crab').evaluate(el=>el.max),battleStats(first,{tier:3}).hp);
    }
    await capture(first);
    if(mobile)await ready.tap();else await ready.click();
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.enemy==='Attack');
    await capture(first+'-attack');
    await page.waitForFunction(()=>document.querySelector('#warden').value<100);
    assert.equal(await page.locator('#warden').evaluate(el=>el.value),100-battleStats(first,{tier:mobile?1:3}).damage);
    const ids=process.argv.includes('--all')&&!mobile?Object.keys(marchOpponents):['bodil_knell'];
    for(const id of ids){
      await page.selectOption('#opponent',id);
      await loaded(id);
      await capture(id+(mobile?'-mobile':'-selected'));
      console.log('Ready',id);
    }
    await page.selectOption('#opponent','knucklelatch');
    await ready.waitFor();
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(mobile?'Mobile':'Desktop','passed March combat, remote model verification and roster switching.');
  }
} finally {
  await browser.close();
}
