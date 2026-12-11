"""Restore Seln's square staff, Dain's ring-tipped crook or Avren's hand balance from the actor's own concept."""
from pathlib import Path
import math,sys,json,hashlib
import numpy as np
import bpy,bmesh
from mathutils import Vector
w=Path(__file__).resolve().parent
key=sys.argv[sys.argv.index('--')+1]
group='origins' if key=='starved_seer' else 'cast';d=w/'actor-drafts'/group/key;out=w/'polished-renders'/key;out.mkdir(parents=True,exist_ok=True)
sources={
 'starved_seer':('landmark-rig.glb','4ec9388ab95cc1daa059bcadb40f3b66b588b6f6671645a32aabd20fc2826c95'),
 'seln_clause':('landmark-rig.glb','f6008dd889e1f1514be74cd3266c7472dd3adebdae6170c4f5cdd219a72222ca'),
 'dain_coal':('landmark-distal-torso-inset-rig.glb','568049dd4d9d895fed3ac8eb03aee4940af34370c9751d23de7b9c87ac715b8a'),
 'avren_doss':('landmark-distal-torso-inset-rig.glb','d055a37902447eb203bda14b396669b3612462aefc6da968d985a397cc23d85f')
}
if key=='gatewarden_nhal':
 source=next((out/'rig-source').glob('landmark-traced-distal-torso-inset-spread-*-rig.glb'))
else:
 source_model,source_digest=sources[key];source=d/source_model
 assert hashlib.sha256(source.read_bytes()).hexdigest()==source_digest,key
configs={'starved_seer':('R',(168,205),'Starved Seer forked divining staff'),'gatewarden_nhal':('R',(211,169),'Nhal Without Shadow ward key'),'seln_clause':('L',(318,205),'Seln Clause measuring staff'),'dain_coal':('R',(152,154),'Dain Coal hook staff'),'avren_doss':('R',(180,164),'Avren Doss assayer balance')}
side,grip_xy,propname=configs[key]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(source));bpy.context.view_layer.update()
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
def points(obj):return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=points(body);lo=p.min(0);hi=p.max(0);center=(lo+hi)/2;unit=float(max((hi-lo)[[0,2]])*1.16/480)
if key=='gatewarden_nhal':
 center,unit=json.loads((out/'rig-source/original-frame.json').read_text());center=np.array(center)
def project(v):return (240+(v[0]-center[0])/unit,240-(v[2]-center[2])/unit)
xy=np.array([project(v) for v in p]);ids=np.argpartition(np.linalg.norm(xy-grip_xy,axis=1),60)[:60];depth=float(np.median(p[ids,1]))
if key=='gatewarden_nhal':
 # Both gloves project over the deep cape. The frontmost depth cluster belongs
 # to the fingers, and a small inset seats the shaft inside the upper grip.
 depth=float(np.quantile(p[ids,1],.05)+4.5*unit)
if key=='starved_seer':depth=float(np.quantile(p[ids,1],.12)+2*unit)
def at(x,y,z=0):return Vector((center[0]+(x-240)*unit,depth+z*unit,center[2]-(y-240)*unit))
def remove(x,y):
 if key=='gatewarden_nhal':return False
 if key=='starved_seer':
  if y<=188 and x<np.interp(y,[70,119,139,162,185],[180,179,174.5,172.8,173.8]):return True
  if 216<y<438:
   boundary=np.interp(y,[216,235,265,306,336,353,373,390,403,416,424,430,437],[168,168,164,159,158,177,184,192,197,195,185,178,175])
   return x<boundary
  return False
 if key=='seln_clause':
  gap=[(164,194,194),(171,191.7,194.7),(181,190,197.3),(192,187.9,197.4),(205,184.5,194.7),(218,181.7,192.4),(230,180,190.1),(239,179.8,188.8),(245,181.7,188.3),(251,183,187),(258,183,185.5),(262,183,184)]
  yy,left,right=zip(*gap)
  return (x>298 and (y<192 or y>216)) or (yy[0]<y<yy[-1] and np.interp(y,yy,left)-.4<x<np.interp(y,yy,right)+.4)
 if key=='dain_coal':
  return (y<138 and x<170) or (168<y<371 and x<np.interp(y,[168,182,219,245,355,371],[158,161,164,167,170,170])) or (409<y<440 and x<np.interp(y,[409,422,430,439],[176,172,165,163]))
 gap=[(154.5,300.2,300.4),(161,298.1,302.6),(168,296.5,305.5),(175,296,307.4),(181,296.5,309.1),(186.8,299,309.5),(187.5,301,307)]
 yy,left,right=zip(*gap)
 if yy[0]<y<yy[-1] and np.interp(y,yy,left)-.4<x<np.interp(y,yy,right)+.4:return True
 return (y>177 and x<np.interp(y,[177,200,237,257],[194,205,204,203]) and y<258)
