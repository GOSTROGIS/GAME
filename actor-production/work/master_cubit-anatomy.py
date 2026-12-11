bone('chassis',(209,569,22),(209,541,22))
bone('measure.tilt',(208,562,21),(207,193,21),'chassis')
arm=[(181,183,-27),(139,346,-34),(159,505,-36),(152,552,-40)]
pins=makechain('spine',arm,'measure.tilt')
left=[(91,204,1),(66,275,-8),(39,360,-12),(41,423,-15)]
right=[(298,202,7),(323,264,-4),(374,260,-8)]
L=makechain('caliper',left,'measure.tilt');R=makechain('gaff',right,'measure.tilt')
bone('plumb',(342,275,0),(342,415,0),R[-1])
legA=[(262,321,14),(259,395,9),(332,465,3),(307,582,-2)]
legB=[(184,330,52),(215,421,57),(261,505,53),(307,582,40)]
A=makechain('support.near',legA,'measure.tilt');B=makechain('support.far',legB,'measure.tilt')
fingers=[[(127,550,-39),(119,572,-39),(115,585,-31)],[(140,551,-47),(132,579,-48),(126,594,-40)],[(151,554,-48),(146,583,-49),(140,599,-40)],[(161,554,-43),(158,581,-44),(151,596,-36)],[(180,540,-33),(192,555,-39),(191,579,-41),(196,606,-35)]]
F=[makechain('digit.'+str(i),finger,pins[-1]) for i,finger in enumerate(fingers)]
for i,sg in enumerate((-1,1)):bone('pincer.'+str(i),(40+sg*8,427,-15),(40+sg*9,480,-15),L[-1])
setup()
# Single enormous human forearm with eccentric radius, ulnar notch, wrist and a broad articulated hand.
def section(n,levels,b):
 rings=[];fs=[];N=30
 for x,y,z,rx,rz in levels:
  rings.extend([(x+rx*np.cos(i*math.tau/N),y,z+rz*np.sin(i*math.tau/N)) for i in range(N)])
 for j in range(len(levels)-1):
  for i in range(N):fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(levels)-1)*N,len(levels)*N))]);return polybody(n,rings,fs,b)
section('Elongated ulna and radius',[(183,155,-17,9,9),(180,162,-22,21,17),(178,182,-24,25,24),(169,222,-27,22,21),(163,247,-30,19,17),(152,294,-34,19,17),(142,326,-33,17,14),(136,347,-34,13,15)],pins[0])
section('Ridged forearm',[(139,329,-34,13,14),(143,346,-34,21,18),(149,369,-36,19,19),(151,391,-37,19,18),(155,441,-37,15,13),(159,483,-37,16,15),(159,504,-36,21,17)],pins[1])
section('Broad metacarpals',[(159,498,-35,20,17),(160,514,-39,23,17),(155,536,-40,34,19),(151,551,-41,37,17),(150,559,-41,28,12)],pins[2])
for i,ps in enumerate(fingers):
 for j,(a,b) in enumerate(zip(ps,ps[1:])):
  xyz=np.array(a);xyz2=np.array(b);ext=8.4 if i<4 else 8
  tube('Phalanx', [xyz,xyz*.78+xyz2*.22,xyz*.30+xyz2*.70,xyz2],[ext,ext*.93,ext*.82,ext*.72],paint,F[i][j],14,.84,True)
  collar('Announced knuckle',xyz,xyz2,ext,F[i][j],brass)
  sphere('Raised knuckle',a,(ext*.92,ext*.76,ext*.8),F[i][j],paint)
 end=np.array(ps[-1]);sphere('Worn fingertip',end,(5.5,6.5,6),F[i][-1],paint)
for j,(one,two) in enumerate(zip(arm,arm[1:])):
 a=np.array(one);b=np.array(two)
 if j<2:
  for z in ((.41,) if j==0 else (.22,.9)):
   p=a+(b-a)*z;v=(b-a)*.042;link('Spine strap',p,p+v,23,pins[j],paint,steps=18);link('Rolled brass band',p,p+v*.26,23.8,pins[j],brass,steps=18)
