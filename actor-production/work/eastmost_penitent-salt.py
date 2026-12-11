bone('kneeling',(112,289,6),(140,244,6))
bone('back',(125,259,4),(165,179,5),'kneeling');bone('point',(165,179,5),(303,170,11),'back')
legs={'knees.near':[(107,280,-13),(219,342,-13),(114,354,-15),(53,404,-20)],'knees.far':[(106,287,19),(162,326,19),(74,326,18),(23,386,15)]}
lk={n:makechain(n,p,'kneeling') for n,p in legs.items()}
xcoord=[312,343,399,453,505,548,574,594,616,642,663,688];ycoord=[173,175,177,180,182,182.5,183,183,183.5,184,184.5,185];depth=[9,10,10.5,11,11.3,11.5,12,12.4,13,13.4,14,14.6];chain=np.column_stack((xcoord,ycoord,depth));joints=makechain('index',chain,'point')
bone('shadow',(196,362,4),(608,230,12))
landmarks=[(287,354),(327,341),(368,328),(400,317),(438,303),(477,288),(513,273)]
for j,(x,y) in enumerate(landmarks):bone('stratum.'+str(j),(x,y,13),(x+10,y-2,15))
setup()
saltshell('trunk',['kneeling','back','point'],268,6.9,(-.6,.1,-1));saltshell('knees.near',lk['knees.near'],101,4.8,(-.65,0,-.7));saltshell('knees.far',lk['knees.far'],73,4.6,(-.7,0,-.6))
# A defined nearest joint separates the broad shoulder from one continuous, vanishing index finger.
radius=[35,30,19.1,13.5,9.5,6.4,4.6,3.5,2.3,1.52,.87,.21]
for j,(a,q,key) in enumerate(zip(chain,chain[1:],joints)):
 a=np.array(a);q=np.array(q);v=q-a;r1=radius[j];r2=radius[j+1];vs=[];fs=[];N=34
 for h,t in enumerate(np.linspace(.015,.989,13)):
  c=a+t*v;factor=.84+.16*np.sin(np.pi*t)**.45;rr=((1-t)*r1+t*r2)*factor
  for k,ang in enumerate(np.arange(N)*math.tau/N):
   cr=rr*(1+.035*np.cos(6*ang+1.9*t+j)+.03*np.sin(t*11+ang*3));vs.append(c+[1.2*rr/r1*np.sin(ang),cr*np.cos(ang),cr*.90*np.sin(ang)])
  if h:
   for k in range(N):fs.append(((h-1)*N+k,(h-1)*N+(k+1)%N,h*N+(k+1)%N,h*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(12*N,13*N))]);o=polybody('Tapering finger phalanx',vs,fs,key)
 if j<7:flake_skin(o,75 if j<2 else max(10,58-7*j),max(1.2,r1*.14),(-.85,0,-.23))
 for k in range(8 if j<3 else 3):
  ang=k*math.tau/(8 if j<3 else 3)+.33*j;c=a+.02*v;u=np.array([0,np.cos(ang),np.sin(ang)*.9]);pp=[c+u*r1*.82,c+.06*v+u*r1*.91,c+.11*v+u*r1*.87];reg('Fold over phalanx joint',pp,[max(.24,1.48-j*.15),max(.20,1.3-j*.14),max(.10,.49-j*.045)],key,grain)
# A recessed purple notch remains exposed even at the front camera; the inner capsule connects it structurally.
pcover=[(293,169,8),(307,172,9),(316,173,9),(324,174,10)]
reg('Dark salt within closest notch',pcover,[32,32.4,30,26.9],'index.0',violet)
for k in range(17):
 a=math.tau*k/17;c=np.array([310,173.,9]);ps=[c+[-2,33*np.cos(a),29*np.sin(a)],c+[2,32*np.cos(a+.018),28*np.sin(a+.018)],c+[4,31*np.cos(a+.029),27*np.sin(a+.029)]]
 reg('Scored salt socket',ps,[1.05,.75,.28],'index.0',violet)
# One narrow, wholly fixed shadow ribbon; thin horizon fragments are independent of it and of the knees.
P0=np.array([175.,348,7]);P1=np.array([643.,212,18])
vs=[];fs=[]
for i,t in enumerate(np.linspace(0,1,80)):
 c=P0*(1-t)+P1*t;r=(1-t)*9.2+.22;c[1]+=1.7*np.sin(np.pi*t);vs.extend([c+[0,-r,0],c+[0,r,0]])
 if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
polybody('Fixed narrow pointing shadow',vs,fs,'shadow',mat('Cold pointing shadow',(.019,.018,.024),.05,.87))
for j,(x,y) in enumerate(landmarks):
 n='stratum.'+str(j);r=16.8-j*.9
 for k in range(4):
  c=np.array([x+(k-1.5)*r*.47,y+.9*np.sin(k*2.3),15+2.6*np.cos(k)]);u=r*(.72-.09*(k%3));points=[c+[-u,0,-1],c+[-.43*u,-1.8,1],c+[u*.73,-1.1,0],c+[u*1.15,.8,.3],c+[u*.32,2,2],c+[-u*.58,1.6,1],c+[0,.7,3]]
  polybody('Loose sliver of horizon',points,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6),(0,5,4,3,2,1)],n,slate)
 tests.append((n,n,'kneeling'))
for j in [0,1,2,3,4,5,7]:tests.append((joints[j],joints[min(j+1,10)],'kneeling'))
for k,ns in lk.items():
 for n in ns:tests.append((n,ns[-1],'point'))
# The declaimed eastern point and the fixed shadow must leave a clear gap between their distal tips.
def inspect():
 gaps=[first(x,y) for x,y in [(412,222),(468,210),(515,212),(555,202),(590,201),(618,200)]]
 assert gaps.count(None)>=5,gaps
 return {'twoIndependentKneeChains':2,'taperingPhalanges':len(joints),'nearestSeverableJoint':'index.0','pointToShadowClearRays':gaps.count(None),'westwardStratumTokens':len(landmarks)}
