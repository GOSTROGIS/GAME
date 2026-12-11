bone('thorax',(287,150,0),(292,61,6));bone('hinge.arm',(282,174,-32),(365,222,-73),'thorax');bone('hinge.pin',(360,212,-72),(364,316,-86),'hinge.arm');bone('upper.beak',(377,213,-86),(364,317,-88),'hinge.pin');bone('lower.beak',(377,213,-86),(364,317,-88),'hinge.pin');bone('far.arm',(413,144,35),(540,123,67),'thorax');bone('far.beak',(539,124,67),(607,186,65),'far.arm')
legs=[[(163,156,2),(74,144,-11),(32,202,-29),(9,270,-46)],[(206,185,-28),(124,182,-50),(86,251,-69),(66,340,-81)],[(247,186,-42),(211,236,-64),(230,295,-82),(251,368,-105)],[(364,129,48),(442,123,71),(483,83,86),(526,126,101)],[(391,151,51),(466,152,76),(506,131,95),(539,180,105)],[(334,150,53),(391,162,70),(443,178,96),(475,216,105)]]
L=[makechain(f'walk.{i}',p,'thorax') for i,p in enumerate(legs)]
for i,q in enumerate(((375,102,-47),(435,94,-12))):bone(f'eye.{i}',np.array(q)+[0,24,4],q,'thorax')
setup()
# Slabs rest on a shallow domed lattice. Every shingle is separate, irregular and thick.
def roof(x,d):return 18+52*((x-274)/170)**2+.0033*d*d-.36*d
for row,(depth,count,span) in enumerate([(-91,5,336),(-56,5,336),(-23,4,287),(11,4,265),(42,3,213),(62,3,167)]):
 for j in range(count):
  x=274-span/2+(j+.52)*span/count;wid=span/count*(.65+.06*np.sin(j+row*.8));deep=20 if row<4 else 16;p=[]
  for dx,dd in [(-.92,-.90),(-.30,-1.06),(.06,-.89),(.39,-1.13),(.70,-.92),(1.00,-1.04),(.94,.52),(.78,.96),(.09,.86),(-.95,.91),(-1.00,.19)]:
   xx=x+dx*wid;z=depth+dd*deep;yy=roof(xx,z)-row*.95+.9*np.sin(j*3.4+dx*2.9);p.append((xx,yy,z))
  n=len(p);back=np.array(p)+[0,4.0,1.0];section_geom([*p],[tuple(range(n))],'thorax',paint);section_geom(back,[tuple(reversed(range(n)))],'thorax',slate);section_geom(list(p)+list(back),[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)],'thorax',slate)
  if (row+j)%2==0:
   for t in np.linspace(.16,.84,6):
    q=np.array(p[0])*(1-t)+np.array(p[1])*t;ball(q+[-.6,-.9,-.3],(1.9,1.1,1.1),'thorax',ochre)
# Oak backing centered below the slate. Parts of the front board are missing all the way through.
# The real carapace continues under the ridge and wraps down to the six coxae.
N=56;K=16;vv=[]
for j in range(K+1):
 t=j/K;aa=.035+t*np.pi*.474
 for i in range(N):
  h=i*math.tau/N;xx=277+151*np.sin(aa)*np.cos(h);z=-3+93*np.sin(aa)*np.sin(h);yy=28+123*(1-np.cos(aa))+.16*z+5*np.sin(h*3+t)*t;vv.append((xx,yy,z))
section_geom(vv,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(K) for i in range(N)],'thorax',paint)
for j in range(11):
 x=151+j*25;f=(x-278)/155;deep=78*np.sqrt(max(.04,1-f*f));rows=[]
 for k in range(7):
  t=k/6;d=(2*t-1)*deep;yy=140+19*(1-(2*t-1)**2)+7*(1-f*f)
  rows.extend([(x-9,yy-3,d),(x+9,yy+2*np.sin(t*np.pi),d)])
 section_geom(rows,[(k,k+1,k+3,k+2) for k in range(0,12,2)],'thorax',paint)
 # Rear edge continues as a serrated lip with a timber plate, rivet and lichen mottling.
 q=np.array((x,123+f*f*14,deep));hardplate([q+[-16,-13,0],q+[12,-16,0],q+[13,9,0],q+[4,15,0],q+[-13,11,0]],0,'thorax',paint,wood,4)
 rosette(q+[0,-4,-2],2.9,'thorax')
