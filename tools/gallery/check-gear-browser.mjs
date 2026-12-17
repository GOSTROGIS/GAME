import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { ownAllGear } from './browser-seed.mjs';

const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']
});
try{
  for(const mobile of [false,true]){
    const page=await browser.newPage({
      viewport:mobile?{width:375,height:740}:{width:1160,height:850},
      hasTouch:mobile
    });
    const errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.setDefaultTimeout(90000);
    await ownAllGear(page);
    await page.goto(new URL('fight/',process.argv[2]).href);
    const gear=page.getByRole('button',{name:'Gear',exact:true});
    const dialog=page.locator('#yard-gear');
    const act=locator=>mobile?locator.tap():locator.click();
    const view=()=>dialog.locator('canvas').screenshot();
    const hp=async n=>page.waitForFunction(value=>document.querySelector('#warden').max===value,n);
    const pieces=mobile?['reed','alder','thread']:['vigil','vestry','tide'];
    const target=mobile?99:118;
    await act(gear);
    const start=await view();
    for(const [i,slot] of ['head','shoulders','wrists'].entries()){
      await dialog.locator('select[name='+slot+']').selectOption(pieces[i]);
    }
    const equipped=await view();
    assert(!start.equals(equipped));
    await act(dialog.getByRole('button',{name:'Turn left'}));
    assert(!equipped.equals(await view()));
    assert(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
    if(!mobile) assert.match(await dialog.innerText(),/Over the load limit/);
    await act(dialog.getByRole('button',{name:'Equip'}));
    await hp(target);
    await page.reload();
    await act(gear);
    await hp(target);
    assert.equal(await dialog.locator('[name=head]').inputValue(),pieces[0]);
    await act(dialog.getByText('Restore original outfit'));
    await act(dialog.getByText('Cancel'));
    await hp(target);
    await act(page.getByRole('button',{name:'Enter the yard'}));
    await page.waitForFunction(()=>document.querySelector('#wardrobe button').disabled);
    await act(page.getByRole('button',{name:'Pause'}));
    assert(await gear.isDisabled());
    await page.selectOption('#opponent','vesper-cant');
    await act(gear);
    await act(dialog.getByText('Restore original outfit'));
    await act(dialog.getByRole('button',{name:'Equip'}));
    await hp(100);
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(mobile?'Mobile':'Desktop','preview, turn, equip, reload, cancel, lock and restore passed.');
  }
}finally{await browser.close();}
