exec(compile((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'),'Reed workshop','exec'))
reed=mat('Pale dried rush',(.195,.148,.094),.17,.67);peat=mat('Black peaty braid',(.042,.039,.024),.11,.78);cordmat=mat('Tied hemp',(.169,.127,.078),.14,.70);podmat=mat('Dried pod skin',(.114,.104,.063),.20,.62);green=mat('Marshlight',(.124,.186,.065),.15,.53);pb=green.node_tree.nodes.get('Principled BSDF');pb.inputs['Emission Color'].default_value=(.18,.38,.08,1);pb.inputs['Emission Strength'].default_value=.78
def basket_ring(c,rx,rz,bind,r=1.5,material=cordmat):
 x,y,d=c;t=np.linspace(0,math.tau,33);pp=[(x+rx*np.cos(a),y+rz*.20*np.sin(a),d+rz*np.sin(a)) for a in t];fib('Wound binding',pp,[r]*len(pp),bind,material,7,2)
def bundle(ps,rs,b,number=8,bodymat=paint):
 pts,rr,u,v=fib('Core of bound rushes',ps,rs,b,bodymat,15,5,.83,.12);N=len(pts)
 for k in range(number):
  ang=k*math.tau/number+np.linspace(-.15,.3,N)+.12*np.sin(np.arange(N)*.23+k);pp=pts+rr[:,None]*(u*np.cos(ang)[:,None]+v*.80*np.sin(ang)[:,None]);sel=np.unique(np.linspace(0,N-1,min(8,N)).astype(int));width=rr[sel]*(.13+.05*(k%3));fib('Reed stave',pp[sel],width,b,reed if k%6==0 else paint,7,4)
 for j in sorted(set([int(N*.12),int(N*.79)])):
  for h in (-1.4,1.2):
   pp=[pts[j]+(u[j]*np.cos(t)+v[j]*.84*np.sin(t))*(rr[j]*1.13)+np.array((0,h,0)) for t in np.linspace(0,math.tau,28)];fib('Cord knot',pp,[max(.75,rr[j]*.10)]*len(pp),b,cordmat,6,2)
def ribbon(ps,rs,b,material=paint,seed=1):
 pts,rr,u,v=frames_local(ps,rs);verts=[];faces=[];N=5
 for j,(p,r) in enumerate(zip(pts,rr)):
  for k in range(N):
   s=k*.5-1;verts.append(p+r*(u[j]*s+v[j]*(.24*np.cos(s*3+seed*1.3)+.07*np.sin(j*.2))))
 for j in range(len(pts)-1):
  for k in range(N-1):n=j*N+k;faces.append((n,n+1,n+1+N,n+N))
 section_geom(verts,faces,b,material)
def frames_local(ps,rs):
 pts=spline(ps,5);rr=np.interp(np.arange(len(pts)),np.linspace(0,len(pts)-1,len(rs)),rs);dr=np.gradient(pts,axis=0);dr/=np.linalg.norm(dr,axis=1)[:,None];u=np.cross(dr,np.array([0.,0.,1.]));u/=np.maximum(np.linalg.norm(u,axis=1)[:,None],.001);v=np.cross(dr,u);return pts,rr,u,v
def ell(c,rad,b,m=paint):
 x,y,d=c;rx,ry,rz=rad;N=14;L=10;vv=[(x+rx*np.sin(np.pi*j/L)*np.cos(i*math.tau/N),y+ry*np.cos(np.pi*j/L),d+rz*np.sin(np.pi*j/L)*np.sin(i*math.tau/N)) for j in range(L+1) for i in range(N)];ff=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(L) for i in range(N)];section_geom(vv,ff,b,m)
def pendant(st,ed,r,b):
 a=np.array(st);c=np.array(ed);fib('Suspension cord',[a,.5*a+.5*c+[1,0,1],c],[.73,.52,.85],b,cordmat,6,3);ell(c+[0,r*1.2,0],(r,r*1.35,r*.75),b,paint)
 for i in range(5):
  t=math.tau*i/5;fib('Pod vein',[c,c+[r*np.cos(t),r,r*.75*np.sin(t)],c+[.55*r*np.cos(t),1.85*r,.55*r*np.sin(t)],c+[0,2.6*r,0]],[.7,.69,.56,.2],b,cordmat,5,3)
def limbs_and_robe(config):
 pelvis,neck,shoulders,arms,legs=config
 bone('pelvis',pelvis,tuple(np.array(pelvis)+[0,-32,0]));bone('chest',pelvis,neck,'pelvis')
 aa=[];ll=[]
 for i,p in enumerate(arms):aa.append(makechain('arm.'+str(i),p,'chest'))
 for i,p in enumerate(legs):ll.append(makechain('leg.'+str(i),p,'pelvis'))
 for i in range(8):
  a=math.tau*i/8;x,y,d=pelvis;bone('hem.'+str(i),(x+22*np.cos(a),y,d+15*np.sin(a)),(x+38*np.cos(a),y+115,d+22*np.sin(a)),'pelvis')
 return aa,ll
def dress(config,aa,ll,hem=570,skirt=83):
 pelvis,neck,shoulders,arms,legs=config;x,y,d=pelvis;nx,ny,nd=neck
 for j in range(3):basket_ring((x,y+j*3,d),25-j*.4,18-j*.3,'pelvis',1.6,cordmat)
 for i,ps in enumerate(arms):
  for j,key in enumerate(aa[i]):
   a,b=np.array(ps[j]),np.array(ps[j+1]);r=(9.8,7.4,4.7)[min(j,2)];bundle([a,(a+b)*.5+[0,0,1],b],[r,r*.96,r*.66],key)
 for i,ps in enumerate(legs):
  for j,key in enumerate(ll[i]):
   a,b=np.array(ps[j]),np.array(ps[j+1]);r=(13,10.1,6.1)[min(j,2)];bundle([a,(a+b)*.5+[1,0,1],b],[r,.88*r,.65*r],key)
  c=np.array(ps[-1]);sg=(-1,1)[i]
  for k in range(4):
   tt=(k-1.5)*6;fib('Split reed toe',[c,c+[tt*.58,11,tt*.43],c+[sg*8+tt,23+(k%2)*3,-8+tt*.61],c+[sg*12+tt*1.3,31,-14+tt*.73]],[3.9,3,1.4,.2],ll[i][-1],paint,8,4)
 for k in range(24):
  t=k*math.tau/24;cx=np.cos(t);sz=np.sin(t);q0=np.array((nx+14*cx,ny,nd+11*sz));q1=np.array((nx+34*cx,ny+34,nd+19*sz));q2=np.array((x+22*cx,y-33,d+15*sz));q3=np.array((x+24*cx,y+4,d+17*sz));fib('Woven chest stave',[q0,q1,q2,q3],[2.7,3.7,2.1,2.0],'chest',paint,8,4)
 # Strands fan from the collar into each arm socket, supporting the shoulder cap and outer cloak.
 for i,(sx,sy,sd) in enumerate(shoulders):
  sg=(-1,1)[i];ap=np.array(arms[i][0])
  for j in range(11):
   q0=np.array((nx+sg*7,ny+2+j*.72,nd+(j-5)*1.65));q1=.52*q0+.48*ap+[0,-5,sg*2];q2=ap+[sg*(2+j%4),8+(j%3)*3,(j-5)*1.25]
   fib('Shoulder girdle', [q0,q1,q2],[2.1,3.4,2.3],'chest',paint,8,4)
  for j in range(8):
   q0=ap+[sg*1.5,0,(j-4)*1.8];q1=ap+[sg*(7+j%3),8+j,(j-4)*1.8];q2=ap+[sg*(10+j%4),25+j*1.6,(j-4)*2]
   ribbon([q0,q1,q2],[4.2,5,.12],aa[i][0],paint,j)
 for i,(sx,sy,sd) in enumerate(shoulders):
  sg=(-1,1)[i]
  for j in range(13):
   rr=rng.uniform(14,32);q0=(sx+(j%4)*1.5,sy+(j%5)-4,sd+(j-6));q1=(sx+sg*rr*.46,sy-2+j*.63,sd+(j-6)*1.2);q2=(sx+sg*rr,sy+8+j*.9,sd+j-6);ribbon([q0,q1,q2],[2.8,3.8,.12],aa[i][0],paint,j)
 for k in range(48):
  t=k*math.tau/48;sg=np.cos(t);sz=np.sin(t);ang=t+.22*np.sin(t*3);end=hem+rng.uniform(-32,22)
  if sz<-.23:end-=rng.uniform(25,82)
  if sz<-.41 and abs(sg)<.80:continue
  q0=np.array((x+24*sg,y-8,d+17*sz));q1=np.array((x+39*np.cos(ang),y+49,d+21*np.sin(ang)));q2=np.array((x+skirt*.69*sg+5*np.sin(k),(end+y)*.52,d+35*sz+3*np.cos(k)));q3=np.array((x+skirt*sg,end,d+40*sz));q4=q3+[sg*rng.uniform(3,12),rng.uniform(5,20),sz*7]
  key='hem.'+str(int(k/6));ribbon([q0,q1,q2,q3,q4],[5,5.5,4.8,2.9,.09],key,paint,k)
  if k%2==0:fib('Trailing reed',[q0+[2,0,1],q1+[2,0,1],q2,q3,q4],[1.6,1.5,1.15,.7,.08],key,peat,6)
def claw(wrist,tips,b):
 a=np.array(wrist)
 for i,end in enumerate(tips):
  q=np.array(end);dif=q-a;side=i-(len(tips)-1)/2;p1=a+.27*dif+[side*2,-1,side*1.5];p2=a+.63*dif+[side*3,5,side*1.8];fib('Jointed reed digit',[a,p1,p2,q],[3.5,3.0,1.9,.14],b,paint,8,5)


