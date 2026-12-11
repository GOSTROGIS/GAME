"""Resurface the Cinder Mason's flanks and fit a layered backplate to the corrected mesh."""
from pathlib import Path
import bpy,bmesh,math,json,hashlib
import numpy as np
from mathutils import Vector,kdtree
w=Path(__file__).resolve().parent;out=w/'polished-renders/cinder_mason';src=w/'actor-drafts/origins/cinder_mason/landmark-surface-rig.glb'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='3f68837f381a257a3a3d410e2d1db4aab90f91ceae08b4668fb778c5f818df28'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src));bpy.context.view_layer.update()
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis')),key=lambda o:len(o.data.vertices))
def coords(ob):return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
p=coords(body);lo=p.min(0);hi=p.max(0);c=(lo+hi)/2;unit=float(max((hi-lo)[[0,2]])*1.16/480)
def screen(pts):return np.column_stack((240+(pts[:,0]-c[0])/unit,240-(pts[:,2]-c[2])/unit))
xy=screen(p)
gap=[(158,302,302),(168,300,304),(181,301,310),(188,307,313),(203,309.5,315.5),(216,309.3,317),(224,308,315),(232,306,309),(235,307,307)]
yy,left,right=zip(*gap)
bm=bmesh.new();bm.from_mesh(body.data)
kill=[v for v in bm.verts if yy[0]<xy[v.index,1]<yy[-1] and np.interp(xy[v.index,1],yy,left)<xy[v.index,0]<np.interp(xy[v.index,1],yy,right)]
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(body.data);bm.free();p=coords(body);xy=screen(p)
# Local depth identifies the unseen side for each limb, including arms in front of the torso.
ix=np.clip((xy[:,0]//3).astype(int),0,160);iy=np.clip((xy[:,1]//3).astype(int),0,160)
near=np.full((161,161),np.inf);far=-near.copy();np.minimum.at(near,(iy,ix),p[:,1]);np.maximum.at(far,(iy,ix),p[:,1])
front=np.min([near[(iy+j).clip(0,160),(ix+i).clip(0,160)] for i in range(-2,3) for j in range(-2,3)],axis=0)
back=np.max([far[(iy+j).clip(0,160),(ix+i).clip(0,160)] for i in range(-2,3) for j in range(-2,3)],axis=0)
ratio=(p[:,1]-front)/np.maximum(back-front,unit);f=np.clip((ratio-.26)/.52,0,1);f=f*f*(3-2*f)
# Weld UV seam positions for smoothing calculations only; keep existing topology and skin weights.
un,inv=np.unique(np.round(p,7),axis=0,return_inverse=True);inv=inv.ravel()
edges=np.array([e.vertices[:] for e in body.data.edges]);edges=np.unique(np.sort(inv[edges],axis=1),axis=0);si=np.r_[edges[:,0],edges[:,1]];di=np.r_[edges[:,1],edges[:,0]]
cnt=np.bincount(si,minlength=len(un));buf=un.copy();amount=np.zeros(len(un));np.maximum.at(amount,inv,f)
for i in range(13):
 new=np.column_stack([np.bincount(si,weights=buf[di,axis],minlength=len(un))/np.maximum(cnt,1) for axis in range(3)])
 buf+=.61*(new-buf)*amount[:,None]*(cnt>0)[:,None]
diff=buf[inv]-un[inv];diff[:,0]*=.6;diff[:,2]*=.42
scale=np.minimum(1,(4.3*unit)/np.maximum(np.linalg.norm(diff,axis=1),1e-12));p2=p+diff*scale[:,None]
matinv=body.matrix_world.inverted()
for v,pt in zip(body.data.vertices,p2):v.co=matinv@Vector(pt)
body.data.update();xy=screen(p2)
def material(name,color,rough=.7,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return m
atlas=bpy.data.images.load(str(out/'backplate-atlas.png'));atlas.pack()
def painted(name,rough,metal):
 m=material(name,(.1,.1,.1),rough,metal);n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=atlas;m.node_tree.links.new(n.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);return m
hide=painted('Smoke-tanned hide and work cloth',.84,0);steel=painted('Hammered charcoal steel',.61,.35)
brass=material('Recessed brass fasteners',(.16,.092,.038),.59,.62);iron=material('Polished bound edge',(.070,.056,.041),.55,.52);strap=material('Waxed bridle leather',(.054,.033,.021),.73,0)
hideidx=len(body.data.materials);body.data.materials.append(hide);steelidx=len(body.data.materials);body.data.materials.append(steel)
layer=body.data.uv_layers.active.data;repaired=0
for poly in body.data.polygons:
 vi=np.array(poly.vertices[:]);vfrac=float(np.mean(ratio[vi]));sx,sy=xy[vi].mean(0)
 if vfrac<.33:continue
 poly.material_index=steelidx if 99<sy<184 and 207<sx<306 else hideidx
 normal=(body.matrix_world.to_3x3().inverted().transposed()@poly.normal).normalized()
 lateral=abs(normal.x)>.64 and abs(normal.y)<.68
 for li in poly.loop_indices:
  j=body.data.loops[li].vertex_index;x,y=xy[j]
  if lateral:
   center_x=254 if y<186 or 207<x<301 and y<294 else 224 if x<254 and y>294 else 295 if y>294 else 185 if x<254 else 319
   x=center_x+np.clip((p2[j,1]-c[1])/unit,-22,22)*.55
  layer[li].uv=(x/480,1-y/480)
 repaired+=1
tree=kdtree.KDTree(len(p2))
for i,(x,y) in enumerate(xy):tree.insert((x,y,0),i)
tree.balance()
def back_at(x,y):
 hits=tree.find_n((x,y,0),72);ids=np.array([idx for _,idx,ds in hits]);depth=np.quantile(p2[ids,1],.90);pick=ids[np.argmin(np.abs(p2[ids,1]-depth))];return depth,pick
vertices=[];uvcoords=[];bindings=[];faces=[];slots=[]
def vtx(x,y,offset):
 dy,idx=back_at(x,y);j=len(vertices);vertices.append((c[0]+(x-240)*unit,dy+offset*unit,c[2]-(y-240)*unit));uvcoords.append((x/480,1-y/480));bindings.append(idx);return j
def face(ids,mat):faces.append(tuple(ids));slots.append(mat)
# Three overlapping lames and a pair of fastening straps follow the real dorsal contour.
for top,rows in [(0,[(98,16,2.9),(105,32,3.6),(115,38,3.8),(131,37,3.5),(142,32,3.6)]),(1,[(137,33,3.7),(149,32,4),(161,31,3.8)]),(2,[(157,31,3.7),(170,30,3.5),(182,26,3.6)])]:
 rings=[]
 for row,(y,width,off) in enumerate(rows):
  rings.append([vtx(254+q*width,y+3*(1-abs(q))+(2.5 if top==0 and row==0 else 0)*(1-q*q),off) for q in np.linspace(-1,1,17)])
 for a,b in zip(rings,rings[1:]):
  for j in range(16):face((a[j],a[j+1],b[j+1],b[j]),0)
 for side_idx in [0,-1]:
  ids=[ring[side_idx] for ring in rings];inner=[]
  for i in ids:
   x=240+(vertices[i][0]-c[0])/unit;y=240-(vertices[i][2]-c[2])/unit
   inner.append(vtx(x,y,-3.7))
  for j in range(len(ids)-1):face((ids[j],ids[j+1],inner[j+1],inner[j]),1)
 for ring in [rings[0],rings[-1]]:
  outline=[]
  for idx in ring:
   x=240+(vertices[idx][0]-c[0])/unit;y=240-(vertices[idx][2]-c[2])/unit;outline.append(vtx(x,y+1.25,2.5))
  for j in range(16):face((ring[j],ring[j+1],outline[j+1],outline[j]),1)
def detail(x,y,radius):
 ri=[vtx(x+radius*math.cos(a),y+radius*math.sin(a),4.25) for a in np.linspace(0,2*math.pi,9)[:-1]];mid=vtx(x,y,5.2)
 for j in range(8):face((ri[j],ri[(j+1)%8],mid),2)
for x,y in [(223,110),(236,102),(273,103),(286,112),(226,139),(283,139),(227,158),(281,158),(231,178),(277,178)]:detail(x,y,1.2)
for side in [-1,1]:
 line=[(254+side*29,98),(254+side*23,109),(254+side*15,120),(254+side*10,127)]
 a=[vtx(x-2,y,5.4) for x,y in line];b=[vtx(x+2,y,5.4) for x,y in line]
 for j in range(len(a)-1):face((a[j],b[j],b[j+1],a[j+1]),3)
 detail(*line[-1],1.15)
mesh=bpy.data.meshes.new('Layered dorsal plate and harness');mesh.from_pydata(vertices,[],faces);mesh.update()
for m in [steel,iron,brass,strap]:mesh.materials.append(m)
uv=mesh.uv_layers.new(name='Armor atlas')
for m,poly in zip(slots,mesh.polygons):
 poly.material_index=m;poly.use_smooth=(m==0)
 for li in poly.loop_indices:uv.data[li].uv=uvcoords[mesh.loops[li].vertex_index]
obj=bpy.data.objects.new('Layered dorsal cuirass',mesh);bpy.context.collection.objects.link(obj);obj.parent=rig
groups=[obj.vertex_groups.new(name=g.name) for g in body.vertex_groups]
for i,idx in enumerate(bindings):
 for group in body.data.vertices[int(idx)].groups:groups[group.group].add([i],group.weight,'REPLACE')
obj.modifiers.new('Cuirass follows wearer','ARMATURE').object=rig
dest=out/'cinder-mason-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
report={'retouchedFaces':repaired,'originalFaces':len(body.data.polygons),'maxSurfaceChangeInHeights':float((np.linalg.norm(p2-p,axis=1).max()/(hi[2]-lo[2]))),'backplateFaces':len(faces)}
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis')),key=lambda o:len(o.data.vertices));plate=bpy.data.objects['Layered dorsal cuirass']
def posed(o):
 bpy.context.view_layer.update();return coords(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posed(body);h=np.ptp(rest[:,2]);br=posed(plate)
for name,target in [('upper_arm.R','hand.R'),('upper_arm.L','hand.L'),('thigh.R','foot.R'),('thigh.L','foot.L')]:
 b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.34
 ids=[v.index for v in body.data.vertices if any(g.group==body.vertex_groups[target].index and g.weight>.55 for g in v.groups)]
 travel=np.linalg.norm(posed(body)[ids]-rest[ids],axis=1)/h;drift=np.linalg.norm(posed(plate)-br,axis=1)/h
 assert len(ids)>10 and np.median(travel)>.009 and np.median(drift)<.005,(name,len(ids),np.median(travel),np.median(drift))
 report[name]={'strongDistalVertices':len(ids),'distalTravel':float(np.median(travel)),'plateTravel':float(np.median(drift))};b.rotation_euler.x=0
(out/'surface-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
