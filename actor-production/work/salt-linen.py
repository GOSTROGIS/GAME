"""Folded and lined linen, old mirrors and salt-encrusted hardware in art coordinates."""
rng=np.random.default_rng(802+sum(map(ord,slug)));root='pelvis'
glass=mapped('Dark, imperfect mirror silver',.26,.50);gold=b.mat('Salt-worn bronze',(.215,.149,.071),.57,.50)
salt=b.mat('Chalk and salt along the stitching',(.35,.31,.245),.05,.78)
tarnish=b.mat('Dark glass backing',(.028,.035,.042),.34,.34)
fabric=b.mat('Woven gray linen on the reverse',(.13,.115,.095),.02,.85)
for file,sock in [('salt-linen-weave.png','Base Color'),('salt-linen-normal.png','Normal')]:
    img=bpy.data.images.load(str(w/file));tex=fabric.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img
    sh=fabric.node_tree.nodes.get('Principled BSDF')
    if sock=='Normal':
        img.colorspace_settings.name='Non-Color';bn=fabric.node_tree.nodes.new('ShaderNodeNormalMap');bn.inputs['Strength'].default_value=.42
        fabric.node_tree.links.new(tex.outputs[0],bn.inputs[1]);fabric.node_tree.links.new(bn.outputs[0],sh.inputs[sock])
    else:fabric.node_tree.links.new(tex.outputs[0],sh.inputs[sock])
    img.pack()
def seam(n,pts,rad,k,m=thread):
    tube(n,pts,[rad]*len(pts),m,k,7)
def rim(c,rx,ry,dep,k,m=gold,rad=1.15):
    x,y,z=c
    pts=[(x+rx*math.cos(a),y+ry*math.sin(a),z+dep*math.cos(2*a)) for a in np.arange(56)*math.tau/56]
    ring('Hammered bezel',pts,rad,m,k)
def lens(n,c,rx,ry,rz,k):
    c=np.array(c);ell(n+' backing',c+[0,0,1.2],(rx*1.02,ry*1.02,rz),tarnish,k)
    o=ell(n,c,(rx,ry,rz),plate,k);o.data.materials[0]=glass
    rim(c,rx,ry,.4,k,gold,max(.7,min(rx,ry)*.07))
def outer(n,rows,k,sector=(-math.pi,math.pi),fold=2.0,wear=2.5,sw=None):
    # Definition rows are [center x, y, depth, horizontal radius, thickness].
    rows=np.asarray(rows);K=6*(len(rows)-1);N=max(15,int((sector[1]-sector[0])*10))
    V=[];UV=[];F=[];weights=[]
    for i in range(K+1):
        t=i/K;cx,y,z,rx,rz=interp(rows,t)
        for j,a in enumerate(np.linspace(sector[0],sector[1],N+1)):
            wr=fold*(.69*math.sin(a*13+t*2)+.32*math.cos(a*21-t*6)+.17*math.sin(t*16+a*4))
            q=np.array((cx+(rx+wr)*math.sin(a),y+wear*t**5*(.34*math.sin(a*11)+.50*math.cos(a*19+t)),z-(rz+wr)*math.cos(a)))
            V.append(q);x,yy=q[:2]
            if math.cos(a)<-.08:
                sx,sy,swx,swy=sw or patch;x=sx+swx*math.sin(a+.3*t);yy=sy+swy*(2*t-1)
            UV.append((x/320,1-yy/480));weights.append(k(t,a) if callable(k) else k)
            if i and j:
                h=i*(N+1)+j;F.append((h-N-2,h-1,h,h-N-1))
    wg=[{a:1} if isinstance(a,str) else a for a in weights]
    front=[];back=[]
    for face in F:
        j=face[0]%(N+1);angle=sector[0]+(sector[1]-sector[0])*(j+.5)/N
        (front if math.cos(angle)>.12 else back).append(face)
    if front:put(n,V,front,leather,wg,UV)
    if back:
        ob=put(n+' woven reverse',V,back,fabric,wg);layer=ob.data.uv_layers.new()
        for lp in ob.data.loops:
            j=lp.vertex_index%(N+1);layer.data[lp.index].uv=(j/N*4,V[lp.vertex_index][1]/46)
    # Close the top seam on full rings, including hood crowns.
    if abs(sector[1]-sector[0]-math.tau)<.001:
        top=V[:N];put(n+' stitched crown',top,[tuple(range(N))],lining,wg[:N])
    last=np.array(V[-N-1:]);inner=last.copy();inner[:,1]-=1.4;inner[:,2]+=.65
    put(n+' turned hem',list(last)+list(inner),[(j,j+1,j+N+2,j+N+1) for j in range(N)],lining,wg[-N-1:]*2)
