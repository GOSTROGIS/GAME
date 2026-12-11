"""Build an articulated spectral conductor from five independent volumes and a separate brass baton."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,math
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/choirmaster_without_lungs'
bpy.ops.wm.read_factory_settings(use_empty=True)
def xyz(x,y,d):return ((x-240)/270,d/270,(640-y)/270)
def cen(x,y):
 return 8*np.sin((y-150)/86)+9*np.sin((x+y*.24)/52)+.20*(x-232)+27*np.exp(-((x-385)/63)**2-((y-406)/180)**2)-27*np.exp(-((x-316)/56)**2-((y-189)/110)**2)-13*np.exp(-((x-248)/53)**2-((y-160)/83)**2)
def at(x,y,offset=0):return Vector(xyz(x,y,cen(x,y)+offset))
def mat(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
texture=bpy.data.images.load(str(out/'spectral-paint.png'));texture.pack()
def surf(name,metal,rough,transparent):
 m=mat(name,(1,1,1),metal,rough);tree=m.node_tree;n=tree.nodes.new('ShaderNodeTexImage');n.image=texture
 bs=tree.nodes.get('Principled BSDF');tree.links.new(n.outputs['Color'],bs.inputs['Base Color'])
 if transparent:
  m.surface_render_method='DITHERED';tree.links.new(n.outputs['Alpha'],bs.inputs['Alpha'])
 return m
veil=surf('Violet gossamer',.05,.69,True);plate=surf('Worn silver moon scales',.52,.53,False);lips=surf('Burnished voice lips',.58,.49,False)
brass=mat('Dark bronze baton',(.18,.096,.043),.71,.43);bright=mat('Polished bronze ferrule',(.32,.205,.11),.7,.36);wisp=mat('Whisper filament',(.068,.034,.080),.1,.80)
rig=bpy.data.objects.new('Choirmaster Without Lungs',bpy.data.armatures.new('Conductor and orbiting sickles'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,h,t,parent=None):
 b=rig.data.edit_bones.new(name);b.head=h;b.tail=t
 if parent:b.parent=rig.data.edit_bones[parent]
bone('chorus',at(177,428),at(196,327))
bone('voice',at(200,267),at(255,139),'chorus')
armpts=[(234,315),(306,284),(346,236),(313,166)]
armnames=['sleeve.root','sleeve.elbow','baton.grip']
for i,n in enumerate(armnames):bone(n,at(*armpts[i]),at(*armpts[i+1]),armnames[i-1] if i else 'chorus')
tailpts=[(331,321),(397,336),(430,406),(422,487),(379,559),(316,602),(207,638)]
tailnames=['tail.yoke','tail.crown','tail.upper','tail.lower','tail.sweep','tail.tip']
for i,n in enumerate(tailnames):bone(n,at(*tailpts[i]),at(*tailpts[i+1]),tailnames[i-1] if i else 'chorus')
orbits=[]
for i,(x,y,z) in enumerate([(111,121,-15),(72,190,17),(52,280,5),(53,386,-24)]):
 n='orbit.'+str(i+1);orbits.append(n);bone(n,Vector(xyz(x,y,z)),Vector(xyz(x+31,y+22,z+8)),'chorus')
bpy.ops.object.mode_set(mode='OBJECT')
def transition(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def chain(x,y,path):
 a=np.array(path);d=np.diff(a,axis=0);length=np.linalg.norm(d,axis=1);cum=np.r_[0,np.cumsum(length)];xy=np.column_stack((x,y))
 dist=[];prog=[]
 for i,(start,axis) in enumerate(zip(a,d)):
  t=np.clip((xy-start)@axis/(axis@axis),0,1);dist.append(np.linalg.norm(xy-start-t[:,None]*axis,axis=1));prog.append(cum[i]+t*length[i])
 ds=np.array(dist).T;where=ds.argmin(1);s=np.array(prog).T[np.arange(len(x)),where]
 cuts=[np.ones(len(x)),*[transition(.5+(s-c)/28) for c in cum[1:-1]],np.zeros(len(x))]
 return np.array([a-b for a,b in zip(cuts,cuts[1:])]).T
def weights(x,y):
 arm=transition((x-245)/49)*transition((335-y)/38);v=transition((290-y)/61)*(1-transition((x-270)/29))*(1-arm)
 tail=np.maximum(transition((x-297)/62)*transition((y-268)/45),transition((y-504)/43)*transition((x-184)/33))*(1-arm)*(1-v)
 return np.column_stack([np.maximum(0,1-arm-v-tail),v,arm[:,None]*chain(x,y,armpts),tail[:,None]*chain(x,y,tailpts)])
names=['chorus','voice',*armnames,*tailnames]
def bind(ob,group_names,arr):
 gr=[ob.vertex_groups.new(name=n) for n in group_names]
 for i,row in enumerate(arr):
  kept=np.argsort(row)[-4:];total=sum(row[j] for j in kept)
  for j in kept:
   if row[j]>1e-7:gr[j].add([i],float(row[j]/total),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Chorus articulation','ARMATURE').object=rig
def single(ob,n):
 ob.vertex_groups.new(name=n).add(list(range(len(ob.data.vertices))),1,'REPLACE');ob.parent=rig;ob.modifiers.new('Conductor grip','ARMATURE').object=rig
# Reduce in object space before projection, keeping all holes and separate crescent silhouettes.
for k in range(5):
 with np.load(out/('form-'+str(k)+'.npz')) as data:points=data['points'];tri=data['faces']
 mesh=bpy.data.meshes.new('Crescent spectral volume');points=np.column_stack(xyz(points[:,0],points[:,1],points[:,2]))
 mesh.from_pydata(points.tolist(),[],tri.tolist());mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(mesh);bm.free()
 ob=bpy.data.objects.new('Violet conductor mantle' if k==0 else 'Detached resonance crescent '+str(k),mesh);bpy.context.collection.objects.link(ob)
 bpy.context.view_layer.objects.active=ob;dec=ob.modifiers.new('Triangulated silhouette detail','DECIMATE');dec.ratio=.16 if k==0 else .34
 bpy.ops.object.modifier_apply(modifier=dec.name)
 mesh=ob.data;co=np.array([tuple(v.co) for v in mesh.vertices]);x=240+co[:,0]*270;y=640-co[:,2]*270
 uv=mesh.uv_layers.new(name='Canonical surface');mesh.materials.append(veil);mesh.materials.append(plate);mesh.materials.append(lips)
 for poly in mesh.polygons:
  ids=poly.vertices[:];sx=float(np.mean(x[list(ids)]));sy=float(np.mean(y[list(ids)]))
  shell=k and sx<((105,62,45,47)[k-1]+22) or (sx>363 and sy>297 and abs((sx-290)/150)**2+abs((sy-434)/188)**2>.76)
  lip=sy<210 and 197<sx<280 or 197<sx<277 and 195<sy<244 and ((sx-238)/45)**2+((sy-220)/25)**2>.53
  poly.material_index=1 if shell else 2 if lip else 0;poly.use_smooth=True
  for li in poly.loop_indices:
   j=mesh.loops[li].vertex_index;uv.data[li].uv=(x[j]/480,1-y[j]/720)
 if k:single(ob,orbits[k-1])
 else:bind(ob,names,weights(x,y))
def rod(name,path,rr,m,binding):
 vs=[];faces=[];n=8
 for i,p0 in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
  r=axis.cross(Vector((0,1,0)) if abs(axis.y)<.9 else Vector((1,0,0))).normalized();s=axis.cross(r)
  for j in range(n):vs.append(p0+(r*math.cos(j*math.tau/n)+s*math.sin(j*math.tau/n))*rr[i]/270)
 for i in range(len(path)-1):
  for j in range(n):faces.append((n*i+j,n*i+(j+1)%n,n*(i+1)+(j+1)%n,n*(i+1)+j))
 faces.extend([tuple(reversed(range(n))),tuple((len(path)-1)*n+j for j in range(n))])
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.materials.append(m);mesh.update()
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
 for f in mesh.polygons:f.use_smooth=True
 if isinstance(binding,str):single(ob,binding)
 else:
  xx=np.array([240+p.x*270 for p in vs]);yy=np.array([640-p.z*270 for p in vs]);bind(ob,names,weights(xx,yy))
gripdepth=float(cen(313,165)-2)
def wp(x,y):return Vector(xyz(x,y,gripdepth+.027*(y-165)))
baton=[(229,273),(258,237),(284,202),(313,164),(340,127),(368,89),(395,54),(406,43),(412,41),(415,43),(414,47)]
rod('Hooked tempo baton',[wp(*v) for v in baton],[1.05,1.15,1.17,1.45,1.25,1.28,1.35,1.6,1.8,1.55,.55],brass,'baton.grip')
for t in [0,.15,.35,.64,.88]:
 a=Vector((301,180)).lerp(Vector((319,156)),t);b=a+Vector((.85,-1.2));rod('Baton ferrule',[wp(*a),wp(*b)],[1.8,1.8],bright,'baton.grip')
# Loose strands take individual depth paths through the raised sleeve and follow its bones.
for j in range(5):
 base=[(314,174),(328,197),(339,217),(341,236),(324,264),(299,288),(267,310),(238,328),(218,349),(206,370),(204,388),(214,410),(231,425)]
 pp=[]
 for i,(x0,y0) in enumerate(base):
  t=i/(len(base)-1);delta=(j-2)*2.6*math.sin(t*math.pi)
  pp.append(at(x0+delta+2*math.sin(t*5+j),y0+delta*.6,-3-3*math.sin(t*math.tau+j)))
 rod('Loose vocal filament',pp,[.10+.34*math.sin(math.pi*i/(len(pp)-1)) for i in range(len(pp))],wisp,None)
dest=out/'choirmaster-without-lungs-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and len(o.vertex_groups)>0]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (src.evaluated_get(dg) for src in objects)])
lab=[]
for ob in objects:
 for vert in ob.data.vertices:
  top=max(vert.groups,key=lambda g:g.weight);lab.append(ob.vertex_groups[top.group].name if top.weight>.88 else '')
lab=np.array(lab);rest=coords();h=np.ptp(rest[:,2]);report={}
for name,target,still in [(n,n,'voice') for n in orbits]+[('voice','voice','baton.grip'),('sleeve.root','baton.grip','tail.tip'),('sleeve.elbow','baton.grip','voice'),('baton.grip','baton.grip','voice'),('tail.crown','tail.tip','baton.grip'),('tail.lower','tail.tip','voice'),('tail.sweep','tail.tip','orbit.4')]:
 b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.37
 now=coords();delta=np.linalg.norm(now-rest,axis=1)/h;travel=float(np.quantile(delta[lab==target],.85));drift=float(np.median(delta[lab==still]))
 assert travel>.006 and drift<.001,(name,travel,drift)
 report[name]={'distalTravel':travel,'otherControlTravel':drift,'distalVertices':int((lab==target).sum())};b.rotation_euler.x=0
(out/'chorus-pose-review.json').write_text(json.dumps(report,indent=2));print('11 reimported independent conductor, voice, tail and crescent tests passed')
