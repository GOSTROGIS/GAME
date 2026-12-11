# Nine empty, tilted respirators carried around the hourglass on separate pivots and indexable lights.
masks=[(220,92,5),(320,119,8),(379,213,2),(365,335,15),(324,443,22),(119,454,21),(70,336,15),(64,208,3),(125,117,10)]
bone('carrier',(220,302,7),(220,238,7));bone('bellows',(220,281,0),(220,183,0),'carrier')
for i,(x,y,d) in enumerate(masks):
 bone(f'orbit.{i+1}',(220,290,12),(x,y,d),'carrier');bone(f'mask.{i+1}',(x,y,d),(x,y+27,d),f'orbit.{i+1}');bone(f'ember.{i+1}',(x,y+3,d+7),(x,y-10,d+7),f'mask.{i+1}')
bone('tassels',(220,378,2),(219,535,8),'bellows');setup()
soot=mat('Folded cinder cloth',(.032,.029,.030),.21,.82);well=mat('Unoccupied mask lining',(.011,.012,.014),.12,.91);copper=mat('Verdigris collector fittings',(.122,.074,.047),.67,.45)
flame=mat('Cold collected exhalation',(.015,.115,.18),.25,.5);bb=flame.node_tree.nodes.get('Principled BSDF');bb.inputs['Emission Color'].default_value=(.016,.12,.23,1);bb.inputs['Emission Strength'].default_value=.8
def loop(n,cen,rx,rz,r,b,m):
 x,y,d=cen;pp=[(x+rx*np.cos(t),y,d+rz*np.sin(t)) for t in np.linspace(0,math.tau,61)];line(n,pp,r,b,m)
def cloth(n,p,rx,dep,b):
 x,y,d=p;uu=np.array([[x-rx,y,d],[x,y-3,d-dep],[x+rx,y+3,d],[x+rx*.52,y+dep*3,d+1],[x-rx*.21,y+dep*5.1,d+4],[x-rx*.75,y+dep*2.9,d-2],[x+rx*.17,y+dep*2,d-dep]])
 return polybody(n,uu,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],b)
for i,(x,y,d) in enumerate(masks):
 n=f'mask.{i+1}';orbit=f'orbit.{i+1}';ember=f'ember.{i+1}';sg=1 if x<220 else -1
 # A one-piece lined hood folds around a true front-to-back aperture. Its asymmetric lip points toward the chamber.
 cx=x+4;cy=y+7;vs=[];fs=[];N=48;outer=[]
 for layer,(rx,ry,offset,depth) in enumerate([(10,16,0,-19),(14,19,0,-24),(19,29,-3,-16),(28,39,-5,0),(27,40,-6,10),(19,30,-5,22),(11,18,-3,23),(10,16,0,-19)]):
  for j in range(N):
   t=math.tau*j/N;xx=rx*np.cos(t);yy=ry*np.sin(t);p=(cx+offset+xx*.96,cy+yy+xx*.14, d+depth);vs.append(p)
   if layer==1:outer.append(p)
 for l in range(7):
  for j in range(N):fs.append((l*N+j,l*N+(j+1)%N,(l+1)*N+(j+1)%N,(l+1)*N+j))
 o=polybody('Vacant folded respirator '+str(i+1),vs,fs,n);o.data.materials.append(well)
 for f in o.data.polygons:
  if f.index//N in (0,6):f.material_index=1
 line('Rolled mask edge',outer+[outer[0]],1.15,n,copper)
 for k in range(11):
  t=math.tau*k/11;cloth('Trailing shroud',(x+23*np.cos(t),y+22+np.sin(t)*4,d+16*np.sin(t)),5+3*(k%3),6+(k*7+i)%9,n)
 for sign in (-1,1):
  a=(x+sign*17,y+21,d-9);sphere('Copper air valve',a,(5,6,3.5),n,copper)
  line('Slack coat chain',[(x+sign*20,y+17,d-3),(x+sign*22,y+53,d-2),(x+sign*16,y+68,d-2),(x+sign*13,y+41,d)],.75,n,copper)
 # A bright seam can be brought forward over the neutral lip for each separate sequential cue.
 for k in range(5):
  t=np.pi*(1.04+.18*k);a=(cx+15*np.cos(t),cy+21*np.sin(t),d-20 if i==0 else d+15);link('Breath index',a,(a[0]+1.1,a[1]-3.2,a[2]),1.15,ember,flame)
 # Articulated spokes start on the outer ring, the ninth upper hood carries its own fork.
 origin=np.array((220,285,12));target=np.array((x,y,d));rat=.57 if i in (0,4,5) else .60;aa=origin+(target-origin)*rat;el=aa*.49+target*.51+np.array((sg*2,5,-1))
 for ii,(q,z) in enumerate([(aa,el),(el,target)]):bandbeam('Orbit link',q,z,2.8,orbit)
 sphere('Axle',aa,(5,5,5),orbit,copper)
