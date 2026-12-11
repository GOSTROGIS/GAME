exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(101,141,8),(290,142,1));bone('head',(295,139,1),(407,154,-7),'body');bone('tail',(112,143,10),(20,98,30),'body');bone('weir',(198,103,7),(299,54,10),'body')
legs=[[(115,178,-11),(101,205,-23),(78,248,-37),(54,260,-43)],[(168,178,29),(171,203,38),(160,235,49),(143,240,54)],[(259,174,-21),(244,205,-37),(228,253,-54),(210,282,-65)],[(337,177,20),(347,213,31),(368,243,42),(390,256,49)]];L=chainlimbs(legs)
wh=[[(406,160,-17),(374,175,-36),(331,208,-66),(305,247,-92)],[(419,159,-8),(434,174,-22),(449,209,-34),(447,249,-44)],[(420,144,4),(455,151,16),(469,172,25),(470,197,33)],[(399,164,9),(397,181,19),(397,212,35),(384,236,44)]]
for i,p in enumerate(wh):bone(f'barbel.{i}',p[0],p[-1],'head')
setup();vol('Heavy olive catfish',[(43,121,11),(84,120,11),(134,143,9),(195,147,7),(250,145,4),(296,144,2),(328,151,0)],[(9,12),(22,19),(39,32),(55,48),(59,49),(56,45),(39,39)],'body');vol('Catfish jaw',[(291,139,2),(325,136,-1),(356,139,-4),(391,149,-6),(420,155,-9)],[(44,40),(50,43),(42,38),(26,24),(4,15)],'head')
for i,p in enumerate(legs):
 ks=L[i];legsegments([p],[ks],[15,14,10,5]);a,b=p[1],p[-1]
 for j in range(7):
  q=at(b)+[(j-3)*6,4*np.sin(j/6*np.pi),j-3];leaf('Fan walking fin',a,q,4.5,ks[-1],(j-3)*2)
for j in range(15):
 t=j/14;leaf('Flared caudal fan',(90,125,11),(11+15*np.sin(.4+t*3),79+97*t,29-9*t),6.0,'tail',8)
for i,p in enumerate(wh):strand('Barbel',p,[2.8,1.75,.9,.11],f'barbel.{i}')
for x,y,z in [(368,146,-38),(379,138,22)]:ball((x,y,z),(4,3.8,3),'head',blackIron)
strand('Lip slit',[(357,170,-25),(385,162,-27),(415,157,-19),(423,158,-9)],[1.2,2.7,2.4,.7],'head',blackIron)
for i,t in enumerate(np.linspace(0,1,14)):
 c=at((84+220*t,44+16*np.sin(np.pi*t),17));ry=20+25*t;rz=18+23*t;ring('Wicker hoop',c,[0,1,0],[.45,0,1],ry,rz,2.5 if i in [0,13] else 1.35,'weir',paint,46)
for j in range(24):
 a=j*math.tau/24;ps=[(84+220*t+.45*(18+23*t)*np.sin(a),44+16*np.sin(np.pi*t)+(20+25*t)*np.cos(a),17+(18+23*t)*np.sin(a)) for t in np.linspace(0,1,17)];strand('Woven stakes',ps,[1.05]*len(ps),'weir',wood)
for j in range(12):
 t=(j+.5)/12;c=(103+165*t,63+8*np.sin(j),2+9*np.cos(j));ball(c,[1.8]*3,'weir',hot)
for x in (126,186,258):ring('Weir harness',(x,140,9),[0,1,0],[.30,0,1],53,47,2.1,'body',wood)
tests=suite(['head','weir','tail']+[f'barbel.{i}' for i in range(4)]+sum(L,[]))
def inspect():return proof([('convergingWhiskers',[f'barbel.{i}' for i in range(3)],'barbel.3'),('tiltWeirAfterSignal',['weir'],'head'),('fourWalkingFins',[ks[1] for ks in L],'body')])
