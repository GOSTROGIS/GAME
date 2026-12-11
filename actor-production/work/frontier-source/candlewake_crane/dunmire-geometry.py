# All anatomy coordinates follow the concept at 480px on its longest axis.
W,H=round(W*480/560),round(H*480/560)
def at(p):return np.array(p,dtype=float)
def vol(name,path,radii,bind,mm=paint):
 muscle(path,[(r,r*.86) if np.isscalar(r) else r for r in radii],bind,mm,N=22)
def strand(name,path,widths,bind,mm=paint):
 fib(name,path,widths,bind,mm,10,5)
def leaf(name,root,tip,wide,bind,bow=0,mm=paint,deep=1):
 a,b=at(root),at(tip);v=b-a;u=norm(np.cross(v,[0,0,1]));verts=[];n=15
 for i in range(n):
  t=i/(n-1);r=max(.18,wide*np.sin(np.pi*t)**.68);c=a+v*t+bow*np.sin(t*np.pi)*u
  for s in [-1,0,1]:verts.append(c+u*r*s+[0,0,-deep*(1-abs(s))*np.sin(t*np.pi)])
 f=[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(n-1) for k in range(2)];section_geom(verts,f,bind,mm);section_geom(np.array(verts)+[0,0,1.05],[p[::-1] for p in f],bind,mm)
def contour(name,outline,center,depth,bind,mm=paint):
 outline=np.array(outline,float);center=at(center);vv=[];n=len(outline)
 for a in np.linspace(-np.pi/2,np.pi/2,19):
  for q in outline:vv.append(center+np.cos(a)*(q-center)+[0,0,np.sin(a)*depth])
 ff=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(18) for j in range(n)];section_geom(vv,ff,bind,mm)
def chainlimbs(paths,parent='body',name='limb'):
 return [makechain(name+'.'+str(i),q,parent) for i,q in enumerate(paths)]
def legsegments(paths,bones,widths):
 for p,ks in zip(paths,bones):
  for j,(a,b,k) in enumerate(zip(p,p[1:],ks)):
   a,b=at(a),at(b);v=b-a;vol('Jointed limb',[a,a+.23*v,a+.75*v,b],[widths[j]*.82,widths[j],widths[j+1]*1.1,widths[j+1]],k);ball(a,[widths[j]*.82]*3,k)
def groups(specs,parent='body'):
 for key,a,b in specs:bone(key,a,b,parent)
def suite(keys):
 finish_meshes();return [(k,k,'body') for k in keys]
def proof(named):
 return evidence({label:test_isolated(keys,fixed) for label,keys,fixed in named})
def milky(name,color,alpha):
 m=mat(name,color,.21,.26);m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=alpha;return m
def continuous_swimmer(name,path,rads,bind,fin=0):
 pts=spline(path,10);n=26;vertices=[];weights=[];faces=[];upper=[];lower=[];uw=[]
 for i,p in enumerate(pts):
  f=i/10;j=min(int(f),len(bind)-1);t=f-j;k=bind[j];ra=float(np.interp(f,range(len(rads)),rads));ax=norm(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]);u=norm(np.cross(ax,[0,0,1]));v=np.cross(ax,u)
  mix=[(k,1)]
  if t<.2 and j and bind[j-1]!=k:mix=[(bind[j-1],.5 if t==0 else .22),(k,.5 if t==0 else .78)]
  elif t>.8 and j+1<len(bind) and bind[j+1]!=k:mix=[(k,.78),(bind[j+1],.22)]
  for a in np.arange(n)*math.tau/n:
   q=p+ra*(np.cos(a)*u+.91*np.sin(a)*v);vertices.append(pt(*q));weights.append(mix)
  for store,sign in ((upper,-1),(lower,1)):
   for g in (0,.5,1):
    ext=fin*(.72+.33*np.sin(f*.75)+.11*np.sin(i*.64))*min(1,ra*.17);q=p+u*sign*(ra*.88+ext*g)+[0,0,2.4*np.sin(i*.49)*g];store.append(pt(*q))
  uw.extend([mix]*3)
 for i in range(len(pts)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 for vs,ff,ww in [(vertices,faces,weights)]+([(q,[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(len(pts)-1) for j in range(2)],uw) for q in (upper,lower)] if fin else []):
  o=obj(name,vs,ff,paint);uv(o);skin(o,ww)
