from pathlib import Path
import bpy,bmesh,math,json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/fleet_one_shadow'
bpy.ops.wm.read_factory_settings(use_empty=True)
def depth(x,y):
 s=(x-320)/300
 return 4+31*s**2+7*s+7*np.sin((y-35)/56)*np.minimum(abs(s)*1.6,1)-16*np.exp(-((x-320)/41)**2)
def at(x,y,d=0):return Vector(((x-320)/220,(depth(x,y)+d)/220,(415-y)/220))
def mat(name,col,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
iron=mat('Weathered iron rails',(.046,.049,.052),.70,.44);rim=mat('Burnished deck edges',(.119,.105,.090),.71,.41);patina=mat('Dark recessed stock',(.028,.032,.035),.55,.49);rope=mat('Salt and tar rigging',(.065,.055,.047),.41,.54);gold=mat('Rust-red lifting chain',(.140,.071,.049),.65,.49);paint=mat('Fleet plate and etched strata',(1,1,1),.27,.45)
native=bpy.data.images.load(str(w/'GAME/assets/bestiary/forms/anchored-quarantine/fleet-one-shadow-v1.png'));native.pack();tree=paint.node_tree;node=tree.nodes.new('ShaderNodeTexImage');node.image=native;tree.links.new(node.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
rig=bpy.data.objects.new('The Fleet in One Shadow',bpy.data.armatures.new('Hulls, spars and sounding weights'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,parent=None):
 k=rig.data.edit_bones.new(n);k.head=at(*a);k.tail=at(*b)
 if parent:k.parent=rig.data.edit_bones[parent]
bone('mast',(319,290),(319,140));bone('eye',(319,76),(319,11),'mast')
# Every curved double rail follows its own painted deck. Port and starboard poses are independent.
tracks={
 'keel.L':[(318,402),(290,388),(252,375),(211,364),(163,350),(127,337),(97,318),(75,289),(58,255),(57,215),(65,179),(83,150),(107,129)],
 'keel.R':[(322,402),(347,386),(388,372),(432,360),(479,345),(518,328),(550,301),(572,270),(576,240),(576,208),(565,177),(549,149),(530,129)],
 'spar.L':[(289,245),(279,268),(259,286),(232,296),(202,300),(165,296),(136,288),(103,271),(80,251),(67,227)],
 'spar.R':[(350,245),(361,269),(379,286),(402,296),(437,300),(471,296),(500,288),(536,268),(558,248),(570,224)],
 'deck.L':[(293,217),(284,239),(266,250),(242,254),(215,253),(188,246),(163,239),(139,227)],
 'deck.R':[(346,217),(355,239),(375,250),(399,251),(424,248),(449,241),(479,222)],
 'gallery.L':[(296,181),(288,197),(272,208),(250,213),(224,213),(199,209),(181,202)],
 'gallery.R':[(343,181),(352,198),(370,211),(390,215),(409,215),(426,208),(435,179)],
 'yard.L':[(305,140),(283,138),(256,132),(232,122),(222,107)],
 'yard.R':[(332,140),(354,139),(380,135),(403,128),(416,109)]}
for n,p in tracks.items():bone(n,p[0],p[len(p)//2],'mast')
weights=[(270,86,6,'eye'),(367,85,6,'eye'),(235,165,9,'yard.L'),(411,160,8,'yard.R'),(436,213,7,'gallery.R'),(527,247,6,'keel.R'),(479,269,6,'deck.R'),(581,313,7,'keel.R'),(529,362,6,'keel.R'),(491,389,9,'keel.R'),(80,340,8,'keel.L'),(129,377,10,'keel.L'),(145,273,6,'deck.L'),(112,244,6,'keel.L'),(259,149,4,'yard.L')]
for i,(x,y,r,n) in enumerate(weights):bone('sounding.'+str(i+1),(x,y-2.2*r),(x,y+1.1*r),n)
bpy.ops.object.mode_set(mode='OBJECT')
def bind(ob,bones):
 for n,indices,values in bones:
  group=ob.vertex_groups.new(name=n)
  if isinstance(values,(int,float)):group.add(indices,values,'REPLACE')
  else:
   for idx,val in zip(indices,values):group.add([int(idx)],float(val),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Fleet control','ARMATURE').object=rig
def obj(n,verts,faces,material):
 m=bpy.data.meshes.new(n);m.from_pydata(verts,[],faces);m.materials.append(material);m.update();o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o)
 for f in m.polygons:f.use_smooth=True
 return o
data=np.load(out/'hulls.npz');v=data['points'];ob=obj('Engraved hull and spar lattice',np.column_stack(((v[:,0]-320)/220,v[:,2]/220,(415-v[:,1])/220)).tolist(),data['faces'].tolist(),paint)
bm=bmesh.new();bm.from_mesh(ob.data)
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;d=ob.modifiers.new('Pierced hull contour','DECIMATE');d.ratio=.20;bpy.ops.object.modifier_apply(modifier=d.name)
uv=ob.data.uv_layers.new(name='Fleet reference')
for lp in ob.data.loops:
 v=ob.data.vertices[lp.vertex_index].co;uv.data[lp.index].uv=((v.x*220+320)/640,1-(415-v.z*220)/427)
xy=np.array([(v.co.x*220+320,415-v.co.z*220) for v in ob.data.vertices]);x,y=xy.T
def distance(path):
 out=np.full(len(xy),1e9)
 for a,b in zip(path,path[1:]):
  a=np.array(a);d=np.array(b)-a;u=np.clip((xy-a)@d/(d@d),0,1);out=np.minimum(out,np.linalg.norm(xy-a-u[:,None]*d,axis=1))
 return out
names=['mast','eye',*tracks];dist=[distance([(319,74),(319,412)]),distance([(270,55),(276,29),(297,12),(320,8),(343,13),(363,32),(367,61),(346,68),(320,73),(289,68),(270,55)])]
for n,p in tracks.items():
 d=distance(p)
 if n.startswith('keel'):
  ref=np.array([[(108,132),(89,175),(97,211),(112,228)],[(530,132),(548,175),(543,205),(527,227)]][n.endswith('R')]);d=np.minimum(d,distance(ref))
 dist.append(d)
D=np.stack(dist,1);sc=np.exp(-(D-D.min(1)[:,None])/3.8);ix=np.argsort(sc,axis=1)[:,-4:];selected=np.zeros_like(sc);np.put_along_axis(selected,ix,np.take_along_axis(sc,ix,axis=1),axis=1);selected/=selected.sum(1)[:,None];bind(ob,[(n,np.flatnonzero(selected[:,i]>1e-5),selected[selected[:,i]>1e-5,i]) for i,n in enumerate(names)])
vs=[];fs=[];ns=[];ss=[];materials=[iron,rim,patina,rope,gold]
def sweep(path,radii,slot,n,sides=8):
 rings=[]
 for i,q in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized();u=axis.cross(Vector((0,1,0)) if abs(axis.y)<.95 else Vector((1,0,0))).normalized();v=axis.cross(u);ring=[]
  for j in range(sides):
   ring.append(len(vs));vs.append(q+float(radii[i])/220*(u*math.cos(math.tau*j/sides)+v*math.sin(math.tau*j/sides)));ns.append(n)
  rings.append(ring)
 for a,b in zip(rings,rings[1:]):
  for j in range(sides):fs.append((a[j],a[(j+1)%sides],b[(j+1)%sides],b[j]));ss.append(slot)
 fs.extend([tuple(reversed(rings[0])),tuple(rings[-1])]);ss.extend([slot,slot])
def line(path,r,slot,n):sweep(path,[r]*len(path),slot,n)
def spline(path):
 p=np.array(path);result=[]
 for i in range((len(path)-1)*6+1):
  f=i/6;k=min(int(f),len(path)-2);t=f-k;a,b,c,d=[p[min(max(j,0),len(p)-1)] for j in (k-1,k,k+1,k+2)]
  result.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return result
for n,p in tracks.items():
 path=spline(p);wide=10.8 if n.startswith('keel') else 6.0 if n.startswith('spar') else 3.8
 # Decks have a far rail, with transverse ties behind the original engraved fronts.
 line([at(x,y,wide*.97) for x,y in path],1.28 if wide>8 else .91,0,n)
 line([at(x,y+.9,-wide*.30) for x,y in path],.68,1,n)
 for k in range(2,len(path)-2,6):
  x,y=path[k];line([at(x,y,-wide*.29),at(x,y,wide)],.90 if wide>8 else .62,2,n)
 for k in range(5,len(path)-8,16):
  x,y=path[k];a,b=path[k+7]
  if abs(x-a)>8:line([at(x,y,wide),at((x+a)/2,(y+b)/2+1,-wide*.14),at(a,b,-wide*.23)],.54,0,n)
def cable(a,b,sag,r,n):
 path=[];ts=np.linspace(0,1,27)
 for t in ts:
  x=(1-t)*a[0]+t*b[0];y=(1-t)*a[1]+t*b[1]+math.sin(math.pi*t)*sag;z=(1-t)*a[2]+t*b[2]+math.sin(math.pi*t)*2.8;path.append(at(x,y,z))
 line(path,r,3,n)
# Separate sagging rope stays span the open air between the mast and prows.
for side in [-1,1]:
 suf='L' if side==-1 else 'R'
 for a,b,s,n in [((46,54),(93,107),13,'eye'),((95,108),(140,201),16,'yard.'+suf),((98,110),(211,133),70,'yard.'+suf),((138,201),(211,134),37,'gallery.'+suf),((140,200),(177,227),14,'deck.'+suf)]:
  cable((319+side*a[0],a[1],2),(319+side*b[0],b[1],2),s,.53,n)
# Lathed sounding weights, sharply flared at the shoulder with a pair of turned metal rings.
for i,(x,y,r,parent) in enumerate(weights):
 n='sounding.'+str(i+1);prof=[(-2.4,.07),(-1.4,.10),(-1.15,.21),(-.9,.39),(-.68,.61),(-.42,.82),(-.12,.87),(0,.99),(.12,.96),(.21,.74),(.39,.66),(.58,.44),(.86,.25),(1.30,.12),(1.58,.02)]
 path=[at(x,y+r*a,0) for a,b in prof];sweep(path,[r*b for a,b in prof],0,n,18)
 for f,rr in [(-.07,.95),(.15,.90),(-.96,.34)]:
  for a in np.linspace(0,math.tau,25)[:1]:
   circ=[at(x+math.cos(t)*rr*r,y+f*r,math.sin(t)*rr*r) for t in np.linspace(0,math.tau,25)];line(circ,.60,1,n)
 cable((x,y-3.8*r,0),(x,y-2.30*r,0),0,.58,parent)
for i,(x,y) in enumerate([(319,9),(319,21),(319,34),(319,46),(319,58),(319,70),(319,82),(319,94),(319,106),(319,118),(319,130),(319,142),(319,154),(319,166),(319,178),(319,190),(319,202),(319,214),(319,226),(319,238),(319,250),(319,262),(319,274),(315,286),(306,295),(295,302),(284,308),(273,314),(262,321),(250,328),(238,336),(227,345),(216,355)]):
 c=at(x,y,-10.1);t=Vector((.79,.38,-.21)).normalized() if y<281 else Vector((.35,.55,.79)).normalized();v=Vector((0,0,1)) if y<281 else Vector((.86,0,-.49));t=t if i%2 else Vector((t.x*.33,.93,t.z*.33));path=[c+(t*(3.7*math.cos(k))+v*(6.05*math.sin(k)))/220 for k in np.linspace(0,math.tau,21)]
 line(path,.94,4,'mast' if y>73 else 'eye')
ob=obj('Sounding weights and deck construction',vs,fs,iron)
for m in materials[1:]:ob.data.materials.append(m)
for face,slot in zip(ob.data.polygons,ss):face.material_index=slot
ns=np.array(ns);bind(ob,[(n,np.flatnonzero(ns==n).tolist(),1.) for n in set(ns)])
dest=out/'fleet-one-shadow-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
groups=[]
for o in objs:
 for v in o.data.vertices:
  top=max(v.groups,key=lambda g:g.weight);groups.append(o.vertex_groups[top.group].name if top.weight>.97 else '')
gs=np.array(groups);rest=coords();span=np.ptp(rest[:,0]);report={}
for n,target,still in [(n,n,'keel.L' if n.endswith('R') else 'keel.R') for n in tracks]+[('eye','eye','keel.L')]+[('sounding.'+str(i+1),'sounding.'+str(i+1),'mast') for i in range(len(weights))]:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.43;d=np.linalg.norm(coords()-rest,axis=1)/span;move=float(np.quantile(d[gs==target],.9));other=float(np.quantile(d[gs==still],.98))
 assert move>.001 and other<.0015,(n,move,other);report[n]={'travel':move,'stationaryControlP98':other,'testedVertices':int((gs==target).sum())};b.rotation_euler.x=0
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def open_at(x,y):
 p=at(x,y);p.y=-3;return not bpy.context.scene.ray_cast(dg,p,Vector((0,1,0)))[0]
samples={'eye':[(298,37),(301,40),(340,37)],'port':[(173,259),(190,261),(224,269),(199,319),(246,330)],'starboard':[(401,270),(439,271),(467,259),(451,318),(399,331)]}
apertures={k:sum(open_at(*p) for p in pts) for k,pts in samples.items()}
assert apertures['eye']>=2 and min(apertures['port'],apertures['starboard'])>=2,apertures
(out/'fleet-pose-review.json').write_text(json.dumps({'controls':report,'raysThroughOpenings':apertures},indent=2));print('26 independent hull, eye and sounding-weight poses passed. Openings:',apertures)
