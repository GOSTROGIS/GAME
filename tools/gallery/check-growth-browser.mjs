import assert from 'node:assert/strict';
import {chromium} from 'playwright';
import {ownAllGear} from './browser-seed.mjs';

// Run against a gallery preview. Use a fresh context with a heavy outfit and
// no earned marks. A win should fund exactly one new rank.
const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']
});
try {
  const page=await browser.newPage({viewport:{width:375,height:744},deviceScaleFactor:.38});
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  page.setDefaultTimeout(120000);
  await ownAllGear(page);
  await page.addInitScript(()=>localStorage.setItem('hollow-march:wardrobe:v1:bell-warden',
    JSON.stringify({head:'vigil',shoulders:'vestry',wrists:'tide'})));
  await page.goto(new URL('fight/',process.argv[2]).href);
  await page.getByRole('button',{name:'Enter the yard'}).waitFor();
  const growth=page.locator('#growth');
  const hp=page.locator('#warden-v');
  const balance=page.locator('#balance');
  assert.equal(await hp.textContent(),'118 / 118');

  // Queue the ordinary strike key on each rendered frame. The game's own
  // recovery, range, stamina and input gates decide when the strike starts.
  await page.evaluate(()=>{
    const stage=document.getElementById('stage');
    function attack(){
      if(['lost','won'].includes(stage.dataset.phase))return;
      stage.dispatchEvent(new KeyboardEvent('keydown',{bubbles:true,code:'Space'}));
      requestAnimationFrame(attack);
    }
    document.getElementById('start').click();
    requestAnimationFrame(attack);
  });
  await page.waitForFunction(()=>document.querySelector('#stage').dataset.phase==='playing');
  assert(await growth.isDisabled());
  await page.getByRole('button',{name:'Fight again'}).waitFor({timeout:450000});
  assert.equal(await page.locator('#stage').getAttribute('data-phase'),'won');
  assert.match(await page.locator('#brief').textContent(),/120 marks/);
  await growth.click();
  assert.equal(await balance.textContent(),'Level 1 · 120 marks · 100 for next rank');
  await page.locator('[data-up=vigor]').click();
  assert.equal(await page.locator('[data-rank=vigor]').textContent(),'11');
  assert.equal(await balance.textContent(),'Level 2 · 20 marks · 105 for next rank');
  assert.equal(await hp.textContent(),'122 / 122');
  assert(await page.locator('[data-up=strength]').isDisabled());
  assert(await page.locator('#yard-growth').evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await page.reload();
  // Read the sheet once the yard has fitted the outfit, as on first load.
  await page.getByRole('button',{name:'Enter the yard'}).waitFor();
  await growth.click();
  assert.equal(await hp.textContent(),'122 / 122');
  await page.locator('[data-down=vigor]').click();
  await page.locator('[data-up=strength]').click();
  assert.equal(await hp.textContent(),'118 / 118');
  assert.equal(await page.locator('.comparison strong').nth(1).textContent(),'33');
  assert.deepEqual(errors,[]);
  console.log('Victory marks, phase lock, rank purchase, persistence, refund and gear stacking passed.');
}finally{
  await browser.close();
}
