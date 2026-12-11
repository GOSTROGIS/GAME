"""Build the Beadle's open keyhole, seven rotating keys, five resonators and twelve independent crescents."""
from pathlib import Path
import bpy,bmesh,math,json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;g=w/'GAME';out=w/'polished-renders/resonance_beadle'
forms=json.loads((out/'beadle-forms.json').read_text());row=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/resonance_beadle')
bpy.ops.wm.read_factory_settings(use_empty=True)
def point(x,y,z):return Vector(((x-245)/240,z/240,(640-y)/240))
def material(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
bronze=material('Oil-dark key shaft',(.110,.066,.039),.71,.46);worn=material('Worn golden edge',(.235,.160,.095),.76,.42);iron=material('Lock recess iron',(.041,.038,.045),.58,.58)
texture=bpy.data.images.load(str(g/row['concept']));texture.pack();paint=material('Painted resonance shell',(1,1,1),.30,.59)
node=paint.node_tree.nodes.new('ShaderNodeTexImage');node.image=texture;paint.node_tree.links.new(node.outputs['Color'],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
materials=[bronze,worn,iron,paint]
keys=[('treble',(245,293,-14),(245,196,-9),None),('third',(208,347,-17),(141,306,-27),(17,32,-.42)),('fifth',(172,375,-12),(104,390,-2),(12,18,-.15)),('seventh',(297,366,-14),(443,298,-34),(23,34,.35)),('bass',(215,426,-17),(178,528,-24),(23,17,-.60)),('pedal',(245,417,-15),(245,510,-8),(17,9,.05)),('broken',(319,434,1),(365,475,17),None)]
rig=bpy.data.objects.new('Resonance Beadle',bpy.data.armatures.new('Harmonic registration'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
 ob=rig.data.edit_bones.new(name);ob.head=point(*a);ob.tail=point(*b)
 if parent:ob.parent=rig.data.edit_bones[parent]
bone('barrel',(245,371,0),(245,298,0))
for f in forms:
 x,y,z=f['center'];bone(f['name'],(x-11,y+14,z),(x+12,y-14,z),'barrel')
for n,a,b,_ in keys:bone('key.'+n,a,b,'barrel')
bpy.ops.object.mode_set(mode='OBJECT')
def bind(o,n):
 o.parent=rig;o.vertex_groups.new(name=n).add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Independent harmonic control','ARMATURE').object=rig
def uv(mesh):
 layer=mesh.uv_layers.new(name='Source projection')
 for lp in mesh.loops:
  x,_,z=mesh.vertices[lp.vertex_index].co;layer.data[lp.index].uv=((245+x*240)/493,1-(640-z*240)/740)
for f in forms:
 n=f['name'];data=np.load(out/(n+'.npz'));pt=data['points'];tri=data['faces'];data.close();xyz=np.column_stack(((pt[:,0]-245)/240,pt[:,2]/240,(640-pt[:,1])/240))
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(xyz.tolist(),[],tri.tolist());mesh.update();bm=bmesh.new();bm.from_mesh(mesh)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(mesh);bm.free();ob=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
 mod=ob.modifiers.new('Preserve crescent contours','DECIMATE');mod.ratio=.32;bpy.ops.object.modifier_apply(modifier=mod.name);ob.data.materials.append(paint);uv(ob.data)
 for poly in ob.data.polygons:poly.use_smooth=True
 bind(ob,n)
verts=[];faces=[];slots=[];names=[];smooth=[]
def vertex(p,n):i=len(verts);verts.append(point(*p));names.append(n);return i
def face(idx,slot,sm):faces.append(idx);slots.append(slot);smooth.append(sm)
def tube(path,radii,slot,n,segments=12):
 rings=[]
 for i,p in enumerate(path):
  p=Vector(p);axis=(Vector(path[min(len(path)-1,i+1)])-Vector(path[max(0,i-1)])).normalized()
  a=axis.cross(Vector((0,0,1)) if abs(axis.z)<.94 else Vector((1,0,0))).normalized();b=axis.cross(a)
  rings.append([vertex(p+radii[i]*(a*math.cos(t)+b*math.sin(t)),n) for t in np.linspace(0,math.tau,segments,endpoint=False)])
 for a,b in zip(rings,rings[1:]):
  for i in range(segments):face((a[i],a[(i+1)%segments],b[(i+1)%segments],b[i]),slot,True)
 face(tuple(reversed(rings[0])),slot,True);face(rings[-1],slot,True)
def block(center,a,b,c,slot,n):
 ctr=Vector(center);a=Vector(a);b=Vector(b);c=Vector(c);inds=[vertex(ctr+sa*a+sb*b+sc*c,n) for sc in (-1,1) for sa,sb in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for ix in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:face([inds[i] for i in ix],slot,False)
def resample(path,num):
 p=np.array(path+path[:1],dtype='f');lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 return np.stack([np.interp(np.linspace(0,lengths[-1],num,endpoint=False),lengths,p[:,j]) for j in (0,1)],axis=1)
outer=[(242,306),(258,309),(273,318),(281,330),(284,344),(281,356),(273,367),(281,384),(283,402),(280,413),(264,419),(241,423),(216,417),(205,411),(204,400),(209,383),(216,367),(208,358),(204,346),(207,331),(216,316),(231,310)]
inner=[(242,330),(251,331),(261,337),(265,345),(264,352),(261,357),(255,362),(260,378),(264,391),(256,395),(246,397),(240,397),(234,397),(224,394),(220,392),(223,383),(230,362),(226,358),(222,354),(221,346),(225,337),(233,332)]
oo=resample(outer,96);ii=resample(inner,96);rings=[]
for t,depth in [(0,12),(0,-15),(.07,-21),(.27,-24),(.72,-23),(.94,-20),(1,-15),(1,12)]:
 xy=oo*(1-t)+ii*t;rings.append([vertex((x,y,depth),'barrel') for x,y in xy])
for i,(a,b) in enumerate(zip(rings,rings[1:]+rings[:1])):
 for j in range(len(a)):face((a[j],a[(j+1)%len(a)],b[(j+1)%len(a)],b[j]),3 if i in (2,3,4) else 0 if i==0 else 2 if i>=6 else 1,True)
for x,y in [(221,324),(241,316),(263,324),(214,347),(274,348),(217,400),(240,412),(270,402)]:
 tube([(x,y,-20),(x,y,-24.8),(x,y,-25.5)],[2.1,2.1,1.4],1,'barrel',8)
for f in [.13,.86]:
 xy=oo*(1-f)+ii*f;path=[(x,y,-23.7) for x,y in xy];tube(path+[path[0]],[.75]*(len(path)+1),2,'barrel',8)
# An open gear cage sits behind the escutcheon. The radial bridges leave negative space around it.
for rx,ry,dz in [(65,80,11),(58,77,19)]:
 circle=[(244+rx*math.cos(t),363+ry*math.sin(t),dz) for t in np.linspace(0,math.tau,81)]
 tube(circle,[3.8]*len(circle),2,'barrel')
for i in range(24):
 t=math.tau*i/24;co=(244+65*math.cos(t),363+80*math.sin(t),12);axis=Vector((math.cos(t),math.sin(t),0));tan=Vector((-math.sin(t),math.cos(t),0))
 block(co,axis*5.5,tan*3.8,(0,0,4.6),0,'barrel')
 if i%3==0:tube([(245+37*math.cos(t),364+47*math.sin(t),6),co],[4.1,3.7],0,'barrel')
for n,a,b,ring in keys:
 n='key.'+n;a=Vector(a);b=Vector(b);axis=(b-a).normalized();tangent=axis.cross(Vector((0,0,1))).normalized()
 if ring:
  rx,ry,angle=ring;outline=[]
  for theta in np.linspace(0,math.tau,81):
   x=rx*math.cos(theta);y=ry*math.sin(theta);dx=x*math.cos(angle)-y*math.sin(angle);dy=x*math.sin(angle)+y*math.cos(angle)
   toward=(-dx*axis.x-dy*axis.y)/max(rx,ry);shrink=1-.32*max(toward,0)**3
   outline.append(b+Vector((dx*shrink,dy*shrink,.19*dy-.11*dx)))
  tube(outline,[2.8 if n in ('key.fifth','key.pedal') else 3.6]*len(outline),3,n,14);endpoint=min(outline,key=lambda v:(v-a).length)
 else:endpoint=b
 line=[a.lerp(endpoint,t) for t in (0,.14,.24,.76,.93,1)]
 rad=4.0 if n in ('key.treble','key.seventh','key.bass') else 3
 tube(line,[rad*1.24,rad,rad,rad,rad*1.12,rad*.88],0,n,16)
 for t,r0 in [(.04,1.48),(.14,1.20),(.81,1.28),(.89,1.58),(.97,1.45)]:
  q=a.lerp(endpoint,t);tube([q-axis*.85,q+axis*.85],[rad*r0]*2,1,n,16)
 base=a+axis*4;sign=-1 if n in ('key.treble','key.bass') else 1
 block(base+tangent*6*sign,tangent*6,axis*4,(0,0,2.1),0,n)
 for s in (2,9):block(base+tangent*s*sign+axis*4.4,tangent*1.8,axis*2.5,(0,0,1.95),1,n)
 for t in [.20,.72]:
  q=a.lerp(endpoint,t);tube([q-axis*.55,q+axis*.55],[rad*1.08]*2,1,n,14)
mesh=bpy.data.meshes.new('Hollow barrel and rotary keys');mesh.from_pydata(verts,[],faces);mesh.update()
for m in materials:mesh.materials.append(m)
im=texture;pix=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(pix);pix=pix.reshape(im.size[1],im.size[0],4)
for i,p in enumerate(mesh.polygons):
 slot=slots[i];sx=np.clip((245+p.center.x*240)/493,0,1);sy=np.clip(1-(640-p.center.z*240)/740,0,1)
 brightness=pix[min(int(sy*im.size[1]),im.size[1]-1),min(int(sx*im.size[0]),im.size[0]-1),:3].max()
 if slot==3 and (p.normal.y>.3 or brightness<.013):slot=0
 if slot==0 and p.normal.y<-.38 and brightness>.026:slot=3
 if i<96*8 and p.center.y*240< -15:slot=3
 p.material_index=slot;p.use_smooth=smooth[i]
uv(mesh);ob=bpy.data.objects.new('Seven rotating keys and keyhole',mesh);bpy.context.collection.objects.link(ob);ob.parent=rig
for n in set(names):ob.vertex_groups.new(name=n).add([i for i,s in enumerate(names) if s==n],1,'REPLACE')
ob.modifiers.new('Key rotation','ARMATURE').object=rig
dest=out/'resonance-beadle-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in [ob.evaluated_get(dg) for ob in objs]])
labels=[]
for o in objs:
 for vert in o.data.vertices:labels.append(o.vertex_groups[max(vert.groups,key=lambda g:g.weight).group].name)
labels=np.array(labels);rest=coords();span=np.ptp(rest[:,2]);report={}
for n in ['key.'+k[0] for k in keys]+['moon.'+str(i) for i in range(1,13)]+['bell.'+str(i) for i in range(1,6)]:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';axis=1 if n.startswith('key.') else 0;b.rotation_euler[axis]=.52
 v=coords();moving=labels==n;d=np.linalg.norm(v-rest,axis=1)/span;travel=float(np.quantile(d[moving],.95));still=float(d[~moving].max())
 assert travel>.0015 and still<.0002,(n,travel,still)
 report[n]={'movedVertices':int(moving.sum()),'relativeTravel':travel,'otherMaxTravel':still};b.rotation_euler[axis]=0
(out/'resonance-pose-review.json').write_text(json.dumps(report,indent=2));print('24 isolated key, moon and bell controls passed')