# Double-lobed chest has a narrow middle, visibly open spaces between its wrought stays, and a contained smoke core.
levels=[(175,30,20),(186,41,28),(202,44,31),(220,51,35),(245,61,41),(261,58,40),(282,43,31),(303,34,28),(321,36,27),(345,45,33),(362,49,35),(377,42,30),(385,33,23)]
# Overlapping leather shoulders shield the upper lung; each bottom edge follows the slant of the source bellows.
for k in range(18):
 aa=k*math.tau/18;verts=[]
 for yy,rx,rz,col in ((194,40,29,0),(205,48,33,.03),(222,53,36,.06),(243,61,41,.10),(256,60,41,.12)):
  for j in range(5):
   ang=aa+(j/4-.5)*.38+col;verts.append((220+rx*np.cos(ang),yy+(j-2)*1.2+4*np.sin(aa),rz*np.sin(ang)))
 o=polybody('Overlapping scorched leather shoulder scale',verts,[(j,j+1,j+6,j+5) for j in range(20) if j%5!=4],'bellows',paint)
 line('Plate welt',[verts[j] for j in (0,5,10,15,20,21,22,23,24)],1.2,'bellows',copper)
for i in (5,9):
 cen,rx,rz=levels[i];loop('Bellows reinforcement braid',(220,cen,0),rx*.97,rz*.97,1.3,'bellows',iron)
# Final mask has the grated muzzle and chain fall present only on the bottom-right hood.
x,y,d=masks[4]
for j in (-1,0,1):
 line('Ninth tally grille',[(x+5+j*5,y-8,d-23),(x+5+j*5,y+20,d-21)],.9,'mask.5',brass)
for i in (0,4):
 x,y,d=masks[i]
 for sg in (-1,1):
  t=np.linspace(0,1,30);line('Drooping jaw chain',[(x+sg*(15-5*np.sin(np.pi*u)),y+32+58*np.sin(np.pi*u),d+2+6*u) for u in t],.9,f'mask.{i+1}',copper)
for k in range(24):
 a=math.tau*k/24;ps=[(220+rx*np.cos(a+.09*np.sin(j*.60)),yy,dd*np.sin(a+.09*np.sin(j*.60))) for j,(yy,rx,dd) in enumerate(levels)]
 line('Bronze stay',ps,1.7 if k%2 else 2.4,'bellows',copper if k%3 else paint)
for i in (0,1,2,3,10,11,12):
 yy,rx,dd=levels[i];loop('Leather band',(220,yy,0),rx,dd,3 if i%2 else 2.2,'bellows',paint)
 for k in range(10):
  t=k*math.tau/10;sphere('Raised rivet',(220+rx*np.cos(t),yy,dd*np.sin(t)),(2,2,2),'bellows',brass)
for k in range(9):
 a=k*math.tau/9;ps=[(220+rx*.36*np.cos(a+j*.42),y,dd*.37*np.sin(a+j*.42)) for j,(y,rx,dd) in enumerate(levels[2:-1])]
 reg('Swirling compressed breath',ps,[.8+1.4*np.sin(np.pi*j/(len(ps)-1)) for j in range(len(ps))],'bellows',flame)
for k in range(27):
 t=math.tau*k/27;cloth('Ragged apron',(220+41*np.cos(t),380+2*np.sin(k),27*np.sin(t)),7+(k%4),10+(k*11)%24,'tassels')
for sg in (-1,1):
 ps=[(220+sg*36,188,6),(220+sg*81,218,8),(220+sg*101,260,9),(220+sg*91,324,9),(220+sg*65,361,8),(220+sg*45,371,2)]
 reg('Orbital carrier arm',ps,[3,2.6,2.8,2.5,3,3.4],'carrier',copper)
tests=[(f'orbit.{i}',f'mask.{i}','bellows') for i in range(1,10)]+[(f'ember.{i}',f'ember.{i}','carrier') for i in range(1,10)]+[('bellows','bellows','carrier'),('tassels','tassels','carrier')]
def inspect():
 b=rig.pose.bones['bellows'];b.scale.y=.63;posed=coords();sel=gs=='bellows';length=float(np.ptp(posed[sel,2])/np.ptp(rest[sel,2]));assert abs(length-.63)<.001
 delta=max(float(np.max(np.linalg.norm(posed[gs==f'mask.{i}']-rest[gs==f'mask.{i}'],axis=1))) for i in range(1,10));assert delta<1e-5
 b.scale.y=1;bpy.context.view_layer.update();hits=[first(x+4,y+7) for x,y,d in masks];assert hits.count(None)>=6,hits
 return evidence(dict(maskCount=9,orbitControls=9,cueControls=9,bellowsCompressedHeightRatio=length,maskDrift=delta,openMaskCenterRays=hits.count(None)))

