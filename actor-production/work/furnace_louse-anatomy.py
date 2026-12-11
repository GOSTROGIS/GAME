exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'Kiln workshop','exec'))
bone('abdomen',(331,154,0),(428,147,0));bone('head',(250,178,0),(144,218,0),'abdomen')
segments=np.array([(139,220,20,34),(164,200,33,45),(208,178,53,56),(253,153,68,67),(300,138,78,76),(357,130,83,79),(405,128,76,75),(454,131,69,69),(501,145,57,55),(540,157,34,37),(552,166,12,14)])
def form(x,a,fac=1):
 y,ry,rd=[np.interp(x,segments[:,0],segments[:,k]) for k in range(1,4)];return np.array((x+9*np.sin(a),y-ry*np.cos(a)*fac-rd*.18*np.sin(a)*fac,rd*np.sin(a)*fac))
stations=np.array([215,244,270,294,318,342,366,390,414,438,462,486,507,527])
for i,(start,end) in enumerate(zip(stations,stations[1:])):
 a=form(end,-.92);b=form(end,-1.88);bone(f'fin.{i+1}',a,b,'abdomen');bone(f'heat.{i+1}',a,b,'abdomen')
legs=[[(163,219,-41),(96,238,-54),(68,260,-62),(36,324,-69)],[(256,210,-59),(241,249,-77),(214,303,-87),(180,362,-89)],[(334,195,-71),(354,225,-82),(365,269,-92),(370,354,-99)],[(399,181,-62),(422,210,-78),(450,258,-83),(466,337,-82)],[(482,169,-49),(512,197,-67),(544,250,-76),(566,316,-77)],[(167,195,32),(122,205,44),(95,219,55),(72,259,60)],[(331,174,54),(350,199,74),(367,244,82),(378,285,79)],[(437,155,58),(474,174,75),(506,207,83),(525,255,89)],[(522,159,27),(545,174,38),(564,195,47),(583,228,52)]]
legbones=[makechain(f'leg.{i+1}',pp,'abdomen') for i,pp in enumerate(legs)]
for i,yy in enumerate((0,1)):
 bone(f'antenna.{i}',(143,205,(-1)**i*13),(60,198,(-1)**i*28),'head')
for i,(x,y) in enumerate(((108,283),(144,270),(169,276))):bone(f'jaw.{i}',(x+12,y-31,-21+i*6),(x,y+9,-27+i*6),'head')
setup()
# Smooth body beneath segmented shell; open vent gaps surround the individually tipped cooling teeth.
N=50;X=np.linspace(140,551,38);vv=[form(x,a,.81) for x in X for a in np.arange(N)*math.tau/N];ff=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(X)-1) for j in range(N)];section_geom(vv,ff,'abdomen',scale)
def plate(xa,xb,lo,hi,bind,mm,fac=1):
 N=28;K=7;vv=[]
 for i in range(K+1):
  t=i/K
  for j in range(N+1):
   a=lo+(hi-lo)*j/N;xx=(1-t)*xa+t*xb+5*np.cos(a*.88);vv.append(form(xx,a,fac*(.98+.033*np.sin(t*np.pi))))
 ff=[(i*(N+1)+j,i*(N+1)+j+1,(i+1)*(N+1)+j+1,(i+1)*(N+1)+j) for i in range(K) for j in range(N)]
 section_geom(vv,ff,bind,mm)
for xa,xb in [(145,175),(172,210),(201,239),(501,526),(522,550)]:plate(xa,xb,-1.95,1.95,'head' if xa<240 else 'abdomen',paint)
for i,(xa,xb) in enumerate(zip(stations,stations[1:])):
 key=f'fin.{i+1}';plate(xa,xb-2,-.91,1.77,'abdomen',paint)
 plate(xa+1.8,xb-2,-1.75,-.84,f'heat.{i+1}',heat,.87)
 for sign in (-1,1):
  lo=-1.87 if sign<0 else 1.2;hi=-.70 if sign<0 else 1.87
  ps=[form(xa+(xb-xa)*.65,a,.97)+[0,0,0] for a in np.linspace(lo,hi,7)]
  radi=[1.9,4.6,5.7,5.2,3.7,2.0,.3] if sign<0 else [1.2,3,4,3,2,1,.2]
  fib('Separate scorched tooth',ps,radi,key,tooth if sign<0 else paint,10,3,.48,.04)
 for a in (-.76,-.37,.05,.50):
  q=form(xa+5+4*np.cos(a),a,1.02);ball(q,(2.0,1.7,1.8),'abdomen',iron)
for i,(pp,bs) in enumerate(zip(legs,legbones)):
 for j,(a,b) in enumerate(zip(pp,pp[1:])):
  rad=([17,15,13] if i<5 else [11,9,7])[j];bind=bs[j];a=np.array(a);b=np.array(b);v=b-a
  if j==2:fib('Sharp hooked tarsus',[a,a+.32*v+[1.2,-1.4,0],a+.72*v,b],[rad,rad*.72,rad*.36,.35],bind,paint,13,4,.75,.07)
  else:banded('Armored limb',a,b,(rad,rad*.79),bind)
  ball(a,(rad*1.13,rad*1.11,rad*.92),bind,paint)
for i,(x,y) in enumerate(((108,283),(144,270),(169,276))):
 sg=i-1;q=(x+14,y-36,-21+i*6);k=f'jaw.{i}';ball(q,(10,11,8),k,paint);fib('Curved mandible',[q,(x+2,y-12,-26+i*6),(x-8,y+5,-29+i*6),(x-24,y+27,-31+i*6)],[7,7.2,4.1,.16],k,paint,11,5)
for i in (0,1):
 dd=(-1)**i*13;fib('Tapering feeler',[(145,205,dd),(112,192,dd*1.65),(80,191+i*6,dd*2),(42,210+i*6,dd*2.3),(18+i*9,242+i*5,dd*2.6)],[1.8,1.65,1.35,.8,.12],f'antenna.{i}',paint,7,5)
finish_meshes();tests=[(f'fin.{i}',f'fin.{i}','abdomen') for i in range(1,14)]+[(n,n,'abdomen') for bs in legbones for n in bs]+[(f'jaw.{i}',f'jaw.{i}','abdomen') for i in range(3)]
def inspect():
 moves=[];heatTravel=[]
 for i in range(1,14):
  key=f'fin.{i}';b=rig.pose.bones[key];b.rotation_mode='XYZ';b.rotation_euler.x=.49;p=coords();delta=np.linalg.norm(p-rest,axis=1);mv=float(np.max(delta[gs==key]));st=float(np.max(delta[gs==f'fin.{i%13+1}']));assert mv>.01 and st<1e-5;moves.append([mv,st]);b.rotation_euler.x=0
 for i in range(1,14):
  key=f'heat.{i}';b=rig.pose.bones[key];b.location.y=.08;delta=np.linalg.norm(coords()-rest,axis=1);mv=float(np.max(delta[gs==key]));assert mv>.06 and np.max(delta[gs==f'heat.{i%13+1}'])<1e-5;heatTravel.append(mv);b.location.y=0
 return evidence(dict(independentEmberTravel=heatTravel,frontToBackFinControls=len(moves),separateFinTests=moves,legChains=len(legbones),mouthHooks=3))

