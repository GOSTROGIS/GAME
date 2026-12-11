exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(137,105,3),(307,91,0));bone('face',(308,93,0),(329,166,-5),'body')
legs=[[(137,125,-19),(111,170,-26),(92,193,-37),(62,237,-51),(56,269,-62)],[(111,130,23),(134,179,32),(145,203,44),(150,238,49),(166,263,51)],[(252,121,-17),(203,157,-27),(212,180,-38),(249,235,-51),(254,277,-64)],[(295,124,23),(291,172,37),(296,198,41),(318,232,48),(339,265,53)]];L=chainlimbs(legs)
pods=[[(154,84,0),(124,60,-1),(91,60,-5),(70,77,-7),(59,112,-11)],[(185,64,10),(172,29,13),(157,15,17),(134,19,16),(118,35,14)],[(163,77,-9),(158,54,-14),(148,46,-18),(142,59,-22),(144,77,-24)],[(282,79,10),(298,20,18),(315,7,22),(339,15,24),(352,27,27)],[(311,90,-3),(336,47,-10),(351,49,-16),(362,83,-22),(379,113,-29)],[(327,99,17),(378,65,27),(411,61,33),(436,76,38),(450,113,44)]]
for i,p in enumerate(pods):bone(f'pod.{i}',p[0],p[-1],'body');bone(f'bowl.{i}',p[-1],at(p[-1])+[4,15,0],f'pod.{i}')
setup();vol('Crooked orchard back',[(85,138,4),(113,117,5),(158,111,4),(200,95,3),(244,84,3),(285,90,0),(320,106,0)],[(6,8),(28,25),(42,36),(37,39),(39,37),(33,30),(20,20)],'body');vol('Root mask',[(290,88,0),(312,97,-2),(323,113,-3),(327,146,-4),(328,164,-5)],[(14,17),(23,21),(21,19),(10,9),(2,2)],'face');legsegments(legs,L,[15,13,10,8,6.5])
for p,ks in zip(legs,L):
 c=at(p[-1])
 for j in range(5):strand('Forked bronze toe',[c,c+[(j-2)*5,2,-4],c+[(j-2)*11,13+j%2*4,-7],c+[(j-2)*13,18,-10]],[5.7,4.5,2.4,.4],ks[-1])
for i,p in enumerate(pods):
 k=f'pod.{i}';b=f'bowl.{i}';strand('Recurved pod stalk',p,[3.2,2.3,1.9,1.6,1.4],k);q=at(p[-1]);rad=17 if i<5 else 12
 for j in range(28):
  a0=j/28*math.tau;a1=(j+1)/28*math.tau
  def bp(t,a):return q+[rad*t*np.cos(a),rad*.7*(1-t*t)+2*np.cos(a),rad*.82*t*np.sin(a)]
  for st,en in zip([.01,.25,.5,.75],[.25,.5,.75,1]):section_geom([bp(st,a0),bp(st,a1),bp(en,a1),bp(en,a0)],[(0,1,2,3)],b,paint)
 ring('Worn ladle rim',q,[1,.12,0],[0,0,1],rad,rad*.82,1,b,seam);ball(q+[2,rad*.35,0],(rad*.67,1.1,rad*.53),b,heat);strand('Sap drip',[q+[0,10,0],q+[.4,16,0],q+[-.3,26+i%3*3,-1]],[1.6,.55,.16],b,seam)
for j in range(100):
 x=rng.uniform(86,310);y=113-32*np.sin((x-86)/224*np.pi)+rng.uniform(-18,19);z=rng.uniform(-25,19);q=at((x,y,z));leaf('Brown orchard leaf',q,q+[rng.uniform(-14,9),rng.uniform(9,32),rng.uniform(-5,3)],rng.uniform(2,5),'body',2)
for j in range(16):
 q=at((310+j*1.8,108+4*np.sin(j),-15));strand('Root beard',[q,q+[4,14,0],q+[-2,36,1],q+[-5+j%4,47+j%5*4,2]],[2.8,2.1,1.4,.2],'face')
tests=suite(sum(L,[])+['face']+[f'{k}.{i}' for k in ('pod','bowl') for i in range(6)])
def inspect():return proof([('ladlesEmptyInSequence',[f'bowl.{i}' for i in range(6)],'body'),('independentStalks',[f'pod.{i}' for i in range(6)],'face'),('orchardStride',[ks[1] for ks in L],'body')])
