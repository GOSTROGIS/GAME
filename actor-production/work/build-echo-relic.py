"""Construct and reimport a single Echo Choir relic with its unique geometry and controls."""
from pathlib import Path
import bpy,math,numpy as np,sys,json,runpy
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
W,H=(480,320) if slug=='interval_thief' else (320,480)
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
ref=bpy.data.images.load(str(w/'GAME'/r['concept']));ref.pack()
def color(name,rgb,metal=.30,rough=.57):return b.mat(name,rgb,metal,rough)
def illustrated(name,metal=.27,rough=.58):
    m=color(name,(.17,.14,.13),metal,rough);tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=ref
    m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);return m
paint=illustrated('Illustrated fractured choir relic')
bronze=color('Tarnished violet bronze',(.151,.103,.066),.68,.53)
slate=color('Interior of chipped stone',(.068,.054,.065),.21,.77)
iron=color('Deep carved recesses',(.037,.031,.039),.39,.66)
violet=color('Lit amethyst veins',(.18,.079,.23),.38,.49)
vbs=violet.node_tree.nodes.get('Principled BSDF');vbs.inputs['Emission Color'].default_value=(.18,.045,.26,1);vbs.inputs['Emission Strength'].default_value=.52
bones=[];tests=[]
def bone(name,a,c,parent=None):bones.append((name,a,c,parent))
def uv(o):
    layer=o.data.uv_layers.new(name='Concept surface')
    X=b.xy(b.coords(o))
    for lp in o.data.loops:
        x,y=X[lp.vertex_index];layer.data[lp.index].uv=(x/W,1-y/H)
def tube(n,pts,rad,mat,bn,sides=12,closed=False):
    ob=b.tube(n,pts,rad,mat,bn,closed,sides)
    if mat in [paint,glass]:uv(ob)
    return ob
def oval(n,p,r,mat,bn):
    a=np.arange(28)*math.tau/28;vs=[];fs=[]
    for j in range(19):
        t=math.pi*(j+.01)/18.02
        vs.extend(b.at(p[0]+r[0]*math.sin(t)*math.cos(k),p[1]-r[1]*math.cos(t),p[2]+r[2]*math.sin(t)*math.sin(k)) for k in a)
    for j in range(18):
        for k in range(28):q=j*28+k;u=j*28+(k+1)%28;fs.append((q,u,u+28,q+28))
    o=b.mesh(n,vs,fs,mat,bn)
    if mat in [paint,glass]:uv(o)
    return o
def fragment(name,mat,joint):
    data=np.load(b.out/(name+'.npz'));p=data['v'];me=bpy.data.meshes.new(name)
    me.from_pydata([b.at(*x) for x in p],[],data['f'].tolist());me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
    bpy.context.view_layer.objects.active=ob
    dec=ob.modifiers.new('Preserve fractured perimeter','DECIMATE');dec.ratio=.29;bpy.ops.object.modifier_apply(modifier=dec.name)
    for poly in me.polygons:poly.use_smooth=True
    uv(ob);b.bind(ob,joint)
    return ob
def ring(n,c,r,mat,bn,width,depth=0):
    pts=[(c[0]+r[0]*math.cos(a),c[1]+r[1]*math.sin(a),c[2]+depth*math.cos(a)) for a in np.arange(64)*math.tau/64]
    return tube(n,pts,[width]*64,mat,bn,8,True)
def open_rays(coords,minimum):
    sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    count=sum(not sc.ray_cast(dg,b.at(x,y,-220),Vector((0,1,0)))[0] for x,y in coords)
    assert count>=minimum,(slug,count,minimum)
    return count
glass=illustrated('Smoky fossil crystal',.22,.33)
gs=glass.node_tree.nodes.get('Principled BSDF');gs.inputs['Alpha'].default_value=.73;gs.inputs['Coat Weight'].default_value=.45
exec(compile((w/('choir-'+slug.replace('_','-')+'.py')).read_text(encoding='utf-8-sig'),slug,'exec'))
b.combine_fittings();b.export(tests,verify)
