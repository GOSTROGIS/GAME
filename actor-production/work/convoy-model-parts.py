def ell(n,c,r,m,k,patch=None):
    c=np.array(c);vs=[];fs=[];uvs=[];N=22
    for t in np.linspace(.015,np.pi-.015,14):
        for a in np.arange(N)*math.tau/N:
            p=c+np.array(r)*[math.sin(t)*math.cos(a),-math.cos(t),math.sin(t)*math.sin(a)]
            vs.append(p);x,y=p[:2]
            if patch and math.sin(a)>0:
                cx,cy,rx,ry=patch;x=cx+rx*math.cos(a);y=cy-ry*math.cos(t)
            uvs.append((x/320,1-y/480))
    for i in range(13):
        for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    fs.extend([tuple(reversed(range(N))),tuple(range(13*N,14*N))]);return put(n,vs,fs,m,k,uvs)
def panel(n,contour,fwd,back,m,k,patch=None):
    pts=[np.array([x,y,z]) for z in [fwd,back] for x,y in contour];N=len(contour)
    fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    uv=[((patch[0]+patch[2]*math.sin(v[0]*.12))/320,1-(patch[1]+patch[3]*math.sin(v[1]*.11))/480) if patch else (v[0]/320,1-v[1]/480) for v in pts]
    return put(n,pts,fs,m,k,uv)
def ring(n,pts,r,m,k):
    return b.tube(n,pts,[r]*len(pts),m,k,True,8)
def chains(n,a,c,links,k,m):
    a=np.array(a);c=np.array(c);v=c-a;u=unit(v);side=unit(np.cross(u,[0,0,1]));back=unit(np.cross(u,side))
    for i in range(links):
        mid=a+v*((i+.5)/links);w0=side if i%2 else unit(.45*side+back)
        pts=[mid+u*(np.linalg.norm(v)/links*.65)*math.sin(t)+w0*2.2*math.cos(t) for t in np.arange(16)*math.tau/16]
        ring(n,pts,.73,m,k)
