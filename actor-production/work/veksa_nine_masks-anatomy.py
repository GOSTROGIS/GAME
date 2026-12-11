exec(compile((w/'reed-workshop.py').read_text(encoding='utf-8-sig'),'Reed workshop','exec'))
config=((218,295,5),(215,218,4),[(178,244,5),(256,242,9)],[[(178,245,5),(138,345,-1),(91,402,-8)],[(256,242,9),(285,324,5),(313,354,-6)]],[[(191,300,7),(150,453,7),(151,518,5),(146,589,5)],[(248,300,13),(270,446,15),(294,522,12),(312,600,8)]])
aa,ll=limbs_and_robe(config)
masks=[(137,86,-.88,6,1.00),(303,85,.86,8,1.01),(93,174,-1,7,1.03),(159,175,-.91,-2,1.04),(274,171,.85,-2,1.04),(345,172,.98,14,1.04),(134,264,-.86,5,.96),(304,263,.84,8,.95),(216,170,0,-22,1.27)]
for i,(x,y,sg,d,s) in enumerate(masks):
 k=i+1;bone(f'mask.{k}',(x,y+11*s,d),(x,y-15*s,d),'chest');bone(f'jaw.{k}',(x-sg*10*s,y+5*s,d-1),(x+sg*12*s,y+35*s,d-4),f'mask.{k}')
bone('lance',(91,401,-9),(40,464,-12),aa[0][-1]);bone('bargain.pod',(332,360,-7),(341,414,-9),aa[1][-1]);setup();dress(config,aa,ll,531,88)
# The rods and suspensions define nine distinct stations. Light passes through the spaces between masks.
for path in [[(115,92,8),(148,80,9),(194,74,13),(239,76,15),(271,78,13),(307,88,11)],[(73,177,9),(137,177,7),(211,180,14),(279,173,9),(349,172,15)],[(59,273,11),(129,249,9),(214,248,9),(306,249,9),(385,280,13)],[(144,88,13),(167,119,14),(206,135,9),(218,133,12),(265,119,12),(294,89,14)],[(179,243,3),(209,215,7),(221,171,7),(221,137,9)]]:
 bundle(path,[2.6 if j in (0,len(path)-1) else 3.3 for j in range(len(path))],'chest',4)
for x,y,d in [(139,90,6),(304,90,8),(92,171,7),(158,172,-2),(274,171,-2),(346,172,14),(134,264,5),(303,263,8)]:
 fib('Mask leather tether',[(x,y+5,d+8),(x,y+27,d+10),(x+(216-x)*.16,y+42,d+12)], [2.2,1.6,.9],'chest',cordmat,7)
def face(i,dat):
 x,y,sg,d,sc=dat;sc*=1.09;key=f'mask.{i}';jaw=f'jaw.{i}';N=36
 # Split-shell mask. Upper bill and lower chin are two solids; their open seam remains visible from the front and the side.
 def vertex(k,ang,part):
  sn=np.sin(ang);cs=np.cos(ang);front=max(0.,-sn);outer=max(0.,cs*sg) if sg else 1-abs(cs);point=front*(.48+.52*outer)
  if part=='crown':
   h,rx,rz,shift=[(-28,2,2,-4),(-25,11,8,-3),(-18,17,13,-2),(-9,21,15,-1),(1,21,16,0),(6,19,15,2)][k]
   if k==5:h+=sc*(15*point+3*np.sin(2*ang+.2));shift+=11*point;rz+=3*point
  else:
   h,rx,rz,shift=[(7,14,11,0),(13,16,12,2),(24,11,9,5),(38,5,5,11),(45,.8,1,16)][k]
   if k<2:h+=8.2*point;rz-=4.1*point
   if k>=3 and sg:h+=2.1;shift+=2.3
  if sg==0:
   if part=='crown' and k==5:h+=8*front
   if part!='crown' and k>=2:h+=3;rz+=3*front
  return np.array((x+sc*(cs*rx+sg*shift),y+sc*(h+sg*cs*4),d+sc*(sn*rz-(shift*.42 if not sg else 0))))
 for part,levels,target in [('crown',6,key),('chin',5,jaw)]:
  vv=[vertex(k,a*math.tau/N,part) for k in range(levels) for a in range(N)]
  ff=[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(levels-1) for j in range(N)]
  # Two eye slits cut through upper shell. Restrict texture over the rear to ridged wicker.
  shellfaces=[];rears=[]
  for q,f in enumerate(ff):
   k=q//N;t=((q%N)+.5)*math.tau/N;xc=np.cos(t)
   if part=='crown' and k==3 and np.sin(t)<-.35 and (.19<abs(xc)<.58):continue
   if np.sin(t)>.55:rears.append(f)
   else:shellfaces.append(f)
  section_geom(vv,shellfaces,target,paint);section_geom(vv,rears,target,heart)
  border=vv[(levels-1)*N:] if part=='crown' else vv[:N];fib('Raised mask lip',border+[border[0]],[.80*sc]*(N+1),target,reed,6,2)
  center=np.mean(border,axis=0)+[0,-3.5*sc if part=='crown' else 3.5*sc,0];section_geom(border+[center],[(k,(k+1)%N,N) for k in range(N)],target,peat)
  for j in range(0,N,2):
   t=math.tau*j/N;pp=[vertex(k,t+.10*np.sin(k*.87+j),part) for k in range(levels)];fib('Carved parallel reeds',pp,[max(.22,(.71+.27*np.sin(k*.81))*sc) for k in range(levels)],target,paint if j%4 else cordmat,6,3)
 if i==9:
  fib('Silent mask keel',[(x,y-21*sc,d-8),(x,y-7*sc,d-17*sc),(x,y+12*sc,d-19*sc)], [1.4,1.8,.65],key,reed,7)
 for j in range(15):
  a=j*math.tau/15;p=vertex(2,a,'crown');outward=np.array((np.cos(a),-.9+np.sin(a)*.14,np.sin(a)));pp=[p,p+outward*rng.uniform(3.4,6.1),p+outward*rng.uniform(6.4,10.5)];fib('Frayed mask splinter',pp,[.85,.57,.07],key,cordmat if j%3 else paint,6,3)
 for sg2 in (-1,1):
  p=vertex(4,math.pi if sg2<0 else 0,'crown');fib('Hanging mask fiber',[p,p+[sg2*1.3,11,0],p+[sg2*1.6,29,1],p+[sg2*2.1,42.5,2]],[.7,.6,.4,.06],key,peat,5)
