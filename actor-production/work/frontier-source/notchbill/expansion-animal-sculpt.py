def muscle(path,rads,key,mm=paint,hair=0,N=26):
 """An elliptical loft with changing cross-section and a continuous tangent frame."""
 ps=spline(path,5);count=len(ps);val=np.arange(count);axis=np.gradient(ps,axis=0);axis/=np.maximum(1e-7,np.linalg.norm(axis,axis=1))[:,None];uu=np.cross(axis,[0,0,1]);uu/=np.maximum(1e-7,np.linalg.norm(uu,axis=1))[:,None];vv=np.cross(axis,uu)
 rr=np.array(rads,float);r1=np.interp(val,np.linspace(0,count-1,len(rr)),rr[:,0]);r2=np.interp(val,np.linspace(0,count-1,len(rr)),rr[:,1]);pts=[]
 for i,c in enumerate(ps):
  for a in np.arange(N)*math.tau/N:
   rip=1+.022*np.sin(3*a+.035*i)+.013*np.sin(7*a-.095*i);pts.append(c+rip*(uu[i]*np.cos(a)*r1[i]+vv[i]*np.sin(a)*r2[i]))
 faces=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(count-1) for j in range(N)];faces.extend([tuple(reversed(range(N))),tuple(range((count-1)*N,count*N))]);section_geom(pts,faces,key,mm)
 if hair:
  for _ in range(hair):
   i=int(rng.integers(1,count-1));a=rng.uniform(0,math.tau);n=norm(uu[i]*np.cos(a)+vv[i]*np.sin(a));c=ps[i]+uu[i]*np.cos(a)*r1[i]+vv[i]*np.sin(a)*r2[i];length=rng.uniform(2.3,9.8);width=length*rng.uniform(.09,.16);tangent=axis[i]*rng.uniform(-.3,.3)+[rng.uniform(-.34,.34),.92,.14];tip=c+length*(n*.31+tangent);s=norm(np.cross(n,tangent))*width
   section_geom([c-s,c+s,(c+tip)*.5+n*.6,tip],[(0,1,2),(1,3,2),(2,3,0)],key,mm)
def hooves(p,key,rad=9):
 q=np.array(p,float)
 for s in (-1,1):
  a=q+[s*rad*.34,0,0];vs=[a+[dx*rad,dy*rad,dz*rad] for dx,dy,dz in [(-.29,-.95,.24),(.29,-.95,.26),(.36,-.24,-.92),(-.31,-.24,-.92),(-.29,.13,.44),(.32,.13,.44),(.39,.15,-1.22),(-.33,.15,-1.22)]];section_geom(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],key,paint)
def mammallegs(path,keyset,widths,fuzz=9):
 for i,(a,b) in enumerate(zip(path,path[1:])):
  a,b=np.array(a,float),np.array(b,float);dv=b-a;r1,r2=widths[i:i+2];muscle([a,a+dv*.29,a+dv*.73,b],[(r1,r1*.98),(r1*1.05,r1*.92),(r2*1.10,r2*1.03),(r2,r2)],keyset[i],hair=fuzz,N=18)
  if i:ball(a,(r1*1.01,r1*1.10,r1*.94),keyset[i],paint)
def thinEar(path,widths,key):
 P=spline(path,5);widths=np.interp(np.arange(len(P)),np.linspace(0,len(P)-1,len(widths)),widths);vertices=[]
 for i,(q,r) in enumerate(zip(P,widths)):
  axis=norm(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);u=norm(np.cross(axis,[0,0,1]))
  for t in np.linspace(-1,1,9):vertices.append(q+t*r*u+[0,0,1.7*(1-t*t)])
 N=9;depth=2;back=np.array(vertices)+[0,0,depth];ff=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(len(P)-1) for j in range(N-1)];section_geom(vertices,ff,key,paint);section_geom(back,[f[::-1] for f in ff],key,paint)
 for j in [0,8]:fib('Rolled ear edge',np.array(vertices)[j::N],np.maximum(.14,widths*.09),key,paint,7,1)
def lanternFlame(q,size,key):
 q=np.array(q,float);fire=embermat('Burning rush '+key,(.88,.36,.045),(1,.27,.027),2.9);core=embermat('Pale hot core '+key,(.93,.73,.31),(1,.66,.14),2.4)
 fib('Thin flame',[q,q+[1,-.38*size,0],q+[1.3,-.68*size,0],q+[2.4,-size,0]],[size*.09,size*.22,size*.12,.05],key,fire,12,5,.67,.06)
 fib('Inner flame',[q+[0,0,-1],q+[0,-size*.22,-1.1],q+[1,-size*.53,-1]],[size*.06,size*.12,.05],key,core,9,4,.69)
