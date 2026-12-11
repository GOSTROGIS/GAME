exec(compile((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'),'Kiln mesh primitives','exec'))
iron=mat('Pitted furnace iron',(.060,.044,.034),.62,.64);scale=mat('Black forge scale',(.036,.029,.024),.45,.72);seam=mat('Copper oxide',(.174,.082,.040),.58,.52);edge=mat('Polished iron wear',(.174,.141,.108),.66,.52);tooth=mat('Scorched enamel',(.315,.242,.165),.13,.69);pbr.inputs['Metallic'].default_value=.43;pbr.inputs['Roughness'].default_value=.60
def embermat(name,base,hue,power):
 m=mat(name,base,.27,.49);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(*hue,1);b.inputs['Emission Strength'].default_value=power;return m
heat=embermat('Orange banked fire',(.59,.102,.016),(1,.114,.009),1.8);hot=embermat('White amber heat',(.83,.32,.055),(1,.38,.043),2.0)
def norm(q):
 q=np.array(q,float);return q/max(np.linalg.norm(q),1e-9)
def cyl(n,a,b,r1,r2,bind,material=paint,sides=16):
 a,b=np.array(a),np.array(b);ax=norm(b-a);u=norm(np.cross(ax,[0,0,1] if abs(ax[2])<.84 else [0,1,0]));v=np.cross(ax,u);vv=[c+rr*(np.cos(k*math.tau/sides)*u+np.sin(k*math.tau/sides)*v) for c,rr in ((a,r1),(b,r2)) for k in range(sides)];ff=[(j,(j+1)%sides,sides+(j+1)%sides,sides+j) for j in range(sides)]+[tuple(reversed(range(sides))),tuple(range(sides,2*sides))];section_geom(vv,ff,bind,material)
def banded(n,a,b,rs,bind,material=paint):
 a,b=np.array(a),np.array(b);v=b-a;r1,r2=rs;cyl(n,a,b,r1,r2,bind,material,18)
 for t in (.055,.19,.78,.93):
  c=a+t*v;r=r1*(1-t)+r2*t;cyl('Hot rolled seam',c,c+.032*v,r*1.07,r*1.07,bind,edge if t==.055 else iron,18)
def box(c,sizes,b,m=paint):
 x,y,d=c;sx,sy,sz=sizes;pp=[(x+dx*sx,y+dy*sy,d+dz*sz) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]];section_geom(pp,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],b,m)
def ball(c,rr,b,m=paint):
 x,y,d=c;rx,ry,rz=rr;N=16;L=10;vs=[(x+rx*np.sin(np.pi*j/L)*np.cos(k*math.tau/N),y+ry*np.cos(np.pi*j/L),d+rz*np.sin(np.pi*j/L)*np.sin(k*math.tau/N)) for j in range(L+1) for k in range(N)];section_geom(vs,[(j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k) for j in range(L) for k in range(N)],b,m)
def ring(n,c,u,v,rx,rz,rad,bind,m=iron,N=40):
 pp=[np.array(c)+rx*np.cos(a)*np.array(u)+rz*np.sin(a)*np.array(v) for a in np.linspace(0,math.tau,N+1)];fib(n,pp,[rad]*len(pp),bind,m,7,1,1,.015)
def links(n,a,b,sag,count,bind):
 a=np.array(a);b=np.array(b)
 for i in range(count):
  t=(i+.5)/count;c=(1-t)*a+t*b+[0,sag*4*t*(1-t),0];ax=norm(b-a+[0,4*sag*(1-2*t),0]);v=norm(np.cross(ax,[0,0,1.] if i%2==0 else [0,1.,0]));rr=np.linalg.norm(b-a)/count*.56;ring(n,c,ax,v,rr,max(1.1,rr*.55),max(.45,rr*.18),bind,iron,12)
def boot(c,r,b):
 x,y,d=c
 for j in range(3):
  dx=(j-1)*r*.52;p=np.array((x+dx,y,d));sz=r*.22;pts=[p+[sx*sz,sy*r*.19,dz*r*.66] for sx,sy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
  for k in (0,1,4,5):pts[k][1]-=r*.20 if k>=4 else 0
  section_geom(pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],b,paint)
