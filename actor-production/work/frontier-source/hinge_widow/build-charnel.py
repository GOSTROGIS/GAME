from pathlib import Path
import sys
w=Path(__file__).resolve().parent
exec(compile((w/'charnel-base.py').read_text(encoding='utf-8-sig'),'charnel-base.py','exec'))
exec(compile((w/{'mother_nacre_open_rib':'nacre-model.py','prince_thirteen_throats':'prince-model.py','maw_behind_mercy':'maw-model.py','saint_vespera_second_shadow':'vespera-model.py'}[actor]).read_text(encoding='utf-8-sig'),'charnel-model.py','exec'))
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.data.validate(clean_customdata=False);o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join();bpy.context.object.data.validate(clean_customdata=False)
dest=out/(actor.replace('_','-')+'-authored.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
gs=[]
for o in objs:
 for vert in o.data.vertices:
  top=max(vert.groups,key=lambda g:g.weight);gs.append(o.vertex_groups[top.group].name if top.weight>.86 else '')
gs=np.array(gs);rest=coords();height=np.ptp(rest[:,2]);report={}
for n,target,still in tests:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.38;d=np.linalg.norm(coords()-rest,axis=1)/height;mv=float(np.quantile(d[gs==target],.9));st=float(np.quantile(d[gs==still],.90));assert mv>.0015 and st<.003,(n,mv,st)
 report[n]={'travel':mv,'otherControlP90':st,'sampledVertices':int((gs==target).sum())};b.rotation_euler.x=0
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def first(x,y):
 pp=pt(x,y,0);pp.y=-4;hit,p,*_=bpy.context.scene.ray_cast(dg,pp,Vector((0,1,0)));return p.y*240 if hit else None
if actor.startswith('mother'):
 recess=[first(*p) for p in [(202,263),(211,300),(199,342)]];jamb=[first(*p) for p in [(155,255),(253,295)]]
 assert min(recess)-max(jamb)>32,(recess,jamb)
 gaps=[first(*p) for p in [(95,198),(88,234),(108,286),(327,190),(351,241),(311,290)]]
 assert gaps.count(None)>=2,gaps
 clearance={'doorDepthSamples':recess,'jambDepthSamples':jamb,'emptyArmGapSamples':gaps.count(None)}
elif actor.startswith('prince'):
 samples=[first(x,y) for x,y in [(201,60),(225,57),(250,65),(226,26)]];assert samples.count(None)>=3,samples
 clearance={'haloOpenSamples':samples.count(None),'distinctThroatControls':len([n for n in report if n.startswith('mouth.')])};assert clearance['distinctThroatControls']==13
elif actor.startswith('maw'):
 seam=first(223,198);edge=first(211,198);assert seam is not None and edge is not None and seam-edge>6,(seam,edge)
 clearance={'singleMouthSeamDepth':seam,'adjacentSheathDepth':edge,'claspControls':len([n for n in report if n.endswith('.clasp')])}
else:
 apertures=[first(x,y) for x,y in [(197,81),(201,72),(200,88)]];assert apertures.count(None)>=2,apertures
 clearance={'openHaloSamples':apertures.count(None)}
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'clearance':clearance},indent=2));print(len(report),'independent controls passed',clearance)

