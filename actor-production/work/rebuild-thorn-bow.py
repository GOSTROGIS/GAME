"""Rebuild the Thorn Poacher's thornwood bow and taut cord on the selected hand rig."""
import bpy,bmesh,json,math,random
import numpy as np
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent
slug='thorn_poacher';d=w/'actor-drafts/origins'/slug;out=w/'polished-renders'/slug;out.mkdir(exist_ok=True,parents=True)
src=d/'landmark-distal-torso-inset-rig.glb'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
bpy.context.view_layer.update()
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('hand.L'))
def points(obj):return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=points(body);lo=p.min(0);hi=p.max(0);ctr=(lo+hi)/2
u=float(max((hi-lo)[[0,2]])*1.16/480)
def projected(pt):return (240+(pt[0]-ctr[0])/u,240-(pt[2]-ctr[2])/u)
screen=np.array([projected(pt) for pt in p])
grip=np.array((294.,248.))
idx=np.argpartition(np.linalg.norm(screen-grip,axis=1),60)[:60]
depth=float(np.median(p[idx,1]))
def co(x,y,z=0):return Vector((ctr[0]+(x-240)*u,depth+z*u,ctr[2]-(y-240)*u))
# Excise the filled triangle and the seized stave without cropping the wrist or cloak.
bm=bmesh.new();bm.from_mesh(body.data)
cut=[]
line=[(150,305),(199,302),(209,297),(219,296),(232,298),(240,300),(249,297),(259,291),(265,285),(275,286)]
for v in bm.verts:
 x,y=projected(body.matrix_world@v.co)
 # Recover the negative space between the tunic and glove in the source painting.
 gap=[(207,272,272),(213,273,275),(220,275,279),(229,276,283),(236,278,285),(243,277,288),(247,276,289),(252,276,285),(258,276,280),(261,277,277)]
 yy,left,right=zip(*gap)
 gap_inside=yy[0]<y<yy[-1] and np.interp(y,yy,left)-.45<x<np.interp(y,yy,right)+.45
 if gap_inside or (148<y<275 and x>np.interp(y,*zip(*line))):cut.append(v)
bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(body.data);bm.free()
parts=[]
def material(name,color,rough=.74):
 m=bpy.data.materials.new(name);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
 return m
bark=material('Dark thornwood',(.061,.034,.018));hazel=material('Exposed grain',(.105,.065,.032));moss=material('Lichen',(.106,.125,.043));tip=material('Polished thorn',(.20,.152,.085));leather=material('Worn hand wrap',(.101,.060,.034));cord=material('Waxed flax',(.24,.188,.121))
def tube(name,path,radii,mat,sides=8,aspect=1):
 verts=[];faces=[]
 for i,pnt in enumerate(path):
  a=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
  normal=a.cross(Vector((0,1,0))).normalized();other=a.cross(normal).normalized()
  for j in range(sides):
   angle=math.tau*j/sides
   verts.append(pnt+(normal*math.cos(angle)+other*aspect*math.sin(angle))*radii[i]*u)
 for i in range(len(path)-1):
  for j in range(sides):faces.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 faces.extend([tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))])
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.materials.append(mat);data.update()
 o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o)
 for f in data.polygons:f.use_smooth=True
 parts.append(o)
# The concept's recurved top limb has a hooked nock and short alternating side thorns.
# The lower limb passes in front of the coat and underneath the forearm at rest.
nodes=[(215,326,-2,.6),(220,327,-1,1),(229,326,-1,1.25),(242,320,-1,1.62),(254,310,-2,2.0),(265,298,-3,2.3),(273,284,-3,2.5),(278,269,-3,2.6),(283,260,-2,2.8),(290,254,-1,2.95),(296,248,0,2.9),(303,241,-1,3),(313,236,-2,3.3),(320,231,-2,3.45),(326,224,-3,3.4),(331,212,-4,3.15),(333,199,-4,2.8),(335,187,-3,2.4),(339,176,-2,2.05),(345,168,-1,1.55),(352,163,0,1.1),(360,161,1,.45)]
pts=[co(x,y,z) for x,y,z,r in nodes];radii=[t[3] for t in nodes];tube('Knotted thornwood limbs',pts,radii,bark,10,.72)
# Narrow sapwood ridges spiral around the otherwise dark limbs.
for j in range(3):
 rib=[]
 for i,(pt,rad) in enumerate(zip(pts,radii)):
  axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();n=axis.cross(Vector((0,1,0))).normalized();m=axis.cross(n)
  a=i*.78+j*2.09;rib.append(pt+u*rad*(.88*math.cos(a)*n+.66*math.sin(a)*m))
 tube('Grain',rib,[max(.14,r*.12) for r in radii],[hazel,moss,bark][j],5)
rng=random.Random(41)
for i in [2,3,4,5,6,7,12,13,14,15,16,17,18,19]:
 p0=pts[i];axis=(pts[i+1]-pts[i-1]).normalized();n=axis.cross(Vector((0,1,0))).normalized()*(1 if i%2 else -1)
 delta=(n*rng.uniform(3,6)+axis*rng.uniform(1,3)+Vector((0,rng.uniform(-2,2),0)))*u
 tube('Thorn', [p0,p0+delta*.72,p0+delta+axis*u*1.35],[radii[i]*.50,.70,.08],tip if i%4==0 else bark,6)
# Wound leather grip and a closed flax string through the two nocks.
a=pts[9];b=pts[11];axis=(b-a).normalized();n=axis.cross(Vector((0,1,0))).normalized();m=axis.cross(n)
wrap=[]
for i in range(96):
 t=i/95;ang=t*math.tau*5.4;wrap.append(a.lerp(b,t)+3.0*u*(math.cos(ang)*n+.77*math.sin(ang)*m))
tube('Spiral hand wrap',wrap,[.55]*len(wrap),leather,5)
tube('Flax bowstring',[pts[0],pts[-1]],[.37,.37],cord,7)
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();prop=bpy.context.object;prop.name='Thornwood bow and waxed flax string'
mat=prop.matrix_world.copy();prop.parent=rig;prop.matrix_world=mat;prop.vertex_groups.new(name='hand.L').add(list(range(len(prop.data.vertices))),1,'REPLACE');prop.modifiers.new('Left hand grip','ARMATURE').object=rig
dest=out/'thorn-poacher-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');prop=bpy.data.objects['Thornwood bow and waxed flax string']
def posepoints():
 bpy.context.view_layer.update();return points(prop.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posepoints();report={}
for name in ['hand.L','forearm.L','upper_arm.L','hand.R','thigh.L']:
 joint=rig.pose.bones[name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.43
 cur=posepoints();a=rest-rest.mean(0);b=cur-cur.mean(0);uu,_,vv=np.linalg.svd(a.T@b);err=np.max(np.linalg.norm(a@uu@vv-b,axis=1))/(hi-lo)[2]
 travel=float(np.linalg.norm(cur-rest,axis=1).max()/(hi-lo)[2])
 assert err<1e-4 and (travel>.012 if name in ('hand.L','forearm.L','upper_arm.L') else travel<.001),(name,err,travel)
 report[name]={'rigidError':float(err),'maxTravelInHeights':travel};joint.rotation_euler.x=0
(out/'bow-pose-review.json').write_text(json.dumps(report,indent=2));print('5 reimported bow independence and stiffness checks passed')

