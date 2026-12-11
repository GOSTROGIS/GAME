"""Build the hollow Dust Novice from braided ropes, ferrules, hood, sashes and hands."""
from pathlib import Path
import bpy, math, json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/dust_novice'
bpy.ops.wm.read_factory_settings(use_empty=True)
rig=bpy.data.objects.new('Dust Novice',bpy.data.armatures.new('Rope rig'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def xyz(p):return Vector(((p[0]-200)/233,p[2]/233,(585-p[1])/233))
def bone(name,a,b,parent='root'):
    part=rig.data.edit_bones.new(name);part.head=xyz(a);part.tail=xyz(b)
    if parent:part.parent=rig.data.edit_bones[parent]
bone('root',(200,117,10),(200,75,10),None)
for side in ['L','R']:
    def mirror(x):return x if side=='L' else 400-x
    def pt(x,y,z):return (mirror(x),y,z)
    def limb(name,a,b,parent):bone(side+'.'+name,pt(*a),pt(*b),side+'.'+parent if parent!='root' else parent)
    limb('shoulder',(159,112,4),(109,220,-4),'root')
    limb('forearm',(109,220,-4),(115,303,-9),'shoulder')
    limb('hand',(115,303,-9),(139,254,-20),'forearm')
    limb('upper.cord',(115,303,-9),(91,382,3),'forearm')
    limb('lower.cord',(91,382,3),(109,482,9),'upper.cord')
    limb('ankle',(109,482,9),(132,519,1),'lower.cord')
    limb('foot',(132,519,1),(111,580,-21),'ankle')
bpy.ops.object.mode_set(mode='OBJECT')
verts=[];faces=[];slots=[];influences=[];materials=[]
img=bpy.data.images.load(str(w/'GAME'/next(r['concept'] for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/dust_novice')));img.pack()
def material(name,color,rough,metal=0,project=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if project:
        tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img;m.node_tree.links.new(tex.outputs['Color'],b.inputs['Base Color'])
    materials.append(m);return len(materials)-1
ropes=[material('Hemp umber',(.11,.065,.030),.87),material('Hemp flax',(.21,.137,.071),.87),material('Worn fibre',(.144,.091,.051),.85)]
rim=material('Weathered pewter',(.30,.27,.21),.60,.62);patina=material('Dark ferrule seam',(.082,.068,.045),.64,.34)
fabric=material('Novice woven shroud',(.15,.13,.11),.92,project=True);lining=material('Hood lining',(.033,.027,.018),.98)
flesh=material('Dust-grey flesh',(.21,.17,.14),.76,project=True);nail=material('Horn nail',(.32,.27,.23),.62)
gilt=material('Tarnished sash thread',(.31,.22,.11),.76,.20)
def vertex(p,weight):
    verts.append(tuple(p));influences.append(weight);return len(verts)-1
def face(v,mat):faces.append(v);slots.append(mat)
def rigid(n):return {n:1}
def blend(a,b,t):return {a:1-t,b:t}
def tube(path,radius,weights,mat,sides=8):
    start=len(verts)
    for i,p in enumerate(path):
        t=i/max(1,len(path)-1)
        tangent=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        axis=tangent.cross(Vector((0,1,0)))
        if axis.length<.01:axis=tangent.cross(Vector((1,0,0)))
        axis.normalize();other=tangent.cross(axis).normalized();r=radius(t) if callable(radius) else radius
        for j in range(sides):
            a=j*math.tau/sides
            vertex(p+r/233*(axis*math.cos(a)+other*math.sin(a)),weights(t))
            if i:
                u=start+(i-1)*sides+j;v=start+(i-1)*sides+(j+1)%sides
                face((u,v,v+sides,u+sides),mat)
    face(tuple(reversed(range(start,start+sides))),mat)
    face(tuple(range(len(verts)-sides,len(verts))),mat)
def spline(points,count):
    pts=[xyz(p) for p in points];out=[]
    for v in np.linspace(0,len(pts)-1,count):
        i=min(int(v),len(pts)-2);t=v-i;a=pts[max(0,i-1)];b=pts[i];c=pts[i+1];d=pts[min(i+2,len(pts)-1)]
        out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out
def cord(points,rad,weights):
    rough=spline(points,30);length=sum((b-a).length for a,b in zip(rough,rough[1:]))*233
    turns=length/(rad*2.0);path=spline(points,int(turns*12)+12)
    for strand in range(3):
        spiral=[]
        for i,p in enumerate(path):
            t=i/(len(path)-1);direction=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            u=direction.cross(Vector((0,1,0))).normalized();v=direction.cross(u);a=(turns*t+strand/3)*math.tau
            spiral.append(p+rad*.49/233*(u*math.cos(a)+v*math.sin(a)))
        tube(spiral,rad*.56,weights,ropes[strand])
        # Narrow pale filaments follow the same twist, breaking the even cylindrical surface.
        tube([p+Vector((.3,-rad*.4,.15))/233 for p in spiral],rad*.095,weights,ropes[(strand+1)%3],5)
def ring(u,v,depth,radius,body,name):
    center=xyz((u,v,depth))
    for r,thick,offset,ma in [(radius,body,0,rim),(radius+body*.62,.55,-body*.6,patina),(radius-body*.62,.6,-body*.6,patina)]:
        circ=[center+Vector((r*math.cos(t),offset,r*math.sin(t)))/233 for t in np.linspace(0,math.tau,49)]
        tube(circ,thick,lambda t:rigid(name),ma,10)
# Hollow cowl with a recessed back and a textile opening, no face inside.
hood=[(158,109,6),(171,87,8),(175,48,8),(183,30,9),(199,23,10),(216,29,9),(225,47,8),(231,87,8),(243,109,6)]
cord(hood,5,lambda t:rigid('root'))
edge=spline(hood,55);start=len(verts)
for i,p in enumerate(edge):
    t=i/(len(edge)-1);curve=math.sin(t*math.pi)
    for j in range(13):
        u=j/12
        q=p+Vector((0,46*math.sin(u*math.pi*.72),-(63*curve+4)*u))/233
        vertex(q,rigid('root'))
        if i and j:
            k=start+i*13+j;face((k-14,k-1,k,k-13),lining if j>3 else fabric)
for side in ['L','R']:
    def P(x,y,z):return (x if side=='L' else 400-x,y,z)
    def points(seq):return [P(*v) for v in seq]
    def N(name):return side+'.'+name
    def wt(name):return lambda t:rigid(N(name))
    def transition(a,b):return lambda t:blend(N(a),N(b),min(1,max(0,(t-.60)/.40)))
    for x,y,z,r,b,name in [(160,113,2,12.4,4.5,'shoulder'),(109,222,-8,12,4.3,'forearm'),(114,303,-13,15.3,4.5,'hand'),(90,381,0,12.2,4.2,'lower.cord'),(110,482,5,12.2,4.3,'ankle'),(132,519,-3,13,4.6,'foot')]:
        ring(*P(x,y,z),r,b,N(name))
    cord(points([(159,114,4),(139,134,9),(120,149,11),(98,174,9),(88,198,2),(106,221,-3)]),8.5,wt('shoulder'))
    cord(points([(108,222,-5),(119,242,-3),(114,266,4),(105,287,0),(115,303,-8)]),6.8,wt('forearm'))
    cord(points([(111,306,-4),(103,331,5),(95,355,10),(90,381,3)]),7.2,wt('upper.cord'))
    cord(points([(90,381,3),(89,411,12),(92,449,13),(110,482,9)]),8.2,wt('lower.cord'))
    cord(points([(110,482,8),(119,497,5),(125,511,2),(132,519,1)]),7.8,wt('ankle'))
    # Torn bindings hang over the shoulder ropes in staggered overlapping ribbons.
    for strip in range(7):
        start=len(verts)
        for j in range(13):
            t=j/12
            for corner in (0,1):
                u=strip+corner
                x=112+u*3.35+t*4.1+1.6*math.sin(t*3+strip)
                y=150-(u-2)*2.3+(30+4*math.cos(strip*4))*t
                z=-1-8*math.sin(t*math.pi)-3*math.cos(u*.65)
                vertex(xyz(P(x,y,z)),rigid(N('shoulder')))
            if j:
                n=start+2*j;face((n-2,n-1,n+1,n),fabric)
    # Hanging stitched sash, narrowing into independently moving torn strips below the knee.
    for strip in range(13):
        start=len(verts)
        for j in range(24):
            t=j/23;y=308+148*t+(4*math.sin(strip*5.1)+4*math.cos(strip*2.3))*t**8
            for k in [0,1]:
                frac=(strip+k)/13
                x=101+33*frac+t*.8+4*math.sin(t*2.4)
                z=8+2*math.sin(frac*2.8*math.pi)+t*5
                p=xyz(P(x,y,z));s=max(0,min(1,(y-354)/50))
                vertex(p,blend(N('upper.cord'),N('lower.cord'),s))
            if j:
                n=start+j*2;face((n-2,n-1,n+1,n),fabric)
    # Pale fingers curl over the void; each has three distinct articulated-looking joints.
    fingers=[
       [(128,252,-20),(138,235,-24),(150,225,-21),(161,222,-15)],
       [(131,262,-24),(141,247,-30),(151,241,-27),(166,245,-19)],
       [(134,272,-24),(146,256,-29),(155,254,-26),(164,258,-20)],
       [(135,279,-23),(146,267,-27),(155,265,-23),(159,269,-18)],
       [(119,282,-13),(121,268,-27),(127,258,-31),(135,257,-28)]]
    tube(spline(points([(115,303,-9),(121,286,-16),(129,269,-22),(135,253,-23)]),19),lambda t:5+6*math.sin(t*math.pi),wt('hand'),flesh,16)
    for i,seq in enumerate(fingers):
        tube(spline(points(seq),20),lambda t:4.8*(1-.54*t)+.84*abs(math.sin(t*3*math.pi)),wt('hand'),flesh,10)
    tube(spline(points([(132,519,0),(130,536,-5),(123,551,-12),(117,570,-23),(109,579,-29)]),23),lambda t:5+4.8*math.sin(t*math.pi),wt('foot'),flesh,14)
    for i in range(4):
        toe=points([(119+i*1.2,564,-19),(109+i*4,575,-27),(96+i*5,581+i%2,-34)])
        tube(spline(toe,13),lambda t:3.6*(1-.53*t),wt('foot'),flesh,8)
cord([(132,531,4),(139,558,10),(163,574,13),(201,584,15),(239,575,14),(260,558,9),(268,531,4)],7,lambda t:blend('L.foot','R.foot',t*t*(3-2*t)))
data=bpy.data.meshes.new('Braided body and relics');data.from_pydata(verts,[],faces);data.update()
m=bpy.data.objects.new('Dust Novice body',data);bpy.context.collection.objects.link(m)
for ma in materials:data.materials.append(ma)
for poly,slot in zip(data.polygons,slots):poly.material_index=slot;poly.use_smooth=True
uv=data.uv_layers.new(name='Canonical cloth and skin')
for loop in data.loops:
    x,y,z=verts[loop.vertex_index];uv.data[loop.index].uv=((x*233+200)/400,1-(585-z*233)/600)
m.parent=rig;groups={b.name:m.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i,weights in enumerate(influences):
    for n,val in weights.items():
        if val>0:groups[n].add([i],val,'REPLACE')
m.modifiers.new('Articulated relic cords','ARMATURE').object=rig
dest=d/'dust-novice-rebuilt.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('L.hand'))
def coords():
    bpy.context.view_layer.update();ob=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
rest=coords();height=np.ptp(rest[:,2]);report={}
for joint,test,stationary in [('L.hand','L.hand','R.hand'),('R.hand','R.hand','L.hand'),('L.lower.cord','L.foot','R.foot'),('R.lower.cord','R.foot','L.foot')]:
    b=rig.pose.bones[joint];b.rotation_mode='XYZ';b.rotation_euler.x=.4
    mag=np.linalg.norm(coords()-rest,axis=1)/height
    def indices(group):
        i=m.vertex_groups[group].index;return [v.index for v in m.data.vertices if any(g.group==i and g.weight>.999999 for g in v.groups)]
    travel=float(np.quantile(mag[indices(test)],.7));unmoved=float(np.max(mag[indices(stationary)]))
    assert travel>.005 and unmoved<1e-5,(joint,travel,unmoved)
    report[joint]=[travel,unmoved];b.rotation_euler.x=0
(d/'braid-pose-review.json').write_text(json.dumps(report,indent=2));print(report)

