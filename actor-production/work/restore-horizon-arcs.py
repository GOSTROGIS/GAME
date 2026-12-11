"""Restore the two Horizon family silhouettes and independently poseable arcs."""
import bpy,bmesh,json,sys,math
from pathlib import Path
from mathutils import Vector
import numpy as np
w=Path(__file__).resolve().parent;s=sys.argv[-1];d=w/'actor-drafts/bestiary'/s;widow=s=='meridian_widow'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(d/'textured.glb'))
m=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
p=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);lo=p.min(0);hi=p.max(0);span=hi-lo
# Register the existing core to its individual reference silhouette, independent of absent arcs.
cx=(lo[0]+hi[0])/2 if widow else lo[0]+span[0]*.58
scale=span[2]/(452 if widow else 278)
def at(x,y,z=0):return Vector((cx+(x-240)*scale,lo[1]+span[1]*.52+z*scale,lo[2]+((467 if widow else 411)-y)*scale))
rig=bpy.data.objects.new('Meridian controls',bpy.data.armatures.new('Body and orbit'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,par=None):
    q=rig.data.edit_bones.new(n);q.head=at(*a);q.tail=at(*b)
    if par:q.parent=rig.data.edit_bones[par]
bone('body',(240,250),(240,151));bone('crown',(240,150),(240,57 if widow else 126),'body')
if widow:
    for side,sg in [('L',1),('R',-1)]:bone('arc.'+side,(240,439),(240+65*sg,404),'body')
    bone('lower',(238,249),(237,446),'body')
else:
    for side,sg in [('L',1),('R',-1)]:
        bone('arm.'+side,(240+64*sg,150),(240+67*sg,266),'body')
        bone('wrist.'+side,(240+67*sg,266),(240+75*sg,390),'arm.'+side)
    bone('orbit',(240,146),(316,146),'body')
bpy.ops.object.mode_set(mode='OBJECT');groups={b.name:m.vertex_groups.new(name=b.name) for b in rig.data.bones}
if not widow:
    bm=bmesh.new();bm.from_mesh(m.data)
    cut=[v for v in bm.verts if (m.matrix_world@v.co).x<cx-87*scale and (m.matrix_world@v.co).z>at(240,180).z]
    bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(m.data);bm.free()
for v in m.data.vertices:
    pt=m.matrix_world@v.co;x=(pt.x-cx)/scale;y=(467 if widow else 411)-(pt.z-lo[2])/scale
    weights={'body':1.}
    if widow:
        n='lower' if y>220 else 'crown';a=np.clip((y-220)/90 if y>220 else (155-y)/70,0,1);weights={'body':1-a,n:a}
    elif abs(x)>39:
        side='L' if x>0 else 'R';a=np.clip((abs(x)-39)/23,0,1);b=np.clip((y-239)/65,0,1)
        weights={'body':1-a,'arm.'+side:a*(1-b),'wrist.'+side:a*b}
    for n,wt in weights.items():
        if wt:groups[n].add([v.index],float(wt),'REPLACE')
md=m.modifiers.new('Body rig','ARMATURE');md.object=rig
mat=bpy.data.materials.new('Bruised violet steel' if widow else 'Weathered calcified horizon');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.085,.057,.14,1) if widow else (.31,.25,.19,1);bs.inputs['Metallic'].default_value=.53 if widow else .18;bs.inputs['Roughness'].default_value=.41 if widow else .72
def tube(name,points,radii,joint,closed=False):
    vertices=[];faces=[];sides=8
    for i,P in enumerate(points):
        prev=points[(i-1)%len(points)] if i or closed else P
        nxt=points[(i+1)%len(points)] if i<len(points)-1 or closed else P
        t=(nxt-prev).normalized();ref=Vector((0,1,0)) if abs(t.y)<.85 else Vector((1,0,0));n=t.cross(ref).normalized();q=t.cross(n)
        for j in range(sides):
            a=j*2*math.pi/sides;vertices.append(P+(n*math.cos(a)+q*math.sin(a))*float(radii[i]*scale))
    for i in range(len(points) if closed else len(points)-1):
        for j in range(sides):
            a=i*sides+j;b=i*sides+(j+1)%sides;c=((i+1)%len(points))*sides;faces.append((a,b,c+(j+1)%sides,c+j))
    geo=bpy.data.meshes.new(name);geo.from_pydata(vertices,[],faces);geo.update();obj=bpy.data.objects.new(name,geo);bpy.context.collection.objects.link(obj);obj.data.materials.append(mat)
    for f in geo.polygons:f.use_smooth=True
    g=obj.vertex_groups.new(name=joint);g.add(list(range(len(vertices))),1,'REPLACE');md=obj.modifiers.new('Independent orbit','ARMATURE');md.object=rig
if widow:
    # Paired tapered meridians cross below the feet, with distinct asymmetric tip heights.
    for side,sg,tip in [('L',1,307),('R',-1,256)]:
        anchors=np.array([[240-sg*64,463,5],[240+sg*18,434,-6],[240+sg*78,399,-11],[240+sg*103,338,4],[240+sg*89,tip+22,10],[240+sg*78,tip,11]],float)
        t=np.linspace(0,1,65);p=anchors.copy();rows=[]
        for u in t:
            p=anchors.copy()
            while len(p)>1:p=(1-u)*p[:-1]+u*p[1:]
            rows.append(at(*p[0]))
        tube('Meridian crescent '+side,rows,[.15+3.5*math.sin(u*math.pi)**.8 for u in t],'arc.'+side)
else:
    def ring(t):return at(240+142*math.cos(t),138+11*math.sin(t)+1.5*math.sin(11*t),89*math.sin(t))
    tube('Horizon ring',[ring(t) for t in np.arange(120)*2*math.pi/120],[1.9+.4*math.sin(i*.7) for i in range(120)],'orbit',True)
    for i in range(26):
        t=i*2*math.pi/26;start=ring(t);end=start+Vector((0,0,-scale*(7+22*(.5+.5*math.sin(i*5.3))**3)));tube('Hanging calcium', [start,end],[1.2,.07],'orbit')
out=d/(s.replace('_','-')+'-authored.glb');bpy.ops.export_scene.gltf(filepath=str(out),export_animations=False)


