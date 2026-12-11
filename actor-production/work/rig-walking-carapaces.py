"""Fit moving legs to individually traced limb landmarks on the original painted mesh."""
from pathlib import Path
import sys,json,tempfile,subprocess
import numpy as np
import bpy
from mathutils import Vector
w=Path(__file__).resolve().parent
slug=sys.argv[sys.argv.index('--')+1];d=w/'actor-drafts/bestiary'/slug
# Front-view pixel coordinates from the actor's own 480px orthographic render.
# Each chain contains its hip, knee, ankle, and toe.
specs={
'borrowed_spine':((30,103,449,377),[
 ('vertebrae.upper',[(85,287),(114,249),(163,228),(208,215),(255,196),(260,166),(240,144),(199,128),(160,124),(122,125),(80,135),(38,155)]),
 ('vertebrae.lower',[(85,287),(90,321),(122,345),(158,355),(199,358),(239,358),(278,350),(316,340),(357,322),(397,298),(426,277),(446,258)])],27),
'sleeve_crawler':((30,89,449,390),[
 ('sleeve.west',[(258,241),(202,219),(174,284),(126,258),(85,325),(43,357)]),
 ('sleeve.east',[(294,247),(315,281),(346,240),(432,274),(362,326),(436,373)]),
 ('breath',[(262,226),(246,177),(195,153),(144,116),(68,92)])],21),
'tally_corpse':((116,30,363,449),[
 ('arm.left',[(172,119),(151,192),(131,243),(135,295)]),
 ('arm.right',[(258,112),(348,114),(345,215),(334,339)]),
 ('leg.near',[(230,237),(211,310),(203,402),(176,431)]),
 ('leg.far',[(191,241),(214,316),(258,391),(259,440)]),
 ('neck',[(206,142),(206,103),(205,76),(204,34)])],13),
'dusk_toll_collector':((114,30,365,449),[
 ('arm.left',[(182,126),(141,178),(133,236),(122,297)]),
 ('arm.right',[(269,126),(301,192),(327,235),(340,281)]),
 ('leg.left',[(207,230),(190,306),(168,402),(161,437)]),
 ('leg.right',[(252,232),(252,307),(251,409),(285,443)]),
 ('neck',[(224,122),(222,98),(225,78),(229,38)]),
 ('bell',[(340,265),(341,296),(341,329),(342,362)])],13),
'signal_mate':((89,30,391,449),[
 ('leg.left',[(216,228),(204,287),(185,365),(174,407)]),
 ('leg.right',[(250,232),(257,293),(256,361),(273,406)]),
 ('arm.left',[(199,132),(174,199),(166,237),(169,264)]),
 ('arm.right',[(271,137),(279,205),(296,241),(294,269)]),
 ('flag.upper.left',[(203,111),(185,104),(164,92),(124,72)]),
 ('flag.upper.right',[(273,120),(291,107),(315,104),(370,90)]),
 ('flag.lower.left',[(211,290),(183,289),(155,293),(99,302)]),
 ('flag.lower.right',[(256,314),(284,310),(319,305),(381,293)]),
 ('neck',[(239,120),(241,102),(243,77),(245,36)])],15),
'sapmirror_lynx':((30,113,449,367),[
 ('fore.far',[(123,238),(102,263),(60,279),(32,315)]),
 ('fore.near',[(154,245),(148,273),(100,295),(58,334)]),
 ('hind.far',[(322,244),(360,279),(393,281),(438,339)]),
 ('hind.near',[(314,251),(344,296),(386,315),(421,364)]),
 ('neck',[(151,219),(120,209),(91,209),(58,245)]),
 ('tail',[(320,237),(351,218),(395,216),(445,235)])],15),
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
 ('mid.left',[(128,270),(77,237),(48,262),(36,329)]),
 ('front.left',[(139,283),(106,308),(80,355),(82,404)]),
 ('fang.left',[(232,286),(211,329),(180,383),(150,417)]),
 ('fang.right',[(280,295),(301,328),(315,363),(321,407)]),
 ('front.right',[(346,250),(369,283),(386,324),(391,365)]),
 ('rear.right',[(391,218),(415,232),(435,268),(447,317)])],14)
}
bounds,chains,radius=specs[slug]
src=d/('lynx-rebuilt-painted.glb' if slug=='sapmirror_lynx' else 'recovered-paint.glb' if slug in ('signal_mate','tally_corpse','dusk_toll_collector','sleeve_crawler') else 'textured.glb')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(src))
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
core_name='trunk' if slug in ('sapmirror_lynx','signal_mate','tally_corpse','dusk_toll_collector') else 'shell'
if slug=='sleeve_crawler':core_name='copper.cuff'
if slug=='borrowed_spine':core_name='central.vertebra'
core=locate((85,287)) if slug=='borrowed_spine' else locate((276,244)) if slug=='sleeve_crawler' else p.mean(0);bone(core_name,core,core+[0,0,.12*span[0]])
parts=[];tips={};paths=[];joints={}
for name,coords in chains:
    path=np.array([locate(uv) for uv in coords]);paths.append(path)
    suffixes={'neck':['base','atlas','muzzle'],'tail':['base','mid','tip']}.get(name,['hip','knee','toe'])
    if name.startswith('vertebrae.'):suffixes=[f'{i+1:02d}' for i in range(len(coords)-1)]
    if name.startswith('sleeve.'):suffixes=['root','upper.fold','outer.fold','elbow','hem']
    if name=='breath':suffixes=['source','rise','curl','wisp']
    if name.startswith('flag.'):suffixes=['pivot','spar','panel']
    if name.startswith('arm.'):suffixes=['shoulder','elbow','hand']
    if name=='bell':suffixes=['loop','hinge','cup']
    if name=='neck' and slug!='sapmirror_lynx':suffixes=['base','nape','crown']
    names=[name+'.'+s for s in suffixes];joints[name]=names
    for j,(a,b) in enumerate(zip(path,path[1:])):
        parent=names[j-1] if j else ('arm.right.hand' if name=='bell' else core_name)
        bone(names[j],a,b,parent);parts.append(names[j])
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
    transitions=[np.ones(len(p))]+[smooth(.5+(s-c)/(1.25*radius*scale)) for c in cum[1:-1]]+[np.zeros(len(p))]
    chain_weights.append(np.column_stack([a-b for a,b in zip(transitions,transitions[1:])]))
