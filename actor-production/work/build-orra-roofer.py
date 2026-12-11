"""Build Orra's forecast lungs, roof pauldrons and independently weighted traveling clothes."""
import bpy,numpy as np, runpy, math,json
from mathutils import Vector
from pathlib import Path
w=Path(__file__).resolve().parent;s='orra_rain_in_ribs'
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,s)
source=w/'GAME/assets/characters/npcs/charnel-households/orra-rain-in-ribs-v1.png'
paint=b.mat('Portrait textiles, leather and skin',(.23,.19,.16),.08,.78)
tex=paint.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(source));tex.image.pack()
paint.node_tree.links.new(tex.outputs[0],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
lung=paint.copy();lung.name='Weathered forecast lung plates'
shader=lung.node_tree.nodes.get('Principled BSDF');shader.inputs['Metallic'].default_value=.4;shader.inputs['Roughness'].default_value=.55
bones=[];tests=[]
def bone(n,a,c,parent):
    bones.append((n,a,c,parent))
    if parent:tests.append((n,n,'hips',0))
bone('hips',(161,216,1),(162,184,2),None)
bone('spine',(162,186,2),(159,104,3),'hips')
bone('neck',(161,101,2),(158,69,-1),'spine')
bone('head',(159,68,-1),(157,23,-1),'neck')
for side,pts in [('L',[(113,89,-4),(99,163,-4),(97,238,-6),(98,266,-6)]),('R',[(205,88,7),(216,158,9),(229,236,7),(229,265,7)])]:
    bone('shoulder.'+side,pts[0],(pts[0][0]+(9 if side=='L' else -9),100,pts[0][2]),'spine')
    par='shoulder.'+side
    for n,a,c in zip(('upper','forearm','hand'),pts,pts[1:]):
        key=n+'.'+side;bone(key,a,c,par);par=key
for side,pts in [('L',[(140,211,-1),(128,339,-2),(115,423,-10),(119,458,-19)]),('R',[(177,208,10),(185,337,14),(181,419,13),(207,444,6)])]:
    par='hips'
    for n,a,c in zip(('thigh','shin','foot'),pts,pts[1:]):
        key=n+'.'+side;bone(key,a,c,par);par=key
for n,a,c,p in [('leftlung',(146,104,-24),(147,159,-28),'spine'),('rightlung',(184,105,-22),(198,154,-23),'spine'),
                ('lapel.L',(125,192,-8),(86,371,-9),'spine'),('lapel.R',(210,191,6),(237,374,4),'spine'),
                ('skirt.L',(142,205,-11),(122,349,-11),'hips'),('skirt.R',(195,206,0),(202,342,0),'hips'),
                ('tabard',(167,204,-20),(168,290,-21),'hips')]:bone(n,a,c,p)
b.addbones(bones)
def blend(y,top,bottom,seam,width):
    f=min(1,max(0,(y-seam+width)/(2*width)));return {top:1-f,bottom:f}
def binding(name,y):
    if name in ['face','hair']:return {'head':1}
    if name in ['neck','hood']:return {'neck':1}
    if name=='sash':return {'hips':1}
    if name=='body':return blend(y,'spine','hips',183,15)
    kind,_,side=name.partition('.')
    if kind=='arm':return blend(y,'upper.'+side,'forearm.'+side,161,12)
    if kind=='pauldron':return {'shoulder.'+side:1}
    if kind=='boot':return blend(y,'shin.'+side,'foot.'+side,423,7)
    if kind=='thigh':return blend(y,name,'shin.'+side,340,9)
    return {name:1}
def uv(ob,name):
    mat=ob.data.materials[0];layer=ob.data.uv_layers.new(name='Calibrated portrait')
    xyz=b.coords(ob);coords=b.xy(xyz)
    # Visible fronts use canonical cloth and skin. Reverse surfaces use corresponding material swatches.
    patches={'hair':(149,26,7,5),'face':(148,35,5,8),'body':(127,147,4,18),'hood':(143,88,6,3),'neck':(150,77,3,5),
             'leftlung':(152,134,6,12),'rightlung':(191,134,4,12),'sash':(146,190,9,4),'tabard':(168,246,6,24)}
    for face in ob.data.polygons:
        hidden=face.normal.y>.12
        for i in face.loop_indices:
            idx=ob.data.loops[i].vertex_index;x,y=coords[idx]
            if hidden and name in patches:
                cx,cy,rx,ry=patches[name];x=cx+rx*math.sin(x*.11);y=cy+ry*math.sin(y*.075)
            layer.data[i].uv=(x/320,1-y/480)
for file in sorted(b.out.glob('*.npz')):
    name=file.stem
    if name in ('hair','face'):continue
    d=np.load(file);me=bpy.data.meshes.new(name);me.from_pydata([b.at(*v) for v in d['v']],[],d['f'].tolist());me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(lung if name.endswith('lung') else paint);bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Preserve panel seam','DECIMATE');mod.ratio=.23;bpy.ops.object.modifier_apply(modifier=mod.name)
    # Orient closed shells outwards before assigning rear swatches.
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
    for f in me.polygons:f.use_smooth=True
    uv(ob,name);xy=b.xy(b.coords(ob));b.bind(ob,[binding(name,y) for x,y in xy])
exec(compile((w/'orra-reverse-tailoring.py').read_text(),'Rear tailoring','exec'))
b.combine_fittings();b.export(tests)
