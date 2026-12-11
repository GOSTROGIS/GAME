exec(compile((w/'cart-kit.py').read_text(encoding='utf-8-sig'),'Cart hardware','exec'))
bone('travel.time',(293,260,0),(292,210,0));bone('shadow.gallop',(278,197,0),(315,205,0),'travel.time');bone('empty.saddle',(271,148,-2),(276,116,-2),'travel.time')
legs=[[(310,193,-12),(328,239,-18),(348,270,-25),(376,328,-30),(392,354,-32)],[(324,192,16),(361,220,21),(396,218,28),(403,256,34),(393,283,33)],[(219,190,-13),(244,218,-18),(272,246,-22),(226,281,-26),(206,314,-26)],[(209,188,15),(191,210,18),(180,235,22),(174,253,27),(155,279,34)]]
chains=[makechain(f'hoof.{i+1}',ps,'shadow.gallop') for i,ps in enumerate(legs)]
for side,dd in (('near',-26),('far',25)):
 bone('stirrup.'+side,(313,119,dd),(287,242,dd),'empty.saddle')
bone('reins',(348,94,-11),(367,183,-10),'empty.saddle')
for i in range(4):bone('isochrone.'+str(i),(296,266,0),(333,266,0),'travel.time')
setup()
shadow=mat('Soot and dusk shadow',(.015,.014,.021),.09,.88);smoke=mat('Thin charcoal penumbra',(.028,.026,.033),.07,.87);leather=mat('Black departure leather',(.052,.039,.033),.16,.71)
# A leather seat is a curved basin lying between raised cantle and pommel. Its occupant space is actual air.
N=32;M=16;vs=[];fs=[]
for j in range(M+1):
 z=(2*j/M-1);width=24-.18*abs(z)
 for i in range(N+1):
  t=i/N;xx=239+93*t;yy=70+37*np.sin(np.pi*t*.94)+12*t-5*z*z;dd=z*width*(.63+.46*(2*t-1)**2)
  vs.append((xx+z*2,yy+z*4,dd))
for j in range(M):
 for i in range(N):
  k=j*(N+1)+i;fs.append((k,k+1,k+N+2,k+N+1))
o=polybody('Hollow black saddle seat',vs,fs,'empty.saddle');m=o.modifiers.new('Leather thickness','SOLIDIFY');m.thickness=.019;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
for side in (-1,1):
 dd=side*20
 # Irregular stitched flaps with downward-facing points are attached along each raised leather welt.
 upper=[(224,96),(242,83),(259,102),(279,114),(299,111),(325,88),(341,91)];lower=[(199,183),(225,192),(240,202),(266,202),(289,188),(307,163),(328,138)];pts=[];faces=[]
 for j in range(10):
  v=j/9
  for i,(a,b) in enumerate(zip(upper,lower)):
   xx,yy=np.array(a)*(1-v)+np.array(b)*v;pts.append((xx,yy,dd+side*(3+5*np.sin(v*np.pi)+2*np.cos(i*1.7))))
 for j in range(9):
  for i in range(6):k=j*7+i;faces.append((k,k+1,k+8,k+7))
 o=polybody('Soot-stained saddle blanket',pts,faces,'empty.saddle');o.data.materials.append(leather)
 # Rolled straps and brass studs delineate the bilateral flap when seen diagonally from the rear.
 for col in (1,3,5):
  strip=[np.asarray(pts[row*7+col])+np.array((0,0,side*.8)) for row in range(9)]
  line('Quilted welt',strip,1.0,'empty.saddle',soot)
  for row in (0,3,6):sphere('Aged stud',strip[row],(1.5,1.5,1.15),'empty.saddle',brass)
 if side>0:
  for f in o.data.polygons:f.material_index=1
 line('Handrolled welting',[(x,y,dd+side*4) for x,y in upper],2.2,'empty.saddle',iron)
 for k in range(23):
  t=k/22*6;j=min(5,int(t));f=t-j;xx,yy=(1-f)*np.array(lower[j])+f*np.array(lower[j+1]);long=6+17*(.53+.47*np.cos(k*2.8));p=[(xx-2.5,yy-3,dd),(xx+3,yy-4,dd),(xx+1.9,yy+long*.67,dd+side*1.8),(xx-1,yy+long,dd+side),(xx-2,yy+long*.4,dd+side*2)];polybody('Torn fringe',p,[(0,1,2,4),(2,3,4)],'empty.saddle',paint if side<0 else leather)
 # Escutcheons, hanging bells and an articulated leather stirrup.
 bind='stirrup.near' if side<0 else 'stirrup.far';offset=0 if side<0 else 3;ps=[(324,95,dd),(312+offset,124,dd+side*3),(302+offset,163,dd+side*3),(292+offset,201,dd+side*4),(284+offset,221,dd+side*4)]
 reg('Stirrup leather',ps,[4.5,4,4,3.6,3.1],bind,paint)
 for j in range(8):
  t=j/8;a=np.array(ps[1])*(1-t)+np.array(ps[-1])*t;sphere('Brass stud',a,(1.4,2,1.1),bind,brass)
 line('Open stirrup bow',[(284+offset,218,dd+side*4),(278+offset,228,dd+side*4),(273+offset,245,dd+side*4),(294+offset,249,dd+side*5),(296+offset,235,dd+side*4),(289+offset,223,dd+side*4),(284+offset,218,dd+side*4)],1.9,bind,brass)
