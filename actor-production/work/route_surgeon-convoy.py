root='waist'
joint(root,(165,197,3),(163,166,4));joint('thorax',(162,173,4),(171,89,5),root);joint('cowl',(166,97,4),(164,33,4),'thorax')
arms={'L':[(144,102,7),(132,164,11),(104,221,-7)],'R':[(193,103,-2),(223,163,-9),(241,233,-19)]}
legs={'L':[(151,196,2),(143,293,-6),(134,377,-11),(112,452,-17)],'R':[(176,196,12),(194,294,21),(200,383,26),(186,464,15)]}
for tag,path in arms.items():
    joint('upper.'+tag,path[0],path[1],'thorax');joint('fore.'+tag,path[1],path[2],'upper.'+tag);p=np.array(path[-1])
    joint('hand.'+tag,p,p+([0,19,-2] if tag=='L' else [2,58,-4]),'fore.'+tag)
for tag,path in legs.items():
    par=root
    for n,a,c in zip(('thigh','shin','toe'),path,path[1:]):
        key=n+'.'+tag;joint(key,a,c,par);par=key
joint('mantle.L',(147,169,7),(130,273,6),root);joint('mantle.R',(186,170,13),(211,269,16),root)
joint('lantern',(139,57,-2),(133,134,-12),'cowl')
pin=(81,269,-19);joint('shears',pin,(91,246,-17),'hand.L');joint('blade.A',pin,(46,326,-22),'shears');joint('blade.B',pin,(52,332,-16),'shears')
for side,p,q in [('L',(159,168,-19),(40,160,-23)),('R',(164,168,-18),(297,207,7))]:
    joint('route.'+side,p,q,root);joint('stake.'+side,q,np.array(q)+[0,14,0],root)
b.addbones(bones)
shader=leather.node_tree.nodes.get('Principled BSDF');shader.inputs['Metallic'].default_value=.02;shader.inputs['Specular IOR Level'].default_value=.15
paperpatch=(170,132,9,23)
seam=b.mat('Black waxed atlas stitching',(.052,.035,.021),.02,.83)
red=b.mat('Surveyor crimson',(.27,.039,.032),.12,.60)
def stitching(n,sh,angle,k,l=23):
    for i in range(l):
        t=i/(l+.5);u=(i+.56)/(l+.5)
        p=sh(t,angle-.025);q=sh(u,angle+.026)
        tube(n,[p,(p+q)/2+[0,0,-.4],q],[.53,.49,.48],seam,k,6)
def jointroutes(tag,center,k,rad,n):
    c=np.array(center)
    for i in range(n):
        a=math.tau*i/n+.38;direction=np.array([math.cos(a),.19*math.sin(i*1.7)-.18,math.sin(a)])
        p=c+direction*rad;q=c+direction*(rad+10+4*np.sin(i*2.8));tip=q+direction*(4+5*np.cos(i*.88))-[0,1.7,0]
        tube('Stitched detour branch '+tag,[p,(p+q)*.5+[0,1.4,0],q,tip],[1.08,.82,.60,.19],seam,k,7)
        for h in [-1,1]:
            base=.45*p+.55*q;dst=base+(tip-p)*.33+[h*2,-3+h,1.4];tube('Forked detour',[base,dst],[.60,.16],seam,k,6)
torso=surface('Composite parchment torso',[(163,205,7),(163,187,6),(168,158,5),(171,123,4),(174,102,4),(169,85,5)],[(21,17),(26,22),(28,23),(29,23),(28,21),(17,14)],leather,lambda t,a:blend(root,'thorax',(t-.16)/.23),paperpatch,wrinkle=.04)
for a in [3.85,4.57,5.32]:
    for i in range(17):
        t=.30+i*.037;t1=t+.018
        tube('Herringbone chest seam',[torso(t,a-.04),torso(t1,a+.04)],[.54,.47],seam,'thorax',6)
# Separate map flaps and a hanging survey pouch.
for tag,rows in [('L',[(147,175,4,14),(142,201,4,17),(136,236,2,12),(127,272,1,5)]),
                 ('R',[(185,172,7,16),(192,200,8,20),(200,235,10,20),(209,275,10,8)])]:
    verts=[];fs=[];uv=[]
    for j in range(28):
        t=j/27;x,y,z,ww=spline(rows,t)
        for i in range(11):
            u=i/10;v=(x+(u-.5)*ww,y+6*(u-.5)*t,z-9*math.sin(u*math.pi)+2*np.sin(9*u))
            verts.append(v);uv.append((v[0]/320,1-v[1]/480))
    for j in range(27):
        for i in range(10):
            a=j*11+i;fs.append((a,a+11,a+12,a+1))
    put('Cut map tail',verts,fs,leather,'mantle.'+tag,uv)
