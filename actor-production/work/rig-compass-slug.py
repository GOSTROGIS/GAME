"""Rebuild the four crossing compass stalks around the concept-textured lens meshes."""
import json,math,sys
from pathlib import Path
import bpy,bmesh
import numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent
d=w/'actor-drafts/bestiary/compass_slug'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'textured.glb'))
original=next(o for o in bpy.context.scene.objects if o.type=='MESH')
original.data.transform(original.matrix_world)
from mathutils import Matrix
original.matrix_world=Matrix.Identity(4)
pts=np.array([tuple(v.co) for v in original.data.vertices])
low=pts.min(0);span=np.ptp(pts,axis=0)
def pixel(x,y):
    return [low[0]+(x-30)/419*span[0],0,low[2]+(385-y)/291*span[2]]
def section(name,y,keep_above,x0=None,x1=None):
    bm=bmesh.new();bm.from_mesh(original.data)
    def clip(origin,normal):
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=origin,plane_no=normal,clear_inner=True)
    clip(pixel(30,y),(0,0,1 if keep_above else -1))
    if x0 is not None:clip(pixel(x0,y),(1,0,0))
    if x1 is not None:clip(pixel(x1,y),(-1,0,0))
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=span[0]*1e-6)
    rim=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-pixel(30,y)[2])<span[2]*1e-5 for v in e.verts)]
    if rim:
        filled=bmesh.ops.holes_fill(bm,edges=rim,sides=0)
        for f in filled['faces']:f.material_index=len(original.data.materials)
    data=original.data.copy()
    cap=bpy.data.materials.get('Bronze stalk socket') or bpy.data.materials.new('Bronze stalk socket')
    cap.diffuse_color=(.10,.073,.046,1)
    data.materials.append(cap)
    bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    return obj
