"""blender -b -P edit_actor.py -- path/to/actor.glb path/to/editable.blend"""
from pathlib import Path
import sys
import bpy
source,target=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert rigs and meshes and any(o.find_armature() for o in meshes),'Expected an articulated actor'
for img in bpy.data.images:
    if img.source=='FILE' and not img.packed_file:img.pack()
target.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
print(f'Saved editable Blender scene with {len(meshes)} meshes and {sum(len(r.data.bones) for r in rigs)} joints.')
