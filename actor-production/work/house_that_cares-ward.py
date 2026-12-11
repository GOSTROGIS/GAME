O=np.array([310,337,-58.]);U=np.array([269,27,152.]);V=np.array([-209,17,292.])
def P(u,v,h):return O+u*U+v*V+[0,-h,0]
tim=(409,274,2.7,21);lim=(462,221,5.5,7);sl=(368,87,9,5);sk=(292,395,4.4,5.1)
bone('house',P(.5,.5,-2),P(.5,.5,140))
bone('door',P(.116,0,18),P(.116,0,96),'house')
# Each wrist has an individual pivot; palms and flexing fingers are separate anatomy.
hands=[]
for side,count in [('front',18),('near',14),('back',18),('far',14)]:
 for row in range(3):
  for col in range(count):
   frac=(col+.46+.12*np.sin(col*2.6+row))/count;ins=.024+.072*row
   u,v={'front':(frac,ins),'near':(ins,frac),'back':(1-frac,1-ins),'far':(1-ins,1-frac)}[side]
   wrist=P(u,v,-5-row*1.3);reach=(.5+.5*np.sin(col*1.76+row*.57))*21+36+row*7;wrist[0]+=2*np.sin(col*2.1+row)
   xdir=np.sin(col*2.2+row)*.67+(-.24 if side=='near' else .05);d=-.46 if side=='front' else .37 if side=='back' else -.13
   knuckle=wrist+[xdir*reach*.48,reach*.55,d*reach*.40];fingertip=knuckle+[xdir*reach*.32,reach*.53,d*reach*.63]
   key=f'palm.{side}.{row}.{col}';bone(key,wrist,knuckle,'house');finger=key.replace('palm','curl');bone(finger,knuckle,fingertip,key)
   hands.append((key,finger,wrist,knuckle,fingertip,(6.55 if row==0 else 4.75)+.85*np.sin(col*1.25+row),side))
