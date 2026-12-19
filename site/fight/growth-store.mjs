import { disciplines } from './disciplines.mjs';
import { readMastery, victory } from './mastery.mjs';
import { attributes, battleStats, maxRank } from './stats.mjs';
import { progression, cost } from './growth.mjs';

// Award a win straight to a fighter's saved wallet, for pages without the
// Stats · Growth sheet (the dungeon). Same keys, same victory rules, same
// cap as growth.mjs, so a floor foe pays exactly what a duel would.
const saveKey='hollow-march:yard-growth:v1';
export const walletKey=id=>id==='bell-warden'?saveKey:saveKey+':'+id;

function read(storage,key){try{return JSON.parse(storage.getItem(key));}catch{return null;}}

export function awardVictory(storage,fighterId,opponent,{enemy,usage,region,dungeon,depth}={}){
  const practice=read(storage,saveKey+':practice:'+fighterId);
  if(practice?.active===true)return {gain:0,summary:'Practice · No rewards'};
  const saved=read(storage,walletKey(fighterId));
  const wallet=progression(saved);
  const mastery=readMastery(disciplines(fighterId),saved?.mastery);
  const base=battleStats(fighterId).attributes;
  const cap=attributes.reduce((sum,key)=>sum+maxRank-base[key],0);
  const reward=victory(mastery,{opponent,enemy,usage,region,dungeon,depth});
  const gain=Math.max(0,Math.min(cost(cap)-wallet.earned,reward.marks));
  try{storage.setItem(walletKey(fighterId),JSON.stringify({...wallet,earned:wallet.earned+gain,mastery:reward.next}));}
  catch{return {gain:0,summary:reward.summary+' · not saved'};}
  return {gain,summary:reward.summary};
}

// The earned growth a fighter brings into a dungeon. Practice builds bring
// nothing, matching awardVictory, which pays nothing in practice.
export function readGrowth(storage,fighterId){
  return progression(read(storage,walletKey(fighterId))).growth;
}

// Pay marks straight into a fighter's wallet, as a quest reward. Same cap as
// a victory. Practice builds earn nothing here either.
export function grantMarks(storage,fighterId,marks){
  if(!(marks>0))return 0;
  const practice=read(storage,saveKey+':practice:'+fighterId);
  if(practice?.active===true)return 0;
  const saved=read(storage,walletKey(fighterId));
  const wallet=progression(saved);
  const base=battleStats(fighterId).attributes;
  const cap=attributes.reduce((sum,key)=>sum+maxRank-base[key],0);
  const gain=Math.max(0,Math.min(cost(cap)-wallet.earned,Math.floor(marks)));
  try{storage.setItem(walletKey(fighterId),JSON.stringify({...(saved??{}),...wallet,earned:wallet.earned+gain}));}catch{return 0;}
  return gain;
}