offsets=np.cumsum([0]+[len(joints[n]) for n,_ in chains])
dist=np.column_stack(dist)
rank=np.argsort(dist,axis=1)[:,:2]
groups=[mesh.vertex_groups.new(name=n) for n in [core_name,*parts]]
field=np.zeros((len(p),len(groups)))
for i,(first,second) in enumerate(rank):
    # Blend the final few millimeters at adjoining roots across both limbs.
    share=.5*smooth(1-(dist[i,second]-dist[i,first])/(radius*scale))
    weights={}
    for k,mix in [(first,1-share),(second,share)]:
        limb=float(mix*progress[k][i]*smooth((3-dist[i,k]/(radius*scale))/2))
        for j,val in enumerate(chain_weights[k][i]):
            if val*limb>0:weights[1+offsets[k]+j]=val*limb
    weights[0]=max(0,1-sum(weights.values()))
    kept=sorted(weights.items(),key=lambda it:-it[1])[:4]
    total=sum(val for idx,val in kept)
    for index,val in kept:
        field[i,index]=val/total
if slug=='signal_mate':
    sx,sy=screen.T
    for prefix,sign,edge,lo_y,hi_y in [('flag.upper.left',-1,190,0,134),('flag.upper.right',1,294,0,157),('flag.lower.left',-1,177,267,335),('flag.lower.right',1,289,263,339)]:
        side=smooth((sign*(sx-edge))/15)
        zone=smooth((sy-lo_y)/6)*smooth((hi_y-sy)/6)
        strength=side*zone
        field*=1-strength[:,None];field[:,1+parts.index(prefix+'.panel')]+=strength
with tempfile.TemporaryDirectory(dir=d) as tmp:
    source=Path(tmp)/'input.npz';out=Path(tmp)/'weights.npz'
    mesh.data.calc_loop_triangles()
    np.savez(source,positions=p,weights=field,triangles=np.array([t.vertices[:] for t in mesh.data.loop_triangles]))
    subprocess.run([w/'reconstruction-env/Scripts/python.exe',w/'smooth-actor-skin.py',source,out,'.035'],check=True)
    fix=np.load(out)
    dense=np.zeros_like(field)
    np.put_along_axis(dense,fix['indices'],fix['weights'],axis=1)
    if slug=='signal_mate':
        # Preserve the hands and the hard panel frames after surface smoothing.
        for prefix,tip in [('arm.left',(169,262)),('arm.right',(295,265))]:
            distance=np.linalg.norm(screen-tip,axis=1)
            wt=smooth((18-distance)/10)
            dense*=1-wt[:,None];dense[:,1+parts.index(prefix+'.hand')]+=wt
        for prefix,sign,edge,lo_y,hi_y in [('flag.upper.left',-1,181,0,140),('flag.upper.right',1,304,0,162),('flag.lower.left',-1,174,262,330),('flag.lower.right',1,298,259,345)]:
            wt=smooth(sign*(screen[:,0]-edge)/12)*smooth((screen[:,1]-lo_y)/7)*smooth((hi_y-screen[:,1])/7)
            dense*=1-wt[:,None];dense[:,1+parts.index(prefix+'.panel')]+=wt
    if slug=='dusk_toll_collector':
        sx,sy=screen.T
        palm=smooth((18-np.linalg.norm(screen-[330,250],axis=1))/10)
        dense*=1-palm[:,None];dense[:,1+parts.index('arm.right.hand')]+=palm
        amount=smooth((sx-308)/12)*smooth((sy-286)/18)
        dense*=1-amount[:,None];dense[:,1+parts.index('bell.cup')]+=amount
    if slug=='sleeve_crawler':
        dx=screen[:,0]-274;dy=screen[:,1]-245
        along=(-.55*dx+.835*dy)/37;across=(.835*dx+.55*dy)/15
        cuff=smooth((1.24-np.sqrt(along*along+across*across))/.30)
        dense*=1-cuff[:,None];dense[:,0]+=cuff
    selected=np.argsort(-dense,axis=1)[:,:4];kept=np.take_along_axis(dense,selected,axis=1);kept/=kept.sum(1,keepdims=True)
    for i,(indices,values) in enumerate(zip(selected,kept)):
        for j,val in zip(indices,values):
            if val>1e-7:groups[j].add([i],float(val),'REPLACE')
    fix.close()
