exec(compile((w/'reed-workshop.py').read_text(encoding='utf-8-sig'),'Reed workshop','exec'))
config=((215,288,7),(202,136,8),[(172,172,6),(258,159,10)],[[(173,173,5),(150,243,1),(93,285,-3)],[(257,159,9),(304,238,5),(370,308,-8)]],[[(195,296,4),(178,427,7),(151,526,2),(139,573,0)],[(241,297,9),(260,432,10),(289,534,7),(303,587,4)]])
aa,ll=limbs_and_robe(config);bone('hood',(209,138,8),(158,48,7),'chest');bone('staff',(94,286,-3),(89,149,-3),aa[0][-1]);bone('staff.pod',(44,105,-4),(41,208,-4),'staff')
knots=[[(264,147,26),(304,115,36),(331,105,42),(359,124,45),(368,157,45),(353,181,41),(315,206,34),(273,224,22)],[(280,268,27),(310,318,30),(326,363,33),(316,400,34),(326,432,37),(365,458,41),(377,486,41),(351,521,37)],[(162,345,25),(134,402,34),(91,429,37),(76,457,35),(102,481,34),(116,511,32),(98,543,27),(91,557,26)]]
for i,pp in enumerate(knots):bone(f'knot.{i+1}',pp[0],pp[-1],'pelvis');bone(f'cinch.{i+1}',pp[3],pp[4],f'knot.{i+1}')
setup();dress(config,aa,ll,607,136);claw((370,308,-8),[(347,391,-15),(375,404,-18),(395,429,-10),(413,401,-3),(409,376,1)],aa[1][-1]);claw((93,285,-3),[(84,296,-9),(91,301,-10),(101,299,-8),(104,293,-4)],aa[0][-1])
# Hooked hood is built as an arched rush bundle with a hollow unoccupied face. The bill curls down to the distinctive low point on her left.
hood=[(205,145,7),(217,116,7),(213,81,6),(194,53,5),(172,40,4),(151,52,2),(141,84,2),(141,114,1),(144,151,0)];rr=[13,19,19,17,13,10,6.8,4.2,.35];pts,rad,u,v=frames_local(hood,rr)
for k in range(31):
 a=k*math.tau/31;t=np.linspace(0,1,len(pts));ang=a+.13*np.sin(t*6+k);pp=pts+rad[:,None]*(u*np.cos(ang)[:,None]+v*np.sin(ang)[:,None]*.90);pick=np.unique(np.linspace(0,len(pp)-1,13).astype(int));width=np.maximum(.1,rad[pick]*(.12+.05*(k%3)));fib('Hooked hood reed',pp[pick],width,'hood',paint if k%5 else reed,7,5)
for i in (0,1,2):
 x=162+10*i;pendant((x,57+i*4,5),(x+2,98+i*2,4),2.6,'hood')
for j in range(9):
 t=j/8;xx=204+12*t;yy=124+t*36;pp=[(xx,yy,-3),(xx+21,yy-2,4),(xx+37,yy+8,12)];ribbon(pp,[2.8,3.6,.12],'hood',paint,j)
for sg in (-1,1):
 q=[(211,142,5),(180+30*sg,165,-12),(171+32*sg,201,-16),(202+18*sg,287,-19)]
 fib('Crossed breast rushes',q,[3.8,4.7,3.4,1.5],'chest',reed,9,5)
# Leaning ritual staff remains rigid in her hand and carries a separately swinging mask-shaped seedpod.
sp=[(122,573,3),(115,478,1),(106,394,-1),(99,315,-2),(92,246,-4),(85,174,-3),(75,110,-5),(58,89,-5),(29,67,-6)]
bundle(sp,[2.9,4.6,5.5,5.6,6.2,6,5.2,5,1.2],'staff',9)
for k in range(9):
 q=np.array(sp[5 if k%2 else 6]);sg=(-1)**k;fib('Staff twig',[q,q+[sg*3,-15,1],q+[sg*(9+k),-25,3],q+[sg*(14+k),-27,6]],[1.3,1.35,.86,.15],'staff',paint,7,4)
for sg in (-1,1):
 p=[(43,97,-3),(45,129,-2),(43+sg*4,158,-3),(40+sg*13,182,-4)]
 fib('Split mask suspension',p,[1.3,1.1,.85,1.1],'staff.pod',cordmat,7,4)
ell((41,202,-4),(16.7,26,10),'staff.pod',paint)
for sg in (-1,1):
 ell((41+sg*5.7,197,-11.7),(2.4,3.4,1.7),'staff.pod',peat)
 fib('Seedpod muzzle',[(41+sg*12,209,-5),(41+sg*7,220,-8),(41+sg*2,235,-4)],[2.1,2.5,.35],'staff.pod',paint,7,4)
