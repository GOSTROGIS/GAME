// The visible effects of worn artifacts: a glow, drifting particles or a
// lengthened shadow around the bearer, the bearer's followers or the whole
// party, as each artifact's effect says. Shared by the courtyard and the
// dungeon. Each frame the auras follow whichever models stand for those
// actors, so a room change that rebuilds the models keeps them.
import * as T from 'three';

const height=1.9;

function particles(colour,kind){
  const n=40,pos=new Float32Array(n*3),seed=[];
  for(let i=0;i<n;i++)seed.push([i/n*Math.PI*2+i*.37,.45+(i*7%10)/22,(i*13%40)/40]);
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));
  const dark=kind==='ash'||kind==='smoke';
  const points=new T.Points(g,new T.PointsMaterial({color:dark?0x9a928a:colour,size:kind==='moths'?.09:.05,transparent:true,opacity:.8,depthWrite:false,blending:dark?T.NormalBlending:T.AdditiveBlending}));
  const fall=kind==='frost'||kind==='ash';
  points.userData.tick=t=>{
    for(let i=0;i<n;i++){
      const [a,r,o]=seed[i],k=(t*.18+o)%1;
      pos[i*3]=Math.cos(a+t*.4)*r;pos[i*3+2]=Math.sin(a+t*.4)*r;pos[i*3+1]=fall?height*(1-k):height*k;
    }
    g.attributes.position.needsUpdate=true;
  };
  return points;
}

function aura(artifact){
  const {effect,look}=artifact,g=new T.Group();
  const ticks=[];
  if(effect.kind==='glow'){
    const light=new T.PointLight(look.glow,1.4,4,1.6);light.position.y=1.1;g.add(light);
    const ring=new T.Mesh(new T.RingGeometry(.55,.62,48),new T.MeshBasicMaterial({color:new T.Color(look.glow).multiplyScalar(1.6),transparent:true,opacity:.35,depthWrite:false,toneMapped:false}));
    ring.rotation.x=-Math.PI/2;ring.position.y=.02;g.add(ring);
    if(effect.id==='halo'){const h=ring.clone();h.scale.setScalar(.45);h.position.y=height+.15;g.add(h);}
    ticks.push(t=>{light.intensity=1.2+.4*Math.sin(t*2.1);});
  }else if(effect.kind==='particles'){
    const p=particles(look.glow,effect.id);g.add(p);ticks.push(p.userData.tick);
  }else if(effect.kind==='shadow'){
    const pool=new T.Mesh(new T.CircleGeometry(.9,40),new T.MeshBasicMaterial({color:0x04050a,transparent:true,opacity:.45,depthWrite:false}));
    pool.rotation.x=-Math.PI/2;pool.position.y=.015;g.add(pool);
    ticks.push(t=>{pool.scale.set(1+.15*Math.sin(t*.8),1.6+.2*Math.sin(t*.6),1);pool.position.z=-.5;});
  }
  g.userData.tick=t=>{for(const f of ticks)f(t);};
  return g;
}

// worn: the bearer's worn artifacts. Returns update(t, {self, partners}),
// where self is the bearer's model root and partners the followers' roots.
export function createAuras(worn){
  const shown=worn.filter(a=>a.effect.kind!=='none');
  // One aura group per artifact per actor it reaches, made when first needed.
  const made=new Map();
  const groupFor=(a,who)=>{
    const key=a.id+'|'+who;
    if(!made.has(key))made.set(key,aura(a));
    return made.get(key);
  };
  return {
    count:shown.length,
    // Takes every aura off the models, before the set is replaced.
    clear(){for(const g of made.values())g.removeFromParent();made.clear();},
    update(t,{self=null,partners=[]}={}){
      for(const a of shown){
        const targets=a.effect.target==='self'?[['self',self]]
          :a.effect.target==='partners'?partners.map((r,i)=>['p'+i,r])
          :[['self',self],...partners.map((r,i)=>['p'+i,r])];
        for(const [who,root] of targets){
          const g=groupFor(a,who);
          if(!root){g.removeFromParent();continue;}
          if(g.parent!==root)root.add(g);
          g.userData.tick(t);
        }
      }
    }
  };
}

// The auras of a whole party. bearers: [{key, worn}] where key names the
// bearer, 'player' or a follower key. update(t, roots) takes {key: model root}.
// Each bearer's partners are everyone else in the party.
export function createPartyAuras(bearers){
  const sets=bearers.map(b=>({key:b.key,auras:createAuras(b.worn)}));
  return {
    count:sets.reduce((n,s)=>n+s.auras.count,0),
    clear(){for(const s of sets)s.auras.clear();},
    update(t,roots){
      for(const s of sets)s.auras.update(t,{self:roots[s.key]??null,
        partners:Object.entries(roots).filter(([k])=>k!==s.key).map(([,r])=>r)});
    },
  };
}
