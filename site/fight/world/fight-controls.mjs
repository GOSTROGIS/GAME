// The fight controls every page in the game shares, so a fight in the
// courtyard ring feels exactly like one in a dungeon room.
// Keyboard: Space or J strike, Q crush, E dart, R sigil, Shift or K dodge, L or F guard.
// Pad: A strike, B dodge, X crush, Y dart, LT sigil, RB guard.
// Touch: one button for each, shown only while a fight is on.

export const fightButtons=[
  {action:'guard',label:'Guard'},{action:'dodge',label:'Dodge'},
  {action:'magic',label:'Sigil'},{action:'ranged',label:'Dart'},{action:'melee',label:'Crush'},
  {action:'attack',label:'Strike',size:'big'},
];
export const fightActions=fightButtons.map(b=>b.action);

const still=Object.freeze({attack:false,melee:false,ranged:false,magic:false,dodge:false,guard:false});

// The fight half of an input record, from held keys, the pad and touch.
// E is a dart only in a fight: outside one it uses what the character stands at.
export function fightInput(keys,pad,tap,fighting){
  if(!fighting)return still;
  const on=(codes,action)=>codes.some(c=>keys.has(c))||pad.held.has(action)||tap.held.has(action);
  return {
    attack:on(['Space','KeyJ'],'attack'),
    melee:on(['KeyQ'],'melee'),
    ranged:on(['KeyE'],'ranged'),
    magic:on(['KeyR'],'magic'),
    dodge:on(['ShiftLeft','ShiftRight','KeyK'],'dodge'),
    guard:on(['KeyL','KeyF'],'guard'),
  };
}
