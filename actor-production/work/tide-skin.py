"""Moist articulated skin, flexible webbing and layers of shell and seaweed."""
rng=np.random.default_rng(882+sum(map(ord,slug)))
scale=leather;scale.name='Wet blue-black hide and shell'
shader=scale.node_tree.nodes.get('Principled BSDF');shader.inputs['Metallic'].default_value=.16;shader.inputs['Roughness'].default_value=.50
web=b.mat('Thin deep-sea webbing',(.031,.047,.050),.04,.62)
horn=b.mat('Salt-black horn',(.055,.061,.054),.21,.51)
kelp=b.mat('Brown kelp fibers',(.052,.051,.030),.03,.81)
coral=b.mat('Tarnished crimson coral',(.117,.044,.042),.04,.74)
shell=b.mat('Silver shell ridges',(.135,.149,.128),.25,.54)
aqua=glowmat('Pale turquoise photophores',(.038,.31,.37),1.0)
eye=b.mat('Blue-black amphibian eye',(.015,.029,.036),.24,.21)
def skeleton(p,body,neck,arms,legs,fixed=None):
    global root;root=fixed or 'hips'
    if fixed:joint(fixed,(55,413,23),(70,412,23))
    joint('hips',p,body,fixed);joint('back',body,neck,'hips')
    joint('skull',neck,np.array(neck)+[1,-26,-6],'back')
    for i,s in enumerate(['L','R']):
        par='back'
        for name,a,c in zip(['upper.','fore.','palm.'],arms[i],arms[i][1:]):
            joint(name+s,a,c,par);par=name+s
        par='hips'
        for name,a,c in zip(['thigh.','calf.','foot.'],legs[i],legs[i][1:]):
            joint(name+s,a,c,par);par=name+s
def weight(keys,t):
    if isinstance(keys,str):return keys
    f=t*len(keys)-.5;i=math.floor(f)
    if i<0 or i>=len(keys)-1:return keys[0 if i<0 else -1]
    return blend(keys[i],keys[i+1],f-i)
def organic(n,path,rs,keys,patch=None,flute=.025,N=34,steps=29):
    V=[];F=[];UV=[];weights=[];patch=patch or swatch
    def shape(t,a):
        c,u,v=frame(path,t);rx,rz=spline(rs,t);f=1+flute*(math.sin(7*a+8*t)+.5*math.sin(13*a-3*t))
        return c+f*(max(.12,rx)*math.cos(a)*u+max(.12,rz)*math.sin(a)*v)
    for i,t in enumerate(np.linspace(0,1,steps)):
        k=weight(keys,t);c=spline(path,t)
        for j,a in enumerate(np.arange(N)*math.tau/N):
            q=shape(t,a);x,y=q[:2]
            if q[2]>c[2]+.20:
                cx,cy,rx,ry=patch;x=cx+rx*math.cos(a+.4*t);y=cy+ry*math.cos(2.9*t+.31*a)
            V.append(q);UV.append((x/320,1-y/480));weights.append({k:1} if isinstance(k,str) else k)
            if i:
                off=(i-1)*N;l=(j+1)%N;F.append((off+j,off+N+j,off+N+l,off+l))
    F.extend([tuple(range(N)),tuple(reversed(range((steps-1)*N,steps*N)))])
    ob=put(n,V,F,scale,weights,UV)
    # Build consistent outward normals on the closed skin, including curved limbs.
    import bmesh
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free();ob.data.update()
    return shape
def filament(n,pts,width,k,m=kelp):
    b.tube(n,pts,[width]*len(pts),m,k,sides=6)
