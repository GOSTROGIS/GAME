# The shell follows the high arch of the original painting. Paired rows follow the planted, lifted and descending reference feet.
xs=np.array([18,35,59,88,120,149,176,199,226,247,274,297,320,347,369,390,416,444,468,491,515,543,572,595,611],dtype=float)
top=np.array([259,230,211,201,196,194,184,176,159,146,131,120,114,110,114,121,138,158,175,188,197,199,201,210,238],dtype=float)
front=np.array([259,247,239,233,226,224,219,213,201,185,158,143,132,126,130,139,157,178,195,206,216,223,224,228,238],dtype=float)
def interp(x,values):return float(np.interp(x,xs,values))
def upper(x):return interp(x,top)
def lower(x):return interp(x,front)
def width(x):return (27+7*math.sin(x*.018)**2)*min(1,max(.035,(x-17)/38),max(.035,(612-x)/34))
def zpath(x):return 5+11*math.sin((x-25)/136)
chains=np.linspace(31,596,10)
for i,x in enumerate(chains):
 nx=chains[min(i+1,9)] if i<9 else x+12;bone('body.'+str(i+1),(x,lower(x),zpath(x)),(nx,lower(nx),zpath(nx)),None if i==0 else 'body.'+str(i))
def parent_index(x):return min(9,max(0,int(np.argmin(np.abs(chains-x)))))
# Positions correspond to the individual joints and toe contacts visible at the front of the concept.
roots=[62,89,117,146,173,198,222,245,268,290,311,333,350,370,388,408,429,451,476,502,528,552,578,599]
toes=[(27,299),(51,308),(96,309),(141,306),(172,302),(201,301),(224,292),(253,287),(274,285),(306,267),(329,246),(353,229),(342,244),(360,249),(382,259),(401,261),(428,272),(452,284),(473,281),(506,283),(542,280),(572,280),(602,279),(632,264)]
legs=[]
for i,(x,near_tip) in enumerate(zip(roots,toes),1):
 for s,j in [('near',1),('far',-1)]:
  shift=(0 if j>0 else 6.6);rx=x+shift;z=zpath(x)-j*width(x)*.73;tip=np.array((near_tip[0]+(9 if j<0 else 0),near_tip[1]-(8 if j<0 else 0),z-j*12))
  root=np.array((rx,lower(rx)+3.2,z));delta=tip-root;arch=[-6+12*np.sin(i*.32),-3.7,-j*4];p0=root;p1=root+delta*.24+arch;p2=root+delta*.49+np.array(arch)*1.24;p3=root+delta*.78+np.array(arch)*.8
  ps=[tuple(q) for q in [p0,p1,p2,p3,tip]];n='step.'+s+'.'+str(i)
  bset(n,ps,'body.'+str(1+parent_index(x)),['socket','middle','distal','toe']);legs.append((n,x,ps))
