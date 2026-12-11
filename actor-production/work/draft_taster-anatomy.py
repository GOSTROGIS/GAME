exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'forge','exec'))
C=[np.array(v,float) for v in [(214,167,-13),(323,182,4),(415,195,17),(494,208,31)]]
bone('chassis',(304,207,0),(387,217,10));bone('head',(163,175,-23),(110,124,-29),'chassis')
tongue=[(113,157,-25),(161,175,-33),(214,179,-52),(276,188,-39),(323,197,-36),(370,201,-28),(415,207,-24),(465,213,-8),(506,211,4),(549,204,1)];TB=makechain('tongue',tongue,'head')
for i,c in enumerate(C[:3]):bone(f'vent.{i}',c+[0,-21,-37],c+[0,18,-37],'chassis')
bone('valve',C[-1]+[6,0,-26],C[-1]+[9,38,-30],'chassis')
legs=[];limbs=[]
for i,c in enumerate(C[:3]):
 for j,side in enumerate((-1,1)):
  p=[c+[22,-3,side*33],c+[29,44,side*43],c+[19,89 if side<0 else 69,side*50],c+[-1,111 if side<0 else 90,side*54]];legs.append(p);limbs.append(makechain(f'walk.{i}.{j}',p,'chassis'))
fore=[[(81,157,7),(61,204,-7),(35,269,-25),(24,299,-34)],[(146,195,-56),(124,237,-66),(91,279,-77),(64,307,-87)]]
arms=[makechain(f'arm.{i}',p,'head') for i,p in enumerate(fore)]
setup()
def shell(c,r,half,bind,skip=False):
 for j in range(32):
  a=j*math.tau/32;b=(j+1)*math.tau/32
  if skip and (j>=26 or j<=6):continue
  vs=[c+[x,r*np.sin(t),-r*np.cos(t)] for x in (-half,half) for t in (a,b)];section_geom(vs,[(0,1,3,2)],bind,paint)
 for x in (-half,half):
  ring('Pressure barrel hoop',c+[x,0,0],(0,1,0),(0,0,1),r,r,3.2,bind,iron)
  for a in np.linspace(0,math.tau,15,endpoint=False):ball(c+[x, r*np.sin(a),r*np.cos(a)],(1.8,2.3,2.3),bind,edge)
portCenters=[]
for i,c in enumerate(C[:3]):
 r=45-i*4;hw=39-i*3;shell(c,r,hw,'chassis',True)
 for side in (-1,1):
  # Annular iron cheek encircles the copper tongue's passage through each furnace.
  q=c+[side*hw,0,0];ii=next(j for j in range(len(tongue)-1) if tongue[j][0]<=q[0]<=tongue[j+1][0]);aa,bb=np.array(tongue[ii]),np.array(tongue[ii+1]);tt=(q[0]-aa[0])/(bb[0]-aa[0]);inlet=aa*(1-tt)+bb*tt+np.array([0,(1 if ii%2 else -1)*4,-2])*np.sin(tt*np.pi);portCenters.append((ii,inlet));n=32
  for k in range(n):
   u=math.tau*k/n;v=math.tau*(k+1)/n
   vs=[center+[0,rr*np.sin(t),-rr*np.cos(t)] for center,rr in ((q,r*.96),(inlet,9)) for t in (u,v)]
   section_geom(vs,[(0,1,3,2)],'chassis',iron)
  ring('Copper guide port',inlet,(0,1,0),(0,0,1),9,9,1.5,'chassis',seam)
 # Recessed firebed, perimeter bezel, three individually bankable grille assemblies.
 box(c+[0,-1,-r*.31],(hw-4,r*.59,5),'chassis',heat)
 for j in range(5):
  x=(j-2)*hw*.42;aa=c+[x,-r*.85,-r*.53];bb=c+[x,r*.85,-r*.53];fib('Bowed grate bar',[aa,c+[x,0,-r*.96],bb],[3.9,4.5,3.9],f'vent.{i}',paint)
 for j in (-1,1):cyl('Door sill',c+[-hw,j*r*.72,-r*.66],c+[hw,j*r*.72,-r*.66],3.3,3.3,'chassis',iron)
 top=c+[0,-r-4,0];banded('Flared vent stack',top+[0,-21,0],c+[0,-r*.75,0],(15,24),'chassis')
 for j in range(8):
  a=j*math.tau/8;fib('Reinforced chimney neck',[top+[14*np.cos(a),-16,14*np.sin(a)],c+[24*np.cos(a),-r*.8,24*np.sin(a)]],[2.5,3],'chassis',iron)
 ring('Open chimney',top+[0,-21,0],(1,0,0),(0,0,1),14,14,2,'chassis',edge)
 if i<2:banded('Flexible coupling',c+[hw,0,0],C[i+1]-[hw,0,0],(23,25),'chassis')