body=section('Compass shell and mantle',234,False)
rig=bpy.data.objects.new('Compass Slug',bpy.data.armatures.new('Four compass stalks'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    joint=rig.data.edit_bones.new(name);joint.head=a;joint.tail=b
    if parent:joint.parent=rig.data.edit_bones[parent]
bone('mantle',pixel(160,340),pixel(220,280))
bone('tail.base',pixel(268,291),pixel(349,325),'mantle')
bone('tail.tip',pixel(349,325),pixel(444,360),'tail.base')
bpy.ops.object.mode_set(mode='OBJECT')
def bind(obj,joints):
    groups={n:obj.vertex_groups.new(name=n) for n in dict.fromkeys(joints)}
    for i,name in enumerate(joints):groups[name].add([i],1,'REPLACE')
    obj.parent=rig;obj.modifiers.new('Slug movement','ARMATURE').object=rig
body.parent=rig
body.modifiers.new('Gliding mantle','ARMATURE').object=rig
bg=[body.vertex_groups.new(name=n) for n in ('mantle','tail.base','tail.tip')]
for v in body.data.vertices:
    x=(v.co.x-low[0])/span[0]
    a=np.clip((x-.52)/.15,0,1);b=np.clip((x-.70)/.12,0,1)
    for g,wt in zip(bg,[1-a,a-b,b]):
        if wt>0:g.add([v.index],float(wt),'REPLACE')
def mat(name,color,metal):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=.55
    return m
hide=mat('Dark pleated dermis',(.093,.072,.048),.12)
ridge=mat('Ochre stalk ridges',(.16,.124,.083),.18)
brass=mat('Worn compass bezel',(.40,.23,.075),.65)
glass=mat('Convex compass glass',(.15,.22,.21),.44)
specs=[('west',70,124,180,[(144,249),(137,219),(119,194),(100,173)],.50),
       ('north',123,180,158,[(225,251),(204,214),(178,179),(151,149)],.34),
       ('east',195,253,159,[(151,251),(172,220),(200,184),(220,150)],.73),
       ('south',267,319,192,[(254,256),(279,230),(320,209),(333,183),(326,160),(310,151),(295,174)],.54)]
attachments=[]
for label,x0,x1,ycut,route,depth in specs:
    eye=section(label+' compass lens',ycut,True,x0,x1)
    ep=np.array([tuple(v.co) for v in eye.data.vertices])
    # Exclude fragments of adjacent stalks from the lens crop.
    bm=bmesh.new();bm.from_mesh(eye.data)
    remaining=set(bm.verts);islands=[]
    while remaining:
        stack=[remaining.pop()];component=[]
        while stack:
            v=stack.pop();component.append(v)
            for e in v.link_edges:
                u=e.other_vert(v)
                if u in remaining:remaining.remove(u);stack.append(u)
        islands.append(component)
    keep=max(islands,key=len)
    bmesh.ops.delete(bm,geom=[v for island in islands if island is not keep for v in island],context='VERTS')
    bm.to_mesh(eye.data);bm.free()
    ep=np.array([tuple(v.co) for v in eye.data.vertices])
    path=np.array([pixel(x,y) for x,y in route])
    root_depth={'west':-.077,'east':-.095,'north':-.032,'south':-.076}[label]*span[0]
    path[:,1]=np.linspace(root_depth,np.median(ep[:,1]),len(path))
    if label in ('east','north'):
        path[:,1]+=np.sin(np.linspace(0,math.pi,len(path)))*span[0]*(.033 if label=='east' else -.033)
    lens=ep.mean(0)
    bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
    names=[]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        name=f'{label}.stalk.{i+1}'
        bone(name,a,b,names[-1] if names else 'mantle');names.append(name)
    eyejoint=label+'.lens';bone(eyejoint,path[-1],lens,names[-1])
    bpy.ops.object.mode_set(mode='OBJECT');bind(eye,[eyejoint]*len(ep))
    # Set a convex compass behind its narrow brass rim, flush to the painted lens face.
    x,y={'west':(104,144),'north':(156,122),'east':(226,128),'south':(291,166)}[label]
    c=np.array(pixel(x,y))
    near=ep[np.linalg.norm((ep-c)[:,[0,2]],axis=1)<.027*span[0]]
    c[1]=np.min(near[:,1]) if len(near) else ep[:,1].min()
    for n,r,offset,material in [('rim',.020,.001,brass),('glass',.016,.004,glass)]:
        at=c.copy();at[1]-=offset*span[0]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=at)
        disc=bpy.context.object;disc.name=label+' '+n
        disc.scale=span[0]*np.array([r,r*.35,r*1.18])
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        disc.data.materials.append(material)
        for face in disc.data.polygons:face.use_smooth=True
        bind(disc,[eyejoint]*len(disc.data.vertices))
    # Overlapping ring rows use blended joints so bends do not open seams.
    rings=6;steps=20;verts=[];faces=[];influences=[]
    for k in range((len(path)-1)*rings+1):
        i=min(k//rings,len(path)-2);t=k/rings-i
        a,b=path[i:i+2]
        last=path[max(0,i-1)];nxt=path[min(i+2,len(path)-1)]
        m0=(b-last)*.5;m1=(nxt-a)*.5
        center=(2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b+(t**3-t*t)*m1
        tangent=(6*t*t-6*t)*a+(3*t*t-4*t+1)*m0+(-6*t*t+6*t)*b+(3*t*t-2*t)*m1
        tangent/=np.linalg.norm(tangent)
        u=np.cross(tangent,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(tangent,u)
        radius=span[0]*(.022-.007*k/((len(path)-1)*rings))*(1+.045*math.cos(k*1.6))
        for j in range(steps):
            ang=j*2*math.pi/steps
            verts.append(center+radius*(1+.06*math.cos(5*ang+k*.14))*(u*math.cos(ang)+v*math.sin(ang)))
            jprev=names[i-1] if i else 'mantle'
            jnext=names[i+1] if i+1<len(names) else eyejoint
            influences.append([(jprev,.5-t),(names[i],.5+t)] if t<.5 else [(names[i],1.5-t),(jnext,t-.5)])
            if k:faces.append(((k-1)*steps+j,(k-1)*steps+(j+1)%steps,k*steps+(j+1)%steps,k*steps+j))
    data=bpy.data.meshes.new(label+' pleated stalk');data.from_pydata(verts,[],faces);data.update()
    obj=bpy.data.objects.new(data.name,data);bpy.context.collection.objects.link(obj)
    data.materials.append(hide);data.materials.append(ridge)
    for f in data.polygons:f.use_smooth=True;f.material_index=int(f.index%steps in (3,8,12,17))
    groups={n:obj.vertex_groups.new(name=n) for n in ['mantle',*names,eyejoint]}
    for idx,pair in enumerate(influences):
        for n,val in pair:
            if val>0:groups[n].add([idx],val,'REPLACE')
    obj.parent=rig;obj.modifiers.new('Flexible stalk','ARMATURE').object=rig
    attachments.append((label,names[0],eyejoint,eye.name))
bpy.data.objects.remove(original,do_unlink=True)
dest=d/'compass-slug-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def xyz(name):
    bpy.context.view_layer.update()
    obj=bpy.data.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
rest={o:xyz(o) for *_,o in attachments}
report={}
for label,base,lens,o in attachments:
    for name in (base,lens):
        joint=rig.pose.bones[name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.38
        movement={n:float(np.linalg.norm(xyz(n)-pts,axis=1).max()/span[0]) for n,pts in rest.items()}
        assert movement[o]>.005 and all(movement[n]<.0001 for n in movement if n!=o),(name,movement)
        report[name]=movement
        joint.rotation_euler.x=0
bodyname='Compass shell and mantle'
base=xyz(bodyname)
for name in ('tail.base','tail.tip'):
    joint=rig.pose.bones[name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.38
    delta=np.linalg.norm(xyz(bodyname)-base,axis=1)/span[0]
    still=float(delta[base[:,0]<low[0]+.45*span[0]].max())
    assert delta.max()>.012 and still<.0001,(name,delta.max(),still)
    report[name]={'peak':float(delta.max()),'front':still}
    joint.rotation_euler.x=0
(d/'compass-pose-review.json').write_text(json.dumps(report,indent=2))
print('Ten stalk, lens and tail isolation checks passed')