if slug=='sleeve_crawler':
    # Fade the exhalation into thin drifting strands while leaving both cloth sleeves opaque.
    rgba=mesh.data.color_attributes.new(name='Breath opacity',type='FLOAT_COLOR',domain='POINT')
    mesh.data.color_attributes.active_color=rgba
    x,y=screen.T
    center=np.interp(x,[68,110,144,170,195,220,246,262],[92,103,116,140,153,161,177,226])
    separation=y-center
    bands=np.exp(-((separation-4*np.sin(x/18))/3.2)**2)+.65*np.exp(-((separation+7-3*np.sin(x/13))/2.4)**2)
    mist=smooth((222-y)/20)*smooth((278-x)/16)
    opacity=1-mist*(1-np.clip(.035+.55*bands,0,.72))
    colors=np.ones((len(p),4),dtype=np.float32);colors[:,3]=opacity
    rgba.data.foreach_set('color',colors.ravel())
    # glTF multiplies COLOR_0 into baseColor, including alpha for a BLEND material.
    for material in mesh.data.materials:
        material.surface_render_method='DITHERED'
        bs=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        paint=material.node_tree.nodes.new('ShaderNodeVertexColor')
        paint.layer_name=rgba.name
        material.node_tree.links.new(paint.outputs['Alpha'],bs.inputs['Alpha'])
mat=mesh.matrix_world.copy();mesh.parent=rig;mesh.matrix_world=mat
mesh.modifiers.new('Segmented legs','ARMATURE').object=rig
dest=d/(slug.replace('_','-')+'-authored.glb')
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False,export_vertex_color='ACTIVE' if slug=='sleeve_crawler' else 'MATERIAL')
if slug=='sleeve_crawler':
    # Blender also writes an opaque default layer. glTF readers use COLOR_0.
    import struct
    data=dest.read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+length])
    for primitive in doc['meshes'][0]['primitives']:
        attrs=primitive['attributes']
        layer=doc['accessors'][attrs['COLOR_1']]
        assert layer['type']=='VEC4' and layer['componentType']==5123
        attrs['COLOR_0']=attrs.pop('COLOR_1')
    header=json.dumps(doc,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    body=data[20+length:]
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(header)+len(body),len(header),0x4e4f534a)+header+body)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get(core_name))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def posed():
    bpy.context.view_layer.update();return points(mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()))
rest=posed();edges=np.array([e.vertices[:] for e in mesh.data.edges])
def edge_len(v):return np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
base=edge_len(rest);valid=base>span[0]*1e-5
def attached(name):
    idx=mesh.vertex_groups[name].index
    return [v.index for v in mesh.data.vertices if any(g.group==idx and g.weight>.80 for g in v.groups)]
anchors={name:attached(joints[name][-1]) for name,_ in chains}
shell=attached(core_name);report={}
for name,_ in chains:
    for label in (joints[name][:-1] if slug in ('sleeve_crawler','borrowed_spine') else joints[name][:2]):
        bone=rig.pose.bones[label];bone.rotation_mode='XYZ';bone.rotation_euler.x=.32
        v=posed();travel=np.linalg.norm(v-rest,axis=1)/span[0]
        measure=lambda ids:float(np.median(travel[ids])) if ids else 0
        record={'tipVertices':len(anchors[name]),'tipTravel':measure(anchors[name]),'shellTravel':measure(shell),'otherTipTravel':max(measure(ids) for n,ids in anchors.items() if n!=name and not (name=='arm.right' and n=='bell')),'stretch99':float(np.quantile(edge_len(v)[valid]/base[valid],.99))}
        assert record['tipVertices']>=6 and record['tipTravel']>.005 and record['otherTipTravel']<.001 and record['shellTravel']<.001 and record['stretch99']<1.65,(label,record)
        if slug=='sleeve_crawler':
            sx=xmin+(rest[:,0]-lo[0])/span[0]*(xmax-xmin)-274
            sy=ymax-(rest[:,2]-lo[2])/span[2]*(ymax-ymin)-245
            inside=((-0.55*sx+.835*sy)/37)**2+((.835*sx+.55*sy)/15)**2<.70
            record['cuffVertices']=int(inside.sum());record['cuffMaxTravel']=float(travel[inside].max())
            assert inside.sum()>30 and record['cuffMaxTravel']<.0002,(label,record)
        report[label]=record;bone.rotation_euler.x=0
(d/'leg-pose-review.json').write_text(json.dumps(report,indent=2))
print(slug,len(report),'isolated leg bends passed')