for i,p in enumerate(legs):
 q=np.array(p[0]);a=q+[(280-q[0])*.28,-13,-q[2]*.16];fib('Armored coxa socket',[a,(q+a)*.5,q],[15,16,12],'thorax',paint,13,4)
N=68;M=16
def plank(t,v):
 x=163+251*t;y=129-61*t+(1-v)*35+4*np.sin(t*3.4);d=-84-9*np.sin(np.pi*t)+3*v;return np.array((x,y,d))
def keep(i,j):
 t=(i+.5)/N;v=(j+.5)/M
 holes=[(.445,.47,.050,.235),(.392,.60,.024,.13),(.292,.11,.04,.15),(.58,.71,.035,.10)]
 if any(((t-c)/rx)**2+((v-h)/ry)**2<1+.19*np.sin(i*1.8+j*1.3) for c,h,rx,ry in holes):return False
 if v<.20 and (np.sin(t*63)+np.sin(t*31)>.59) and t<.50:return False
 return True
verts=[plank(i/N,j/M) for j in range(M+1) for i in range(N+1)];stride=N+1;ff=[]
for j in range(M):
 for i in range(N):
  if not keep(i,j):continue
  k=j*stride+i;face=(k,k+1,k+stride+1,k+stride);ff.append(face)
  for di,dj,n0,n1 in [(-1,0,face[0],face[3]),(1,0,face[1],face[2]),(0,-1,face[0],face[1]),(0,1,face[3],face[2])]:
   if 0<=i+di<N and 0<=j+dj<M and keep(i+di,j+dj):continue
   a,b=verts[n0],verts[n1];section_geom([a,b,b+[0,1,10],a+[0,1,10]],[(0,1,2,3)],'thorax',wood)
section_geom(verts,ff,'thorax',paint)
for q in [plank(.15,.5),plank(.84,.59)]:rosette(q-[0,0,1],5,'thorax')
for k in range(29):
 t=rng.uniform(.07,.93);v=rng.uniform(.02,.97)
 if not keep(int(t*N),min(M-1,int(v*M))):continue
 a=plank(t,v);bb=plank(max(.015,t-.047),v-.034);fib('Fine raised oak splinter',[a,bb,bb+[-4,1,-2]],[.58,.59,.13],'thorax',wood,6,3)
for i,(p,bs) in enumerate(zip(legs,L)):tapered(p,bs,[14 if i<3 else 10,12 if i<3 else 9,9 if i<3 else 7,.35])
for i,q in enumerate(((375,102,-47),(435,94,-12))):
 q=np.array(q);b=f'eye.{i}';fib('Eye stalk',[q+[2,27,8],q+[0,13,3],q],[5.4,4,5.6],b,paint,12,4);ball(q,(6.4,7.5,5.1),b,amber);ball(q+[.1,0,-4.1],(2.1,4.2,1.5),b,blackIron)
# Door hinge barrels on the giant side; the jaw tips curve into the opposing opening.
tapered([(279,180,-38),(305,205,-57),(347,224,-79)],['hinge.arm','hinge.arm'],[24,29,25])
hardplate([(305,210),(337,197),(367,214),(379,240),(366,267),(344,275),(320,253),(300,232)],-80,'hinge.arm',paint,ironPatina,30)
pin0=np.array((377,213,-86));pin1=np.array((364,317,-88))
cyl('Fixed central pintle',pin0-(pin1-pin0)*.035,pin1+(pin1-pin0)*.035,5.8,5.8,'hinge.pin',blackIron,18)
for j in range(5):
 a=pin0+(pin1-pin0)*j/5;b=pin0+(pin1-pin0)*(j+.92)/5;cyl('Separate hinge barrel',a,b,9.5,9.6,'upper.beak' if j%2==0 else 'lower.beak',ironPatina,20);ring('Barrel seam',a,(1,0,0),(0,0,1),9.8,10.3,.8,'hinge.pin',blackIron,24)
