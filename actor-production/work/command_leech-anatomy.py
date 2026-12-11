exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March workshop','exec'))
bone('shell',(211,279,0),(214,177,0));bone('leech',(209,298,0),(188,358,-44),'shell');bone('mouth',(188,350,-40),(178,370,-62),'leech');bone('thread',(190,362,-61),(150,388,-79),'mouth')
legs=[[(115,296,-16),(70,301,-29),(45,353,-47),(20,393,-63)],[(131,307,-57),(95,332,-81),(67,390,-94),(44,456,-108)],[(201,322,-78),(197,347,-95),(191,420,-109),(180,495,-122)],[(249,317,-43),(271,351,-58),(294,419,-75),(314,481,-86)],[(292,306,-10),(330,325,-24),(356,386,-43),(375,449,-53)],[(308,295,28),(365,297,24),(394,357,14),(416,404,4)]]
L=[makechain(f'leg.{i}',p,'shell') for i,p in enumerate(legs)];setup()
def select(x,y,z):
 r=np.full(len(x),'',dtype='U10');low=300+35*np.sin((x-98)/226*np.pi);r[(y<low)&(x>98)&(x<323)&(z<16)]='shell';return r
saved=salvage((21,150,417,496),select)
# Preserve the original front plating. Fabricate the reverse dome to replace the streaked reconstruction.
def dome(a,t):
 r=np.sin(t*np.pi/2);return np.array((213+111*r*np.cos(a),153+166*(1-np.cos(t*np.pi/2)),6+96*r*np.sin(a)))
for h in range(14):
 aa=h*np.pi/14;bb=(h+1)*np.pi/14;vv=[dome(a,t) for t in np.linspace(.025,1,18) for a in np.linspace(aa,bb,6)]
 section_geom(vv,[(i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j) for i in range(17) for j in range(5)],'shell',paint if h%4 else iron)
 pp=[dome(aa,t) for t in np.linspace(.04,1,15)];fib('Dome plate seam',pp,[1.35]*15,'shell',edge,7,2)
 for t in (.53,.74,.95):ball(dome(aa,t),(1.8,1.8,1.8),'shell',edge)
for t in (.52,.76,.97):
 pp=[dome(a,t) for a in np.linspace(0,np.pi,40)];fib('Armored horizontal band',pp,[2]*40,'shell',iron,7,2)
for j in range(9):
 a=(j+1)*np.pi/10;q=dome(a,.66);t=dome(a,.87);p=dome(a,.99);ribbon([q,t+np.array([0,0,1.4]),p+[0,6+j%3*3,1.7]],12+j%3*2,'shell',paper);ball(q+[0,0,2],(3.5,3,2.4),'shell',wax)
for i,p in enumerate(legs):
 armored(p[:3],L[i][:2],[8,7]);a,b=np.array(p[-2]),np.array(p[-1]);fib('Pointed tarsus',[a,a*.57+b*.43,b],[7,4.6,.2],L[i][-1],paint,12,5,.88);ball(a,(8.2,8.8,7),L[i][-1])
# Mouth is a separate wax-red segmented body beneath the pictured dome.
p=[(212,304,-8),(213,316,-19),(208,331,-34),(198,343,-44),(191,349,-53)];fib('Wax-red leech',p,[15,18,17,14,12],'leech',wax,20,5)
q=np.array((190,352,-55));u=norm((1,.1,0));v=norm((0,.55,-.83));ring('Sealed feeding helmet rim',q,u,v,13,10,3.6,'mouth',iron);ring('Red feeding lip',q+[0,2,-2],u,v,8,7,1.9,'mouth',wax)
for j in range(9):
 a=j*math.tau/9;d=u*np.cos(a)+v*np.sin(a);fib('Sucker tooth',[q+7*d,q+4*d+[0,2,-2]],[1.1,.12],'mouth',shell,6,2)
fib('Slack command thread',[q+[0,3,-4],(174,366,-65),(155,382,-73),(145,395,-86),(130,399,-98)],[1.05,1,.80,.62,.16],'thread',wax,7,6)
finish_meshes();tests=[(n,n,'shell') for bs in L for n in bs]+[(n,n,'shell') for n in ['leech','mouth','thread']]
def inspect():return evidence(dict(originalShellFaces=saved,independentSpring=assay([bs[1] for bs in L],'shell'),feedingMouthAndThread=assay(['mouth','thread'],'shell')))


