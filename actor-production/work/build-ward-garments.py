from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1]
s=(w/'build-sluice.py').read_text(encoding='utf-8-sig').split("exec(compile((w/(actor+'-anatomy.py'")[0].replace('"W,H=(400,600) if actor==\'culvert_bishop\' else (600,400)"',"'W,H=440,660'");exec(compile(s,'ward atelier','exec'))
rng=np.random.default_rng(796);buffers={};out.mkdir(parents=True,exist_ok=True)
def mapped(name,rough,metal=0):
 m=paint.copy();m.name=name;shader=m.node_tree.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=rough;shader.inputs['Metallic'].default_value=metal;return m
wood=mapped('Blackened oak',.76);cloth=mapped('Old folded linen',.88);plaster=mapped('Limewashed plaster',.86);roof=mapped('Wet split slate',.67,.17);skinpaint=mapped('Foundation hand skin',.63);skinlit=mat('Worn pallor',(.176,.118,.072),.08,.60);metal=mat('Dark iron',(.062,.056,.044),.55,.5);grime=mat('Deep joint',(.024,.019,.014),.13,.83);pitch=mat('Black inner ward',(.00045,.00047,.00055),0,1);brass=mat('Worn lantern brass',(.17,.121,.068),.53,.46);light=mat('Low candlelight',(.42,.27,.12),.19,.51)
lampnode=light.node_tree.nodes.get('Principled BSDF');lampnode.inputs['Emission Color'].default_value=(.47,.235,.07,1);lampnode.inputs['Emission Strength'].default_value=.55
def add(vs,fs,b,m,patch=None):
 V,F,G,UV=buffers.setdefault(m,([],[],[],[]));start=len(V);ar=np.array(vs,float);V.extend(ar);F.extend(tuple(start+i for i in face) for face in fs);G.extend([b]*len(ar) if isinstance(b,str) else b)
 if patch:
  x,y,rx,ry=patch;q=ar-ar.mean(axis=0);uu=q[:,0]+.45*q[:,2];vv=q[:,1]-.31*q[:,2]
  # Material patches sample intact fabric or timber in the source image on hidden geometry.
  U=x+rx*uu/max(np.max(abs(uu)),.1);T=y+ry*vv/max(np.max(abs(vv)),.1);UV.extend(zip(U/W,1-T/H))
 else:UV.extend([(p[0]/W,1-p[1]/H) for p in ar])
def quad(pts,b,m,patch=None):add(pts,[(0,1,2,3)],b,m,patch)
def beam(a,b,r1,r2,bone,matl,patch=None,N=8):
 a=np.array(a);b=np.array(b);u=b-a;u=u/max(np.linalg.norm(u),1e-8);n=np.cross(u,[0,0,1] if abs(u[2])<.85 else [1,0,0]);n/=np.linalg.norm(n);d=np.cross(u,n);pts=[p+r*(n*np.cos(v)+d*np.sin(v)) for p,r in [(a,r1),(b,r2)] for v in (np.arange(N)+.5)*math.tau/N]
 add(pts,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],bone,matl,patch)
def ell(c,rr,base,material,patch=None,N=12,L=8):
 c=np.array(c);rx,ry,rz=rr;points=[];fs=[]
 for l in range(L+1):
  a=.025+(np.pi-.05)*l/L
  for h in np.arange(N)*math.tau/N:points.append(c+[rx*np.sin(a)*np.cos(h),-ry*np.cos(a),rz*np.sin(a)*np.sin(h)])
 for l in range(L):
  for k in range(N):fs.append((l*N+k,l*N+(k+1)%N,(l+1)*N+(k+1)%N,(l+1)*N+k))
 add(points,fs,base,material,patch)
def flush():
 for m,(V,F,G,U) in buffers.items():
  o=obj(m.name,[pt(*p) for p in V],F,m);layer=o.data.uv_layers.new(name='Paint' if actor=='night_physician' else 'Ward source');groups={}
  for i,n in enumerate(G):
   if n not in groups:groups[n]=[]
   groups[n].append(i)
  for n,ids in groups.items():o.vertex_groups.new(name=n).add(ids,1.0,'REPLACE')
  o.parent=rig;o.modifiers.new('Ward articulation','ARMATURE').object=rig
  lu=np.asarray(U,dtype='f');inds=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',inds);layer.data.foreach_set('uv',lu[inds].ravel())
  if m in [plaster,wood,roof,metal,pitch]:
   for face in o.data.polygons:face.use_smooth=False
exec(compile((w/'ward-garment-tools.py').read_text(encoding='utf-8-sig'),'hollow vestments','exec'))
exec(compile((w/(actor+'-ward.py')).read_text(encoding='utf-8-sig'),'ward form','exec'))
flush()
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'isolatedControls':report,'geometry':proof},indent=2));print(len(report),'isolated control checks;',proof)


