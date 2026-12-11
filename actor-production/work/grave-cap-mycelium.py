"""A gilled fruiting body carries one waiting face over three root feet."""
root='corm';joint(root,(129,222,0),(130,196,0))
joint('stalk',(129,217,0),(148,121,0),root)
joint('pileus',(148,122,0),(156,39,0),'stalk')
joint('veil',(183,122,-13),(187,202,-19),'pileus')
for tag,x in [('left',179),('right',201)]:
    joint('lid.'+tag,(x,179,-25),(x,184,-28),'veil')
legs=[
 [(120,213,6),(99,269,12),(89,319,8),(80,372,11)],
 [(134,218,-6),(131,258,-12),(151,322,-23),(139,385,-29)],
 [(139,225,4),(180,248,12),(225,291,5),(202,333,-1),(201,371,-6)]]
names=[]
for i,path in enumerate(legs):
    keys=[];parent=root
    for j,(a,c) in enumerate(zip(path,path[1:])):
        key=f'root.{i}.{j}';joint(key,a,c,parent);parent=key;keys.append(key)
    names.append(keys)
b.addbones(bones)
rng=np.random.default_rng(2804)
gill=b.mat('Warm umber spore gills',(.070,.047,.022),.01,.92)
ivory=b.mat('Weathered chitin flecks',(.24,.195,.123),.02,.77)
fiber=b.mat('Dry branching mycelium',(.085,.060,.029),.01,.88)
eye=b.mat('Amber spore eye',(.23,.138,.046),.11,.27)
def rings(n,nr,na,point,weight,m):
    vs=[];uv=[];fs=[];ws=[]
    for i,t in enumerate(np.linspace(0,1,nr)):
        for j,a in enumerate(np.arange(na)*math.tau/na):
            p,tx,ty=point(t,a);vs.append(p);uv.append((tx/320,1-ty/480));k=weight(t);ws.append({k:1} if isinstance(k,str) else k)
            if i:
                k=(i-1)*na+j;l=(i-1)*na+(j+1)%na
                fs.append((k,l,l+na,k+na))
    return put(n,vs,fs,m,ws,uv)
def cap(t,a):
    radius=(1-t)*129+.25;z=radius*.77*math.sin(a);x=155+radius*math.cos(a)
    y=127-92*t**.79+.135*z+2*(1-t)*math.sin(7*a+2*t)+1.1*math.sin(13*a)*math.sin(math.pi*t)
    su=155+.975*radius*math.cos(a);sv=127-92*t**.79-.15*radius*.77*abs(math.sin(a))
    return (x,y,z),su,max(37,sv)
