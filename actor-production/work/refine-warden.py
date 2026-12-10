import bpy
import math
from mathutils import Vector
from pathlib import Path
import numpy as np

base = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base/'bell-warden-pilot.glb'))
ob = next(o for o in bpy.context.scene.objects if o.type=='MESH')
mesh = ob.data
image = bpy.data.images.load(str(base/'GAME/assets/characters/bell-warden-v2-cutout.png'))
w,h=image.size
pixels=np.empty(w*h*4,dtype='f')
image.pixels.foreach_get(pixels)
rgba=pixels.reshape(h,w,4)
y,x=np.where(rgba[:,:,3]>.5)
pos=np.array([tuple(ob.matrix_world @ v.co) for v in mesh.vertices])
u=(pos[:,0]-pos[:,0].min())/np.ptp(pos[:,0])
v=(pos[:,2]-pos[:,2].min())/np.ptp(pos[:,2])
uv=np.stack(((x.min()+u*np.ptp(x)+.5)/w,(y.min()+v*np.ptp(y)+.5)/h),axis=1)
layer=mesh.uv_layers.new(name='Concept projection')
mat=bpy.data.materials.new('Reference detail')
mat.use_nodes=True
tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=image
shader=mat.node_tree.nodes.get('Principled BSDF')
mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
shader.inputs['Roughness'].default_value=.82
mesh.materials.append(mat)
for face in mesh.polygons:
    normal=ob.matrix_world.to_3x3() @ face.normal
    coords=uv[list(face.vertices)]
    if normal.y < -.12 and all(rgba[min(h-1,int(b*h)),min(w-1,int(a*w)),3]>.98 for a,b in coords):
        face.material_index=len(mesh.materials)-1
    for loop,coord in zip(face.loop_indices,coords):
        layer.data[loop].uv=coord
bpy.ops.export_scene.gltf(filepath=str(base/'bell-warden-refined.glb'),export_format='GLB')
