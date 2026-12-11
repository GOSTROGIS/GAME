root='case'
for material in [leather,plate]:
    shader=material.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Specular IOR Level'].default_value=.16
    shader.inputs['Metallic'].default_value=.08
wood=b.mat('Grain of the mortuary wheel',(.072,.051,.034),.06,.83)
wn=wood.node_tree.nodes.new('ShaderNodeTexImage');wn.image=bpy.data.images.load(str(b.out/'wheel-grain.jpg'));wn.image.pack();wood.node_tree.links.new(wn.outputs[0],wood.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])

joint(root,(160,186,3),(163,139,4));joint('vault',(156,142,25),(158,74,23),root)
center=np.array([178.,325.,9.]);A=np.array([77.,77.,0]);B=np.array([-39.,39.,94.]);axis=unit(np.cross(A,B));au=unit(A);bu=unit(B)
joint('camber',(159,185,4),center,root);joint('wheel',center,center+axis*32,'camber')
arms={'L':[(95,111,8),(54,180,-1),(38,252,-16),(41,301,-23)],'R':[(226,136,12),(260,200,21),(278,256,15),(285,302,6)]}
legs={'L':[(146,192,-13),(170,239,-35),(188,309,-67),(207,334,-77)],'R':[(184,191,-7),(210,234,-9),(227,296,-23),(249,324,-32)]}
for tag,arm in arms.items():
    par=root
    for n,a,c in zip(('arm','forearm','claw'),arm,arm[1:]):
        key=n+'.'+tag;joint(key,a,c,par);par=key
for tag,leg in legs.items():
    par=root
    for n,a,c in zip(('thigh','shin','shoe'),leg,leg[1:]):
        key=n+'.'+tag;joint(key,a,c,par);par=key
joint('toll',(105,288,44),(108,354,47),'camber');b.addbones(bones)
def roof(x,a):
    z=52*math.cos(a)
    return np.array([161+x,142-62*math.sin(a)+.092*x+.20*z,z])
for j in range(12):
    l=-71+142*j/12;r=l+11.65;pts=[];fs=[];U=[]
    for i,t in enumerate(np.linspace(0,math.pi,31)):
        for x in [l,r]:
            p=roof(x,t);pts.append(p)
            if p[2]>5:U.append(((160+x*.77)/320,1-(92+17*math.sin(t))/480))
            else:U.append((p[0]/320,1-p[1]/480))
        if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
    put('Curved lid board',pts,fs,leather,'vault',U)
for x in [-69,-46,-2,43,69]:
    pts=[roof(x,t)+[0,-1.1,0] for t in np.linspace(0,math.pi,51)]
    tube('Riveted band over barrel vault',pts,[2.1]*51,iron,'vault')
    for t in np.linspace(.13,3.08,11):ell('Vault rivet',roof(x,t)+[0,-1.4,0],(1.36,1.2,1.25),copper,'vault')
for x in [-71,71]:
    c=roof(x,0);pts=[roof(x,t) for t in np.linspace(0,math.pi,35)]
    put('Closed vault cheek',[np.array([161+x,141+.092*x,0]),*pts],[(0,i,i+1) for i in range(1,len(pts))],leather,'vault',[((131+.28*v[2])/320,1-(125+.32*(v[1]-105))/480) for v in [c,*pts]])
ell('Roof finial',(168,78,4),(8,5,7),plate,'vault');tube('Finial spike',[(168,79,4),(168,68,4),(169,52,4)],[6,4.4,.5],plate,'vault')
# Closed box beneath the domed lid, including an iron undercarriage.
def boxpt(x,y,z):return (161+x,y+x*.091+.20*z,z)
for z in [-50,50]:
    contour=[boxpt(x,y,z) for x,y in [(-69,141),(69,141),(64,188),(-65,188)]]
    put('Iron-bound box front',contour,[(0,1,2,3)],plate,root,[(p[0]/320,1-(p[1] if z<0 else 163+(p[1]-165)*.55)/480) for p in contour])
for sign in [-1,1]:
    pts=[boxpt(sign*(69 if y==141 else 65),y,z) for y,z in [(141,-50),(141,50),(188,46),(188,-46)]]
    put('Case side',pts,[(0,1,2,3)],leather,root,[(.44+.055*(p[2]/50),1-(158+(p[1]-167)*.55)/480) for p in pts])
