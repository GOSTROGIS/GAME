// The Sill Yard courtyard: one fixed room and the stations in it. Pure data,
// so the rules are tested without a renderer. North is negative z, as in the
// dungeon rooms, and the gate to the March stands in the south wall.
import { room } from './party.mjs';

const size='large';
const half=room[size];
const station=(id,fx,fz,action,label)=>Object.freeze({id,x:fx*half.x,z:fz*half.z,reach:1.6,action,label});

export const courtyard=Object.freeze({
  size,
  region:'Hearthmere',
  start:Object.freeze({x:0,z:.45*half.z}),
  stations:Object.freeze([
    station('stash',  -.6, -.62,'stash','Open the stash'),
    station('rest',    .6, -.62,'rest','Rest at the brazier'),
    station('dungeon', 0,  -.7, 'dungeon','Descend below the Sill Yard'),
    station('gear',   -.75, .15,'gear','Change gear'),
    station('growth',  .75, .15,'growth','Stats · Growth'),
    station('duel',    0,  -.12,'duel','Step into the duel ring'),
    station('gate',    0,   .82,'gate','Walk out to the March'),
    station('muster',  .75, .6, 'muster','Read the muster board'),
    station('relics', -.75, .6, 'relics','Open the reliquary'),
    station('shop',   -.38, .82,'shop','Browse the pedlar\u2019s stall'),
    station('quests',  .38, .82,'quests','Read the quest book'),
  ]),
});
export const stationIds=Object.freeze(courtyard.stations.map(s=>s.id));
export function stationAt(x,z){
  return courtyard.stations.find(s=>Math.hypot(x-s.x,z-s.z)<=s.reach)??null;
}
