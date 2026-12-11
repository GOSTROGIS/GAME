# A projected ring of eight stone oculi wraps a real cavity, with a second rib vault in depth.
bone('vault',(166,233,8),(163,156,10))
front=[(174,123,-13),(224,158,-19),(232,224,-22),(222,292,-19),(171,336,-15),(116,302,-10),(104,225,-5),(113,153,-9)]
for i,(x,y,z) in enumerate(front):
    bone(f'cell.{i}',(x,y-11,z),(x+7,y+14,z),'vault')
arcinfo=[(170,101,-21),(244,251,-15),(174,360,-21)]
for i,(x,y,z) in enumerate(arcinfo):bone(f'arc.{i}',(x-18,y,z),(x+18,y+5,z),'vault')
bone('rear.keel',(83,239,54),(80,128,50),'vault')
b.addbones(bones)
def spline(points,looped=True,num=9):
    p=np.array(points,float);pts=[];n=len(p)
    for j in range(n if looped else n-1):
        A=p[(j-1)%n] if looped or j else p[0];B=p[j];C=p[(j+1)%n];D=p[(j+2)%n] if looped or j+2<n else p[-1]
        for t in np.linspace(0,1,num,endpoint=False):pts.append(.5*(2*B+(C-A)*t+(2*A-5*B+4*C-D)*t*t+(-A+3*B-3*C+D)*t**3))
    if not looped:pts.append(p[-1])
    return pts
# Each pointed aperture has a thick, differently pitched stone surround.
for i,(x,y,z) in enumerate(front):
    a=math.atan2(y-226,x-163);straight=np.array([math.cos(a),math.sin(a),.13]);lateral=np.array([-math.sin(a),math.cos(a),.08]);center=np.array([x,y,z])
    span=17 if i in [0,4] else 14
    profile=[(span+5,0),(span*.45,11),(-3,12.5),(-span*.74,7),(-span-1,0),(-span*.55,-7),(-2,-12),(span*.60,-8)]
    rim=spline([center+u*straight+v*lateral for u,v in profile]);tube('Pierced rib vault oculus',rim,[3.1+1.1*math.cos(j/len(rim)*math.tau) for j in range(len(rim))],paint,f'cell.{i}',14,True)
    inner=spline([center+u*.73*straight+v*.73*lateral+[0,0,4] for u,v in profile])
    tube('Deep-set violet moulding',inner,[1.85]*len(inner),slate,f'cell.{i}',8,True)
    # Individual carved voussoirs extend between apertures. Each has a tunnel
    # through the stone, an undercut rear lip and bevelled, broken outer corners.
    long=35 if i in [0,4] else 27
    wide=38 if i not in [0,4] else 39
    N=64;vs=[];fs=[];materials=[]
    for layer in range(7):
        for k in range(N):
            t=k*math.tau/N
            u,v=math.cos(t),math.sin(t)
            limit=(abs(u)**1.45+abs(v)**1.45)**(-1/1.45)
            ou=long*u*limit*(1+.036*math.sin(5*t+i))
            ov=wide*v*limit*(1+.023*math.cos(9*t+i))
            iu=(span*.80)*u;iv=(9.65-2.7*abs(u))*v
            p,q,depth=[(iu,iv,9.6),(iu*.97,iv*.97,-1.4),(iu*1.25,iv*1.29,-4.1),
                       (ou*.87,ov*.88,-4.7+2*math.cos(3*t)),(ou,ov,1.8),
                       (ou*.94,ov*.96,10.5),(iu,iv,9.6)][layer]
            vs.append(b.at(*(center+straight*p+lateral*q+[0,0,depth])))
    for j in range(6):
        for k in range(N):
            q=j*N+k;v=j*N+(k+1)%N
            fs.append((q,v,v+N,q+N));materials.append(1 if j in [0,5] else 0)
    stone=b.mesh('Hewn voussoir around the oculus',vs,fs,paint,f'cell.{i}')
    stone.data.materials.append(slate)
    for poly,idx in zip(stone.data.polygons,materials):poly.material_index=idx
    uv(stone)
