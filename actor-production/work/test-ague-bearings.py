"""Exercise the White Ague encounter cues on the same GLBs served by the gallery."""
import bpy, numpy as np, json, hashlib, sys
from mathutils import Matrix, Vector
from pathlib import Path
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
folder=w/'polished-renders'/slug;model=next(folder.glob('*-authored.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
samples={}
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    by={}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.weight>.98: by.setdefault(ob.vertex_groups[g.group].name,[]).append(v.index)
    for key,ids in by.items():samples.setdefault(key,[]).append((ob,ids[::max(1,len(ids)//400)]))
def points():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out={}
    for key,parts in samples.items():
        a=[]
        for ob,ix in parts:
            e=ob.evaluated_get(dg);a.extend([tuple(e.matrix_world @ e.data.vertices[i].co) for i in ix])
        out[key]=np.array(a)
    return out
def rotate(key,pos,turn):
    center=Vector(pos);p=rig.pose.bones[key];rw=rig.matrix_world
    spin=Matrix.Translation(center) @ Matrix.Rotation(turn,4,'Y') @ Matrix.Translation(-center)
    p.matrix=rw.inverted() @ spin @ rw @ p.matrix
def axis(key):
    p=rig.pose.bones[key];return tuple(rig.matrix_world @ p.head)
def drift(a,b,keys):return max(float(np.linalg.norm(a[k]-b[k],axis=1).max()) for k in keys)
def bearing(vec):
    x,z=vec[0],vec[2]
    return ('east' if x>0 else 'west') if abs(x)>abs(z) else ('north' if z>0 else 'south')
if slug=='salt_compass':
    rest=points(); shades=[k for k in samples if k.startswith('shade.')]
    center=np.array(axis('hub'))
    # For each shadow, the palm end marks the direction it departs from on the hub.
    tips={k:np.array(rig.matrix_world @ rig.pose.bones[k].tail) for k in shades}
    def assignments():return {bearing(np.array(rig.matrix_world @ rig.pose.bones[k].tail)-center) for k in shades}
    original=assignments()
    for k in shades:rotate(k,center,np.pi/2)
    moved=points();new=assignments();fixed=drift(rest,moved,set(samples)-set(shades))
    assert len(original)==len(new)==3 and original!=new and fixed<1e-5
    assert min(np.linalg.norm(moved[k]-rest[k],axis=1).mean() for k in shades)>.2
    cardinals={'north','south','east','west'}
    result={'firstBareArm':(cardinals-original).pop(),'nextBareArm':(cardinals-new).pop(),'maxArmAndHubMotion':fixed}
else:
    rest=points();signs=[k for k in samples if k.startswith('sign.')];center=axis('bearings')
    rotate('bearings',center,2*np.pi/22);moved=points()
    fixed=drift(rest,moved,set(samples)-set(signs)-{'bearings'})
    wheel=min(np.linalg.norm(rest[k]-moved[k],axis=1).mean() for k in signs)
    assert len(signs)==22 and wheel>.03 and fixed<1e-5
    p=rig.pose.bones['sign.03'];p.rotation_mode='XYZ';p.rotation_euler.x+=.60
    bent=points();neighbor=drift(moved,bent,set(signs)-{'sign.03'})
    bend=drift(moved,bent,['sign.03'])
    assert bend>.02 and neighbor<1e-5
    result={'independentSigns':len(signs),'oneIndexRotation':2*np.pi/22,'minimumSignTravel':wheel,'maxTorsoAndLimbTravel':fixed,'targetedSignTipTravel':bend,'maxNeighboringSignMotion':neighbor}
result['sha256']=hashlib.sha256(model.read_bytes()).hexdigest()
(folder/'encounter-pose-review.json').write_text(json.dumps(result,indent=2));print(result)
