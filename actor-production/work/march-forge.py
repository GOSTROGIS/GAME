exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'forge and drapery','exec'))
wax=mat('Old dispatch sealing wax',(.19,.031,.021),.11,.52);paper=mat('Oiled dispatch paper',(.47,.38,.26),.035,.81);pbr.inputs['Metallic'].default_value=.48;pbr.inputs['Roughness'].default_value=.62
def salvage(bounds,selector,fit=None):
 # Keep aligned original mesh surfaces and their native UVs. The selector assigns separate rigid islands or discards fused areas.
 old=set(bpy.data.objects);src=w/'actor-drafts/bestiary'/actor/'textured.glb';bpy.ops.import_scene.gltf(filepath=str(src));new=set(bpy.data.objects)-old;srcOb=max((o for o in new if o.type=='MESH'),key=lambda o:len(o.data.vertices));me=srcOb.data
 co=np.array([tuple(srcOb.matrix_world@v.co) for v in me.vertices]);lo=co.min(0);hi=co.max(0);x0,y0,x1,y1=bounds;sc=np.array((x1-x0,y1-y0))/np.maximum(1e-7,(hi-lo)[[0,2]])
 pts=np.column_stack((x0+(co[:,0]-lo[0])*sc[0],y0+(hi[2]-co[:,2])*sc[1],(co[:,1]-(lo[1]+hi[1])*.5)*sc.mean()))
 me.calc_loop_triangles();tri=np.array([tuple(t.vertices) for t in me.loop_triangles]);loops=np.array([tuple(t.loops) for t in me.loop_triangles]);cent=pts[tri].mean(1);keys=selector(*cent.T);found={}
 m=me.materials[0];uv0=np.array([tuple(v.uv) for v in me.uv_layers.active.data])
 for key in set(keys)-{''}:
  which=keys==key;indices,rev=np.unique(tri[which],return_inverse=True);p=pts[indices].copy()
  if fit is not None:p=fit(key,p)
  o=obj('Original sculpt - '+key,[pt(*v) for v in p],rev.reshape(-1,3).tolist(),m);skin(o,[[(key,1)]]*len(p));u=o.data.uv_layers.new(name='Paint');u.data.foreach_set('uv',uv0[loops[which].ravel()].astype('f').ravel());found[key]=int(sum(which))
 for o in new:bpy.data.objects.remove(o,do_unlink=True)
 return found
def plume(path,widths,key):
 p=np.array(path,float);vs=[];n=10
 for j in range(len(p)):
  a=p[j];wd=widths[j]
  for i in range(n+1):
   f=i/n-.5;vs.append(a+[f*wd, wd*.14*np.sin(i*2)*j/max(1,len(p)-1),wd*.13*np.sin(f*9+j*.52)])
 section_geom(vs,[(i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j) for i in range(len(p)-1) for j in range(n)],key,paint)
def standard(p,q,tips,key):
 for a,b in ((p[0],p[-1]),(q[0],q[-1])):banded('Standard pole',b,a,(2.3,2.8),key,iron);v=norm(np.array(a)-b);cyl('Pennon tip',a,np.array(a)+13*v,4.5,.15,key,paint)
 n=26;h=13;verts=[]
 for j in range(h+1):
  t=j/h
  for i in range(n+1):
   f=i/n;a=(1-f)*np.array(p[0])+f*np.array(q[0]);b=(1-f)*np.array(tips[0])+f*np.array(tips[1]);a[1]+=18*np.sin(f*np.pi);v=(1-t)*a+t*b;v[1]+=t**4*(5*np.sin(f*23)+5*np.sin(f*41));v[2]+=np.sin(f*np.pi*4+t*2)*5;verts.append(v)
 section_geom(verts,[(k*(n+1)+i,k*(n+1)+i+1,(k+1)*(n+1)+i+1,(k+1)*(n+1)+i) for k in range(h) for i in range(n)],key,paint)
def shield(top,outer,tip,inner,depth,key):
 pg=np.array([top,outer,tip,inner],float);c=pg.mean(0);c[2]-=depth
 section_geom([*pg,c,*[q+[0,0,3.4] for q in pg]],[(j,(j+1)%4,4) for j in range(4)]+[(j,(j+1)%4,5+(j+1)%4,5+j) for j in range(4)]+[(5,6,7,8)],key,paint)
 for a,b in zip(pg,np.roll(pg,-1,axis=0)):fib('Rolled shield rim',[a,b],[1.8,1.35],key,iron,7,2)
 for j in (0,1,3):
  q=.86*pg[j]+.14*c;ball(q,(2.2,2.2,2.2),key,edge)
def ribbon(path,width,key,mm=paper):
 p=np.array(path,float);vs=[]
 for i,q in enumerate(p):
  u=norm(np.cross(p[min(i+1,len(p)-1)]-p[max(0,i-1)],[0,0,1]));vs.extend([q-u*width*.5,q+u*width*.5])
 section_geom(vs,[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)],key,mm)
def armored(p,bs,rs,clothpart=False):
 for i,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a,float),np.array(b,float);v=b-a;key=bs[i];r=rs[i];banded('Articulated limb',a,b,(r,r*.76),key,paper if clothpart else paint);ball(a,(r*1.15,r*1.2,r*.9),key,paint);banded('Forged joint cuff',a+.18*v,a+.48*v,(r*1.30,r*1.20),key)
