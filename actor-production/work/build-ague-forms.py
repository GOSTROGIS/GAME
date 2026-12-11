from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1]
s=(w/'build-sluice.py').read_text(encoding='utf-8-sig').split("exec(compile((w/(actor+'-anatomy.py'")[0].replace('"W,H=(400,600) if actor==\'culvert_bishop\' else (600,400)"',"'W,H=(700,467) if actor==\"eastmost_penitent\" else (420,630)'");exec(compile(s,'salt framework','exec'))
paint.name='Eroded horizon salt';pbr.inputs['Roughness'].default_value=.72;pbr.inputs['Metallic'].default_value=.13
halite=mat('Pale salt cleavage',(.25,.224,.201),.12,.66);slate=mat('Dawnless stratum',(.065,.059,.060),.21,.71);violet=mat('Bruised salt cleft',(.073,.037,.080),.27,.56);grain=mat('Warm-white mineral crust',(.191,.174,.158),.13,.67);mirage=mat('Thin translucent mirage salt',(.33,.29,.263),.17,.42);mirage.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.30
rng=np.random.default_rng(129)
sourcePixels=np.empty(len(native.pixels),dtype=np.float32);native.pixels.foreach_get(sourcePixels);sourcePixels=sourcePixels.reshape(native.size[1],native.size[0],4);sourceMask=sourcePixels[:,:,:3].max(axis=2)
def mineral_uv(o):
 layer=o.data.uv_layers.active
 if not layer:return
 for p in o.data.polygons:
  center=p.center;x=W*.5+center.x*220;y=H*.96-center.z*220
  xx=int(np.clip(x/W*native.size[0],0,native.size[0]-1));yy=int(np.clip((1-y/H)*native.size[1],0,native.size[1]-1))
  if sourceMask[yy,xx]>.028 and abs(p.normal.x)<.84:continue
  patch=(162,159,19,13) if actor=='eastmost_penitent' else (307,229,9,18)
  px,py,rx,ry=patch
  for idx in p.loop_indices:
   v=o.data.vertices[o.data.loops[idx].vertex_index].co;u=(px+rx*np.sin(v.y*8+v.z*3.3)+2.3*np.cos(v.x*11))/W;t=1-(py+ry*np.sin(v.z*7+v.x*4.2)+1.9*np.cos(v.y*12))/H;layer.data[idx].uv=(u,t)
def flake_skin(c,m,rad,preferred=(.25,0,-1)):
 # Follow actual imported surface normals, including the unillustrated back. Each salt shelf has its own chipped lip.
 o=c;vs=[];fs=[];bindings=[];pref=Vector(preferred)
 cand=rng.choice(len(o.data.polygons),min(len(o.data.polygons),m*4),replace=False);used=[]
 for index in cand:
  p=o.data.polygons[int(index)];q=p.center;n=p.normal.normalized()
  if n.length<.8:continue
  if any((u-q).length<rad*.92/220 for u in used):continue
  used.append(q.copy());t=pref-n*pref.dot(n)
  if t.length<.06:t=Vector((1,0,0))-n*n.x
  t.normalize();u=t.cross(n).normalized();r=rad*(.64+.68*rng.random())/220;half=r*(.45+.48*rng.random());base=q-n*.23*r
  vbase=o.data.vertices[p.vertices[0]];winner=max(vbase.groups,key=lambda a:a.weight);bn=o.vertex_groups[winner.group].name
  verts=[base-u*half,base+u*half,base+t*r+u*(half*.94)+n*.26*r,base+t*r*1.38+u*.18*half+n*.32*r,base+t*r*1.11-u*.78*half+n*.24*r,base+t*.48*r+n*.26*r]
  start=len(vs);vs+=verts;fs.extend(tuple(start+j for j in face) for face in [(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5),(0,4,3,2,1)]);bindings.extend([[(bn,1)]]*6)
  if len(used)>=m:break
 r=obj('Sheared salt shelves',vs,fs,paint);skin(r,bindings);uv(r);mineral_uv(r)
 for f in r.data.polygons:f.use_smooth=False
def saltshell(n,keys,count,r,preferred=(.25,0,-1)):
 o=getform(n,keys,scale=.37);mineral_uv(o);flake_skin(o,count,r,preferred);return o
def chippedbeam(n,a,b,width,bone,matl=paint):
 a=np.array(a);b=np.array(b);key=np.array([.7*np.sin(a[0]*.14),.3*np.cos(a[1]*.04),.58])
 return reg(n,[a,a*.72+b*.28+key,a*.32+b*.68-key*.5,b],[width*.7,width,width*.78,width*.45],bone,matl)
exec(compile((w/(actor+'-salt.py')).read_text(encoding='utf-8-sig'),'White Ague silhouette','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'isolated poses;',proof)

