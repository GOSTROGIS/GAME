// The roster list shared by the title screen's builder and the courtyard's
// duel ring. It is built from whatever map of fighters it is given, so every
// character Codex adds shows up in both the moment it lands.

export const groups=[['origins','Origins'],['people','Factionless'],['cast','Cast'],['register','Registers'],['enemies','March beasts'],['mutants','The Washhouse Kin'],['bosses','Bosses'],['bestiary','Field guide']];
export const groupName=Object.fromEntries(groups);

// A painting where the site has one: the archive's, then the roster's.
export function portraitsOf(id,entry){
  return [
    entry?.key&&new URL(`../models/portraits/${entry.key.replace('/','-')}.webp`,import.meta.url).href,
    new URL(`../march-roster/portraits/${id}.webp`,import.meta.url).href,
  ].filter(Boolean);
}

// Hang a portrait in a frame. The frame is hidden until a painting loads.
export function paintPortrait(frame,id,entry,still=()=>true){
  const sources=portraitsOf(id,entry);
  frame.replaceChildren();frame.classList.add('empty');
  const img=new Image();img.alt='';
  img.onload=()=>{if(still())frame.classList.remove('empty');};
  img.onerror=()=>{if(sources.length)img.src=sources.shift();};
  img.src=sources.shift();frame.append(img);
}

// Fill a listbox with one row per fighter, grouped and searchable by name,
// people and region. Returns mark(key), which shows the chosen row.
export function buildRoster(box,search,entries,onPick){
  for(const [id,label] of [['',''],...groups]){
    const members=Object.entries(entries).filter(([,f])=>(f.group??'')===id);
    if(!members.length)continue;
    if(label){const h=document.createElement('h4');h.textContent=label;box.append(h);}
    for(const [key,f] of members){
      const row=document.createElement('div');
      row.setAttribute('role','option');row.tabIndex=-1;row.dataset.body=key;
      row.dataset.search=[f.name,f.region,groupName[f.group]].filter(Boolean).join(' ').toLowerCase();
      row.innerHTML='<span></span><span></span>';
      row.firstChild.textContent=f.name;row.lastChild.textContent=f.region??'';
      row.addEventListener('click',()=>onPick(key));
      box.append(row);
    }
  }
  search.addEventListener('input',()=>{
    const q=search.value.trim().toLowerCase();
    for(const row of box.querySelectorAll('[role=option]'))row.hidden=Boolean(q)&&!row.dataset.search.includes(q);
    for(const h of box.querySelectorAll('h4')){
      let n=h.nextElementSibling,any=false;
      while(n&&n.tagName!=='H4'){if(!n.hidden)any=true;n=n.nextElementSibling;}
      h.hidden=!any;
    }
  });
  return key=>{for(const row of box.querySelectorAll('[role=option]'))row.setAttribute('aria-selected',String(row.dataset.body===key));};
}
