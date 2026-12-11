exec(compile((w/'veil-shapes.py').read_text(encoding='utf-8-sig'),'coast','exec'))
bone('pelvis',(214,353,2),(202,296,1));bone('spine',(201,299,0),(169,164,0),'pelvis');bone('neck',(160,168,0),(140,105,-5),'spine');bone('skull',(140,105,-5),(120,78,-11),'neck');bone('village',(196,263,15),(192,143,21),'spine')
arms=[[(128,178,-10),(92,278,-24),(48,373,-38),(39,413,-42)],[(271,215,24),(307,276,38),(341,351,22),(363,395,5)]]
legs=[[(157,327,0),(116,433,-23),(166,508,-34),(111,578,-63)],[(261,346,16),(272,441,36),(292,516,47),(305,560,29)]]
A=[makechain(f'arm.{i}',p,'spine') for i,p in enumerate(arms)];L=[makechain(f'leg.{i}',p,'pelvis') for i,p in enumerate(legs)]
rooms=[]
for row,(y,count,cx,rad) in enumerate([(143,3,196,9),(167,5,211,10),(192,5,218,11),(217,5,220,10),(242,5,220,10),(267,1,214,11)]):
 for j in range(count):
  x=cx+(j-(count-1)*.5)*rad*2.17;d=-27-6*np.cos((j-(count-1)*.5)*.72)+4*row;rooms.append((x,y+3*np.sin(j*.9),d,rad,row))
for row in range(6):bone(f'lights.{row}',(211,260-row*17,-33),(212,244-row*17,-33),'village')
for i in range(2):
 for j in range(4):
  p=np.array(arms[i][-1]);sgn=-1 if i==0 else 1;root=p+[sgn*(j-1.4)*4,0,j*2];tip=root+[sgn*(17+(j-1.4)*5),35+5*j,-7];bone(f'claw.{i}.{j}',root,tip,A[i][-1])
setup()
ball((209,318,2),(47,54,29),'pelvis');fib('Athletic bent trunk',[(214,335,8),(197,274,4),(173,212,2),(156,162,-3)],[39,38,51,24],'spine',paint,23,7,.82);limb([(153,176,0),(146,136,0),(138,105,-5)],['neck','neck'],[19,16,14])
# The mask is one swept, three-dimensional avian wedge with two open luminous eyes.
fib('Diving mask',[(108,145,-22),(112,116,-22),(126,90,-15),(151,72,1),(162,48,12)],[.18,8,19,20,.2],'skull',paint,19,6,.78,.08)
for j in range(6):
 p=(118+6*j,97-j*2,-13+j*4);shoot([p,(p[0]+6,73-j*2,p[2]+5),(p[0]+15,46-j*3,p[2]+8),(p[0]+23,26-j*1.7,p[2]+12)],4.8,'skull',paint,2)
for x,y in ((115,104),(145,100)):
 q=(x,y,-24);ball(q,(3.3,5.5,2.7),'skull',glint);ring('Ocular ridge',q,(1,0,0),(0,1,0),4.4,7,.87,'skull',weed,17)
for i,(p,bs) in enumerate(zip(arms,A)):
 limb(p,bs,[18 if not i else 15,13,7,5]);q=np.array(p[0]);ball(q,(25,24,18),bs[0]);q=np.array(p[1]);fib('Shingled elbow guard',[q+[2,-9,-4],q,q+[-3 if not i else 6,31,-2]],[14,15,6],bs[1],paint,14,4)
 for j in range(4):
  q=np.array(p[-1]);sgn=-1 if not i else 1;q=q+[sgn*(j-1.4)*4,0,j*2];key=f'claw.{i}.{j}';fib('Reefwife finger',[q,q+[sgn*8,11,-5],q+[sgn*(16+j*3),30+j*2,-8],q+[sgn*(14+j*4),42+j*3,-5]],[3.2,3,1.8,.12],key,paint,9,5)
for i,(p,bs) in enumerate(zip(legs,L)):
 limb(p,bs,[22,16,11,8]);webfoot(p[-1],65 if not i else 61,44,bs[-1])
 for j in (0,1):q=np.array(p[j+1]);ball(q,(14,12,12),bs[j+1],paint)
