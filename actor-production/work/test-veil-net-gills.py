from pathlib import Path
import bpy, sys, json, math, hashlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from collections import deque
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1];d=w/'polished-renders'/slug;model=next(d.glob('*-authored.glb'))
exec((w/'test-breath-garments.py').read_text(encoding='utf-8-sig').split("if slug=='exhale_rag':")[0])
def face_scene():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return dg
def move(name,delta):apply(name,Matrix.Translation(Vector(delta)))
if slug=='moonless_netling':
 # Isolate net-bound faces regardless of material. The rest of the mesh must not make holes in this projection.
 verts=[];faces=[];dg=face_scene()
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH':continue
  ix={g.index for g in ob.vertex_groups if g.name.startswith('net.') or g.name=='cast.net'};allowed={v.index for v in ob.data.vertices if sum(g.weight for g in v.groups if g.group in ix)>.97};e=ob.evaluated_get(dg);offset=len(verts);verts.extend([tuple(e.matrix_world@v.co) for v in e.data.vertices]);faces.extend([tuple(offset+j for j in p.vertices) for p in e.data.polygons if all(j in allowed for j in p.vertices)])
 tree=BVHTree.FromPolygons(verts,faces);pix=np.zeros((230,224),dtype=bool)
 def ray(x,y):return tree.ray_cast(Vector(((x-240)*.005,-5.,1+(240-y)*.005)),Vector((0,1,0)),10)[0] is not None
 for row in range(230):
  for col in range(224):pix[row,col]=ray(col+40,row+215)
 # Classify regions enclosed by projected twine; exclude the exterior and tiny incidental loops in knots.
 from collections import deque
 free=~pix;regions=[]
 for row,col in zip(*np.nonzero(free)):
  if not free[row,col]:continue
  qq=deque([(row,col)]);free[row,col]=False;edge=False;area=0
  while qq:
   rr,cc=qq.pop();area+=1
   if rr in (0,229) or cc in (0,223):edge=True
   for a,b0 in [(rr-1,cc),(rr+1,cc),(rr,cc-1),(rr,cc+1)]:
    if 0<=a<230 and 0<=b0<224 and free[a,b0]:free[a,b0]=False;qq.append((a,b0))
  if not edge and area>=18:regions.append(area)
 # Ray assess apertures over the lower net where no body art projects.
 openings=float(np.mean(~pix[120:170,25:195]));assert openings>.79 and len(regions)>=5,(openings,regions)
 move('net.knot',(0,0,.14));posed=capture();fv=drift(before,posed,['net.knot']);fix=drift(before,posed,['net.A','net.B','skull','hips']);assert fv>.13 and fix<1e-5
 proof=dict(openAreaFraction=round(openings,4),closedFishingCells=len(regions),minimumCellPixels=min(regions),knotPull=fv,fixedHandTieAndBodyDrift=fix,netBoundFaces=len(faces))
else:
 def lit(x,z):
  hit,loc,n,idx,ob,_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,-5,z)),Vector((0,1,0)),distance=12.)
  if not hit:return False
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data.materials[e.data.polygons[idx].material_index]
  return 'photophore' in m.name.lower()
 def mask(k):
  p=before[k];xx=np.linspace(p[:,0].min(),p[:,0].max(),30);zz=np.linspace(p[:,2].min(),p[:,2].max(),26);return sum(lit(x,z) for x in xx for z in zz)
 stats=[]
 for j in range(3):
  key=f'gill.{j}';restLit=mask(key);move(key,(0,.024,0));posed=capture();off=mask(key);other=drift(before,posed,[f'gill.{(j+1)%3}','hips']);assert restLit>0 and off<=restLit*.18 and other<1e-5,(key,restLit,off,other)
  stats.append(dict(key=key,litSamples=restLit,extinguishedSamples=off,otherGillAndBodyTravel=other));move(key,(0,-.024,0));face_scene()
 for j in range(3):
  key=f'pool.{j}';rig.pose.bones[key].scale=(1,.66,1);state=capture();assert drift(before,state,[key])>.01 and drift(before,state,['hips','gill.0'])<1e-5;rig.pose.bones[key].scale=(1,1,1)
 textures=[im.name for im in bpy.data.images if im.packed_file];assert any('raider-unlit-hide' in n for n in textures),textures
 proof=dict(gillCutoff=stats,hideTexture=textures,poolControls=3)
proof['sha256']=hashlib.sha256(model.read_bytes()).hexdigest();(d/'encounter-pose-review.json').write_text(json.dumps(proof,indent=2));print(proof)
