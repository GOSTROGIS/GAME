"""Fitted iron sleeves, aperture helmets, articulated tongs and plated feet for individual furnace rigs."""
rng=np.random.default_rng(419+sum(map(ord,slug)))
black=b.mat('Soot-black iron',(.028,.021,.016),.65,.62)
edge=b.mat('Heat-blued worn edges',(.095,.069,.048),.70,.49)
pin=b.mat('Rivet heads',(.114,.085,.057),.66,.52)
coal=glowmat('Coals behind the ironwork',(.59,.088,.009),1.18)
inside=glowmat('Banked embers',(.15,.025,.006),.31)
for name in ['forged-normal.jpg','furnace-glow.jpg']:
    tex=plate.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(b.out/name));tex.image.pack()
    shader=plate.node_tree.nodes.get('Principled BSDF')
    if name.startswith('forged'):
        tex.image.colorspace_settings.name='Non-Color';normal=plate.node_tree.nodes.new('ShaderNodeNormalMap')
        normal.inputs['Strength'].default_value=.72;plate.node_tree.links.new(tex.outputs[0],normal.inputs['Color']);plate.node_tree.links.new(normal.outputs[0],shader.inputs['Normal'])
    else:
        plate.node_tree.links.new(tex.outputs[0],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=.62
def link_chain(names,points,parent):
    for name,p,q in zip(names,points,points[1:]):joint(name,p,q,parent);parent=name
def ksetup(hips,thorax,head,arms,legs):
    global root;root='chassis';joint(root,hips,thorax)
    joint('furnace',thorax,head,root);joint('helmet',head,np.array(head)+[1,-21,0],'furnace')
    for i,side in enumerate(['L','R']):
        link_chain(['arm.'+side,'bracer.'+side,'hand.'+side],arms[i],'furnace')
        link_chain(['hip.'+side,'shin.'+side,'boot.'+side],legs[i],root)
def fastener(q,r,k):
    x,y,z=q;vs=[(x+r*math.cos(a),y+r*math.sin(a),z) for a in np.arange(8)*math.tau/8]+[(x,y,z-.47*r)]
    put('Hammered rivet',vs,[(j,(j+1)%8,8) for j in range(8)],pin,k)
back_metal={'chain_stoker':(194,373),'furnace_shield_guard':(61,372),'slag_foreman':(105,372),'kiln_knight_rusk':(248,397)}
def spindle(n,p,q,profile,k,patch=None,caps=True,N=30):
    p,q=np.array(p,dtype=float),np.array(q,dtype=float);axis=unit(q-p)
    u=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.91 else [0,1,0]));v=unit(np.cross(u,axis))
    if v[2]<0:u=-u;v=-v
    V=[];UV=[];F=[]
    for i,(t,rx,rz) in enumerate(profile):
        c=p+(q-p)*t
        for j,a in enumerate(np.arange(N)*math.tau/N):
            pt=c+u*rx*math.cos(a)+v*rz*math.sin(a);V.append(pt);x,y=pt[:2]
            if math.sin(a)>.09 or patch and patch[-1]=='all':
                cx,cy,wx,hy=patch[:4] if patch else (*(.5*(p+q))[:2],max(1,rx*.45),max(1,abs(q[1]-p[1])*.31))
                x=cx+wx*math.cos(a);y=cy+(2*t-1)*hy
            if slug=='furnace_shield_guard' and k.endswith('.R') and x>178:
                x=246-x
            if not patch and math.sin(a)>.26:
                bx,by=back_metal[slug]
                x=bx+3.8*math.cos(2*a);y=by+7*(2*t-1)
            UV.append((x/320,1-y/480))
            if i:
                s=(i-1)*N;h=(j+1)%N;F.append((s+j,s+N+j,s+N+h,s+h))
    if caps:
        F.extend([tuple(range(N)),tuple(reversed(range((len(profile)-1)*N,len(profile)*N)))])
    return put(n,V,F,plate,k,UV)
def band(n,p,q,r1,r2,k):
    tube(n,[p,q],[r1,r2],edge,k,18)
def socket(p,r,k):
    ell('Joint socket',p,(r,.78*r,r*.82),black,k)
def sleeve(n,p,q,r,e,k):
    p,q=np.array(p),np.array(q);v=q-p
    spindle(n,p,q,[(0,.85*r,.77*r),(.055,r,.85*r),(.14,.98*r,.88*r),(.76,.94*e,.82*e),(.89,e,.86*e),(.96,1.07*e,.91*e),(1,e,.84*e)],k)
    for t,rad in [(.12,r),(.9,e)]:
        c=p+t*v;u=unit(v)
        for a in [-1,0,1]:fastener(c+[a*.56*rad,0,-rad*(.84-.17*abs(a))],.64+.035*rad,k)
def grub(n,points,radii,material,k):
    return tube(n,points,radii,material,k,8)
def link_ring(n,p,axis,trans,rx,ry,tube_radius,key,material):
    pts=[p+rx*math.cos(a)*trans+ry*math.sin(a)*axis for a in np.arange(18)*math.tau/18]
    return b.tube(n,pts,[tube_radius]*18,material,key,True,7)
