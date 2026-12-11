exec(compile((w/'reed-workshop.py').read_text(encoding='utf-8-sig'),'Reed workshop','exec'))
config=((207,294,3),(198,146,1),[(141,149,1),(235,164,5)], [[(141,150,1),(91,255,2),(57,330,-7)],[(235,165,5),(267,239,1),(323,252,-7)]],[[(181,301,5),(187,434,3),(154,537,-2),(154,584,-4)],[(234,302,11),(278,414,12),(241,525,5),(242,578,4)]])
aa,ll=limbs_and_robe(config);bone('mask.left',(168,94,-6),(196,90,-24),'chest');bone('mask.right',(231,91,-2),(209,91,-23),'chest')
bone('pool',(219,301,-17),(221,333,-18),'pelvis')
wisps=[(348,107,-17),(341,160,-25),(311,211,-29)]
for i,(x,y,d) in enumerate(wisps):bone('wisp.'+str(i+1),(x-1,y+4,d),(x-14,y+13,d-1),'pool')
setup();dress(config,aa,ll,560,108)
claw(config[3][0][-1],[(46,416,-10),(54,396,-15),(74,399,-16),(79,382,-8)],aa[0][-1]);claw(config[3][1][-1],[(325,212,-14),(350,194,-6),(374,193,0),(365,220,4)],aa[1][-1])
# A split reed mask wraps a narrow recess. Its two independently weighted halves articulate around fixed side hinges.
for side,nm in [(-1,'mask.left'),(1,'mask.right')]:
 vs=[];ff=[];N=23;M=23;allrows=[]
 for j in range(M+1):
  t=j/M;yy=32+128*t;xc=199+4*np.sin(t*2);radius=35*(np.sin(np.pi*t)**.58)+2;row=[]
  for k in range(N+1):
   ang=.095+(math.pi-.095)*k/N;point=(xc+side*(2+radius*np.sin(ang)),yy,-radius*.68*np.cos(ang)+1);row.append(point);vs.append(point)
  allrows.append(row)
 for j in range(M):
  for k in range(N):p=j*(N+1)+k;ff.append((p,p+1,p+N+2,p+N+1))
 section_geom(vs,ff,nm)
 for k in (0,2,4,6,9,13,16,20):
  pp=[row[k] for row in allrows[::2]];fib('Split basket face',pp,[.9+1.1*np.sin(np.pi*j/(len(pp)-1)) for j in range(len(pp))],nm,reed if k==0 else paint,6,3)
 for j in range(4,21,4):
  pp=allrows[j][::2];fib('Bent reed weft',pp,[1.15]*len(pp),nm,peat,6,2)
fib('Green seam core',[(199,40,-8),(202,66,-9),(203,96,-10),(203,125,-7),(201,151,-4)],[1.2,2.2,2.5,1.2,.4],'chest',green,9,5)
for k in range(14):
 t=k*math.tau/14;p=(202+12*np.cos(t),148,10*np.sin(t));q=(207+21*np.cos(t+.42),200,13*np.sin(t+.42));r=(211+33*np.cos(t+.76),265,19*np.sin(t+.76));fib('Saturated marsh moss',[p,q,r,(r[0]+2,301,r[2])],[1.2,3,2.2,.25],'chest',moss,7)
# Rotatable open basin, with a dark shallow water surface and a raised woven rim.
for j,(rx,rz,yy) in enumerate([(36,22,293),(34,21,301),(29,17,317),(20,12,339),(8,5,349)]):
 basket_ring((221,yy,-23),rx,rz,'pool',2.2 if j!=0 else 3.0)
 if j<4:
  for k in range(12):
   ang=k*math.tau/12;rx2,rz2,y2=[(34,21,301),(29,17,317),(20,12,339),(8,5,349)][j];p=(221+rx*np.cos(ang),yy,-23+rz*np.sin(ang));q=(221+rx2*np.cos(ang+.08),y2,-23+rz2*np.sin(ang+.08));fib('Basin lash',[p,q],[1.9,1.7],'pool',paint,6)
ell((221,300,-23),(32,3,18),'pool',peat)
for i,(x,y,d) in enumerate(wisps):
 key='wisp.'+str(i+1);ell((x,y,d),(8.4,8,7),key,podmat)
 for sg in (-1,1):ell((x+sg*3.6,y-1,d-5.9),(1.8,2.5,1.2),key,peat)
 for k in range(7):
  off=k-3;pp=[(x+off*2,y+1,d+off),(x-11+off,y+11,d+off*.8),(x-26+off*1.6,y+21+off,d+3),(x-49+off*3,y+35+off*2,d+4)];fib('Marshlight streamer',pp,[1.6,1.6,1,.09],key,green if k==3 else moss,7,4)
for x,y,d,ex,ey,rad in [(282,253,-4,292,313,5),(304,254,-7,312,349,6.7),(329,247,-4,332,301,6.7),(138,263,-13,133,388,6.5),(142,263,-16,143,350,5),(94,262,3,95,313,6)]:
 pendant((x,y,d),(ex,ey,d-2),rad,aa[1 if x>260 else 0][-1] if x>260 or x<100 else 'hem.4')
for side in (-1,1):
 for j in range(10):
  a=np.array((191+side*9,154+j%3,1+(j-5)*2));b=np.array((197+side*(27+j*.9),184+j,-3+(j-5)*2));c=np.array((204+side*(42+j),242+j*2,2+(j-5)*1.6));e=np.array((207+side*(46+j*1.3),301+j*7,3+(j-5)*2));ribbon([a,b,c,e],[2.9,4.5,3.1,.12],'chest',paint,j)
 for j in range(8):
  a=np.array((197+side*14,47+j*7,5+(j%3)*3));e=a+[side*(9+j%3*3),-8-(j%4)*3,3];fib('Frayed mask fiber',[a,.5*a+.5*e+[0,-2,1],e],[1.0,.75,.10], 'mask.left' if side<0 else 'mask.right',reed,6,3)
finish_meshes();tests=[('mask.left','mask.left','mask.right'),('mask.right','mask.right','mask.left'),('pool','pool','chest')]+[(f'wisp.{i}',f'wisp.{i}','chest') for i in range(1,4)]+[(n,n,'chest') for line in aa+ll for n in line]
def inspect():
 b=rig.pose.bones['mask.left'];b.location.x=.09;pos=coords();l=gs=='mask.left';r=gs=='mask.right';travel=float(np.median(np.linalg.norm(pos[l]-rest[l],axis=1)));still=float(np.max(np.linalg.norm(pos[r]-rest[r],axis=1)));assert travel>.08 and still<1e-5;b.location.x=0
 return evidence(dict(openMaskTravel=travel,otherHalfDrift=still,marshlights=3,independentPool=True))

