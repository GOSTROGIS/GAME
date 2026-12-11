bone('coat',(206,281,4),(210,110,4));bone('collar',(209,105,3),(213,36,2),'coat')
shoulders=[[(163,98,9),(133,127,7),(119,160,2),(130,190,-13),(142,206,-31)],[(261,97,9),(283,127,9),(300,160,4),(290,190,-12),(278,205,-31)]]
sleevekeys=[makechain('sleeve.'+str(j),[p[0],p[2],p[3],p[4]],'coat') for j,p in enumerate(shoulders)]
arms=[[(146,206,-33),(103,217,-40),(68,220,-39),(54,192,-36),(40,185,-33)],[(275,206,-33),(319,217,-40),(356,222,-39),(377,195,-37),(392,190,-33)]]
armkeys=[makechain('inward_arm.'+str(j),[p[0],p[2],p[-1]],sleevekeys[j][-1]) for j,p in enumerate(arms)]
for j in range(6):
 x=210+(j-2.5)*15;bone('hem.'+str(j),(x,251,8),(208+(j-2.5)*41,529,16),'coat')
bone('cord.draw',(211,248,-42),(211,217,-42),'coat')
for j,p in enumerate([(100,361,3),(293,362,4),(83,188,26),(350,173,26)]):bone('light.'+str(j),(p[0],p[1]-33,p[2]),p,'coat')
setup()
sec=[(73,210,22,20,7,0),(90,210,48,26,7,.02),(102,212,62,29,7,.06),(128,211,72,33,7,.10),(165,211,65,32,7,.15),(202,210,54,31,6,.20),(240,208,47,30,7,.24),(271,210,48,30,7,.28),(306,211,57,36,8,.34),(357,211,65,40,7,.42),(406,212,79,44,6,.52),(459,214,91,47,6,.64),(504,216,104,51,6,.82),(543,220,126,58,8,1)]
def edge(y):return np.interp(y,[73,125,219,275,355,450,543],[9,14,19,12,14,20,25])
def cut(q,a,j):return np.cos(a)>.3 and abs(q[0]-209)<edge(q[1])
def key(x,y,z,a):return 'coat' if y<274 else 'hem.'+str(int(np.clip((x-85)/250*6,0,5)))
linenpanel('Split empty physician coat',sec,96,key,cut,.54)
# Rear lining hangs inside both front panels; the open front hem reveals genuine empty space.
for side in [-1,1]:
 for h in range(4):
  x0=209+side*(15+h*4.9);x1=209+side*(26+h*10)
  sewn_strip((x0,84,-14+h*.9),(x1,542-5*h,-41+h*2),[2.4,3.5,3.7,4.7],'hem.'+str(1 if side<0 else 4),cloth,jag=h*.55)
for j in range(12):
 angle=j*math.tau/12;start=(211+45*np.sin(angle),272,8-32*np.cos(angle));end=(215+120*np.sin(angle),542-12*np.cos(3*angle),9-55*np.cos(angle))
 sewn_strip(start,end,[3.4,5.2,6.7],key(*end,angle),cloth,j*.34)
collar([(210,102,27,19,5,7),(210,87,34,22,6,7),(209,56,39,31,4,7),(211,55,37,33,-18,-11)],'collar',(187,68,5,9))
for j,p in enumerate(shoulders):loftsleeve('Coat sleeves',p,[16,18,20,21,16],sleevekeys[j],(123,172,7,8) if j==0 else (291,175,7,8))
# Two bare arms traverse only the space between the inner sleeve cuff and the outer turned-back cuff.
flesh=mapped('Pale ward forearms',.65);sourceSkin=[(86,217,13,4.7),(333,216,13,4.7)]
for j,p in enumerate(arms):
 pp=spline(p,9);N=20;vs=[];fs=[];skinKeys=[];length=len(pp)
 for i,c in enumerate(pp):
  t=i/(length-1);tan=pp[min(i+1,length-1)]-pp[max(i-1,0)];tan/=np.linalg.norm(tan);up=np.cross(tan,[0,0,1]);up/=np.linalg.norm(up);deep=np.cross(tan,up)
  r=np.interp(t,[0,.15,.38,.5,.67,.85,1],[5.6,7,10.3,11.8,13.5,15,11.6])
  for h in np.arange(N)*math.tau/N:
   rad=r*(1+.085*np.cos(h*3+4*t));vs.append(c+rad*(np.cos(h)*up+np.sin(h)*deep*.84));skinKeys.append(armkeys[j][0 if t<.52 else 1])
  if i:
   for k in range(N):fs.append(((i-1)*N+k,(i-1)*N+(k+1)%N,i*N+(k+1)%N,i*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))]);add(vs,fs,skinKeys,flesh)
 # Thick turned-back cuff with three layered linen folds wraps the exterior stump.
 q=np.array(p[-1],float);neighbor=np.array(p[-2],float);direction=q-neighbor;direction/=np.linalg.norm(direction);up=np.cross(direction,[0,0,1]);up/=np.linalg.norm(up);deep=np.cross(direction,up)
 for z in range(4):
  c=q-direction*(z*3.3)+direction*2;rs=16.5-z*.45;verts=[]
  for off,rad in [(-2,rs-.8),(-.5,rs+1),(1.3,rs+1.3),(2,rs-.7)]:
   for ang in np.arange(32)*math.tau/32:verts.append(c+off*direction+rad*(up*np.cos(ang)+deep*np.sin(ang)*.86))
  faces=[(k*32+i,k*32+(i+1)%32,(k+1)*32+(i+1)%32,(k+1)*32+i) for k in range(3) for i in range(32)];add(verts,faces,armkeys[j][-1],cloth,((42,184,11,9) if j==0 else (395,186,11,9)))
