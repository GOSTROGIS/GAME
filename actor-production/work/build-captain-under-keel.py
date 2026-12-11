"""Rebuild the Captain upside down beneath his barbed keel with a separate drifting wake."""
from pathlib import Path
import json,math
import bpy,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'polished-renders/captain_under_keel'
bpy.ops.wm.read_factory_settings(use_empty=True)
def xyz(x,y,z):return Vector(((x-232)/210,z/210,(447-y)/210))
def mesh(name,points,faces):
    m=bpy.data.meshes.new(name);m.from_pydata(points,[],faces);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    return o
def mat(name,c,metal,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
art=bpy.data.images.load(str(d/'paint.jpg'));art.pack()
def paint(name,metal,rough,trans=False):
    m=mat(name,(1,1,1),metal,rough);t=m.node_tree;b=t.nodes.get('Principled BSDF');n=t.nodes.new('ShaderNodeTexImage');n.image=art;t.links.new(n.outputs['Color'],b.inputs['Base Color'])
    if trans:
        alpha=t.nodes.new('ShaderNodeTexImage');alpha.image=bpy.data.images.load(str(d/'wake-alpha.png'));alpha.image.colorspace_settings.name='Non-Color';alpha.image.pack();t.links.new(alpha.outputs['Color'],b.inputs['Alpha']);m.surface_render_method='DITHERED'
    return m
cloth=paint('Salt-stiff uniform and drowned face',.17,.74);spar=paint('Verdigris along the keel',.56,.52);wake=paint('Undertow apparition',.07,.64,True)
brine=mat('Green-black hammered copper',(.031,.077,.063),.68,.49);fiber=mat('Tarred wet cord',(.061,.05,.026),.17,.75);rust=mat('Oxidized copper edge',(.072,.129,.104),.63,.43)
rig=bpy.data.objects.new('Captain Under the Keel',bpy.data.armatures.new('Inverted captain, keel and wake'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT');bones={}
def bone(n,a,b,par=None):
    ob=rig.data.edit_bones.new(n);ob.head=xyz(*a);ob.tail=xyz(*b)
    if par:ob.parent=rig.data.edit_bones[par]
    bones[n]=(np.asarray(a),np.asarray(b))
bone('waist',(231,167,2),(227,218,5));bone('chest',(227,218,5),(222,284,3),'waist');bone('head',(222,284,3),(220,350,-2),'chest')
for side,h,k,f,s,e,p,g in [('R',(226,171,0),(213,106,-1),(221,28,-3),(200,265,5),(179,302,-5),(178,341,-7),(184,362,-7)),('L',(244,167,8),(246,108,12),(247,19,7),(252,262,9),(275,295,4),(285,342,-4),(284,364,-4))]:
    bone('thigh.'+side,h,k,'waist');bone('boot.'+side,k,f,'thigh.'+side)
    bone('arm.'+side,s,e,'chest');bone('forearm.'+side,e,p,'arm.'+side);bone('hand.'+side,p,g,'forearm.'+side)
for side,begin,end in [('R',189,88),('L',269,393)]:
    mid=(begin+end)*.5;bone('keel.'+side,(begin,288,12),(mid,275,26),'chest');bone('barb.'+side,(mid,275,26),(end,249,39),'keel.'+side)
bone('wake',(169,342,18),(155,385,22),'chest');bone('wake.tail',(155,385,22),(207,442,17),'wake')
bpy.ops.object.mode_set(mode='OBJECT')
def rigged(ob):ob.parent=rig;ob.modifiers.new('Articulation','ARMATURE').object=rig
def single(ob,name):
    g=ob.vertex_groups.new(name=name);g.add([v.index for v in ob.data.vertices],1,'REPLACE');rigged(ob)
def bind(ob,pts,names,exponents=None):
    ds=[]
    for n in names:
        a,b=bones[n];axis=b-a;t=np.clip(((pts-a)@axis)/(axis@axis),.12,.88);length=np.linalg.norm((pts-a-t[:,None]*axis)*np.array([1.,1.,.44]),axis=1)
        if n in ('head','chest') and len(names)>5:length+=np.maximum(0,np.abs(pts[:,0]-224)-26)*.8
        if n.startswith(('arm','forearm','hand')):length+=np.maximum(0,250-pts[:,1])*.60
        ds.append(length)
    arr=(np.stack(ds,axis=1)+4)**-5.6;gr=[ob.vertex_groups.new(name=n) for n in names]
    ids=np.argsort(arr,axis=1)[:,-4:];weights=np.take_along_axis(arr,ids,axis=1);weights/=weights.sum(1,keepdims=True)
    for i,(indices,row) in enumerate(zip(ids,weights)):
        for j,wt in zip(indices,row):gr[j].add([i],float(wt),'REPLACE')
    rigged(ob)
for role,material in [('captain',cloth),('keel.R',spar),('keel.L',spar),('wake',wake)]:
    source=np.load(d/(role+'.npz'));p=source['points'];o=mesh(role,[xyz(*v) for v in p],source['faces']);o.data.materials.append(material)
    uv=o.data.uv_layers.new(name='Paint');ids=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',ids);coords=p[ids,:2].copy()
    if role=='captain':
        # Carry the woven back of the coat around the rear of the head and torso.
        for poly in o.data.polygons:
            if poly.normal.y>.20:
                idx=np.array(poly.loop_indices);x,y=coords[idx].T
                if y.mean()>145 and 191<x.mean()<264:coords[idx,0]=207+np.mod(x-195,36);coords[idx,1]=161+np.mod(y-130,94)
    uv.data.foreach_set('uv',np.column_stack((coords[:,0]/480,1-coords[:,1]/480)).astype('f').ravel())
    names=([n for n in bones if not n.startswith(('keel','barb','wake'))] if role=='captain' else ['wake','wake.tail'] if role=='wake' else [role,role.replace('keel','barb')])
    bind(o,p,names)
def tube(name,path,radii,material,binding):
    vs=[];faces=[];sides=7;path=[xyz(*p) for p in path]
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized();a=t.cross(Vector((0,1,0)) if abs(t.y)<.88 else Vector((1,0,0))).normalized();b=t.cross(a)
        for j in range(sides):vs.append(p+(a*math.cos(j*math.tau/sides)+b*math.sin(j*math.tau/sides))*float(radii[i]/210))
    for i in range(len(path)-1):
        for j in range(sides):
            si=i*sides;k=(j+1)%sides;faces.append((si+j,si+k,si+sides+k,si+sides+j))
    o=mesh(name,vs,faces);o.data.materials.append(material);single(o,binding)
tube('Transverse keel beam',[(176,289,14),(207,287,15),(246,286,15),(281,288,17)],[4,5,5,4],brine,'chest')
# Pitched bolt heads and trailing salt growths add profile depth to the two spar tips.
for side,root,end in [('R',189,89),('L',269,389)]:
    for i in range(1,9):
        t=i/9;x=root+(end-root)*t;y=292-39*t**1.7;z=12+23*t;control=('keel.' if t<.52 else 'barb.')+side
        tube('Keel rivet',[(x,y,z-5),(x,y,z+2)],[1.55,1.25],rust,control)
        if i%2==0:
            tube('Trailing saltweed',[(x,y+4,z),(x-1,y+12,z+2),(x-.4,y+18+5*math.sin(i),z+3)],[.8,.5,.07],brine,control)
for side,x0,rx in [('R',219,7),('L',247,7.6)]:
    for i in range(3):
        pts=[]
        for a in np.linspace(0,math.tau,32):pts.append((x0+rx*math.cos(a),59+4*i+2.1*math.sin(a),4+9*math.sin(a)))
        tube('Boot binding',pts,[.65]*len(pts),fiber,'boot.'+side)
dest=d/'captain-under-keel-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups];labels=[]
for o in objects:
    for v in o.data.vertices:
        a=max(v.groups,key=lambda g:g.weight);labels.append(o.vertex_groups[a.group].name if a.weight>.75 else '')
labels=np.asarray(labels)
def points():
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();rows=[]
    for src in objects:
        o=src.evaluated_get(dg);m=np.asarray(o.matrix_world);p=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',p);rows.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    return np.vstack(rows)
rest=points();h=np.ptp(rest[:,2]);stats={}
tests=[('head','head','wake.tail'),('wake','wake.tail','head'),('wake.tail','wake.tail','head')]
for side,other in [('R','L'),('L','R')]:
    tests+=[(n+'.'+side,target+'.'+side,target+'.'+other) for n,target in [('arm','hand'),('forearm','hand'),('hand','hand'),('thigh','boot'),('boot','boot'),('keel','barb'),('barb','barb')]]
for n,target,still in tests:
    b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.36;delta=np.linalg.norm(points()-rest,axis=1)/h;ids=labels==target
    moved=float(np.quantile(delta[ids],.85));drift=float(np.median(delta[labels==still]));assert moved>.005 and drift<.002,(n,moved,drift)
    stats[n]={'travel':moved,'stationaryMedian':drift,'vertices':int(ids.sum())};b.rotation_euler.x=0
(d/'keel-pose-review.json').write_text(json.dumps(stats,indent=2));print(len(stats),'independent Captain controls')
