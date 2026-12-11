"""Separate Bram's haft from the knee, then build his iron-tipped spear around the right-hand grip."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/cast/bram_caul';out=w/'polished-renders/bram_caul';out.mkdir(parents=True,exist_ok=True)
src=d/'landmark-distal-torso-inset-rig.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src));bpy.context.view_layer.update()
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('hand.R'))
def points(o):
 return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
p=points(body);low=p.min(0);high=p.max(0);span=high-low;center=(low+high)/2;unit=float(max(span[[0,2]])*1.16/480)
def screen(p):
 return (240+(p[0]-center[0])/unit,240-(p[2]-center[2])/unit)
xy=np.array([screen(v) for v in p])
ids=np.argpartition(np.linalg.norm(xy-[169,188],axis=1),60)[:60];grip=float(np.median(p[ids,1]))
# The skin must retain the brown hem, exposed knee guard, shin and boot. Follow their silhouette from the source view.
outline=[(198,174),(202,200),(214,198),(228,195),(245,192),(257,192),(269,191),(274,196),(288,194),(301,193),(307,192),(314,198),(320,196),(326,195),(335,198),(347,200),(359,205),(369,205),(372,201),(381,203),(392,206),(397,207),(404,202),(412,198),(418,191),(421,183),(424,175)]
bm=bmesh.new();bm.from_mesh(body.data);cut=[]
for v in bm.verts:
 x,y=screen(body.matrix_world@v.co)
 if (y<174 and x<182) or (198<=y<=424 and x<np.interp(y,*zip(*outline))):cut.append(v)
bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(body.data);bm.free()
# Repaint the exposed boundary from adjacent leather, greave and coat texels.
# Projected white backdrop pixels previously lay inside the fused gap.
from mathutils.kdtree import KDTree
uv=body.data.uv_layers.active.data
tex=next(n.image for m in body.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
pixels=np.empty(len(tex.pixels),dtype='f');tex.pixels.foreach_get(pixels);pixels=pixels.reshape(tex.size[1],tex.size[0],4)
loopuv=np.array([tuple(layer.uv) for layer in uv])
pos=points(body);sc=np.array([screen(q) for q in pos])
tree=KDTree(len(body.data.loops))
for lp in body.data.loops:
 x,y=sc[lp.vertex_index];q=lp.index;uvx,uvy=loopuv[q]
 rgb=pixels[min(int((uvy%1)*tex.size[1]),tex.size[1]-1),min(int((uvx%1)*tex.size[0]),tex.size[0]-1),:3]
 if 196<y<425 and x>np.interp(y,*zip(*outline))+7 and x<np.interp(y,*zip(*outline))+25 and rgb.mean()<.27:
  tree.insert((x,y,pos[lp.vertex_index,1]/unit*.4),q)
tree.balance()
fixed=0
for lp in body.data.loops:
 x,y=sc[lp.vertex_index]
 if not 196<y<425:continue
 boundary=np.interp(y,*zip(*outline))
 if not boundary-3<x<boundary+8:continue
 u0,v0=loopuv[lp.index];rgb=pixels[int(v0%1*tex.size[1]),int(u0%1*tex.size[0]),:3]
 if rgb.mean()<.13:continue
 _,i,_=tree.find((boundary+12,y,pos[lp.vertex_index,1]/unit*.4))
 uv[lp.index].uv=loopuv[i];fixed+=1
print('Retextured boundary corners:',fixed,flush=True)
def at(x,y,z):return Vector((center[0]+(x-240)*unit,grip+z*unit,center[2]-(y-240)*unit))
def mat(name,color,metal=0,rough=.64):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
ash=mat('Pitch-dark ash',(.045,.025,.016),0,.66);wood=mat('Worn grain',(.075,.041,.020));iron=mat('Forged iron',(.103,.109,.112),.75,.45);edge=mat('Ground steel edge',(.31,.32,.32),.85,.30);cord=mat('Oiled rawhide',(.070,.035,.016));bronze=mat('Tarnished brass',(.11,.069,.035),.61,.52)
parts=[]
def create(name,verts,faces,materials,indices=None,smooth=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
 for m in materials:mesh.materials.append(m)
 for i,poly in enumerate(mesh.polygons):poly.material_index=indices[i] if indices else 0;poly.use_smooth=smooth
 mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);parts.append(o)
def tube(name,path,radii,material,n=10):
 verts=[];faces=[]
 for i,v in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();right=axis.cross(Vector((0,1,0))).normalized();back=axis.cross(right)
  for j in range(n):
   a=math.tau*j/n;verts.append(v+(math.cos(a)*right+math.sin(a)*back)*unit*radii[i])
 for i in range(len(path)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 faces.extend([tuple(reversed(range(n))),tuple((len(path)-1)*n+i for i in range(n))]);create(name,verts,faces,[material],smooth=True)
def shaft(y):
 t=(y-188)/237
 return at(168.5+9*t,y,5*t)
tube('Ash spear haft',[shaft(y) for y in (85,112,158,188,270,345,419,425)],[2.5,2.9,2.6,2.48,2.4,2.25,2.1,1.75],ash,12)
for j in range(3):
 path=[]
 for i in range(70):
  y=88+i*(333/69);r=2.48-(y-188)*.0016;a=(y-188)*.0039+math.tau*j/3
  path.append(shaft(y)+Vector((math.cos(a),math.sin(a),0))*r*unit)
 tube('Haft grain',path,[.15]*len(path),wood,5)
for y,r,h in [(88,3.1,9),(100,3.2,1.4),(111,3.2,1.4),(172,2.9,2),(404,2.5,1.5),(422,2.28,5)]:
 tube('Iron ferrule',[shaft(y-h/2),shaft(y+h/2)],[r,r*.99],iron)
# The narrow asymmetric iron head is modeled with a raised spine and four bevel faces.
rings=[(89,3.25),(85,5.7),(82,4.3),(70,4.0),(59,3.45),(48,2.0),(36,.15)]
verts=[];faces=[];slots=[]
for y,r in rings:
 c=shaft(y);verts.extend([c+Vector((-r*.80,0,0))*unit,c+Vector((.1,-min(1.9,r*.6),0))*unit,c+Vector((r*1.07,0,0))*unit,c+Vector((.1,min(1.9,r*.6),0))*unit])
for i in range(len(rings)-1):
 for j in range(4):
  faces.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j));slots.append(1 if j==0 else 0)
faces.append((3,2,1,0));slots.append(0)
create('Asymmetric forged spearhead',verts,faces,[iron,edge],slots)
wrap=[]
for i in range(125):
 t=i/124;a=t*math.tau*6.3
 wrap.append(shaft(107+25*t)+Vector((math.cos(a),math.sin(a),0))*2.92*unit)
tube('Rawhide throat lacing',wrap,[.47]*len(wrap),cord,6)
pendant_top=shaft(125);pendant=at(157.5,149,-1.5)
tube('Hanging lanyard',[pendant_top,at(157.5,137,-1),pendant],[.60,.46,.46],cord,6)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=2.9*unit,location=pendant);orb=bpy.context.object;orb.name='Brass counterweight';orb.scale=(1,.84,1.24);orb.data.materials.append(bronze);parts.append(orb)
bpy.ops.object.select_all(action='DESELECT')
for obj in parts:obj.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();prop=bpy.context.object;prop.name='Bram Caul iron spear'
m=prop.matrix_world.copy();prop.parent=rig;prop.matrix_world=m;prop.vertex_groups.new(name='hand.R').add(list(range(len(prop.data.vertices))),1,'REPLACE');prop.modifiers.new('Right hand grip','ARMATURE').object=rig
dest=out/'bram-caul-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');prop=bpy.data.objects['Bram Caul iron spear'];body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o!=prop and o.vertex_groups.get('shin.R')),key=lambda o:len(o.data.vertices))
def posed(o):
 bpy.context.view_layer.update();return points(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posed(prop);skin=posed(body);shin=body.vertex_groups['shin.R'].index;leg=[v.index for v in body.data.vertices if any(g.group==shin and g.weight>.75 for g in v.groups)]
assert len(leg)>10;report={}
for name in ('hand.R','forearm.R','upper_arm.R','hand.L','shin.R','thigh.R'):
 joint=rig.pose.bones[name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.42
 now=posed(prop);posedleg=posed(body)[leg];travel=float(np.linalg.norm(now-rest,axis=1).max()/span[2]);lt=float(np.median(np.linalg.norm(posedleg-skin[leg],axis=1))/span[2])
 aa=rest-rest.mean(0);bb=now-now.mean(0);u,_,v=np.linalg.svd(aa.T@bb);err=float(np.linalg.norm(aa@u@v-bb,axis=1).max()/span[2])
 assert err<1e-4 and (travel>.025 and lt<.002 if name in ('hand.R','forearm.R','upper_arm.R') else travel<.0001),(name,travel,lt,err)
 if name in ('shin.R','thigh.R'):assert lt>.01,(name,lt)
 report[name]={'spearTravel':travel,'rigidError':err,'shinTravel':lt,'shinSamples':len(leg)};joint.rotation_euler.x=0
(out/'spear-pose-review.json').write_text(json.dumps(report,indent=2));print('6 reimported independent spear and leg checks passed')

