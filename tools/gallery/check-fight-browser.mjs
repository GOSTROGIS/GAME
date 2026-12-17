import assert from 'node:assert/strict';
import { chromium } from 'playwright';
// A software-rendered yard can take several minutes per bout on shared hosts.
const timeout=Number(process.env.YARD_TEST_TIMEOUT_MS??90000);
assert(Number.isFinite(timeout)&&timeout>0);
const base=process.argv[2],browser=await chromium.launch({executablePath:process.env.CHROME_PATH||undefined,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{
  for(const mobile of [false,true]){
    const page=await browser.newPage({viewport:mobile?{width:390,height:844}:{width:1160,height:850},deviceScaleFactor:Number(process.env.YARD_TEST_SCALE??1),hasTouch:mobile});
    page.setDefaultTimeout(timeout);
    const witnesses=[];
    page.on('request',request=>{
      const file=new URL(request.url()).pathname.split('/').pop();
      if(['orrin-wake.glb','sister-sile.glb'].includes(file))witnesses.push(file);
    });
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto(new URL('fight/',base).href);const start=page.getByRole('button',{name:'Enter the yard'});
    await start.waitFor({timeout});await start.click();
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.phase==='playing');
    if(mobile)await page.getByRole('button',{name:/\bEvade\b/}).tap();
    else await page.keyboard.press('Shift');
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.warden==='Dodge');
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.warden==='Idle');
    if(mobile){
      const right=page.getByRole('button',{name:'Move right'});await right.scrollIntoViewIfNeeded();const bounds=await right.boundingBox();assert(bounds);
      const cdp=await page.context().newCDPSession(page);
      await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:bounds.x+bounds.width/2,y:bounds.y+bounds.height/2}]});
      await page.waitForFunction(()=>document.querySelector('#stage').dataset.warden==='Move');
      await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    }else{
      await page.keyboard.down('KeyD');await page.waitForFunction(()=>document.querySelector('#stage').dataset.warden==='Move');
      await page.keyboard.up('KeyD');
    }
    // A strike can be lost to a hit that lands first, so keep asking until
    // the Warden swings, as a player would.
    const strike=mobile?()=>page.getByRole('button',{name:/\bStrike\b/}).tap():()=>page.keyboard.press('Space');
    const until=Date.now()+timeout;
    while(await page.evaluate(()=>document.querySelector('#stage').dataset.warden)!=='Attack'){
      assert(Date.now()<until,'the Warden never struck');
      await strike();await page.waitForTimeout(250);
    }
    if(process.env.GALLERY_SCREENSHOT_DIR)await page.screenshot({path:process.env.GALLERY_SCREENSHOT_DIR+'/sill-yard-'+(mobile?'mobile':'desktop')+'.png'});
    await page.getByRole('button',{name:'Pause',exact:true}).click();
    await page.getByRole('button',{name:'Resume fight'}).waitFor();
    await page.getByRole('button',{name:'Resume fight'}).click();
    await page.waitForFunction(()=>document.querySelector('#warden').value<100,{},{timeout});
    await page.getByRole('button',{name:'Restart fight'}).click();
    await page.waitForFunction(()=>document.querySelector('#warden').value===100&&document.querySelector('#crab').value===115);
    assert.deepEqual(witnesses,[]);
    await page.selectOption('#opponent','vesper-cant');await page.getByRole('button',{name:'Enter the yard'}).click();
    await page.waitForFunction(()=>document.querySelector('#stage').dataset.opponent==='vesper-cant'&&document.querySelector('#crab').max===138);
    assert.deepEqual(witnesses.sort(),['orrin-wake.glb','sister-sile.glb']);
    await page.waitForFunction(()=>document.querySelector('#cue').textContent.includes('Last Absolution'),{},{timeout});
    await page.waitForFunction(()=>document.querySelector('#warden').value===68,{},{timeout});
    await page.selectOption('#opponent','knucklelatch');
    await page.waitForFunction(()=>document.querySelector('#crab').value===115&&document.querySelector('#stage').dataset.phase==='ready');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(errors,[]);await page.close();
  }
  console.log('Desktop keyboard and mobile touch passed model loading, motion, attack, live damage, pause, resume, restart and layout.');
}finally{await browser.close();}
