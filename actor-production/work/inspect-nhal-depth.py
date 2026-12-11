from pathlib import Path
import bpy,json,numpy as np
w=Path('work').resolve();d=w/'polished-renders/gatewarden_nhal';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(next((d/'rig-source').glob('landmark-traced-distal-torso-inset-spread-*-rig.glb'))));o=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
p=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);c,u=json.loads((d/'rig-source/original-frame.json').read_text());xy=np.column_stack([240+(p[:,0]-c[0])/u,240-(p[:,2]-c[2])/u]);z=(p[:,1]-c[1])/u
for x,y in [(211,169),(217,205),(204,145),(212,187),(224,217),(245,118),(253,126)]:
 ids=np.argpartition(np.linalg.norm(xy-[x,y],axis=1),60)[:60];print('DEPTH',x,y,np.round(np.quantile(z[ids],[0,.05,.15,.30,.5,.75,.9,1]),1))
