// The artifacts a character owns and wears. The catalogue itself lives in catalogue/
// and is rebuilt from ids, so a save holds ids only.
import {artifact, numberOf, dropFor, artifactRanks, slots} from './catalogue/artifact.mjs';
import {handmadeArtifact,handmadeDrop} from './catalogue/handmade.mjs';

// Any artifact, procedural (P) or handmade (H), from its id.
export function artifactById(id){
  return typeof id==='string'&&id[0]==='H'?handmadeArtifact(id):artifact(numberOf(id));
}

export {artifact, slots};

export function isArtifactId(id){
  try{artifactById(id);return true;}catch{return false;}
}

// One character's artifacts, made on first use. Saves from before artifacts
// existed have none.
export function artifactsOf(save,fighterId){
  save.artifacts??={};
  return save.artifacts[fighterId]??={owned:[],equipped:[]};
}

export function checkArtifacts(all,known){
  if(!all||typeof all!=='object'||Array.isArray(all))return 'the artifacts are not an object';
  for(const [id,a] of Object.entries(all)){
    if(!known.has(id))return 'artifacts belong to an unknown character: '+id;
    const unique=list=>Array.isArray(list)&&new Set(list).size===list.length&&list.every(isArtifactId);
    if(!a||!unique(a.owned)||!unique(a.equipped))return 'the artifacts of '+id+' are malformed';
    if(a.equipped.length>slots)return id+' wears more than '+slots+' artifacts';
    if(a.equipped.some(x=>!a.owned.includes(x)))return id+' wears an artifact it does not own';
  }
  return null;
}

// The artifact a finished run gives. A run key names the floor and its seed,
// so the same run cannot be farmed twice for different drops.
// region: the floor's region, where its handmade artifacts are found.
// guaranteed: the last floor of a story route, which always gives one.
export function awardRun(save,fighterId,runKey,{region=null,guaranteed=false}={}){
  const held=partyArtifacts(save).map(h=>h.id);
  const found=(region&&handmadeDrop(runKey,region,held,{guaranteed}))||dropFor(runKey);
  const mine=artifactsOf(save,fighterId);
  const isNew=!mine.owned.includes(found.id);
  if(isNew)mine.owned.push(found.id);
  return {artifact:found,isNew};
}

export function equip(save,fighterId,artifactId){
  const mine=artifactsOf(save,fighterId);
  if(!mine.owned.includes(artifactId))throw Error('Not owned: '+artifactId);
  if(mine.equipped.includes(artifactId))return false;
  if(mine.equipped.length>=slots)throw RangeError('All '+slots+' artifact slots are full');
  mine.equipped.push(artifactId);
  return true;
}

export function unequip(save,fighterId,artifactId){
  const mine=artifactsOf(save,fighterId);
  const i=mine.equipped.indexOf(artifactId);
  if(i<0)return false;
  mine.equipped.splice(i,1);
  return true;
}

// The ranks a character's worn artifacts add, past the cap.
export function wornRanks(save,fighterId){
  return artifactRanks((save.artifacts?.[fighterId]?.equipped??[]).map(artifactById));
}

// The artifacts a character wears, built from their ids.
export function wornArtifacts(save,fighterId){
  return (save.artifacts?.[fighterId]?.equipped??[]).map(artifactById);
}

// Hand an artifact from one holder to another and put it on them. The player
// finds every artifact; a follower only ever holds one the player gave. If the
// new bearer has no free slot, nothing moves.
export function passArtifact(save,from,to,artifactId){
  if(from===to)return equip(save,to,artifactId);
  const giver=artifactsOf(save,from),taker=artifactsOf(save,to);
  if(!giver.owned.includes(artifactId))throw Error('Not owned: '+artifactId);
  if(taker.equipped.length>=slots)throw RangeError('All '+slots+' artifact slots are full');
  unequip(save,from,artifactId);
  giver.owned.splice(giver.owned.indexOf(artifactId),1);
  taker.owned.push(artifactId);
  taker.equipped.push(artifactId);
  return true;
}

// Every artifact the party holds, with who holds it and whether they wear it.
export function partyArtifacts(save){
  const out=[];
  for(const [holder,a] of Object.entries(save.artifacts??{}))
    for(const id of a.owned)out.push({id,holder,worn:a.equipped.includes(id)});
  return out;
}

// Take an artifact off whoever holds it and give it back to the player.
export function takeBack(save,holder,player,artifactId){
  unequip(save,holder,artifactId);
  if(holder===player)return;
  const giver=artifactsOf(save,holder),taker=artifactsOf(save,player);
  giver.owned.splice(giver.owned.indexOf(artifactId),1);
  if(!taker.owned.includes(artifactId))taker.owned.push(artifactId);
}
