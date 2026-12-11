patch=(149,213,8,16);joint(root,(157,335,3),(158,311,3))
for i,(x,y,z) in enumerate([(168,53,0),(161,147,1),(161,242,-1),(159,372,3)]):
    joint('parallel.'+str(i),(x,y,z),(x+32,y,z),root)
for i,s in enumerate('LR'):
    a=[(133,373,2),(194,372,4)][i];q=[(134,445,-8),(199,436,3)][i];joint('boot.'+s,a,q,'parallel.3')
joint('hand.mirror',(181,240,-9),(186,192,-12),'parallel.2');b.addbones(bones)
hood((168,51,0),17,39,'parallel.0')
outer('Upper latitude mantle',[(164,98,1,15,13),(161,109,1,34,21),(158,124,1,44,23),(157,146,1,51,26)],'parallel.1',fold=2.2)
outer('Displaced middle torso',[(158,167,3,42,24),(158,185,3,39,22),(157,216,3,41,25),(158,238,3,42,24)],'parallel.2',fold=2)
for i,s in enumerate('LR'):
    p=np.array((120+77*i,172,1));e=np.array((120+71*i,204,-8));q=np.array((164+16*i,232,-16))
    surface('Sleeve in the third latitude',[p,e,q],[(9,8),(11,9),(7,6)],leather,'parallel.2',patch,wrinkle=.02)
    ell('Hand on the mirror',q,(7,7,5),leather,'parallel.2',patch)
lens('Portable meridian glass',(186,220,-17),11,30,4,'hand.mirror')
outer('Vacant skirt below the meridian',[(160,277,3,33,19),(160,296,4,38,21),(161,327,4,45,25),(160,351,5,48,27)],root,fold=2.8,wear=3)
for i,s in enumerate('LR'):
    x=136+i*59
    surface('Detached salt boot',[(x,373,2),(x,388,1),(x-2,413,-2),(x+2,446-i*6,-7)],[(13,11),(11,10),(9,9),(11,12)],leather,'boot.'+s,patch,wrinkle=.03)
    ell('Pointed toe',(x+3,448-i*5,-12),(12,8,14),leather,'boot.'+s,patch)
for i,(left,right,y,z) in enumerate([(73,238,53,5),(45,269,147,6),(55,260,242,6),(57,260,372,6)]):
    k='parallel.'+str(i);endpts=np.array([(left,y,z),(right,y+1,z)]);tube('Straight latitude ruled through space',endpts,[1.6,1.4],plate,k,10)
    for j,p in enumerate(endpts):
        ell('Surveyor point',p,(4.6,2.7,2.5),plate,k,patch)