for y in [141,178,187]:
    pts=[boxpt(x,y,z) for x,z in [(-68,-49),(68,-49),(68,49),(-68,49)]]
    ring('Carcass rail',pts,2.2,iron,root)
put('Case floor',[boxpt(x,187,z) for x,z in [(-64,-46),(64,-46),(64,46),(-64,46)]],[(0,1,2,3)],lining,root)
for x in [-61,-39,-6,32,59]:
    tube('Lock strap',[boxpt(x,141,-51),boxpt(x,169,-51),boxpt(x,184,-48)],[2.4,1.9,2.0],plate,root)
for tag,arm in arms.items():
    for i,n in enumerate(['arm','forearm']):
        a,c=arm[i:i+2];p,q=np.array(a),np.array(c);k=n+'.'+tag
        sh=surface('Wrapped portage limb', [p,(p+q)*.5,q],[(11-i*1.9,13-i*2),(9-i,10-i*1.4)],leather,k,(65,165,4,12),steps=20,N=28,wrinkle=.07)
        for t in np.linspace(.06,.92,8):hoop('Stapled wrapping',sh,t,1.06,iron,k)
    base=np.array(arm[2]);end=np.array(arm[3]);k='claw.'+tag;ell('Palm',base+[0,8,0],(10.1,15,7.5),leather,k)
    for j,dx in enumerate([-9.,-3.,3.7,9.2]):
        p=base+[dx,6,0];q=end+[dx*1.28,0,-2+j];tube('Hooked finger',[p,p+[dx*.23,16,-2],q+[dx*.32,-8,0],q+[3,5+3*math.sin(j),-1]],[3.4,2.8,2.1,.46],plate,k,9)
for tag,leg in legs.items():
    for i,n in enumerate(['thigh','shin','shoe']):
        p,q=np.array(leg[i]),np.array(leg[i+1]);k=n+'.'+tag
        sh=surface('Dangling boot '+k,[p,(p+q)*.5+[0,2,-1.8],q],[(11-i,11-i),(9-i if i<2 else 1.0,9-i if i<2 else 2.4)],leather,k,(181,281,3.5,13),steps=17,N=26,wrinkle=.04)
        if i<2:
            for t in [.13,.31,.55,.77,.93]:hoop('Boot binding',sh,t,1.15,iron,k)
def wp(t,r,z):return center+r*(A*np.cos(t)+B*np.sin(t))+axis*z
for n,r0,r1,th,m in [('Timbered wheel',.81,1,9.0,wood),('Iron tire',.973,1.014,9.6,wood)]:
    pts=[];fs=[];uvs=[]
    for j in range(97):
        t=math.tau*j/96
        for radius,z in [(r0,-th),(r1,-th),(r1,th),(r0,th)]:
            p=wp(t,radius,z);pts.append(p);uvs.append(((125+11*math.sin(2*t)+3*math.cos(7*t))/320,1-(282+12*math.sin(3*t)+1.8*z)/480))
        if j:
            for h in range(4):a=(j-1)*4;h1=(h+1)%4;fs.append((a+h,a+h1,a+h1+4,a+h+4))
    ob=put(n,pts,fs,m,'wheel')
    layer=ob.data.uv_layers.new(name='Following the grain')
    for lp in ob.data.loops:
        j,h=divmod(lp.vertex_index,4);layer.data[lp.index].uv=(j/96,[.02,.94,.84,.10][h])

for j in range(11):
    t=math.tau*j/11
    tube('Heavy radial spoke',[wp(t,.10,0),wp(t,.48,0),wp(t,.88,0)],[5.5,4.4,5.4],iron,'wheel',8)
    ell('Tire peg',wp(t,.93,-9.7),(1.9,1.9,1.9),copper,'wheel')
tube('Wheel nave',[center-axis*15,center+axis*14],[14.5,13.5],iron,'wheel',18)
for sign in [-1,1]:
    p=center+axis*sign*17;q=np.array([153,190,10])+axis*sign*14
    tube('Axle fork',[p,(p+q)*.5+[0,-3,2],q],[5.1,4.4,5.4],iron,'camber',8)
chains('Passenger tally chain',(105,284,44),(107,344,47),12,'toll',iron)
surface('Toll bell',[(107,341,47),(108,350,47),(110,361,47)],[(3,3),(4.5,4.5),(8,7.5)],plate,'toll',(109,351,3,5),steps=17,N=24)