crown=rings('Radially furrowed mushroom crown',44,140,cap,lambda t:'pileus',leather)
capmat=leather.copy();capmat.name='Soil-tinted mushroom cuticle';crown.data.materials[0]=capmat
nodes=capmat.node_tree.nodes;links=capmat.node_tree.links
mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
mul.inputs[2].default_value=(.58,.51,.41,1)
links.new(next(n for n in nodes if n.type=='TEX_IMAGE').outputs['Color'],mul.inputs[1])
links.new(mul.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
def underside(t,a):
    radius=5+124*t
    h=120+7*t+2*math.sin(a*7)*t-7*math.sin(math.pi*t)
    return np.array([155+radius*math.cos(a),h+.135*.77*radius*math.sin(a),.77*radius*math.sin(a)])
rings('Underside of cap',13,104,lambda t,a:(underside(t,a),145+4*math.cos(a),129+t*3),lambda t:'pileus',gill)
for j in range(106):
    a=j*math.tau/106;start=rng.uniform(.02,.35);pts=[]
    for t in np.linspace(start,.996,16):
        p=underside(t,a+.028*math.sin(3*t+j));pts.append(p)
    depth=rng.uniform(6,12);vs=pts+[p+[0,depth*math.sin(math.pi*i/18+.16),0] for i,p in enumerate(pts)]
    put('Radial spore gill',vs,[(i,i+1,17+i,16+i) for i in range(15)],gill,'pileus')
    if j%3==0:
        p=pts[-1];tube('Frayed cap edge',[p,p+[.8,4,0],p+[.1,rng.uniform(6,16),1]],[.49,.37,.11],fiber,'pileus',5)
def organic(n,path,sizes,k,controls=None):
    def weight(t):
        if not controls:return k
        a=t*len(controls)-.5;j=math.floor(a);u=a-j
        return blend(controls[max(0,j)],controls[min(len(controls)-1,j+1)],u) if 0<=j<len(controls)-1 else controls[0 if j<0 else -1]
    def point(t,a):
        p,u,v=frame(path,t);rad=np.interp(t,np.linspace(0,1,len(sizes)),sizes)
        rib=1+.065*math.sin(11*a+2*t)+.04*math.sin(23*a-5*t)
        pt=p+rad*rib*(u*math.cos(a)+.88*v*math.sin(a))
        return pt, p[0]+rad*.75*math.cos(a),p[1]+.75*math.sin(a)
    rings(n,43,48,point,weight,leather)
    for i in range(20):
        start=rng.uniform(0,.82);stop=min(1,start+rng.uniform(.06,.23));a=rng.uniform(0,math.tau)
        ts=np.linspace(start,stop,7);pts=[point(t,a+1.7*(t-start))[0] for t in ts]
        tube('Cortical fibers',pts,[.17,.40,.48,.56,.45,.31,.10],fiber,k if not controls else controls[min(len(controls)-1,int(np.mean(ts)*len(controls)))],5)
organic('Bent fibrous stem',[(150,112,4),(129,143,5),(127,180,4),(123,212,0),(134,234,1)],[25,20,17,22,11],'stalk')
# The corm is a stable reference for independent foot, face and lid poses.
tube('Root collar',[(122,213,0),(128,219,0),(134,227,0)],[8,13,7],leather,root,24)
for i,path in enumerate(legs):
    organic('Branching foot',path,([11,10,7,3],[14,11,10,4],[13,13,10,10,4])[i],root,names[i])
    for j in range(16):
        s=rng.uniform(.55,.98);p=spline(path,s);side=rng.uniform(-1,1)
        down=rng.uniform(26,77);h=side*(19+down*.59);z=rng.uniform(-18,18)
        branch=np.array([p,p+[h*.16,down*.35,z*.34],p+[h*.6,down*.77,z*.73],p+[h,down,z]])
        key=names[i][min(len(names[i])-1,int(s*len(names[i])))]
        tube('Digitating rhizome',branch,[2.5,1.65,.78,.15],fiber,key,7)
        for sign in [-1,1]:
            q=branch[2];tube('Root capillary',[q,q+[sign*4,5,1],q+[sign*10,11,2]],[.63,.38,.08],fiber,key,5)
# Three soil-worn annuli wrap the lifted ankle.
for j in range(3):
    p=spline(legs[2],.60+.098*j);rad=13-1.4*j
    points=[p+[rad*math.cos(a),2.6*math.sin(a+.6),rad*.89*math.sin(a)] for a in np.arange(44)*math.tau/44]
    tube('Fibrous ankle annulus',points+[points[0]],[2.35]*45,leather,names[2][2],8)
def face(t,a):
    p=spline([(184,116,-15),(189,140,-17),(187,166,-23),(187,192,-22),(184,207,-21)],t)
    rx=np.interp(t,[0,.26,.47,.76,1],[26,20,21,17,.6]);rz=rx*.66
    q=p+np.array([rx*math.cos(a),0,rz*math.sin(a)])
    if math.sin(a)>.04:return q,127+8*math.cos(a),143+41*t
    return q,p[0]+rx*.97*math.cos(a),p[1]
rings('Pendant translucent waiting face',49,80,face,lambda t:'veil',leather)
for tag,x in [('left',179),('right',201)]:
    z=-34 if tag=='left' else -32; r=2.9 if tag=='left' else 2.1
    tube('Amber eye in recess',[(x-r,179,z),(x,179.3,z-.5),(x+r,179,z)],[.32,1.12,.3],eye,'veil',10)
    tube('Mobile upper eyelid',[(x-r,179.4,z-.8),(x,178.4,z-1.0),(x+r,179.5,z-.7)],[.43,.91,.42],ivory,'lid.'+tag,9)
