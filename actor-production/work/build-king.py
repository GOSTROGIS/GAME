from pathlib import Path
import sys
w=Path(__file__).resolve().parent;exec(compile((w/'charnel-base.py').read_text(encoding='utf-8-sig'),'charnel-base','exec'))
bone('pelvis',(216,349,7),(214,282,4));bone('spine',(214,282,4),(215,217,0),'pelvis');bone('chest',(215,217,0),(208,170,-2),'spine');bone('head',(211,164,-4),(217,105,-9),'chest')
for side,points in [('L',[(156,207,-3),(147,283,-3),(138,345,-8),(137,379,-10)]),('R',[(277,198,-6),(284,275,-10),(277,346,-13),(265,380,-14)])]:
 for i,n in enumerate(['upper','forearm','hand']):bone(n+'.'+side,points[i],points[i+1],'chest' if i==0 else ['upper','forearm'][i-1]+'.'+side)
for side,points in [('L',[(185,369,2),(186,470,4),(190,569,3),(147,606,-10)]),('R',[(247,365,6),(251,469,8),(263,571,4),(259,625,-8)])]:
 for i,n in enumerate(['thigh','shin','shoe']):bone(n+'.'+side,points[i],points[i+1],'pelvis' if i==0 else ['thigh','shin'][i-1]+'.'+side)
for side,x in [('L',158),('R',253)]:bone('hem.'+side,(211 if side=='L' else 223,327,8),(x,457,17),'pelvis')
bone('circlet',(216,64,5),(216,27,2),'chest')
# Coordinates of the eight empty chair contours in the concept. Each seat projects toward a different depth.
seats=[
 (114,193,262,13,-34,34,12,'chest',(157,276,5)),
 (320,191,255,15,29,42,18,'chest',(287,273,7)),
 (245,240,291,9,14,25,-22,'spine',(232,302,-3)),
 (88,345,415,13,-30,42,-9,'hem.L',(143,425,-3)),
 (323,322,392,14,36,43,17,'hem.R',(276,410,6)),
 (134,432,536,17,-48,52,-22,'hem.L',(159,459,2)),
 (263,412,497,16,40,52,-30,'hem.R',(251,460,4)),
 (368,464,534,10,-25,42,28,'hem.R',(290,476,8))]
for i,(x,y,cy,rx,dx,drop,z,parent,origin) in enumerate(seats,1):bone('vacancy.'+str(i),(x,cy,z),(x,y+9,z+3),parent)
sealangs=np.radians([-157,-137,-113,-90,-65,-42,-19,3,25,50,78,105,129,151,169]);seals=[]
for i,t in enumerate(sealangs,1):
 x=216+62*math.cos(t);y=59+22*math.sin(t);z=7+31*math.sin(t);r=8+(13 if i==4 else 8 if i in [2,6] else 1)*max(0,-math.sin(t))**.65;n='seal.'+str(i);bone(n,(x,y+r*.60,z),(x,y-r*.35,z),'circlet');seals.append((n,x,y,z,r,t))
setup();bs=paint.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.02;bs.inputs['Roughness'].default_value=.82
import_form('head',['head']);h=bpy.data.objects['head'];hair=mat('Worn dark hair',(.037,.029,.026),.09,.60);h.data.materials.append(hair)
for f in h.data.polygons:
 x=220+240*f.center.x;y=650-240*f.center.z
 if f.center.y*240>-8+3*np.sin(y/30)+4:f.material_index=1
import_form('coat',['pelvis','spine','chest','hem.L','hem.R']);coat=bpy.data.objects['coat'];lay=coat.data.uv_layers.active
for f in coat.data.polygons:
 x=220+240*f.center.x;y=650-240*f.center.z;d=3+.10*(x-217)+5*np.sin(y/69)+6*np.sin((x-142)/12)*np.clip((y-320)/100,0,1)
 if f.center.y*240<=d:continue
 for idx in f.loop_indices:
  v=coat.data.vertices[coat.data.loops[idx].vertex_index].co;ox=220+v.x*240;oy=650-v.z*240
  sx=228+9*np.sin((ox-162)/23)+3*np.sin(oy/32);sy=340+67*np.sin((oy-193)/104)
  lay.data[idx].uv=(sx/440,1-sy/660)
for side in ['L','R']:
 import_form('arm.'+side,[n+'.'+side for n in ['upper','forearm','hand']]);import_form('leg.'+side,[n+'.'+side for n in ['thigh','shin','shoe']])
