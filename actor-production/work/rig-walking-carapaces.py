"""Fit moving legs to individually traced limb landmarks on the original painted mesh."""
from pathlib import Path
import sys,json
import numpy as np
import bpy
from mathutils import Vector
w=Path(__file__).resolve().parent
slug=sys.argv[sys.argv.index('--')+1];d=w/'actor-drafts/bestiary'/slug
# Front-view pixel coordinates from the actor's own 480px orthographic render.
# Each chain contains its hip, knee, ankle, and toe.
specs={
'ledger_crawler':((30,61,449,418),[
 ('back.left',[(101,248),(84,285),(64,338),(52,355)]),
 ('front.left',[(176,274),(158,319),(145,378),(128,397)]),
 ('front.right',[(297,274),(315,326),(325,383),(344,405)]),
 ('back.right',[(356,250),(391,292),(402,338),(427,358)])],24),
'mirror_beetle':((30,130,449,349),[
 ('rear.left',[(153,239),(117,216),(64,269),(33,279)]),
 ('mid.left',[(168,257),(148,254),(107,312),(82,328)]),
 ('front.left',[(207,272),(200,284),(193,325),(184,346)]),
 ('palp.left',[(258,281),(265,303),(282,332),(301,342)]),
 ('rear.right',[(345,259),(371,242),(406,300),(445,321)]),
 ('palp.right',[(350,292),(367,291),(375,311),(383,324)])],12),
'shard_tick':((30,60,449,420),[
 ('rear.left',[(140,240),(83,191),(52,243),(34,322)]),
 ('mid.left',[(128,270),(77,237),(48,262),(36,329)]),
 ('front.left',[(139,283),(106,308),(80,355),(82,404)]),
 ('fang.left',[(232,286),(211,329),(180,383),(150,417)]),
 ('fang.right',[(280,295),(301,328),(315,363),(321,407)]),
 ('front.right',[(346,250),(369,283),(386,324),(391,365)]),
 ('rear.right',[(391,218),(415,232),(435,268),(447,317)])],14)
}
bounds,chains,radius=specs[slug]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'textured.glb'))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
def points(obj):
    return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
p=points(mesh);lo=p.min(0);span=np.ptp(p,axis=0);xmin,ymin,xmax,ymax=bounds
screen=np.column_stack((xmin+(p[:,0]-lo[0])/span[0]*(xmax-xmin),ymax-(p[:,2]-lo[2])/span[2]*(ymax-ymin)))
def locate(uv):
    delta=np.linalg.norm(screen-uv,axis=1);near=np.argpartition(delta,32)[:32]
    return np.array([lo[0]+(uv[0]-xmin)*span[0]/(xmax-xmin),np.median(p[near,1]),lo[2]+(ymax-uv[1])*span[2]/(ymax-ymin)])
scale=span[0]/(xmax-xmin)
rig=bpy.data.objects.new(slug,bpy.data.armatures.new(slug+' articulated limbs'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    ob=rig.data.edit_bones.new(name);ob.head=a;ob.tail=b
    if parent:ob.parent=rig.data.edit_bones[parent]
core=p.mean(0);bone('shell',core,core+[0,0,.12*span[0]])
parts=[];tips={};paths=[]
for name,coords in chains:
    path=np.array([locate(uv) for uv in coords]);paths.append(path)
    names=[name+'.'+s for s in ['hip','knee','toe']]
    for j,(a,b) in enumerate(zip(path,path[1:])):
        bone(names[j],a,b,names[j-1] if j else 'shell');parts.append(names[j])
    tips[name]=path[-1]
bpy.ops.object.mode_set(mode='OBJECT')
def smooth(x):
    t=x.clip(0,1);return t*t*(3-2*t)
dist=[];chain_weights=[];progress=[]
for path in paths:
    lengths=np.linalg.norm(np.diff(path,axis=0),axis=1);cum=np.r_[0,np.cumsum(lengths)]
    distances=[];arc=[]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        axis=b-a;t=np.clip((p-a)@axis/(axis@axis),0,1)
        distances.append(np.linalg.norm(p-a-t[:,None]*axis,axis=1))
        arc.append(cum[i]+t*lengths[i])
    distances=np.array(distances).T;idx=distances.argmin(1)
    s=np.array(arc).T[np.arange(len(p)),idx]
    dist.append(distances.min(1))
    progress.append(smooth(s/(1.2*radius*scale)))
    h1=smooth(.5+(s-cum[1])/(1.25*radius*scale));h2=smooth(.5+(s-cum[2])/(1.25*radius*scale))
    chain_weights.append(np.column_stack((1-h1,h1-h2,h2)))
dist=np.column_stack(dist)
rank=dist.argmin(1)
groups=[mesh.vertex_groups.new(name=n) for n in ['shell',*parts]]
for i,k in enumerate(rank):
    # The cutoff keeps adjacent legs and the carapace fixed when one limb flexes.
    limb=float(progress[k][i]*smooth(2.15-dist[i,k]/(radius*scale)))
    values=[(0,1-limb)]+[(1+3*k+j,limb*v) for j,v in enumerate(chain_weights[k][i])]
    for index,val in values:
        if val>0:groups[index].add([i],float(val),'REPLACE')
mat=mesh.matrix_world.copy();mesh.parent=rig;mesh.matrix_world=mat
mesh.modifiers.new('Segmented legs','ARMATURE').object=rig
dest=d/(slug.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('shell'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def posed():
    bpy.context.view_layer.update();return points(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posed();edges=np.array([e.vertices[:] for e in mesh.data.edges])
def edge_len(v):return np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
base=edge_len(rest);valid=base>span[0]*1e-5
def attached(name):
    idx=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==idx and g.weight>.80 for g in v.groups)]
anchors={name:attached(name+'.toe') for name,_ in chains}
shell=attached('shell');report={}
for name,_ in chains:
    for part in ('hip','knee'):
        label=name+'.'+part;bone=rig.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.x=.32
        v=posed();travel=np.linalg.norm(v-rest,axis=1)/span[0]
        measure=lambda ids:float(np.median(travel[ids])) if ids else 0
        record={'tipVertices':len(anchors[name]),'tipTravel':measure(anchors[name]),'shellTravel':measure(shell),'otherTipTravel':max(measure(ids) for n,ids in anchors.items() if n!=name),'stretch99':float(np.quantile(edge_len(v)[valid]/base[valid],.99))}
        assert record['tipVertices']>=6 and record['tipTravel']>.005 and record['otherTipTravel']<.001 and record['shellTravel']<.001 and record['stretch99']<1.65,(label,record)
        report[label]=record;bone.rotation_euler.x=0
(d/'leg-pose-review.json').write_text(json.dumps(report,indent=2))
print(slug,len(report),'isolated leg bends passed')
