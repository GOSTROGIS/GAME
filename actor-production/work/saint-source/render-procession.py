"""Blender --background --python render-procession.py -- <output directory>"""
import bpy, json, math, sys
from mathutils import Vector
from pathlib import Path
from math import sin, cos, pi
root = Path(__file__).resolve().parents[2]
arguments = sys.argv[sys.argv.index('--') + 1:]
out = Path(arguments[0])
out.mkdir(parents=True, exist_ok=True)
roster = json.loads((root/'packages/content/src/saint-procession.json').read_text())
colors = {'pearl':(.85,.78,.66), 'bone':(.58,.44,.30), 'gold':(.82,.46,.12), 'shade':(.105,.076,.085), 'opal':(.53,.71,.70)}
def surface(obj, name, mat):
    obj.name=name
    obj.data.materials.append(bpy.data.materials[mat])
    for face in obj.data.polygons: face.use_smooth=True
    return obj
def oval(pos,scale,mat='pearl',name='Pearl plate'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,location=pos)
    obj=surface(bpy.context.object,name,mat); obj.scale=scale
    return obj
def spike(a,b,r,mat='gold',tip=0):
    delta=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=r,radius2=tip,depth=delta.length,location=(Vector(a)+Vector(b))/2)
    obj=surface(bpy.context.object,'Tapered '+mat,mat)
    obj.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    return obj
def ring(pos,r,t=.028,mat='gold',tilt=0):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=pos,major_radius=r,minor_radius=t,rotation=(pi/2,tilt,0))
    return surface(bpy.context.object,'Reliquary ring',mat)
def feather(a,b,w,mat):
    d=Vector(b)-Vector(a)
    obj=oval((Vector(a)+Vector(b))/2,(w,w*.38,d.length*.52),mat,'Carved pinion')
    obj.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    spike(a,b,w*.12,'gold')
def saint(i,r):
    h=2.1+.09*(i%4)
    for k in range(16):
        ang=k*2*pi/16
        spike((.58*cos(ang),.37*sin(ang),.12),(.23*cos(ang),.17*sin(ang),1.63),.16,'bone' if k%3==0 else 'pearl',.09)
    oval((0,0,1.62),(.34,.22,.44),'shade')
    for side in [-1,1]:
        oval((side*.25,0,1.86),(.21,.22,.17),'gold')
        spike((side*.32,0,1.82),(side*.51,-.18,1.32),.13,'pearl',.08)
        spike((side*.51,-.18,1.32),(side*.40,-.40,1.56),.09,'bone',.055)
        for j in range(7+i%4):
            y=.18+.04*j
            feather((side*.20,y,1.47+j*.045),(side*(.64+.09*j+.09*(i%4)),y+.15,1.15+.16*j+.09*(i%3)),.10+.014*(i%4),'pearl' if j%3 else 'opal')
        spike((side*.11,-.10,h+.12),(side*(.23+.07*(i%3)),.03,h+.39),.082,'gold')
    oval((0,-.09,h),(.21,.174,.29),'pearl')
    oval((0,-.252,h+.008),(.137,.027,.085),'shade')
    for side in [-1,1]:oval((side*.066,-.280,h+.018),(.045,.013,.013),'gold')
    for k in range(9):
        z0=.53+.118*k
        oval((.045*sin(k*.8),-.315,z0),(.043,.04,.047),'gold','Vestment clasp')
    for side in [-1,1]:
        feather((side*.044,-.26,h+.07),(side*.193,-.12,h+.20),.045,'gold')
        feather((side*.22,-.20,1.91),(side*.055,-.31,1.5),.088,'pearl')
    for j in range(2+i%3): ring((0,.15,h+.05),.30+j*.085,.017)
    # Each office has a distinct silhouetted implement, held before the robes.
    x,y,z=.44,-.46,1.66
    spike((x,y,.10),(x,y,2.13),.025,'gold',.022)
    emblem=r['emblem']
    if emblem in ('wheel','dial','lens','scales','keys','bell','spindle'):
        n={'keys':3,'scales':2}.get(emblem,1)
        for j in range(n):
            ax=x+(j-(n-1)/2)*.24;ring((ax,y,2.08),.24/n+.065)
            if emblem in ('wheel','dial'):
                for k in range(8):spike((ax,y,2.08),(ax+.28*cos(k*pi/4),y,2.08+.28*sin(k*pi/4)),.014)
            elif emblem=='lens':oval((ax,y,2.08),(.20,.035,.20),'opal')
            elif emblem=='bell':spike((ax,y,1.89),(ax,y,2.18),.16,'gold',.05)
            elif emblem=='spindle':oval((ax,y,2.02),(.11,.07,.27),'bone')
            elif emblem=='keys':spike((ax,y,2),(ax,y,1.8-j*.06),.034)
    elif emblem in ('crook','ladle','oar','quill'):
        if emblem=='crook':ring((x+.10,y,2.19),.12)
        else:feather((x,y,1.84),(x+.14,y,2.44),{'quill':.09,'oar':.16,'ladle':.22}[emblem],'opal')
    else:
        n={'fan':9,'candles':5,'veil':11,'thorn':7,'vane':4,'shears':2}.get(emblem,5)
        for j in range(n):
            u=(j+.5)/n-.5
            feather((x,y,1.94),(x+u*.76,y,2.24+.24*cos(u*pi)),.052 if emblem!='veil' else .07,'gold' if j%2 else 'pearl')
