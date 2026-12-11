from pathlib import Path
import sys,bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/breathless_note';source=out/'membrane.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
def center(x,y):return 7*np.sin((y-20)/66)+.25*(x-190)+10*np.sin((x-152)/31)*np.sin((y-20)/75)-12*np.exp(-((x-289)/35)**2-((y-291)/44)**2)+12*np.exp(-((x-232)/35)**2-((y-562)/47)**2)
def pt(x,y,d):return Vector(((x-212)/220,d/220,(560-y)/220))
def at(x,y):return pt(x,y,center(x,y))
def mat(n,col,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
bodymat=mat('Violet resonance membrane',(.06,.05,.04),.28,.29);tex=bpy.data.images.load(str(source));tex.pack();nt=bodymat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
bodymat.surface_render_method='DITHERED';nt.links.new(node.outputs['Alpha'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
steel=mat('Oil-black burnished hanger',(.11,.105,.091),.8,.34);thread=mat('Wet suspended filaments',(.052,.046,.041),.62,.29);silver=mat('Polished points of contact',(.17,.14,.10),.78,.3)
rig=bpy.data.objects.new('Breathless Note',bpy.data.armatures.new('Aperture and curving resonant lobes'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
 b=rig.data.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=rig.data.edit_bones[parent]
segments=[('throat',(166,236),(188,290),None),('crest.L',(162,225),(117,180),'throat'),('crown',(165,140),(159,62),'crest.L'),('crest.R',(183,87),(242,107),'crown'),('crest.tip',(242,107),(251,171),'crest.R'),('lip.L',(168,248),(173,359),'throat'),('lip.R',(175,247),(222,353),'throat'),('wing',(215,265),(290,287),'throat'),('vibrissa',(276,333),(330,345),'wing'),('fold',(178,390),(193,446),'throat'),('fin',(199,446),(307,428),'fold'),('tail',(191,468),(191,529),'fold'),('tail.tip',(191,529),(239,583),'tail')]
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
bpy.ops.object.mode_set(mode='OBJECT')
def skin(ob,weights):
 for i,ws in enumerate(weights):
  for name,val in ws:
   if val<.00001:continue
   gr=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);gr.add([i],float(val),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Note articulation','ARMATURE').object=rig
def newmesh(name,vs,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(material);m.update();ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
 for f in m.polygons:f.use_smooth=True
 return ob
data=np.load(out/'body.npz');v=data['v'];ob=newmesh('Perforated overtone membrane',np.column_stack(((v[:,0]-212)/220,v[:,2]/220,(560-v[:,1])/220)).tolist(),data['t'].tolist(),bodymat)
bm=bmesh.new();bm.from_mesh(ob.data)
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Native contour reduction','DECIMATE');mod.ratio=.29;bpy.ops.object.modifier_apply(modifier=mod.name)
uv=ob.data.uv_layers.new(name='Paint')
for loop in ob.data.loops:
 co=ob.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((212+220*co.x)/427,1-(560-220*co.z)/640)
xy=np.array([[212+220*v.co.x,560-v.co.z*220] for v in ob.data.vertices]);dist=[]
for n,a,b,parent in segments:
 a=np.array(a);d=np.array(b)-a;f=np.clip(((xy-a)@d)/(d@d),0,1);dist.append(np.linalg.norm(xy-a-f[:,None]*d,axis=1))
# Localize corner controls on either side of the actual central aperture.
for j,(n,*_) in enumerate(segments):
 x,y=xy.T
 if n.startswith('lip'):dist[j]+=np.maximum(0,250-y)*2+np.maximum(0,y-390)*.7
 if n.startswith('crest'):dist[j]+=np.maximum(0,y-230)*1.6
 if n=='wing':dist[j]+=np.maximum(0,252-x)*.85
 if n=='vibrissa':dist[j]+=np.maximum(0,307-x)*.9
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
from mathutils import Vector
raw=bpy.data.images.load(str(w/'GAME/assets/bestiary/forms/echo-choir/breathless-note-v2.png'));raw.pack()
gold=mat('Bronze vocal folds',(.192,.104,.059),.59,.43);paint=mat('Striated bronze vocal surface',(1,1,1),.39,.40);nt=paint.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=raw;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
fiber=mat('Violet connective fiber',(.10,.051,.124),.20,.55)
b=fiber.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(.078,.028,.107,1);b.inputs['Emission Strength'].default_value=.2
def lipskin(t,n):
 middle=np.clip(min(t/.14,(1-t)/.16),0,1);s=float(middle*middle*(3-2*middle));return [(n,s),('throat' if t<.5 else 'fold',1-s)]
for side,name in [('left','lip.L'),('right','lip.R')]:
 line=data[side];vs=[];fs=[];ws=[];S=16
 for i,(x,y) in enumerate(line):
  t=i/(len(line)-1);near=np.exp(-((t-.39)/.10)**2);shape=.9+(3.8 if side=='left' else 5.9)*np.sin(math.pi*t)**.77+near*1.2
  tangent=line[min(i+1,len(line)-1)]-line[max(0,i-1)];tangent=tangent/np.linalg.norm(tangent);normal=np.array((tangent[1],-tangent[0]));shift=.65*np.sin(t*50)
  for j in range(S):
   a=j*math.tau/S;q=normal*shape*np.cos(a);dep=center(x,y)-2.5+np.sin(a)*(shape*.85+1.1)+shift
   vs.append(pt(x+q[0],y+q[1],dep));ws.append(lipskin(t,name))
 for i in range(len(line)-1):
  for j in range(S):fs.append((i*S+j,i*S+(j+1)%S,(i+1)*S+(j+1)%S,(i+1)*S+j))
 fs.extend([tuple(reversed(range(S))),tuple(range((len(line)-1)*S,len(line)*S))]);o=newmesh('Metallic vocal fold '+side,vs,fs,paint);o.data.materials.append(gold)
 uv=o.data.uv_layers.new(name='Paint')
 for loop in o.data.loops:
  c=o.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((212+220*c.x)/427,1-(560-c.z*220)/640)
 for poly in o.data.polygons:
  if poly.normal.y>.45:poly.material_index=1
 skin(o,ws)
# Add a few true three-dimensional filament paths; all originate on the painted membrane.
def filament(name,knots,controls,r0):
 p=np.array(knots);path=[];rr=[];ww=[]
 for i in range(49):
  t=i/48;f=t*(len(p)-1);k=min(int(f),len(p)-2);h=f-k;a,b,c,d=[p[min(max(j,0),len(p)-1)] for j in (k-1,k,k+1,k+2)]
  x,y,z=.5*(2*b+(-a+c)*h+(2*a-5*b+4*c-d)*h*h+(-a+3*b-3*c+d)*h*h*h)
  path.append(pt(x,y,center(x,y)+z));rr.append(r0*(.28+.72*np.sin(math.pi*t)**.60));f=t*(len(controls)-1);k=min(int(f),len(controls)-2);a=f-k;ww.append([(controls[k],1-a),(controls[k+1],a)])
 rod(name,path,rr,fiber,ww,8)
filament('Upper curved resonance wire',[(155,44,1),(161,69,-3),(174,87,-3),(183,109,2),(185,130,5),(180,160,2),(166,187,-3),(161,215,-4),(168,240,-3)],['crown','crown','crest.L','throat'],1.35)
filament('Lower lip fringe',[(139,409,-2),(149,430,1),(162,450,4),(174,472,0),(174,492,-3)],['fold','fold','tail'],.76)
filament('Tapered pitch feeler',[(269,330,-2),(289,342,-1),(310,352,-4),(324,351,-9),(333,345,-10)],['wing','vibrissa','vibrissa'],1.15)
filament('Outer upper rim',[(157,49,1),(184,72,-1),(213,77,2),(237,91,2),(253,119,4),(264,147,1),(269,164,-2)],['crown','crest.R','crest.tip'],.90)
filament('Upper veil across the crown',[(160,62,1),(173,81,-1),(190,95,3),(205,98,8),(225,101,4),(242,105,-2)],['crown','crest.R','crest.R'],.65)
for j in range(3):
 filament('Lower tail fringe',[(174+j*2,490,0),(175+j*3,524,j*2),(191+j*4,553,8-j),(209+j*4,571,6),(234+j*5,585-j*2,0),(254+j*2,590-j*3,1)],['tail','tail.tip','tail.tip'],.7)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT')
for m in meshes:m.data.validate(clean_customdata=False);m.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join();bpy.context.object.data.validate(clean_customdata=False)
dest=out/'breathless-note-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
gs=[]
for o in objs:
 for vert in o.data.vertices:
  top=max(vert.groups,key=lambda g:g.weight);gs.append(o.vertex_groups[top.group].name if top.weight>.88 else '')
gs=np.array(gs);rest=coords();h=np.ptp(rest[:,2]);report={}
for n,target,still in [('crest.L','crown','tail.tip'),('crown','crest.tip','wing'),('crest.R','crest.tip','tail'),('crest.tip','crest.tip','lip.L'),('lip.L','lip.L','lip.R'),('lip.R','lip.R','lip.L'),('wing','vibrissa','fold'),('vibrissa','vibrissa','crest.tip'),('fold','tail.tip','crest.tip'),('fin','fin','wing'),('tail','tail.tip','crest.tip'),('tail.tip','tail.tip','crest.tip')]:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.42;d=np.linalg.norm(coords()-rest,axis=1)/h;mv=float(np.quantile(d[gs==target],.90));st=float(np.quantile(d[gs==still],.90));assert mv>.002 and st<.003,(n,mv,st)
 report[n]={'relativeMovement':mv,'otherControlP90':st,'sampledVertices':int((gs==target).sum())};b.rotation_euler.x=0
def aperture():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();res={}
 for n,pts in {'upper':[(201,141),(210,168),(203,202)],'mouth':[(191,302),(194,341),(191,380)],'sweptSide':[(255,364),(278,380),(298,387)]}.items():
  hits=0
  for x,y in pts:
   p=pt(x,y,0);p.y=-4;hits+=not bpy.context.scene.ray_cast(dg,p,Vector((0,1,0)))[0]
  assert hits>=2,(n,hits);res[n]=hits
 return res
rays={'rest':aperture()};rig.pose.bones['lip.L'].rotation_euler.x=.26;rig.pose.bones['crest.R'].rotation_euler.x=.18;rays['posed']=aperture()
(out/'note-pose-review.json').write_text(json.dumps({'controls':report,'openRays':rays},indent=2));print('12 independent pose controls and rest/posed aperture tests passed.')
