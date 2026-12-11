pillowlinen=mapped('Faded cushion linen',.9);pig=pillowlinen.node_tree.nodes.get('Principled BSDF');pig.inputs['Sheen Weight'].default_value=.22
bone('waist',(371,271,4),(367,209,2));bone('mantle',(367,212,2),(368,151,4),'waist')
bone('hood',(368,157,5),(366,106,7),'mantle')
for side,sign in [('L',-1),('R',1)]:
 bone('sleeve.'+side,(369+38*sign,164,10),(362+66*sign,222,-7),'mantle');bone('cuff.'+side,(362+63*sign,205,-6),(362+72*sign,234,-12),'sleeve.'+side)
for j in range(6):bone('hem.'+str(j),(369+(j-2.5)*9,253,7),(371+(j-2.5)*23,420,4+(j%2)*9),'waist')
beds=[];left=[((258,65),(307,110),(18,-7)),((170,104),(249,141),(13,-13)),((116,165),(209,186),(10,-12)),((83,236),(195,222),(4,-17)),((82,314),(201,275),(-8,-15)),((145,390),(249,329),(-23,-14))]
for side in ['L','R']:
 sign=-1 if side=='L' else 1
 for j,(head,foot,width) in enumerate(left):
  def mirror(xy):return (xy[0] if side=='L' else 749-xy[0],xy[1]+(j-2)*.9*(side=='R'))
  fanDepth=[-46,-13,32,62,38,-24][j]*(1 if side=='L' else -.78);H0=np.array([*mirror(head),11+fanDepth]);F=np.array([*mirror(foot),9+fanDepth*.46]);width=np.array([width[0]*(1 if side=='L' else -1),width[1],15.6]);rad=F-H0
  n=f'bed.{side}.{j}';arm=f'strut.{side}.{j}';port=np.array([369+sign*35,175+j*13,8+j*1.2]);rail=F+rad*.028
  bone(arm,port,rail,'mantle' if j<3 else 'waist');bone(n,rail,H0,arm);bone(n+'.pillow',H0+.12*rad,H0+.29*rad,n);beds.append((side,j,H0,F,width,port,arm,n))
setup()
iron=mat('Hand-forged bed iron',(.073,.069,.049),.69,.39);lin=cloth;patch=(357,288,6,14);seam=mat('Mattress piping',(.181,.156,.095),.18,.68);bron=mat('Aged iron finial',(.137,.113,.066),.55,.48)
# Single worn central linen vestment, open at hem and neck. Fold profiles can flutter independently.
sections=[(143,15,11),(155,28,15),(171,42,21),(195,43,23),(220,34,21),(246,32,18),(276,37,21),(310,42,24),(354,49,25),(390,57,28),(417,69,30),(435,101,31)]
N=96;pts=[];fs=[];groups=[]
for j,(y,rx,rz) in enumerate(sections):
 drop=(y-143)/292
 for k,theta in enumerate(np.arange(N)*math.tau/N):
  d=1+(0.046+.11*drop)*np.cos(13*theta+drop*1.4)+.04*np.sin(7*theta-drop*2)
  x=369+rx*d*np.cos(theta);z=6+rz*d*np.sin(theta);yy=y+5.4*drop**3*np.sin(11*theta)+2.8*np.cos(5*theta)*drop**2
  pts.append((x,yy,z));groups.append('mantle' if j<5 else ('waist' if j<7 else 'hem.'+str(int(np.clip((x-288)/162*6,0,5)))))
  if j:
   n=j*N+k;kn=(k+1)%N;fs.append(((j-1)*N+k,(j-1)*N+kn,j*N+kn,n))
add(pts,fs,groups,lin)
# Narrow stole and hanging inner strips give the front surface the source's ragged vertical folds.
for k in range(15):
 x=331+k*5.3;depth=-14+(abs(x-368)/40)*8;yy=220+2.4*np.cos(k)
 p=np.array([x,yy,depth]);target=np.array([x+(x-368)*.67,420+15*np.sin(k*.81),depth-5]);vs=[];fl=[]
 for j,t in enumerate(np.linspace(0,1,17)):
  q=p*(1-t)+target*t+[2*np.sin(t*8+k),0,3*np.sin(t*6+k*.81)]
  for sign in [-1,1]:vs.append(q+[sign*(2.1+3*t),0,sign*.5])
  if j:fl.append((2*j-2,2*j-1,2*j+1,2*j))
 add(vs,fl,'hem.'+str(min(5,int(k/15*6))),cloth)
# A hood rather than a head: the front hem is a ring around an empty face and its mouth leads to black lining.
N=48;vs=[];fs=[]
for x,y,rx,ry,z in [(362,132,12,22,-17),(362,131,16,25,-18),(365,128,20,30,-11),(367,123,23,32,1),(370,122,21,29,12),(372,123,16,24,20),(372,124,7,15,25)]:
 for a in np.arange(N)*math.tau/N:vs.append((x+rx*np.cos(a),y+ry*np.sin(a),z+1.2*np.cos(3*a)))
for j in range(6):
 for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
