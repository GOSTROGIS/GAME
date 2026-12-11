from pathlib import Path
import sys,bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/upstream_widow';source=out/'veil-paint.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
def center(x,y):return .09*(x-201)+8*np.sin((y-70)/85)+15*np.sin((x-155)/22)*np.clip((y-274)/95,0,1)-7*np.exp(-((x-201)/28)**2-((y-111)/32)**2)
def pt(x,y,d):return Vector(((x-212)/220,d/220,(560-y)/220))
def at(x,y):return pt(x,y,center(x,y))
def mat(n,col,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
bodymat=mat('Lacquered funeral silk',(.06,.05,.04),.28,.29);tex=bpy.data.images.load(str(source));tex.pack();nt=bodymat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
bodymat.surface_render_method='DITHERED';nt.links.new(node.outputs['Alpha'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
steel=mat('Oil-black burnished hanger',(.11,.105,.091),.8,.34);thread=mat('Wet suspended filaments',(.036,.035,.035),.44,.40);silver=mat('Polished points of contact',(.17,.14,.10),.78,.3)
rig=bpy.data.objects.new('Upstream Widow',bpy.data.armatures.new('Trailing veil and mantle'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
 b=rig.data.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=rig.data.edit_bones[parent]
bone('pelvis',at(198,311),at(194,264))
segments=[('spine',(195,278),(193,206),'pelvis'),('chest',(193,217),(205,170),'spine'),('mask',(201,164),(199,102),'chest'),('veil.inner',(211,104),(275,106),'mask'),('veil.outer',(275,106),(354,79),'veil.inner'),('mouth.loop',(181,132),(85,150),'mask')]
for side,coords in [('L',[(174,199),(150,263),(97,302),(60,321)]),('R',[(225,189),(249,252),(275,298),(296,324)])]:
 for i,s in enumerate(['upper','forearm','fingers']):segments.append((s+'.'+side,coords[i],coords[i+1],('chest' if i==0 else ['upper','forearm'][i-1]+'.'+side)))
for side,coords in [('L',[(172,310),(155,412),(135,539),(146,569)]),('R',[(208,311),(236,414),(305,517),(304,572)]),('train',[(246,316),(306,393),(358,478),(349,536)])]:
 for i,s in enumerate(['mantle','fold','hem']):segments.append((s+'.'+side,coords[i],coords[i+1],('pelvis' if i==0 else ['mantle','fold'][i-1]+'.'+side)))
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
bpy.ops.object.mode_set(mode='OBJECT')
def skin(ob,weights):
 for i,ws in enumerate(weights):
  for name,val in ws:
   if val<.00001:continue
   gr=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);gr.add([i],float(val),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Widow articulation','ARMATURE').object=rig
def newmesh(name,vs,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(material);m.update();ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
 for f in m.polygons:f.use_smooth=True
 return ob
data=np.load(out/'body.npz');v=data['v'];ob=newmesh('Woven veil and widow',np.column_stack(((v[:,0]-212)/220,v[:,2]/220,(560-v[:,1])/220)).tolist(),data['t'].tolist(),bodymat)
bm=bmesh.new();bm.from_mesh(ob.data)
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Native contour reduction','DECIMATE');mod.ratio=.20;bpy.ops.object.modifier_apply(modifier=mod.name)
uv=ob.data.uv_layers.new(name='Paint')
for loop in ob.data.loops:
 co=ob.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((212+220*co.x)/427,1-(560-220*co.z)/640)
xy=np.array([[212+220*v.co.x,560-v.co.z*220] for v in ob.data.vertices]);dist=[]
for n,a,b,parent in segments:
 a=np.array(a);d=np.array(b)-a;f=np.clip(((xy-a)@d)/(d@d),0,1);dist.append(np.linalg.norm(xy-a-f[:,None]*d,axis=1))
dist=np.array(dist).T
for j,(n,*_) in enumerate(segments):
 x,y=xy.T
 # The veil sweeps from the skull, the drips follow the hands while the robe moves from the hips.
 if n.startswith('veil'):dist[:,j]+=np.maximum(0,y-(167+.36*(x-216)))*1.75
 if n.startswith(('upper','forearm','fingers')):dist[:,j]+=np.maximum(0,y-340)*2.4+np.maximum(0,155-y)*2
 if n=='mouth.loop':dist[:,j]+=np.maximum(0,x-174)*1.2+np.maximum(0,y-174)*3
scores=np.exp(-(dist-dist.min(1)[:,None])/6);kept=np.argsort(scores,axis=1)[:,-4:];skin(ob,[[(segments[j][0],r[j]/sum(r[ks])) for j in ks] for r,ks in zip(scores,kept)])
def rod(name,path,rr,material,weight,sides=10):
 vs=[];fs=[]
 for i,c in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=axis.cross(Vector((0,1,0)) if abs(axis.y)<.95 else Vector((1,0,0))).normalized();v=axis.cross(u)
  for j in range(sides):vs.append(c+float(rr[i])/220*(u*math.cos(math.tau*j/sides)+v*math.sin(math.tau*j/sides)))
 for i in range(len(path)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]);o=newmesh(name,vs,fs,material);skin(o,[weight[i] for i in range(len(path)) for j in range(sides)])
def rod1(n,path,rr,m,b):rod(n,path,rr,m,[[(b,1)]]*len(path))
# Each splayed veil strand has a distinct arc in front/back as well as a visible tapered end.
def strand(n,path,r,depth,controls):
 coords=[];weights=[];width=[]
 for i in range(49):
  t=i/48;pos=t*(len(path)-1);k=min(int(pos),len(path)-2);u=pos-k;a,b,c,d=[np.array(path[min(max(j,0),len(path)-1)]) for j in (k-1,k,k+1,k+2)];p=.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
  x,y=p;coords.append(pt(x,y,center(x,y)+depth*math.sin(t*math.pi)+2.1*math.sin(t*10)))
  f=t*(len(controls)-1);a=min(int(f),len(controls)-2);weights.append([(controls[a],1-f+a),(controls[a+1],f-a)]);width.append(r*(.24+.76*math.sin(math.pi*(t+.07)/1.15)**.6))
 rod(n,coords,width,thread,weights,8)
ends=[(308,28),(358,25),(377,59),(352,103),(378,123),(366,164),(345,197),(381,209)]
for i,(x,y) in enumerate(ends):
 path=[(208,92+i*4),(229,89+i*5),(258,81+i*8),(288,66+i*12),(x-24,y+17),(x,y)]
 strand('Trailing veil thread',path,.67+i%3*.13,(-1)**i*(6+i*2),['mask','veil.inner','veil.outer'])
for side,x,y in [('L',63,323),('L',80,318),('R',282,326),('R',295,324)]:
 b='fingers.'+side;length=53 if x%2 else 98
 rod1('Wet finger cord',[at(x,y),at(x+.5,y+length-3),at(x,y+length),at(x,y+length+1)],[.53,.46,.95,.16],thread,b)
dest=out/'upstream-widow-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
groups=[];dominance=[]
for o in objs:
 for v in o.data.vertices:
  best=max(v.groups,key=lambda g:g.weight);dominance.append(best.weight);groups.append(o.vertex_groups[best.group].name if best.weight>.85 else '')
groups=np.array(groups);rest=coords();height=np.ptp(rest[:,2]);report={}
for n,target,stay in [('veil.inner','veil.outer','mouth.loop'),('veil.outer','veil.outer','mask'),('mouth.loop','mouth.loop','veil.outer'),('mask','mouth.loop','hem.L'),('upper.L','fingers.L','fingers.R'),('upper.R','fingers.R','fingers.L'),('mantle.L','hem.L','hem.R'),('mantle.R','hem.R','hem.L'),('mantle.train','hem.train','mask')]:
 bone=rig.pose.bones[n];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
 delta=np.linalg.norm(coords()-rest,axis=1)/height;move=float(np.quantile(delta[groups==target],.9));still=float(np.quantile(delta[groups==stay],.90));assert move>.003 and still<.004,(n,move,still)
 report[n]={'relativeTravel':move,'otherControlP90':still,'testedVertices':int((groups==target).sum())};bone.location.x=0;bone.rotation_euler.x=0
(out/'veil-pose-review.json').write_text(json.dumps(report,indent=2));print('Validated nine isolated mask, veil, mouth, limb and fold controls.')




