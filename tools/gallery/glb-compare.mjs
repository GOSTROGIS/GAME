// Used by web-rigs.mjs to prove a compressed rig carries the same model.
// Semantic comparison of two glTF documents: every mesh attribute, index
// list, morph target, skin matrix, animation curve, node transform and
// image must be byte-identical. Returns a list of differences.
const bytes=a=>a?new Uint8Array(a.buffer,a.byteOffset,a.byteLength):null;
function sameArray(x,y){
  if(!x||!y)return x===y;
  if(x.constructor!==y.constructor||x.length!==y.length)return false;
  const bx=bytes(x),by=bytes(y);
  for(let i=0;i<bx.length;i++)if(bx[i]!==by[i])return false;
  return true;
}
function sameTriangles(x,y,mode){
  if(!x||!y)return x===y;
  if(x.length!==y.length)return false;
  if(mode!==4)return sameArray(x,y);
  const key=(a,i)=>{const t=[a[i],a[i+1],a[i+2]],m=t.indexOf(Math.min(...t));return t[m]+','+t[(m+1)%3]+','+t[(m+2)%3];};
  const count=new Map();
  for(let i=0;i<x.length;i+=3){const k=key(x,i);count.set(k,(count.get(k)??0)+1);}
  for(let i=0;i<y.length;i+=3){const k=key(y,i),n=count.get(k);if(!n)return false;count.set(k,n-1);}
  return true;
}
export function compareDocs(A,B){
  const d=[],a=A.getRoot(),b=B.getRoot();
  const pair=(name,xs,ys,fn)=>{if(xs.length!==ys.length){d.push(name+' count '+xs.length+' vs '+ys.length);return;}xs.forEach((x,i)=>fn(x,ys[i],name+'['+i+']'));};
  const acc=(x,y,n)=>{if(!x&&!y)return;if(!x||!y||!sameArray(x.getArray(),y.getArray())||x.getNormalized()!==y.getNormalized()||x.getType()!==y.getType())d.push(n);};
  pair('mesh',a.listMeshes(),b.listMeshes(),(m,n,p)=>pair(p+'.prim',m.listPrimitives(),n.listPrimitives(),(q,r,s)=>{
    const sx=q.listSemantics().sort(),sy=r.listSemantics().sort();
    if(sx.join()!==sy.join())d.push(s+' semantics');
    for(const k of sx)acc(q.getAttribute(k),r.getAttribute(k),s+'.'+k);
    // The meshopt index codec may reorder triangles and rotate the corners of
    // a triangle. Winding is kept, so the surface is the same: compare the
    // triangles as a set, each rotated to start at its lowest corner.
    if(!sameTriangles(q.getIndices()?.getArray(),r.getIndices()?.getArray(),q.getMode()))d.push(s+'.indices');
    pair(s+'.target',q.listTargets(),r.listTargets(),(t,u,v)=>{for(const k of t.listSemantics())acc(t.getAttribute(k),u.getAttribute(k),v+'.'+k);});
    if((q.getMaterial()?.getName())!==(r.getMaterial()?.getName()))d.push(s+' material');
  }));
  pair('skin',a.listSkins(),b.listSkins(),(x,y,n)=>{acc(x.getInverseBindMatrices(),y.getInverseBindMatrices(),n+'.ibm');if(x.listJoints().map(j=>j.getName()).join()!==y.listJoints().map(j=>j.getName()).join())d.push(n+'.joints');});
  pair('anim',a.listAnimations(),b.listAnimations(),(x,y,n)=>{
    if(x.getName()!==y.getName())d.push(n+'.name');
    pair(n+'.channel',x.listChannels(),y.listChannels(),(c,e,m)=>{
      if(c.getTargetPath()!==e.getTargetPath()||c.getTargetNode()?.getName()!==e.getTargetNode()?.getName())d.push(m+'.target');
      const s=c.getSampler(),t=e.getSampler();
      if(s.getInterpolation()!==t.getInterpolation())d.push(m+'.interp');
      acc(s.getInput(),t.getInput(),m+'.in');acc(s.getOutput(),t.getOutput(),m+'.out');
    });
  });
  pair('node',a.listNodes(),b.listNodes(),(x,y,n)=>{
    const t=v=>v.map(c=>Object.is(c,-0)?0:c).join();
    if(x.getName()!==y.getName()||t(x.getTranslation())!==t(y.getTranslation())||t(x.getRotation())!==t(y.getRotation())||t(x.getScale())!==t(y.getScale()))d.push(n+' '+x.getName()+' '+JSON.stringify([x.getTranslation(),y.getTranslation(),x.getRotation(),y.getRotation(),x.getScale(),y.getScale()]));
  });
  pair('texture',a.listTextures(),b.listTextures(),(x,y,n)=>{if(!sameArray(x.getImage(),y.getImage()))d.push(n+' image');});
  pair('material',a.listMaterials(),b.listMaterials(),(x,y,n)=>{if(JSON.stringify([x.getName(),x.getBaseColorFactor(),x.getMetallicFactor(),x.getRoughnessFactor(),x.getEmissiveFactor(),x.getAlphaMode()])!==JSON.stringify([y.getName(),y.getBaseColorFactor(),y.getMetallicFactor(),y.getRoughnessFactor(),y.getEmissiveFactor(),y.getAlphaMode()]))d.push(n);});
  return d;
}
