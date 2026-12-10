"""Build the Dust Novice from its canonical braided limbs, stone rings and empty hood."""
import bpy
import sys
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path

work=Path(__file__).resolve().parent
monk='--monk' in sys.argv
subject='hush_monk' if monk else 'dust_novice'
dest=work/'actor-drafts/bestiary'/subject/(subject.replace('_','-')+'-authored.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name,color,metal=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.78
    bs.inputs['Metallic'].default_value=metal
    return m
hemp=[material('Waxed braid '+str(i),c) for i,c in enumerate([(.115,.077,.038),(.16,.115,.059),(.09,.062,.035)])]
stone=material('Dust limestone',(.31,.285,.24))
cloth=material('Ash linen',(.095,.088,.075))
thread=material('Worn hem',(.23,.18,.111))
shadow=material('Interior of cowl',(.023,.021,.019))
rig=bpy.data.objects.new('Hush Monk' if monk else 'Dust Novice',bpy.data.armatures.new('Floating joints'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
parts={}
def bone(name,a,b,parent=None):
    v=rig.data.edit_bones.new(name)
    v.head=a; v.tail=b
    if parent:v.parent=rig.data.edit_bones[parent]
    parts[name]=(Vector(a),Vector(b))
bone('root',(0,0,.88),(0,0,1.15))
bone('mantle',(0,0,1.15),(.03,0,1.53),'root')
bone('hood',(.03,0,1.53),(.055,.02,1.83),'mantle')
for side,shoulder,elbow,wrist,palm,hip,knee,ankle,toe in [
    ('L',(.24,0,1.49),(.44,-.04,1.32),(.61,-.16,1.44),(.69,-.19,1.47),(.15,.02,.88),(.32,-.09,.51),(.38,-.20,.13),(.40,-.32,.08)),
    ('R',(-.21,.015,1.49),(-.38,.06,1.28),(-.35,-.07,1.08),(-.34,-.12,1.0),(-.15,0,.88),(-.31,.18,.60),(-.46,.26,.34),(-.50,.13,.29))]:
    if monk:
        s=1 if side=='L' else -1
        shoulder,elbow,wrist,palm=(s*.19,0,1.49),(s*.37,-.025,1.22),(s*.105,-.115,1.25),(s*.076,-.13,1.34)
        hip,knee,ankle,toe=(s*.27,.015,.91),(s*.26,0,.54),(s*.235,.018,.13),(s*.255,-.12,.065)
    for label,a,b,parent in [('arm',shoulder,elbow,'mantle'),('forearm',elbow,wrist,'arm.'+side),('hand',wrist,palm,'forearm.'+side),('thigh',hip,knee,'root'),('shin',knee,ankle,'thigh.'+side),('foot',ankle,toe,'shin.'+side)]:
        bone(label+'.'+side,a,b,parent)
bpy.ops.object.mode_set(mode='OBJECT')
geometry={}
def add(name,verts,faces,mat,owner):
    key=(owner,mat.name)
    v,f=geometry.setdefault(key,([],[]))
    offset=len(v); v.extend(verts)
    f.extend([tuple(offset+j for j in face) for face in faces])
def frame(axis):
    tangent=Vector(axis).normalized()
    u=tangent.cross(Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((1,0,0))).normalized()
    return u,tangent.cross(u).normalized()
def tube(points,radius,mat,owner,sides=7):
    points=list(map(Vector,points))
    vs=[];fs=[]
    for i,p in enumerate(points):
        tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if i==0:u,v=frame(tangent)
        else:u=(u-tangent*u.dot(tangent)).normalized();v=tangent.cross(u)
        r=radius if isinstance(radius,(float,int)) else radius[i]
        for j in range(sides):
            ang=j*2*pi/sides
            vs.append(p+r*(cos(ang)*u+sin(ang)*v))
            if i:
                k=i*sides+j;l=i*sides+(j+1)%sides
                fs.append((k-sides,l-sides,l,k))
    fs.extend([tuple(reversed(range(sides))),tuple(range(len(vs)-sides,len(vs)))])
    add('tube',vs,fs,mat,owner)
def braid(path,r,owner,turns):
    path=list(map(Vector,path))
    for strand in range(3):
        arr=[]
        for i,p in enumerate(path):
            t=i/(len(path)-1)
            d=path[min(i+1,len(path)-1)]-path[max(i-1,0)]
            u,v=frame(d);ang=2*pi*(t*turns+strand/3)
            arr.append(p+r*.50*(cos(ang)*u+sin(ang)*v))
        tube(arr,.54*r,hemp[strand],owner)
def ring(p,axis,r,owner):
    u,v=frame(axis)
    tube([p+r*(u*cos(j*2*pi/32)+v*sin(j*2*pi/32)) for j in range(33)],r*.22,stone,owner,8)
for side in ['L','R']:
    for label,r in [('arm',.035),('forearm',.028),('thigh',.043),('shin',.033)]:
        name=label+'.'+side
        a,b=parts[name];axis=(b-a).normalized()
        if not monk:ring(a,axis,r*1.38,name)
        braid([a.lerp(b,i/55 if monk else .08+.82*i/55) for i in range(56)],r,name,4 if label in ['thigh','shin'] else 3)
    for label in ['hand','foot']:
        name=label+'.'+side;a,b=parts[name];d=(b-a).normalized();u,v=frame(d)
        if not monk:ring(a,d,.036,name)
        tube([a,a.lerp(b,.34),b],[.018,.037,.029],stone,name,12)
        for i in range(5):
            w=(i-2)*.012
            start=b+u*w+(d*-.035 if i==0 else Vector((0,0,0)))
            length=([.046,.07,.075,.065,.05] if label=='hand' else [.038,.036,.032,.027,.023])[i]
            tube([start,start+d*length*.47+u*w*.3,start+d*length+u*w*.5+v*.012],[.009,.008,.0045],stone,name,8)
    # Narrow strips of linen hang from the upper leg, leaving the core visibly empty.
    owner='thigh.'+side;a,b=parts[owner]
    vs=[];fs=[]
    for i in range(17):
        t=i/16
        for j in range(7):
            s=j/6-.5
            p=a.lerp(b,.02+(1.63 if monk else .86)*t)+Vector((s*.105,-.049+.009*cos(s*15+t),-.035*t**5*(1+sin(j*9))))
            vs.append(p)
            if i and j:
                k=i*7+j;fs.append((k-8,k-7,k,k-1))
    add('Linen',vs,fs,cloth,owner)
    for j in [0,6]:
        tube([vs[i*7+j] for i in range(17)],.0016,thread,owner,5)
    # Long slack braids suspend the legs on either side of the empty torso.
    top=parts['arm.'+side][0]
    sign=1 if side=='L' else -1
    path=[top.lerp(a,i/60)+Vector((sign*.075*sin(pi*i/60),.025*sin(pi*i/60),0)) for i in range(61)]
    braid(path,.026,'flank.'+side,5)
if monk:
    # The reference's three crescent pieces float under the silent throat.
    for k in range(3):
        p=Vector((.018,-.08,1.385-k*.079))
        tube([p+Vector(((i/20-.5)*.092,0,.030*((i-10)/10)**2)) for i in range(21)],
             [.004+.009*sin(pi*i/20) for i in range(21)],stone,'mantle')
    a=parts['foot.R'][0];b=parts['foot.L'][0]
    braid([a.lerp(b,i/52)+Vector((0,.018,-.068*sin(pi*i/52))) for i in range(53)],.026,'ankle cord',5)
# A shaped cloth shell around a dark open rim, with braided edging.
def rim(t):
    return Vector((.04+.19*cos(t)*(.84-.12*sin(t)), -.055+.016*cos(t),1.49+.37*sin(t)))
vs=[];fs=[]
for i in range(17):
    depth=i/16
    for j in range(56):
        t=pi*j/55;p=rim(t);scale=1-.62*depth**2
        vs.append((.04+(p.x-.04)*scale,p.y+.21*sin(depth*pi/2),1.48+(p.z-1.48)*scale-.024*depth))
        if i and j:
            k=i*56+j;fs.append((k-57,k-56,k,k-1))
add('Hood',vs,fs,shadow,'hood')
path=[rim(pi*j/110) for j in range(111)]
braid(path,.016,'hood',16)
for side in ['L','R']:
    a=parts['arm.'+side][0]
    b=rim(0 if side=='L' else pi)
    braid([b.lerp(a,i/24) for i in range(25)],.024,'mantle',1.7)
# Each piece is rigidly skinned to its articulated joint; gaps remain open in every pose.
for (owner,matname),(verts,faces) in geometry.items():
    mesh=bpy.data.meshes.new(owner+' '+matname)
    mesh.from_pydata(verts,[],faces)
    ob=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(bpy.data.materials[matname])
    for f in mesh.polygons:f.use_smooth=True
    ob.parent=rig
    if owner.startswith('flank.') or owner=='ankle cord':
        if owner=='ankle cord':
            a,b=parts['foot.R'][0],parts['foot.L'][0]
            ends=('foot.R','foot.L')
        else:
            side=owner[-1]
            a,b=parts['arm.'+side][0],parts['thigh.'+side][0]
            ends=('mantle','root')
        axis=b-a
        groups=[ob.vertex_groups.new(name=n) for n in ends]
        for i,point in enumerate(verts):
            t=max(0,min(1,((Vector(point)-a).dot(axis)/axis.length_squared-.06)/.88))
            blend=t*t*(3-2*t)
            if blend<1:groups[0].add([i],1-blend,'REPLACE')
            if blend>0:groups[1].add([i],blend,'REPLACE')
    else:
        vg=ob.vertex_groups.new(name=owner);vg.add(list(range(len(verts))),1,'REPLACE')
    ob.modifiers.new('Joints','ARMATURE').object=rig
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
