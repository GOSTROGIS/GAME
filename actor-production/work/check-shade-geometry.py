"""Verify custom geometry and movement in the exported shade-character models."""
from pathlib import Path
import sys,math,json,bpy,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;s=sys.argv[-1];d=w/'polished-renders'/s
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/(s.replace('_','-')+'-cast-rig.glb')))
scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def verts(o):return np.array([tuple(o.evaluated_get(dg).matrix_world@v.co) for v in o.evaluated_get(dg).data.vertices])
def ray(p,v):return scene.ray_cast(dg,Vector(p),Vector(v),distance=3.8)
if s=='hobb_marr_shade_driver':
    rig=next(o for o in scene.objects if o.type=='ARMATURE');wbone=rig.pose.bones['wheel.spin']
    ctr=np.array(rig.matrix_world@wbone.head);axis=np.array((rig.matrix_world@wbone.tail)-(rig.matrix_world@wbone.head));axis/=np.linalg.norm(axis)
    spoke=next(o for o in scene.objects if o.name.startswith('Carved oak spoke'));body=max((o for o in scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
    p0=verts(spoke);body0=verts(body)
    wbone.rotation_mode='XYZ';wbone.rotation_euler.y=.51;bpy.context.view_layer.update();p1=verts(spoke);body1=verts(body)
    motion=np.linalg.norm(p1-p0,axis=1);slip=abs((p1-p0)@axis)
    assert motion.max()>.06 and slip.max()<.001 and np.linalg.norm(body1-body0,axis=1).max()<.0001
    radial=[]
    radialvec=np.cross(axis,[0,0,1]);radialvec/=np.linalg.norm(radialvec)
    radius=max(np.linalg.norm(verts(o)-ctr,axis=1).max() for o in scene.objects if o.name.startswith('Hooped wagon rim'))
    for t in np.arange(40)*math.tau/40:
        p=ctr+.73*radius*(math.cos(t)*radialvec+math.sin(t)*np.array([0,0,1]))
        hit=ray(p-axis*.22,axis)
        if not hit[0] or (np.linalg.norm(np.array(hit[1])-p)>.052):radial.append(round(t,3))
    assert len(radial)>=15,len(radial)
    result=dict(joint='wheel.spin',movingSpokeVertices=int((motion>.001).sum()),axialSlip=float(slip.max()),stationaryBodyMax=float(np.linalg.norm(body1-body0,axis=1).max()),clearProbeAngles=radial)
else:
    o=next(o for o in scene.objects if o.name.startswith('Interior chest recess'));p=verts(o);lo=p.min(0);hi=p.max(0);center=(lo+hi)/2
    distances=[]
    for dx,dz in [(-.22,.21),(.22,.21),(0,0),(0,-.28)]:
        origin=center.copy();origin[0]+=(hi[0]-lo[0])*dx;origin[2]+=(hi[2]-lo[2])*dz;origin[1]=lo[1]-.5
        h=ray(origin,[0,1,0]);assert h[0] and h[4].name.startswith('Interior chest recess'),(h[0],h[4].name if h[0] else None)
        distances.append(float(h[1].y-lo[1]));assert distances[-1]>.016
    result=dict(clearInteriorRays=len(distances),minimumRecessDepth=min(distances))
(d/'geometry-review.json').write_text(json.dumps(result,indent=2));print(result)
