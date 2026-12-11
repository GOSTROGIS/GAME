bone('body',(248,337,4),(244,229,0));bone('ribs',(244,229,0),(245,164,-3),'body');bone('veil',(242,161,2),(240,82,-4),'ribs');bone('halo',(219,143,16),(210,47,18),'veil')
for side,points in [('L',[(210,181,-4),(197,223,-11),(170,208,-14),(151,192,-16)]),('R',[(290,181,-7),(302,252,-11),(307,301,-15),(302,339,-17)])]:
 for i,n in enumerate(['arm','elbow','hand']):bone(n+'.'+side,points[i],points[i+1],'ribs' if i==0 else ['arm','elbow'][i-1]+'.'+side)
for s,p in [('L',[(228,300,7),(217,417,2),(226,550,3),(205,589,-4)]),('R',[(270,300,10),(287,428,6),(309,552,4),(303,592,-3)]),('train',[(294,186,18),(325,342,26),(342,462,30),(395,536,40)])]:
 for i,n in enumerate(['robe','fold','hem']):bone(n+'.'+s,p[i],p[i+1],'body' if not i else ['robe','fold'][i-1]+'.'+s)
bone('isthmus',(215,461,0),(146,427,-22),'body');bone('shadow.body',(145,424,-22),(133,248,-23),'isthmus');bone('shadow.head',(129,209,-22),(112,140,-23),'shadow.body')
for s,p in [('arm',[(94,205,-23),(59,191,-24),(44,162,-25),(23,142,-26)]),('step',[(141,417,-22),(132,496,-24),(130,543,-25),(87,587,-26)]),('far',[(167,419,-21),(196,489,-19),(208,526,-18),(185,549,-19)])]:
 for i,n in enumerate(['lead','joint','tip']):bone('shadow.'+s+'.'+n,p[i],p[i+1],'shadow.body' if i==0 else 'shadow.'+s+'.'+['lead','joint'][i-1])
