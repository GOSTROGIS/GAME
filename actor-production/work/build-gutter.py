from pathlib import Path
import sys,bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/gutter_double';source=w/'GAME/assets/bestiary/forms/black-sluice/gutter-double-v3.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
def center(x,y):return 6*np.sin((y-100)/75)+.09*(x-212)-8*np.exp(-((x-210)/30)**2-((y-518)/38)**2)
def pt(x,y,d):return Vector(((x-212)/220,d/220,(560-y)/220))
def at(x,y):return pt(x,y,center(x,y))
def mat(n,col,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
bodymat=mat('Wet sluice skin',(.06,.05,.04),.28,.29);tex=bpy.data.images.load(str(source));tex.pack();nt=bodymat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
steel=mat('Oil-black burnished hanger',(.11,.105,.091),.8,.34);thread=mat('Wet suspended filaments',(.052,.046,.041),.62,.29);silver=mat('Polished points of contact',(.17,.14,.10),.78,.3)
rig=bpy.data.objects.new('Gutter Double',bpy.data.armatures.new('Suspended inverted double'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
 b=rig.data.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=rig.data.edit_bones[parent]
bone('hanger',pt(208,111,0),pt(255,120,0))
segments=[('trunk',(211,337),(211,438),'hanger'),('chest',(211,431),(210,492),'trunk'),('head',(210,490),(211,549),'chest')]
for side,coords in [('L',[(185,349),(178,232),(168,113),(167,101)]),('R',[(230,349),(242,238),(251,133),(255,119)])]:
 for i,s in enumerate(['thigh','shin','clamp']):segments.append((s+'.'+side,coords[i],coords[i+1],('trunk' if i==0 else ['thigh','shin'][i-1]+'.'+side)))
for side,coords in [('L',[(186,447),(136,451),(94,488),(62,529)]),('R',[(236,447),(278,452),(318,491),(352,532)])]:
 for i,s in enumerate(['shoulder','forearm','hand']):segments.append((s+'.'+side,coords[i],coords[i+1],('chest' if i==0 else ['shoulder','forearm'][i-1]+'.'+side)))
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
strings=[('warp.L',(147,100),(147,235),(143,278),'shin.L'),('warp.R',(277,125),(282,240),(282,298),'shin.R'),('wrist.L',(108,92),(109,322),(99,482),'forearm.L'),('wrist.R',(300,129),(298,349),(319,491),'forearm.R')]
for n,a,m,b,target in strings:bone(n,at(*m),at(m[0]+1,m[1]+40),'hanger')
bpy.ops.object.mode_set(mode='OBJECT')
def skin(ob,weights):
 for i,ws in enumerate(weights):
  for name,val in ws:
   if val<.00001:continue
   gr=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);gr.add([i],float(val),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Suspension joints','ARMATURE').object=rig
def newmesh(name,vs,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(material);m.update();ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
 for f in m.polygons:f.use_smooth=True
 return ob
data=np.load(out/'body.npz');v=data['v'];ob=newmesh('Articulated wet skin',np.column_stack(((v[:,0]-212)/220,v[:,2]/220,(560-v[:,1])/220)).tolist(),data['t'].tolist(),bodymat)
bm=bmesh.new();bm.from_mesh(ob.data)
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Native contour reduction','DECIMATE');mod.ratio=.18;bpy.ops.object.modifier_apply(modifier=mod.name)
uv=ob.data.uv_layers.new(name='Paint')
for loop in ob.data.loops:
 co=ob.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((212+220*co.x)/427,1-(560-220*co.z)/640)
xy=np.array([[212+220*v.co.x,560-v.co.z*220] for v in ob.data.vertices]);dist=[]
for n,a,b,parent in segments:
 a=np.array(a);d=np.array(b)-a;f=np.clip(((xy-a)@d)/(d@d),0,1);dist.append(np.linalg.norm(xy-a-f[:,None]*d,axis=1))
scores=np.exp(-(np.array(dist).T-np.min(dist,axis=0)[:,None])/6);kept=np.argsort(scores,axis=1)[:,-4:];skin(ob,[[(segments[j][0],r[j]/sum(r[ks])) for j in ks] for r,ks in zip(scores,kept)])
def rod(name,path,rr,material,weight,sides=10):
 vs=[];fs=[]
 for i,c in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=axis.cross(Vector((0,1,0)) if abs(axis.y)<.95 else Vector((1,0,0))).normalized();v=axis.cross(u)
  for j in range(sides):vs.append(c+float(rr[i])/220*(u*math.cos(math.tau*j/sides)+v*math.sin(math.tau*j/sides)))
 for i in range(len(path)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]);o=newmesh(name,vs,fs,material);skin(o,[weight[i] for i in range(len(path)) for j in range(sides)])
def rod1(n,path,rr,m,b):rod(n,path,rr,m,[[(b,1)]]*len(path))
def rail(x):return 75+(x-20)*74/385
xs=[20,90,148,169,207,253,279,332,405];rod1('Tapered suspension bar',[pt(x,rail(x),0) for x in xs],[.39,1.28,2.45,2.75,2.65,2.75,2.4,1.5,.39],steel,'hanger')
for a,b in [(33,169),(169,220),(220,259),(259,303),(303,398)]:
 ts=np.linspace(0,1,18);path=[pt(a+t*(b-a),rail(a+t*(b-a))-4-4*math.sin(math.pi*t)**2,2.5) for t in ts];rod1('Hanger edge',path,[.50+.36*math.sin(math.pi*t) for t in ts],silver,'hanger')
for x,bn in [(168,'clamp.L'),(255,'clamp.R')]:
 rod1('Suspension socket',[pt(x,rail(x),0),at(x,rail(x)+9)],[4.1,3.7],steel,bn)
for n,a,m,b,target in strings:
 path=[];ww=[];rr=[]
 for t in np.linspace(0,1,43):
  p=(1-t)**2*np.array(a)+2*(1-t)*t*np.array(m)+t*t*np.array(b);p[0]+=.95*math.sin(math.pi*t*3);d=(1-t)*0+t*center(*b)-3.5*math.sin(math.pi*t)
  path.append(pt(*p,d));s=1-abs(2*t-1);ww.append([(n,s),('hanger' if t<.5 else target,1-s)]);rr.append(.50+.24*t+.17*math.sin(math.pi*t*3)**4)
 rod(n,path,rr,thread,ww)
for i,(x,y,bn) in enumerate([(65,531,'hand.L'),(342,542,'hand.R'),(212,548,'head'),(148,487,'forearm.L'),(270,475,'forearm.R')]):
 for k in range(2):
  length=10+k*9+i%3*4;coords=[at(x,y),at(x,y+length-3),at(x,y+length),at(x,y+length+1)];rod1('Trailing sluice drop',coords,[.52,.5,1.28,.3],thread,bn);y+=length+5
dest=out/'gutter-double-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
groups=[];dominance=[]
for o in objs:
 for v in o.data.vertices:
  best=max(v.groups,key=lambda g:g.weight);dominance.append(best.weight);groups.append(o.vertex_groups[best.group].name if best.weight>.85 else '')
groups=np.array(groups);rest=coords();height=np.ptp(rest[:,2]);report={}
for n,target,stay in [(n,n,'hanger') for n,*_ in strings]+[('shoulder.L','hand.L','hand.R'),('shoulder.R','hand.R','hand.L'),('thigh.L','shin.L','shin.R'),('thigh.R','shin.R','shin.L'),('head','head','hand.R')]:
 bone=rig.pose.bones[n];bone.rotation_mode='XYZ'
 if n.startswith(('warp','wrist')):bone.location.x=.11
 else:bone.rotation_euler.x=.39
 delta=np.linalg.norm(coords()-rest,axis=1)/height;move=float(np.quantile(delta[groups==target],.9));still=float(delta[(groups==stay)&(np.array(dominance)>.9999)].max());assert move>.003 and still<.004,(n,move,still)
 report[n]={'relativeTravel':move,'otherControlMax':still,'testedVertices':int((groups==target).sum())};bone.location.x=0;bone.rotation_euler.x=0
(out/'suspension-pose-review.json').write_text(json.dumps(report,indent=2));print('Validated 4 independent strings, 4 limb chains and inverted head.')


