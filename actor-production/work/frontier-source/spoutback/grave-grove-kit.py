rng=np.random.default_rng(524);soil=mat('Dark grave earth',(.061,.047,.030),.04,.89);heart=mat('Weathered heartwood',(.154,.122,.080),.13,.73);lichen=mat('Pallid lichen',(.253,.228,.163),.13,.75);gill=mat('Branching bracket gills',(.112,.093,.064),.09,.82);moss=mat('Mossy grave bark',(.087,.092,.048),.09,.80);granite=mat('Old burial granite',(.142,.129,.100),.11,.74);eye=mat('Dull fungal gaze',(.235,.208,.144),.22,.47)
storage={}
def section_geom(points,indices,bind,material=paint):
 parts=storage.setdefault(material,([],[],[]));at=len(parts[0]);parts[0].extend(points);parts[1].extend(tuple(at+i for i in f) for f in indices);parts[2].extend([bind]*len(points))
def finish_meshes():
 for m,(points,faces,binds) in storage.items():
  o=obj(m.name+' sculpture',[pt(*p) for p in points],faces,m)
  skin(o,[[(n,1)] for n in binds]);uv(o)
def fib(n,ps,rs,bind,material=paint,N=8,sub=4,flat=.88,rough=.09):
 pts=spline(ps,sub);rad=np.interp(np.arange(len(pts)),np.linspace(0,len(pts)-1,len(rs)),rs);dv=np.gradient(pts,axis=0);dv/=np.maximum(1e-7,np.linalg.norm(dv,axis=1))[:,None];ref=np.array([0.,0.,1.]);uu=np.cross(dv,ref);small=np.linalg.norm(uu,axis=1)<.01
 if np.any(small):uu[small]=np.cross(dv[small],np.array([1,0,0]))
 uu/=np.linalg.norm(uu,axis=1)[:,None];vv=np.cross(dv,uu)
 angle=np.arange(N)*math.tau/N;ts=np.arange(len(pts))[:,None];pert=1+rough*(np.cos(3*angle+ts*.12)+.55*np.sin(5*angle-ts*.33));vs=pts[:,None,:]+rad[:,None,None]*pert[:,:,None]*(np.cos(angle)[None,:,None]*uu[:,None,:]+np.sin(angle)[None,:,None]*vv[:,None,:]*flat)
 ff=[(j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k) for j in range(len(pts)-1) for k in range(N)];ff.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))]);section_geom(vs.reshape(-1,3),ff,bind,material);return pts,rad,uu,vv
def bough(n,ps,rs,bind,strands=4,fray=5,core=paint):
 pts,rr,u,v=fib(n,ps,rs,bind,core,13,5);N=len(pts)
 for k in range(strands):
  a=k*math.tau/strands+np.linspace(0,1.8,N)+.25*np.sin(np.arange(N)*.28+k*.64);q=pts+rr[:,None]*(u*np.cos(a)[:,None]+.84*v*np.sin(a)[:,None]);sel=np.unique(np.linspace(0,N-1,min(8,N)).astype(int));fib(n,q[sel],np.maximum(.18,rr[sel]*(.14+.07*(k%3))),bind,heart if k%3==1 else paint,7,3)
 for k in range(fray):
  j=int(rng.integers(1,N-1));a=rng.uniform(0,6.28);offset=u[j]*np.cos(a)+v[j]*np.sin(a);root=pts[j]+offset*rr[j];le=rng.uniform(6,17);pp=[root,root+offset*2+[0,le*.3,0],root+offset*2.7+[1,le*.6,0],root+offset+[rng.uniform(-2,2),le,1]];fib(n,pp,[.75,.56,.33,.05],bind,heart if k%3==0 else moss,5,3)
def cap(c,rx,rz,bind,m=paint):
 x,y,z=c;N=12;vv=[];phase=rng.uniform(0,6.3)
 for k,(factor,h) in enumerate(((.10,-rx*.23),(.55,-rx*.16),(1,0),(.91,.11*rx),(.19,.17*rx))):
  for j in range(N):
   a=j*math.tau/N;wav=1+.09*np.cos(3*a+phase)+.055*np.sin(5*a-phase);vv.append((x+rx*factor*np.cos(a)*wav,y+h+.11*rx*factor*np.cos(a+.4),z+factor*rz*np.sin(a)*wav))
 ff=[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(4) for j in range(N)];section_geom(vv,ff[:2*N],bind,m);section_geom(vv,ff[2*N:],bind,gill)
def stone_box(c,half,deep,h,angle,bind,base=granite):
 center=np.array(c);a=np.array([np.cos(angle),np.sin(angle)*.34,np.sin(angle)]);b=np.array([-np.sin(angle),-.19,np.cos(angle)]);up=np.array([0,-1,0]);vv=[]
 for layer,scale in ((0,.87),(.2,1),(1,.97)):
  for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):vv.append(center+(a*half*i+b*deep*j)*scale+h*up*layer)
 ff=[(0,3,2,1),(8,9,10,11)]+[(q*4+i,q*4+(i+1)%4,(q+1)*4+(i+1)%4,(q+1)*4+i) for q in range(2) for i in range(4)];section_geom(vv,ff,bind,base)
 for j in range(4):fib('Lipped stone edge',[vv[8+j],vv[8+(j+1)%4]],[1.1,1.2],bind,heart,6,2)
 return vv

