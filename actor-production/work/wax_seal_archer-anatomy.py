exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(214,116,-3);pelvis=(225,337,0);arms=[[(179,181,0),(159,247,-2),(128,333,-18)],[(275,170,7),(320,211,3),(266,282,-30)]];legs=[[(196,340,0),(158,428,1),(132,607,-9)],[(250,344,7),(281,455,4),(325,593,-2)]]
grippt=(128,333,-22);top=np.array((70,167,-33));bot=np.array((239,435,-12));nock=np.array((254,289,-34))
props=[('bow',grippt,top,'arm.0.1'),('draw',nock,nock+[30,-5,-2],'arm.1.1'),('standard',(257,157,17),(260,41,22),'breast'),('shield',(306,302,19),(349,464,15),'breast')]
arrows=[((36,365,-41),(252,286,-36)),((41,393,-44),(256,290,-37)),((54,432,-45),(260,294,-38))]
for i,(tip,tail) in enumerate(arrows):
 props.append((f'arrow.{i}',tail,tip,'draw'));q=np.array(tip)+(np.array(tail)-tip)*.15;props.append((f'seal.{i}',q,q+[0,14,0],f'arrow.{i}'))
A,L=puppet_controls(head,pelvis,arms,legs,props);setup();found=puppet_gear(head,arms,legs,A,L,(36,11,399,640),[(186,158),(243,142),(263,171),(253,246),(239,331),(216,346),(195,283)],True)
garment([(218,145,0,18,13),(218,163,0,33,21),(221,205,0,35,22),(221,261,0,21,16),(223,325,0,17,13),(229,391,4,6,7),(242,454,6,2,3)],'breast',fold=1.1)
for j,(x,y) in enumerate(((221,192),(224,260),(225,320))):ball((x,y,-23+j*4),(6,7,2.3),'breast',wax)
for a in (-1,1):
 x=214+a*9;ball((x,111,-18),(7,3.5,2.2),'helm',wax);fib('Wax across eye',[(x-5,112,-19),(x,113,-20),(x+4,111,-18)],[1.3,2,1.2],'helm',wax,8,3)
crest_and_cape([(262,28,21),(259,409,25)],[(327,30,34),(306,399,24)],[(269,120,20),(307,157,30)],'standard')
kite((310,289,13),[(317,273,14),(342,321,14),(359,505,12),(289,376,7)],'shield')
p=[top,(78,188,-32),(74,244,-31),(82,287,-29),(105,315,-25),grippt,(145,359,-20),(163,395,-16),(192,420,-14),(217,429,-12),bot]
fib('Continuous recurved bow stave',p,[.48,2.6,4.3,5.1,5.3,6.2,4.6,4.1,3,2,.42],'bow',paint,13,5,.75,.047)
for j in range(7):
 q=np.array(grippt)+np.array((.55,.75,0))*(j-3)*2;ring('Leather grip winding',q,(.82,-.56,0),(0,0,1),5.3,4.6,.7,'bow',stitch,18)
# Bow tip and nock weights share the same vertex rings; a draw deforms both halves without detaching either tip.
N=6;NSEG=24;Vs=[];Fs=[];ww=[]
for a,b,k1,k2 in ((top,nock,'bow','draw'),(nock,bot,'draw','bow')):
 u=norm(np.cross(b-a,[0,0,1]));v=norm(np.cross(b-a,u));off=len(Vs)
 for j in range(NSEG+1):
  t=j/NSEG;q=a*(1-t)+b*t
  for k in range(N):Vs.append(pt(*(q+.65*(u*np.cos(k*math.tau/N)+v*np.sin(k*math.tau/N)))));ww.append([(k1,1-t),(k2,t)])
 for j in range(NSEG):
  for k in range(N):Fs.append((off+j*N+k,off+j*N+(k+1)%N,off+(j+1)*N+(k+1)%N,off+(j+1)*N+k))
ob=obj('Live bowstring',Vs,Fs,stitch);skin(ob,ww);uv(ob)
for i,(tip,tail) in enumerate(arrows):
 a,b=np.array(tip),np.array(tail);v=norm(b-a);u=norm(np.cross(v,[0,0,1]));k=f'arrow.{i}';cyl('Arrow shaft',a+v*10,b,1.1,1.1,k,paint,9);q=a+v*16;section_geom([a,q+u*3.7,q-u*3.7,q+[0,0,-2.7]],[(0,1,3),(0,3,2),(0,2,1),(1,2,3)],k,edge)
 for sg in (-1,1):section_geom([b-v*13,b-v*3,b-v*3+u*sg*2.7],[(0,1,2)],k,paint)
 c=a+(b-a)*.15;fib('Order tied to shaft',[c,c+[1,4,-1],c+[1,9,-1]],[.78,.68,.58],k,stitch,6,3)
 r=c+[0,13,-1];vs=[r+[-8,-5,0],r+[8,-5,0],r+[9,14,0],r+[-8,16,0]];section_geom(vs,[(0,1,2,3)],k,paper);ball(c+[0,4,-2],(2.7,2.7,1.4),f'seal.{i}',wax)
finish_meshes();tests=[(n,n,'hips') for bs in A+L for n in bs]+[(k,k,'hips') for k in ['bow','draw','helm']+[f'arrow.{i}' for i in range(3)]]
def inspect():
 p=rig.pose.bones['draw'];p.location.y=.22;after=coords();d=np.linalg.norm(after-rest,axis=1);nockTravel=float(max(d[gs=='draw']));tipDrift=float(max(d[gs=='bow']));assert nockTravel>.20 and tipDrift<.035;p.location.y=0;coords()
 sequence=[]
 for i in range(3):
  k=f'seal.{i}';p=rig.pose.bones[k];p.location.x=.04;d=np.linalg.norm(coords()-rest,axis=1);mv=float(max(d[gs==k]));still=float(max(d[gs==f'seal.{(i+1)%3}']));assert mv>.039 and still<1e-5;sequence.append(mv);p.location.x=0
 return evidence(dict(retainedArmor=found,drawTravel=nockTravel,tipRegionDrift=tipDrift,orderedHighToLowSealCracks=sequence,independentShaftMotion=assay([f'arrow.{i}' for i in range(3)],'hips')))