def pennon(n,path,widths,k,fold=2,fray=0):
    # A folded strip with independently defined center line and cut fringe.
    V=[];F=[];UV=[];weights=[];N=13;K=27
    for i,t in enumerate(np.linspace(0,1,K)):
        c=spline(path,t);d=spline(path,min(t+.01,1))-spline(path,max(0,t-.01));u=unit(np.array((d[1],-d[0],0)));wd=max(.2,float(np.interp(t,np.linspace(0,1,len(widths)),widths)))
        for j,h in enumerate(np.linspace(-1,1,N)):
            q=c+u*(wd*h*(1+.036*math.sin(14*t+j*.3)))+[0,fray*t**5*.3*math.cos(j*4),fold*(.62*math.cos(h*8+2*t)+.33*math.sin(h*13-t*4))+.28*wd*h*h]
            V.append(q);UV.append((q[0]/320,1-q[1]/480));key=k(t) if callable(k) else k;weights.append({key:1} if isinstance(key,str) else key)
            if i and j:v=i*N+j;F.append((v-N-1,v-1,v,v-N))
    put(n,V,F,leather,weights,UV)
    reverse=[np.array(q)+[0,0,.48] for q in V]
    ob=put(n+' reverse weave',reverse,[f[::-1] for f in F],fabric,weights)
    layer=ob.data.uv_layers.new()
    for lp in ob.data.loops:
        h=lp.vertex_index;layer.data[lp.index].uv=((h%N)/N*.8,(h//N)/K*2.1)
def body(p,neck,head,arms,legs):
    joint(root,p,neck);joint('chest',np.array(p)+[0,-12,0],neck,root);joint('skull',neck,head,'chest')
    for i,s in enumerate('LR'):
        for names,points,parent in [(['arm.','sleeve.'],arms[i],'chest'),(['thigh.','boot.'],legs[i],root)]:
            for nm,a,c in zip(names,points,points[1:]):joint(nm+s,a,c,parent);parent=nm+s
def limbs(arms,legs,ar=(10,8,5),lr=(12,9,7)):
    for i,s in enumerate('LR'):
        for names,points,rs in [(['arm.','sleeve.'],arms[i],ar),(['thigh.','boot.'],legs[i],lr)]:
            for j,(nm,a,c) in enumerate(zip(names,points,points[1:])):
                a=np.array(a);c=np.array(c);surface('Wrapped articulated limb',[a,(a+c)/2,c],[(rs[j],.9*rs[j]),(rs[j]*.96,rs[j]),(rs[j+1],rs[j+1])],leather,nm+s,patch,wrinkle=.036,steps=12,N=18)
        c=np.array(legs[i][-1]);ell('Laced boot',c+[(-1 if i==0 else 1)*3,-2,-4],(lr[-1]*1.13,lr[-1],lr[-1]*1.8),leather,'boot.'+s,patch)
        c=np.array(arms[i][-1]);ell('Gloved wrist',c,(ar[-1],ar[-1]*1.3,ar[-1]*.8),leather,'sleeve.'+s,patch)
        for j in range(4):
            sgn=-1 if arms[i][-1][1]<arms[i][-2][1] else 1;q=c+[(j-1.5)*ar[-1]*.46,2*sgn,-1]
            tube('Narrow finger',[q,q+[(j-1.5)*.35,sgn*ar[-1],-.8],q+[(j-1.5)*.74,sgn*ar[-1]*1.85,-1.4]],[ar[-1]*.23,ar[-1]*.20,.32],leather,'sleeve.'+s,7)
def collar(cx,y,rz,k,rx,layer=4):
    for i in range(layer):
        pts=[(cx+(rx+i*1.4)*math.sin(a),y+i*2.1+4*math.cos(a),(rz+i*.8)*math.cos(a)) for a in np.arange(60)*math.tau/60]
        ring('Folded salt linen collar',pts,1.4,leather,k)
def hood(c,rx,ry,k='skull',mirror=True):
    x,y,z=c
    outer('Lined hood',[(x,y-ry,z,rx*.20,rx*.26),(x,y-.70*ry,z,rx*.78,rx*.62),(x,y,z,rx,rx*.70),(x,y+.80*ry,z+1,rx*.85,rx*.67),(x,y+ry,z,rx*.62,rx*.52)],k,fold=1.2,wear=2)
    if mirror:lens('Face mirror',(x,y,z-rx*.60),rx*.64,ry*.72,rx*.25,k)
def rear_mantle(cx,top,bottom,shoulder,hem,depth,key,style):
    # The rear is an authored costume view: a scalloped shoulder yoke above
    # overlapping gores, warp threads and a salt-stitched border on each gore.
    for layer,(start,end,r0,r1,n) in enumerate([(top,top+(bottom-top)*.30,shoulder*.66,shoulder*1.25,9),(top+16,bottom,shoulder*.74,hem,13)]):
        for g in range(n):
            a0=.19+(math.pi-.38)*(g+.5)/n;spread=(math.pi-.38)/n*.68
            if style=='ribbed' and layer and abs(math.cos(a0))<.55:continue
            if style=='oracle' and layer and abs(math.cos(a0))<.24:continue
            K=23;N=7;V=[];F=[];UV=[];edges=[]
            for i,t in enumerate(np.linspace(0,1,K)):
                growth=t**.77;radius=(1-growth)*r0+growth*r1
                yw=t*(end-start);tip=(10+6*math.sin(g*2.1+layer))*t**5
                for j,h in enumerate(np.linspace(-1,1,N)):
                    ang=a0+h*spread*(1-.73*t**3)+.015*math.sin(t*5+g)
                    ridge=1.8*math.cos(h*4.5)+.8*math.sin(t*11+g*.7)
                    q=(cx+radius*math.cos(ang)+math.sin(t*3+g)*3*t,start+yw+tip*(1-abs(h)),depth+(13+growth*(15 if layer else 5))*math.sin(ang)+ridge+4*(1-layer))
                    V.append(q);UV.append((g*.54+j/N*.58,(start+yw)/51))
                    if i and j:v=i*N+j;F.append((v-N-1,v-1,v,v-N))
                if i%2==0:edges.append(np.array(V[-2])+[0,0,.42])
            ob=put('Separate woven back gore',V,F,fabric,key);uv=ob.data.uv_layers.new()
            for lp in ob.data.loops:uv.data[lp.index].uv=UV[lp.vertex_index]
            for i in range(1,len(edges)-1,2):
                seam('Run of hand stitching',[edges[i],edges[i]*.45+edges[i+1]*.55],.30,key,salt if (g+i)%4==0 else thread)
    for row in range(3):
        pts=[(cx+shoulder*.68*math.cos(a),top+8+row*2+6*math.sin(a),depth+17*math.sin(a)) for a in np.linspace(.08,math.pi-.08,32)]
        seam('Rear shoulder binding',pts,.72,key,thread)
