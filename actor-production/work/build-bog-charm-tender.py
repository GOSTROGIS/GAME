"""Replace the Bog-Charm Tender's filled silhouette with open wicker and swinging metal talismans."""
from pathlib import Path
import math,bpy,json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/bog_charm_tender'
bpy.ops.wm.read_factory_settings(use_empty=True)
rig=bpy.data.objects.new('Bog-Charm Tender',bpy.data.armatures.new('Wicker frame'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
V=[];F=[];M=[];W=[];bones={}
def xyz(p):return Vector(((p[0]-200)/220,p[2]/220,(575-p[1])/220))
def bone(name,a,b,parent=None):bones[name]=(xyz(a),xyz(b),parent);return name
root=bone('yoke',(190,396,3),(190,370,3))
port=bone('frame.left',(139,392,3),(45,99,8),root);star=bone('frame.right',(236,392,5),(361,190,12),root)
canopy=bone('canopy',(362,191,12),(157,72,-1),star);collar=bone('neck',(155,74,-1),(151,118,-4),canopy)
bridge=bone('crossbar',(47,108,7),(162,179,6),port)
rng=np.random.default_rng(11)
mats=[]
def mat(name,color,rough,metal):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;mats.append(m);return len(mats)-1
wood=mat('Blackened willow',(.074,.052,.027),.76,.12);twine=mat('Wet flax',(.16,.110,.054),.74,.14)
fiber=mat('Sedge highlight',(.24,.172,.084),.72,.13);brass=mat('Tarnished bronze',(.20,.141,.076),.47,.65)
disks=mat('Hammered slate charms',(.043,.056,.061),.49,.61);edge=mat('Worn disc rim',(.14,.137,.103),.49,.64)
def point(p,b):V.append(tuple(p));W.append(b);return len(V)-1
def poly(ids,material):F.append(ids);M.append(material)
def tube(path,rad,b,ma,n=8):
    start=len(V)
    for i,p in enumerate(path):
        t=i/(len(path)-1);v=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        a=v.cross(Vector((0,1,0)))
        if a.length<.05:a=v.cross(Vector((1,0,0)))
        a.normalize();c=v.cross(a);rr=rad(t) if callable(rad) else rad
        for k in range(n):
            angle=k*math.tau/n;point(p+rr/220*(math.cos(angle)*a+math.sin(angle)*c),b)
            if i:
                j=start+(i-1)*n+k;l=start+(i-1)*n+(k+1)%n;poly((j,l,l+n,j+n),ma)
    poly(tuple(reversed(range(start,start+n))),ma);poly(tuple(range(len(V)-n,len(V))),ma)
def path(ps,count):
    pts=[xyz(p) for p in ps];out=[]
    for at in np.linspace(0,len(pts)-1,count):
        k=min(int(at),len(pts)-2);t=at-k
        a=pts[max(0,k-1)];b=pts[k];c=pts[k+1];e=pts[min(k+2,len(pts)-1)]
        out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-e)*t*t+(-a+3*b-3*c+e)*t**3))
    return out
def wicker(ps,b,radius):
    guide=path(ps,20);length=sum((u-v).length for u,v in zip(guide,guide[1:]))*220
    count=int(length*1.4)+8;guide=path(ps,count)
    tube(guide,radius*.68,b,wood)
    for j in range(4):
        route=[]
        for i,p in enumerate(guide):
            t=i/(count-1);v=(guide[min(count-1,i+1)]-guide[max(i-1,0)]).normalized();a=v.cross(Vector((0,1,0))).normalized();c=v.cross(a)
            angle=math.tau*(j/4+t*length/(radius*3.5));route.append(p+radius*.61/220*(math.cos(angle)*a+math.sin(angle)*c))
        tube(route,radius*.34,b,[wood,twine,wood,fiber][j],6)
def hoop(x,y,z,rx,rz,b,r=1.1):
    tube([xyz((x+rx*math.cos(t),y+rz*math.sin(t),z)) for t in np.linspace(0,math.tau,33)],r,b,brass,6)
