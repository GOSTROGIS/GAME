exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(88,135,0),(238,92,0));tail=[(244,85,8),(308,52,11),(369,50,12),(426,43,13),(466,12,19)];T=makechain('tail',tail,'body')
edgepts=[(37,233,-25),(51,255,-32),(88,268,-39),(139,283,-48),(212,286,-55),(298,282,-46),(369,264,-37),(424,237,-25),(454,207,-9),(446,175,6),(412,151,17),(354,137,26),(287,129,28)]
for i,p in enumerate(edgepts):bone(f'ray.{i}',(93,169,0),p,'body')
bone('left.fin',(122,112,2),(14,117,19),'body');bone('right.fin',(167,135,5),(318,160,-35),'body');setup()
outline=[(52,140,-2),(58,122,4),(87,106,7),(133,88,10),(181,75,12),(231,58,15),(263,64,14),(259,97,10),(229,120,4),(190,149,-6),(154,171,-13),(111,194,-13),(74,184,-8)]
contour('Skate central disc',outline,(145,125,4),25,'body')
for poly,c,k in [([(9,115,12),(21,86,16),(50,49,20),(79,39,23),(103,54,21),(125,65,16),(184,69,11),(164,96,5),(118,135,-1),(76,156,-3),(28,151,8)],(83,99,12),'left.fin'), ([(127,146,-5),(194,100,8),(244,72,12),(267,102,4),(294,132,-4),(318,157,-13),(311,168,-17),(272,171,-22),(235,188,-27),(198,196,-29),(153,187,-19),(123,170,-9)],(210,149,-9),'right.fin')]:contour('Pectoral wing',poly,c,8.5,k)
for i,(a,b,k) in enumerate(zip(tail,tail[1:],T)):vol('Skate tail',[a,b],[17/(i+1),12/(i+1)],k);leaf('Tail finlets',a,b,7 if i<2 else 9,k,3)
for i,(x,y) in enumerate([(133,147),(165,122)]):ball((x,y,-23),(5,5,4),'body',blackIron);ball((x-1,y-1,-26),(1.5,1.6,1),'body',ochre)
silk=milky('Living fin mesh',(.20,.33,.31),.25)
for i,end in enumerate(edgepts):
 a=at((90+i*.8,173-i*2,0));b=at(end);v=b-a;key=f'ray.{i}';p=[a,a+v*.35+[0,15,0],a+v*.68+[0,13,1],b];strand('Radial living fin',p,[2.4,1.5,1.6,2.2],key);ball(b,(3.6,2.7,2.4),key)
 if i:
  prev=at(edgepts[i-1]);base=at(edgepts[i])
  for t0,t1 in zip(np.linspace(.18,.88,6),np.linspace(.32,1,6)):
   q=[(1-t)*a+t*(prev*(1-s)+base*s)+[0,9*np.sin(np.pi*s)*t,0] for t,s in [(t0,0),(t0,1),(t1,1),(t1,0)]];qmid=(q[0]+q[1]+q[2]+q[3])*.25;patch=[qmid+(corner-qmid)*.83 for corner in q];section_geom(patch,[(0,1,2,3)],key,silk) if t1>.83 else None;strand('Fin cross-web',[q[2],(q[2]+q[3])*.5+[0,4,0],q[3]],[.4,.62,.4],key,silk)
for j in range(9):
 q=at((72+j*4.2,170+5*np.sin(j*.4),-16));strand('Skate mouth barbels',[q,q+[-3,9,0],q+[-9+j*.8,19+j%3*4,-6],q+[-15+j*2,24+j%3*5,-11]],[1.6,1.25,.9,.14],'body')
tests=suite(T+['left.fin','right.fin']+[f'ray.{i}' for i in range(len(edgepts))])
def inspect():return proof([('sequentialNetEdges',[f'ray.{i}' for i in range(len(edgepts))],'body'),('tailScull',T,'left.fin'),('independentDiscWings',['left.fin','right.fin'],'body')])