panel('Surveyor instrument pouch',[(142,198),(158,203),(155,235),(133,237),(135,214)],-23,-13,plate,root)
tube('Pouch buckle',[(139,206,-24),(148,209,-24),(145,222,-24)],[1.4,1.25,1.15],iron,root)
hood=surface('Bent empty map hood',[(171,105,8),(165,86,7),(158,60,8),(156,47,5),(147,43,1),(136,55,-10)],[(17,16),(20,19),(23,21),(22,22),(17,17),(13,15)],leather,'cowl',(160,58,9,15),wrinkle=.069)
hoop('Cowl lip',hood,.99,1.4,seam,'cowl')
stitching('Hood seam',hood,4.63,'cowl',20)
for tag,parts in arms.items():
    for i,(p,q) in enumerate(zip(parts,parts[1:])):
        key=('upper.' if i==0 else 'fore.')+tag;r0=(10.7 if i==0 else 8.5);r1=(8.4 if i==0 else 6.0)
        sh=surface('Rolled map arm '+key,[p,(np.array(p)+np.array(q))*.5,q],[(r0,r0),(r0*.95,r0*.92),(r1,r1)],leather,key,paperpatch,wrinkle=.035,steps=21,N=32)
        stitching('Map seam on arm',sh,4.35,key,14);jointroutes(tag,p,key,r0-1,7 if i==0 else 9)
    c=np.array(parts[-1]);k='hand.'+tag
    ell('Folded paper palm',c+[0,13,-1],(8.0,18,5.3),leather,k,paperpatch);jointroutes(tag,c,k,6,7)
    for j in range(4):
        dx=(j-1.5)*3.5;p=c+[dx,18,-2]
        end=p+([dx*.8-1,33+7*math.sin(j),-3] if tag=='R' else [-6+dx*.3,10+2*math.sin(j),-3])
        tube('Tapered parchment finger',[p,(p+end)*.5+[2,1,-1],end],[2.1,1.55,.27],leather,k)
for tag,path in legs.items():
    for i,(p,q) in enumerate(zip(path,path[1:])):
        key=['thigh','shin','toe'][i]+'.'+tag;rx=[13.5,10.8,6.7][i];end=[9.1,6.9,.5][i]
        p=np.array(p);q=np.array(q)
        sh=surface('Wound atlas limb '+key,[p,(p+q)*.5+[1,0,-1.5],q],[(rx,rx*.87),(.48*(rx+end),.5*(rx+end)),(end,max(.85,end*.91))],leather,key,paperpatch,steps=29,N=34,wrinkle=.08)
        stitching('Map seam on leg',sh,4.39,key,17)
        if i>0:jointroutes(tag,p,key,rx-1,11)
for i in range(4):
    c=(159,29,10) if i<2 else (178,75,12)
    jointroutes('hood',np.array(c)+[i*3,0,i*2],'cowl',13,3)
# A free-hanging survey lantern below the swept cowl.
chains('Cowl lantern chain',(136,55,-8),(132,86,-11),6,'lantern',iron)
for y,r0 in [(88,6),(95,8),(111,6),(119,4.8)]:
    pts=[(132+r0*math.cos(a),y,-11+r0*.82*math.sin(a)) for a in np.arange(24)*math.tau/24]
    ring('Pierced survey lantern ring',pts,.93,copper,'lantern')
for j in range(5):
    a=math.tau*j/5
    tube('Lantern upright',[(132+r0*math.cos(a),y,-11+r0*.82*math.sin(a)) for y,r0 in [(89,6),(97,7.3),(116,5),(136,2.3)]],[.91,.82,.67,.22],iron,'lantern')
ell('Scissor pivot',pin,(4.1,4.1,3.0),plate,'shears')
for tag,ctr,tip,z in [('A',(99,229),(29,334),-23),('B',(109,244),(44,347),-19)]:
    k='blade.'+tag
    rim=[(ctr[0]+6.2*math.cos(a),ctr[1]+8*math.sin(a),z) for a in np.arange(32)*math.tau/32]
    ring('Open shears finger ring',rim,2.0,iron,k)
    x,y=ctr;tx,ty=tip;cx,cy=pin[:2]
    panel('Forged scissor blade '+tag,[(x-2,y+6),(x+1,y+8),(cx+2,cy+1),(cx-7,cy+21),(tx,ty),(cx-12,cy+14),(cx-2,cy-1)],z,z+1.8,plate,k)
    tube('Bright cutting edge',[(tx,ty,z-.3),(cx-8,cy+15,z-.3),(cx+1,cy,z-.3)],[.27,.57,.66],iron,k)
for tag,pts in [('L',[(159,169,-25),(138,184,-28),(108,198,-27),(82,191,-28),(62,171,-27),(40,160,-23)]),('R',[(159,169,-25),(189,174,-26),(211,185,-20),(236,191,-18),(262,195,-10),(278,212,0),(296,207,7)])]:
    q=[spline(pts,t) for t in np.linspace(0,1,50)];tube('Crimson route cord',q,[.76]*len(q),red,'route.'+tag,8)
    x,y,z=pts[-1];k='stake.'+tag
    panel('Etched landmark tag',[(x-4.9,y-9),(x+4.8,y-8),(x+4.3,y+14),(x-4.1,y+13)],z-1,z+1.5,plate,k)
    for dx in [-5,5]:tube('Survey tag upright',[(x+dx,y-10,z),(x+dx,y+16,z)],[.62,.54],copper,k)
    tube('Map tack',[(x,y-7,z),(x,y-13,z)],[1.4,.9],copper,k)
# Beveled steel edges widen through the belly before tapering to two cutting points.
steel=b.mat('Mottled shear steel',(.174,.152,.121),.58,.57)
lightsteel=b.mat('Honed cutting rim',(.32,.294,.254),.64,.45)
for tag,tip,belly,z in [('A',(29,334),(55,294),-24.1),('B',(44,347),(65,305),-20.1)]:
    p=np.array(pin[:2]);q=np.array(tip);v2=q-p;n2=np.array([-v2[1],v2[0]])/np.linalg.norm(v2)
    left=np.array(belly)+n2*3.8;right=np.array(belly)-n2*3.8
    pts=[(*p,z),(*left,z),(*q,z),(*right,z),(*(np.array(belly)-1.3*n2),z-1.2)]
    put('Beveled shear face',pts,[(0,1,4),(1,2,4),(4,2,3),(0,4,3)],steel,'blade.'+tag)
    put('Honed shear facet',[(*q,z),(*right,z),(*(np.array(belly)-n2*2.1),z-.7)],[(0,1,2)],lightsteel,'blade.'+tag)
