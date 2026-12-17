import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { ownAllGear } from './browser-seed.mjs';
import { opponents } from '../../site/fight/encounter.mjs';

const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']
});
try{
  const actors=[
    ['alma_tern',process.argv[3],['prove','quilt','sift'],['lintel','kiln','stoke'],112,121],
    ['joss_ell',process.argv[4],['oculus','estuary','ripple'],['tracery','chapel','rosette'],104,133],
    ['perrin_lark',process.argv[5],['chalk','tracing','rule'],['epitaph','pediment','type'],109,132],
    ['kell_oren',process.argv[6],['harvest','sheaf','haycord'],['crown','granary','tally'],113,134],
    ['mavis_latch',process.argv[7],['porter','valance','guest'],['wardkey','keep','knock'],116,136],
    ['aden_gull',process.argv[9],['plumes','unfastened','waxseal'],['daywheel','pavise','tideclock'],106,119],
    ['halric_penn',process.argv[8],['courier','waxcloth','dispatch'],['lockbox','letterplate','sealpress'],112,134]
  ];
  const selected=actors.filter(([actor])=>!process.env.YARD_TEST_ACTOR||actor===process.env.YARD_TEST_ACTOR);
  assert(selected.length,'Unknown YARD_TEST_ACTOR');
  for(const [actor,path,light,heavy,lightHp,heavyHp] of selected)for(const mobile of [false,true]){
    const page=await browser.newPage({
      viewport:mobile?{width:375,height:740}:{width:1160,height:850},
      hasTouch:mobile,deviceScaleFactor:Number(process.env.YARD_TEST_SCALE||1)
    });
    // Local fixtures still pass through the live fight's SHA-256 check.
    if(path)await page.route(opponents[actor].url,route=>route.fulfill({
      path,headers:{'Access-Control-Allow-Origin':'*'}
    }));
    const errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.on('console',msg=>{if(msg.text().includes('Gear unavailable')||msg.text().includes('preview unavailable'))errors.push(msg.text());});
    page.setDefaultTimeout(120000);
    await ownAllGear(page);
    await page.goto(new URL('fight/?opponent='+actor,process.argv[2]).href);
    const gear=page.getByRole('button',{name:'Gear',exact:true});
    const dialog=page.locator('#yard-gear');
    const act=locator=>mobile?locator.tap():locator.click();
    const slot=name=>dialog.locator('[name='+name+']');
    const ready=()=>page.getByRole('button',{name:'Enter the yard'}).waitFor();
    const hp=async (player,opponent)=>page.waitForFunction(([p,e])=>
      document.querySelector('#warden').max===p&&document.querySelector('#crab').max===e,[player,opponent]);
    const choices=mobile?light:heavy;
    const target=mobile?lightHp:heavyHp;
    await ready();
    await act(gear);
    await slot('head').selectOption('reed');
    await act(dialog.locator('.equip'));
    await hp(108,100);
    await act(gear);
    await slot('wearer').selectOption(actor);
    const view=()=>dialog.locator('canvas').screenshot();
    const start=await view();
    for(const [i,key] of ['head','shoulders','wrists'].entries())await slot(key).selectOption(choices[i]);
    const after=await view();
    assert(!start.equals(after));
    assert(await dialog.evaluate(d=>d.scrollWidth<=d.clientWidth+1));
    assert.match(await dialog.innerText(),new RegExp('100 → '+target));
    if(process.env.YARD_PROOF)await dialog.screenshot({path:process.env.YARD_PROOF+'/'+actor.split('_')[0]+'-'+(mobile?'mobile':'desktop')+'.png'});
    await act(dialog.getByRole('button',{name:'Turn right'}));
    assert(!after.equals(await view()));
    await act(dialog.locator('.equip'));
    await hp(108,target);
    await page.reload();
    await ready();
    await hp(108,target);
    await act(gear);
    assert.equal(await slot('head').inputValue(),'reed');
    await slot('wearer').selectOption(actor);
    assert.equal(await slot('head').inputValue(),choices[0]);
    await act(dialog.locator('.original'));
    await act(dialog.locator('.cancel'));
    await hp(108,target);
    await act(page.getByRole('button',{name:'Enter the yard'}));
    await page.waitForFunction(()=>document.querySelector('#wardrobe button').disabled);
    await act(page.getByRole('button',{name:'Pause'}));
    assert(await gear.isDisabled());
    await page.selectOption('#opponent','vesper-cant');
    await ready();
    await act(gear);
    assert.equal(await slot('wearer').locator('option').count(),2);
    await slot('wearer').selectOption('vesper-cant');
    assert.equal(await slot('head').inputValue(),'plain');
    await slot('wearer').selectOption('bell-warden');
    assert.equal(await slot('head').inputValue(),'reed');
    await act(dialog.locator('.cancel'));
    await page.selectOption('#opponent',actor);
    await ready();
    await hp(108,target);
    await act(gear);
    await slot('wearer').selectOption(actor);
    await act(dialog.locator('.original'));
    await act(dialog.locator('.equip'));
    await hp(108,100);
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(actor,mobile?'Mobile':'Desktop','passed both wearers, preview, rotation, equip, lock, persistence, cancellation, switch and reset.');
  }
}finally{await browser.close();}