# Instruments read as towers, with casings open between their thin uprights.
for cx,ybase,high,rr,dd in [(189,162,141,19,18),(153,160,87,10,24),(222,160,78,11,23),(211,311,62,7,20),(190,509,89,10,37)]:
 key='measure.tilt'
 link('Spire glass',(cx,ybase,dd),(cx,ybase-high*.70,dd),rr*.60,key,shell,steps=18)
 for i in range(8):
  x=rr*.77*np.cos(i*math.tau/8);z=rr*.77*np.sin(i*math.tau/8)
  link('Colonnette',(cx+x,ybase,dd+z),(cx+x,ybase-high*.66,dd+z),1.8,key,brass)
 for frac,sz in [(0,1.1),(.13,1),(.60,.92),(.68,1),(.72,.85)]:
  hh=ybase-high*frac;link('Gilt gallery',(cx,hh,dd),(cx,hh-3,dd),rr*sz,key,paint,steps=20)
 tube('Needle spire',[(cx,ybase-high*.68,dd),(cx,ybase-high*.77,dd),(cx,ybase-high*.83,dd),(cx,ybase-high,dd)],[rr,rr*.60,rr*.21,.5],paint,key,16,1,True)
# Arched neck bearing ties the organ tower visibly into the arm socket and both shoulder trunnions.
for dd in (-19,22):
 ps=[(145,210,dd),(145,183,dd),(153,159,dd),(170,149,dd),(193,148,dd),(210,157,dd),(224,181,dd),(226,209,dd)]
 tube('Arched gilt neck race',ps,[7,7,7,8,8,7,7,7],paint,'measure.tilt',12,.9,True)
for xx in (149,223):
 for yy in (159,203):
  bandbeam('Through bearing',(xx,yy,-21),(xx,yy,29),7,'measure.tilt')
for x,ywid in ((154,8),(189,15),(221,8)):
 bandbeam('Gothic organ pedestal',(x,151,20),(x,171,20),ywid,'measure.tilt')
for dd in (13,38):
 section('Deep iron apron',[(194,312,dd,56,5),(194,318,dd,60,6),(194,338,dd,59,6),(194,343,dd,54,4)],'measure.tilt')
def machine(n,ps,bs,rad):
 for j,(aa,bb) in enumerate(zip(ps,ps[1:])):
  a=np.array(aa);b=np.array(bb);v=b-a;ort=np.array([v[1],-v[0],0]);ort=ort/np.linalg.norm(ort)
  bandbeam(n+' spar',a,b,rad,bs[j])
  for sg in (-1,1):link(n+' edge',a+ort*rad*.70,b+ort*rad*.70,2,bs[j],brass)
  for t in np.linspace(.20,.82,6):
   p=a+t*v+np.array([0,0,-rad*.84]);link('Etched increment',p-ort*rad*.3,p+ort*rad*.3,1,bs[j],brass)
  sphere(n+' hinge',a,(rad*1.33,rad*1.2,rad*1.09),bs[j],paint)
  line('Hinge stud',[(a[0],a[1],a[2]-rad*.72),(a[0],a[1],a[2]-rad*1.18)],rad*.46,bs[j],brass)
for n,p,bb,r in [('Caliper arm',left,L,11),('Gaff arm',right,R,12),('Stepping front arc',legA,A,13),('Stepping rear arc',legB,B,12)]:machine(n,p,bb,r)
machine('Axle',[(91,204,1),(176,210,8),(210,209,6),(298,202,7)],['measure.tilt']*3,9)
for i,sg in enumerate((-1,1)):
 ps=[(40+sg*8,427,-15),(40+sg*13,444,-15),(40+sg*9,463,-18),(40+sg*7,483,-15)]
 tube('Forceps half',ps,[5,4,2.4,.4],paint,'pincer.'+str(i),10,1,True)
