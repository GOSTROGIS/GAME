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