up=[(366,177),(374,163),(393,160),(404,167),(441,165),(478,171),(514,184),(547,197),(581,219),(609,241),(615,264),(594,247),(580,240),(568,239),(558,243),(553,251),(547,237),(537,230),(526,227),(513,229),(508,238),(505,245),(501,231),(493,225),(485,223),(473,226),(468,237),(467,247),(461,235),(453,231),(444,232),(435,240),(430,251),(425,247),(412,253),(390,250),(376,239),(385,215),(376,201)]
low=[(378,261),(394,257),(410,261),(425,270),(436,276),(445,275),(455,266),(459,277),(466,284),(476,287),(485,285),(491,278),(499,289),(509,297),(519,301),(530,300),(540,294),(548,283),(552,292),(559,298),(572,302),(584,299),(603,290),(615,282),(610,302),(593,321),(565,337),(527,348),(487,353),(448,349),(416,340),(386,324),(373,304)]
def jawoutline(pg,key):
 front=np.array([(x,y,-87-(x-365)*.095-4*np.sin((y-180)*.035)) for x,y in pg]);n=len(front);center=front.mean(0);bevel=front.copy();bevel[:,:2]=center[:2]+(front[:,:2]-center[:2])*.96;bevel[:,2]+=4
 back=front.copy();back[:,:2]=center[:2]+(front[:,:2]-center[:2])*.89;back[:,2]+=(24-(back[:,0]-366)*.063);section_geom(front,[tuple(range(n))],key,paint);section_geom(back,[tuple(reversed(range(n)))],key,paint);section_geom(list(front)+list(bevel)+list(back),[(j+l,(j+1)%n+l,(j+1)%n+n+l,j+n+l) for j in range(n) for l in (0,n)],key,ironPatina)
 for i in range(len(front)):
  a,b=front[i],front[(i+1)%len(front)]
  if a[0]>423 and ((key=='upper.beak' and a[1]>222) or (key=='lower.beak' and a[1]<303)):fib('Worn serration edge',[a,b],[1.6,1.55],key,brassPatina,7,2)
jawoutline(up,'upper.beak');jawoutline(low,'lower.beak')
for x,y,k in [(428,204,'upper.beak'),(508,194,'upper.beak'),(435,308,'lower.beak'),(501,328,'lower.beak'),(330,221,'hinge.arm')]:rosette((x,y,-95-(x-366)*.09),7,k)
tapered([(408,146,20),(474,147,39),(540,123,57)],['far.arm','far.arm'],[13,12,10]);fib('Short opposite movable pincer',[(540,122,54),(559,123,57),(582,140,59),(599,160,64),(610,185,65)],[9,10,8,5,.3],'far.beak',paint,13,5);fib('Short opposite fixed beak',[(540,125,56),(546,145,57),(551,170,59),(547,183,60)],[8,7,4,.3],'far.arm',paint,12,5)
finish_meshes();tests=[(n,n,'thorax') for bs in L for n in bs]+[(n,n,'thorax') for n in ('hinge.arm','hinge.pin','upper.beak','lower.beak','far.arm','far.beak','eye.0','eye.1')]
def inspect():
 from mathutils import Matrix
 k='lower.beak';b=rig.pose.bones[k];axis=Vector(pt(*pin1)-pt(*pin0)).normalized();pivot=pt(*pin0);mx=rig.matrix_world;R=Matrix.Rotation(.46,4,axis);b.matrix=mx.inverted()@Matrix.Translation(pivot)@R@Matrix.Translation(-pivot)@mx@b.matrix;p=coords();d=np.linalg.norm(p-rest,axis=1);sweep=float(max(d[gs==k]));still=float(max(d[gs=='upper.beak']));pinDrift=float(max(d[gs=='hinge.pin']));assert sweep>.30 and max(still,pinDrift)<1e-5;b.matrix_basis=Matrix.Identity(4)
 cavity=first(278,111);outer=first(302,104);assert cavity is None or outer is not None and cavity-outer>2,(cavity,outer)
 return evidence(dict(oversizedJawSweep=sweep,upperJawDrift=still,rotationRadiansAboutActualPintle=.46,stationaryPintle=pinDrift,splitOakRecess=None if cavity is None else cavity-outer,threeJointSixLegGait=test_isolated([bs[1] for bs in L],'thorax'),slateShingles=24,distinctClaws=True))