# Extra inner weight-bearing rows add hands under the middle of the building.
for i in range(12):
 a=P(.25+(i%4)*.16,.26+(i//4)*.21,-8);b0=a+[3*np.sin(i),24,-1];c=b0+[3,21,-4];k='palm.inner.'+str(i);f0='curl.inner.'+str(i);bone(k,a,b0,'house');bone(f0,b0,c,k);hands.append((k,f0,a,b0,c,4.3,'inner'))
lamps=[(111,248,79),(205,102,38),(271,272,-32),(514,112,-61),(552,295,-84),(607,403,-80),(86,383,95),(636,322,-66)]
anchors=[P(.04,.86,129),P(.18,.65,244),P(0,.16,129),P(.72,0,215),P(.91,0,119),P(1,0,15),P(0,.95,42),P(1,.08,99)]
lamps=[(x,y,anchor[2]-12) for (x,y,z),anchor in zip(lamps,anchors)]
for i,(x,y,z) in enumerate(lamps):bone('lamp.'+str(i),(x,y-31,z),(x,y,z),'house')
setup()
def panel(front,v0,v1,h0,h1,m,patch=None):
 quad([front(v0,h0),front(v1,h0),front(v1,h1),front(v0,h1)],'house',m,patch)
def floor(h,m):quad([P(0,0,h),P(1,0,h),P(1,1,h),P(0,1,h)],'house',m,tim)
for v in [0,1]:
 side=lambda u,h,v=v:P(u,v,h)
 # Three front wall panels leave the door aperture open; wall panel above door follows a pointed arch.
 housing=[(0,.116),(.275,1)] if v==0 else [(0,1)]
 for a,b0 in housing:panel(side,a,b0,8,151,plaster,None if v==0 else lim)
 if v==0:
  for a,b0 in zip(np.linspace(.116,.275,15)[:-1],np.linspace(.116,.275,15)[1:]):
   crown=lambda t:93+21*np.sin(np.clip((t-.116)/.159,0,1)*np.pi)**.63
   quad([side(a,crown(a)),side(b0,crown(b0)),side(b0,151),side(a,151)],'house',plaster)
 for i in range(13):
  t=i/12
  if v==0 and .116<t<.275:continue
  beam(side(t,7),side(t,151),2.1 if i%3 else 3.3,2.1 if i%3 else 3.3,'house',wood,tim,4)
 for h in [3,9,133,149]:beam(side(0,h),side(1,h),3.4,3.4,'house',wood,tim,4)
 # The front gable.
 mid=.477;peak=324 if v==0 else 285;vs=[side(0,151),side(1,151),side(mid,peak)];add(vs,[(0,1,2)],'house',plaster,None if v==0 else lim)
 for u in np.linspace(.04,.96,14):
  height=151+(peak-151)*(u/mid if u<mid else (1-u)/(1-mid))
  beam(side(u,151),side(u,height),2.55,2.30,'house',wood,tim,4)
 for a,b0 in [(0,mid),(1,mid)]:beam(side(a,151),side(b0,peak),3.5,3.1,'house',wood,tim,4)
for u in [0,1]:
 side=lambda v,h,u=u:P(u,v,h);panel(side,0,1,6,151,plaster,None if u==0 else lim)
 for i in range(12):beam(side(i/11,5),side(i/11,151),2.1,2.8,'house',wood,tim,4)
 for h in [3,9,102,142,151]:beam(side(0,h),side(1,h),3.4,3.1,'house',wood,tim,4)
 for i in [0,3,6,8]:beam(side(i/11,11),side((i+2)/11,100),2.2,2.4,'house',wood,tim,4)
floor(1,wood);floor(148,wood)
# Cut a real vaulted vestibule behind the door. Dark back wall is recessed 36 reference depth units.
a=.116;end=.275;archpts=[(a,9),(a,93)]+[(f,93+21*np.sin((f-a)/(end-a)*np.pi)**.63) for f in np.linspace(a,end,21)[1:-1]]+[(end,93),(end,9)]
dst=np.array([2.4,0,37.])
for (u1,h1),(u2,h2) in zip(archpts,archpts[1:]):
 aa=P(u1,0,h1);bb=P(u2,0,h2);quad([aa,bb,bb+dst,aa+dst],'house',grime);beam(aa,bb,1.55,1.55,'house',wood,tim)
p=[P(u,0,h)+dst for u,h in archpts];add(p,[tuple(range(len(p)))],'house',pitch)
aa=P(a,0,9);bb=P(end,0,9);quad([aa,bb,bb+dst,aa+dst],'house',wood,tim)
# Door is open inward on its left jamb, and has enough clearance to swing into the empty vestibule.
def doorpoint(t,h):
 hinge=P(a,0,h);wide=np.linalg.norm((end-a)*U);return hinge+np.array([wide*.14*t,27*(end-a)*t,wide*.90*t])
for i in range(7):
 t0=i/7;t1=(i+1)/7;h=lambda t:93+20*np.sin(t*np.pi)**.65
 quad([doorpoint(t0,10),doorpoint(t1,10),doorpoint(t1,h(t1)),doorpoint(t0,h(t0))],'door',wood,tim)
for h in [26,63]:beam(doorpoint(0,h),doorpoint(1,h),1.55,1.55,'door',metal)
for x in [.45,.65,.87]:
 side=lambda t,h:P(t,-.01,h)
 lo=x-.041;hi=x+.041
 panel(side,lo,hi,14,86,grime)
 for i in range(7):
  t=lo+(i+.5)/7*(hi-lo);height=79+7*np.sin(i/6*np.pi);beam(side(t,16),side(t,height),1.30,1.28,'house',wood,tim,5)
 for h in [14,58,78]:beam(side(lo,h),side(hi,h),1.5,1.5,'house',metal)
# Weathered shingles laid on both the near and far pitches. Rows offset, with slight color and thickness variation.
def slope(s,v,eave):
 u=eave+(.477-eave)*s;h=149+s*((324-39*v)-149);return P(u,v,h)
slates=[mat('Rain-dark slate '+str(j),(.022+.005*j,.024+.0042*j,.023+.0035*j),.035,.83) for j in range(6)]
for eave in [-.028,1.022]:
 for row in range(12):
  s0=row/12;s1=(row+1.11)/12;cuts=sorted(set([-.023,1.025]+[i/19+(.024 if row%2 else 0) for i in range(20) if -.023<i/19+(.024 if row%2 else 0)<1.025]))
  for i,(v0,v1) in enumerate(zip(cuts,cuts[1:])):
   offset=np.array([0,-.75-1.25*rng.random(),0]);points=[slope(s0,v0,eave)+offset,slope(s0,v1-.002,eave)+offset,slope(s1,v1-.002,eave),slope(s1,v0,eave)]
   quad(points,'house',roof if eave<0 else slates[(row*19+i*7+i//3)%6]);quad([points[0],points[1],points[1]+[0,1,0],points[0]+[0,1,0]],'house',grime)
 beam(slope(0,0,eave),slope(0,1,eave),3.8,3.8,'house',wood,tim)
beam(slope(1,0,0),slope(1,1,0),3.7,3.7,'house',wood,tim)
# The source's weatherboard dormer and its square masonry flue emerge from the roof.
for u in [.31,.38]:
 quad([P(u,.49,244),P(u,.58,244),P(u,.58,318),P(u,.49,318)],'house',plaster,lim)
for v in [.49,.58]:quad([P(.31,v,242),P(.38,v,242),P(.38,v,317),P(.31,v,317)],'house',plaster,lim)
for h in [300,311,317]:
 for a0,b0 in [((.302,.48),(.386,.48)),((.386,.48),(.386,.59)),((.386,.59),(.302,.59)),((.302,.59),(.302,.48))]:
  beam(P(*a0,h),P(*b0,h),2.3,2.3,'house',wood,tim,4)
dormerDepth=P(.18,.55,255)[2]
for z in [dormerDepth,dormerDepth+22]:
 pp=[(238,99,z),(251,64,z),(288,100,z),(283,133,z),(244,139,z)];add(pp,[(0,1,2,3,4)],'house',wood,tim)
for i in range(8):
 t=i/8;t1=(i+1)/8
 for low,hi in [((231,106),(251,61)),((290,103),(251,61))]:
  a0=np.array(low);b0=np.array(hi);p=a0*(1-t)+b0*t;q=a0*(1-t1)+b0*t1;quad([(*p,dormerDepth-2),(*p,dormerDepth+26),(*q,dormerDepth+26),(*q,dormerDepth-2)],'house',roof,sl)
# Folded linen crosses the beams and has a separate back surface and a torn hem.
for x,y,wide,drop,anchor in [(445,49,53,92,P(.49,0,286)),(525,146,67,68,P(.83,0,185)),(203,169,52,69,P(0,.53,145)),(143,166,26,53,P(0,.80,126))]:
 d=anchor[2]-9;beam(anchor,(x,y,d),2.15,2.0,'house',wood,tim);beam(anchor+[0,17,0],(x+wide*.29,y,d),1.46,1.3,'house',wood,tim)
 pts=[];fs=[];N=17;L=10
 for j,t in enumerate(np.linspace(0,1,L)):
  for k,s in enumerate(np.linspace(0,1,N)):
   xx=x-wide/2+wide*s+3*np.sin(s*4+t*2);yy=y+drop*t+10*np.sin(np.pi*s)+2*np.cos(s*21)*t;zz=d+3.9*np.sin(s*19+t*1.7)+5.4*np.sin(t*np.pi)
   pts.append((xx,yy,zz))
   if j and k:
    a0=j*N+k;fs.append((a0-N-1,a0-N,a0,a0-1))
 add(pts,fs,'house',cloth);beam((x-wide/2-4,y,d),(x+wide/2+5,y,d),2,2,'house',wood,tim)
for i,(x,y,z) in enumerate(lamps):
 n='lamp.'+str(i);sg=-1 if i%2 else 1
 anchor=anchors[i];tip=np.array([x,y-56,z]);beam((x,y-7,z),tip,.76,.76,n,metal);beam(anchor,tip,2.15,1.65,'house',wood,tim);beam(anchor+[0,15,0],tip*.79+anchor*.21,1.27,1.17,'house',wood,tim)
 for t in [-1,1]:
  ell((x,y+t*9,z),(5.6,2.5,5.6),n,brass,N=8,L=4)
 ell((x,y,z),(2.65,6.4,2.65),n,light,N=8,L=5)
 for a0 in np.arange(4)*np.pi/2:
  px=x+4.2*np.cos(a0);pz=z+4.2*np.sin(a0);beam((px,y-9,pz),(px,y+9,pz),.55,.55,n,metal)
# Shuttered upper rooms repeat on the rear walls; timber sill brackets have real depth.
for face in ['back','far']:
 for t0 in [.20,.48,.76]:
  fn=(lambda q,h:P(q,1.014,h)) if face=='back' else (lambda q,h:P(1.012,q,h))
  aa=t0-.052;bb=t0+.052
  quad([fn(aa,38),fn(bb,38),fn(bb,103),fn(aa,103)],'house',grime)
  for k in range(6):beam(fn(aa+(bb-aa)*(k+.5)/6,41),fn(aa+(bb-aa)*(k+.5)/6,96+4*np.sin(k/5*np.pi)),1.58,1.42,'house',wood,tim,4)
  for h in [38,62,92]:beam(fn(aa,h),fn(bb,h),2.2,2.2,'house',wood,tim,4)
for side in [0,1]:
 for t in np.linspace(.08,.92,8):
  a=P(side,t,134);q=P(side+(-.026 if side==0 else .026),t,151);beam(a,q,1.65,1.4,'house',wood,tim)
for j,(key,fing,a,k,tip,r,side) in enumerate(hands):
 mids=a*.46+k*.54
 beam(a,mids,r*.73,r*.97,key,skinpaint,sk,9);beam(mids,k,r*.97,r*1.10,key,skinpaint,sk,9)
 d=tip-k;u=d/np.linalg.norm(d);lateral=np.array([.90,0,.45*np.sin(j*1.73)]);lateral-=u*np.dot(u,lateral);lateral/=np.linalg.norm(lateral)
 pp=k-.20*d;ell(pp,(r*1.25,r*1.56,r*.64),key,skinpaint,sk,N=10,L=6)
 for n in range(4):
  f=n-1.5;start=k+lateral*f*r*.57;length=(.84-.1*abs(f))*(.83+.15*np.sin(j*1.73+n));mid=start+d*length*.55+lateral*f*.52;end=start+d*length+lateral*f*.74+[0,-.35,-1.65]
  beam(start,mid,r*.38,r*.30,fing,skinpaint,sk,6);beam(mid,end,r*.31,r*.16,fing,skinpaint,sk,6)
 start=pp-lateral*r*.92;mid=start-lateral*r*1.35+d*.20;end=mid+d*.19+[0,0,-1.0]
 beam(start,mid,r*.48,r*.37,fing,skinpaint,sk,7);beam(mid,end,r*.36,r*.18,fing,skinpaint,sk,7)
tests=[('door','door','house')]+[(hands[i][0],hands[i][1],'house') for i in range(0,len(hands),17)]+[(f'lamp.{j}',f'lamp.{j}','house') for j in [0,3,5]]
def inspect():
 pts=[P(u,0,h) for u in [.17,.20,.23] for h in [35,72]]
 depths=[first(p[0],p[1])*220/240-p[2] for p in pts];assert min(depths)>29,(depths,pts)
 return {'independentWrists':len(hands),'independentFingerGroups':len(hands),'inwardDoorRecess':depths,'articulatedLanterns':len(lamps)}


