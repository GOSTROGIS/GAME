exec(compile((w/'dunmire-geometry.py').read_text(),'Cinderward workshop','exec'))
bone('body',(225,261,1),(300,156,1));bone('head',(303,143,1),(350,130,-6),'body');bone('cradle',(254,242,4),(241,355,1),'body')
legs=[[(199,261,11),(162,292,23),(119,315,38),(96,372,53),(67,431,60)],[(198,269,-13),(172,299,-24),(163,360,-41),(149,424,-55),(135,452,-62)],[(273,252,20),(289,292,34),(299,330,46),(286,383,54),(267,406,62)],[(285,226,-13),(329,262,-23),(364,290,-36),(350,346,-49),(354,420,-61)],[(311,193,-6),(332,198,-14),(346,196,-26),(355,222,-33),(355,255,-39)],[(322,195,15),(354,218,21),(390,209,32),(403,234,43),(407,270,49)]];L=chainlimbs(legs)
wings=[((267,162,-8),(14,19,-76),55),((270,175,18),(194,45,87),33),((260,177,-12),(12,311,-84),48),((268,183,18),(70,347,93),33)]
for i,(a,b,wi) in enumerate(wings):bone(f'wing.{i}',a,b,'body')
for j in range(3):
 x=213+20*j;bone(f'clasp.{j}',(x,279,-16),(x-1,350,-26),'cradle');bone(f'cocoon.{j}',(x,288,-11),(x-5,346,-19),'cradle')
setup();muscle([(165,300,0),(199,269,1),(232,239,1),(260,201,0),(281,174,0),(307,149,0)],[(8,11),(24,23),(30,27),(30,26),(27,22),(18,16)],'body',hair=580);muscle([(295,151,0),(312,130,-1),(331,121,-2),(349,132,-5),(361,149,-5)],[(12,12),(19,17),(20,18),(14,11),(5,6)],'head',hair=220)
legsegments(legs,L,[8.5,7.4,5.5,3.5,.65])
for j,(a,b) in enumerate([((338,115,-4),(245,16,-33)),((350,112,3),(354,16,35))]):
 p=[a,(a[0]-18+j*32,a[1]-28,a[2]+j*4),((a[0]+b[0])/2,b[1]+28,b[2]*.6),b];dp=spline(p,9);strand('Feathered antenna shaft',p,[2.8,2,1.2,.16],'head')
 for i,q in enumerate(dp[2:-1]):strand('Bronze comb',[q,q+[-8+15*j,-2,1],q+[-16+30*j,-7,2]],[1,.7,.1],'head')
for i,(a,b,wi) in enumerate(wings):
 a,b=at(a),at(b);v=b-a;u=norm(np.cross(v,[0,0,1]));key=f'wing.{i}'
 def q(t,s):return a+t*v+u*(np.sin(t*np.pi)*wi*s-.09*wi*np.sin(t*np.pi))+[0,0,5*np.sin(t*np.pi)*(1-abs(s))]
 for n in range(21):
  t=n/21;en=(n+1)/21
  for j in range(8):
   if j in [0,7] and n>12 and (n+j+i)%3==0:continue
   if j in [1,6] and n>13 and (n+j*i)%6==0:continue
   s=-1+j/4;se=s+.25;section_geom([q(t,s),q(t,se),q(en,se),q(en,s)],[(0,1,2,3)],key,paint)
  if n%2==1:
   p=[q(max(0,t-.13),0),q(t,.56),q(en,1)];strand('Frayed wing vein',p,[.9,.65,.32],key,wood)
 for s in [-1,0,1]:
  ps=[q(t,s) for t in np.linspace(0,1,27)];strand('Wing spar',ps,[1.3 if s==0 else .8]*len(ps),key,paint)
for x,y,z in [(351,130,-18),(349,127,9)]:ball((x,y,z),(8,8,5),'head',heat)
strand('Coiled proboscis',[(355,142,-9),(375,157,-13),(382,175,-12),(377,185,-13),(369,182,-13),(370,174,-14),(376,177,-14)],[1.7,1.55,1.3,1.1,.9,.6,.13],'head',wood)
for j in range(3):
 x=213+20*j;k=f'cocoon.{j}';z=-15 if j!=1 else 3
 vol('Glass cocoon',[(x+4,286,z),(x+4,301,z),(x,322,z),(x-5,341,z),(x-6,346,z)],[(3,3),(11,9),(13,10),(8,7),(2,2)],k)
 strand('Forged cradle clasp',[(x+8,268,z-3),(x+12,285,z-5),(x+12,317,z-8),(x+2,350,z-6),(x-8,352,z-3)],[2.7,2.2,2.3,2.5,1.8],f'clasp.{j}',blackIron)
for cy,rx,rz in [(290,41,18),(344,40,18),(354,29,11)]:ring('Iron cradle band',(240,cy,0),[1,0,0],[0,.22,1],rx,rz,2.3,'cradle',blackIron,48)
for j in [0,1]:strand('Cradle suspension',[(248+j*23,222,-8+j*20),(242+j*20,250,-8+j*17),(216+j*47,287,-7+j*14)],[2.8,2.3,2.3],'cradle',blackIron)
tests=suite(['head','cradle']+sum(L,[])+[f'wing.{i}' for i in range(4)]+[f'{k}.{i}' for k in ['clasp','cocoon'] for i in range(3)])
def inspect():return proof([('threeSeparateClaspReleases',[f'clasp.{i}' for i in range(3)],'cradle'),('broodRemainsSuspended',['clasp.2'],'cocoon.2'),('fourMothWings',[f'wing.{i}' for i in range(4)],'cradle'),('independentWalkingLegs',[ks[1] for ks in L],'body')])
