# The bird's flight feathers, head, breast and feet are composed of individual teeth.
bone('pelvis',(160,279,0),(151,246,0))
bone('breast',(148,269,-1),(141,151,-3),'pelvis')
bone('neck',(143,154,1),(142,101,3),'breast')
bone('head',(140,106,0),(122,61,-5),'neck')
bone('beak',(106,79,-12),(58,121,-11),'head')
bone('bite.upper',(127,210,-29),(129,226,-32),'breast')
bone('bite.lower',(127,239,-26),(127,227,-33),'breast')
bone('tail',(177,257,27),(246,345,39),'pelvis')
wings={'R':[(99,164,8),(67,198,15),(48,239,18),(41,311,20)],
       'L':[(193,158,-8),(224,189,-12),(247,237,-3),(289,328,9)]}
legs={'R':[(137,281,10),(134,324,14),(105,365,5),(94,407,-13)],
      'L':[(178,280,-1),(202,335,-4),(210,383,-9),(214,422,-23)]}
for kind,chains in [('wing',wings),('leg',legs)]:
    for side,path in chains.items():
        for j,(a,c) in enumerate(zip(path,path[1:])):
            bone(f'{kind}.{side}.{j}',a,c,('breast' if kind=='wing' else 'pelvis') if j==0 else f'{kind}.{side}.{j-1}')
b.addbones(bones)
rng=np.random.default_rng(145)
# Profiled understructure provides a dark field behind the gaps between roots.
sections=[(85,137,21,17),(105,141,23,19),(131,139,28,22),(157,138,39,27),(183,139,44,32),(212,142,49,34),(239,146,49,34),(263,155,44,32),(283,161,31,26),(296,167,20,17)]
for j,(y,x,r,d) in enumerate(sections):
    key='neck' if y<141 else 'breast' if y<263 else 'pelvis'
    nxt=sections[min(len(sections)-1,j+1)]
    if j<len(sections)-1:
        tooth('Packed dark tooth roots',(x,y,0),(nxt[1],nxt[0]+3,1),r*.86,d*.80,'knuckle',jointmat,key)
for y in np.arange(93,294,12):
    yy=[v[0] for v in sections]
    cx,rad,dep=[np.interp(y,yy,[v[ix] for v in sections]) for ix in [1,2,3]]
    count=round(2*math.pi*rad/12.7)
    for k in range(count):
        a=k*math.tau/count+.15*math.sin(y*.18)
        # The part of the breast reserved for the interlocking borrowed bite is open.
        if 203<y<243 and np.cos(a)>.37:continue
        x=cx+rad*math.sin(a);z=-dep*math.cos(a)
        key='neck' if y<141 else 'breast' if y<263 else 'pelvis'
        s=rng.uniform(.89,1.09);p=np.array([x,y-3,z]);length=rng.uniform(19,26)
        c=p+[2+math.sin(a)*2,length,-math.cos(a)*2.7];w0=rng.uniform(4.5,6.5)*s
        tooth('Interlocking mantle tooth',p,c,w0,w0*.82,'fang' if y>242 or y<151 else 'incisor',paint if k%4 else enamel,key,-.65)
# Both dental rows can advance into the space of a stolen bite pattern.
for k in range(11):
    t=k/10;x=92+80*t;arc=4*math.sin(t*math.pi);z=-22-13*math.sin(t*math.pi)
    tooth('Upper incisor of borrowed bite',(x,206+arc,z+1),(x+1,221+arc,z-1.5),4.45,4.2,'incisor',paint,'bite.upper')
    tooth('Lower incisor of borrowed bite',(x+2,240+arc,z+.9),(x+1.6,229+arc,z-2),4.35,4,'incisor',paint,'bite.lower')
# Build broad cranial molars around the skull without masking the curved beak.
tooth('Occipital tooth roots',(132,46,0),(140,111,3),30,21,'molar',jointmat,'head')
for j,(y,cx,rad,depth) in enumerate([(46,139,15,14),(52,136,28,18),(62,132,35,22),(74,130,37,24),(87,132,35,22),(99,137,27,20)]):
    n=max(11,round(2*math.pi*rad/11))
    for i in range(n):
        a=(i+j*.38)*math.tau/n;x=cx+rad*math.sin(a);z=-depth*math.cos(a)
        if (x-144)**2+(y-73)**2<8**2 and z<-10:continue
        p=np.array([x,y-3,z]);c=p+[-1+np.sin(a)*1.1,10+rng.uniform(-1,2),-1.7*math.cos(a)]
        tooth('Skull cap crown',p,c,4.3+rng.uniform(0,1.9),4.4,'molar' if j<3 else 'incisor',paint,'head')
