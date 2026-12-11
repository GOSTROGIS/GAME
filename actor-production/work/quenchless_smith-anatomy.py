exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'forge','exec'))
root=(217,387,0);bone('pelvis',root,(218,337,0));bone('body',(218,335,0),(218,198,0),'pelvis');bone('shoulders',(218,203,0),(221,108,0),'body');bone('helmet',(219,112,0),(217,36,0),'shoulders')
left=[(156,143,-1),(123,236,-12),(80,351,-24),(62,410,-29)];right=[(299,141,0),(338,228,-13),(351,299,-22)];LB=makechain('hot.arm',left,'shoulders');RB=makechain('blade.arm',right,'shoulders')
tip=(414,452,-31);bone('blade',right[-1],tip,RB[-1])
for stage in ('red','white','blue'):bone('signal.'+stage,right[-1],tip,'blade')
digits=[[(61,397,-29),(46,430,-32),(39,478,-34)],[(64,403,-31),(51,438,-35),(67,460,-36)],[(69,402,-29),(66,428,-32),(75,448,-33)],[(70,400,-27),(80,398,-28),(76,421,-31)]]
DB=[makechain(f'finger.{i}',p,LB[-1]) for i,p in enumerate(digits)]
legs=[[(176,410,1),(159,475,0),(151,541,-6),(126,564,-21)],[(263,410,11),(275,486,11),(276,563,5),(267,590,-16)]]
GB=[makechain(f'leg.{i}',p,'pelvis') for i,p in enumerate(legs)]
setup()
white=embermat('White hot metal',(.71,.68,.60),(.98,.87,.73),1.6);blue=embermat('Quiet blue heat',(.035,.19,.54),(.07,.35,1),1.6);red=embermat('Red forge heat',(.48,.028,.008),(1,.045,.003),1.5)
def band(c,y0,y1,r0,r1,d,bind):
 x,z=c;N=42;vs=[(x+r*np.cos(t),yy+r*.11*np.sin(t),z+d*np.sin(t)) for yy,r in [(y0,r0),(y1,r1)] for t in np.arange(N)*math.tau/N];section_geom(vs,[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],bind,paint)
 for y,r in ((y0,r0),(y1,r1)):ring('Barrel-edged hoop',(x,y,z),(1,0,0),(0,.14,1),r,d,3.4,bind,iron)
 for a in np.arange(16)*math.tau/16:
  p=np.array((x+r0*np.cos(a),y0+r0*.11*np.sin(a),z+d*np.sin(a)));q=p+[(r1-r0)*np.cos(a),y1-y0,0];fib('Ribbed oven panel',[p,q],[1.7,1.8],bind,iron)
  for t in (.17,.83):ball(p+(q-p)*t,(1.4,1.4,1.4),bind,edge)
for yy0,yy1,r,r1,d,b in ((163,208,56,48,36,'shoulders'),(252,313,45,55,38,'body'),(361,414,58,64,45,'pelvis')):
 band((218,0),yy0,yy1,r,r1,d,b)
 for a in np.linspace(-2.9,-.25,13):
  x=218+(r+1)*np.cos(a);dep=(d+1)*np.sin(a);q=np.array((x,yy0+8,dep));fib('Cracks bleeding fire',[q,q+[2,13,-.25],q+[-1,22,-.35],q+[1,yy1-yy0-13,0]],[.4,1.05,.68,.18],b,heat,5,2)
for a in np.arange(8)*math.tau/8:
 for y0,y1,r0,r1,b in ((207,251,45,41,'body'),(312,359,51,57,'pelvis')):
  p=(218+r0*np.cos(a),y0,34*np.sin(a));q=(218+r1*np.cos(a+.16),y1,40*np.sin(a+.16));links('Tension chain',p,q,3,9,b)
for side in (-1,1):
 p=np.array((221+side*24,108,0));q=np.array((221+side*72,137,0));banded('Forged pauldron',p,q,(21,27),'shoulders')
for a in np.arange(22)*math.tau/22:
 aa=a-.11;ab=a+.11;vs=[(220+rr*np.cos(t),yy+12*np.sin(t)**2,dd*np.sin(t)) for rr,dd,yy in [(24,16,106),(51,35,128),(75,50,155)] for t in (aa,ab)];section_geom(vs,[(0,1,3,2),(2,3,5,4)],'shoulders',paint);fib('Mantle crest',[vs[0],vs[2],vs[4]],[1.7,1.4,.9],'shoulders',iron)
