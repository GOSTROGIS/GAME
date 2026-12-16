// Drawing and geometry for the March map. Everything here is a plain function
// of the map data, the progress and the canvas size, so the page owns only
// state and input.

// The relief is scaled so every node sits inside the safe area, the inner
// 90 percent of the screen a television may not crop.
export function layoutFor(map,w,h){
  const [mw,mh]=map.size;
  const xs=map.nodes.map(n=>n.x*mw),ys=map.nodes.map(n=>n.y*mh);
  const pad=.05,cx=(Math.min(...xs)+Math.max(...xs))/2,cy=(Math.min(...ys)+Math.max(...ys))/2;
  const spanX=Math.max(...xs)-Math.min(...xs)+360,spanY=Math.max(...ys)-Math.min(...ys)+140;
  const scale=Math.min(w*(1-2*pad)/spanX,h*(1-2*pad)/spanY);
  return {scale,ox:w/2-cx*scale,oy:h/2-cy*scale,w,h,mw,mh};
}
export const toScreen=(L,n)=>({x:L.ox+n.x*L.mw*L.scale,y:L.oy+n.y*L.mh*L.scale});

export function nodeAt(map,L,px,py,radius=34){
  let best=null,bestD=radius;
  for(const n of map.nodes){
    const p=toScreen(L,n),d=Math.hypot(p.x-px,p.y-py);
    if(d<bestD){best=n.id;bestD=d;}
  }
  return best;
}

// Which open neighbour a direction press walks to: the one whose bearing is
// closest to the pressed direction, within 75 degrees of it. Screen space has
// y pointing down, so "up" is negative y.
const bearings={right:0,down:Math.PI/2,left:Math.PI,up:-Math.PI/2};
export function stepToward(map,open,from,dir){
  const here=map.nodes.find(n=>n.id===from);
  const want=bearings[dir];
  let best=null,bestOff=Math.PI*75/180;
  for(const [a,b] of map.paths){
    const other=a===from?b:b===from?a:null;
    if(!other||!open.has(other))continue;
    const n=map.nodes.find(x=>x.id===other);
    const angle=Math.atan2((n.y-here.y)*map.size[1],(n.x-here.x)*map.size[0]);
    const off=Math.abs(Math.atan2(Math.sin(angle-want),Math.cos(angle-want)));
    if(off<bestOff){best=other;bestOff=off;}
  }
  return best;
}

// Colours come from the design-system tokens, resolved once by the page and
// passed in as the palette, so the canvas follows the same palette as CSS.
export const paletteVars={
  page:'--surface-page',well:'--ink',lit:'--gold-bright',trace:'--bone',
  done:'--gold-bright',mark:'--bone',lock:'--node-edge',mouth:'--ember',select:'--gold-bright',
  label:'--bone-bright',labelLocked:'--muted',pole:'--bone',flag:'--blood',
  tiers:['--moss','--gold','--ember','--health-to'],
};
export function readPalette(style){
  const get=v=>style.getPropertyValue(v).trim();
  const out={};
  for(const [k,v] of Object.entries(paletteVars))out[k]=Array.isArray(v)?v.map(get):get(v);
  return out;
}
const numerals=['I','II','III','IV'];