def beast(i,r):
    f=r['form']
    aquatic=f in ('ray','adder','lamprey','nautilus')
    bird=f in ('heron','crane','moth','bat')
    bug=f in ('beetle','centipede','spider','scorpion')
    z=.38 if aquatic or bug else .82
    length=1.05 if f in ('courser','hound','fox','centipede') else .8
    width=.75 if f in ('ray','tortoise','bison') else .39
    if f in ('adder','lamprey','centipede'):
        for j in range(13):
            oval((.31*sin(j*.51),-.9+j*.17,z+.08*cos(j*.51)),(width*.58,.19,.16+.045*sin(j*pi/12)),'pearl' if j%2 else 'gold')
    else:oval((0,0,z),(width,length,.32 if f!='bison' else .60),'bone')
    neck=.78 if f in ('heron','crane','stag','courser') else .10
    spike((0,-length*.55,z),(0,-length,z+.22+neck),.15,'pearl',.12)
    head=z+.24+neck
    oval((0,-length,head),(.24,.28,.23),'pearl')
    ring((0,-length+.15,head+.14),.31,.022)
    # Eyelids, a divided muzzle and inset gold sutures keep the pearl faces legible.
    if f in ('stag','ram','bison','courser','fox','hare','hound'):
        oval((0,-length-.19,head-.055),(.175,.24,.13),'bone','Split muzzle')
        oval((0,-length-.37,head-.04),(.102,.095,.07),'shade','Nose')
    for j in range(7):
        yy=-length*.62+j*length*.182
        arch=sin((j+1)*pi/8)
        for sign in [-1,1]:
            feather((sign*width*.29,yy,z+.285),(sign*width*(.84+.16*arch),yy+.13,z+.07),.055,'pearl')
            spike((sign*width*.81,yy+.09,z+.15),(sign*width,yy+.13,z+.03),.018)
    for s in [-1,1]:
        spike((s*.09,-length-.222,head+.109),(s*.214,-length-.125,head+.086),.042,'gold',.017)
        oval((s*.168,-length-.202,head+.04),(.045,.035,.048),'shade')
        if not aquatic:
            legs=5 if f=='centipede' else 4 if bug else 1 if bird else 2
            for j in range(legs):
                yy=(j-(legs-1)/2)*min(.87,1.4/max(1,legs-1));knee=(s*(width+(.38 if bug else .075)),yy+.09,z*.56)
                foot=(s*(width+(.58 if bug else .01)),yy-.14,.034)
                spike((s*width*.62,yy,z),knee,.08 if bug or bird else .114,'gold',.062)
                spike(knee,foot,.068,'bone',.033)
                oval(knee,(.078,.077,.082),'pearl','Knee plate')
                oval((foot[0],foot[1]-.035,.049),(.072,.115,.051),'shade','Split foot')
        if f in ('moth','bat','ray','heron','crane'):
            for j in range(8):
                reach=1.45 if f in ('moth','bat','ray') else .69
                feather((s*.18,.05,z+.12),(s*(.38+reach*sin((j+1)*pi/11)),j*.14-.48,z+.40+.34*cos(j*.36)),.16,'opal' if j%3==0 else 'pearl')
        if f in ('stag','ram','bison','courser','fox','hare','hound'):
            high={'hare':.64,'stag':.76,'bison':.17,'ram':.10}.get(f,.34)
            feather((s*.14,-length,head+.13),(s*.38,-length+.10,head+.18+high),.11,'gold' if f in ('stag','ram','bison') else 'bone')
            if f=='stag':
                for j in range(3):spike((s*(.20+j*.04),-length,head+.3+j*.12),(s*(.46+j*.06),-length,head+.44+j*.13),.043)
            if f=='ram':ring((s*.28,-length+.05,head+.05),.18,.065)
        if f in ('scorpion','spider','beetle'):
            spike((s*.13,-length,head),(s*.38,-length-.42,head+.07),.09,'gold')
    if f=='bat':
        for side in [-1,1]:
            # Four thin wing fingers carry a folded, scalloped membrane.
            wrist=(side*.91,-.44,z+.89)
            tips=[(side*1.88,-.06,z+.30),(side*1.51,.47,z+.15),(side*1.05,.64,z+.04),(side*.49,.62,z+.12)]
            for a,b in zip(tips,tips[1:]):
                notch=((a[0]+b[0])*.50,(a[1]+b[1])*.48,(a[2]+b[2])*.5+.15)
                mesh=bpy.data.meshes.new('Wing membrane');mesh.from_pydata([wrist,a,notch,b],[],[(0,1,2),(0,2,3)])
                panel=bpy.data.objects.new('Scalloped membrane',mesh);bpy.context.collection.objects.link(panel);surface(panel,'Scalloped membrane','shade')
            for tip in tips:spike(wrist,tip,.031,'gold')
            feather((side*.14,-length,head+.12),(side*.29,-length-.04,head+.57),.10,'shade')
        ring((0,-length*.68,z-.04),.18,.029)
        oval((0,-length*.68,z-.27),(.15,.13,.19),'gold','Smoke chamber')
    if f=='moth':
        for side in [-1,1]:
            feather((side*.11,-length,head+.11),(side*.49,-length,head+.72),.065,'gold')
            for j in range(5):
                spike((side*(.16+j*.054),-length,head+.24+j*.077),(side*(.28+j*.074),-length,head+.30+j*.087),.021)
            for j in range(3):
                x=side*(.66+j*.24)
                oval((x,.06+j*.03,z+.66),(.125,.14,.025),'shade','Eyespot')
                oval((x,.06+j*.03,z+.683),(.074,.095,.016),'gold','Eyespot iris')
    if f=='crane':
        for j in range(7):feather(((j-3)*.054,.48,z+.13),((j-3)*.13,1.36+.32*cos(j),z+.59),.087,'gold')
        oval((0,-length+.05,head+.17),(.12,.15,.085),'shade','Crown')
    if f=='heron':
        for side in [-1,1]:
            feather((side*.08,-length+.07,head+.11),(side*.13,-length+.65,head+.32),.05,'opal')
    if f=='adder':
        for side in [-1,1]:feather((side*.11,-length+.08,head+.03),(side*.54,-length+.22,head+.34),.18,'opal')
    if f=='lamprey':
        for j in range(8):
            angle=j*pi/4
            spike((.16*cos(angle),-length-.255,head+.16*sin(angle)),(.08*cos(angle),-length-.33,head+.08*sin(angle)),.027)
        ring((0,-length-.251,head),.145,.031,'shade')
    if f=='spider':
        for j in range(4):oval(((j-1.5)*.088,-length-.24,head+.09),(.029,.031,.04),'gold','Median eye')
    if f=='tortoise':
        for j in range(3):
            for side in [-1,1]:oval((side*.24,j*.30-.22,z+.56),(.17,.16,.05),'gold','Offering dish')
    if f=='bison':
        oval((0,-.38,z+.42),(.57,.56,.54),'pearl','Petition shrine')
        for j in range(6):feather(((j-2.5)*.11,-.58,z+.62),((j-2.5)*.15,-.71,z+.15),.046,'gold')
    if f in ('heron','crane'):spike((0,-length-.16,head),(0,-length-.83,head-.05),.102)
    if f in ('beetle','tortoise','nautilus'):
        oval((0,.15,z+.24),(width*1.18,.67,.45 if f!='nautilus' else .7),'pearl')
        for j in range(4):ring((0,.15-j*.06,z+.38),.18+.062*j,.023)
    if f in ('fox','scorpion','hound','courser','ray','lamprey'):
        for j in range(3 if f=='fox' else 1):
            end=((j-1)*.39 if f=='fox' else .16,length+.57,z+(.91 if f=='scorpion' else .46))
            feather((0,length*.70,z),end,.14 if f=='fox' else .083,'gold')
            if f=='scorpion':spike(end,(.14,length+.16,z+1.03),.09)
    for j in range(3+i%4):
        yy=-.52+.14*j
        spike((0,yy,z+.23),(0,yy+.12,z+.45+.12*sin(j)),.102,'gold')
