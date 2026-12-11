# The reference has five tuning forks on each curved shoulder yoke, with a staggered lower silhouette.
forks=[];configuration=[((131,93),(94,133),(44,208)),((133,101),(92,153),(43,249)),((133,109),(98,179),(42,317)),((135,118),(110,197),(51,398)),((138,129),(127,212),(99,340))]
for j,s in enumerate(['L','R']):
 shoulder=(169,168,4) if not j else (281,169,6);crown=(133,93,17) if not j else (301,96,20)
 bone('wing.'+s,shoulder,crown,'chest')
 for i,(start,head,tail) in enumerate(configuration,1):
  if j:
   start=(434-start[0],start[1]+4);head=(435-head[0],head[1]+3);tail=(417-tail[0] if i!=4 else 414-tail[0],tail[1]+1)
  root=(*start,15+(i-3)*2+j*2);pivot=(*head,7+(i-3)*5+j*4);end=(*tail,7+(i-3)*8+j*5)
  n='fork.'+s+'.'+str(i);bone(n,root,pivot,'wing.'+s);bone(n+'.tines',pivot,end,n);forks.append((s,n,root,pivot,end))
setup();import_body()
def box_tine(n,a,b,wid,thick,binding):
 a=np.array(a);b=np.array(b);axis=pt(*b)-pt(*a);axis.normalize();tangent=axis.cross(Vector((0,1,0))).normalized();deep=axis.cross(tangent).normalized();vs=[];fs=[];slots=[]
 for c,scale in [(pt(*a),.83),(pt(*(a*.97+b*.03)),1.0),(pt(*(a*.04+b*.96)),.95),(pt(*b),.88)]:
  for u,v in [(-.78,-1),(.78,-1),(1,-.73),(1,.73),(.78,1),(-.78,1),(-1,.73),(-1,-.73)]:vs.append(c+(tangent*(u*wid)+deep*(v*thick))*(scale/240))
 for i in range(3):
  for j in range(8):fs.append((8*i+j,8*i+(j+1)%8,8*i+8+(j+1)%8,8*i+8+j));slots.append(2 if j in [0,7] else 1 if j in [1,3,5] else 0)
 fs.extend([tuple(reversed(range(8))),tuple(range(24,32))]);slots.extend([2,0]);o=obj(n,vs,fs,iv);o.data.materials.append(edge);o.data.materials.append(char)
 for f,s in zip(o.data.polygons,slots):f.material_index=s;f.use_smooth=False
 skin(o,[[(binding,1)]]*len(vs))
for s,xy in [('L',[(172,166,6),(157,158,8),(143,146,9),(134,126,13),(131,107,16),(133,93,17)]),('R',[(281,167,7),(285,158,11),(295,146,14),(302,127,16),(305,106,18),(301,96,20)])]:
 rod('Arched scapular yoke',xy,[6,5.5,4.4,4.2,3.2,2.5],gold,'wing.'+s,14)
 path=[(x,y+2,z-2.5) for x,y,z in xy];rod('Raised yoke edge',path,[1.7,1.65,1.45,1.2,1.0,.68],edge,'wing.'+s,9)
 joint('Turning shoulder bearing',xy[0],7.4,'wing.'+s)
for s,n,root,pivot,end in forks:
 a=np.array(root,dtype=float);b=np.array(pivot,dtype=float);c=np.array(end,dtype=float);axis=c-b;axis/=np.linalg.norm(axis);normal=np.array([axis[1],-axis[0],0]);normal/=np.linalg.norm(normal);radius=(4.9 if n.endswith('1') else 6.4)
 rod('Fork handle', [a,a*.53+b*.47+[0,-1,2],b-axis*5], [2.9,2.5,3.2],gold,n,10)
 joint('Tuning fork hinge',a,3.45,n)
 bearings=[b+normal*(radius*math.cos(t))-axis*(radius*math.sin(t)) for t in np.linspace(0,math.pi,17)]
 tube('U-shaped tuning fork bridge',bearings,[2.55]*len(bearings),edge,n+'.tines',10)
 for side in [-1,1]:
  off=side*normal*radius;box_tine('Straight tuned rectangular prong',b+off,c+off,2.18,1.74,n+'.tines')
  p=b+off;box_tine('Base collar on resonant prong',p-axis*.8,p+axis*4.2,2.56,1.91,n+'.tines')
 tests.append((n+'.tines',n+'.tines','helm'))
for s in ['L','R']:tests.append(('wing.'+s,'fork.'+s+'.4.tines','hand.'+('R' if s=='L' else 'L')))
# The slit passes completely through the body. Two dark glass strips and a narrow recessed light line follow its margins.
low=mat('Noon light in black glass',(.45,.39,.25),.30,.41);bs=low.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.30,.25,.15,1);bs.inputs['Emission Strength'].default_value=.16
for x,sign in [(229.3,-1),(237.6,1)]:
 path=[(x+(1.6 if sign<0 else -.9),172,-9),(x,185,-13),(x,222,-17),(x,269,-15),(x,320,-12),(x,350,-9),(x+(.65 if sign<0 else -.8),365,-6)]
 rod('Black margin of through-body slit',path,[.8,1.0,1.22,1.22,1.12,.96,.42],glass,'spine',9)
 if sign<0:rod('Confined line of noon',[(xx+.83,yy,z+1.8) for xx,yy,z in path],[.23,.34,.38,.38,.29,.23,.15],low,'spine',7)
# Concentric bronze helm detailing is interrupted at the front overlap, maintaining the sealed outline.
pp=[(222+20*math.cos(t),127+4.3*math.sin(t),(-2+16*math.sin(t))) for t in np.linspace(0,math.tau,70,endpoint=False)]
ring('Sealed bell helm rim',pp,1.35,edge,'helm',9)
for y in [151,157,164]:
 path=[(195,y+1,8),(208,y+4,13),(225,y+6,18),(242,y+4,13),(256,y,8)]
 rod('Rear bell collar',path,[.9,1.4,1.6,1.4,.8],gold,'chest',8)
def verify_extra():
 through=[first(233.5,y) is None for y in [190,216,249,283,317,346]]
 assert all(through),through
 sample=[]
 for s,n,root,pivot,end in forks:
  b=np.array(pivot,dtype=float);c=np.array(end,dtype=float);m=b*.20+c*.80
  h,*_=bpy.context.scene.ray_cast(dg,pt(m[0],m[1],m[2]-4),Vector((0,1,0)),distance=8/240);sample.append(not h)
 assert all(sample),sample
 return {'wingCount':2,'openTuningForkGaps':sum(sample),'lightSlitThroughRays':sum(through)}