# A radial occlusal surface occupies the socket where an ordinary bird has an eye.
for j in range(7):
    a=j*math.tau/7;px=144+6*math.cos(a);py=72+6*math.sin(a)
    tooth('Eye rosette cusp',(px,py,-23),(px+.7,py+3.5,-29),3.8,4.2,'molar',enamel,'head')
tooth('Central eye cusp',(144,71,-22),(144.3,73,-31),4.5,4.1,'molar',paint,'head')
beak=[(120,65,-4),(98,69,-6),(80,79,-7),(68,91,-8),(61,105,-10),(57,125,-12)]
for j,(a,c) in enumerate(zip(beak,beak[1:])):
    r=10.2-j*1.83
    for k in [-1,0,1]:
        p=np.array(a)+[0,k*3.9,k*1.4];q=np.array(c)+[-.9,k*2.5,-.8]
        tooth('Curved beak built from incisors',p,q,r*.73,r*.64,'fang' if j>=3 else 'incisor',paint,'beak')
# Layered enamel coverts step down to long, separate primary teeth.
for side,path in wings.items():
    direction=-1 if side=='R' else 1
    for j,(a,c) in enumerate(zip(path,path[1:])):
        a=np.array(a);c=np.array(c);bn=f'wing.{side}.{j}'
        rod('Interlocked wing roots',[a,(a+c)*.5,c],[6,5,3.1],root,bn)
        for k in range(6 if j<2 else 4):
            t=k/(6 if j<2 else 4)
            for row in [0,1]:
                p=a*(1-t)+c*t+[direction*(row*4.5-2),0,row*3.2]
                if j==0:vec=[direction*(9+9*t),16+t*13,3+t*4]
                elif j==1:vec=[direction*(11+8*t),24+t*20,6+t*4]
                else:vec=[direction*(4+8*t),24-t*3,3]
                if side=='R' and j>=1:vec[0]*=.59
                q=p+np.array(vec)*(1+row*.12)
                tooth('Tapered enamel flight primary',p,q,5.1 if j<2 else 3.7,3.1,'fang',paint if row==0 else enamel,bn,1.3)
    # Pointed distal spread is different on the two wings in the plate.
    for j in range(6):
        p=np.array(path[2])+[direction*(j-2)*2,0,j*.9]
        target=(np.array([29+j*6,259+j*15,19+j*1.2]) if side=='R' else np.array([300-j*3.0,354-j*8,10+j*2.4]))
        tooth('Separated trailing primary',p,target,4.4,3.4,'fang',paint,f'wing.{side}.2',2)
for side,path in legs.items():
    for j,(a,c) in enumerate(zip(path,path[1:])):
        a=np.array(a);c=np.array(c);v=c-a;bn=f'leg.{side}.{j}'
        for k in range(3):
            center=a+(k/3)*v;end=a+((k+1)/3)*v
            for offset in [-2.1,2.1]:
                tooth('Interlocking ankle tooth',center+[offset,0,0],end+[offset*1.4,.8,-.8],3.7,3.05,'knuckle',paint,bn)
    end=np.array(path[-1]);key=f'leg.{side}.2'
    for j in range(4):
        x=(j-1.5)*6.1
        # Weighted molars give each landing foot a broad, grooved cluster.
        a=end+[x,-8+abs(x)*.1,-3];c=end+[x*1.09,9-abs(x)*.10,-9+abs(x)*.22]
        tooth('Load-bearing molar',a,c,6.2,6.8,'molar',paint,key,-1.1)
        rod('Molar fissure',[c+[-2.2,-.6,-1.1],c+[-.3,0,-2.1],c+[1.9,-.5,-1.4]],[.29,.37,.22],root,key,6)
for i in range(9):
    x=159+i*3;z=19+i*2.5;p=(x,246+i*1.5,z);q=(205+i*8,328+i*3.1,z+13)
    tooth('Tail tooth',p,q,5.4,4,'fang',paint,'tail',1.7)
tests=[(n,n,'pelvis' if n!='pelvis' else 'leg.L.2',0) for n in ['breast','neck','head','beak','bite.upper','bite.lower','tail',*[f'{kind}.{s}.{j}' for kind in ['wing','leg'] for s in ['R','L'] for j in range(3)]]]
def verify():
    return {'clearSpaceBetweenMolarFeet':clear([(x,y) for x in range(118,187,7) for y in range(381,410,5)],56),'independentBreastRows':2}