# The weighted bow of the rasped red cord draws taut while its endpoints remain pinned through the cuffs.
russet=mat('Dark examination cord',(.266,.025,.019),.13,.54);high=mat('Raised red cord twist',(.374,.057,.038),.18,.48)
a=np.array([145.,205.,-43.]);z=np.array([277.,205.,-43.]);T=72;N=9
for stripe in range(2):
 vs=[];fs=[];weights=[]
 for i,t in enumerate(np.linspace(0,1,T)):
  bow=4*t*(1-t);c=(1-t)*a+t*z+[0,46*bow,-2*bow]
  if stripe:c+=.98*np.array([0,np.cos(t*77),np.sin(t*77)])
  tangent=z-a+[0,184*(1-2*t),-8*(1-2*t)];tangent=tangent/np.linalg.norm(tangent);side=np.cross(tangent,[0,0,1]);side/=np.linalg.norm(side);d=np.cross(tangent,side)
  for h in np.arange(N)*math.tau/N:
   v=c+(0.36 if stripe else 1.50)*(side*np.cos(h)+d*np.sin(h));vs.append(v);weights.append([('cord.draw',bow),('coat',1-bow)])
  if i:
   for h in range(N):fs.append(((i-1)*N+h,(i-1)*N+(h+1)%N,i*N+(h+1)%N,i*N+h))
 fs.extend([tuple(reversed(range(N))),tuple(range((T-1)*N,T*N))]);o=polybody('Twisted red examination cord',vs,fs,weights,high if stripe else russet)
for p in [a,z]:ell(p,(2.5,2.6,1.9),'coat',brass,N=9,L=5)
for j,(x,y,d) in enumerate([(100,361,3),(293,362,4),(83,188,26),(350,173,26)]):
 n='light.'+str(j);factor=.98 if j<2 else .72;radius=8*factor;sg=-1 if j%2==0 else 1
 top=np.array([x,y-20,d]);support=(x-12*sg,y-133 if j<2 else y-87,d+6)
 beam(top,support,.73,.78,n,metal);beam(support,(x-23*sg,y-169 if j<2 else y-90,d+2),1.56,1.33,'coat',wood,(146,115,3,7))
 for v in [-1,1]:ell((x,y+v*14*factor,d),(radius,2.7*factor,radius),n,brass,N=10,L=4)
 ell((x,y,d),(radius*.56,radius*1.24,radius*.56),n,light,N=10,L=5)
 for h in np.arange(5)*math.tau/5:
  xx=x+radius*.74*np.cos(h);zz=d+radius*.74*np.sin(h);beam((xx,y-14*factor,zz),(xx,y+14*factor,zz),.68,.68,n,metal)
for j,(xx,yy,zz) in enumerate([(100,361,3),(293,362,4),(83,188,26),(350,173,26)]):
 sgn=-1 if j%2==0 else 1;support=(xx-12*sgn,yy-133 if j<2 else yy-87,zz+6);beam(support,(210+sgn*(48 if j<2 else 53),yy-140 if j<2 else 109,13),1.2,1.4,'coat',wood,(140,112,3.2,6))
for t in [0,1]:
 side=-1 if t==0 else 1;start=(213+side*98,96,30);end=(212+side*126,146,25);beam(start,end,1.48,1.48,'coat',wood,(141,110,2.5,5));beam(end,(208+side*77,122,19),2.35,2.11,'coat',wood,(140,112,2.9,6))
tests=[('collar','collar','coat'),('cord.draw','cord.draw','coat')]+[(n,n,'coat') for ks in sleevekeys+armkeys for n in ks]+[('light.'+str(i),'light.'+str(i),'coat') for i in range(4)]+[('hem.'+str(i),'hem.'+str(i),'coat') for i in range(6)]
def inspect():
 p=first(211,56);assert p is not None and p*220/240>-10,p
 return {'vacantCollarDepthToLining':float(p*220/240+18),'cuffOriginArmPairs':2,'cordSagReferenceUnits':46,'separateCordAnchors':2}


