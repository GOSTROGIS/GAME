// The pedlar's stall: the day's artifacts for sale. Every player sees the
// same stock, and a buyer gets exactly the artifact shown. Payment goes
// through the store the game was bought from, so on the web the stall shows
// its wares and does not sell.
import { dailyStock } from '../catalogue/artifact.mjs';
import { createArtifactViewer } from '../catalogue/render.mjs';
import { artifactsOf } from '../artifacts.mjs';

const rarityName={common:'Common',uncommon:'Uncommon',rare:'Rare',epic:'Epic',mythic:'Mythic',relic:'Relic'};
const attributeName={vigor:'Vigor',endurance:'Endurance',strength:'Strength',dexterity:'Dexterity',resolve:'Resolve',focus:'Focus'};
const reach={self:'its bearer',partners:'partners',party:'the party'};

// Prices are set later. Until a store answers for a platform, nothing sells.
export const storefront=Object.freeze({open:false,note:'Purchases open with the Steam and Xbox releases. Prices are set there.'});

export function createShop({dialog,save,wearer,today=()=>new Date().toISOString().slice(0,10)}){
  const $=sel=>dialog.querySelector(sel);
  let stock=[],chosen=0,viewer=null;
  function list(){
    const box=$('.shop-list');box.replaceChildren();
    stock.forEach((a,i)=>{
      const row=document.createElement('div');
      row.setAttribute('role','option');row.tabIndex=0;row.className='rarity-'+a.rarity;
      row.setAttribute('aria-selected',String(i===chosen));
      const name=document.createElement('span');name.textContent=a.name;
      const meta=document.createElement('span');
      meta.textContent=rarityName[a.rarity]+(artifactsOf(save,wearer).owned.includes(a.id)?' · yours':'');
      row.append(name,meta);
      row.onclick=()=>{chosen=i;draw();};
      row.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();row.click();}};
      box.append(row);
    });
  }
  function detail(){
    const a=stock[chosen];
    viewer??=createArtifactViewer($('.artifact-view'));
    viewer.show(a);
    $('.shop-rarity').textContent=rarityName[a.rarity]+' · '+a.id;
    $('.shop-name').textContent=a.name;
    $('.shop-text').textContent=a.description;
    $('.shop-perks').textContent=a.perks.map(p=>attributeName[p.attribute]+' +'+p.ranks.toLocaleString()).join(' · ')
      +(a.effect.kind==='none'?'':' · '+a.effect.id+' on '+reach[a.effect.target]);
    $('.shop-price').textContent='Price to be set';
    const buy=$('.shop-buy');
    buy.disabled=!storefront.open;
    $('.shop-note').textContent=storefront.open?'':storefront.note;
  }
  function draw(){list();detail();}
  $('.shop-done').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>{if(!dialog.open)viewer?.stop();});
  return {
    open(){
      const day=today();
      stock=dailyStock(day);
      $('.shop-day').textContent='Stock for '+day+' · the same for every traveller';
      chosen=Math.min(chosen,stock.length-1);
      draw();dialog.showModal();
      dialog.querySelector('[aria-selected=true]')?.focus();
    },
    get stock(){return stock;}
  };
}