for j in range(6):
 x=28+5.7*j;end=[259,300,271,322,289,264][j];pendant((x,216,-3),(x-2,end,-4),2.8,'staff.pod')
 if j%2:fib('Staff bead tail',[(x-2,end+5,-4),(x-2,end+32,-4),(x-4,end+63,-2)],[1.1,1,.23],'staff.pod',cordmat,6)
# Three black marsh knots are open loops with pale binding over their own shadow-tracks. The cinch at each is independently cuttable.
for i,pp in enumerate(knots):
 key=f'knot.{i+1}';cinch=f'cinch.{i+1}';pts,rr,u,v=frames_local(pp,[3.5,5.3,5.9,6.3,6.1,5.5,4.5,2.8]);idx=np.arange(len(pts))
 fib('Tied shadow',pp,[3.5,5.3,5.9,6.3,6.1,5.5,4.5,2.8],key,peat,13,6,.89)
 for k in range(5):
  a=k*math.tau/5+idx*.10;ss=pts+rr[:,None]*(u*np.cos(a)[:,None]+v*np.sin(a)[:,None]*.88);ii=np.unique(np.linspace(0,len(ss)-1,12).astype(int));fib('Twisted shadow reed',ss[ii],[.75]*len(ii),key,paint if k%2 else peat,6,4)
 mid=int(len(pts)*.47)
 for j in range(5):
  ix=mid+j-2;ring=[pts[ix]+(u[ix]*np.cos(t)+v[ix]*np.sin(t))*(rr[ix]+1.25) for t in np.linspace(0,math.tau,23)];fib('Cuttable pale binding',ring,[1.1]*len(ring),cinch,cordmat,7,2)
 for j in range(2):
  root=pts[mid]+[1,3,1];fib('Loose knot end',[root,root+[2,12+j*5,1],root+[j*3,21+j*3,0]],[1.2,.92,.11],cinch,reed,6,4)
# The lower two thirds of the robe break into dense coarse stalks, with an open central slit hanging from a looped sash.
for j in range(17):
 t=j/16;sg=-1 if j%2==0 else 1;f=(j//2)/8;d=3+20*f
 pp=[(215+sg*(12+15*f),241+5*f,d),(213+sg*(26+9*f),282,d-4),(213+sg*(28+12*f),331,d-3),(214+sg*(34+25*f),427,d),(215+sg*(54+37*f),539+14*f,d+2),(217+sg*(64+63*f),590+17*f,d+6),(220+sg*(70+70*f),613-11*f,d+12)]
 ribbon(pp,[4.8,7.1,6.3,5.7,6.4,4.8,.17],'hem.7' if sg<0 else 'hem.1',paint,j)
for j in range(9):
 p=[(240+j*.6,235+j*.8,2+j*.6),(220+j*.4,250+j*.85,-15),(190+j*.31,279+j*.72,-18),(169+j*.49,285+j*.6,-4)];fib('Draped braid sash',p,[1.6,1.65,1.7,1.3],'chest',paint if j%3 else reed,7,4)
for j in range(14):
 f=j/13;p=[(206+10*f,122+9*f,4+11*f),(215+26*f,142+11*f,2+14*f),(244+18*f,143+16*f,3+14*f),(261+17*f,156+13*f,6+14*f)];ribbon(p,[3.8,5.7,3.7,.18],'chest',paint,j)
for j in range(9):
 x=198+3*j;pendant((x,280+j*.7,-6),(x-2,316+(j%3)*14,-7),2.8 if j!=5 else 5.1,'pelvis')
finish_meshes();tests=[('hood','hood','pelvis'),('staff','staff','chest'),('staff.pod','staff.pod','staff')]+[(f'{key}.{i}',f'{key}.{i}','pelvis') for key in ('knot','cinch') for i in range(1,4)]+[(n,n,'chest') for line in aa+ll for n in line]
def inspect():
 result={}
 for i in range(1,4):
  key=f'knot.{i}';b=rig.pose.bones[key];b.scale.x=.65;pp=coords();sel=gs==key;move=float(np.max(np.linalg.norm(pp[sel]-rest[sel],axis=1)));adj=gs==f'knot.{i%3+1}';still=float(np.max(np.linalg.norm(pp[adj]-rest[adj],axis=1)));assert move>.013 and still<1e-5;b.scale.x=1
  key2=f'cinch.{i}';b=rig.pose.bones[key2];b.scale=(.002,)*3;pp=coords();ss=gs==key2;ratio=float(np.linalg.norm(np.ptp(pp[ss],axis=0))/np.linalg.norm(np.ptp(rest[ss],axis=0)));assert ratio<.0021;b.scale=(1,1,1);result[key]=dict(knotTightens=move,neighborDrift=still,cutCinchRatio=ratio)
 rays=[first(x,y) for x,y in [(163,101),(179,124),(181,107),(171,115),(186,101)]];assert rays.count(None)>=2
 return evidence(dict(threeShadowKnots=result,emptyHoodRays=rays.count(None)))