# Genuine recessed coral houses. Curved reveals frame a back wall and lit windows on each separate terrace.
def house(x,y,d,r,b,light):
 c=np.array((x,y,d));ds=14+r*.4;front=[]
 for t in np.linspace(0,np.pi,9):front.append(c+[r*np.cos(t),-r*1.1*np.sin(t),0])
 front+=[c+[-r,r*.63,0],c+[r,r*.63,0]];outer=[c+(q-c)*1.26 for q in front];back=[q+[0,0,ds] for q in front];n=len(front);section_geom(outer+front+back,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[(n+j,n+(j+1)%n,2*n+(j+1)%n,2*n+j) for j in range(n)]+[tuple(range(2*n,3*n))],b,paint)
 for j in range(8):fib('Calcified arch voussoir',[front[j],front[j+1]],[1.4,1.4],b,reef,6,1)
 ball(c+[0,-.10*r,ds-1.7],(r*.54,r*.77,2.6),light,glint);fib('Window mullion',[c+[0,-r*.81,ds-4.5],c+[0,r*.6,ds-4.5]],[.76,.8],b,weed,6,1)
for x,y,d,r,row in rooms:
 bind='village';house(x,y,d,r,bind,f'lights.{row}')
 for sign in (-1,1):
  base=np.array((x+sign*r*1.05,y+r*.62,d+1));fib('Branching jamb',[base,base+[sign*r*.16,-r*.93,-1],base+[-sign*r*.40,-r*1.75,2],base+[-sign*r*.93,-r*2.08,4]],[1.6,2.0,1.8,.4],bind,paint,8,4)
 # Vaulted roofs extend back over the shoulder and climb in depth.
 length=26+(5-row)*3
 for j in range(6):
  t0=j*np.pi/6;t1=(j+1)*np.pi/6;verts=[(x+r*1.21*np.cos(t),y-r*1.35*np.sin(t)+dy,d+dz) for dz,dy in [(2,0),(length*.55,-4),(length,-1)] for t in (t0,t1)];section_geom(verts,[(0,1,3,2),(2,3,5,4)],bind,paint)
 if row in (0,2,4):shoot([(x,y-8,d+length),(x+2,y-18,d+length+2),(x+4,y-25,d+length+4)],1.4,bind,reef,2)
for j in range(8):
 x=158+j*12;shoot([(x,257,25),(x-1,207,45),(x-5,161,47),(x-4,139+6*np.sin(j),41)],4,'village',paint,4)
for row in range(6):
 rr=[q for q in rooms if q[-1]==row];p=np.array(rr[0][:3]);q=np.array(rr[-1][:3]);p[0]-=12;q[0]+=12;fib('Independent terrace sill',[p+[0,8,1],(p+q)*.5+[0,12,0],q+[0,8,1]],[2.3,3.3,2.3],'village',paint,10,5)
for i in range(12):
 side=(-1)**i;x=210+side*(40+i*2);y=217+i*2;shoot([(x,y,10),(x+side*6,y-24,17),(x+side*4,y-62,22),(x+side*(2+i%4),y-99,28)],4.3,'village',paint,7)
for i,(x,y,r) in enumerate(((155,318,15),(206,333,11),(256,333,12),(301,347,12),(227,370,17),(276,370,15),(247,405,13),(290,405,11))):
 b='pelvis';q=np.array((x,y,-19+(i%2)*7));ball(q+[0,1,10],(r*1.4,r*1.58,r*1.4),b,paint);house(x,y,-27+(i%2)*7,r,b,b)
for j in range(21):
 x=142+j*7.4;y=345+39*np.sin((j/21)*np.pi);q=np.array((x,y,12*np.sin(j*.7)));fib('Hanging reef skirt',[q,q+[2,18,-1],q+[5*np.sin(j),42+9*j%21,0],q+[3*np.sin(j*.65),48+26*np.cos(j*1.3)**2+20*np.sin(j*.15),2]],[4.1,4,2.1,.12],'pelvis',paint,9,5)
finish_meshes();tests=[(n,n,'pelvis') for n in ['skull','village']+[f'lights.{i}' for i in range(6)]+[n for bs in A+L for n in bs]+[f'claw.{i}.{j}' for i in range(2) for j in range(4)]]
def inspect():
 levels=[]
 for i in range(6):
  k=f'lights.{i}';b=rig.pose.bones[k];b.location.z=.076;d=np.linalg.norm(coords()-rest,axis=1);mv=float(max(d[gs==k]));st=float(max(d[gs==f'lights.{(i+1)%6}']));assert mv>.07 and st<1e-5;levels.append(mv);b.location.z=0
 return evidence(dict(reefWindows=len(rooms),sixWindowCues=levels,freeShoulderMotion=independent([A[0][0],A[1][0]],'village'),gait=independent([L[0][1],L[1][1]],'pelvis')))

