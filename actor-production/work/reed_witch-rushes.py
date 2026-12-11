root='hips';joint(root,(115,231,3),(117,214,3));joint('mantle',(118,219,3),(113,107,3),root)
joint('mask',(107,108,2),(141,44,0),'mantle')
arms=[[(91,118,2),(67,157,5),(50,196,-2),(50,258,-8)],[(128,113,5),(134,150,1),(161,166,-2),(184,167,-15)]]
legs=[[(113,226,3),(111,274,8),(112,336,0),(91,407,-8)],[(135,223,8),(182,274,16),(220,303,4),(194,355,-5),(223,420,-12)]]
limbs=[make_chain(('arm.' if i<2 else 'leg.')+str(i%2),p,'mantle' if i<2 else root) for i,p in enumerate(arms+legs)]
center=np.array([237,179,-27]);joint('charm',center,center+[0,-20,0],limbs[1][-1])
for i in range(3):joint('silence.'+str(i),center,center+[0,-25,0],'charm')
joint('reflected.mouth',center,center+[0,16,0],'charm');b.addbones(bones)
reed_coat([(108,98,4),(108,120,5),(109,162,6),(119,190,4),(122,226,2)],[9,20,16,19,22],'mantle',28)
ell('Pelvic knot',(121,223,4),(15,11,11),leather,root)
hood=[(101,106,4),(107,78,6),(122,48,7),(141,34,7),(157,39,1),(172,62,-6),(174,87,-10),(169,116,-16),(169,145,-18)]
bundled('Bent cowl and faceless reed visor',hood,[8,8,8,7,9,14,12,6,.3],'mask',26)
for j in range(40):
    s=rng.uniform(.04,.43);p=spline(hood,s);v=np.array([rng.uniform(-21,8),rng.uniform(11,47),rng.uniform(-6,11)])
    tube('Broken hood fringe',[p,p+.45*v+[0,-2,0],p+v],[1.1,.96,.13],rush,'mask',6)
for i,path in enumerate(arms+legs):
    bundled('Rushbound limb',path,([7,8,7,3.4],[8,8,6,3.2],[10,10,9,3.8],[11,10,9,6,3.4])[i],limbs[i],15)
    if i!=1:spread('Splayed finger reeds' if i==0 else 'Splayed toe reeds',path[-1],limbs[i][-1],(-.7 if i==2 else .65),32 if i in [0,2] else 36,6)
for i in range(5):
    x=70+10*i
    hanging('Drowned choir weight',(x,128+i*2,-10),(x-8,192+10*math.sin(i),-11),'mantle',2.6)
hanging('Hand weight',(44,242,-11),(34,278,-14),limbs[0][-1],4.0)
tube('Wrist to the hex frame',[(179,166,-10),(193,170,-17),(214,178,-26),(236,179,-27)],[2.7,1.8,1.8,1.1],rush,'charm')
for j,R in enumerate([64,43,22]):
    k='silence.'+str(j)
    for layer in range(4):
        pts=[]
        for a in np.arange(140)*math.tau/140:
            rad=R+1.8*math.cos(29*a+layer*math.pi*.5);pts.append(center+[rad*math.cos(a),rad*1.09*math.sin(a),1.77*math.sin(29*a+layer*math.pi*.5)])
        strand('Twisted ring of silence',pts,1.45,rush if layer%2 else split,k,True)
    for i in range(9):
        a=i*math.tau/9;u=np.array([math.cos(a),1.09*math.sin(a),0]);q=center+R*u
        strand('Tied ring binding',[q+[-1,0,1.2],q+u*1.7+[0,0,-1.7],q+[1,0,1]],.56,peat,k)
        if i%3==1:tube('Drip of pond water',[q,q+[0,4,0],q+[0,7+i,0]],[.45,.33,.1],peat,k,5)
ell('Reflected mouth in the drowned charm',center+[0,4,-1],(8,10,6),plate,'reflected.mouth',(237,183,7,7))
hanging('Central mouth suspension',center+[0,-45,0],center+[0,-6,0],'charm',1)

for j,R in enumerate([64,43,22]):
    key='silence.'+str(j)
    for i in range(12):
        a=i*math.tau/12+.07*j;axis=np.array([math.cos(a),math.sin(a),0]);tangent=np.array([-math.sin(a),math.cos(a),0])
        for offset in [-.9,0,.9]:
            q=center+[R*math.cos(a),1.09*R*math.sin(a),0]+offset*tangent
            strand('Tarred lashing round the ring',[q+2.85*math.cos(v)*axis+[0,0,2.85*math.sin(v)] for v in np.arange(14)*math.tau/14],.50,peat,key,True)
for i in range(44):
    x=rng.uniform(83,134);y=rng.uniform(101,131);z=rng.uniform(-12,8);h=rng.uniform(18,50);s=(x-109)*.65
    p=np.array([x,y,z]);tube('Frayed shoulder thatch',[p,p+[s*.3,7,0],p+[s,h*.65,2],p+[s,h,4]],[1.05,1.6,1,.12],rush if i%3 else peat,'mantle',6)