def fin(n,base,tip,width,depth,k,patch=None):
    p=np.array(base);q=np.array(tip);d=q-p
    tangent=unit(np.array([-d[1],d[0],0]));V=[];UV=[];F=[]
    for i,t in enumerate(np.linspace(0,1,13)):
        c=p+t*d+[0,0,-depth*math.sin(t*math.pi)];rx=width*(1-t)**.68*(.91+.09*math.cos(i*2.85))
        for j in range(5):
            f=(j-2)/2;v=c+tangent*rx*f+[0,0,depth*.66*f*f];V.append(v)
            x,y=v[:2]
            if patch:x=patch[0]+f*patch[2];y=patch[1]+(2*t-1)*patch[3]
            UV.append((x/320,1-y/480))
            if i and j:h=i*5+j;F.append((h-6,h-5,h,h-1))
    put(n,V,F,scale,k,UV)
    pts=[p+t*d+[0,0,-depth*math.sin(t*math.pi)-.35] for t in np.linspace(0,1,12)]
    tube(n+' rib',pts,[max(.10,1.05*(1-t)) for t in np.linspace(0,1,12)],horn,k,6)
def branching(p,h,s,k):
    p=np.array(p,dtype=float);q=p+[s*4,-h*.47,.9];r=p+[s*7,-h*.8,1.5];tip=p+[s*8,-h,1.8]
    tube('Branching red coral',[p,q,r,tip],[1.05,.81,.54,.13],coral,k,6)
    tube('Lateral coral branch',[q,q+[s*4,-2,0],q+[s*7,-h*.27,-1]],[.63,.42,.11],coral,k,5)
    tube('Fine coral prong',[r,r+[-s*3,-3,.5],r+[-s*3,-6,1]],[.4,.26,.08],coral,k,5)
def membrane(n,p,tips,k):
    p=np.array(p);tips=np.array(tips);vs=[];fs=[];uv=[]
    for j,q in enumerate(tips):
        d=q-p;mid=p+d*.62+[0,0,-2.5]
        tube('Webbed digit',[p,p+d*.32+[0,0,-1.4],mid,q],[2.1,1.62,1.03,.23],scale,k,7)
        if j:
            previous=tips[j-1];c=.5*(previous+q);cleft=p+.70*(c-p)+[0,-2,1.4]
            i=len(vs);vs.extend([p,previous,cleft,q,mid*.53+(p+previous*.0)*.47]);fs.extend([(i,i+1,i+2),(i,i+2,i+3)])
    if vs:
        for v in vs:uv.append((v[0]/320,1-v[1]/480))
        put(n,vs,fs,scale,k,uv)
def bodyparts(arms,legs,armR,legR):
    for i,s in enumerate(['L','R']):
        organic('Amphibious arm',arms[i],armR[i],['upper.'+s,'fore.'+s,'palm.'+s],flute=.041)
        organic('Bent tide leg',legs[i],legR[i],['thigh.'+s,'calf.'+s,'foot.'+s],flute=.035)
def orbit(c,r,k):
    c=np.array(c);ell('Moist glassy eye',c,(r,.84*r,.59*r),eye,k)
    pts=[c+[1.05*r*math.cos(a),r*.92*math.sin(a),-.15*r] for a in np.arange(40)*math.tau/40];ring('Scaled orbital rim',pts,.92,horn,k)
    ell('Reflected spray on eye',c+[-.24*r,-.26*r,-.53*r],(.16*r,.13*r,.11*r),shell,k)
def mantle(p,rx,ry,down,k,n=20):
    p=np.array(p)
    for j in range(n):
        a=j*math.tau/n;c=p+[rx*math.cos(a),3.1*math.sin(2*a),ry*math.sin(a)]
        q=c+[math.cos(a)*rng.uniform(6,20),down*rng.uniform(.52,1.13),math.sin(a)*rng.uniform(5,12)]
        fin('Shingle of dried kelp',c,q,rng.uniform(2,5.2),rng.uniform(1.4,3.4),k)
def shell_studs(p,k):
    p=np.array(p);ell('Encrusted pearl button',p,(3.7,3.4,2),shell,k)
    ell('Shadowed pearl center',p+[0,-.2,-1.8],(1.8,1.7,.7),horn,k)
