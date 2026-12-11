"""Build the Echo Choir moth's rigid urn wings and individually weighted trails of ash."""
from pathlib import Path
import bpy, bmesh, numpy as np, math, json
from mathutils import Vector
w=Path(__file__).resolve().parent
d=w/'actor-drafts/bestiary/urn_moth'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'recovered-paint.glb'))
m=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def points(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=points(m);low=p.min(0);span=np.ptp(p,axis=0)
def screen(p):
    return np.column_stack((30+(p[:,0]-low[0])*419/span[0],371-(p[:,2]-low[2])*263/span[2]))
sx,sy=screen(p).T
# The photograph includes a cast shadow under the moth and detached dust clouds.
# Preserve the ceramic body, antennae, wing shells and the two root tendrils.
bm=bmesh.new();bm.from_mesh(m.data)
remove=(sy>np.interp(sx,[30,147,175,205,225,248,280,320,450],[211,253,251,228,232,252,254,241,214])) | (sx<63) | (sx>416)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if remove[v.index]],context='VERTS')
bm.to_mesh(m.data);bm.free();m.data.update()
def xyz(u,v,depth=0):
    return Vector((low[0]+(u-30)*span[0]/419,low[1]+span[1]*(.48+depth),low[2]+(371-v)*span[2]/263))
rig=bpy.data.objects.new('Urn Moth',bpy.data.armatures.new('Ceramic wings and drifting ash'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    ob=rig.data.edit_bones.new(name);ob.head=xyz(*a);ob.tail=xyz(*b)
    if parent:ob.parent=rig.data.edit_bones[parent]
bone('thorax',(247,210),(247,142))
bone('wing.left',(224,172),(74,190),'thorax')
bone('wing.right',(267,172),(409,193),'thorax')
bone('plume.base',(244,213),(252,255),'thorax')
bone('plume.bend',(252,255),(282,290),'plume.base')
bone('plume.tip',(282,290),(322,307),'plume.bend')
bpy.ops.object.mode_set(mode='OBJECT')
names=['thorax','wing.left','wing.right','plume.base','plume.bend','plume.tip']
def skin(obj,weights):
    groups=[obj.vertex_groups.new(name=n) for n in names]
    for i,ww in enumerate(weights):
        for j in np.flatnonzero(ww>1e-6):groups[j].add([i],float(ww[j]),'REPLACE')
    mat=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=mat
    obj.modifiers.new('Flight articulation','ARMATURE').object=rig
def smooth(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)
x,y=screen(points(m)).T
left=smooth((228-x)/12);right=smooth((x-262)/12)
# Antennae follow the head. The rigid urns reach their hinge below them.
shoulder=np.maximum(smooth((y-117)/15),smooth((abs(x-246)-31)/14))
left*=shoulder;right*=shoulder
base=(1-left-right)*smooth((y-207)/20)
skin(m,np.column_stack((1-left-right-base,left,right,base,np.zeros(len(x)),np.zeros(len(x)))))
rng=np.random.default_rng(409)
verts=[];faces=[];weights=[];colors=[]
def stroke(path,group,n,radius,scatter):
    uv=np.array(path);start=len(verts)
    for j in range(n):
        t=j/(n-1);at=t*(len(uv)-1);k=min(int(at),len(uv)-2);frac=at-k
        pt=uv[k]*(1-frac)+uv[k+1]*frac
        pt=pt+rng.normal(0,scatter,2)
        size=radius*(.22+.78*math.sin(math.pi*t)**.65)*rng.uniform(.55,1.2)
        center=xyz(*pt,depth=.04*math.sin(7*t)+rng.uniform(-.04,.04))
        ww=np.zeros(6)
        if group==3:
            mid=smooth((t-.35)/.20);tip=smooth((t-.67)/.20)
            ww[3:]=[1-mid,mid-tip,tip]
        else:ww[group]=1
        for v in range(4):
            angle=v*math.pi/2
            verts.append(tuple(center+Vector((size*.001*math.cos(angle),size*.001*math.sin(angle),0))))
            weights.append(ww)
        if j:
            for v in range(4):
                a=start+4*(j-1)+v;b=start+4*(j-1)+(v+1)%4
                faces.append((a,b,b+4,a+4))
                colors.append(int(rng.choice([0,1,2],p=[.58,.33,.09])))
for path,group,thickness in [
 ([(243,220),(244,242),(252,263),(269,283),(292,295),(313,302)],3,1.6),
 ([(81,226),(61,225),(44,216),(34,196),(33,177),(42,157),(57,148)],1,.75),
 ([(395,246),(413,241),(434,226),(444,207),(443,192)],2,.8)]:
    for i in range(11):
        offset=rng.normal(0,2,(len(path),2))
        stroke(np.asarray(path)+offset,group,39,thickness,rng.uniform(.2,.9))
dust=bpy.data.meshes.new('Ash filaments');dust.from_pydata(verts,[],faces);dust.update()
obj=bpy.data.objects.new('Trailing ash',dust);bpy.context.collection.objects.link(obj)
for name,c in [('Charcoal',(.065,.048,.064,1)),('Violet ash',(.21,.15,.21,1)),('Ember fleck',(.49,.37,.26,1))]:
    mt=bpy.data.materials.new(name);mt.diffuse_color=c;dust.materials.append(mt)
for face,index in zip(dust.polygons,colors):face.material_index=index
skin(obj,weights)
dest=d/'urn-moth-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
m=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
def actual():
    bpy.context.view_layer.update();return points(m.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=actual();x,y=screen(rest).T;report={}
for label,target,other in [('wing.left',x<155,x>330),('wing.right',x>330,x<155)]:
    b=rig.pose.bones[label];b.rotation_mode='XYZ';b.rotation_euler.x=.55
    moved=np.linalg.norm(actual()-rest,axis=1)/span[0]
    core=(abs(x-246)<8)&(y<204)
    data=dict(wingTravel=float(np.median(moved[target])),otherWingMax=float(moved[other].max()),thoraxMax=float(moved[core].max()))
    assert data['wingTravel']>.07 and max(data['otherWingMax'],data['thoraxMax'])<.0001,data
    report[label]=data;b.rotation_euler.x=0
(d/'wing-pose-review.json').write_text(json.dumps(report,indent=2))
print(report)