def boots(path,side,width):
    h,s,a,toe=map(np.array,path);hip,shin,foot=['hip.'+side,'shin.'+side,'boot.'+side]
    socket(h,width*.54,hip);socket(s,width*.53,shin)
    sleeve('Rolled thigh plate',h+.05*(s-h),s,width*.63,width*.55,hip)
    sleeve('Riveted greave',s,a,width*.67,width*.72,shin)
    socket(a,width*.60,foot)
    # Upright toe faces and a broad, rounded heel distinguish the boots from pipes.
    # Both halves meet the shank above the split; their sole surfaces sit at one ground height.
    for sign in [-1,1]:
        V=[];UV=[];F=[]
        contour=[(-.82,-1),(.70,-1),(1,-.76),(1,.55),(.64,1),(-.68,1),(-1,.63),(-1,-.78)]
        for j,(t,sx,sz) in enumerate([(0,.96,1),(.16,1.01,1),(.43,1,1),(.80,.88,.87),(1,.53,.53)]):
            cen=toe*(1-t)+a*t
            for n,(xx,zz) in enumerate(contour):
                x=cen[0]+sign*width*(.46-.16*t)+xx*width*.45*sx
                z=cen[2]+zz*width*(.65+.10*t)*sz
                y=toe[1]+3.2+t*(a[1]-toe[1]-7) + max(0,-zz)*2*(1-t)
                V.append((x,y,z));UV.append(((x if zz<.4 else toe[0]+xx*width*.35)/320,1-y/480))
                if j:
                    off=(j-1)*8;h=(n+1)%8;F.append((off+n,off+h,off+8+h,off+8+n))
        F.extend([tuple(range(7,-1,-1)),tuple(range(32,40))]);ob=put('Divided sabaton toe',V,F,plate,foot,UV)
        for face in ob.data.polygons:face.use_smooth=False
    socktop=a+[0,-width*.37,1];sockbottom=a+[0,width*.38,0]
    spindle('Armored heel cup',socktop,sockbottom,[(0,width*.65,width*.52),(.73,width*.86,width*.68),(1,width*.82,width*.66)],foot,N=20)
def hands(path,side,width,fork=False):
    shoulder,elbow,wrist,grip=map(np.array,path);arm,fore,hand=['arm.'+side,'bracer.'+side,'hand.'+side]
    socket(shoulder,width*.93,arm);sleeve('Upper arm',shoulder,elbow,width,width*.73,arm);socket(elbow,.79*width,fore)
    sleeve('Flared iron bracer',elbow,wrist,width*.78,width*1.03,fore)
    sleeve('Wrist articulation',wrist,grip,width*.65,width*.48,hand)
    if fork:return
    for j in range(3):
        delta=(j-1)*width*.35;p=grip+[delta,-1,-width*.2];v=np.array([delta*.28,width*.9,-width*.33])
        grub('Bent gauntlet finger',[p,p+v*.6,p+v,p+v+[0,2,3]],[width*.18,width*.17,width*.14,width*.10],edge,hand)
def front_kiln(n,p,q,width,k,slot=.40):
    p,q=np.array(p),np.array(q);d=q-p;A=p+.32*d;B=p+(.32+slot)*d
    spindle(n+' cap',p,A,[(0,.82*width,.68*width),(.15,width,.76*width),(.94,width*1.02,.81*width),(1,width,.80*width)],k)
    spindle(n+' lower lip',B,q,[(0,width,.80*width),(.1,width*1.07,.83*width),(.88,width,.78*width),(1,.86*width,.68*width)],k)
    spindle(n+' firebox',A,B,[(0,width*.82,width*.59),(1,width*.82,width*.59)],k)
    for a in np.arange(16)*math.tau/16:
        offset=np.array([math.cos(a)*width,0,math.sin(a)*width*.81])
        c=A+offset;e=B+offset
        tube(n+' cast grate',[c,e],[1.25,1.45],edge,k,7)
        if math.sin(a)<-.4:
            glow=(c+e)*.5+[0,0,1.2];grub('Thin exposed ember',[glow+[-.85,-2.4,0],glow+[1.1,2.3,0]],[.68,.44],coal,k)
def furnacebody(p,q,rows,k):
    spindle('Riveted furnace casing',p,q,rows,k)
    ax=np.array(q)-np.array(p)
    for t,rx,rz in rows[1:-1:2]:
        center=np.array(p)+t*ax
        for a in np.linspace(-math.pi+.18,-.18,8):
            fastener(center+[rx*math.cos(a),0,rz*math.sin(a)],.91,k)
def claw(p,end,key,span):
    p=np.array(p);end=np.array(end);half=(p+end)*.5
    for sign in [-1,1]:
        arm=[p+[sign*span*.31,0,0],half+[sign*span*.72,-3,-1],end+[sign*span*.34,-3,-1],end+[sign*span*.12,0,-1]]
        grub('Foundry tongs',arm,[3.8,2.9,1.75,.37],edge,key)
