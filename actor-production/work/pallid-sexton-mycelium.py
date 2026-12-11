"""Pallid Sexton: a continuous bark spade with burial markers grown into one coffin root."""
root='corm';joint(root,(165,225,0),(165,207,0));joint('spade',(165,217,0),(163,126,0),root)
joint('neck',(164,120,0),(164,82,0),'spade');joint('arbor',(164,81,0),(162,43,0),'neck')
arms=[[(146,126,1),(137,154,1),(119,177,-5),(105,205,-9)],[(183,128,0),(191,155,3),(205,173,1),(216,199,-7)]]
roots=[[(151,225,3),(130,263,12),(104,305,23),(68,357,15),(25,423,0)],
       [(151,239,-3),(142,279,-6),(136,332,-13),(119,396,-17),(103,449,-19)],
       [(175,230,-3),(185,269,-10),(193,315,-17),(205,380,-20),(234,458,-25)],
       [(179,233,5),(196,265,13),(219,305,27),(255,348,32),(295,379,28)]]
keys=[]
for prefix,paths,parent in [('arm',arms,'spade'),('coffin',roots,root)]:
    for i,path in enumerate(paths):
        part=[];prev=parent
        for j,(a,c) in enumerate(zip(path,path[1:])):
            n=f'{prefix}.{i}.{j}';joint(n,a,c,prev);prev=n;part.append(n)
        keys.append(part)
        if prefix=='arm':
            for j in range(4):
                p=path[-1];joint(f'claw.{i}.{j}',p,(p[0]+(j-1)*3,p[1]+29,p[2]-5),prev)
stones=[(184,263,-25,9,17),(193,298,-31,10,18),(201,339,-35,12,20),(211,382,-39,13,23),(229,432,-43,16,27)]
for i,(x,y,z,rx,ry) in enumerate(stones):
    joint(f'memory.{i}',(x,y+ry*.6,z),(x,y-ry*.6,z),keys[4][min(3,i)])
b.addbones(bones)
rng=np.random.default_rng(819)
dark=b.mat('Loam in the wood grain',(.047,.030,.016),.015,.91)
bark=b.mat('Raised fibrous bark',(.093,.067,.036),.02,.87)
lichen=b.mat('Muted ochre lichen',(.147,.121,.061),.03,.87)
gills=b.mat('Umber lamellae',(.084,.054,.028),0,.9)
amber=glowmat('Burial date phosphorescence',(.42,.21,.040),.65)
def skin(path,ranges,names,t):
    if isinstance(names,str):return names
    x=t*len(names)-.5;i=math.floor(x)
    if i<0:return names[0]
    if i>=len(names)-1:return names[-1]
    return blend(names[i],names[i+1],x-i)
def wood(n,path,ranges,names,bias=.8,grooves=8):
    # Closed rings carry their own UVs on the reverse. Follow each centerline for its grain.
    V=[];F=[];W=[];UV=[];nt=34;na=34
    def pt(t,a):
        center,u,v=frame(path,t);rx,rz=spline(ranges,t)
        rib=1+.055*math.sin(9*a+3*t)+.036*math.sin(19*a-8*t)
        return center+rib*(max(.12,rx)*math.cos(a)*u+max(.12,rz)*math.sin(a)*v)
    for i,t in enumerate(np.linspace(0,1,nt)):
        center=spline(path,t);rx=spline(ranges,t)[0]
        for j,a in enumerate(np.arange(na)*math.tau/na):
            p=pt(t,a);V.append(p);k=skin(path,ranges,names,t);W.append({k:1} if isinstance(k,str) else k)
            x=p[0] if math.sin(a)<-.04 else center[0]+bias*rx*math.cos(a)
            y=p[1] if math.sin(a)<-.04 else center[1]
            UV.append((x/320,1-y/480))
            if i:
                q=(i-1)*na;h=(j+1)%na;F.append((q+j,q+h,q+na+h,q+na+j))
    F.extend([tuple(reversed(range(na))),tuple(range((nt-1)*na,nt*na))]);put(n,V,F,leather,W,UV)
    for j in range(grooves):
        s=rng.uniform(.03,.62);e=min(.99,s+rng.uniform(.19,.48));a=rng.uniform(0,math.tau)
        ts=np.linspace(s,e,10);pts=[pt(t,a+(.17*math.sin(t*8+j))) for t in ts];k=names if isinstance(names,str) else names[min(len(names)-1,int(np.mean(ts)*len(names)))]
        tube('Long raised grain',pts,[.12,.38,.56,.65,.69,.58,.49,.36,.22,.10],bark,k,5)
    return pt