def marcherBoot(q,key,sg=1,r=12):
 q=np.array(q);p=[q+[0,-8,2],q+[0,3,-3],q+[sg*8,9,-14],q+[sg*19,13,-23],q+[sg*28,14,-29]];fib("Marching boot",p,[r*.81,r,r*1.03,r*.73,r*.21],key,paint,16,5,.73,.06)

def inside(x,y,points):
 hit=np.zeros(len(x),bool)
 for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
  if abs(d-b)>1e-7:hit^=((y>b)!=(y>d))&(x<(c-a)*(y-b)/(d-b)+a)
 return hit
def original_regions(bounds,regions):
 def select(x,y,z):
  ans=np.full(len(x),'',dtype='U38')
  for name,polygon in regions:ans[inside(x,y,polygon)]=name
  return ans
 return salvage(bounds,select)
def ellregion(cx,cy,rx,ry,n=28):
 return [(cx+rx*np.cos(t),cy+ry*np.sin(t)) for t in np.arange(n)*math.tau/n]
def helm(q,r,h,key):
 q=np.array(q);a=q+[0,-h*.47,0];b=q+[0,h*.49,0];banded('Sealed helm',a,b,(r*.96,r),key);ball(a,(r,r*.42,r*.85),key);fib('Black visor',[q+[-r*.79,-2,-r*.57],q+[0,0,-r*.98],q+[r*.77,1,-r*.69]],[1,1.7,.85],key,iron,8,3)
def grip(q,key,s=1):
 q=np.array(q);ball(q,(7,9,7),key)
 for j in range(4):fib('Gloved knuckle',[q+[-5+j*2.8,-1,-2],q+[-6+j*2.8,5,-6],q+[-3+j*2.8,9,-3]],[2.1,2.3,.8],key,paint,8,3)
def puppet_controls(head,pelvis,arms,legs,props=()):
 x,y,z=head;bone('hips',pelvis,np.array(pelvis)+[0,-38,0]);bone('breast',np.array(pelvis)+[0,-24,0],(x,y+35,z),'hips');bone('helm',(x,y+30,z),(x,y-22,z),'breast')
 A=[makechain(f'arm.{i}',p,'breast') for i,p in enumerate(arms)];L=[makechain(f'leg.{i}',p,'hips') for i,p in enumerate(legs)]
 for key,p,q,par in props:bone(key,p,q,par)
 return A,L
def puppet_gear(head,arms,legs,A,L,bounds,body,core=True):
 hipCenter=np.array(spec['hips'][0],float);ball(hipCenter,(14,10,10),'hips',iron)
 x,y,z=head;regions=[('helm',ellregion(x,y,19,31)),(A[1][0],ellregion(*arms[1][0][:2],16,13))]
 regions += [('breast',body)] if core else []
 def select(xx,yy,zz):
  keys=np.full(len(xx),'',dtype='U32')
  for key,p in regions:keys[inside(xx,yy,p)&(zz<13)]=key
  return keys
 def fit(key,p):
  if key=='helm':cx,rx,rz,base=x,20,16.5,z
  elif key=='breast':
   bp=np.array(body);cx=(bp[:,0].min()+bp[:,0].max())/2;rx=max(12,np.ptp(bp[:,0])/2);rz=21;base=0
  else:cx=arms[1][0][0];rx=19;rz=17;base=arms[1][0][2]
  profile=np.sqrt(np.maximum(.08,1-((p[:,0]-cx)/rx)**2));rel=p[:,2]-np.median(p[:,2]);p[:,2]=base-rz*profile-1.5+np.clip(rel*.085,-4,4);return p
 found=salvage(bounds,select,fit)
 # Volume behind the preserved frontal steel carries the rear helmet, mail and pauldrons.
 a=np.array(head)+[0,-24,1];b=np.array(head)+[2,27,2];banded('Hollow shell of blank helm',a,b,(16,15),'helm');ball(a,(16,8,15),'helm',iron)
 for i,p in enumerate(arms):
  armored(p,A[i],[9.2,7]);q=np.array(p[0]);ball(q,(20 if i else 12,16 if i else 11,16),A[i][0]);grip(p[-1],A[i][-1],(-1,1)[i])
 for i,p in enumerate(legs):
  armored(p,L[i],[12,9.4],True);marcherBoot(p[-1],L[i][-1],-1 if i==0 else 1)
 return found
def crest_and_cape(p,q,t,key,torn=True):
 standard(p,q,t,key)
 if torn:
  start=np.array(q[0],float)
  for j in range(6):
   off=np.array((j*1.22,9+j,4));plume([start+off,start+off+[3,41,4],start+off+[16,76+j*2,8],start+off+[39+j*3,112+j*3,11]],[3.9,9,8,1.0],key)
def kite(q,pg,key):
 shield(*pg,11,key);p=np.array(q)
 for d in (-6,6):
  fib('Shield grip',[p+[0,-4,d],p+[0,2,d],p+[8,6,d]],[2.1,2.5,2.1],key,iron,8,2)


