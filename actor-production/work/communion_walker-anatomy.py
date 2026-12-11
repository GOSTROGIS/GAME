exec(compile((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'),'Grove workshop','exec'))
# Nine hanging fungal bodies read at separate heights and depths around the inverted crown. The leading walking trunk is separate.
bodies=[(148,164,4,1.01),(168,169,37,.82),(209,158,-16,1.19),(236,171,42,.84),(275,171,53,.85),(305,164,-3,1.08),(345,169,43,.86),(419,167,31,.88),(450,161,3,1.08)]
bone('crown',(296,86,18),(295,42,18))
for i,(x,y,d,s) in enumerate(bodies):
 anchor=(x+(294-x)*.12,y-67,d*.83);bone(f'bud.{i+1}',anchor,(x,y-8,d),'crown')
 bone(f'body.{i+1}',(x,y-10,d),(x,y+67*s,d+2),f'bud.{i+1}')
 bone(f'gaze.{i+1}',(x,y+7*s,d),(x,y-10*s,d),f'body.{i+1}')
 bone(f'jaw.{i+1}',(x,y+3*s,d-4*s),(x,y+9*s,d-5*s),f'gaze.{i+1}')
 bone(f'rootstep.{i+1}',(x,y+49*s,d),(x+2,y+103*s,d-2),f'body.{i+1}')
leg=[(336,63,-17),(353,86,-20),(365,134,-25),(377,172,-31),(388,224,-34),(396,270,-34),(398,314,-35),(397,353,-34)]
large=makechain('leading.leg',[leg[0],leg[2],leg[4],leg[6],leg[-1]],'crown');setup()
# Curved crown ribs fan out naturally from a common point. Branch forks, packed shelves and a shaded underside give all angles a canopy.
for k in range(34):
 a=k*math.tau/34;outer=np.array((296+167*np.cos(a),104+5*np.cos(2*a),21+85*np.sin(a)));mid=np.array((297+111*np.cos(a),68-8*np.cos(a)*np.sin(a),21+58*np.sin(a)));inner=np.array((298+53*np.cos(a),49,21+23*np.sin(a)));stem=(298+3*np.cos(a),60,21+3*np.sin(a))
 bough('Vaulting canopy rib',[stem,inner,mid,outer],[3,4.3,4.9,2.8],'crown',3,6)
 for j in range(1,8):
  t=(j+rng.uniform(-.28,.28))/8;rad=t;ang=a+rng.uniform(-.045,.045);xx=296+162*rad*np.cos(ang);zz=21+83*rad*np.sin(ang);yy=26+74*rad**1.45+np.cos(a*2)*4*rad;cap((xx,yy,zz),rng.uniform(5.8,14.5),rng.uniform(5,12),'crown',paint if k%3 else moss)
 for j in range(2):
  ang=a+.06*(j+1);dest=np.array((296+(159+5*j)*np.cos(ang),104+3*np.cos(ang*2),21+83*np.sin(ang)));new=outer*(.6+.1*j)+mid*(.4-.1*j)
  fib('Understory fork',[new,.55*new+.45*dest+[0,-3,0],dest],[2.4,2.2,1.2],'crown',paint,7,4)
# Overlapping mycelial shelves span the gaps between radial ribs. A second rib network springs upward from the same stalks that suspend the bodies.
for k in range(190):
 a=rng.uniform(0,math.tau);rad=np.sqrt(rng.random());xx=296+161*rad*np.cos(a);zz=21+83*rad*np.sin(a);yy=27+74*rad**1.45+4*np.cos(2*a)*rad+rng.uniform(-2,1);cap((xx,yy,zz),rng.uniform(5.5,10),rng.uniform(5,9),'crown',paint if k%4 else moss)
for i,(x,y,d,s) in enumerate(bodies):
 for j in range(5):
  sg=(j-2)*.53;q=np.array((x,y-27*s,d));q1=q+[sg*4,-18,2*np.cos(j)];q3=np.array((np.clip(x+sg*(29+8*(j%2)),139,453),70+abs(x-296)*.17,d+13*np.sin(j)));q2=.48*q1+.52*q3+[0,-8,3]
  bough('Load-bearing vault fan',[q,q1,q2,q3],[2.9,3.4,2.6,1.2],f'bud.{i+1}',2,3)
# Heads are individually carved in a full volume with brow projections, nose ridges, movable split mouths and narrow light-catching eyes.
for i,(x,y,d,s) in enumerate(bodies):
 bud=f'bud.{i+1}';bod=f'body.{i+1}';head=f'gaze.{i+1}';jaw=f'jaw.{i+1}';root=f'rootstep.{i+1}';lateral=(i%3-1)*.16
 if d>25:ton=paint
 else:ton=paint
 ax=x+(294-x)*.12;lift=y-67
 for k in range(3):
  t=(k-1)*3;pp=[(ax+t*1.7,lift,d*.83+3*t),(x+t*.8,y-48,d+t),(x+t*.5,y-30,d),(x,y-12*s,d)]
  bough('Gaze crown bud',pp,[3.8,2.8,1.7,1.4],bud,2,2)
 fib('Fungal face',[(x,y-13*s,d),(x-1*s,y-8*s,d),(x,y-3*s,d),(x+1*s,y+3*s,d),(x+1*s,y+7*s,d)],[2.6*s,5.9*s,6.5*s,5.3*s,3.0*s],head,ton,14,4,.93)
 for sg in (-1,1):
  pp=[(x+sg*1.4*s,y-3.8*s,d-5.6*s),(x+sg*3.7*s,y-4.8*s,d-5.8*s),(x+sg*5.3*s,y-3.4*s,d-4.0*s)]
  fib('Brow ridge',pp,[.9*s,1.0*s,.5*s],head,heart,7,3)
  fib('Open fungal eye',[(x+sg*2.1*s,y-2.9*s,d-6.0*s),(x+sg*4*s,y-3*s,d-5.4*s)],[.58*s,.47*s],head,eye,6,2)
 fib('Nasal root',[(x,y-4*s,d-5.6*s),(x+.3*s,y-.3*s,d-6.75*s),(x+.7*s,y+.8*s,d-6.2*s)],[.76*s,.90*s,.70*s],head,heart,7,3)
 fib('Independent chin',[(x+.5*s,y+3*s,d-3.2*s),(x+.6*s,y+5*s,d-3.8*s),(x+.6*s,y+7.1*s,d-3.25*s)],[2.7*s,3.6*s,2*s],jaw,ton,10,3)
 neck=(x,y+7*s,d);should=(x,y+18*s,d);abd=(x-.8*s,y+46*s,d+1);hips=(x+1*s,y+56*s,d+2)
 bough('Root-wrapped hanging body',[neck,should,abd,hips],[2.6*s,8.7*s,5.5*s,7.1*s],bod,4,8,ton)
 # Thin arms clasp either side of each hollow trunk; legs taper beneath a robe of old roots.
 for sg in (-1,1):
  pp=[(x+sg*5*s,y+14*s,d),(x+sg*9.4*s,y+21*s,d-.6*s),(x+sg*11*s,y+38*s,d-1.5*s),(x+sg*10*s,y+52*s,d-3.5*s),(x+sg*8*s,y+64*s,d-4*s)]
  bough('Suspended arm',pp,[2.9*s,2.9*s,2.2*s,1.4*s,.68*s],bod,2,3,ton)
  q=[(x+sg*4*s,y+52*s,d),(x+sg*4*s,y+69*s,d+1*s),(x+sg*5*s,y+88*s,d+1*s),(x+sg*6*s,y+105*s,d-2*s)]
  bough('Root leg',q,[4.5*s,3.8*s,2.7*s,1.6*s],root,3,4,ton)
 for k in range(15):
  a=k*math.tau/15;rr=rng.uniform(12,36)*s;ln=rng.uniform(115,144)*s;xx=x+np.cos(a)*rr;zz=d+np.sin(a)*rr*.71;pp=[(x+np.cos(a)*5.8*s,y+56*s,d+np.sin(a)*5.8*s),(x+np.cos(a)*8*s,y+87*s,d+np.sin(a)*8*s),(x+np.cos(a)*rr*.50,y+113*s,d+np.sin(a)*rr*.40),(xx,y+ln,zz)]
  bough('Tapered hanging roots',pp,[2.2*s,1.8*s,1.15*s,.10],root,1,2,ton)
 # A separate directional vein inside the overhead bud hardens with its chosen face; the rooted mesh can be posed independently.
 pp=[(x-1,y-14*s,d-2),(x+1,y-29*s,d-2.5),(x+(ax-x)*.4,y-46*s,d*.95-2),(ax,lift,d*.83-2)]
 fib('Pale overhead gaze vein',pp,[.8,1.1,1.15,1.0],bud,lichen,7,3)
# One strong foreground foot plants under the spreading crown, with eight unequal load-bearing toes.
for j,key in enumerate(large):
 s0=2*j;s1=min(s0+2,len(leg)-1);ps=leg[s0:s1+1]
 if len(ps)==2:radii=[10,8.4]
 else:radii=[[11.3,10.7,8.8],[8.8,11,9.6],[9.6,8.2,9.9]][j]
 bough('Leading stride',ps,radii,key,7,14)
for k in range(10):
 a=k*math.tau/10;rr=rng.uniform(41,76);p0=np.array(leg[-1]);ex=p0+np.array((np.cos(a)*rr,18+7*np.sin(a),np.sin(a)*.64*rr));m1=p0*.75+ex*.25+[0,4,0];m2=p0*.38+ex*.62+[0,2,0]
 bough('Root toes',[p0,m1,m2,ex,ex+[np.cos(a)*5,1,np.sin(a)*4]],[6.1,4.5,2.7,1.25,.1],large[-1],3,3)
for k in range(7):
 a=math.tau*(k+.5)/7;rr=rng.uniform(46,76);q=np.array(leg[-1])+[0,-7,0];tip=q+[rr*np.cos(a),26+5*np.sin(a),rr*.65*np.sin(a)];mid=q*.55+tip*.45+[0,5,0]
 bough('Foot buttress',[q,q*.85+tip*.15+[0,4,0],mid,tip],[5.4,4.8,3.2,.48],large[-1],3,2)
for k in range(14):
 yy=82+rng.random()*118;cx=np.interp(yy,[82,135,176,200],[353,365,377,382]);dd=np.interp(yy,[82,135,176,200],[-20,-25,-31,-34]);cap((cx+rng.uniform(-4,5),yy,dd-1),rng.uniform(2.2,4.6),rng.uniform(2.3,4.6),large[0 if yy<135 else 1],moss)
finish_meshes()
tests=[(k,k,'crown') for k in large]+[(f'{pref}.{i}',f'{pref}.{i}','crown') for pref in ('bud','gaze','jaw','rootstep') for i in range(1,10)]
def inspect():
 from mathutils import Vector,Quaternion
 results={}
 for i in range(1,10):
  k=f'gaze.{i}';bud=f'bud.{i}';root=f'rootstep.{i}';neighbor=f'gaze.{i%9+1}';b=rig.pose.bones[k];axis=b.bone.matrix_local.to_3x3().inverted()@Vector((0,0,1));b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(axis,.75);pos=coords();moved=float(np.quantile(np.linalg.norm(pos[gs==k]-rest[gs==k],axis=1),.9));still=float(np.max(np.linalg.norm(pos[gs==neighbor]-rest[gs==neighbor],axis=1)));assert moved>.006 and still<1e-5;b.rotation_quaternion=Quaternion()
  v=rig.pose.bones[bud];v.scale.x=1.37;v.scale.z=1.37;pos=coords();swelling=float(np.max(np.linalg.norm(pos[gs==bud]-rest[gs==bud],axis=1)));assert swelling>.002;v.scale=(1,1,1)
  foot=rig.pose.bones[root];foot.location.y=.13;pos=coords();drop=float(np.median(rest[gs==root,2]-pos[gs==root,2]));assert drop>.12;foot.location.y=0
  results[k]=dict(gazeTurn=moved,neighborDrift=still,budExpansion=swelling,rootPlantDrop=drop)
 return evidence(dict(hangingBodies=9,gazes=results,walkingForelimbSegments=4))

