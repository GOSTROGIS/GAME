exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'forge','exec'))
C=np.array((260.,66.,0.));U=norm((1,-.34,0));V=norm((.06,.20,1));A=norm(np.cross(U,V));A=-A if A[1]<0 else A
root=(281,175,0);bone('carriage',root,(283,127,0));bone('crucible.tilt',root,C,'carriage');bone('pool.level',(264,92,0),(314,76,0),'crucible.tilt')
bone('line',(266,91,0),(316,76,0),'pool.level')
legs=[[(159,163,40),(126,187,46),(102,254,58),(88,321,60)],[(267,163,-59),(254,200,-66),(245,271,-74),(227,345,-81)],[(348,170,49),(356,204,55),(361,253,64),(371,289,70)],[(390,118,-18),(424,151,-37),(466,229,-50),(502,321,-66)]]
L=[makechain(f'leg.{i}',p,'carriage') for i,p in enumerate(legs)];setup()
def pos(h,r,t):return C+h*A+r*(np.cos(t)*U+np.sin(t)*V)
def wall(rows,bind,m,lo=0,hi=math.tau,N=72):
 vs=[pos(h,r,t) for h,r in rows for t in np.linspace(lo,hi,N+1)];section_geom(vs,[(i*(N+1)+j,i*(N+1)+j+1,(i+1)*(N+1)+j+1,(i+1)*(N+1)+j) for i in range(len(rows)-1) for j in range(N)],bind,m)
K='crucible.tilt';wall([(0,89),(11,92),(48,97),(102,88),(138,67),(150,42),(151,.5)],K,paint);wall([(0,85),(5,82),(42,79),(72,69),(76,1)],K,paint)
for h,r,m in [(1,87,edge),(8,91,iron),(24,94,iron),(101,89,iron),(130,76,edge),(21,81,iron),(37,80,seam)]:
 ring('Worn rolled cauldron hoops',C+h*A,U,V,r,r,3 if h<10 else 1.9,K,m,72)
for t in np.arange(20)*math.tau/20:
 aa=pos(25,94,t);bb=pos(104,88,t);fib('Riveted axial flange',[aa,pos(58,97,t),bb],[2.4,2.5,2.2],K,iron)
 for h,r in [(27,95),(91,92)]:ball(pos(h,r,t),(2,2.3,2),K,edge)
wall([(35,.01),(35.5,77)],'pool.level',heat)
for rad in (43,60,71,75):ring('Convection lines',C+35*A,U,V,rad,rad*.97,.72,'pool.level',hot,65)
fib('White rim gauge',[pos(h,80,t) for h,t in [(32,-1),(25,-1.01),(17,-1),(10,-.99)]],[1.8,1.6,1.4,1.1],'line',hot)
for i,(p,bs) in enumerate(zip(legs,L)):
 z=[21,20,24] if i in (0,2) else [29,26,27]
 for j,(a,b) in enumerate(zip(p,p[1:])):
  rad=z[j];a=np.array(a);b=np.array(b);v=b-a;bind=bs[j];banded('Steel greave',a,b,(rad*.90,rad*(1.08 if j==2 else .81)),bind)
  ball(a,(rad*1.08,rad,rad),bind);cyl('Pin',a+[0,0,-rad*1.05],a+[0,0,-rad*1.15],rad*.55,rad*.52,bind,iron)
  for q in (-.56,0,.56):
   aa=a+.21*v+[q*rad,0,-rad*.85];bb=b-.16*v+[q*rad,0,-rad*.78];fib('Vertical plate edge',[aa,bb],[1,1.35],bind,edge,7,1)
  if i==3 and j==1:
   for k in range(6):
    tt=.23+.10*k;fib('Heat-weakened plate seam',[a+tt*v+[-8,0,-rad*.87],a+(tt+.07)*v+[-4,0,-rad*.92],a+(tt+.10)*v+[-5,0,-rad*.89]],[.6,1.2,.23],bind,heat,6,2)
 c=np.array(p[-1]);box(c+[0,0,3],(z[2]*1.13,10,z[2]*1.0),bs[-1]);boot(c+[-3,9,-z[2]*.9],z[2]*1.43,bs[-1]);links('Shoulder suspension',p[0],pos(12,96,(2.6,4.6,.4,5.6)[i]),10,11,'carriage')
ball(root,(61,34,48),'carriage',scale);finish_meshes()
tests=[(n,n,'carriage') for bs in L for n in bs]+[(K,K,'carriage'),('pool.level','pool.level','carriage')]
def inspect():
 b=rig.pose.bones[K];b.rotation_mode='XYZ';b.rotation_euler.x=.36;v=coords();dd=np.linalg.norm(v-rest,axis=1);rim=float(max(dd[gs==K]));feet=max(float(max(dd[gs==bs[-1]])) for bs in L);assert rim>.10 and feet<1e-5;b.rotation_euler.x=0
 b=rig.pose.bones['line'];b.location.y=.055;dd=np.linalg.norm(coords()-rest,axis=1);rise=float(max(dd[gs=='line']));still=float(max(dd[gs=='pool.level']));assert rise>.04 and still<1e-5;b.location.y=0
 return evidence(dict(rimTiltTravel=rim,fourFixedFeet=feet,poolRecessPixels=35,independentGaugeTravel=rise,liquidDrift=still,fourHipKneeAnkleChains=len(L)))
