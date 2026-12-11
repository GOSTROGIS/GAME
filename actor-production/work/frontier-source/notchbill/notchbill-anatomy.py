exec(compile((w/'census-feathers.py').read_text(),'census plumage','exec'))
bone('body',(165,159,0),(299,116,0));bone('neck',(292,115,0),(338,58,1),'body');bone('head',(337,53,0),(388,76,-4),'neck');bone('bill',(382,68,-4),(470,165,-9),'head')
legs=[[(204,202,-10),(171,244,-16),(156,311,-24),(157,320,-27)],[(283,197,18),(259,239,28),(321,255,31),(337,277,28)]];L=[makechain(f'step.{i}',p,'body') for i,p in enumerate(legs)]
for i in range(2):bone(f'wing.{i}',(271,100,i*38-24),(77,189,i*52-26),'body')
bone('tail',(137,177,0),(38,226,3),'body');setup()
muscle([(80,191,4),(147,159,3),(205,146,1),(253,142,0),(284,133,0),(310,114,0)],[(8,8),(32,27),(57,40),(65,44),(45,33),(32,26)],'body',hair=200,N=30)
muscle([(286,146,0),(306,108,0),(327,70,1),(342,53,0)],[(39,26),(35,26),(26,22),(19,18)],'neck',hair=100)
muscle([(309,58,1),(325,39,0),(347,40,-1),(366,52,-2),(385,69,-4)],[(9,12),(22,18),(24,22),(20,18),(7,6)],'head',hair=90)
for d in (-20,15):eye((356,44,d),4.3,'head')
for i,p in enumerate(legs):
 for j,(a,b,k) in enumerate(zip(p,p[1:],L[i])):
  fib('Tendon and leg',[a,b],[6-j,4.4-j*.9],k,paint,12,3);v=np.array(b)-a
  for t in np.arange(.12,1,.14):c=np.array(a)+v*t;cyl('Toe scale ring',c,c+v*.025,4.6-j,4.8-j,k,paint,10)
 birdfeet(p[-1],L[i][-1],1 if i==0 else .57)
for i in range(2):
 z=-28 if i==0 else 30
 for row in range(3):
  for j in range(11):
   t=j/10;root=(258+23*t-27*row,83+53*t+15*row,z);end=(83+91*t+row*23,180+12*t-16*row,z+(-1 if i==0 else 1)*(9-4*row));quill(root,end,9+2*t,f'wing.{i}',curve=-9)
for j in range(11):quill((162,162+j*3,(j-5)*1.8),(43+j*.83,209+j*1.94,(j-5)*4),7.5,'tail',curve=-5)
A=np.array((383,70,-4));B=np.array((470,165,-9));v=B-A;u=norm(np.cross(v,[0,0,1]));mm=mat('Burnished notched brass',(.36,.205,.071),.71,.46)
for j,(t0,t1,r0,r1) in enumerate([(0,.67,5.2,3.8),(.67,.73,2.1,2.05),(.73,.89,3.8,2.8),(.89,1,2.8,.15)]):
 shift=u*(1.65 if j==1 else 0);cyl('Notched bill',A+t0*v+shift,A+t1*v+shift,r0,r1,'bill',mm,12)
finish_meshes();tests=[(k,k,'body') for ks in L for k in ks]+[(k,k,'body') for k in ['bill','head','tail','wing.0','wing.1','neck']]
def inspect():
 gait=[]
 for k in [L[0][0],L[1][0],'head']:
  gait.append(test_isolated([k],('body' if k=='head' else 'bill')))
 return evidence(dict(firstTwoStepsThenThirdStrike=gait,notchWidthPixels=5.5,wings=test_isolated(['wing.0','wing.1'],'body')))
