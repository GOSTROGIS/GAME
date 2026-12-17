// A health bar over each foe in a fight, shared by the yard ring and the
// dungeon. Each bar is a page element placed over the foe's head from the
// camera each frame, with the foe's name and its health as a number, so the
// effect of the player's ranks on a fight can be read at a glance.
import * as T from 'three';
import { fighters } from '../encounter.mjs';

export function createFoeBars(){
  const layer=document.createElement('div');
  layer.className='foe-bars';layer.setAttribute('aria-hidden','true');
  document.body.append(layer);
  const bars=new Map(),at=new T.Vector3(),box=new T.Box3();
  function bar(id,fighterId,epithet){
    let b=bars.get(id);
    if(b)return b;
    const el=document.createElement('div');el.className='foe-bar';
    el.innerHTML='<span class="name"></span><span class="epithet"></span><div class="track"><i></i></div><span class="hp"></span>';
    el.querySelector('.name').textContent=fighters[fighterId]?.name??'';
    el.querySelector('.epithet').textContent=epithet??'';
    layer.append(el);
    b={el,fill:el.querySelector('i'),hp:el.querySelector('.hp'),shown:-1};
    bars.set(id,b);
    return b;
  }
  return {
    // world: a party fight, or null outside one. camera: the follow camera.
    // rootOf(id): the foe's model, measured once so the bar sits just over
    // its head whatever its size.
    update(world,camera,rootOf=()=>null){
      const live=new Set();
      if(world&&(world.phase==='playing'||world.phase==='paused')){
        const w=innerWidth,h=innerHeight;
        for(const a of world.actors){
          if(a.side!=='foes'||a.downed)continue;
          live.add(a.id);
          const b=bar(a.id,a.fighterId,a.stats.epithet);
          if(b.top==null){const root=rootOf(a.id);if(root){box.setFromObject(root);if(!box.isEmpty())b.top=box.max.y+.25;}}
          at.set(a.x,b.top??2,a.z).project(camera);
          const off=at.z>1||at.x<-1.1||at.x>1.1||at.y<-1.1||at.y>1.1;
          b.el.hidden=off;
          if(off)continue;
          b.sx=(at.x+1)/2*w;b.sy=(1-at.y)/2*h;
          const hp=Math.max(0,Math.round(a.hp));
          if(hp!==b.shown){
            b.shown=hp;
            b.fill.style.width=Math.max(0,a.hp/a.stats.hp)*100+'%';
            b.hp.textContent=hp.toLocaleString()+' / '+a.stats.hp.toLocaleString();
          }
        }
      }
      for(const [id,b] of bars)if(!live.has(id)){b.el.remove();bars.delete(id);}
      // Foes standing together would stack their bars on one another, so a
      // bar that would cover one already placed moves up above it.
      const placed=[];
      for(const b of [...bars.values()].filter(b=>!b.el.hidden).sort((a,c)=>c.sy-a.sy)){
        const bw=b.el.offsetWidth,bh=b.el.offsetHeight;
        let y=b.sy;
        for(let moved=true;moved;){
          moved=false;
          for(const p of placed)if(Math.abs(p.x-b.sx)<(bw+p.w)/2&&y>p.y-p.h-6&&y-bh<p.y+6){y=p.y-p.h-6;moved=true;}
        }
        placed.push({x:b.sx,y,w:bw,h:bh});
        b.el.style.transform=`translate(${Math.round(b.sx)}px,${Math.round(y)}px) translate(-50%,-100%)`;
      }
    },
    clear(){for(const b of bars.values())b.el.remove();bars.clear();},
  };
}
