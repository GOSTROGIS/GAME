import assert from 'node:assert/strict';
import { chromium } from 'playwright';
const url=process.argv[2];
if(!url)throw Error('Usage: node check-model-browser.mjs MODEL_GALLERY_URL');
const browser=await chromium.launch({executablePath:process.env.ACTOR_REVIEW_BROWSER||undefined,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
  const page=await browser.newPage({viewport:{width:390,height:820}});
  await page.goto(url,{waitUntil:'domcontentloaded'});
  const cards=page.locator('[data-model-card]');
  assert.equal(await cards.count(),298);
  assert.equal(await page.locator('[data-spoiler="1"]:visible').count(),0);
  await page.locator('#model-spoilers').check();
  await page.locator('#model-family').selectOption('reed_coven');
  assert.equal(await page.locator('[data-model-card]:visible').count(),10);
  await page.locator('#model-search').fill('charm mite');
  const card=page.locator('[data-model-card]:visible');
  assert.equal(await card.count(),1);
  await card.getByRole('img').evaluate(im=>im.decode());
  const sheetUrl=await card.getByRole('link',{name:'Four Blender views'}).getAttribute('href');
  assert(await page.evaluate(async path=>{
    const image=new Image();image.src=path;await image.decode();
    return image.naturalWidth===960 && image.naturalHeight===1048;
  },sheetUrl),'Four Blender views must load at inspection resolution');
  const button=card.getByRole('button',{name:'View in 3D'});
  await button.focus();await page.keyboard.press('Enter');
  const dialog=page.getByRole('dialog');
  await dialog.getByText('Drag to orbit. Scroll or pinch to zoom.').waitFor({timeout:90000});
  const canvas=dialog.locator('canvas');
  const before=await canvas.screenshot();
  await dialog.getByRole('button',{name:'Rotate right'}).click();
  const after=await canvas.screenshot();assert(!before.equals(after),'Camera rotation must change the rendered canvas');
  await page.keyboard.press('Escape');await dialog.waitFor({state:'hidden'});
  assert(await button.evaluate(b=>document.activeElement===b),'Close must restore keyboard focus');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Mobile page overflow');
  await page.locator('#model-search').fill('No such creature');
  await page.getByText('0 of 298 models').waitFor();
  console.log('298 cards, spoiler control, 10 Reed Coven members, search, thumbnail decode, verified GLB loading, WebGL rotation, Escape focus restoration and 390px layout passed');
}finally{await browser.close();}

