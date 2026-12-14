import { actorId, beastAnatomy } from './stats.mjs';

// Spitters, silk casters and quilled fliers can harry from a distance.
// Resonant bodies and spirits can call a mark down on the ground.
const ranged = new Set('spider wasp scorpion snake adder toad lizard brassLizard bird crow heron crane ray octopus creeper vessel camel'.split(' '));
const magic = new Set('choirMantis cityGolem archiveGolem spectralCourser mirrorGolem bell bellwether cicada moth wraith relic bastion colony jellyfish eel prism glassLynx cocoon stag hexapod font reeds rope'.split(' '));
export function disciplines(id){
  const body=beastAnatomy(id);
  if(!body)return ['melee','ranged','magic'];
  // The Grazer can scatter spores from its back as well as charge.
  if(actorId(id)==='lichen_back')return ['melee','ranged'];
  if(ranged.has(body.form))return ['melee','ranged'];
  // The Wick Fox can draw a sign with its three flames while keeping a fox's gait.
  if(magic.has(body.form)||actorId(id)==='wick_fox')return ['melee','magic'];
  return ['melee'];
}
