bone('axis',(106,291,30),(150,236,15));bone('perch',(183,346,-7),(206,306,-14),'axis');bone('bird',(203,325,-10),(220,266,-12),'perch');bone('head',(221,261,-8),(239,242,-19),'bird');bone('wing.play',(206,285,-18),(256,304,-33),'bird');bone('primaries',(256,304,-33),(325,300,-38),'wing.play');bone('wing.folded',(208,275,4),(174,327,9),'bird')
legs=[[(101,282,26),(52,294,35),(38,332,38),(40,410,38),(57,473,32)],[(137,352,-8),(108,392,-11),(111,424,-15),(113,470,-19),(154,520,-14)],[(180,364,37),(183,419,45),(185,447,43),(206,474,40),(228,482,32)],[(228,383,-27),(249,404,-33),(264,453,-38),(267,488,-37),(301,526,-36)],[(271,355,0),(289,378,8),(316,421,10),(327,463,11),(359,501,6)]]
for i,p in enumerate(legs,1):bset('limb.'+str(i),p,'axis',['root','knuckle','ankle','jaw'])
def ringpt(i,t):
 u=i/6;cx=126+121*u;cy=269+30*u;rx=26+29*u;rz=71+24*u;return (cx+rx*np.cos(t)+7*np.sin(t),cy+rz*np.sin(t),28-42*u+34*np.cos(t+.17))
for i in range(7):bone('rib.'+str(i+1),ringpt(i,-math.pi/2),ringpt(i,-.8),'axis')
bone('resonance',(321,307,-26),(395,319,-25),'wing.play')
setup()
for i in range(7):
 n='rib.'+str(i+1);ts=np.linspace(-math.pi/2,1.5*math.pi,105);p=[ringpt(i,t) for t in ts];rr=[3.3+1.0*np.sin(t)**2+i*.19+.21*np.sin(13*t+i) for t in ts];tube('Continuous osseous rib',p,rr,paint,n,13,.96,True)
 for t in [-1.5,-1.38,1.5,2.91]:
  c=ringpt(i,t);bindjoint('Rib ligature',c,(3.4+i*.13),n)
 tests.append((n,n,'head'))
for t in [-math.pi/2,math.pi/2,math.pi]:
 path=[ringpt(i,t) for i in range(7)];rod('Narrow ligament spine',path,[3.2]*7,green,'axis',10)
for i in range(16):
 arch=spline([(86,279,31),(94,234,31),(114,198,29),(135,168,23),(151,155,22),(163,173,19),(185,194,7)],4);q=arch[round(i*24/15)];p=tuple(q);v=(p[0]+7,p[1]-3,p[2]);shaped('Nuchal vertebra',[p,v,(v[0]-2,v[1]-6,v[2]+2)],[4.6,5.6,2.1],'axis')
 shaped('Weathered neural spine',[p,(p[0]-7,p[1]-6,p[2]),(p[0]-11,p[1]-11,p[2]+1)],[3.1,2.0,.31],'axis',ivory)
for i,p in enumerate(legs,1):
 pre='limb.'+str(i)
 for j,n in enumerate(['root','knuckle','ankle']):
  b=pre+'.'+n;a=np.array(p[j]);end=np.array(p[j+1]);phalanx('Borrowed phalanx',a,end,[5.1,5.5,5.1][j],b);bindjoint('Knotted green tendon',a,[4.9,5.2,4.8][j],b)
  for f in [.15,.77]:
   c=a*(1-f)+end*f;bindjoint('Condyle',c,4.15,b)
 a=np.array(p[3]);b=np.array(p[4]);d=b-a;c=a*.48+b*.52+[0,10,0];e=b+[4.3,-7,0];path=[a,c,b,e];shaped('Mandible runner',path,[5,6.2,4.7,.45],pre+'.jaw')
 for k in range(7):
  f=.18+k*.105;q=a*(1-f)+b*f+[0,8*np.sin(math.pi*f),0];tip=q+[2.0,-4.6,0];shaped('Individual jaw tooth',[q,tip],[1.2,.22],pre+'.jaw',tooth)
 tests.append((pre+'.knuckle',pre+'.jaw','bird'))
def feather(name,a,b,r,bind):
 a=np.array(a);b=np.array(b);d=b-a;perp=np.array([-d[1],d[0],0]);perp/=max(1,np.linalg.norm(perp));vs=[];fs=[]
 for t in np.linspace(0,1,13):
  c=(1-t)*a+t*b+perp*(2.6*np.sin(t*math.pi));wid=.16+r*np.sin(t*math.pi)**.70
  for side,dep in [(-1,0),(0,-1.3),(1,0),(0,1.0)]:vs.append(pt(*(c+perp*side*wid+[0,0,dep])))
 for k in range(12):
  for j in range(4):fs.append((k*4+j,k*4+(j+1)%4,k*4+4+(j+1)%4,k*4+4+j))
 o=obj(name,vs,fs,coal);uv(o);o.data.materials.append(paint)
 for f in o.data.polygons:
  if f.normal.y<-.30:f.material_index=1
 skin(o,[[(bind,1)]]*len(vs))
