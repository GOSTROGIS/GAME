// The artifacts a character owns and wears. The catalogue itself lives in catalogue/
// and is rebuilt from ids, so a save holds ids only.
import {artifact, numberOf, dropFor, artifactRanks, slots} from './catalogue/artifact.mjs';

export {artifact, slots};

export function isArtifactId(id){
  try{numberOf(id);return true;}catch{return false;}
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
export function awardRun(save,fighterId,runKey){
  const found=dropFor(runKey);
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
  return artifactRanks((save.artifacts?.[fighterId]?.equipped??[]).map(id=>artifact(numberOf(id))));
}

// The artifacts a character wears, built from their ids.
export function wornArtifacts(save,fighterId){
  return (save.artifacts?.[fighterId]?.equipped??[]).map(id=>artifact(numberOf(id)));
}