def disk(x,y,z,rx,ry,rot,b):
    st=len(V);n=30;a=math.radians(rot)
    for depth,scale in [(-2,.08),(-1.7,.91),(-.8,1),(.8,1),(1.6,.91),(2,.08)]:
        for j in range(n):
            angle=j*math.tau/n;xx=math.cos(angle)*rx*scale
            point(xyz((x+xx*math.cos(a),y+math.sin(angle)*ry*scale,z+xx*math.sin(a)+depth)),b)
    for i in range(5):
        for j in range(n):
            s=st+i*n+j;t=st+i*n+(j+1)%n;poly((s,t,t+n,s+n),edge if i in (1,2,3) else disks)
    poly(tuple(reversed(range(st,st+n))),disks);poly(tuple(range(st+5*n,st+6*n)),disks)
    hoop(x,y-ry+1,z,1.9,2.3,b,.60)
def charm(name,a,b,parent,r=7,rz=16,rot=0):
    name=bone(name,a,b,parent);x,y,z=b
    top=(x,y-rz-1,z);tube(path([a,top],5),.8,name,twine,6);hoop(x,top[1]-1.5,z,1.8,2.8,name,.65)
    disk(x,y,z,r,rz,rot,name);return name
wicker([(137,394,3),(121,376,6),(87,259,9),(44,104,8)],port,5.9)
wicker([(234,395,4),(254,376,0),(309,280,5),(362,193,12)],star,6.1)
wicker([(128,390,1),(157,397,3),(195,398,5),(238,394,4),(244,389,3)],root,5.7)
wicker([(362,194,12),(279,155,10),(211,115,4),(156,74,-1)],canopy,3)
wicker([(46,109,8),(80,134,8),(124,156,7),(160,179,6)],bridge,2.4)
hoop(44,92,8,12,13,port,1.8)
# Each set of charms hangs from its own pivot. The central void stays open from every angle.
for i,(ax,ay,x,y) in enumerate([(49,131,50,182),(68,198,67,231),(80,249,80,280),(92,289,92,323),(104,337,104,368)]):
    charm('port.drop.'+str(i),(ax,ay,7),(x,y,6),port,7.2,16,rng.uniform(-20,20))
for i,(ax,ay,x,y) in enumerate([(75,130,75,156),(97,146,97,172),(115,155,116,194),(151,171,149,206)]):
    charm('crossbar.drop.'+str(i),(ax,ay,7),(x,y,5),bridge,7.3,15,rng.uniform(-24,24))
for i,(ax,ay,x,y) in enumerate([(185,94,188,116),(209,108,209,132),(230,121,231,145),(251,132,251,156),(273,144,273,166),(301,160,301,186),(332,177,331,209)]):
    charm('canopy.drop.'+str(i),(ax,ay,6),(x,y,4),canopy,7.5,15.5,rng.uniform(-25,25))
for i,(ax,ay,x,y) in enumerate([(350,214,352,254),(332,245,334,284),(313,280,316,315),(294,311,299,347),(279,338,280,375),(260,375,260,406)]):
    charm('starboard.drop.'+str(i),(ax,ay,7),(x,y,5),star,7.5,16,rng.uniform(-16,16))
# Legs are chains of oval relics with three split-reed toes rather than solid limbs.
for side,sign,hip in [('L',-1,139),('R',1,240)]:
    parent=root
    last=(hip,397,3)
    for i in range(3):
        cy=431+40*i;cx=hip+sign*i*6
        parent=charm(side+'.leg.'+str(i),last,(cx,cy,3-i*2),parent,7.2,17,sign*(9+i*4))
        last=(cx,cy+14,3-i*2)
    foot=bone(side+'.foot',last,(cx+sign*4,567,-6),parent)
    for n in range(3):
        tube(path([last,(cx+sign*2,543,1),(cx+sign*(2+n*3),564+n*1.5,-4*n)],12),lambda t:3.4*(1-.5*t),foot,wood)
    hoop(cx,542,0,5,2.1,foot,1.2)
