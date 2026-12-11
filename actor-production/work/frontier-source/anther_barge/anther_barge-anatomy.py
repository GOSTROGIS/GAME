exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
bone('body',(106,173,4),(330,161,1));bone('neck',(326,167,1),(425,153,-2),'body')
legs=[[(66,193,-13),(44,214,-23),(30,240,-34),(28,255,-39)],[(111,191,24),(99,211,31),(90,231,40),(88,238,44)],[(301,185,-23),(293,213,-39),(281,246,-52),(288,275,-61)],[(366,175,23),(394,194,35),(411,228,47),(433,256,59)]];L=chainlimbs(legs)
F=[[(176,122,1),(174,88,1),(147,21,3)],[(215,124,8),(224,93,9),(207,33,11)],[(266,121,10),(278,99,11),(266,60,14)]]
for i,p in enumerate(F):bone(f'flower.{i}',p[0],p[-1],'body')
pads=[((99+28*i,207,-21),(65+28*i,246+4*np.sin(i),-40)) for i in range(6)]
for i,p in enumerate(pads):bone(f'paddle.{i}',*p,'body')
setup();vol('Low tortoise trunk',[(32,178,8),(59,169,7),(109,162,6),(187,159,4),(249,152,3),(304,151,2),(346,166,0)],[(4,9),(32,26),(45,40),(45,61),(42,56),(34,42),(20,21)],'body');vol('Extended turtle head',[(316,170,0),(350,164,0),(381,154,-1),(404,146,-2),(427,148,-3),(449,145,-4)],[(18,18),(20,18),(18,16),(19,18),(15,17),(4,5)],'neck');legsegments(legs,L,[19,18,14,10])
for i,p in enumerate(legs):
 for j in range(4):q=at(p[-1])+[(j-1.5)*4,0,-3];strand('Blunt claws',[q,q+[5,6,-1]],[2.6,.4],L[i][-1])
for i,(a,b) in enumerate(pads):
 a,b=at(a),at(b);mid=(a+b)*.5+[3,-1,0];strand('Paddle wrist',[a,mid],[2.6,2.2],f'paddle.{i}');leaf('Paddle flipper',mid,b,6.5,f'paddle.{i}',-2,brassPatina,2)
for yshift in [0,4,9]:
 ring('Open sedge hull',(192,153+yshift,6),[1,-.12,0],[0,.39,1],145,65,2.2,'body',wood,77)
for j in range(15):
 t=j/14;x=41+295*t;h=88-42*np.sin(np.pi*t);a=at((x,164-13*t,-43+20*abs(2*t-1)));q=a+[13,-h,51];e=a+[23,4,98];strand('Arched woven sedge stem',[a,a+[4,-h*.65,16],q,e+[0,-h*.55,-10],e],[2,2.1,1.6,1.4,1.7],'body',paint)
for i,p in enumerate(F):
 a,c,b=map(at,p);key=f'flower.{i}';strand('Pollen stalk',[a,c],[3.8,3],key)
 for j in [-1,1]:
  t=c+[3*j,-3,j*4];e=b+[6*j,0,6*j];vol('Golden anther lobe',[t,(t+e)*.5,e],[(4,4),(8,6),(2.1,2.1)],key)
for i in range(11):
 a=(60+24*i,151-9*np.sin(i*.33),-33);leaf('Worn sedge leaf',a,(a[0]-29,a[1]-59+i%4*14,-36),8+i%3,'body',7)
ball((423,146,-17),(3.4,3,2),'neck',blackIron)
tests=suite(sum(L,[])+['neck']+[f'flower.{i}' for i in range(3)]+[f'paddle.{i}' for i in range(6)])
def inspect():return proof([('anthersCloseBeforeSweep',[f'flower.{i}' for i in range(3)],'paddle.0'),('sixPaddleSweep',[f'paddle.{i}' for i in range(6)],'flower.1'),('tortoiseStride',[ks[1] for ks in L],'body')])
