"""Build a hollow, lidded Urn Whisper with orbiting notes and an articulated singing mouth."""
from pathlib import Path
import bpy,numpy as np,math,json
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/urn_whisper'
source=w/'GAME'/next(r['concept'] for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/urn_whisper')
bpy.ops.wm.read_factory_settings(use_empty=True)
image=bpy.data.images.load(str(source));image.pack()
material=bpy.data.materials.new('Burial ceramic, bronze and violet glass');material.use_nodes=True
bs=material.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.29;bs.inputs['Roughness'].default_value=.43
tex=material.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image
material.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
rig=bpy.data.objects.new('Urn Whisper',bpy.data.armatures.new('Vessel and circling voice'));bpy.context.collection.objects.link(rig)
def xyz(x,y,z=0):return ((x-160)/280,-z/280,(290-y)/280)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,parent=None):
    ob=rig.data.edit_bones.new(n);ob.head=xyz(*a);ob.tail=xyz(*b)
    if parent:ob.parent=rig.data.edit_bones[parent]
bone('vessel',(170,300),(170,160));bone('lid',(170,143),(170,94),'vessel')
bone('orbit',(170,220),(170,180),'vessel')
notes=[
 ('note.high',[(110,46),(94,44),(77,51),(66,63),(62,81),(64,101),(74,122),(92,139)],[.5,2.5,5,7,6,5,3,.4],-15),
 ('note.middle',[(51,163),(38,176),(28,193),(25,208),(31,227),(45,246),(62,256),(80,260)],[.5,3,6,7,6,5,3,.4],12),
 ('note.low',[(76,307),(63,324),(56,340),(55,355),(61,371),(75,389),(95,402),(116,405)],[.4,2.5,4.5,6.2,6,4.5,2.5,.35],8),
 ('note.return',[(213,442),(229,450),(249,451),(264,445),(279,435),(291,420),(298,403),(299,389)],[.4,2,4.6,6,5,3.7,1.6,.35],-8)]
for n,coords,r,depth in notes:
    x,y=coords[len(coords)//2];bone(n,(x,y,depth),(x+12,y+15,depth),'orbit')
bone('voice',(169,371,21),(169,342,21),'orbit');bone('jaw',(139,373,21),(169,395,21),'voice')
bpy.ops.object.mode_set(mode='OBJECT')
def create(name,verts,faces,uv,group):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    layer=me.uv_layers.new(name='Concept projection')
    for loop in me.loops:layer.data[loop.index].uv=(uv[loop.vertex_index][0]/333,1-uv[loop.vertex_index][1]/500)
    for poly in me.polygons:poly.use_smooth=True
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(material)
    ob.vertex_groups.new(name=group).add(list(range(len(verts))),1,'REPLACE')
    ob.parent=rig;ob.modifiers.new('Rigid attachment','ARMATURE').object=rig
def lathe(name,profile,group):
    verts=[];faces=[];uv=[];N=96
    for i,(y,r) in enumerate(profile):
        for j in range(N):
            theta=2*math.pi*j/N;dx=r*math.cos(theta);depth=r*.85*math.sin(theta)
            irregular=1+.007*math.sin(7*theta+.07*y)+.004*math.sin(13*theta-.12*y)
            verts.append(xyz(169.5+dx*irregular,y,depth*irregular))
            # Front uses the concept full-width. Back draws ceramic and veins from the flanks.
            sx=169.5+dx*.965 if depth>=0 else 169.5+r*(.56+.35*math.cos(theta))
            uv.append((sx,y))
            if i:faces.append(((i-1)*N+j,(i-1)*N+(j+1)%N,i*N+(j+1)%N,i*N+j))
    faces.extend([tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))])
    create(name,verts,faces,uv,group)
lathe('Cracked burial vessel',[(306,20),(304,34),(299,41),(295,42),(291,40),(287,34),(280,36),(264,45),(246,55),(227,61),(204,64),(186,62),(171,56),(158,46),(150,38),(143,38),(141,40),(139,39),(139,33),(148,32),(166,36)],'vessel')
lathe('Bronze urn lid',[(144,35),(142,41),(140,44),(137,45),(134,43),(132,39),(128,38),(119,32),(113,24),(109,15),(107,7),(103,8),(101,12),(97,12),(93,8),(91,3)],'lid')
def sweep(name,coords,radii,depth,group,flatten):
    verts=[];faces=[];uv=[];N=12
    # Interpolate each interval with a cubic tangent to preserve the crescent silhouette.
    path=np.array(coords,dtype=float)
    samples=(len(path)-1)*6
    for k in range(samples+1):
        i=min(k//6,len(path)-2);t=k/6-i;a,b=path[i:i+2]
        m0=(b-path[max(0,i-1)])*.5;m1=(path[min(len(path)-1,i+2)]-a)*.5
        center=(2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b+(t**3-t*t)*m1
        tangent=(6*t*t-6*t)*a+(3*t*t-4*t+1)*m0+(-6*t*t+6*t)*b+(3*t*t-2*t)*m1
        norm=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
        radius=(1-t)*radii[i]+t*radii[i+1]
        for j in range(N):
            angle=2*math.pi*j/N
            uneven=1+.085*math.sin(k*.9+j*1.7)
            xy=center+norm*math.cos(angle)*radius*uneven
            verts.append(xyz(*xy,depth+5*math.sin(math.pi*k/samples)+flatten*radius*math.sin(angle)))
            uv.append(tuple(center+norm*math.cos(angle)*radius*.74))
            if k:faces.append(((k-1)*N+j,(k-1)*N+(j+1)%N,k*N+(j+1)%N,k*N+j))
    create(name,verts,faces,uv,group)
for n,coords,r,depth in notes:sweep(n,coords,r,depth,n,.55)
sweep('Upper singing lip',[(139,373),(148,360),(161,351),(170,354),(179,350),(191,356),(203,369)],[1.5,3.8,4.4,3.8,4.6,4.4,1.4],21,'voice',.94)
sweep('Lower singing lip',[(139,373),(149,383),(159,390),(172,394),(187,389),(196,380),(203,369)],[1.4,4.6,5.5,5.9,5.1,3.5,1.2],21,'jaw',1)
dest=d/'urn-whisper-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def points(ob):
    bpy.context.view_layer.update();obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(obj.matrix_world@v.co) for v in obj.data.vertices])
subjects={o.name:o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups}
rest={n:points(o) for n,o in subjects.items()}
report={}
for n,part in [('lid','Bronze urn lid'),('jaw','Lower singing lip')]+[(n,n) for n,*_ in notes]:
    b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.38
    if n=='lid':b.location.y=.045
    travel={k:float(np.max(np.linalg.norm(points(o)-rest[k],axis=1))) for k,o in subjects.items()}
    assert travel[part]>.015 and max(v for k,v in travel.items() if k!=part)<1e-4,(n,travel)
    report[n]=travel;b.rotation_euler.x=0;b.location.y=0
(d/'voice-pose-review.json').write_text(json.dumps(report,indent=2))
print('Six isolated lid, jaw and orbiting note tests passed')