for i,x in enumerate([162,186,209]):
    charm('hem.'+str(i),(x,399,2),(x+(i-1)*1.5,431,1),root,7.4,16,rng.uniform(-10,10))
# The upper body is a hollow bundle of flattened, weathered willow leaves wrapped over a bowed spine.
for i in range(85):
    phi=i*2.39996;sz=rng.uniform(.7,1.16);dx=math.cos(phi)*23;dz=math.sin(phi)*13
    x0=170+dx*.7;y0=40+rng.uniform(-8,12)
    ps=[(x0,y0,5+dz*.4),(151+dx*.92,58,6+dz*.8),(139+dx,89,4+dz),(136+dx*.68,126,-1+dz*.7),(134+dx*.27,124+46*sz+rng.uniform(-12,18),-4+dz*.4)]
    tube(path(ps,23),lambda t,sz=sz:sz*(.30+1.4*math.sin(t*math.pi)**.7),collar,[wood,twine,wood,fiber][i%4],5)
# Two internal chains fasten the crossbar to the lower frame, with space between each pendant.
for which,ax,ay,seq,parent in [
 ('inner.port',160,177,[(150,207),(137,237),(129,274),(128,313),(136,357)],bridge),
 ('inner.star',219,175,[(231,204),(241,239),(250,276),(249,316),(242,357)],canopy)]:
    last=(ax,ay,3)
    for j,(x,y) in enumerate(seq):
        parent=charm(which+'.'+str(j),last,(x,y,2-j*.7),parent,6.7,15,rng.uniform(-23,24))
        last=(x,y+14,2-j*.7)
    for j in range(17):
        angle=j*2.39;rr=rng.uniform(4,12)
        tube(path([(ax,ay,3),(ax+math.cos(angle)*rr,ay+math.sin(angle)*rr,3+rng.uniform(-3,3))],4),lambda t:1.5*(1-.9*t),bridge if which.endswith('port') else canopy,wood,5)
# Weathered tips break up the uniform straw surface of the hood.
for j in range(55):
    a=rng.uniform(0,6.28);x=147+rng.uniform(-17,16);y=rng.uniform(37,110);z=-6+math.sin(a)*6
    tube(path([(x,y+14,z),(x+1.5,y+5,z-1),(x+rng.uniform(2,13),y-rng.uniform(0,16),z+1)],7),lambda t:1.4*(1-.96*t),collar,wood if j%3 else twine,5)
bpy.ops.object.mode_set(mode='EDIT')
for name,(a,b,parent) in bones.items():
    bone=rig.data.edit_bones.new(name);bone.head=a;bone.tail=b
    if parent:bone.parent=rig.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
data=bpy.data.meshes.new('Wicker and separate pendants');data.from_pydata(V,[],F);data.update()
ob=bpy.data.objects.new('Bog-Charm Tender body',data);bpy.context.collection.objects.link(ob)
for m in mats:data.materials.append(m)
for p,ma in zip(data.polygons,M):p.material_index=ma;p.use_smooth=True
ob.parent=rig
for name in bones:
    ids=[i for i,n in enumerate(W) if n==name]
    if ids:ob.vertex_groups.new(name=name).add(ids,1,'REPLACE')
ob.modifiers.new('Charm articulation','ARMATURE').object=rig
dest=d/'bog-charm-tender-authored.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('frame.left'))
def positions():
    bpy.context.view_layer.update();ob=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
rest=positions();h=np.ptp(rest[:,2]);report={}
for name,target,other in [('frame.left','port.drop.0','starboard.drop.0'),('L.leg.0','L.foot','R.foot'),('R.leg.0','R.foot','L.foot'),('canopy.drop.3','canopy.drop.3','canopy.drop.2'),('neck','neck','frame.right')]:
    b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.48
    travel=np.linalg.norm(positions()-rest,axis=1)/h
    def ids(n):
        idx=m.vertex_groups[n].index;return [v.index for v in m.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
    result=[float(np.median(travel[ids(target)])),float(travel[ids(other)].max())];assert result[0]>.006 and result[1]<.0001,(name,result)
    report[name]=result;b.rotation_euler.x=0
(d/'charm-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