ash=mat('Weathered civic ash',(.118,.108,.096),.42,.68);soot=mat('Soot inside fractures',(.039,.037,.037),.27,.79);rime=mat('Pale ash edges',(.205,.188,.156),.46,.59);wire=mat('Pulled ash tethers',(.068,.060,.053),.28,.68)
def rough(n,knots,r,m,bind,seed=0):
 p=spline(knots,6) if len(knots)>2 else np.array([(1-t)*np.array(knots[0])+t*np.array(knots[1]) for t in np.linspace(0,1,13)])
 random=np.random.default_rng(seed);rr=r*(.65+.59*random.random(len(p)));s=np.sin(np.linspace(0,math.pi,len(p)));p[:,0]+=random.normal(0,.40,len(p))*s;p[:,2]+=random.normal(0,.56,len(p))*s
 return tube(n,p,rr,m,bind,7)
for i,(x,y,sy,rx,dx,drop,z,parent,origin) in enumerate(seats,1):
 n='vacancy.'+str(i);sg=1 if dx>0 else -1
 # The rail is an open contour in space. There is no seat plane, upholstered back or solid chair body.
 outline=[(x-rx,sy,z),(x-rx*.92,y+19,z+1),(x-rx*.83,y+9,z+2),(x-rx*.36,y+3,z+2),(x,y,z+2),(x+rx*.62,y+4,z+2),(x+rx*.95,y+13,z+1),(x+rx,sy,z)]
 rough('Empty chair back outline',outline,1.42,ash,n,11*i)
 rearA=np.array((x-rx,sy,z));rearB=np.array((x+rx,sy,z));frontA=rearA+np.array((dx,-1,-13));frontB=rearB+np.array((dx,-1,-13))
 for k,(a,b) in enumerate([(rearA,rearB),(frontA,frontB),(rearA,frontA),(rearB,frontB)]):
  rough('Chair-shaped ash rim',[a,(a+b)*.5+[0,.9,-.65],b],1.18,rime if k==1 else ash,n,i*31+k)
 for k,p in enumerate([rearA,rearB,frontA,frontB]):
  if k==2 and i%3==0:continue
  q=p+np.array([(-.6 if k%2 else .6),drop*(.95-.16*(k%2)),2.4]);rough('Falling ash outline',[p,p*.55+q*.45+[0,.1,-.8],q],.88,ash,n,i*41+k)
 # Small inward arm outlines on either side suggest the vacancy without filling it.
 for k,root in enumerate([rearA,rearB]):
  h=sy-y;run=np.array((dx*.91,-h*.29,-11));q=root+run
  path=[root+[0,-h*.40,0],root+run*.45+[0,-h*.17,0],q,q+[0,h*.19,0]]
  rough('Fading arm rim',path,.97,ash,n,i*37+k)
 for k,p in enumerate([outline[3],outline[4],outline[5],frontA,frontB,rearA,rearB]):
  a=np.array(p,dtype=float);sgn=(-1 if k<3 else 1);q=a+[(-1)**k*(1.4+k%3),sgn*(3+k%4),.5]
  tube('Crumbling ash finial',[a,(a+q)*.5,q],[1.7,1.1,.20],ash,n,7)
 # Sparse catenaries have pinned ends; the chair and coat both retain independent control.
 for k,end in enumerate([rearA+(0,drop*.36,0),rearB+(0,-5,0)]):
  a=np.array(origin,dtype=float)+np.array((0,7*k,2*k));b=end;ts=np.linspace(0,1,36);path=[a*(1-t)+b*t+[0,(10+i%4*2+k*4)*np.sin(math.pi*t),4*np.sin(math.pi*t)] for t in ts];weights=[[(parent,1-t),(n,t)] for t in ts]
  tube('Tether to civic coat',path,[.50+.26*t+.13*math.sin(t*40+i)**2 for t in ts],wire,weights,6)
 tests.append((n,n,'head'))
