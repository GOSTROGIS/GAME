// Drawing and geometry for the March map. Everything here is a plain function
// of the map data, the progress and the canvas size, so the page owns only
// state and input.

// The relief is scaled so every node and its label sit in the free area:
// inside the title-safe inset and clear of the page's own overlays (the title
// block above, the prompt bar below), given as insets in canvas pixels.
export function layoutFor(map,w,h,inset={}){
  const [mw,mh]=map.size;
  const {top=h*.05,bottom=h*.05,left=w*.05,right=w*.05,label=360}=inset;
  const xs=map.nodes.map(n=>n.x*mw),ys=map.nodes.map(n=>n.y*mh);
  const minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
  // Labels run to the right of their node, so the right edge needs room for one.
  const freeW=Math.max(1,w-left-right),freeH=Math.max(1,h-top-bottom);
  const scale=Math.min((freeW-label)/Math.max(1,maxX-minX),freeH/Math.max(1,maxY-minY))*.94;
  const ox=left+(freeW-label-(maxX-minX)*scale)/2-minX*scale;
  const oy=top+(freeH-(maxY-minY)*scale)/2-minY*scale;
  return {scale,ox,oy,w,h,mw,mh};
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

export function drawMap(ctx,{map,L,relief,open,cleared,selected,walker,t,palette:P,dpr=1,readScale=1}){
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
  // Node size and labels follow the reader's text scale, never below 13 px.
  const r=Math.max(9*dpr*readScale,L.scale*13);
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
  }
  // Labels go where they collide with nothing placed before them: right of
  // the node, then left, above and below. Open regions are placed first, so
  // when the core is crowded it is a locked name that gives way.
  const fs=Math.max(13*dpr*readScale,r*1.05);
  ctx.font=`500 ${fs}px Cinzel, Georgia, serif`;
  ctx.textBaseline='middle';ctx.lineJoin='round';
  const taken=map.nodes.map(n=>{const p=toScreen(L,n);return {x0:p.x-r,y0:p.y-r,x1:p.x+r,y1:p.y+r};});
  // The walker's banner rises above its node and to the right.
  if(walker){const p=toScreen(L,map.nodes.find(n=>n.id===walker.to));taken.push({x0:p.x-r*.4,y0:p.y-r*4,x1:p.x+r*2.3,y1:p.y});}
  // A spot that runs off the canvas counts as taken, so a name near the edge
  // turns inward instead of being cut off.
  const hits=b=>b.x0<0||b.x1>L.w||b.y0<0||b.y1>L.h||taken.some(t=>b.x0<t.x1&&b.x1>t.x0&&b.y0<t.y1&&b.y1>t.y0);
  const order=[...map.nodes].sort((a,b)=>(open.has(b.id)-open.has(a.id))||(b.id===selected)-(a.id===selected));
  for(const n of order){
    const p=toScreen(L,n),isOpen=open.has(n.id);
    const label=n.id+'  '+numerals[n.tier-1],tw=ctx.measureText(label).width,h=fs*1.1,gap=r*1.5;
    const d=gap*.75;
    const spots=[[p.x+gap,p.y,'left'],[p.x-gap,p.y,'right'],[p.x,p.y-gap-h*.2,'center'],[p.x,p.y+gap+h*.2,'center'],
      [p.x+d,p.y-d-h*.3,'left'],[p.x+d,p.y+d+h*.3,'left'],[p.x-d,p.y-d-h*.3,'right'],[p.x-d,p.y+d+h*.3,'right']];
    const box=([x,y,align])=>{const x0=align==='left'?x:align==='right'?x-tw:x-tw/2;return {x0,y0:y-h/2,x1:x0+tw,y1:y+h/2};};
    // A locked region with no clear spot drops its name: the node stays, and
    // the panel names it when the walker reaches it. Open and selected regions
    // always keep theirs.
    const free=spots.find(s=>!hits(box(s)));
    if(!free&&!isOpen&&n.id!==selected)continue;
    const spot=free??spots[0];
    taken.push(box(spot));
    ctx.textAlign=spot[2];
    ctx.globalAlpha=isOpen?.85:.5;ctx.lineWidth=fs*.28;ctx.strokeStyle=P.well;
    ctx.strokeText(label,spot[0],spot[1]);
    ctx.globalAlpha=isOpen?1:.6;ctx.fillStyle=isOpen?P.label:P.labelLocked;ctx.fillText(label,spot[0],spot[1]);
  }
  ctx.textAlign='left';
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