link('Caliper cuff',(41,412,-15),(41,433,-15),15,L[-1],paint,steps=10)
link('Gaff pointer',(369,260,-8),(414,260,-8),8,R[-1],brass,.4)
link('Plumb string',(342,262,0),(342,401,0),1.2,'plumb',brass)
tube('Suspended datum',[(342,390,0),(342,404,0),(342,436,0)],[2,9,.4],paint,'plumb',12,1,True)
# Real open-sided cabinet, with a ladder, through-depth crossbars and a raised shoe at rest.
for d in (12,54):
 for a,b in [((110,311,d),(262,311,d)),((110,341,d),(262,341,d)),((110,311,d),(110,341,d)),((262,311,d),(262,341,d)),((222,214,d),(222,310,d)),((272,214,d),(272,310,d)),((222,216,d),(272,216,d))]:
  bandbeam('Open cabinet',a,b,5,'measure.tilt')
 for y in (241,261,281,301):link('Ladder rung',(224,y,d),(271,y,d),2.1,'measure.tilt',iron)
for x in (110,261):
 for yy in (311,340):bandbeam('Cabinet stay',(x,yy,12),(x,yy,54),4,'measure.tilt')
for dd in (10,50):
 machine('Level runner',[(90,546,dd),(183,553,dd),(309,582,dd)],['chassis','chassis'],10)
for xx,yy in [(91,546),(310,581)]:bandbeam('Sole axle',(xx,yy,-1),(xx,yy,60),12,'chassis')
# Mark full and partial bone graduations in a measured uninterrupted run along the shin, each with its own end caps.
v=np.asarray(legA[-1])-np.asarray(legA[-2]);v=v/np.linalg.norm(v);start=np.asarray(legA[-2])+np.array([-5,7,-13]);marks=[]
for i,size in enumerate((15,15,15,15,15,15,8)):
 a=start+i*16.5*v;b=a+size*v;link('Living Measure unit '+str(i+1),a,b,1.7,A[-1],chalk);marks.append((a,b))
tests=[(n,n,'chassis') for n in [*pins,*L,*R,*A,*B,'plumb','pincer.0','pincer.1',*[p[-1] for p in F]]]+[('measure.tilt',pins[0],'chassis')]
def inspect():
 # Pose the entire rod toward the floor about its axle, independently of the sole. Evaluate transformed vertices after GLB re-import.
 from mathutils import Quaternion,Vector
 b=rig.pose.bones['measure.tilt'];axis=b.bone.matrix_local.to_3x3().inverted()@Vector((1,0,0));b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,math.radians(72));posed=coords();ix=gs==pins[0];still=gs=='chassis';drop=float(np.mean(rest[ix,2]-posed[ix,2])/height);drift=float(np.max(np.linalg.norm(rest[still]-posed[still],axis=1)));b.rotation_quaternion.identity();bpy.context.view_layer.update()
 assert drop>.28 and drift<1e-5,(drop,drift)
 # Reimported chalk geometry has 7 independent drawn segments. Read lengths from mesh components directly along the normalized shin direction.
 gobj=objs[0];mesh=gobj.data;chalkidx=next(i for i,m in enumerate(mesh.materials) if m and m.name.startswith('Chalk guide'));edgeverts={j for p in mesh.polygons if p.material_index==chalkidx for j in p.vertices}
 worldDir=Vector((v[0],v[2],-v[1]));coords1=sorted(set(round((gobj.matrix_world@mesh.vertices[i].co).dot(worldDir)*220,2) for i in edgeverts));split=[]
 for x in coords1:
  if not split or x-split[-1][-1]>.12:split.append([x])
  else:split[-1].append(x)
 knots=[float(np.mean(ss)) for ss in split];assert len(knots)==14,knots
 units=[round(knots[2*i+1]-knots[2*i],2) for i in range(7)];assert max(units[:6])-min(units[:6])<.09 and 7.8<units[-1]<8.2,units
 return evidence(dict(equalUnitsThenPartial=units,layDownNormalizedHeightDrop=drop,soleDrift=drift,independentDigits=5))