grit=mat('Blank ash and seal residue',(1,1,1),.13,.75);tree=grit.node_tree;nd=tree.nodes.new('ShaderNodeTexImage');nd.image=native;tree.links.new(nd.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
rng=np.random.default_rng(913)
for i,(n,x,y,z,r,t) in enumerate(seals):
 c=pt(x,y,z);normal=Vector((.82*math.cos(t),math.sin(t),-.16)).normalized();u=normal.cross(Vector((0,0,1))).normalized();v=u.cross(normal).normalized()
 N=27;offset=rng.uniform(-.12,.10,N);offset[(3*i+2)%N]-=.21;vs=[];fs=[];slots=[]
 for scale,d in [(.81,-1.8),(.97,-1.2),(1.,.25),(.91,1.4),(.80,2.15),(.61,2.30),(.03,2.42)]:
  for k in range(N):
   theta=k*math.tau/N;rr=scale*(1+offset[k]);vs.append(c+(normal*d+u*(math.cos(theta)*rr*r*.77)+v*(math.sin(theta)*rr*r))/240)
 for j in range(6):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k));slots.append(1 if j==0 else 2 if j==3 else 0)
 fs.extend([tuple(reversed(range(N))),tuple(range(6*N,7*N))]);slots.extend([1,0]);o=obj('Fractured blank civic seal',vs,fs,ash);o.data.materials.append(soot);o.data.materials.append(rime);o.data.materials.append(grit);lay=o.data.uv_layers.new(name='Paint');scx,scy=[(216,38),(174,47),(255,44)][i%3]
 for lp in o.data.loops:
  co=o.data.vertices[lp.vertex_index].co-c;xx=co.dot(u)*240/max(r,.01);yy=co.dot(v)*240/max(r,.01);lay.data[lp.index].uv=((scx+xx*7.8)/440,1-(scy-yy*8.2)/660)
 for j in range(4*N,6*N):slots[j]=3
 slots[-1]=3;skin(o,[[(n,1)]]*len(vs))
 for f,slot in zip(o.data.polygons,slots):f.material_index=slot;f.use_smooth=slot==0
 for k in range(8):
  angle=k*math.tau/8+t;px=c+(normal*1.72+u*float(math.cos(angle)*r*.65)+v*float(math.sin(angle)*r*.86))/240;end=px+(u*float(math.cos(angle)*.9)+v*float(math.sin(angle)*1.5)+normal*.6)/240
  points=[(220+v0.x*240,650-v0.z*240,v0.y*240) for v0 in [px,end]];tube('Unmarked broken seal edge',points,[.75,.18],rime,n,6)
 # Sparse crack relief across the otherwise unmarked obverse.
 a=c+(u*float(r*.54)+v*float(r*.31)+normal*2.29)/240;b=c+(u*float(r*.27)+v*float(r*.08)+normal*2.34)/240;e=c+(u*float(r*.11)+v*float(r*.12)+normal*2.35)/240
 points=[(220+p.x*240,650-p.z*240,p.y*240) for p in [a,b,e]];tube('Blank seal fracture',points,[.45,.47,.09],soot,n,6)
 if i not in (3,10): # Broken bands have interruptions visible at front and rear.
  nxt=seals[(i+1)%len(seals)];p=np.array((x,y,z));q=np.array(nxt[1:4]);rough('Fragmented circlet band',[p,p*.48+q*.52+[0,2,1],q],1.35,soot,'circlet',i*11)
 tests.append((n,n,'head'))
for s,pts in [('L',[(159,74,5),(168,112,6),(180,161,3)]),('R',[(276,69,8),(266,110,5),(253,157,3)])]:
 p=spline(pts);ts=np.linspace(0,1,len(p));weights=[[('circlet',1-t),('chest',t)] for t in ts];tube('Floating ash tether',p,[.52]*len(p),wire,weights,6)
# Small weathered silver garment closures and a hanging civic fob move with the coat.
for i,(x,y) in enumerate([(205,240),(204,256),(204,274),(206,297)]):joint('Civic coat closure',(x,y,-16),1.4,'spine')
for k in range(12):
 t=k/11;x=218+6*t;y=308+26*t
 path=[(x+1.28*math.cos(a),y+2.0*math.sin(a),-12.5+.51*math.sin(a)) for a in np.linspace(0,math.tau,12)];tube('Fob chain',path,[.44]*len(path),ash,'pelvis',6)
for n,target,stay in [('circlet','seal.4','head'),('head','head','vacancy.2'),('upper.L','hand.L','hand.R'),('upper.R','hand.R','hand.L'),('thigh.L','shoe.L','shoe.R'),('thigh.R','shoe.R','shoe.L'),('hem.L','vacancy.4','head'),('hem.R','vacancy.5','head')]:tests.append((n,target,stay))
exec(compile((w/'king-back.py').read_text(encoding='utf-8-sig'),'king-back','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
clear=[]
for x,y,cy,rx,dx,drop,z,parent,origin in seats:
 o=pt(x,(y+cy)*.5,z-5);hit,*_=bpy.context.scene.ray_cast(dg,o,Vector((0,1,0)),distance=10/240);clear.append(not hit)
assert all(clear),clear
gap=first(220,90);assert gap is None,gap
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'clearChairRims':sum(clear),'crownGapRayOpen':gap is None,'individualSealCount':len(seals)},indent=2));print(len(report),'poses, eight local chair voids and one floating crown gap passed.')


