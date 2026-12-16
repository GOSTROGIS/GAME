import {lockColours} from './props.mjs';
import {neighbours} from '../sim/floor.mjs';

// The floor map in the corner. Seen rooms are drawn, their unseen
// neighbours show as outlines, and doors carry their lock colour until the
// party holds the key. Skill doors show in ember until the belt carries
// their tool. A lantern on the belt shows what lies in the rooms next to a
// seen room and outlines the rooms beyond. Colours are numbers so the canvas
// gets plain hex.
const hex=n=>'#'+n.toString(16).padStart(6,'0');
const palette={
  room:0x2b302e,seen:0x4a4c45,cleared:0x6d6a5c,here:0xd5ac65,edge:0x8e928b,
  door:0x6d6a5c,boss:0xa63a32,rest:0xff8a3a,stain:0xd0262a,skill:0xbd6135,key:0xe4c77e
};

export function drawMinimap(canvas,run,seen){
  const g=canvas.getContext('2d'),floor=run.floor,w=canvas.width,h=canvas.height;
  g.clearRect(0,0,w,h);
  const cell=Math.floor(Math.min(w,h)/(floor.width+.5)),pad=(Math.min(w,h)-cell*floor.width)/2;
  const at=r=>[pad+r.x*cell+cell/2,pad+r.y*cell+cell/2];
  const visible=new Set(seen),lit=new Set();
  if(run.belt?.lantern)for(const id of seen)for(const n of neighbours(floor,id))if(!visible.has(n))lit.add(n);
  const known=new Set([...visible,...lit]),hinted=new Set();
  for(const id of known)for(const n of neighbours(floor,id))if(!known.has(n))hinted.add(n);
  g.lineWidth=Math.max(2,cell*.08);
  for(const l of floor.links){
    if(!known.has(l.a)&&!known.has(l.b))continue;
    const [ax,ay]=at(floor.rooms[l.a]),[bx,by]=at(floor.rooms[l.b]);
    const held=l.lock&&run.keys.includes(l.lock.colour+' '+l.lock.shape);
    const blocked=l.obstacle&&(run.belt?.[l.obstacle.kind]??0)<l.obstacle.grade;
    g.strokeStyle=hex(l.lock&&!held?lockColours[l.lock.colour]:blocked?palette.skill:palette.door);
    g.setLineDash(l.lock&&!held?[cell*.12,cell*.08]:blocked?[cell*.04,cell*.06]:[]);
    g.beginPath();g.moveTo(ax,ay);g.lineTo(bx,by);g.stroke();
  }
  g.setLineDash([]);
  const s=cell*.62;
  for(const r of floor.rooms){
    if(!known.has(r.id)&&!hinted.has(r.id))continue;
    const [x,y]=at(r);
    g.beginPath();g.roundRect(x-s/2,y-s/2,s,s,s*.22);
    if(visible.has(r.id)){
      g.fillStyle=hex(r.id===run.room?palette.here:run.cleared.includes(r.id)?palette.cleared:palette.seen);
      g.fill();
    }else if(lit.has(r.id)){g.fillStyle=hex(palette.room);g.fill();g.strokeStyle=hex(palette.edge);g.lineWidth=1;g.stroke();}
    else{g.strokeStyle=hex(palette.edge);g.lineWidth=1;g.stroke();}
    const mark=(color,radius)=>{g.fillStyle=hex(color);g.beginPath();g.arc(x,y,radius,0,Math.PI*2);g.fill();};
    if(known.has(r.id)&&r.kind==='boss')mark(palette.boss,s*.22);
    if(known.has(r.id)&&r.rest)mark(palette.rest,s*.14);
    if(lit.has(r.id)&&r.key&&!run.keys.includes(r.key.colour+' '+r.key.shape)){
      g.fillStyle=hex(palette.key);g.beginPath();
      g.moveTo(x,y-s*.2);g.lineTo(x+s*.14,y);g.lineTo(x,y+s*.2);g.lineTo(x-s*.14,y);g.closePath();g.fill();
    }
    if(run.bloodstain?.room===r.id){
      g.strokeStyle=hex(palette.stain);g.lineWidth=Math.max(2,cell*.08);
      g.beginPath();g.moveTo(x-s*.25,y-s*.25);g.lineTo(x+s*.25,y+s*.25);g.moveTo(x+s*.25,y-s*.25);g.lineTo(x-s*.25,y+s*.25);g.stroke();
    }
  }
}
