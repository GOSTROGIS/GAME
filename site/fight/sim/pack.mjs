import {item} from './items.mjs';

// What a fighter carries. Slots hold consumables and gear. Tools go on the
// belt and quest items into the key slot, and neither ever takes a slot.
// A pack slot is {id, n, found}: found is the part of n gathered on this
// floor, which is what a death leaves behind.
export const packSize=12,stashSize=120;

export function stow(holder,id,{found=false}={}){
  const it=item(id);
  if(!it)return 'unknown';
  if(it.kind==='tool'){addTool(holder.belt,id);return 'belt';}
  if(it.kind==='key'){if(!holder.keyItems.includes(id))holder.keyItems.push(id);return 'key';}
  // A stash passes its own stack cap. A pack uses each item's.
  const cap=holder.stack??it.stack;
  const slots=holder.slots,stack=slots.find(s=>s.id===id&&s.n<cap);
  if(stack){stack.n++;if(found)stack.found=(stack.found??0)+1;return 'slot';}
  if(slots.length>=(holder.limit??packSize))return 'full';
  slots.push(found?{id,n:1,found:1}:{id,n:1});
  return 'slot';
}

// Spend one unit, the found part first since a death would lose it anyway.
export function take(slots,id){
  const i=slots.findIndex(s=>s.id===id&&s.found>0);
  const at=i>=0?i:slots.findIndex(s=>s.id===id);
  if(at<0)return null;
  const slot=slots[at];
  slot.n--;
  if(slot.found>0&&!--slot.found)delete slot.found;
  if(!slot.n)slots.splice(at,1);
  return slot;
}

export function dropFound(slots){
  const lost=[];
  for(let i=slots.length-1;i>=0;i--){
    const s=slots[i];
    if(!(s.found>0))continue;
    const same=lost.find(l=>l.id===s.id);
    if(same)same.n+=s.found;else lost.unshift({id:s.id,n:s.found});
    s.n-=s.found;delete s.found;
    if(!s.n)slots.splice(i,1);
  }
  return lost;
}

export function settle(slots){
  for(const s of slots)delete s.found;
  return slots;
}

export const toolGrade=(belt,kind)=>belt?.[kind]??0;

export function addTool(belt,id){
  const it=item(id);
  if(it?.kind!=='tool')throw Error('Not a tool: '+id);
  if(toolGrade(belt,it.tool)<it.grade)belt[it.tool]=it.grade;
  return belt;
}