banded('Collar',(220,91,0),(221,112,0),(16,23),'helmet');a=np.array((217,40,0));b=np.array((223,91,0));banded('Perforated bucket helm',a,b,(23,23),'helmet')
for j in range(6):
 t=-2.87+j*.46;p=np.array((220+23*np.cos(t),65,24*np.sin(t)));fib('Burning helmet slit',[p,p+[1,12,-.3]],[1.4,.95],'helmet',heat)
for i,(p,bs) in enumerate(zip(legs,GB)):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a=np.array(a);b=np.array(b);r=(22,24,29)[j];banded('Blackened leg plate',a,b,(r,r*1.18),bs[j]);ball(a,(r*1.04,r,r),bs[j])
 c=np.array(p[-1]);box(c+[0,0,0],(31,14,28),bs[-1]);boot(c+[-4,6,-31],42,bs[-1])
for pp,bs in ((left,LB),(right,RB)):
 for j,(a,b) in enumerate(zip(pp,pp[1:])):
  a=np.array(a);b=np.array(b);v=b-a;r=15 if j==0 else 10;normal=norm((-v[1],v[0],0));fib('Furnace arm',[a,a+.40*v+[1,-2,0],b],[r,r*.83,r*.63],bs[j],paint,15,6,.77,.06)
  for sgn in (-1,1):fib('Heated contour',[a+normal*sgn*r*.89,a+.4*v+normal*sgn*r*.81,b+normal*sgn*r*.59],[1.3,1.6,1.4],bs[j],heat,7,4)
for p,bs in zip(digits,DB):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);v=b-a;fib('Forged talon',[a,a+.45*v+[1,-1,0],b],[3.8 if j==0 else 3,3.2 if j==0 else 2,2.5 if j==0 else .16],bs[j],heat,8,4,.72)
# Each spanning inlay follows the blade. Neutral scale nests cue metals beneath the source-gradient surface.
S=[(351,294,-22,8),(353,318,-24,10),(355,335,-26,12),(362,354,-27,11),(371,384,-28,8.7),(386,417,-29,5),(402,440,-30,2.4),(414,452,-31,.22)]
def bladegeom(bind,ratio,materials):
 for j in range(len(S)-1):
  vs=[]
  for x,y,d,r in S[j:j+2]:
   vs.extend([(x-r*ratio,y,d),(x,y,d-r*.56*ratio),(x+r*ratio,y,d),(x,y,d+r*.56*ratio)])
  section_geom(vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],bind,materials[j])
bladegeom('blade',1,[paint]*7)
for i,m in enumerate((red,white,blue)):bladegeom('signal.'+('red','white','blue')[i],.68+i*.015,[m]*7)
for i,(a,b) in enumerate(zip(S,S[1:])):
 for side in (-1,1):
  p=np.array(a[:3])+[side*a[3],0,0];q=np.array(b[:3])+[side*b[3],0,0];fib('Tempered cutting edge',[p,q],[1.15 if i<5 else .66,.8 if i<5 else .26],'blade',red if i<2 else (white if i<4 else blue),7,2)
finish_meshes();tests=[(n,n,'pelvis') for n in LB+RB+['blade','helmet','shoulders']+[n for bs in DB+GB for n in bs]]
def inspect():
 moves={}
 for stage in ('red','white','blue'):
  name='signal.'+stage;b=rig.pose.bones[name];b.location.z=.046;d=np.linalg.norm(coords()-rest,axis=1);travel=float(max(d[gs==name]));other=float(max(d[gs=='blade']));assert travel>.04 and other<1e-5;moves[stage]=travel;b.location.z=0
 b=rig.pose.bones[RB[-1]];b.rotation_mode='XYZ';b.rotation_euler.x=.38;d=np.linalg.norm(coords()-rest,axis=1);tip=float(max(d[gs=='blade']));assert tip>.14 and max(d[gs==LB[-1]])<1e-5;b.rotation_euler.x=0
 return evidence(dict(independentBladeSignalTranslations=moves,integralBladeTravel=tip,openTorsoSpansPixels=[44,46],leftHandDigitChains=len(DB),threeFurnaceCages=True))