bm=bmesh.new();bm.from_mesh(body.data);trash=[v for v in bm.verts if remove(*project(body.matrix_world@v.co))];bmesh.ops.delete(bm,geom=trash,context='VERTS');bm.to_mesh(body.data);bm.free()
if key=='starved_seer':
 # The original shaft and shin shared a white strip of backdrop. Reuse adjacent
 # leather UVs to restore the exposed border of the boot under the robe.
 from mathutils.kdtree import KDTree
 uv=body.data.uv_layers.active.data;loopuv=np.array([tuple(v.uv) for v in uv])
 tex=next(n.image for m in body.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
 rgb=np.empty(len(tex.pixels),dtype=np.float32);tex.pixels.foreach_get(rgb);rgb=rgb.reshape(tex.size[1],tex.size[0],4)
 pos=points(body);coords=np.array([project(v) for v in pos]);tree=KDTree(len(body.data.loops))
 def brightness(idx):
  u0,v0=loopuv[idx];return np.mean(rgb[int(v0%1*tex.size[1]),int(u0%1*tex.size[0]),:3])
 for lp in body.data.loops:
  x,y=coords[lp.vertex_index]
  if 370<y<425 and 205<x<217 and brightness(lp.index)<.18:tree.insert((x,y,pos[lp.vertex_index,1]/unit*.25),lp.index)
 tree.balance()
 for lp in body.data.loops:
  x,y=coords[lp.vertex_index]
  if 372<y<424 and x<210 and brightness(lp.index)>.12:
   _,j,_=tree.find((208,y,pos[lp.vertex_index,1]/unit*.25));uv[lp.index].uv=loopuv[j]
parts=[]
def mat(name,color,metal=0,rough=.6):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
iron=mat('Blued iron',(.081,.082,.079),.7,.4);edge=mat('Bright worn edges',(.19,.18,.155),.74,.38);brass=mat('Age-darkened brass',(.175,.109,.038),.69,.42);brass2=mat('Worn brass rim',(.30,.21,.085),.73,.35);dark=mat('Dark leather',(.038,.027,.019));threads=mat('Waxed linen',(.105,.073,.046),0,.8)
def shape(name,verts,faces,material,smooth=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update()
 for f in mesh.polygons:f.use_smooth=smooth
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);parts.append(obj);return obj
def tube(name,line,radii,material,n=10):
 verts=[];faces=[]
 for i,v in enumerate(line):
  axis=(line[min(len(line)-1,i+1)]-line[max(0,i-1)]).normalized()
  other=Vector((0,1,0)) if abs(axis.y)<.93 else Vector((1,0,0))
  right=axis.cross(other).normalized();back=axis.cross(right)
  for j in range(n):
   a=2*math.pi*j/n;verts.append(v+unit*radii[i]*(math.cos(a)*right+math.sin(a)*back))
 for i in range(len(line)-1):
  for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
 faces.extend([tuple(reversed(range(n))),tuple((len(line)-1)*n+j for j in range(n))]);return shape(name,verts,faces,material,True)
def stick(name,coords,rads,material,n=10):return tube(name,[at(*pt) for pt in coords],rads,material,n)
def bar(name,a,b,width,thickness,material):
 start=at(*a);end=at(*b);axis=(end-start).normalized();right=axis.cross(Vector((0,1,0))).normalized()*width*unit*.5;back=axis.cross(right).normalized()*thickness*unit*.5
 corners=[-right-back,right-back,right+back,-right+back];return shape(name,[p+c for p in (start,end) for c in corners],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
def ring(name,x,y,z,rad,wire,material):
 pts=[at(x+rad*math.cos(t),y+rad*math.sin(t),z) for t in np.linspace(-math.pi,math.pi,41)]
 tube(name,pts,[wire]*len(pts),material)
def orb(name,x,y,z,rad,material,scale=(1,1,1)):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=rad*unit,location=at(x,y,z));obj=bpy.context.object;obj.name=name;obj.scale=scale;obj.data.materials.append(material);parts.append(obj)
if key=='gatewarden_nhal':
 # A slotted forged helmet with actual depth, angular panels and a barred neck opening.
 # Match the top and bottom of the existing neck in the original model's front framing.
 helmet_mid=np.median(p[abs(xy[:,1]-119)<4,1]);offset=(helmet_mid-depth)/unit
 silhouette=[(33,1,1),(37,5,4),(46,11,8),(57,16,12),(71,16.2,12.8),(94,15.8,13.6),(105,16.8,13.8),(110,19.6,14.4)]
 verts=[];faces=[];slots=[]
 for y,rx,rz in silhouette:
  for i in range(24):
   a=i*math.tau/24;verts.append(at(245+rx*math.cos(a),y,offset+rz*math.sin(a)))
 helmet_material=mat('Hammered iron visor',(.070,.069,.067),.52,.59)
 tex=helmet_material.node_tree.nodes.new('ShaderNodeTexImage')
 src=w/'GAME/assets/characters/npcs/exact-word/nhal-without-shadow-v1.png'
 tex.image=bpy.data.images.load(str(src));tex.image.pack()
 helmet_material.node_tree.links.new(tex.outputs['Color'],helmet_material.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 for row in range(len(silhouette)-1):
  for j in range(24):
   faces.append((row*24+j,(row+1)*24+j,(row+1)*24+(j+1)%24,row*24+(j+1)%24))
   slots.append(0 if math.sin((j+.5)*math.tau/24)<.4 else 1)
 helmet=shape('Faceted closed visor',verts,faces,helmet_material);helmet.data.materials.append(iron)
 uv=helmet.data.uv_layers.new(name='Helmet painting')
 for poly,slot in zip(helmet.data.polygons,slots):
  poly.material_index=slot
  for lp in poly.loop_indices:
   vertex=helmet.data.vertices[helmet.data.loops[lp].vertex_index].co
   sx,sy=project(vertex)
   uv.data[lp].uv=((sx-108)/(.58*493),1-(25+(sy-33)/.60)/740)
 for y,rx,rz in [(55,15.6,12),(69,16.4,13),(109,19,14)]:
  path=[at(245+rx*math.cos(a),y+.75*abs(math.cos(a)),offset+rz*math.sin(a)) for a in np.linspace(0,math.tau,40)]
  tube('Visor perimeter seam',path,[.62]*len(path),iron)
 for ang in [-1.70,-1.24,-.65,.5,1.27,2.1,3.05]:
  path=[at(245+rx*math.cos(ang),y,offset+rz*math.sin(ang)) for y,rx,rz in silhouette]
  tube('Raised helm rib',path,[.65]*len(path),edge)
 for a in np.linspace(0,math.tau,13)[:-1]:
  stick('Neck cage stave',[(245+12*math.cos(a),107,offset+8*math.sin(a)),(245+13.5*math.cos(a),126,offset+10*math.sin(a))],[.78,1.00],iron,7)
 for x0 in [-13,-8,-3,2,7,12]:
  stick('Barred throat',[(245+x0,106,offset-8),(245+x0,118,offset-7)],[.84,1.15],iron)
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();helm=bpy.context.object;helm.name='Nhal barred helmet';q=helm.matrix_world.copy();helm.parent=rig;helm.matrix_world=q
 helm.vertex_groups.new(name='head').add(list(range(len(helm.data.vertices))),1,'REPLACE');helm.modifiers.new('Head articulation','ARMATURE').object=rig
 parts.clear()
 # Iron key and pendent wards. The long front shaft spans both gloves at rest.
 def line(y):return (211+(y-169)*.157,y,-1-(y-169)*.105)
 tube('Ward key shaft',[at(*line(y)) for y in (35,62,94,134,169,205,266,339,392,430,443)],[1.9,2.0,2.7,2.7,2.6,2.6,2.3,2.2,2.2,2.1,1],iron,12)
 for y,r,h in [(40,2.9,3),(60,2.7,2),(83,3.8,3.1),(98,3.9,3.6),(103,4.1,2.5),(138,3.0,2),(202,3.1,2),(334,3.0,2),(425,3,3)]:
  tube('Key collar',[at(*line(y-h/2)),at(*line(y+h/2))],[r,r],edge)
 stick('Spear finial',[line(40),line(33),line(23)],[3.7,2.15,.1],edge,6)
 ornament_start=len(parts)
 bar('Cross-key bit',(158,76,0),(194,81,1),2.8,3.0,edge)
 bar('Ward tooth bar',(162,85,0),(183,87,0),3.9,2.4,iron)
 for x,dy in [(162,3),(167,5),(174,3.5),(181,6)]:
  bar('Bit tooth',(x,79+(x-160)*.12,0),(x,85+dy,0),2.2,2.5,edge)
 ring('Key bow',209,88,0,5.6,1.08,edge)
 bar('Key bow mounting',(193,81,0),(207,82,0),2.6,2.7,iron)
 for i in range(18):
  x=185-.9*i/17;y=84+i*3.5;rx=.82 if i%2==0 else .40;step=math.pi/8
  chain=[at(x+rx*math.cos(j*step),y+2.15*math.sin(j*step),-.7+.33*math.cos(j*step)) for j in range(17)]
  tube('Warded chain link',chain,[.32]*len(chain),edge,6)
 stick('Plumb weight',[(184,144,-.6),(184,146,-.7),(184,151,-.7)],[.8,2.25,.14],edge,6)
 # All parts of the key head occupy the same depth plane as their shaft socket.
 for piece in parts[ornament_start:]:piece.location.y+=line(82)[2]*unit
elif key=='starved_seer':
 def line(y):return (168+(y-205)*.048,y,-(y-205)*.018)
 tube('Black walnut divining staff',[at(*line(y)) for y in [118,144,172,198,225,280,355,427,438]],[2.50,2.8,2.6,2.47,2.48,2.4,2.15,2.08,1.55],dark)
 for y,r,h in [(120,3.2,4),(129,3.1,3),(148,3.0,3),(155,3.7,3),(166,4.1,4),(171,3.55,2),(192,2.9,1.5),(428,2.58,3)]:
  tube('Turned bronze mounting',[at(*line(y-h/2)),at(*line(y+h/2))],[r,r*.98],brass,14)
 # A dark oracle stone rests inside a pierced circular bronze setting.
 cx,_,z=line(111)
 ring('Bronze orbital setting',cx,111,z,7.8,1.28,brass2)
 orbital=mat('Polished black stone',(.014,.021,.024),.2,.16)
 orb('Inset divining stone',cx,111,z,5.6,orbital,(1,.85,1))
 for i in range(4):
  a=i*math.pi/2;stick('Stone claw',[(cx+7*math.cos(a),111+7*math.sin(a),z),(cx+4.8*math.cos(a),111+4.8*math.sin(a),z-2.0)],[.66,.48],brass2)
 stick('Tuning fork stem',[(cx,103,z),(cx-.4,97,z)],[1.7,1.43],brass)
 for sign in (-1,1):
  stick('Long bronze fork prong',[(cx-.4,98,z),(cx+sign*3.25,97,z),(cx+sign*5.2,94.5,z),(cx+sign*5.9,90,z),(cx+sign*5.9,72,z)],[1.4,1.5,1.35,1.25,.92],edge,14)
  orb('Rounded polished tine',cx+sign*5.9,72,z,.95,edge)
elif key=='seln_clause':
 def line(y):return (318-(y-205)*.025,y,(y-205)*.008)
 tube('Cold iron staff',[at(*line(y)) for y in [130,154,190,218,388,427,434]],[2.5,2.0,2.3,2,1.8,2.35,2.35],iron)
 for y,r,h in [(133,3,4),(146,2.5,1.5),(190,2.55,1.5),(216,2.5,1.5),(390,2.65,1.7),(429,3.2,5.8)]:
  tube('Turned collar',[at(*line(y-h/2)),at(*line(y+h/2))],[r,r],edge)
 base=line(130)
 # Five rectangular iron bars reproduce the broken-open square that identifies his office.
 path=[(318,86,1),(306,85,1),(305,126,0),base,(340,130,0),(341,89,1),(329,87.5,1)]
 for i,(a,b) in enumerate(zip(path,path[1:])):bar('Open square iron gauge',a,b,3 if i in (0,5) else 3.6,2.7,edge)
 orb('Head socket rivet',base[0],132,-2.3,1.35,brass)
elif key=='dain_coal':
 def line(y):return (152+(y-154)*.065,y,(y-154)*.012)
 tube('Dark rod',[at(*line(y)) for y in (68,90,137,161,303,423,430)],[1.65,2.15,2.1,2.1,1.85,1.65,1.55],iron)
 ring('Open ring finial',line(68)[0],63.7,line(68)[2],4.0,.88,edge)
 for y,r,h in [(69,2.0,3),(138,2.28,2),(166,2.2,2),(424,2.1,2.3)]:
  tube('Staff band',[at(*line(y-h/2)),at(*line(y+h/2))],[r,r],edge)
 stick('Forged foot crook',[line(427),line(432),(168,436,3),(165,438,3),(160,440,3)],[1.9,2.0,1.9,1.4,.45],iron)
else:
 # Single-pan balance with a suspended cylindrical counterweight, as painted.
 stick('Carrying loop',[(180,166,-.8),(180,177,-1),(179,185,-1),(179,191,-1)],[.65,.48,.48,.85],brass2)
 orb('Fulcrum pin',179,191,-1,1.4,brass2)
 bar('Stamped balance beam',(155,187,-1),(199,195,0),2.4,1.8,brass)
 for x,y,z in [(155,187,-1),(199,195,0)]:ring('Chain eye',x,y+1.6,z,1.2,.36,brass2)
 # The pan rim and the three cords are real geometry with transparent negative space.
 cx,cy=155,242
 for a in (-1.2,.9,2.99):
  to=(cx+math.cos(a)*12.8,cy,math.sin(a)*9)
  stick('Pan suspension',[(155,190,-1),to],[.32,.36],threads,6)
 verts=[];faces=[];segments=40
 for r,height in [(1,3.7),(6.8,3.05),(11.3,1.15),(13.2,0),(13.1,-.65),(11.2,.45),(6.8,2.4),(1,2.9)]:
  for i in range(segments):
   angle=math.tau*i/segments
   verts.append(at(cx+math.cos(angle)*r,cy+height,math.sin(angle)*r*.72))
 for j in range(7):
  for i in range(segments):
   faces.append((segments*j+i,segments*j+(i+1)%segments,segments*(j+1)+(i+1)%segments,segments*(j+1)+i))
 shape('Hammered brass scale pan',verts,faces,brass,True)
 stick('Counterweight chain',[(199,198,0),(199,233,0)],[.52,.48],brass2)
 stick('Stamped cylindrical counterweight',[(199,232,0),(199,234,0),(199,244,0),(199,246,0)],[1.9,4.1,4.1,3.5],brass,16)
 stick('Counterweight rim',[(199,233.4,0),(199,234.2,0)],[4.25,4.25],brass2,16)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();prop=bpy.context.object;prop.name=propname
m=prop.matrix_world.copy();prop.parent=rig;prop.matrix_world=m;prop.vertex_groups.new(name='hand.'+side).add(list(range(len(prop.data.vertices))),1,'REPLACE');prop.modifiers.new('Rigid grip','ARMATURE').object=rig
dest=out/(key.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');prop=bpy.data.objects[propname]
def posed():
 bpy.context.view_layer.update();return points(prop.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posed();report={}
for joint_name in ['hand.'+side,'forearm.'+side,'upper_arm.'+side,'hand.'+('L' if side=='R' else 'R'),'thigh.'+side,'shin.'+side]:
 joint=rig.pose.bones[joint_name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.44
 now=posed();aa=rest-rest.mean(0);bb=now-now.mean(0);u,_,v=np.linalg.svd(aa.T@bb);err=float(np.linalg.norm(aa@u@v-bb,axis=1).max()/(hi-lo)[2]);travel=float(np.linalg.norm(now-rest,axis=1).max()/(hi-lo)[2]);j=joint_name.split('.')[0]
 assert err<1e-4 and (travel>.012 if joint_name in ('hand.'+side,'forearm.'+side,'upper_arm.'+side) else travel<.0001),(joint_name,travel,err)
 report[joint_name]={'propTravelInHeights':travel,'maxRigidError':err};joint.rotation_euler.x=0
(out/'prop-pose-review.json').write_text(json.dumps(report,indent=2))
print(key,'6 rigid-motion checks passed')