wood('Central corm',[(163,200,2),(164,223,1),(165,248,5)],[(13,11),(23,14),(12,10)],root)
wood('Spade-shaped breast',[(164,113,2),(163,130,2),(163,158,1),(162,191,-2),(162,218,-4),(163,255,-6)],[(9,12),(23,16),(15,12),(27,15),(19,12),(.65,.6)],'spade',grooves=25)
wood('Faceless bark head',[(163,70,0),(166,78,-1),(166,90,-1),(164,108,2),(164,121,2)],[(3,4),(10,9),(11,10),(6,6),(4,5)],'neck')
for tag,path in enumerate(arms):
    wood('Braided root arm',path,[(8,8),(6,6),(7,6),(4,4)],keys[tag])
    for j in range(4):
        x,y,z=path[-1];s=1 if tag else -1
        pts=[(x+(j-1.5)*2,y,z),(x+s*(5+j)+j-2,y+13+j*1.3,z-3.4*j),(x+s*(8+2*j),y+32+j*2,z-1-j),(x+s*(2+2*j),y+39+j*2,z+1)]
        tube('Curled root talon',pts,[2.1,1.7,1,.2],bark,f'claw.{tag}.{j}',7)
for i,path in enumerate(roots):
    widths=[[8,12,14,17,.6],[9,18,25,22,.7],[10,17,19,26,1],[7,13,14,17,.65]][i]
    control=keys[i+2];point=wood('Coffin root '+str(i),path,[(r,.65*r) for r in widths],control,grooves=26)
    for k in range(12):
        t=rng.uniform(.38,.93);p=point(t,rng.uniform(0,math.tau));s=rng.choice([-1,1]);h=rng.uniform(9,30)
        zone=control[min(3,int(t*4))];tip=p+[s*h*.75,h,rng.uniform(-5,7)]
        tube('Soil feeler',[p,p+[s*4,h*.52,1],tip,tip+[s*6,2.5,2]],[1.2,.82,.36,.09],bark,zone,6)
for i,(x,y,z,rx,ry) in enumerate(stones):
    key=keys[4][min(3,i)];boundary=[(x+rx*math.cos(a)+.18*ry*math.sin(a),y+ry*math.sin(a)) for a in np.arange(32)*math.tau/32]
    # The buried end narrows into the bark. An inset shoulder attaches carved stone to its host.
    boundary=[(xx, y+min(ry*.80,yy-y)) for xx,yy in boundary]
    shoulder=[(x+(xx-x)*1.17,y+(yy-y)*1.08) for xx,yy in boundary]
    panel('Bark mortise for burial marker',shoulder,z+.8,z+17,leather,key)
    panel('Inset burial marker',boundary,z,z+4,plate,key)
    rim=[(xx,yy,z-.3) for xx,yy in boundary];ring('Woody lip around the marker',rim,.86,bark,key)
    # The age cue emerges just through the surface when its memory control lifts.
    ring('Latent tree ring',[(x+.81*(xx-x),y+.85*(yy-y),z+1.12) for xx,yy in boundary],.34,amber,f'memory.{i}')
