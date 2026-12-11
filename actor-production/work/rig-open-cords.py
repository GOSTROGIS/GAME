"""Fit separate cord, hand, foot and relic controls to each Exact Word silhouette."""
from pathlib import Path
import bpy,numpy as np,json,sys
from mathutils import Vector
w=Path(__file__).resolve().parent
slug=sys.argv[sys.argv.index('--')+1];d=w/'actor-drafts/bestiary'/slug
# Landmarks measured in percent of the individual reference bounds: shoulder, elbow,
# wrist, fingertips, hip, knee, ankle and toe. Image-left and image-right are independent.
spec={
'prior_cord':([(40,15),(17,35),(10,49),(4,58),(12,65),(22,79),(29,88),(18,98)],[(62,14),(85,35),(91,49),(96,58),(88,65),(78,79),(70,88),(82,98)]),
'hush_monk':([(35,15),(3,31),(34,36),(44,25),(18,41),(5,67),(17,86),(7,98)],[(68,15),(97,31),(70,36),(58,25),(83,41),(95,67),(80,86),(91,98)]),
'inkless_lector':([(36,15),(14,32),(8,47),(5,57),(15,56),(14,77),(15,91),(3,99)],[(60,15),(73,25),(87,27),(98,22),(82,44),(82,71),(82,91),(94,98)]),
'exact_word_adept':([(37,17),(16,31),(7,52),(4,62),(21,68),(18,82),(18,92),(5,99)],[(66,17),(84,31),(94,52),(97,62),(80,68),(83,82),(84,92),(94,99)]),
'abbot_of_exact_words':([(34,23),(18,34),(17,44),(4,39),(14,48),(13,70),(25,87),(14,98)],[(66,23),(84,34),(84,44),(97,39),(86,48),(87,70),(76,87),(86,99)]),
'mute_porter':([(34,16),(5,32),(33,35),(42,24),(15,42),(4,67),(18,86),(7,96)],[(65,16),(89,32),(66,35),(54,24),(79,42),(89,67),(77,87),(96,98)]),
'pause_inquisitor':([(36,16),(3,33),(35,37),(44,24),(16,41),(5,71),(18,88),(7,98)],[(66,16),(97,33),(68,37),(58,24),(84,42),(96,71),(80,88),(94,98)]),
'vow_sweeper':([(40,12),(21,25),(23,34),(28,37),(36,47),(25,68),(21,86),(16,89)],[(60,12),(74,20),(54,49),(49,56),(57,56),(63,71),(58,87),(69,94)]),
'comma_blade':([(55,16),(33,32),(54,36),(61,25),(42,41),(20,71),(28,88),(17,98)],[(77,16),(97,32),(83,35),(74,24),(95,41),(86,70),(73,87),(80,96)])}
left,right=spec[slug]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'rope-volume.glb'))
m=next(o for o in bpy.context.scene.objects if o.type=='MESH');bpy.context.view_layer.objects.active=m
dec=m.modifiers.new('Preserve rope silhouette','DECIMATE');dec.ratio=min(1,46000/len(m.data.polygons));bpy.ops.object.modifier_apply(modifier=dec.name)
for f in m.data.polygons:f.use_smooth=True
def points(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
p=points(m);lo=p.min(0);span=np.ptp(p,axis=0)
screen=np.column_stack(((p[:,0]-lo[0])/span[0]*100,(1-(p[:,2]-lo[2])/span[2])*100))
def where(pt):
    dist=np.linalg.norm(screen-pt,axis=1);ids=np.argpartition(dist,16)[:16]
    return np.array([lo[0]+pt[0]*span[0]/100,np.median(p[ids,1]),lo[2]+(1-pt[1]/100)*span[2]])
rig=bpy.data.objects.new(slug,bpy.data.armatures.new('Cord and relic controls'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT');names=[];segments=[]
def bone(n,a,b,parent=None):
    ob=rig.data.edit_bones.new(n);x,y=where(a),where(b);ob.head=x;ob.tail=y
    if parent:ob.parent=rig.data.edit_bones[parent]
    names.append(n);segments.append((x,y));return n
hood=(np.array(left[0])+right[0])/2
bone('cowl',hood,(hood[0],1))
for side,row in [('L',left),('R',right)]:
    shoulder,elbow,wrist,fingers,hip,knee,ankle,toe=row
    arm=bone('shoulder.'+side,shoulder,elbow,'cowl')
    fore=bone('elbow.'+side,elbow,wrist,arm)
    bone('hand.'+side,wrist,fingers,fore)
    thigh=bone('thigh.'+side,hip,knee,'cowl')
    shin=bone('shin.'+side,knee,ankle,thigh)
    bone('foot.'+side,ankle,toe,shin)
props={'mute_porter':('reliquary',(50,42),(50,77),'cowl'),'pause_inquisitor':('lacuna',(48,64),(76,65),'cowl'),
       'vow_sweeper':('broom',(25,35),(85,83),'hand.L'),'comma_blade':('comma',(50,35),(13,24),'hand.L'),
       'exact_word_adept':('apron',(49,68),(49,89),'cowl'),'abbot_of_exact_words':('halo',(49,18),(49,2),'cowl')}
if slug in props:bone(*props[slug])
bpy.ops.object.mode_set(mode='OBJECT')
dist=[]
for a,b in segments:
    t=np.clip(((p-a)@(b-a))/np.dot(b-a,b-a),0,1);dist.append(np.linalg.norm(p-a-t[:,None]*(b-a),axis=1))
dist=np.column_stack(dist[:-1] if slug in props else dist)
scores=-dist**2/(2*(span[2]*.026)**2);field=np.exp(scores-scores.max(1)[:,None]);field/=field.sum(1)[:,None]
x,y=screen.T
def interp(t):t=np.clip(t,0,1);return t*t*(3-2*t)
# The flexible bottom rope is shared by the ankles; moving one foot leaves the other planted.
el,er=sorted([left[6][0],right[6][0]])
blend=interp((x-el)/(er-el));bottom=interp((y-87)/5)*interp((x-el+3)/7)*interp((er+3-x)/7)
if slug=='vow_sweeper':bottom*=interp((y-89)/6)
field*=1-bottom[:,None];field[:,names.index('foot.L')]+=bottom*(1-blend);field[:,names.index('foot.R')]+=bottom*blend
if slug in props:
    if slug=='mute_porter':mask=(x>31)&(x<69)&(y>39)&(y<82)
    elif slug=='pause_inquisitor':mask=(x>12)&(x<89)&(y>57)&(y<72)
    elif slug=='exact_word_adept':mask=(x>22)&(x<79)&(y>67)&(y<95)
    elif slug=='abbot_of_exact_words':mask=(y<23)&((abs(x-50)>16)|(y<6))
    elif slug=='comma_blade':
        from mathutils import Vector
        # Purple oxidized blade returns toward the left hand on the upper crescent.
        mask=(x<36)&(y<44)&(y>8)&((x<29)|(y<19)|(y>39))
    else:
        diag=35+(x-25)*.82
        mask=(abs(y-diag)<2.4)&(x>25)&(x<83) | ((x>70)&(y>76)&(y<94))
    field=np.column_stack((field*(~mask[:,None]),mask.astype(float)))
# At the short curled hands, proximity to the torso or other wrist can outweigh the
# intended joint. Anchor the digital end of each traced hand to its own control.
for side in ['L','R']:
    index=names.index('hand.'+side);a,b=segments[index]
    axis=b-a;along=np.clip((p-a)@axis/np.dot(axis,axis),0,1)
    offset=np.linalg.norm(p-a-along[:,None]*axis,axis=1)/span[2]
    lock=interp((.046-offset)/.017)*interp((along-.035)/.30)
    if slug in props:lock*=1-field[:,-1]
    field*=1-lock[:,None];field[:,index]+=lock
if slug=='vow_sweeper':
    for side in ['L','R']:
        index=names.index('foot.'+side);a,b=segments[index];axis=b-a
        along=np.clip((p-a)@axis/np.dot(axis,axis),0,1)
        offset=np.linalg.norm(p-a-along[:,None]*axis,axis=1)/span[2]
        lock=interp((.034-offset)/.012)*interp((along-.025)/.22)*(1-field[:,-1])
        field*=1-lock[:,None];field[:,index]+=lock
groups=[m.vertex_groups.new(name=n) for n in names]
ids=np.argsort(-field,axis=1)[:,:4];vals=np.take_along_axis(field,ids,axis=1);vals/=vals.sum(1,keepdims=True)
for i,(ii,vv) in enumerate(zip(ids,vals)):
    for idx,val in zip(ii,vv):
        if val>1e-6:groups[idx].add([i],float(val),'REPLACE')
mat=m.matrix_world.copy();m.parent=rig;m.matrix_world=mat;m.modifiers.new('Rope and relic joints','ARMATURE').object=rig
dest=d/(slug.replace('_','-')+'-rope.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
m=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('cowl'));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def pose():
    bpy.context.view_layer.update();return points(m.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=pose();report={}
def anchors(n):
    i=m.vertex_groups[n].index;return [v.index for v in m.data.vertices if any(g.group==i and g.weight>.98 for g in v.groups)]
for side,other in [('L','R'),('R','L')]:
    for hinge,target in [('shoulder','hand'),('thigh','foot')]:
        label=hinge+'.'+side;ob=rig.pose.bones[label];ob.rotation_mode='XYZ';ob.rotation_euler.x=.34
        move=np.linalg.norm(pose()-rest,axis=1)/span[2];test=anchors(target+'.'+side);protect=anchors(target+'.'+other)
        assert len(test)>=6 and len(protect)>=6,(slug,label)
        metrics=[float(np.median(move[test])),float(np.median(move[protect]))]
        assert metrics[0]>.012 and metrics[1]<.0001,(slug,label,metrics)
        report[label]=metrics;ob.rotation_euler.x=0
(d/'cord-articulation-review.json').write_text(json.dumps(report,indent=2));print(slug,report)