# Gothic cantle and front knob with its projecting hammered snout.
for side in (-1,1):
 dd=side*13
 ps=[(238,99,dd),(239,69,dd),(242,43,dd),(254,26,dd),(270,36,dd),(278,58,dd),(284,81,dd),(303,103,dd)]
 reg('High cantle',ps,[2.8,3.8,3.4,2.8,3.1,2.4,2,2],'empty.saddle',paint)
 for a in ps[1:5]:sphere('Cantle filigree',a,(3,2.2,2.4),'empty.saddle',brass)
p0=(254,26,0);bandbeam('Crest bridge',(254,26,-13),(254,26,13),3,'empty.saddle');ovalring('Crest eye',(253,19,0),3.4,4.1,1,1.1,'empty.saddle',brass)
reg('Pommel beak',[(303,112,0),(318,91,0),(337,87,0),(352,90,0),(367,101,0),(387,113,0)],[5,9,13,10,9,7],'empty.saddle',paint)
for i in range(8):
 x=317+8*i;y=93+max(0,x-348)*.46;line('Loose muzzle chains',[(x,y+2,-3),(x-1,y+12,-5),(x-1+np.sin(i)*2,y+16+(i*7)%29,-4)],.82,'empty.saddle',brass)
for k in range(3):
 dd=-5+7*k;ps=[(352+8*k,98,dd),(369+7*k,138,dd-2),(391+3*k,186,dd-2),(352+9*k,221,dd-5),(323,197,dd-3),(312,151,dd)]
 reg('Slack reins',ps,[1.4,1.3,1.2,1.4,1.4,1.3],'reins',iron)
# The only lower-body mass is drifting equine shadow. Model the fetlocks and hooves as 3D forms.
for i,(ps,bs) in enumerate(zip(legs,chains)):
 widths=[9,7.5,5.4,3.4,5.1] if i in (0,2) else [7,5.9,4.2,3.1,4]
 for j,(a,b) in enumerate(zip(ps,ps[1:])):
  a=np.array(a);b=np.array(b);v=b-a;rr=widths[j];rr2=widths[j+1];p=a+.52*v+np.array([-1,1,-.8]);tube('Umbra leg',[a,a+v*.18,p,b],[rr*.9,rr*1.08,(rr+rr2)*.47,rr2],shadow,bs[j],13,.84)
  sphere('Shadow joint',a,(rr*.87,rr,rr*.82),bs[j],shadow)
  for k in range(3):
   off=np.array([(-1)**k*(rr+1),0,k-1]);points=[a+.12*v+off*.76,a+.43*v+off*1.35+np.array([.5,0,-1]),a+.68*v+off*.9,a+.86*v+off*.5];reg('Trailing penumbra',points,[.35,1.2,.9,.25],bs[j],smoke)
 end=np.array(ps[-1]);sg=1 if i in (0,1) else -1;vv=[]
 for offset,yy,rx,rz in ((-3,-9,3.7,3),(0,-3,6,4.4),(2,1,7.4,5)):
  for k in range(12):
   t=k*math.tau/12;vv.append(end+[sg*offset+rx*np.cos(t),yy,rz*np.sin(t)])
 faces=[(j*12+k,j*12+(k+1)%12,(j+1)*12+(k+1)%12,(j+1)*12+k) for j in range(2) for k in range(12)];faces.append(tuple(range(24,36)));polybody('Cinder hoof',vv,faces,bs[-1],shadow)
for k in range(8):
 a=k*math.tau/8;ps=[(212,192+6*np.cos(a),14*np.sin(a)),(243,204+7*np.cos(a),17*np.sin(a)),(283,211+9*np.cos(a),17*np.sin(a)),(313,200+8*np.cos(a),15*np.sin(a)),(333,192+5*np.cos(a),12*np.sin(a))]
 reg('Dark vapor flank',ps,[1,2.2,4.1,3.2,1.1],'shadow.gallop',shadow)
# Slight physical tilt allows each road-time guide to read from the matched front render as an ellipse.
for i,rad in enumerate((155,193,230,267)):
 ps=[]
 for t in np.linspace(0,math.tau,145):ps.append((302+rad*np.cos(t),309+rad*.197*np.sin(t),-rad*.90*np.sin(t)))
 bind=f'isochrone.{i}';line('Road time ring',ps,.75,bind,iron)
 for k in range(10):
  t=k*math.tau/10
  if np.sin(t)<-.4:continue
  q=np.array((302+rad*np.cos(t),309+rad*.197*np.sin(t),-rad*.90*np.sin(t)));off=np.array([np.cos(t),.197*np.sin(t),-.90*np.sin(t)]);link('Travel tick',q-off*2.5,q+off*2.5,1.0,bind,brass)
tests=[('empty.saddle','empty.saddle','shadow.gallop'),('shadow.gallop',chains[0][-1],'empty.saddle'),('reins','reins','empty.saddle'),('stirrup.near','stirrup.near','empty.saddle')]+[(n,n,'empty.saddle') for group in chains for n in group]+[(f'isochrone.{i}',f'isochrone.{i}','empty.saddle') for i in range(4)]
def inspect():
 b=rig.pose.bones['shadow.gallop'];b.location.x=.36;pose=coords();hoof=gs==chains[0][-1];saddle=gs=='empty.saddle';travel=float(np.median(np.linalg.norm(pose[hoof]-rest[hoof],axis=1)));still=float(np.max(np.linalg.norm(pose[saddle]-rest[saddle],axis=1)));assert travel>.35 and still<1e-5;b.location.x=0;bpy.context.view_layer.update()
 gap=[first(x,y) for x,y in ((286,56),(308,65),(281,46),(293,53),(302,50))];assert gap.count(None)>=4,gap
 return evidence(dict(shadowHooves=4,gaitSegments=16,travelTimeRings=4,shadowPhaseDisplacement=travel,saddleDrift=still,emptyRiderClearance=gap.count(None)))