for j in range(21):
    a=j*math.tau/21;key='arbor';R=rng.uniform(61,84);h=rng.uniform(0,8)
    p=np.array([164,80,0]);q=np.array([164+R*math.cos(a),49+h+.10*R*math.sin(a),R*.61*math.sin(a)])
    mid=p*.45+q*.55+[0,-13,0];tube('Umbrella scaffold',[p,p*.55+mid*.45,mid,.45*mid+.55*q,q],[4.7,3.4,2.3,1.6,.6],bark,key,8)
    for k in range(5):
        t=.42+.11*k;v=mid*(1-t)+q*t;end=v+[rng.uniform(-12,12),rng.uniform(8,25),rng.uniform(-9,9)]
        tube('Pendant mycelium',[v,(v+end)/2+[2,0,1],end],[.7,.47,.11],lichen,key,5)
    if j%2==0:
        R=rng.uniform(5,11);c=q.copy();c[1]-=2
        ell('Lamellar underside',c,(R,1.55,.74*R),gills,key)
        vs=[];fs=[];uv=[]
        for it,t in enumerate(np.linspace(0,1,9)):
            for j2,a2 in enumerate(np.arange(24)*math.tau/24):
                p=c+[(1-t)*R*math.cos(a2),-2.7*(1-(1-t)**2)-.2*(1-t)*math.sin(5*a2),(1-t)*R*.74*math.sin(a2)]
                vs.append(p);uv.append(((158+(1-t)*10*math.cos(a2))/320,1-(25+3*(1-t))/480))
                if it:
                    q0=(it-1)*24+j2;q1=(it-1)*24+(j2+1)%24;fs.append((q0,q1,q1+24,q0+24))
        put('Concentric shelf fungus',vs,fs,leather,key,uv)
# A web of finer branches links ribs and supports the pale central fungus visible above the crown.
for j in range(48):
    a=rng.uniform(0,math.tau);r=rng.uniform(22,75);pts=[]
    for t in np.linspace(0,1,6):
        a1=a+t*.32;pts.append((164+r*math.cos(a1),52+.10*r*math.sin(a1)+1.5*math.sin(5*t+j),r*.61*math.sin(a1)))
    tube('Interlaced crown twigs',pts,[.54,.8,1,.88,.64,.31],bark,'arbor',5)
tube('Stem of center cap',[(163,77,0),(158,49,0),(158,31,0)],[3.8,2.3,1.6],bark,'arbor',10)
ell('Central pale mushroom',(158,27,0),(13.7,4.3,9.2),leather,'arbor',(158,26,10,2))

# Secondary divisions and hanging mycelium give the low crown a deep, ragged eave.
for j in range(96):
    a=rng.uniform(0,math.tau);s=rng.uniform(16,56);R=rng.uniform(s+9,84);bent=rng.uniform(-.31,.31)
    pts=[]
    for t in np.linspace(0,1,7):
        ang=a+t*bent+.02*math.sin(4*t+j);r0=s+(R-s)*t
        pts.append(np.array([164+r0*math.cos(ang),50+.12*r0*math.sin(ang)+7*math.sin(3*t+j),r0*.61*math.sin(ang)]))
    tube('Bifurcated decaying crown runner',pts,[1.2,1.4,1.35,1.1,.92,.67,.23],bark,'arbor',6)
    for k in [3,5]:
        p=pts[k];h=rng.uniform(4,16)
        tube('Hanging veil fiber',[p,p+[rng.uniform(-3,3),h*.52,1],p+[rng.uniform(-3,3),h,2]],[.53,.36,.09],lichen,'arbor',5)
for tag,path in enumerate(arms):
    for j in range(18):
        t=rng.uniform(.32,.91);p=spline(path,t);s=1 if tag else -1
        pts=[p,p+[s*4,5,-2],p+[s*7,12,-4],p+[s*7,19,-5]]
        tube('Slender wrist rootlets',pts,[.95,.78,.37,.09],bark,keys[tag][min(2,int(t*3))],5)