setup()
deep=mat('Soft matte ligament and chitin',(.071,.064,.032),.08,.84);bonegold=mat('Aged reliquary plate',(1,1,1),.35,.45);tree=bonegold.node_tree;nd=tree.nodes.new('ShaderNodeTexImage');nd.image=native;tree.links.new(nd.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
def bodycoord(x,angle,roof=True,offs=0):
 u=math.cos(angle);v=math.sin(angle);hi=upper(x);lo=lower(x);cy=lo-1.6 if roof else lo+8.6*min(1,(x-18)/38,(611-x)/35)
 # Closed continuous cross sections with a protected ventral surface; adjacent plates overlap longitudinally.
 rz=max(2.2,lo-hi)*(1 if roof else .55);y=cy-v*(rz if v>0 else (4.1 if roof else 9.5));z=zpath(x)+width(x)*u*(1 if roof else .78)
 return (x,y,z+offs)
# Continuous internal case shell is a single closed mesh. Armored plate seams never cut the reliquary into free pieces.
vs=[];fs=[];weights=[];N=28
for x in np.linspace(18,611,141):
 for j in range(N):
  t=math.tau*j/N;p=bodycoord(x,t,False);vs.append(pt(*p));fraction=np.clip((x-31)/(596-31)*9,0,9);a=min(int(fraction),8);weights.append([('body.'+str(a+1),1-fraction+a),('body.'+str(a+2),fraction-a)])
for i in range(140):
 for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
fs.extend([tuple(reversed(range(N))),tuple(range(140*N,141*N))]);o=obj('Gilded reliquary closed core',vs,fs,deep);uv(o);skin(o,weights)
# Every outer plate has a curved crest, two turned edges, and a sealed back wall. The finger feet attach below it.
cuts=[18,61,98,136,169,202,232,260,285,309,338,366,396,424,453,479,505,532,560,585,611]
for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
 vs=[];fs=[];slots=[];coords=[];ts=np.linspace(0,1,9);N=40;parent='body.'+str(parent_index((a+b)*.5)+1)
 for f in ts:
  for j in range(N):
   t=j/N*math.tau;edge=max(0,math.sin(t));slant=7.8*edge-2*(1-edge)
   x=np.clip((a*(1-f)+(b+2.2)*f)+slant*np.sin(math.pi*(a+(b-a)*f-18)/593),18,611);p=np.array(bodycoord(x,t));p[1]-=1.4*np.sin(f*math.pi)*edge+.42*math.sin(f*math.pi*2+t*3)*edge;p[2]+=(1.1+.8*np.sin(math.pi*f))*math.cos(t)
   vs.append(pt(*p));sx=np.clip(x,21,608);sy=upper(sx)+np.clip((p[1]-upper(sx))/max(1,lower(sx)-upper(sx)),.12,.91)*(lower(sx)-upper(sx));coords.append((sx/W,1-sy/H))
 for m in range(len(ts)-1):
  for j in range(N):fs.append((m*N+j,m*N+(j+1)%N,(m+1)*N+(j+1)%N,(m+1)*N+j));slots.append(0 if math.sin((j+.5)*math.tau/N)>-.03 else 1)
 fs.extend([tuple(reversed(range(N))),tuple(range((len(ts)-1)*N,len(ts)*N))]);slots.extend([1,1]);o=obj('Overlapping reliquary casing plate',vs,fs,bonegold);o.data.materials.append(deep);lay=o.data.uv_layers.new(name='Paint')
 for lp in o.data.loops:lay.data[lp.index].uv=coords[lp.vertex_index]
 for face,slot in zip(o.data.polygons,slots):face.material_index=slot
 skin(o,[[(parent,1)]]*len(vs))
 lip=[]
 for t in np.linspace(-.04,math.pi+.04,40):
  edge=max(0,math.sin(t));x=np.clip(b+(7.8*edge-2*(1-edge))*math.sin(math.pi*(b-18)/593),18,611);p=np.array(bodycoord(x,t));p[1]-=.3;p[2]+=1.18*np.cos(t);lip.append(p)
 tube('Worn gilded casing seam',lip,[.88]*len(lip),gilt,parent,7)
for n,x,p in legs:
 for i,m in enumerate(['socket','middle','distal','toe']):
  a=np.array(p[i]);b=np.array(p[i+1]);bind=n+'.'+m;r=[6.20,5.10,4.10,3.05][i]
  if i<3:
   phalanx('Holy finger-bone segment',a,b,r,bind);bindjoint('Mold ligament knuckle',p[i],r*.83,bind)
   # Fine worn-gold bands on the ends reinforce phalanx morphology without fusing adjacent legs.
   a1=.94*a+.06*b;a2=.87*a+.13*b;tube('Gilded phalanx collar',[a1,a2],[r*.90,r*.86],gilt,bind,8)
  else:shaped('Tooth-white extremity',[a,.54*a+.46*b,b],[r,1.6,.17],bind,tooth)
 tests.append((n+'.socket',n+'.toe','step.'+('far' if '.near.' in n else 'near')+'.1.toe'))
for k in [2,5,8]:tests.append(('body.'+str(k),'body.10','step.near.1.toe'))
def check():
 gaps=[first(x,y) is None for x,y in [(300,285),(320,278),(345,274),(370,286),(395,290),(420,296)]]
 assert all(gaps),gaps
 return {'closedCasingCount':1,'overlappingArmorPlates':len(cuts)-1,'pairedArticulatedLegRows':len(roots),'clearUnderbodySamples':sum(gaps)}

# Place matte, interlocking chitin knobs around the belly at every mounting collar.
for i,x in enumerate(roots):
 parent='body.'+str(1+parent_index(x));lo=lower(x);wc=width(x)
 for side in [-1,1]:
  yy=lo+7.0;zz=zpath(x)+side*wc*.76;path=[(x-7,yy,zz),(x-3,yy+1.7,zz+side*1.8),(x+3,yy+1.3,zz+side*1.4),(x+7,yy,zz)]
  shaped('Ligament mounting lobe',path,[2.3,5.4,4.8,1.8],parent,green)
  for j in range(2):
   q=[(x-5,yy-2+j*1.8,zz+side*3.8),(x,yy+1.5+j,zz+side*5.2),(x+4,yy+j*2,zz+side*3.8)]
   shaped('Raised ligament fiber',q,[.63,.93,.41],parent,deep)
# A forward projection can land on the surrounding black on a bent phalanx.
# Reproject each surface to a contiguous, worn ivory patch inside the same source plate.
pix=np.empty(len(native.pixels),dtype=np.float32);native.pixels.foreach_get(pix);pix=pix.reshape(native.size[1],native.size[0],4)
for o in list(bpy.context.scene.objects):
 if o.type!='MESH' or not o.data.uv_layers or not o.name.startswith(('Holy finger','Overlapping reliquary')):continue
 lay=o.data.uv_layers.active
 for f in o.data.polygons:
  if f.material_index!=0:continue
  loopdata=[lay.data[k].uv.copy() for k in f.loop_indices];samples=[pix[int(np.clip(v.y*native.size[1],0,native.size[1]-1)),int(np.clip(v.x*native.size[0],0,native.size[0]-1)),:3].max() for v in loopdata]
  if min(samples)>.049:continue
  for k in f.loop_indices:
   v=o.data.vertices[o.data.loops[k].vertex_index].co;ox=W*.5+v.x*220;oy=H*.96-v.z*220
   sx=88+13*np.sin(ox*.032)+4*np.sin(oy*.14);sy=211+3.5*np.cos(oy*.14)+2*np.sin(ox*.12);lay.data[k].uv=(sx/W,1-sy/H)
