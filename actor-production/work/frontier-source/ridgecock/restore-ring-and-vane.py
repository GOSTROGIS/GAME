"""Restore broken fixtures on already rigged, painted animals. Run in portable Blender."""
from pathlib import Path
from mathutils import Vector
import bpy,bmesh,numpy as np,math,sys,json,hashlib
w=Path(__file__).resolve().parent;slug=sys.argv[-1];d=w/'polished-renders'/slug;bird=slug=='ridgecock';k='vane' if bird else 'halo'
seed=d/'source/pre-repair.glb';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(seed));main=bpy.data.objects['geometry_0'];rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');mw=main.matrix_world.copy();p=np.array([tuple(mw@v.co) for v in main.data.vertices]);lo=p.min(0);span=np.ptp(p,axis=0);unit=max(span)
def point(x,y,z):return lo+span*np.array([x,z,1-y])
def norm(a):return a/max(np.linalg.norm(a),1e-9)
for o in list(bpy.context.scene.objects):
 if o.name.startswith(('Raised detail halo','Weather vane spindle','Icosphere')):bpy.data.objects.remove(o,do_unlink=True)
parentBone='tail.tip' if bird else 'skull';main.vertex_groups.new(name=parentBone) if not main.vertex_groups.get(parentBone) else None
# Cut exactly above the original tail feathertips / skull. Blank off the cut before installing new hardware.
xmin,ycut=(.47,.188) if bird else (.475,.238)
bm=bmesh.new();bm.from_mesh(main.data);bm.verts.ensure_lookup_table();above=lambda v:((mw@v.co).z>point(0,ycut,0)[2] and (mw@v.co).x>point(xmin,0,0)[0]);vlist=[v for v in bm.verts if above(v)]
kill=set(vlist);neighbours={a for v in vlist for e in v.link_edges for a in e.verts if a not in kill};bmesh.ops.delete(bm,geom=vlist,context='VERTS');edges=[e for e in bm.edges if e.is_boundary and all(v in neighbours for v in e.verts)]
if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
bm.to_mesh(main.data);bm.free()
g=main.vertex_groups.get(k);gps=main.vertex_groups[parentBone]
if g:
 for v in main.data.vertices:
  weights={a.group:a.weight for a in v.groups}
  if g.index in weights:gps.add([v.index],weights[g.index]+weights.get(gps.index,0),'REPLACE');g.remove([v.index])
def mat(n,c,metal,rough):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*c,1);s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough;return m
gold=mat('Burnished weathered gilt',(.53,.275,.063),.79,.36);shadow=mat('Deep ochre brass patina',(.21,.093,.029),.69,.49);bright=mat('Burnished chamfer',(.73,.48,.14),.77,.29);iron=mat('Brazed oxidised copper',(.20,.079,.031),.73,.48)
def piece(name,vv,ff,mm,binding):
 m=bpy.data.meshes.new(name);m.from_pydata(vv,[],ff);m.materials.append(mm);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);o.parent=rig;o.matrix_parent_inverse=rig.matrix_world.inverted();gs={}
 for i,ws in enumerate(binding):
  for name,weight in ws:
   if name not in gs:gs[name]=o.vertex_groups.new(name=name)
   gs[name].add([i],weight,'REPLACE')
 o.modifiers.new('Poseable original skeleton','ARMATURE').object=rig
 return o
def tube(name,ps,rs,mm,key,rootKey=None,N=12):
 ps=np.array(ps);vv=[];ff=[];ww=[]
 for i,(p,r) in enumerate(zip(ps,rs)):
  ax=norm(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]);u=norm(np.cross(ax,[0,1,0] if abs(ax[1])<.85 else [0,0,1]));v=np.cross(ax,u);t=i/(len(ps)-1)
  for j in range(N):
   a=j*math.tau/N;vv.append(p+r*unit*(u*np.cos(a)+v*np.sin(a)));ww.append([(key,1)] if not rootKey else ([(rootKey,1)] if t<.001 else ([(key,1)] if t>.999 else [(rootKey,1-t),(key,t)])))
 for i in range(len(ps)-1):
  for j in range(N):ff.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
 ff.extend([tuple(reversed(range(N))),tuple(range(len(vv)-N,len(vv)))]);o=piece(name,vv,ff,mm,ww)
 for f in o.data.polygons:f.use_smooth=True
 return o
def plate(name,poly,mm):
 ps=np.array(poly);v=np.vstack((ps+[0,-unit*.0021,0],ps+[0,unit*.0021,0]));n=len(poly);f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)];return piece(name,v,f,mm,[[(k,1)]]*(n*2))
def pivot(p):
 bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');b=rig.data.edit_bones[k];b.head=rig.matrix_world.inverted()@Vector(p);b.tail=rig.matrix_world.inverted()@Vector(p+[0,0,unit*.09]);b.use_connect=False;bpy.ops.object.mode_set(mode='OBJECT')
exec(compile((w/(slug+'-fixture.py')).read_text(encoding='utf-8-sig'),slug+'-fixture','exec'))
dest=d/(slug.replace('_','-')+'-authored.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False);print('Exported',dest,hashlib.sha256(dest.read_bytes()).hexdigest())

