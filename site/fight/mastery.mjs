// A track stores lifetime XP, never a second independently mutable earned level.
// Level 2 costs 100. Each step adds 4 XP, plus a quadratic term at higher
// levels. Binary search handles a first clear that grants several levels.
export const skillCap=9999;
export function threshold(level){
  const n=level-1;
  return 100*n+2*n*(n-1)+Math.floor(n*n*n/300);
}
const ceiling=threshold(skillCap);
export function skillLevel(xp){
  let low=1,high=skillCap;
  while(low<high){
    const mid=Math.ceil((low+high)/2);
    if(threshold(mid)<=xp) low=mid;
    else high=mid-1;
  }
  return low;
}

const validId=id=>typeof id==='string'&&/^[a-zA-Z0-9_./ -]{1,128}$/.test(id);
const counter=n=>Number.isSafeInteger(n)&&n>0?n:0;
const ids=values=>Array.isArray(values)?[...new Set(values.filter(validId))]:[];

export function readMastery(keys,saved){
  return {
    xp:Object.fromEntries(keys.map(key=>[key,Math.min(ceiling,counter(saved?.xp?.[key]))])),
    victories:counter(saved?.victories),
    foes:ids(saved?.foes),
    regions:ids(saved?.regions),
    floors:ids(saved?.floors)
  };
}

export function levels({xp},practice){
  return Object.fromEntries(Object.entries(xp).map(([key,value])=>{
    const override=practice?.[key];
    return [key,Number.isInteger(override)&&override>=1&&override<=skillCap?override:skillLevel(value)];
  }));
}

// A dungeon can provide a stable slug and a one-based floor. Only a floor
// guardian counts for the floor's first clear. A rematch never repeats it.
export function victory(record,{opponent,enemy,usage,region,dungeon,depth}){
  const tier=Math.min(4,counter(enemy?.tier)||1);
  const boss=enemy?.group==='bosses';
  const floor=validId(dungeon)&&dungeon.length<=120&&counter(depth)&&depth<=999?dungeon+'/'+depth:null;
  const first=validId(opponent)&&!record.foes.includes(opponent);
  const frontier=validId(region)&&region!=='original'&&!record.regions.includes(region);
  const cleared=boss&&floor&&!record.floors.includes(floor);
  const next={
    xp:{...record.xp},
    victories:Math.min(Number.MAX_SAFE_INTEGER,record.victories+1),
    foes:first?[...record.foes,opponent]:record.foes,
    regions:frontier?[...record.regions,region]:record.regions,
    floors:cleared?[...record.floors,floor]:record.floors
  };

  // Use the authored challenge, never the player's current allocation or
  // equipment (both can be freely changed). Match old tier-one mark awards.
  const training=Math.min(998,Math.max(0,counter(enemy?.level)-1));
  const challenge=100+25*(tier-1)+Math.min(100,training*2)+(boss?75:0);
  const depthBonus=floor?Math.min(999,depth):0;
  const marks=(opponent==='vesper-cant'?160:120)+30*(tier-1)+(boss?90:0)
    +training*2+depthBonus*4+(cleared?200:0);
  const pool=Math.round((challenge+depthBonus)*(1+(first ? .5 : 0)+(frontier ? .25 : 0)+(cleared?1:0)));

  // Split one pool by actual damage. Largest remainders keep the total
  // exact. A capped discipline cannot transfer its share to an untrained one.
  const shares=[];
  for(const key of Object.keys(record.xp)){
    const damage=usage?.[key];
    if(Number.isFinite(damage)&&damage>0) shares.push({key,damage:Math.min(damage,Number.MAX_SAFE_INTEGER)});
  }
  const total=shares.reduce((sum,row)=>sum+row.damage,0);
  let left=pool;
  for(const row of shares){
    const share=pool*row.damage/total;
    row.amount=Math.floor(share);
    row.remainder=share-row.amount;
    left-=row.amount;
  }
  shares.sort((a,b)=>b.remainder-a.remainder);
  const rewards=[];
  if(cleared) rewards.push('Floor cleared');
  else if(first) rewards.push('First clear');
  if(frontier) rewards.push('New region');
  for(const [index,{key,amount}] of shares.entries()){
    const before=record.xp[key];
    const gain=Math.min(ceiling-before,amount+(index<left?1:0));
    if(!gain) continue;
    next.xp[key]+=gain;
    const rank=skillLevel(next.xp[key]);
    rewards.push(key[0].toUpperCase()+key.slice(1)+' +'+gain+' XP'+(rank>skillLevel(before)?' → '+rank:''));
  }
  return {next,marks,summary:rewards.join(' · ')};
}
