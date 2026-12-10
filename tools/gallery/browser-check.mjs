import { chromium } from 'playwright';

const base = process.env.GALLERY_URL || 'http://127.0.0.1:4174/GAME/';
const executablePath = process.env.CHROME_PATH || (process.platform === 'win32' ? 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' : undefined);
const browser = await chromium.launch({headless:true,...(executablePath?{executablePath}:{})});
try {
  for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
    const page=await browser.newPage({viewport});
    const errors=[];
    page.on('pageerror',x=>errors.push(x.message));
    await page.goto(base,{waitUntil:'networkidle'});
    if(await page.locator('h1').textContent()!=='The Hollow March')throw Error('Home heading missing');
    if(await page.locator('img').count()<5)throw Error('Home art missing');
    await page.locator('img').first().scrollIntoViewIfNeeded();
    if(!await page.locator('img').first().evaluate(img=>img.complete&&img.naturalWidth>0))throw Error('Home image failed to load');
    if(await page.locator('.feature').count()!==3)throw Error('Blender scene studies missing');
    if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error(`Horizontal overflow at ${viewport.width}px`);
    await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:`${process.env.GALLERY_SCREENSHOT_DIR||'.'}/gallery-home-${viewport.width}.png`,fullPage:false});
    await page.goto(base+'characters/',{waitUntil:'networkidle'});
    await page.locator('input[data-search]').fill('Teth Varo');
    if(await page.locator('[data-card]:visible').count()!==1)throw Error(`Character search did not isolate Teth Varo: ${await page.locator('[data-card]:visible').count()} visible`);
    await page.locator('[data-card]:visible').click();
    if(!(await page.locator('h1').textContent()).includes('Teth Varo'))throw Error('Teth profile missing');
    await page.goto(base+'storyboard/',{waitUntil:'networkidle'});
    if(await page.locator('details.spoiler[open]').count())throw Error('Story spoilers default open');
    await page.locator('details.spoiler').first().locator('summary').first().click();
    if(!await page.locator('details.spoiler[open]').count())throw Error('Story spoiler cannot open');
    await page.goto(base+'bestiary/',{waitUntil:'networkidle'});
    await page.locator('input[data-search]').fill('Ash Husk');
    if(await page.locator('[data-card]:visible').count()!==1)throw Error('Bestiary search did not isolate Ash Husk');
    if(errors.length)throw Error(errors.join('; '));
    await page.screenshot({path:`${process.env.GALLERY_SCREENSHOT_DIR||'.'}/gallery-${viewport.width}.png`,fullPage:false});
    console.log(`Browser check passed at ${viewport.width}px`);
    await page.close();
  }
} finally { await browser.close(); }
