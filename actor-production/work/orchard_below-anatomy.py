exec(compile((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'),'Canopy workshop','exec'))
bone('canopy',(300,305,0),(300,248,0))
# Five tall inverted roots set down at their radiant tips. Four stone plots hang on narrower trunks between them.
walk=[[(137,252,-1),(120,198,0),(106,150,0),(119,97,-1),(119,57,-1)],[(221,261,-19),(208,219,-20),(200,156,-20),(210,97,-19),(208,42,-18)],[(295,161,-13),(286,116,-11),(299,80,-12),(298,52,-11),(293,25,-12)],[(344,259,4),(365,211,3),(383,149,4),(388,86,6),(394,41,7)],[(445,254,14),(467,195,13),(483,144,15),(477,101,16),(481,55,18)]]
for i,zshift in enumerate((-22,-15,-19,23,21)):
 walk[i]=[(x,y,d+zshift) for x,y,d in walk[i]]
walkB=[makechain('plant.'+str(i+1),[p[0],p[2],p[-1]],'canopy') for i,p in enumerate(walk)]
plots=[(169,96,31,30,19,-.42),(254,84,41,27,17,.38),(353,76,46,30,18,-.32),(426,92,37,29,19,.49),(295,187,-18,27,17,.09)]
for i,(x,y,d,_,__,___) in enumerate(plots):bone(f'grave.{i+1}',(x,y+24,d),(x,y-8,d),'canopy')
for i,(x,y,d) in enumerate(((203,271,-27),(299,281,-25),(391,270,-18))):bone(f'graft.{i+1}',(x,y,d),(x+24,y+8,d-6),'canopy')
setup()
for i,(ps,bs) in enumerate(zip(walk,walkB)):
 for j in range(2):bough('Upturned root hand',ps[2*j:2*j+3],[14 if j==0 else 10,9 if j==0 else 7,9 if j==0 else 4.7],bs[j],5,8)
 x,y,d=ps[-1]
 for j in range(8):
  a=j*math.tau/8;rr=rng.uniform(16,31);ox=np.cos(a)*rr;oz=np.sin(a)*rr*.73;pp=[(x,y,d),(x+ox*.3,y-5,d+oz*.3),(x+ox*.69,y-11,d+oz*.69),(x+ox,y-8+rng.uniform(-4,4),d+oz),(x+ox*1.12,y-4,d+oz*1.13)];bough('Radiating root toe',pp,[3.9,3.4,2.4,1.45,.18],bs[-1],2,2)
 for j in range(9):
  idx=int(rng.integers(1,4));q=np.array(ps[idx])+rng.uniform([-5,-8,-6],[5,8,6]);cap(q,rng.uniform(3,6),rng.uniform(3,6),bs[0 if idx<2 else 1],moss)
# Thick spreading root feet cross into the lower web, with bracketing fungal shelves high on each outward joint.
for i,ps in enumerate(walk):
 firstbind=walkB[i][0];root=np.array(ps[0],dtype=float)
 if i==2:continue
 for j in range(8):
  a=math.tau*j/8+.27*i;extent=rng.uniform(22,53);start=root+[np.cos(a)*3,-21,np.sin(a)*4];tip=root+[extent*np.cos(a),19+rng.uniform(-5,5),extent*np.sin(a)*.75];bough('Spreading root flare',[start,root+[5*np.cos(a),1,5*np.sin(a)],.52*root+.48*tip+[0,5,0],tip],[4.3,4.9,3.8,.65],firstbind,3,4)
 for j in range(12):
  q=np.array(ps[2])+[(-1 if i<2 else 1)*rng.uniform(2,9),rng.uniform(-15,24),rng.uniform(-5,5)];cap(q,rng.uniform(3.2,7.7),rng.uniform(4,8),firstbind,paint)
# Radial canopy is a web of real interlaced roots with soil and fungal shelves, thinning toward the pendant central crown.
for k in range(36):
 t=k*math.tau/36;ex=300+215*np.cos(t);ed=66*np.sin(t);ey=269+9*np.sin(t)+7*np.cos(3*t);q=np.array((ex,ey,ed));p0=np.array((300+rng.normal(0,4),385+rng.uniform(-4,3),rng.uniform(-4,4)));p1=np.array((300+56*np.cos(t),337,21*np.sin(t)));p2=np.array((300+147*np.cos(t),306,44*np.sin(t)));p3=q*.96+p2*.04
 bough('Lower canopy rib',[p0,p1,p2,p3],[2.3,5.5,7,3.6],'canopy',3,5)
 for j in range(1,6):
  f=j/6;cen=q*(1-f)+np.array((300,262,0))*f;cen[1]+=rng.uniform(-5,7);cap(cen,rng.uniform(7,15),rng.uniform(5,11),'canopy',moss if j%3 else paint)
 for j in range(2):
  t0=t+rng.uniform(-.04,.04);t1=t+math.tau/36*(.9+j*.5);r=.66+j*.26;pa=(300+205*r*np.cos(t0),280+j*8,66*r*np.sin(t0));pb=(300+205*r*np.cos(t1),280+j*8,66*r*np.sin(t1));pm=(np.array(pa)+pb)*.5+[0,rng.uniform(4,12),0];fib('Canopy edge ligament',[pa,pm,pb],[2,2.6,2],'canopy',paint,7,3)
# Diagonal crossings break the radial web into uneven patches of grave soil and dangling root hair.
for k in range(68):
 x=rng.uniform(87,512);fraction=1-abs(x-300)/218;z=rng.uniform(-51,51)*max(.18,fraction**.55);y=268+rng.uniform(-5,8);dx=rng.uniform(11,48)*(-1 if k%2 else 1);dy=rng.uniform(11,42)*max(.35,fraction);q=np.array((x,y,z));end=q+[dx,dy,5*np.sin(k)]
 bough('Fallen graft and undergrowth',[q,.7*q+.3*end+[0,7,6],end,end+[2,5+rng.uniform(0,13),1]],[2.6,2.0,1.5,.12],'canopy',2,3)
for i,(x,y,d,half,deep,ang) in enumerate(plots):
 bind=f'grave.{i+1}'
 if i<4:
  foot=[(177,254,30),(239,253,39),(342,255,44),(409,251,39)][i];mid=np.array(foot)*.48+np.array((x,y,d))*.52+[(-1)**i*11,0,3];bough('Grave plot stalk',[foot,mid,(x,y+12,d)],[6.4,4.2,3],bind,3,8)
  vv=stone_box((x,y+12,d),half,deep,17,ang,bind,paint);stone_box((x,y-4,d),half*.93,deep*.94,3,ang,bind,soil)
  for j in range(4):
   side=-1 if j%2 else 1;q=np.array(vv[8+j]);bough('Gripping root',[np.array((x,y+27,d)),(x+side*half*.72,y+14,d+(-1)**j*deep*.58),q,q+[2,-2,1]],[2.1,2.6,1.45,.3],bind,2,2)
 else:
  stone_box((x,y+32,d),half,deep,62,ang,bind,paint)
  for j in range(4):
   yy=y-27+17*j;t=np.linspace(0,math.tau,19);pp=[(x+31*np.cos(a),yy+2*np.sin(2*a+j),d+19*np.sin(a)) for a in t];fib('Central burial binding',pp,[2.5]*len(pp),bind,paint,7,2)
  for side in (-1,1):
   bough('Suspended grave cradle',[(300,274,-7),(x+side*36,241,d+2),(x+side*33,194,d+5),(x+side*32,153,d+1),(289,113,-10)],[6,4,4.2,3.7,3],bind,4,7)
for i,(x,y,d) in enumerate(((203,271,-27),(299,281,-25),(391,270,-18))):
 bind=f'graft.{i+1}'
 for j in range(3):
  pp=[(x-24,y-20,d+10),(x-13,y-4+j*2,d-2),(x+4,y+4+j*3,d-8),(x+17,y+14+j,d-3),(x+34,y+12,d+5)];bough('Pale severable root graft',pp,[2.4,2.1,1.9,2.3,2.1],bind,2,4,lichen if j==1 else paint)
finish_meshes()
tests=[(n,n,'canopy') for chain in walkB for n in chain]+[(f'grave.{i}',f'grave.{i}','canopy') for i in range(1,6)]+[(f'graft.{i}',f'graft.{i}','grave.5') for i in range(1,4)]
def inspect():
 shifts={}
 for i in range(1,6):
  key=f'grave.{i}';b=rig.pose.bones[key];b.location.y=.10;pos=coords();sel=gs==key;other=gs==f'grave.{i%5+1}';travel=float(np.median(pos[sel,2]-rest[sel,2]));other_travel=float(np.max(np.linalg.norm(pos[other]-rest[other],axis=1)));assert travel>.09 and other_travel<1e-5;shifts[key]=[travel,other_travel];b.location.y=0
 gaps=[first(x,y) for x,y in ((153,169),(168,178),(235,145),(250,120),(351,152),(425,162),(435,192))];assert gaps.count(None)>=4,gaps
 return evidence(dict(articulatedPlots=5,independentGrafts=3,plotLifts=shifts,openCanopyWindows=gaps.count(None)))