for i,(a,b) in enumerate(zip(tongue,tongue[1:])):
 a,b=np.array(a,float),np.array(b,float);v=b-a;fib('Continuous copper tongue',[a,a+.45*v+[0,(1 if i%2 else -1)*4,-2],b],[5.4,6.4,5.4],TB[i],seam,14,5)
 ball(a,(5.4,5.4,5.4),TB[i],seam)
c=C[-1];banded('Terminal valve housing',c+[0,0,26],c+[0,0,-27],(40,40),'chassis');ring('Riveted terminal cover',c+[0,0,-28],(1,0,0),(0,1,0),37,37,2,'chassis',edge)
for a in np.arange(10)*math.tau/10:ball(c+[33*np.cos(a),33*np.sin(a),-30],(1.9,1.9,1.8),'chassis',edge)
p=c+[6,0,-34];q=c+[-2,51,-38];banded('Crank arm',p,q,(6,4.5),'valve');banded('Valve grip',q,q+[37,3,-4],(5,6),'valve');ball(p,(9,9,7),'valve')
a=np.array((103,107,-29));b=np.array((117,161,-32));banded('Masked cylindrical head',a,b,(23,29),'head');fib('Hot eye slit',[(89,146,-47),(103,146,-57),(121,141,-58)],[.9,2,1],'head',heat)
banded('Head to chest coupling',(115,151,-27),(119,200,-24),(21,24),'head')
banded('Shoulder yoke',(84,163,5),(147,192,-50),(18,20),'head')
banded('Front breast casting',(116,194,-22),(179,177,-12),(25,29),'chassis')
banded('Underframe',(153,189,-8),(474,224,30),(15,11),'chassis',iron)
for p,bs in zip(legs+fore,limbs+arms):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a=np.array(a);b=np.array(b);rad=(13,10,12)[j];ball(a,(rad*1.2,rad*1.15,rad*.96),bs[j]);banded('Piston limb',a,b,(rad*.94,rad*(1.28 if j==2 else .71)),bs[j])
 c=np.array(p[-1]);box(c+[0,0,4],(14,8,12),bs[-1]);boot(c+[-5,5,-13],20,bs[-1])
finish_meshes();tests=[(n,n,'chassis') for n in TB+['valve']+[f'vent.{i}' for i in range(3)]+[n for bs in limbs+arms for n in bs]]
def inspect():
 key='tongue.4';b=rig.pose.bones[key];b.rotation_mode='XYZ';b.rotation_euler.x=.37;dd=np.linalg.norm(coords()-rest,axis=1);tip=float(max(dd[gs==TB[-1]]));start=float(max(dd[gs==TB[0]]));assert tip>.08 and start<1e-5;b.rotation_euler.x=0
 strokes=[]
 for i in range(3):
  b=rig.pose.bones[f'vent.{i}'];b.rotation_mode='XYZ';b.rotation_euler.x=.47;dd=np.linalg.norm(coords()-rest,axis=1);mv=float(max(dd[gs==f'vent.{i}']));fixed=max(float(max(dd[gs==t])) for t in TB);assert mv>.04 and fixed<1e-5;strokes.append(mv);b.rotation_euler.x=0
  clearances=[]
 for j,c in portCenters:
  pts=rest[gs==TB[j]];q=np.array(pt(*c));near=pts[np.abs(pts[:,0]-q[0])<.022];assert len(near)>0
  gap=9/220-float(np.min(np.linalg.norm(near[:,1:]-q[1:],axis=1)));assert gap>0;clearances.append(gap)
 return evidence(dict(portClearances=clearances,tongueTipSweep=tip,unchangedRoot=start,independentShutterStrokes=strokes,continuousTongueSegments=len(TB),walkingLegs=len(limbs),frontArmChains=len(arms)))


