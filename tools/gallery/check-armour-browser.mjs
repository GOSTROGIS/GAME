import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { ownAllGear } from './browser-seed.mjs';

const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']
});
try{
  const page=await browser.newPage({viewport:{width:1160,height:850}});
  const errors=[];
  page.setDefaultTimeout(90000);
  page.on('pageerror',error=>errors.push(error.message));
  page.on('console',entry=>{
    if(/Shader Error|Gear unavailable|preview unavailable/.test(entry.text()))errors.push(entry.text());
  });
  await ownAllGear(page);
  await page.goto(new URL('fight/',process.argv[2]).href);
  const open=()=>page.getByRole('button',{name:'Gear',exact:true}).click();
  const sheet=page.locator('#yard-gear');
  const armour=sheet.locator('[name=armour]');
  const head=sheet.locator('[name=head]');
  await open();
  const views=new Set();
  for(const set of ['original','silk','mail','hide','plate']){
    await armour.selectOption(set);
    views.add((await sheet.locator('canvas').screenshot()).toString('base64'));
  }
  assert.equal(views.size,5);
  await head.selectOption('reed');
  assert.match(await sheet.innerText(),/0% → 23%/);
  await sheet.locator('.equip').click();
  await page.setViewportSize({width:375,height:740});
  await page.reload();
  await open();
  assert.equal(await armour.inputValue(),'plate');
  assert.equal(await head.inputValue(),'reed');
  assert(await sheet.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
  await sheet.locator('.original').click();
  assert.equal(await armour.inputValue(),'original');
  await sheet.locator('.cancel').click();
  await open();
  assert.equal(await armour.inputValue(),'plate');
  assert.deepEqual(errors,[]);
  console.log('Armour preview, save, restore, cancel and mobile layout passed');
}finally{
  await browser.close();
}