add(vs,fs,'hood',cloth);add(vs[-N:],[tuple(range(N))],'hood',cloth,(379,119,5,10));cap=[(362+11.9*np.cos(a),132+22*np.sin(a),-17) for a in np.arange(N)*math.tau/N];back=[(363+12*np.cos(a),131+22*np.sin(a),2) for a in np.arange(N)*math.tau/N]
add(cap+back,[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]+[tuple(range(N,2*N))],'hood',pitch)
for side,s in [('L',-1),('R',1)]:
 p=np.array([369+s*32,158,12]);q=np.array([363+70*s,220,-14]);axis=q-p
 # Sleeves widen toward the wrist and end in hollow cuffs with an inset lining.
 for k in range(12):
  a=k*math.tau/12;b=(k+1)*math.tau/12;vs=[]
  for t,r in [(0,11),(.35,13),(.65,15),(.85,16.5),(1,17)]:
   c=p+t*axis
   for v in [a,b]:vs.append(c+[r*.56*np.cos(v),r*1.2*np.sin(v),r*.78*np.cos(v)])
  add(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)],'sleeve.'+side,cloth)
 for k in range(32):
  pts=[]
  for c,r in [(q,16.8),(q+[0,0,2.4],13.5),(q+[0,0,10],12.6)]:
   for v in [k*math.tau/32,(k+1)*math.tau/32]:pts.append(c+[r*.58*np.cos(v),r*1.2*np.sin(v),r*.24*np.cos(v)])
  add(pts,[(0,1,3,2),(2,3,5,4)],'cuff.'+side,cloth if k%6 else grime)
# Twelve beds sit on forks with a short central hinge under the footboard; mattresses have exposed bottom rails.
for side,j,H0,F,width,port,arm,n in beds:
 D=F-H0;mirror=1 if side=='L' else -1;corner=lambda t,s,h:H0+t*D+s*width+np.array([0,-h,0])
 for s in [-1,1]:
  attach=port+[s*1.4,0,s*2];end=corner(.96,.63*s,-3.2);beam(attach,end,1.35,.99,arm,iron);beam(attach+[0,4,0],end+[0,3,0],.9,.78,arm,metal)
  beam(corner(0,s,-1),corner(1,s,-1),1.56,1.38,n,iron);beam(corner(.02,s,-5),corner(.98,s,-5),1.06,1.07,n,metal)
  for t in [0,1]:
   c=corner(t,s,0);p=corner(t,s,16 if t==0 else 10);beam(c+[0,5.6,0],p,1.48,1.12,n,iron)
   ell(p,(2,2.4,2),n,bron,N=9,L=5)
 for t in [0,1]:
  for h in [1.8,8 if t==0 else 5]:
   beam(corner(t,-1,h),corner(t,1,h),1.12,1.12,n,iron)
  for s in np.linspace(-.75,.75,5):beam(corner(t,s,.9),corner(t,s,8 if t==0 else 5),.52,.53,n,iron)
 for t in np.linspace(.07,.93,8):beam(corner(t,-.96,-3),corner(t,.96,-3),.73,.73,n,metal)
 # Broken linen quilting but a complete, thick mattress for each unit.
 vs=[];fs=[];R=11;C=6
 for r,t in enumerate(np.linspace(.025,.975,R)):
  for c,s in enumerate(np.linspace(-.93,.93,C)):
   height=4.1+1.55*np.sin(np.pi*t)*np.cos(s*np.pi/2)+.78*np.sin(c*2.3+r*1.7)
   vs.append(corner(t,s,height))
   if r and c:
    z=r*C+c;fs.append((z-C-1,z-C,z,z-1))
 add(vs,fs,n,cloth)
 for s in [-.93,.93]:
  for t0,t1 in zip(np.linspace(.025,.975,8)[:-1],np.linspace(.025,.975,8)[1:]):
   quad([corner(t0,s,-1),corner(t1,s,-1),corner(t1,s,3.9),corner(t0,s,3.9)],n,cloth);beam(corner(t0,s,3.9),corner(t1,s,3.9),.58,.58,n,seam,N=6)
 for t in [.025,.975]:quad([corner(t,-.93,-1),corner(t,.93,-1),corner(t,.93,4.1),corner(t,-.93,4.1)],n,cloth)
 # One stuffed linen pillow, with a seam and a subtly inward-facing top crown.
 pk=n+'.pillow';pvs=[];pfs=[];NX=8;NY=9
 for r,t0 in enumerate(np.linspace(.06,.30,NX)):
  for c,s in enumerate(np.linspace(-.68,.68,NY)):
   t=(t0-.06)/.24;z=8.1+5.1*np.sin(np.pi*t)**.67*np.cos(s/.68*np.pi/2)**.62
   pvs.append(corner(t0+.018*s,s,z))
   if r and c:
    h=r*NY+c;pfs.append((h-NY-1,h-NY,h,h-1))
 add(pvs,pfs,pk,pillowlinen,(281,72,7.8,4.0))
 for s in [-.68,.68]:quad([corner(.06+.018*s,s,5.2),corner(.30+.018*s,s,5.2),corner(.30+.018*s,s,8.1),corner(.06+.018*s,s,8.1)],pk,pillowlinen,(281,72,7,3.5))
 for t in [.06,.30]:quad([corner(t-.012,-.68,5.2),corner(t+.012,.68,5.2),corner(t+.012,.68,8.1),corner(t-.012,-.68,8.1)],pk,pillowlinen,(281,72,7,3.5))
 for s in [-.68,.68]:beam(corner(.06+.018*s,s,8.1),corner(.30+.018*s,s,8.1),.55,.55,pk,seam,N=6)
tests=[('hood','hood','waist')]+[(n,n,'waist') for s,j,h,f,ww,p,a,n in beds]+[(a,n,'waist') for s,j,h,f,ww,p,a,n in beds]+[(n+'.pillow',n+'.pillow','waist') for s,j,h,f,ww,p,a,n in beds if j in (0,4)]
def inspect():
 depth=first(362,132);assert depth is not None and depth*220/240>0,depth
 return {'distinctBeds':len(beds),'pillows':len(beds),'separateHinges':len(beds),'hoodDepthToLining':float(depth*220/240+17.0)}