# Single nested carrion bird with one compact folded wing and one extended musical wing.
shaped('Nested black bird body',[(193,344,-3),(199,321,-5),(206,297,-9),(217,274,-12),(224,261,-12)],[6,16,22,17,10],'bird',paint)
shaped('Carrion crown',[(220,266,-12),(226,254,-14),(233,247,-16),(240,248,-16)],[10,15,12,8],'head',paint)
shaped('Beak upper margin',[(237,247,-16),(250,247,-18),(259,251,-19),(266,257,-19)],[5.3,4.2,2.2,.22],'head',paint)
shaped('Beak lower margin',[(238,253,-16),(248,260,-16),(258,264,-18)],[3.2,2.4,.20],'head',paint)
eye=mat('Bird eye',(.04,.041,.035),.48,.16);tube('Eye glint',[(237,242,-27),(237,242,-29)],[1.6,1.2],eye,'head',9)
for i in range(11):
 k=i/10;feather('Folded black covert',(212-4*k,274+25*k,1),(175+10*k,322+26*k,4),4.8,'wing.folded')
for i in range(14):
 k=i/13;feather('Primary feather',(243+21*k,298-7*k,-34),(258+86*k,350-69*k,-35-6*k),5.3,'primaries')
for i in range(18):
 k=i/17;feather('Layered playing-wing covert',(204+25*k,282-1*k,-26),(229+85*k,327-39*k,-36),5.8,'wing.play')
for j in range(3):
 for i in range(13):
  t=-.84+1.6*i/12;px=322+29*j+24*np.cos(t);py=307+57*np.sin(t)+3*j;d=-29+2*j+2*np.sin(i);p=(px,py,d);tube('Compressed tooth dust',[p,(px+.75,py+.75,d-.5),(px+.2,py+1.9,d)],[.48,1.12,.24],tooth,'resonance',7)
tests.extend([('bird','head','limb.1.jaw'),('head','head','wing.folded'),('wing.play','primaries','wing.folded'),('primaries','primaries','head'),('wing.folded','wing.folded','primaries'),('resonance','resonance','axis')])
def check():
 # Probe between individual near-side ribs, before the sheltered bird behind them.
 openings=[]
 for i in range(6):
  a=np.array(ringpt(i,math.pi));b=np.array(ringpt(i+1,math.pi));p=(a+b)*.5;p[1]-=12
  hit,*_=bpy.context.scene.ray_cast(dg,pt(*p)-Vector((0,.040,0)),Vector((0,1,0)),distance=.08);openings.append(not hit)
 assert sum(openings)>=4,openings
 return {'individualRibs':7,'clearCageSamples':sum(openings),'nestedBirds':1,'extendedPlayingWings':1,'articulatedJawSupports':5}

# Sockets attach each walking limb to the nearest rib, keeping the underside free.
for i,p in enumerate(legs,1):
 root=np.array(p[0]);near=min([ringpt(k,t) for k in range(7) for t in np.linspace(0,math.tau,90)],key=lambda v:np.linalg.norm(np.array(v)-root));mid=(root+near)*.5
 shaped('Ligament socket to rib cage',[near,mid,root],[4.5,5.0,4.2],'axis',green)
for i in range(7):
 for t in [-1.47,1.49,3.12]:
  x,y,z=ringpt(i,t);n='rib.'+str(i+1)
  for j in range(3):
   a=j*1.18;ts=np.linspace(0,math.tau,21)
   pts=[(x+5.4*np.cos(q),y+2*np.sin(q)+j*1.7-2,z+4.8*np.sin(q)+.9*np.cos(q-a)) for q in ts]
   tube('Mold-green rib lash',pts,[.64]*len(pts),green,n,7)
# Layer actual dark covert geometry down the front of the nested neck and breast.
for j in range(4):
 for k in range(5):
  x=215+3.1*k-2*j;y=257+j*8.5;d=-23-2*np.sin(k*.8);feather('Dark throat covert',(x,y,d),(x-3.2+j*.2,y+11.5,d+.8),2.4,'head' if j==0 else 'bird')
for j in range(16):
 t=j/15;x=208+29*t;y=282+24*t;d=-28
 feather('Small shoulder covert',(x,y,d),(x+9,y+7+4*t,d-2.8),2.9,'wing.play')
# The illustration projects bright bone against black. Sample intact rib texture for unseen cross-sections.
pix=np.empty(len(native.pixels),dtype=np.float32);native.pixels.foreach_get(pix);pix=pix.reshape(native.size[1],native.size[0],4)
for o in list(bpy.context.scene.objects):
 if o.type!='MESH' or not any(q in o.name for q in ['osseous rib','phalanx','Mandible','vertebra']):continue
 lay=o.data.uv_layers.active
 if not lay:continue
 for f in o.data.polygons:
  c=f.center;sx=(W*.5+c.x*220)/W;sy=1-(H*.96-c.z*220)/H
  if pix[min(max(int(sy*native.size[1]),0),native.size[1]-1),min(max(int(sx*native.size[0]),0),native.size[0]-1),:3].max()>.045:continue
  for lp in f.loop_indices:
   v=o.data.vertices[o.data.loops[lp].vertex_index].co;ox=W*.5+v.x*220;oy=H*.96-v.z*220
   # The cream shell of the front rib supplies a natural porous ivory patch.
   xx=194+4*np.sin(oy*.073)+1.2*np.cos(ox*.77);yy=245+6*np.cos(ox*.13)+4*np.sin(oy*.05);lay.data[lp].uv=(xx/W,1-yy/H)
