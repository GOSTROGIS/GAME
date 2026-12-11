exec(compile((w/'veil-shapes.py').read_text(encoding='utf-8-sig'),'coast','exec'))
path=[(124,225,-52),(182,215,-35),(249,202,-14),(320,195,5),(388,192,23),(452,185,45),(505,166,68),(547,142,83)]
rads=[58,69,63,54,43,36,28,10];B=makechain('swim',path,None);bone('mouth',(132,224,-48),(108,228,-67),B[0]);bone('pearl',(117,224,-68),(99,230,-80),'mouth');bone('water',(314,205,0),(324,120,0));setup()
for i,(a,b) in enumerate(zip(path,path[1:])):
 a,b=np.array(a,float),np.array(b,float);dv=b-a;ax=norm(dv);u=norm(np.cross(ax,[0,0,1]));v=np.cross(ax,u);rr,rs=rads[i:i+2];bind=B[i];N=36;K=9;vs=[]
 for k in range(K+1):
  t=k/K;r=rr*(1-t)+rs*t
  for h in np.arange(N)*math.tau/N:
   c=a+t*dv;vs.append(c+(u*np.cos(h)+v*np.sin(h))*r*(1+.035*np.sin(3*h+t))*np.array((1,.94,1)))
 section_geom(vs,[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(K) for j in range(N)],bind,paint)
 for t in (.08,.56):
  c=a+t*dv;r=rr*(1-t)+rs*t;ring('Folded hide',c,u,v,r,r,.95,bind,weed)
 for j in range(9):
  t=(j*.28)%1;h=j*.96+i*.4;c=a+t*dv;rrr=(rr*(1-t)+rs*t);q=c+rrr*(u*np.cos(h)+v*np.sin(h));fib('Skin barb',[q,q+[1,-2,1],q+[5,-4,2]],[1.2,.9,.12],bind,paint,6,2)
 if i in (2,3,4):
  q=(a+b)*.5-v*(rr+rs)*.48
  ball(q,(6,8,4),bind,glint);ring('Bright flank scale',q,(1,0,0),(0,1,0),7,9,1.7,bind,weed)
tail=np.array(path[-1]);fib('Fine taper',[tail-[4,-2,0],tail,tail+[4,-3,2],tail+[6,-6,2]],[10.2,9,5,.25],B[-1],paint,16,4,.94,.05)
c=np.array((112,227,-68));U=norm((.65,-.13,-.75));V=norm((.04,.986,-.15));ax=norm(np.cross(U,V))
angles=np.arange(48)*math.tau/48;vs=[c+ax*(rr-40)*.45+rr*(.94*U*np.cos(t)+V*np.sin(t)) for rr in (18,30,40,53,61) for t in angles];section_geom(vs,[(k*48+j,k*48+(j+1)%48,(k+1)*48+(j+1)%48,(k+1)*48+j) for k in range(4) for j in range(48)],'mouth',weed)
for rr in (19,30,40,53,61):
 ring('Concentric lip',c+ax*((rr-40)*.45),U,V,rr*.94,rr,3.2 if rr>35 else 2.3,'mouth',paint,45)
for rad,N in ((31,24),(42,31),(54,35)):
 for k in range(N):
  t=k*math.tau/N;v=U*np.cos(t)+V*np.sin(t);p=c+v*rad+ax*((rad-40)*.45);q=p-v*(8 if rad<50 else 5)+ax*6;fib('Inward-facing denticle',[p,p+ax*3,q],[1.75,1.3,.13],'mouth',reef,7,3)
pearl=mat('Nacre',(.53,.65,.62),.53,.24);q=c+ax*2;ball(q,(17,23,21),'pearl',pearl);ball(q+[0,0,-18],(6,7,2),'pearl',brine);ball(q+[-3,-7,-17],(2.5,2.5,2),'pearl',glint)
corners=np.array([(204,38,40),(395,84,-66),(420,359,-71),(242,297,52)],float);center=np.array((316,197,1));N=60;inside=[];outside=[]
for j in range(N):
 t=j/N*4;i=int(t);f=t-i;outp=corners[i]*(1-f)+corners[(i+1)%4]*f;vec=outp-center;m=max(1e-6,np.linalg.norm([vec[0]/49,vec[1]/72,vec[2]/57]));inside.append(center+vec/m);outside.append(outp)
section_geom(outside+inside,[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],'water',glass)
for j in range(0,N,3):fib('Thin-water reflection',[outside[j],inside[j]],[.63,.14],'water',brine,5,1)
for i in range(4):fib('Wet surface edge',[corners[i],corners[(i+1)%4]],[1.05,.78],'water',brine,6,1)
finish_meshes();tests=[(n,n,'water') for n in B+['mouth','pearl']]
def inspect():
 d=independent(B[1:]+['mouth','pearl'],'water');b=rig.pose.bones['water'];b.location.y=.18;dd=np.linalg.norm(coords()-rest,axis=1);st=float(max(dd[gs=='pearl']));assert max(dd[gs=='water'])>.17 and st<1e-5;b.location.y=0;return evidence(dict(swimAndPearlControls=d,independentMembraneTravel=.18,pearldrift=st,inwardDenticles=90,openMembraneAperture=True))