export function drawMap(ctx,{map,L,relief,open,cleared,selected,walker,t,palette:P,dpr=1}){
  const {w,h}=L;
  const node=id=>map.nodes.find(n=>n.id===id);
  ctx.save();
  ctx.fillStyle=P.page;ctx.fillRect(0,0,w,h);
  if(relief?.complete)ctx.drawImage(relief,L.ox,L.oy,L.mw*L.scale,L.mh*L.scale);
  // Paths: a worn track once both ends are open, a faint trace otherwise.
  const unit=Math.max(1,L.scale*2.2);
  ctx.lineCap='round';
  for(const [a,b] of map.paths){
    const A=toScreen(L,node(a)),B=toScreen(L,node(b));
    const lit=open.has(a)&&open.has(b);
    ctx.beginPath();ctx.moveTo(A.x,A.y);ctx.lineTo(B.x,B.y);
    ctx.setLineDash(lit?[unit*3,unit*2.2]:[unit,unit*3]);
    ctx.globalAlpha=lit?.85:.16;
    ctx.strokeStyle=lit?P.lit:P.trace;
    ctx.lineWidth=lit?unit*1.3:unit*.8;
    ctx.shadowColor=P.well;ctx.shadowBlur=lit?6*dpr:0;
    ctx.stroke();
  }
  ctx.setLineDash([]);ctx.shadowBlur=0;
  const r=Math.max(9,L.scale*13);
  for(const n of map.nodes){
    const p=toScreen(L,n),isOpen=open.has(n.id),done=cleared.has(n.id),sel=n.id===selected;
    ctx.globalAlpha=isOpen?1:.45;
    // Outer ring in the tier colour, a dark well, then the state mark.
    ctx.beginPath();ctx.arc(p.x,p.y,r,0,Math.PI*2);
    ctx.fillStyle=P.well;ctx.fill();
    ctx.lineWidth=r*.28;ctx.strokeStyle=P.tiers[n.tier-1];ctx.stroke();
    if(done){
      ctx.beginPath();ctx.arc(p.x,p.y,r*.45,0,Math.PI*2);ctx.fillStyle=P.done;ctx.fill();
    }else if(isOpen){
      ctx.beginPath();ctx.arc(p.x,p.y,r*.3+Math.sin(t*3)*r*.06,0,Math.PI*2);ctx.fillStyle=P.mark;ctx.fill();
    }else{
      ctx.fillStyle=P.lock;ctx.fillRect(p.x-r*.28,p.y-r*.12,r*.56,r*.42);
      ctx.beginPath();ctx.arc(p.x,p.y-r*.12,r*.2,Math.PI,0);ctx.lineWidth=r*.1;ctx.strokeStyle=P.lock;ctx.stroke();
    }
    if(n.mouths){
      ctx.beginPath();ctx.moveTo(p.x,p.y-r*1.65);ctx.lineTo(p.x+r*.38,p.y-r*1.12);ctx.lineTo(p.x-r*.38,p.y-r*1.12);ctx.closePath();
      ctx.fillStyle=P.mouth;ctx.fill();
    }
    if(sel){
      ctx.globalAlpha=.9;
      ctx.beginPath();ctx.arc(p.x,p.y,r*1.55+Math.sin(t*4)*r*.08,0,Math.PI*2);
      ctx.lineWidth=Math.max(2,r*.12);ctx.strokeStyle=P.select;ctx.stroke();
    }
    const fs=Math.max(13,r*1.05);
    ctx.font=`500 ${fs}px Cinzel, Georgia, serif`;
    ctx.textBaseline='middle';ctx.lineJoin='round';
    const label=n.id+'  '+numerals[n.tier-1];
    ctx.globalAlpha=isOpen?.85:.5;ctx.lineWidth=fs*.28;ctx.strokeStyle=P.well;
    ctx.strokeText(label,p.x+r*1.5,p.y);
    ctx.globalAlpha=isOpen?1:.6;ctx.fillStyle=isOpen?P.label:P.labelLocked;ctx.fillText(label,p.x+r*1.5,p.y);
  }
  ctx.globalAlpha=1;
  // The walker: a banner on a pole, standing on its node or hopping between two.
  if(walker){
    const A=toScreen(L,node(walker.from)),B=toScreen(L,node(walker.to));
    const k=walker.k,x=A.x+(B.x-A.x)*k,y=A.y+(B.y-A.y)*k-Math.sin(k*Math.PI)*r*.6;
    const bob=Math.sin(t*6)*r*.08,top=y-r*3.6+bob;
    ctx.lineCap='round';ctx.lineJoin='round';
    // A dark halo first, so the banner reads on bright and dark ground alike.
    ctx.strokeStyle=P.well;ctx.lineWidth=Math.max(5,r*.38);
    ctx.beginPath();ctx.moveTo(x,y-r*.3);ctx.lineTo(x,top);ctx.stroke();
    const flag=()=>{ctx.beginPath();ctx.moveTo(x,top);ctx.lineTo(x+r*1.9,top+r*.55);ctx.lineTo(x+r*1.45,top+r*1.05);ctx.lineTo(x+r*1.9,top+r*1.55);ctx.lineTo(x,top+r*1.6);ctx.closePath();};
    flag();ctx.lineWidth=Math.max(4,r*.3);ctx.stroke();
    ctx.strokeStyle=P.pole;ctx.lineWidth=Math.max(2,r*.16);
    ctx.beginPath();ctx.moveTo(x,y-r*.3);ctx.lineTo(x,top);ctx.stroke();
    flag();ctx.fillStyle=P.flag;ctx.fill();
    ctx.lineWidth=Math.max(1.5,r*.1);ctx.strokeStyle=P.lit;ctx.stroke();
  }
  ctx.restore();
}
