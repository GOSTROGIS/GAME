bone('basin',(182,303,9),(183,232,5));bone('arch',(177,210,5),(175,125,6),'basin');bone('head',(183,94,3),(184,25,0),'arch')
arms=[[(135,119,6),(105,181,1),(73,254,-6),(55,283,-13)],[(240,117,7),(278,180,4),(307,242,-5),(328,279,-13)]]
legs=[[(164,280,3),(146,390,-5),(137,500,-5),(117,582,-18)],[(205,280,10),(229,383,16),(235,490,21),(230,555,10)]]
armkeys=[makechain('arm.'+str(j),p,'arch') for j,p in enumerate(arms)];legkeys=[makechain('leg.'+str(j),p,'basin') for j,p in enumerate(legs)]
wakes=[[(153,252,-9),(166,230,-7),(184,209,-5),(199,196,-4),(214,188,-3)],[(141,167,15),(151,188,14),(171,204,15),(194,220,16),(213,240,15)]]
for i,p in enumerate(wakes):bone('stream.'+str(i),p[1],p[3],'arch')
trains=[[(231,320,16),(274,401,20),(333,461,18)],[(234,280,22),(302,398,20),(364,435,24)],[(185,304,17),(178,425,21),(177,549,22)],[(245,241,24),(300,335,26),(303,371,16)],[(147,278,20),(70,382,17),(74,473,23)],[(146,336,18),(86,474,18),(27,548,24)],[(243,118,17),(299,85,22),(311,28,22)],[(202,92,12),(264,69,15),(264,26,17)]]
trainkeys=[makechain('train.'+str(i),p,'basin' if i<6 else 'arch') for i,p in enumerate(trains)]
setup()
getform('robes',['head','arch','basin']+sum(armkeys+legkeys+trainkeys,[]),scale=.26)
getform('mask',['head'],scale=.58)
for j,n in enumerate(['hand_near','hand_far']):getform(n,[armkeys[j][-1]],scale=.51)
for j,(path,keys) in enumerate(zip(arms+legs,armkeys+legkeys)):
 for i,(a,b,n) in enumerate(zip(path,path[1:],keys)):
  a=np.array(a);b=np.array(b);r=([6.3,4.6,4.2] if j<2 else [9,6.2,5])[i];reg('Glossy drowned limb core',[a,a*.65+b*.35,a*.30+b*.70,b],[r,r*1.07,r*.68,r*.6],n);joint('Bishop joint',a,r*.88,n)
# Wedge blocks form both the outer shoulder bridge and deep stone archivolt. Each arch face has open soffits.
ox,oy=175,186
def arc(rad,a,depth):return (ox+rad*np.cos(a),oy-rad*np.sin(a),depth+4*np.cos(a))
for j,(rin,rout,count) in enumerate([(41.5,48,17),(48.4,58.6,15),(58.9,67.1,21)]):
 for k in range(count):
  lo=(k+.027)*np.pi/count;hi=(k+.973)*np.pi/count;vs=[]
  for z in [-14,20]:
   for r in [rin,rout]:
    for t in np.linspace(lo,hi,4):vs.append(arc(r,t,z))
  fs=[]
  for i in range(3):fs.extend([(i,i+1,i+5,i+4),(8+i,12+i,13+i,9+i),(i,8+i,9+i,i+1),(4+i,5+i,13+i,12+i)])
  fs.extend([(0,4,12,8),(3,11,15,7)]);o=polybody('Dressed stone voussoir',vs,fs,'arch')
  for p in o.data.polygons:p.use_smooth=False
for sign in [-1,1]:
 x=ox+sign*55
 for i in range(6):
  y=187+i*12.5;wid=16.5 if i in [0,5] else 14
  pts=[(x+xx,y+dy,z+sign*3) for z in [-14,20] for dy in [.25,12.35] for xx in [-wid,wid]]
  o=polybody('Deep masonry jamb course',pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'arch')
  for p in o.data.polygons:p.use_smooth=False
 for i in range(3):
  x0=x+sign*(-6+i*5);y0=243+i*5;vs=[];fs=[];N=16
  for rad,y in [(2.6,y0),(2.6,y0+22+i*2),(1.65,y0+22+i*2),(1.65,y0+11)]:
   for t in np.arange(N)*math.tau/N:vs.append((x0+rad*np.cos(t),y,-7+rad*np.sin(t)))
  for j in range(3):
   for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
  polybody('Narrow open drain pipe',vs,fs,'arch',steel)
for j,p in enumerate(wakes):
 n='stream.'+str(j);line=spline(p,11)
 for k in [-1,0,1]:
  pts=[q+[1.1*k*np.sin(i/6)+k*1.1,k*.85,1.2*k] for i,q in enumerate(line)]
  tube('Uncrossed luminescent current',pts,[.40+(.86 if k==0 else .30)*np.sin(np.pi*i/(len(pts)-1)) for i in range(len(pts))],pale if k==0 else silver,n,8)
 tests.append((n,n,'head'))
for j,keys in enumerate(armkeys+legkeys+trainkeys):
 for n in keys:tests.append((n,keys[-1],'head'))
tests.extend([('head','head','basin'),('arch','arch','leg.0.2')])
for j,p in enumerate(wakes):
 line=spline(p,12);n='stream.'+str(j)
 for k in range(4):
  phase=k*math.pi*.5;pts=[];rads=[]
  for i,q in enumerate(line):
   t=i/(len(line)-1);phase2=phase+t*math.tau*2.4;env=1.2+1.75*np.sin(t*np.pi);pts.append(q+[env*np.sin(phase2),env*.72*np.cos(phase2),1.2*np.cos(phase2)]);rads.append(.17+.42*np.sin(t*np.pi)**.6)
  tube('Twisting spray surrounding current',pts,rads,pale if k%2==0 else silver,n,7)
 for k in range(17):
  t=(k+.5)/17;i=int(t*(len(line)-1));q=line[i]+[3.8*np.sin(2.41*k),1.4*np.cos(k*1.5),np.sin(k*2)]
  sphere('Cold suspended droplet',q,(.40,.71,.44),n,pale)
for j,(path,keys) in enumerate(zip(legs,legkeys)):
 for i,(a,b,n) in enumerate(zip(path,path[1:],keys)):
  a=np.array(a);b=np.array(b);v=b-a;size=[9,6,4.6][i]
  for strand in range(3):
   pts=[]
   for t in np.linspace(0,1,19):
    theta=strand*math.tau/3+2.5*t
    pts.append(a+v*t+[size*.76*np.cos(theta),0,size*.70*np.sin(theta)])
   tube('Folded liquid shin',pts,[.9+1.75*np.sin(t*math.pi) for t in np.linspace(0,1,19)],paint,n,8,1,True)
def inspect():
 gaps=[first(x,y) for x,y in [(156,167),(172,153),(185,160),(177,180),(195,171),(161,217)]]
 assert gaps.count(None)>=4,gaps
 # Find closest points of the two *three-dimensional* stream centerlines along the crossover.
 a=spline(wakes[0],18);b=spline(wakes[1],18);D=np.linalg.norm(a[:,None,:2]-b[None,:,:2],axis=2);i,j=np.unravel_index(D.argmin(),D.shape);gap=abs(a[i,2]-b[j,2]);assert D[i,j]<1.3 and gap>17
 return {'throughArchSamples':gaps.count(None),'projectedStreamGap':float(D[i,j]),'depthBetweenCrossingStreams':float(gap),'narrowDrainPipes':6}

