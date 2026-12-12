import assert from 'node:assert/strict';
import { chromium } from 'playwright';
const url=process.argv[2];
if(!url)throw Error('Usage: node check-model-browser.mjs MODEL_GALLERY_URL');
const browser=await chromium.launch({executablePath:process.env.ACTOR_REVIEW_BROWSER||undefined,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
  const page=await browser.newPage({viewport:{width:390,height:820}});
  await page.goto(url,{waitUntil:'domcontentloaded'});
  const cards=page.locator('[data-model-card]');
  const manifest=await (await page.request.get(new URL('../manifest.json',page.url()).href)).json();
  assert.equal(await cards.count(),manifest.models);
  assert.equal(await page.locator('[data-spoiler="1"]:visible').count(),0);
  await page.locator('#model-spoilers').check();
  const studio=page.locator('[data-model-card][data-studio="1"]');
  if(await studio.count()){
    await page.locator('#model-review').selectOption('studio');
    assert.equal(await page.locator('[data-model-card]:visible').count(),await studio.count());
    assert.equal(new URL(page.url()).searchParams.get('review'),'studio');
    assert.match(await studio.first().getByRole('link',{name:'Render commit'}).getAttribute('href'),/github\.com\/GOSTROGIS\/GAME\/commit\/[0-9a-f]{40}$/);
    await page.locator('#model-review').selectOption('');
  }
  await page.locator('#model-family').selectOption('reed_coven');
  assert.equal(await page.locator('[data-model-card]:visible').count(),10);
  await page.locator('#model-search').fill('charm mite');
  const card=page.locator('[data-model-card]:visible');
  assert.equal(await card.count(),1);
  const pair=card.locator('.actor-comparison img');
  assert.equal(await pair.count(),2);
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:820});
    const [left,right]=await pair.evaluateAll(async images=>Promise.all(images.map(async im=>{
      await im.decode();
      const {x,y,right,width}=im.getBoundingClientRect();
      return {x,y,right,width,src:im.currentSrc};
    })));
    assert(left.width>120 && right.width>120 && left.right<=right.x && Math.abs(left.y-right.y)<2 && left.src!==right.src,'Concept and 3D render must be distinct, visible and beside one another');
  }
  await page.setViewportSize({width:390,height:820});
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
  await page.getByText('0 of '+manifest.models+' models').waitFor();
  await page.locator('#model-family').selectOption('');
  await page.locator('#model-search').fill('Cairn Rack');
  await page.locator('[data-key="bestiary/cairn_rack"] [data-open-model]').click();
  const clips=dialog.getByRole('combobox',{name:'Animation'});
  await clips.waitFor({timeout:90000});
  assert.deepEqual((await clips.locator('option').allTextContents()).sort(),['Attack','Hit','Idle','Move','Victory','Yield']);
  await clips.selectOption({label:'Attack'});
  const slider=dialog.getByRole('slider',{name:'Animation time'});
  const windup=await canvas.screenshot();
  await slider.focus();await page.keyboard.press('End');
  assert.equal(await slider.inputValue(),await slider.getAttribute('max'));
  await page.keyboard.press('ArrowLeft');
  await slider.evaluate(el=>{el.value=String(Number(el.max)*.63);el.dispatchEvent(new Event('input'));});
  assert(!(await canvas.screenshot()).equals(windup),'Seeking must change the pose');
  await clips.selectOption({label:'Move'});
  assert.equal(await slider.inputValue(),'0');
  await dialog.getByRole('button',{name:'Play',exact:true}).click();
  await page.waitForFunction(()=>document.querySelector('.model-playback input').valueAsNumber>0);
  await dialog.getByRole('button',{name:'Pause',exact:true}).click();
  const paused=await slider.inputValue();
  await dialog.getByRole('button',{name:'Rotate left'}).click();
  assert.equal(await slider.inputValue(),paused);
  assert(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth+1),'Animation controls overflow');
  await page.keyboard.press('Escape');
  await clips.waitFor({state:'detached'});
  console.log(manifest.models+' cards, spoiler control, 10 Reed Coven members, search, thumbnail decode, verified GLB loading, WebGL rotation, Escape focus restoration, animation controls and 390px layout passed');
}finally{await browser.close();}

