exec(compile((w/'dunmire-geometry.py').read_text(),'Cinderward workshop','exec'))
bone('body',(119,137,0),(218,157,1));bone('head',(123,135,0),(94,107,-4),'body');abd=[(199,155,0),(244,177,2),(286,195,4),(333,224,9)];A=makechain('abdomen',abd,'body')
legs=[[(132,158,-6),(97,186,-17),(79,222,-29),(54,268,-42),(37,285,-50)],[(163,164,-15),(147,193,-24),(119,220,-39),(96,283,-51),(79,300,-62)],[(190,164,-11),(186,190,-21),(175,232,-34),(162,267,-45),(172,286,-50)],[(179,159,18),(215,192,27),(219,225,40),(219,245,50),(232,261,52)],[(223,164,21),(244,198,32),(276,207,44),(286,227,52),(299,243,57)],[(255,174,23),(279,208,33),(305,223,44),(321,253,54),(338,273,61)]];L=chainlimbs(legs)
wings=[[(151,132,15),(206,89,31),(273,36,57),(324,23,79)],[(171,137,-10),(266,91,-24),(386,41,-49),(464,26,-76)],[(166,141,16),(234,140,49),(291,147,81),(330,165,103)],[(176,140,-12),(288,141,-30),(391,156,-51),(448,178,-76)]]
for i,p in enumerate(wings):bone(f'wing.{i}',p[0],p[-1],'body')
setup();vol('Pale lacewing thorax',[(109,124,-1),(129,137,0),(158,142,0),(184,147,1),(209,157,0)],[(9,8),(15,12),(19,14),(17,14),(10,9)],'body');vol('Curved lacewing face',[(116,132,0),(109,115,0),(96,105,-2),(84,124,-4)],[9,11,9,1.3],'head');continuous_swimmer('Leaflike abdomen',abd,[16,15,11,1],A,3);legsegments(legs,L,[4.7,3.7,2.8,1.7,.45])
for i,(q,e) in enumerate([((87,103,-8),(15,60,-18)),((96,102,3),(177,39,18))]):
 p=[q,at(q)+[-10 if i==0 else 10,-23,0],at(e)+[29 if i==0 else -24,-33,3],at(e)+[9,-18,1],e];strand('Fine comb antenna',p,[1.8,1.5,1.1,.7,.12],'head')
 for j in range(18):
  ps=spline(p,7);u=ps[j+3];strand('Antenna barb',[u,u+[-4,-3,1]],[.36,.05],'head')
for i,p in enumerate(wings):
 k=f'wing.{i}';base=at(p[0]);tip=at(p[-1]);v=tip-base;u=norm(np.cross(v,[0,0,1]));width=(24,30,19,25)[i]
 glass=milky('Blue or amber glass pane '+str(i),(.20,.37,.41) if i in [0,2] else (.36,.23,.095),.24);vein=embermat('Cooling veins '+str(i),(.14,.24,.28) if i in [0,2] else (.39,.20,.049),(.042,.18,.31) if i in [0,2] else (.56,.20,.018),.38)
 def q(t,s):
  return base+v*t+u*(np.sin(t*np.pi)*(-7+width*s*(1+.35*t)))+[0,0,4*np.sin(np.pi*t)*(1-s*s)]
 for j in range(11):
  lo=j/11;hi=(j+1)/11
  for z,z2 in zip([-1,-.5,0,.5],[-.5,0,.5,1]):
   vv=[q(lo,z),q(lo,z2),q(hi,z2),q(hi,z)];section_geom(vv,[(0,1,2,3)],k,glass)
  if 0<j<11:
   for s in (-1,1):strand('Glass crossvein',[q(lo-.07,0),q(lo,.52*s),q(hi,s)],[.62,.48,.29],k,vein)
 for s in [-1,-.48,0,.48,1]:
  vv=[q(t,s) for t in np.linspace(0,1,26)];strand('Veined leading edge',vv,[.9 if s in [-1,0,1] else .38]*len(vv),k,vein)
for j in range(19):
 q=at((127+j*7,145+j*2.4,-12));leaf('Lacy abdomen frill',q,q+[-6,9+j%4*3,-1],3,'body' if j<11 else A[min(2,(j-11)//3)],2)
tests=suite(['head']+A+sum(L,[])+[f'wing.{i}' for i in range(4)])
def inspect():return proof([('coolBlueWings',['wing.0','wing.2'],'wing.1'),('amberWingDive',['wing.1','wing.3'],'wing.0'),('sixWalkingLegs',[ks[1] for ks in L],'body')])
