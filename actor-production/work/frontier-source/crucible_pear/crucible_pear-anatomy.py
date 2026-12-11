exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(212,229,2),(216,102,1));bone('split',(265,129,1),(305,291,-25),'body');bone('seed',(281,253,-35),(294,241,-39),'body');bone('stalk',(221,80,1),(154,25,4),'body')
legs=[[(137,292,-17),(113,326,-27),(77,335,-36),(61,371,-46),(57,399,-54)],[(173,311,27),(165,339,31),(150,363,37),(143,380,44),(151,389,48)],[(241,308,-19),(225,346,-35),(210,368,-42),(243,386,-57),(251,433,-69)],[(299,298,17),(316,334,27),(352,347,33),(364,379,41),(374,410,47)]];L=chainlimbs(legs);setup()
rings=[(218,67,14,12),(219,77,28,24),(220,91,37,33),(218,118,49,39),(221,152,65,55),(224,187,86,66),(227,224,104,78),(226,254,114,82),(226,284,111,78),(225,312,92,68),(225,335,65,48),(226,346,27,20)]
for i,(a,b) in enumerate(zip(rings,rings[1:])):
 for j in range(76):
  t0=j/76*math.tau;t1=(j+1)/76*math.tau;tm=(t0+t1)/2
  def cross(row,t):
   x,y,rx,rz=row;return [x+rx*np.cos(t),y,rz*np.sin(t)]
  fiss=-1.03+.13*np.sin(i*.97);gap=.065+.18*np.sin(np.pi*i/(len(rings)-1))**2
  if abs(tm-(math.tau+fiss))<gap:continue
  k='split' if math.tau+fiss+gap<tm<math.tau-.03 else 'body';q=[cross(a,t0),cross(a,t1),cross(b,t1),cross(b,t0)];section_geom(q,[(0,1,2,3)],k,paint)
  if abs(abs(tm-(math.tau+fiss))-gap)<.07:
   q2=[at(v)*[1,1,.80] for v in q];section_geom(q+q2,[(0,3,7,4),(1,5,6,2)],k,ironPatina)
vol('Furnace seed',[(268,224,-50),(277,234,-48),(286,249,-49),(289,264,-48),(286,274,-47)],[(1,2),(7,5),(10,6),(6,5),(.3,.5)],'seed',heat)
strand('Cured fruit twig',[(221,76,1),(210,44,2),(200,20,4),(178,12,4),(156,25,6),(122,27,9)],[7,5,4,2.8,2.1,.8],'stalk');leaf('Withered leaf',(149,26,6),(61,158,12),24,'stalk',-9,paint,2.8)
legsegments(legs,L,[10,8,6.5,4.5,3.9])
for p,ks in zip(legs,L):
 for j in range(5):
  q=at(p[-1]);t=q+[(j-2)*11,8+11*np.sin(np.pi*j/4),-6+j*2];strand('Fine root toes',[q,q+(t-q)*.38+[0,-1,0],q+(t-q)*.81+[0,1,0],t],[3.4,2.9,1.35,.2],ks[-1])
for j in range(11):
 q=at((151+j*4.6,259-j*12,-55));strand('Relief vine',[q,q+[3,-6,-1],q+[7,-11,-1],q+[6,-19,0]],[1.3,1.4,1,.25],'body',seam)
tests=suite(['split','seed','stalk']+sum(L,[]))
def inspect():return proof([('fissureClosesBeforeDischarge',['split'],'seed'),('seedDischarge',['seed'],'split'),('fourWalkingRootChains',[ks[1] for ks in L],'body')])
