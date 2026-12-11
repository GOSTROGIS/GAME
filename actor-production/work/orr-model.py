bone('halo',(209,145,29),(209,53,24),'chest');bone('tabard',(255,362,24),(288,527,39),'pelvis');setup();import_body();import_form('tabard',['tabard'])
def tilt(x,y):return 27+.064*(x-209)+.058*(y-122)
def xy(t,r):return [210+r*math.cos(t),121+r*math.sin(t)]
def q(t,r,d=0):
 x,y=xy(t,r);return (x,y,tilt(x,y)+d)
for rad,width,shift,m in [(101,3.4,0,iv),(104,1.0,-.7,gold),(96,1.1,-1.4,edge),(31,1.35,-2.8,iv),(25,1.1,-2.9,gold)]:
 ring('Stepped rose window rim',[q(t,rad,shift) for t in np.linspace(0,math.tau,140,endpoint=False)],width,m,'halo',12)
# Each trefoil is a separate leaded black-glass pane seated in a three-dimensional radial frame.
angles=[-math.pi/2+i*math.tau/11 for i in range(11)];missing=9
def petal(t,a,r):
 ca=math.cos(t);sa=math.sin(t);return (210+r*ca-a*sa,121+r*sa+a*ca)
for i,t in enumerate(angles):
 side=t-math.pi/11;line=[q(side,r,0) for r in (27,44,72,99)];rod('Rose window structural radials',line,[1.78,2.2,1.7,2.05],iv,'halo',10)
 path=[(-2,26),(-8,33),(-13,49),(-17.5,65),(-18,74),(-14.5,84),(-7,90),(0,94),(7,90),(14.5,84),(18,74),(17.5,65),(13,49),(8,33),(2,26)]
 path=spline(path+[path[0]],5)[:-1];outline=[petal(t,x,y) for x,y in path];rimpts=[(x,y,tilt(x,y)-1.4) for x,y in outline]
 ring('Pointed petal casing',rimpts,1.6 if i!=missing else 1.05,iv,'halo',10)
 if i==missing:continue
 o=arcpanel('Closed smoked rose pane '+str(i+1),outline,lambda x,y:tilt(x,y)+.8,lambda x,y:tilt(x,y)+3.7,glass,'halo')
 for sg in [-1,1]:
  for branch in [[(0,42),(4,50),(6,58),(3,67),(0,72)],[(0,72),(4,78),(7,83),(8,87)],[(6,58),(11,56),(15,56)]]:
   pp=[petal(t,sg*a,r) for a,r in spline(branch,4)];tube('Leaded abstract glass tracery',[(x,y,tilt(x,y)-.5) for x,y in pp],[.7]*len(pp),gold,'halo',7)
for i in [0,2,4,6,8,10]:
 t=angles[i];p=[q(t-.028,101),q(t,108,-1),q(t+.028,101)];rod('Small rim finial',p,[1.5,1.05,1.5],gold,'halo',7)
# Backplate and shoulder lames overlap the burned harness rather than repeating the front veil/armor.
for i in range(6):
 y=197+17*i;half=35-i*2.;path=[(201-half,y-5,12),(188,y+2,18),(201,y+6,21),(217,y+1,18),(201+half,y-7,11)]
 rod('Scorched rear lamellar ridge',path,[1.35,1.8,2.1,1.6,1.25],gold if i in [0,5] else char,'chest' if i<2 else 'spine',9)
tests.extend([('halo','halo','hand.L'),('tabard','tabard','helm')])
def verify_extra():
 hit=[]
 for t in angles:
  x,y=xy(t,69);org=pt(x,y,tilt(x,y)+9);cast,pos,*_=bpy.context.scene.ray_cast(dg,org,Vector((0,-1,0)),distance=15/240);hit.append(bool(cast))
 assert hit.count(False)==1 and not hit[missing],hit
 return {'installedRosePanes':sum(hit),'deliberatelyMissingPanes':hit.count(False)}
