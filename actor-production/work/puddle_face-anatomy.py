bone('drain',(285,222,0),(278,171,0));sites=[(382,129,34,20,7),(224,111,19,12,-5)]
for i,(x,y,rx,ry,d) in enumerate(sites):
 bone('eye.'+str(i),(x,y,d),(x,y-ry*.6,d),'drain');bone('lid.'+str(i),(x,y,d),(x,y-ry,d),'eye.'+str(i))
bone('nose',(271,193,-4),(276,151,-4),'drain');bone('mouth',(279,251,-4),(276,213,-4),'drain')
drains=[(192,183,11,17,-2),(172,232,14,21,-9),(246,275,15,18,-6)]
for i,(x,y,rx,ry,d) in enumerate(drains):bone('well.'+str(i),(x,y,d),(x,y-ry,d),'drain')
for i,(x,y,d) in enumerate([(100,120,-16),(414,64,14),(522,187,27),(432,282,10),(222,351,-10),(90,249,-8)]):bone('sheet.'+str(i),(x,y,d),(x+24,y-4,d),'drain')
setup()
getform('surface_net',['sheet.'+str(i) for i in range(6)]+['drain','nose','mouth','eye.0','eye.1','well.0','well.1','well.2'],scale=.26)
getform('nose',['nose'],scale=.55);getform('lips',['mouth'],scale=.55)
for i,(x,y,rx,ry,d) in enumerate(sites):
 key='eye.'+str(i);lid='lid.'+str(i);rz=ry*.65
 sphere('Painted iris in puddle',(x,y,d),(rx,ry,rz),key,paint,(382,129,33,19))
 # Double-curved shell pivots around the transverse central axis. The sleeping eye's lid occupies its face.
 angle=.76 if i==0 else 2.21;vs=[];fs=[];N=43;L=18
 for j,t in enumerate(np.linspace(-.996,.996,N)):
  r=(1-t*t)**.5
  for k,theta in enumerate(np.linspace(-.42,angle,L)):
   vs.append((x+rx*1.035*t,y-ry*1.08*r*np.cos(theta),d-rz*1.19*r*np.sin(theta)-.3))
   if j and k:
    a=j*L+k;fs.append((a-L-1,a-1,a,a-L))
 o=polybody('Watery hinged eyelid',vs,fs,lid,black)
 edge=[vs[j*L+L-1] for j in range(N)]
 tube('Bright lid edge',edge,[.30+.45*np.sin(np.pi*j/(N-1)) for j in range(N)],steel,lid,8)
 ovalring('Detached wet orbit',(x,y,d+1),rx+1,ry+1,-1.6,1.15,key,black)
 tests.append((lid,lid,'nose'))
for i,(x,y,rx,ry,d) in enumerate(drains):
 n='well.'+str(i);N=48;vs=[];fs=[]
 for fac,depth in [(1.12,1),(1.01,-1),(.88,-1),(.72,.6),(.62,3),(.57,9),(.44,13)]:
  for a in np.arange(N)*math.tau/N:vs.append((x+rx*fac*np.cos(a)+1.5*np.sin(a),y+ry*fac*np.sin(a),d+depth+1.5*np.cos(a)))
 for j in range(6):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 polybody('Open drain well',vs,fs,n)
 for f in [1,.84,.68]:ovalring('Concentric drain lip',(x,y,d-.6),rx*f,ry*f,1.3,.58,n,steel)
 tests.append((n,n,'nose'))
for n in ['nose','mouth']+['sheet.'+str(i) for i in range(6)]:tests.append((n,n,'eye.0'))
def inspect():
 gaps=[first(x,y) for x,y in [(112,182),(220,191),(354,195),(438,203),(354,272),(202,313),(302,304)]]
 clear=[first(x,y) for x,y,*_ in drains]
 assert gaps.count(None)>=6 and clear.count(None)==3,(gaps,clear)
 return {'isolatedWaterGaps':gaps.count(None),'drainsOpen':clear.count(None),'blinkStations':2}