for i,m in enumerate(masks,1):face(i,m)
# Reed auger and opposite pod replace humanoid weapons; both hang under the living bargain frame.
ps=[(91,401,-8),(77,427,-9),(62,447,-11),(42,473,-12),(14,534,-15)];bundle(ps,[5.5,8,15,12,.10],'lance',12)
for j in range(10):
 a=j*math.tau/10;pp=[(76+5*np.cos(a),429,-9+5*np.sin(a)),(58+14*np.cos(a),453,-10+10*np.sin(a)),(38+10*np.cos(a),483,-12+8*np.sin(a)),(14,534,-15)];fib('Auger rib',pp,[1,2.15,1.6,.18],'lance',paint,7,3)
pendant((332,363,-6),(338,389,-9),11,'bargain.pod')
for j,(x,yy,end,rad) in enumerate([(60,274,315,3),(72,272,302,3.6),(94,274,351,4.1),(137,278,391,3.2),(219,307,450,4.9),(342,280,344,4.0),(361,283,321,5),(378,284,348,3.4),(351,412,461,5.0)]):pendant((x,yy,3),(x-1,end,0),rad,'chest' if j!=8 else 'bargain.pod')
# Open, flared reed feet match the multiple struts that bear the weight of the nine-mask rack.
for i,ps in enumerate(config[4]):
 c=np.array(ps[-1]);sg=(-1,1)[i];key=ll[i][-1]
 for j in range(12):
  t=math.tau*j/12;v0=np.array((np.cos(t),0,np.sin(t)*.71));start=c+[0,-79,0]+v0*5;ankle=c+[0,-17,0]+v0*6;mid=c+[sg*5,12,-2]+v0*14;end=c+[sg*12,27,-6]+v0*25
  fib('Flared shank', [start,ankle,mid,end],[2.4,2.4,2.0,.25],key,reed if j%5==0 else paint,7,5)
for j in range(15):
 t=j/14;xx=185+61*t;side=-1 if t<.5 else 1;xx1=xx+side*(4+8*abs(t-.5));q=[(xx,286,-13+2*np.sin(j)),(xx1,312+5*np.cos(j),-16),(xx1+side*4,335+6*np.cos(j*3),-17),(xx1+side*7,348+j%3*6,-14)]
 ribbon(q,[3.5,5.5,3.8,.2],'pelvis',paint,j)
fib('Pod knuckle',[(312,354,-6),(322,357,-6),(333,366,-7)],[4.3,3.4,1.3],aa[1][-1],paint,8,4)
finish_meshes();tests=[(f'mask.{i}',f'mask.{i}','pelvis') for i in range(1,10)]+[(f'jaw.{i}',f'jaw.{i}','mask.9' if i!=9 else 'pelvis') for i in range(1,10)]+[(n,n,'chest') for line in aa+ll for n in line]+[('lance','lance','chest'),('bargain.pod','bargain.pod','chest')]
def inspect():
 from mathutils import Quaternion,Vector
 for i in range(1,9):
  b=rig.pose.bones[f'jaw.{i}'];b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(Vector((1,0,0)),.56 if i%2 else -.48)
 pp=coords();argue=[float(np.quantile(np.linalg.norm(pp[gs==f'jaw.{i}']-rest[gs==f'jaw.{i}'],axis=1),.90)) for i in range(1,9)];silent=float(np.max(np.linalg.norm(pp[gs=='jaw.9']-rest[gs=='jaw.9'],axis=1)));assert min(argue)>.015 and silent<1e-5
 for i in range(1,9):rig.pose.bones[f'jaw.{i}'].rotation_quaternion=Quaternion()
 b=rig.pose.bones['mask.9'];b.rotation_mode='QUATERNION';axis=b.bone.matrix_local.to_3x3().inverted()@Vector((0,0,1));b.rotation_quaternion=Quaternion(axis,.6);pp=coords();watch=float(np.max(np.linalg.norm(pp[gs=='mask.9']-rest[gs=='mask.9'],axis=1)));still=float(np.max(np.linalg.norm(pp[gs=='mask.3']-rest[gs=='mask.3'],axis=1)));assert watch>.01 and still<1e-5
 return evidence(dict(maskCount=9,jawTravelWhileArguing=argue,ninthSilentJawDrift=silent,ninthWatchTurn=watch,otherMaskDrift=still))