def make(i,r,is_saint):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name,rgb in colors.items():
        m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*rgb,1)
        bs.inputs['Metallic'].default_value=.74 if name=='gold' else .18
        bs.inputs['Roughness'].default_value=.30 if name in ('gold','pearl') else .58
        if name=='pearl':bs.inputs['Coat Weight'].default_value=.44
    (saint if is_saint else beast)(i,r)
    objs=list(bpy.context.scene.objects)
    bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
    actor=bpy.context.object;actor.name=r['name'];bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.export_scene.gltf(filepath=str(out/(r['id']+'.glb')),use_selection=True,export_format='GLB')
    pts=[actor.matrix_world@Vector(c) for c in actor.bound_box]
    mid=sum(pts,Vector())/8
    sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.studio_light='paint.sl'
    sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='WORLD'
    sc.display.shading.background_type='WORLD';sc.world=bpy.data.worlds.new('Twilight');sc.world.color=(.038,.044,.046)
    sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100
    bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
    for view,vec in [('portrait',(.10,-5,1.15)),('study',(3.4,-4,1.7)),('side',(5,0,1.3)),('rear',(1,5,1.5)),('combat',(-3,-4,1.0))]:
        cam.location=mid+Vector(vec);cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
        inv=cam.rotation_euler.to_matrix().inverted();projected=[inv@(p-mid) for p in pts]
        cam.data.ortho_scale=max(max(p[k] for p in projected)-min(p[k] for p in projected) for k in (0,1))*1.12
        sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=92
        sc.render.filepath=str(out/(r['id']+'-'+view+'.webp'));bpy.ops.render.render(write_still=True)
for group in ['saints','beasts']:
    for i,r in enumerate(roster[group]):
        if len(arguments)==1 or r['form' if group=='beasts' else 'emblem'] in arguments[1:]:make(i,r,group=='saints')
