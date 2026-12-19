// Side quests: what the people of the march ask of you. Each batch file
// lists its quests in the shape engine.mjs reads; this file joins them and
// gives every quest its kind.
import {batches} from './side/index.mjs';

// The regions in the order the march is walked outward from Hearthmere.
export const regionsOrder=Object.freeze(['Hearthmere','Hearthmere Underways','Dunmire','Warden Reed',
  'The Graven Road','Graven March','Cairnmarket','Sluice Chapel','Hollow Abbey','Gloamharbor','Salt Waste','Salt Waste Frontier',
  'Veil Coast','Ember Gate','Salt Watch','Cinderward','Mirror-Salt Waste','Anchor Field','Veil Coast Frontier',
  'Pale Measure','White Meridian','Smothered Kiln']);

export function sideQuests(){
  const out=[];
  for(const b of batches)for(const q of b)out.push({kind:'side',requires:[],any:[],before:[],after:[],reward:{},...q});
  return out;
}
