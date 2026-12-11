from pathlib import Path
import bpy,bmesh,numpy as np,math,json,sys
from mathutils import Vector
w=Path(__file__).resolve().parent;g=w/'GAME';actor=sys.argv[sys.argv.index('--')+1];out=w/'polished-renders'/actor;row=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']=='cast/'+actor)
bpy.ops.wm.read_factory_settings(use_empty=True)
def pt(x,y,d=0):return Vector(((float(x)-220)/240,float(d)/240,(650-float(y))/240))
def mat(name,col,metal,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
native=bpy.data.images.load(str(g/row['concept']));native.pack();paint=mat('Native nacre',(1,1,1),.26,.40);nt=paint.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=native;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
shell=mat('Oil-black mother of pearl',(.036,.040,.052),.66,.35);rim=mat('Worn shell edge',(.108,.118,.138),.68,.32);crevice=mat('Cavity',(.004,.005,.009),.14,.74);flesh=mat('Wine nacre throat lining',(.08,.027,.032),.39,.49);ivory=mat('Wet throat ridges',(.192,.149,.135),.52,.41)
rig=bpy.data.objects.new(row['name'],bpy.data.armatures.new(row['name']+' controls'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
spec={};tests=[];clearance={}
def bone(n,a,b,parent=None):
 k=rig.data.edit_bones.new(n);k.head=pt(*a);k.tail=pt(*b)
 if parent:k.parent=rig.data.edit_bones[parent]
 spec[n]=(a,b)
def setup():bpy.ops.object.mode_set(mode='OBJECT')
def obj(n,vs,fs,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vs,[],fs);mesh.materials.append(m);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o)
 for p in mesh.polygons:p.use_smooth=True
 return o
def skin(o,weights):
 group={}
 for i,ws in enumerate(weights):
  for n,f in ws:
   if f<=1e-5:continue
   if n not in group:group[n]=o.vertex_groups.new(name=n)
   group[n].add([i],float(f),'REPLACE')
 o.parent=rig;o.modifiers.new('Articulation','ARMATURE').object=rig
def uv(o):
 layer=o.data.uv_layers.new(name='Paint')
 for l in o.data.loops:
  co=o.data.vertices[l.vertex_index].co;layer.data[l.index].uv=((220+co.x*240)/440,1-(650-co.z*240)/660)
def spline(points,N=9):
 p=np.array(points,dtype=float);out=[]
 for i in range((len(p)-1)*N+1):
  f=i/N;k=min(int(f),len(p)-2);t=f-k;a,b,c,d=[p[min(max(j,0),len(p)-1)] for j in (k-1,k,k+1,k+2)];out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return np.array(out)
def nearest(xy,gps,sigma=5):
 distances=[]
 for n in gps:
  a,b=spec[n];a=np.array(a[:2]);d=np.array(b[:2])-a;t=np.clip((xy-a)@d/max(d@d,1),0,1);distances.append(np.linalg.norm(xy-a-t[:,None]*d,axis=1))
 D=np.array(distances).T;s=np.exp(-(D-D.min(axis=1)[:,None])/sigma);keep=np.argsort(s,axis=1)[:,-4:]
 return [[(gps[j],r[j]/sum(r[k])) for j in k] for r,k in zip(s,keep)]
def import_form(form,gps):
 dat=np.load(out/(form+'.npz'));v=dat['v'];o=obj(form,np.column_stack(((v[:,0]-220)/240,v[:,2]/240,(650-v[:,1])/240)).tolist(),dat['t'].tolist(),paint);bm=bmesh.new();bm.from_mesh(o.data)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(o.data);bm.free();bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Open contour reduction','DECIMATE');mod.ratio=.22;bpy.ops.object.modifier_apply(modifier=mod.name);uv(o)
 xy=np.array([(220+v.co.x*240,650-v.co.z*240) for v in o.data.vertices]);skin(o,nearest(xy,gps))
 if form=='regalia':
  o.data.materials.append(crevice)
  for f in o.data.polygons:
   x=220+240*f.center.x;y=650-240*f.center.z;wid=float(np.interp(y,[136,185,250,350,450,550],[3,19,18,13,8,3]));xc=225+np.clip((y-185)/34,0,12)
   if 136<y<554 and abs(x-xc)<wid:f.material_index=1
def tube(n,path,rads,m,binding,S=12,flat=1,project=False,cap=True):
 pts=[pt(*p) for p in path];vs=[];fs=[];ws=[]
 for i,q in enumerate(pts):
  ax=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized();u=ax.cross(Vector((0,1,0)) if abs(ax.y)<.88 else Vector((1,0,0))).normalized();v=ax.cross(u);r=float(rads[i])
  for j in range(S):
   t=j*math.tau/S;vs.append(q+(u*math.cos(t)+v*(flat*math.sin(t)))*r/240);ws.append([(binding,1)] if isinstance(binding,str) else binding[i])
 for i in range(len(pts)-1):
  for j in range(S):fs.append((i*S+j,i*S+(j+1)%S,(i+1)*S+(j+1)%S,(i+1)*S+j))
 if cap:fs.extend([tuple(reversed(range(S))),tuple(range((len(pts)-1)*S,len(pts)*S))])
 o=obj(n,vs,fs,m);skin(o,ws)
 if project:uv(o)
 return o
def rod(n,path,rs,m,b,S=12,flat=1,project=False):
 pp=spline(path);rad=np.interp(np.linspace(0,len(rs)-1,len(pp)),np.arange(len(rs)),rs);return tube(n,pp,rad,m,b,S,flat,project)
def joint(n,p,r,b):
 x,y,z=p;path=[(x,y-1.1*r,z),(x,y-.8*r,z),(x,y,z),(x,y+.78*r,z),(x,y+1.05*r,z)];return tube(n,path,[.3*r,.70*r,r,.66*r,.23*r],rim,b,12,.83)

