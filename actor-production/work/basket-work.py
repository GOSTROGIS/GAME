"""Split reed bundles, hoops and talismans for hollow woven creatures."""
rng=np.random.default_rng(325+sum(map(ord,slug)))
rush=b.mat('Dry golden rush',(.148,.097,.047),.035,.78)
split=b.mat('Split willow fiber',(.245,.168,.084),.025,.83)
peat=b.mat('Wet peat and pitch',(.033,.028,.019),.09,.72)
moss=b.mat('Moss caught in the weave',(.067,.078,.034),0,.96)
def make_chain(prefix,path,parent):
    keys=[]
    for i,(p,q) in enumerate(zip(path,path[1:])):
        name=f'{prefix}.{i}';joint(name,p,q,parent);keys.append(name);parent=name
    return keys
def bundled(n,path,radii,keys,fibers=9):
    spans=np.linspace(0,1,len(radii));keys=[keys] if isinstance(keys,str) else keys
    def control(t):
        f=t*len(keys)-.5;i=math.floor(f)
        if i<0 or i>=len(keys)-1:return keys[max(0,min(i,len(keys)-1))]
        return blend(keys[i],keys[i+1],f-i)
    def curve(t,a):
        p,u,v=frame(path,t);r=np.interp(t,spans,radii)
        return p+r*(1+.072*math.sin(a*13+t*5))*(u*math.cos(a)+.87*v*math.sin(a))
    verts=[];faces=[];uv=[];weights=[];nr=27;na=30
    for i,t in enumerate(np.linspace(0,1,nr)):
        for j,a in enumerate(np.arange(na)*math.tau/na):
            p=curve(t,a);c=spline(path,t);verts.append(p);k=control(t);weights.append({k:1} if isinstance(k,str) else k)
            x,y=p[:2] if p[2]<=c[2] else (c[0]+.59*(p[0]-c[0]),c[1]+.59*(p[1]-c[1]))
            uv.append((x/320,1-y/480))
            if i:
                q=(i-1)*na;l=(j+1)%na;faces.append((q+j,q+l,q+na+l,q+na+j))
    faces.extend([tuple(reversed(range(na))),tuple(range((nr-1)*na,nr*na))])
    put(n,verts,faces,leather,weights,uv)
    for j in range(fibers):
        a=rng.uniform(0,math.tau);start=rng.uniform(.01,.42);end=rng.uniform(.65,.97);ts=np.linspace(start,end,11)
        pos=[curve(t,a+.12*math.sin(t*7+j)) for t in ts]
        ob=tube('Raised split reed',pos,[.12,.35,.47,.5,.52,.52,.5,.44,.4,.28,.08],rush,keys[0],5)
        # Each longitudinal fiber shares the weight distribution of the limb beneath it.
        ob.vertex_groups.clear()
        for i,t in enumerate(ts):
            k=control(t);row={k:1} if isinstance(k,str) else k
            for key,weight in row.items():
                group=ob.vertex_groups.get(key) or ob.vertex_groups.new(name=key)
                group.add(list(range(5*i,5*i+5)),weight,'REPLACE')
    return curve
def spread(n,p,k,direction,reach,fan=5):
    p=np.array(p,dtype=float)
    for i in range(fan):
        f=(i-(fan-1)/2);v=np.array([direction*reach*.46+f*2.5,reach*(.9-.06*abs(f)),f*2.7]);q=p+v
        tube(n,[p+[.9*f,0,.8*f],p+v*.48+[0,1,-1],q,q+[direction*2+f,1,0]],[1.4,1.05,.64,.14],rush,k,6)
def hanging(n,start,end,key,r=3):
    p=np.array(start);q=np.array(end);tube(n+' cord',[p,.5*(p+q)+[1.5,1.6,1],q],[.59,.44,.55],rush,key,6)
    ell(n+' woven pod',q+[0,1.5*r,0],(r,1.65*r,.74*r),leather,key)
def strand(n,points,size,m,key,closed=False):
    b.tube(n,points,[size]*len(points),m,key,closed,6)
def reed_coat(path,widths,key,count=25):
    bundled('Willow tunic',path,widths,key,23)
    for j in range(count):
        a=j*math.tau/count;top=np.array(path[-2]);bottom=np.array(path[-1]);R=widths[-2]
        p=top+[R*.87*math.cos(a),0,R*.64*math.sin(a)]
        h=rng.uniform(80,174);s=math.cos(a)
        q=bottom+[s*(widths[-1]+rng.uniform(3,17)),h,rng.uniform(-6,9)+R*.74*math.sin(a)]
        center=[p,.72*p+.28*q+[s*4,0,1],.4*p+.6*q+[s*13,4,1],q]
        bundled('Weathered skirt of long split reeds',center,[2.4,3.5,2.25,.14],key,0)
def knots(path,key,n=7):
    for j in range(n):
        p=spline(path,.12+.76*j/max(1,n-1));v=np.array([rng.uniform(-4,6),rng.uniform(12,26),rng.uniform(-3,2)])
        hanging('Tied charm',p,p+v,key,rng.uniform(1.8,2.8))