# Tangential arch ribs leave the seat of the invisible singer entirely empty.
outer=[(171,37,28),(214,79,22),(235,132,12),(249,219,2),(239,303,7),(211,376,17),(176,428,25),(123,403,35),(64,340,43),(29,247,47),(34,174,44),(54,115,39),(106,66,33)]
rail=spline(outer);tube('Outer weathered rib',rail,[4.7+2.1*(.5+.5*math.sin(k/17)) for k in range(len(rail))],paint,'rear.keel',14,True)
behind=[(154,54,50),(185,114,58),(191,203,61),(190,298,63),(167,390,52),(130,383,58),(60,308,62),(24,221,60),(41,149,58),(81,88,56)]
rail=spline(behind);tube('Rear structural course',rail,[3.6]*len(rail),paint,'rear.keel',12,True)
for i,(x,y,z) in enumerate(front):
    nx,ny,nz=front[(i+1)%8];p=np.array([x,y,z]);q=np.array([nx,ny,nz])
    v=q-p;v=v/np.linalg.norm(v);mid=(p+q)/2;out=mid-np.array([163,229,-12]);out/=np.linalg.norm(out)
    for amount in [13,-11]:
        pts=spline([p+out*8,p+v*16+out*amount,mid+out*(amount+3),q-v*16+out*amount,q+out*8],False)
        tube('Vault around the singer',pts,[3.1+.9*math.sin(k/(len(pts)-1)*math.pi) for k in range(len(pts))],paint,'vault',12)
    end=min(outer,key=lambda c:(c[0]-x)**2+(c[1]-y)**2)
    if i in (0,4,5,6,7):
        end={0:outer[0],4:outer[6],5:outer[8],6:outer[9],7:outer[11]}[i]
    end=np.array(end);pts=spline([p,(p+end)*.5+[0,-9,8],end,end+[0,0,17]],False)
    tube('Rib turning into the depth of the nave',pts,[5.4+1.3*math.sin(k*.08) for k in range(len(pts))],paint,'vault',12)
for i,(x,y,z) in enumerate(arcinfo):
    dims=[(43,32),(45,56),(43,25)][i]
    pts=[];rr=[]
    for j,t in enumerate(np.linspace(-.8,4.4,62)):
        pts.append((x+dims[0]*math.cos(t),y+dims[1]*math.sin(t),z+7*math.cos(t+i)));rr.append(.52+3.3*max(0,math.sin(j/61*math.pi))**.75)
    tube('Arc tuned to matching frequency',pts,rr,paint,f'arc.{i}',12)
    glass_vs=[];glass_fs=[]
    for j,p in enumerate(pts):
        t=-.8+5.2*j/61
        radial=np.array([math.cos(t),math.sin(t),.24])
        for band in [-1,-.54,.04,.57,1]:
            width=(2.8+3*math.sin(t*4+i)**2)*math.sin(j*math.pi/61)**.65
            glass_vs.append(b.at(*(np.array(p)+radial*width*band+[0,0,-2*(1-band**2)])))
    for j in range(61):
        for z in range(4):
            q=j*5+z;glass_fs.append((q,q+1,q+6,q+5))
    shard=b.mesh('Translucent amethyst resonance crescent',glass_vs,glass_fs,glass,f'arc.{i}');uv(shard)
    for k in range(4):
        p=[np.array(q)+[1.2*math.sin(j*.49+k),1.1*math.cos(j*.74+k),-1.2-k*.35] for j,q in enumerate(pts[5:-5])]
        tube('Amethyst threads',p,[.30]*len(p),violet,f'arc.{i}',6)
tests=[(n,n,'rear.keel' if n!='rear.keel' else 'cell.2',0) for n in [*[f'cell.{i}' for i in range(8)],*[f'arc.{i}' for i in range(3)],'rear.keel']]
def verify():
    n=open_rays([(x,y) for x in range(145,188,4) for y in range(195,264,5)],135)
    return {'throughRaysAtSinger':n,'distinctOculi':8,'separateResonances':3}
