// Run against the built gallery. Capture the real wardrobe preview of each outfit.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {mkdir,writeFile} from 'node:fs/promises';
import {chromium} from 'playwright';
import {slots,bonuses} from '../../site/fight/gear.mjs';
import {battleStats} from '../../site/fight/stats.mjs';
import {protection} from '../../site/fight/armour.mjs';
import {ownAllGear} from './browser-seed.mjs';

const [url,images]=process.argv.slice(2);
if(!url)throw Error('Pass gallery root URL and optionally a screenshot folder.');
if(images)await mkdir(images,{recursive:true});
const browser=await chromium.launch({
  executablePath:process.env.CHROME_PATH||undefined,
  args:['--enable-unsafe-swiftshader','--use-angle=swiftshader']
});
try{
  const page=await browser.newPage({viewport:{width:1160,height:850}});
  page.setDefaultTimeout(120000);
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  await ownAllGear(page);
  await page.goto(new URL('fight/?player=bell-warden',url).href);
  const gear=page.getByRole('button',{name:'Gear',exact:true});
  const dialog=page.locator('#yard-gear');
  await gear.click();
  const previews=new Set();
  // Walk a reflected grid so exactly one slot changes between neighboring outfits.
  let outfits=[{}];
  for(const {key,items} of slots){
    const prefix=outfits;
    outfits=items.flatMap(({id},i)=>(i%2?[...prefix].reverse():prefix).map(o=>({...o,[key]:id})));
  }
  // The panel opens on the saved outfit, so the first combination sets every slot.
  let current={};
  for(const outfit of outfits){
    for(const {key} of slots){
      if(current[key]!==outfit[key])await dialog.locator('[name='+key+']').selectOption(outfit[key]);
    }
    current=outfit;
    // The panel shows the eight stats the armour types change: the four
    // fight numbers, then stamina, poise and both resists.
    const gearBonus=protection(outfit,'bell-warden');
    const expected=battleStats('bell-warden',{gear:gearBonus});
    const actual=await dialog.locator('.gear-stats span').allTextContents();
    assert.deepEqual(actual,[expected.hp,expected.damage,expected.speed,expected.weight+' / '+expected.loadLimit,
      expected.stamina,expected.poise,Math.round(gearBonus.physicalResist*100)+'%',Math.round(gearBonus.magicResist*100)+'%'].map(String));
    const screenshot=await dialog.locator('canvas').screenshot();
    const name=Object.values(outfit).join('-');
    if(images)await writeFile(images+'/'+name+'.png',screenshot);
    const hash=createHash('sha256').update(screenshot).digest('hex');
    assert(!previews.has(hash),'Repeated outfit image '+name);
    previews.add(hash);
    console.log(name,actual.join(' '),hash.slice(0,12));
  }
  assert.equal(previews.size,27);
  assert.deepEqual(errors,[]);
  console.log('All 27 Bell Warden previews distinct and correctly costed.');
}finally{
  await browser.close();
}