setup()
import_form('reliquary',['body','ribs','veil','robe.L','fold.L','hem.L','robe.R','fold.R','hem.R','robe.train','fold.train','hem.train']);shadowgroups=[n for n in spec if n.startswith('shadow.')];import_form('shadow',shadowgroups)
for s in ['L','R']:import_form('arm.'+s,[n+'.'+s for n in ['arm','elbow','hand']])
gold=mat('Antique reliquary gold',(.254,.176,.081),.78,.40);darkgold=mat('Scorched black gold',(.067,.047,.028),.70,.47);dark=mat('Confiscated shadow',(.024,.023,.025),.18,.67);glass=mat('Black reliquary glass',(.014,.015,.019),.52,.28)
# One incomplete halo, with fine radial members connecting the concentric metalwork.
def arc(name,cx,cy,rx,ry,start,end,wide,d,thick,material):
 ts=np.linspace(start,end,int(abs(end-start)*.55)+2)*math.pi/180;vv=[];ff=[]
 for t in ts:
  for r,z in [(-wide/2,d),(wide/2,d),(wide/2,d+thick),(-wide/2,d+thick)]:vv.append(pt(cx+(rx+r)*math.cos(t),cy+(ry+r)*math.sin(t),z))
 for i in range(len(ts)-1):
  for j in range(4):ff.append((4*i+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
 ff.extend([(3,2,1,0),tuple(4*(len(ts)-1)+j for j in range(4))]);o=obj(name,vv,ff,material);skin(o,[[('halo',1)]]*len(vv))
arc('High incomplete reliquary crescent',242,88,61,63,113,257,7.8,17,4.5,gold)
arc('Burnt outer halo bevel',242,88,65,67,114,257,1.2,17.0,2,darkgold)
arc('Inner incomplete halo member',237,100,38,42,110,358,2.0,17.2,2.7,gold)
for deg in [119,137,155,173,192,211,230,248,268,288,309,330,348]:
 t=math.radians(deg);a=(237+38*math.cos(t),100+42*math.sin(t),18);length=21 if 130<deg<250 else 6;b=(a[0]+length*math.cos(t),a[1]+length*math.sin(t),19);rod('Fine halo member',[a,b],[.80,.55],gold,'halo',7)
# Join the single flat shadow directly to the robes. It stays attached when either side steps.
upper=[(151,415,-24),(174,424,-18),(195,434,-8),(220,439,0)];lower=[(148,441,-24),(174,453,-18),(196,467,-8),(222,473,0)]
pp=spline(upper);qq=spline(lower);vs=[];fs=[];ww=[]
for i,(a,b) in enumerate(zip(pp,qq)):
 t=i/(len(pp)-1)
 for q in [a,b,b+[0,0,1.8],a+[0,0,1.8]]:
  vs.append(pt(*q));ww.append([('shadow.body',1-t),('body',t)])
for i in range(len(pp)-1):
 for j in range(4):fs.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
o=obj('Continuous ribbon between shadow and gown',vs,fs,paint);uv(o);skin(o,ww)
# Each recess is shut and backed. A separate arched rim and horizontal latch rise shallowly off the silhouette.
doors=[(104,151,9,14),(128,168,8,11),(63,200,5,8),(80,217,6,9),(109,218,7,10),(139,210,7,11),(99,252,7,11),(127,270,8,12),(157,244,6,8),(170,291,7,10),(143,312,7,11),(146,350,7,11),(169,337,7,10),(151,373,6,9),(176,398,6,9),(138,408,7,12),(138,454,7,11),(200,484,5,8),(130,526,6,9),(122,553,6,8)]
def shadowz(x,y):return -22+.08*(x-147)+3*np.sin(y/77)-2.1
for x,y,rx,ry in doors:
 z=shadowz(x,y)
 if y<187:n='shadow.head'
 elif x<85:n='shadow.arm.lead'
 elif y<422:n='shadow.body'
 elif x>186:n='shadow.far.joint'
 elif y>530:n='shadow.step.tip'
 else:n='shadow.step.joint' if y>478 else 'shadow.step.lead'
 top=y-ry*.2;arch=[(x-rx,y+ry,z),(x-rx,top,z)]+[(x+rx*math.cos(t),top+ry*.8*math.sin(t),z) for t in np.linspace(math.pi,math.tau,13)]+[(x+rx,y+ry,z),(x-rx,y+ry,z)]
 o=obj('Closed inset doorway', [pt(*q) for q in arch[:-1]],[tuple(range(len(arch)-1))],paint);uv(o);skin(o,[[(n,1)]]*(len(arch)-1))
 tube('Black-gold doorway border',arch,[.65]*len(arch),darkgold,n,6)
 rod('Locked cross latch',[(x-rx*.5,y+1,z-.8),(x+rx*.45,y-.14,z-1.0)],[.74,.73],gold,n,6)
for n,t,still in [('veil','veil','shadow.head'),('halo','halo','shadow.head'),('arm.L','hand.L','shadow.arm.tip'),('arm.R','hand.R','shadow.head'),('robe.L','hem.L','shadow.step.tip'),('robe.R','hem.R','shadow.step.tip'),('robe.train','hem.train','shadow.head'),('shadow.body','shadow.head','veil'),('shadow.head','shadow.head','hand.L'),('shadow.arm.lead','shadow.arm.tip','hand.L'),('shadow.arm.joint','shadow.arm.tip','veil'),('shadow.step.lead','shadow.step.tip','hem.L'),('shadow.far.lead','shadow.far.tip','hem.R')]:tests.append((n,t,still))

# Veil and robe continue around the reverse. Sample the back-facing upper panels from unbroken veil silk.
body=bpy.data.objects['reliquary'];deco=body.data.uv_layers.active;reverse=mat('Ivory veil reverse',(1,1,1),.12,.64)
tree=reverse.node_tree;nd=tree.nodes.new('ShaderNodeTexImage');nd.image=native;tree.links.new(nd.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color']);body.data.materials.append(reverse)
for f in body.data.polygons:
 x1=220+f.center.x*240;y1=650-f.center.z*240;mid=4+.11*(x1-242)+8*np.sin((y1-75)/84)+9*np.sin((x1-140)/13+.19*np.sin(y1/82))*np.clip((y1-243)/93,0,1)
 if f.center.y*240<mid:continue
 cx=220+f.center.x*240;cy=650-f.center.z*240
 if cy>545:continue
 f.material_index=len(body.data.materials)-1
 for li in f.loop_indices:
  co=body.data.vertices[body.data.loops[li].vertex_index].co;x=220+co.x*240;y=650-co.z*240
  if y<163:sx=250+np.clip((x-235)*.22,-5,6);sy=np.clip(84+(y-68)*.78,84,147)
  elif y<245:sx=215+np.clip((x-235)*.09,-4,5);sy=285+(y-163)*1.55
  else:sx=218+np.clip((x-235)*.30,-8,12)+2.6*np.sin(y/37);sy=np.clip(y,275,529)
  deco.data[li].uv=(sx/440,1-sy/660)
sh=bpy.data.objects['shadow'];sh.data.materials.append(dark)
for f in sh.data.polygons:
 x=220+f.center.x*240;y=650-f.center.z*240
 if f.center.y*240>shadowz(x,y)+2.1:f.material_index=len(sh.data.materials)-1
# Identical directional travel is sampled from the ribbon's two endpoints with the shade stepping.

