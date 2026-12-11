exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(118,188,0),(279,207,6));tail=[(279,207,6),(343,217,8),(395,221,11),(445,205,15),(458,178,17),(441,152,16),(399,138,14),(380,122,13),(408,94,12)];T=makechain('tail',tail,'body')
necks=[[(117,201,4),(81,174,-3),(70,144,-7),(79,123,-12),(74,98,-14),(49,75,-16)],[(122,192,10),(113,156,13),(136,120,15),(138,99,17),(122,78,13),(126,51,5),(159,32,-2)],[(117,200,-18),(113,172,-19),(141,151,-21),(173,141,-23),(189,117,-25),(200,93,-26),(232,69,-27)]];N=chainlimbs(necks,name='neck');jaws=[]
for i,p in enumerate(necks):
 a=at(p[-1]);aim=norm(a-at(p[-2]));end=a+aim*(20 if i!=1 else 9);k=f'jaw.{i}';bone(k,a,end,N[i][-1]);jaws.append(k)
setup()
for j in range(3):
 ps=[]
 for i,t in enumerate(np.linspace(0,1,41)):ang=t*math.tau*2+j*math.tau/3;ps.append((100+204*t,200+18*np.cos(ang)+11*t,17*np.sin(ang)))
 vol('Braided common body',ps,[(15,15)]*len(ps),'body')
continuous_swimmer('Curved muscular tail',tail,[22,21,18,15,12,9,6,4,.3],T,6)
for i,(p,ks) in enumerate(zip(necks,N)):
 continuous_swimmer('Articulated neck',p,[17-j*.92 for j in range(len(p))],ks,4)
 c=at(p[-1]);v=norm(c-at(p[-2]));jaw=jaws[i]
 if i==1:
  ring('Completed white ring of teeth',c+[6,-1,-4],[1,0,0],[0,1,0],9.8,11.3,2.4,jaw,paint,40)
  for j in range(19):
   a=j*math.tau/19;q=c+[6+9*np.cos(a),-1+10*np.sin(a),-5];strand('Radial ring tooth',[q,q+[-3.8*np.cos(a),-4.1*np.sin(a),-1]],[1.35,.09],jaw,ivory)
 else:
  e=c+v*21;up=c+[0,-4,-2];lo=c+[0,4,-3];vol('Upper snout',[up,e+[0,-5,0]],[9,3],ks[-1]);vol('Opening lower jaw',[lo,e+[0,10,0]],[6,2],jaw)
  for j in range(10):
   t=(j+.5)/10;q=(1-t)*lo+t*(e+[0,10,-3]);strand('Interlocking teeth',[q,q+[0,-4-j%3,-1]],[1.05,.08],jaw,ivory)
for j,c in enumerate([(64,213,12),(161,234,-24),(266,216,22),(316,238,-21)]):leaf('Webbed side fin',c,at(c)+[-37,36,-18],17,'body',-6,paint,3)
tests=suite(T+sum(N,[])+jaws)
def inspect():return proof([('firstTwoJawsOpen',jaws[:2],jaws[2]),('thirdClosesRing',[jaws[2]],jaws[0]),('threeDistinctNecks',[ks[1] for ks in N],'body'),('coilTail',T[::2],'body')])

