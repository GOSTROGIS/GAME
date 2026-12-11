"""Measure the exported replacement under a real-world tilt and a separate gait."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np,math
from mathutils import Vector,Matrix
w=Path(__file__).resolve().parent;slug=sys.argv[-1];d=w/'polished-renders'/slug;model=next(d.glob('*-authored.glb'));bird=slug=='ridgecock';k='vane' if bird else 'halo';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(model))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');D={}
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 for g in o.vertex_groups:
  ix=[v.index for v in o.data.vertices if any(a.group==g.index and a.weight>.95 for a in v.groups)]
  if ix:D.setdefault(g.name,[]).append((o,ix[::max(1,len(ix)//240)]))
def objpoints(name):
 o=next(o for o in bpy.context.scene.objects if o.name.startswith(name));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(e.matrix_world@v.co) for v in e.data.vertices])
def group(n):
 out=[]
 for o,ix in D[n]:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());out.extend([tuple(e.matrix_world@e.data.vertices[i].co) for i in ix])
 return np.array(out)
def turn(k,axis,degree):
 b=rig.pose.bones[k];pivot=rig.matrix_world@b.head;T=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(degree),4,axis)@Matrix.Translation(-pivot);b.matrix=rig.matrix_world.inverted()@T@rig.matrix_world@b.matrix;bpy.context.view_layer.update()
def reset(k):rig.pose.bones[k].matrix_basis=Matrix.Identity(4);bpy.context.view_layer.update()
def travel(a,b):return float(np.max(np.linalg.norm(a-b,axis=1)))
def near(A,B):return float(np.min(np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2)))
feet=[f'leg.{i}.3' for i in range(1,3 if bird else 5)];rest={n:group(n) for n in [k]+feet};proof={}
for i,f in enumerate(feet):
 b=f.rsplit('.',1)[0]+'.1';turn(b,'Y',24);m=travel(rest[f],group(f));still=max(travel(rest[s],group(s)) for s in feet if s!=f);assert m>.012 and still<.005,(b,m,still);proof[b]=[m,still];reset(b)
def mechanism():
 if bird:
  shaft=objpoints('Continuous copper arrow shaft');head=objpoints('Forged direction arrowhead');pivot=objpoints('Bearing collar');foot=objpoints('Socket anchored in tail');fletch=objpoints('Split vane fletching');return dict(shaftToArrowhead=near(shaft,head),shaftToPivot=near(shaft,pivot),spindleToSocket=near(objpoints('Copper bearing spindle'),foot),shaftToFletching=near(shaft,fletch))
 ring=objpoints('Broken gold halo with open center');n=norm=np.linalg.svd(ring-ring.mean(0),full_matrices=False)[2][2];r=ring-ring.mean(0);r-=np.outer(r@n,n);hole=float(np.min(np.linalg.norm(r,axis=1)));struts=[objpoints('Whisker strut '+str(i)) for i in [1,2,3]];dist=[near(q,ring) for q in struts];return dict(centerClearRadius=hole,maxStrutToRim=max(dist),threeStruts=dist)
before=mechanism();turn(k,'Z' if bird else 'X',30 if bird else 24);after=mechanism();m=travel(rest[k],group(k));still=max(travel(rest[s],group(s)) for s in feet);assert m>.025 and still<.001,(m,still)
for data in [before,after]:
 if bird:assert max(data.values())<.041,data
 else:assert data['centerClearRadius']>.052 and data['maxStrutToRim']<.014,data
receipt=dict(sha256=hashlib.sha256(model.read_bytes()).hexdigest(),axis='Z' if bird else 'X',degrees=30 if bird else 24,fixtureTravel=m,footDrift=still,restingConnections=before,posedConnections=after,independentLocomotion=proof);(d/'encounter-pose-review.json').write_text(json.dumps(receipt,indent=2));print(receipt)
from mathutils.bvhtree import BVHTree
def contactMeshes(left,right):
 def surface(key):
  o=next(o for o in bpy.context.scene.objects if o.name.startswith(key));e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[f.vertices[:] for f in e.data.polygons])
 return len(surface(left).overlap(surface(right)))
checks=([('Continuous copper arrow shaft','Forged direction arrowhead'),('Continuous copper arrow shaft','Bearing collar'),('Continuous copper arrow shaft','Split vane fletching 0'),('Continuous copper arrow shaft','Split vane fletching 1'),('Copper bearing spindle','Socket anchored in tail')] if bird else [('Broken gold halo with open center','Whisker strut '+str(i)) for i in (1,2,3)])
checks += [('Socket anchored in tail','geometry_0')] if bird else [('Whisker strut '+str(i),'geometry_0') for i in (1,2,3)]
def realContact():return {left+' / '+right:contactMeshes(left,right) for left,right in checks}
posed=realContact();reset(k);natural=realContact();print('Fixture contacts',posed,natural);assert min(posed.values())>0 and min(natural.values())>0
receipt.update(restingTriangleIntersections=natural,posedTriangleIntersections=posed)
(d/'encounter-pose-review.json').write_text(json.dumps(receipt,indent=2))


