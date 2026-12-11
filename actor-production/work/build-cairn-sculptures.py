"""Add anatomical motion and individual encounter geometry to the textured Cairn sculptures."""
import sys, math, json
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[-1]
exec((w/'cairn-locations.py').read_text(encoding='utf-8-sig'))
box,body,limbs=maps[slug];l,t,r,b=box
folder=w/'polished-renders'/slug;folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(w/'actor-drafts/bestiary'/slug/'textured.glb'))
mesh=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
mw=mesh.matrix_world.copy()
p=np.array([tuple(mw@v.co) for v in mesh.data.vertices]);lo=p.min(0);span=np.ptp(p,axis=0);size=span.max()
def pos(q):
    x,y,d=q;return lo+span*np.array([(x-l)/(r-l),1-d,(b-y)/(b-t)])
def surface(x,y):
    q=pos((x,y,.5));delta=(p[:,0]-q[0])**2+(p[:,2]-q[2])**2
    ix=np.argpartition(delta,14)[:14];return p[ix[np.argmin(p[ix,1])]].copy()
rig=bpy.data.objects.new('Cairn encounter skeleton',bpy.data.armatures.new('Anatomical and encounter controls'))
bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
parts=[];controls={}
def bone(k,a,b,parent=None,skin=True):
    e=rig.data.edit_bones.new(k);e.head=a;e.tail=b
    if parent:e.parent=rig.data.edit_bones[parent]
    if skin:parts.append((k,np.array(a),np.array(b)))
    else:controls[k]=np.array(a)
def chain(names,qs,parent=None):
    for k,a,b0 in zip(names,qs,qs[1:]):
        bone(k,pos(a),pos(b0),parent);parent=k
chain(['pelvis','spine','chest','skull'],body[:5]);chain(['tail.base','tail.tip'],[body[0],*body[5:]],'pelvis')
def fit_distal_depth(q,weight):
    x,y,d=q;where=pos(q);delta=(p[:,0]-where[0])**2+(p[:,2]-where[2])**2
    ix=np.argpartition(delta,70)[:70]
    depths=1-(p[ix,1]-lo[1])/span[1]
    actual=float(np.median(depths))
    return (x,y,d*(1-weight)+actual*weight)
for limb,qs in zip(('fore.L','fore.R','hind.L','hind.R'),limbs):
    qs=[fit_distal_depth(q,f) for q,f in zip(qs,(.18,.65,.93,1))]
    chain([limb+'.'+k for k in ('upper','shin','foot')],qs,'chest' if limb.startswith('fore') else 'pelvis')
def control(k,x,y,parent,front=0):
    a=surface(x,y);a[1]-=front*size
    bone(k,a,a+np.array([0,.035*size,.014*size]),parent,False)
if slug=='barrow_listener':control('pinna',99,221,'skull')
if slug=='cairn_hound':
    control('jaw',94,225,'skull')
    for i,(x,y) in enumerate([(156,132),(184,133),(206,153),(233,152)]):control('scute.'+str(i),x,y,'chest')
if slug=='flint_pelt':
    for i,(x,y) in enumerate([(119,163),(145,147),(171,145),(195,157),(219,174),(246,188),(271,200)]):control('flint.'+str(i),x,y,'chest' if i<3 else 'spine')
if slug=='graveheat_matron':
    for i,(x,y) in enumerate([(172,140),(210,117),(241,101),(267,130),(286,151)]):control('lid.'+str(i),x,y,'spine')
if slug=='lichen_back':
    for i,(x,y) in enumerate([(132,199),(153,185),(177,171),(205,168),(230,179),(260,182),(284,203)]):control('cap.'+str(i),x,y,'spine')
if slug=='antlered_cairn':
    for i,(x,y) in enumerate([(299,197),(338,215)]):control('satellite.'+str(i),x,y,'spine')
if slug=='warm_cairn_ram':
    for i,(x,y) in enumerate([(68,145),(211,140)]):control('fault.'+str(i),x,y,'skull')
bpy.ops.object.mode_set(mode='OBJECT')
jaw_vertices=[]
if slug=='cairn_hound':
    import bmesh
    u=l+(p[:,0]-lo[0])*(r-l)/span[0];v=b-(p[:,2]-lo[2])*(b-t)/span[2]
    cut=(u<106)&(v>260-.68*(u-43))&(v<275-.37*(u-43))
    bm=bmesh.new();bm.from_mesh(mesh.data)
    faces={f.index for f in bm.faces if sum(cut[v.index] for v in f.verts)>=2}
    assert len(faces)>12
    edges=[e for e in bm.edges if len(e.link_faces)==2 and sum(f.index in faces for f in e.link_faces)==1]
    locs={tuple(v.co) for e in edges for v in e.verts}
    bmesh.ops.split_edges(bm,edges=edges)
    lower={v for f in bm.faces if f.index in faces for v in f.verts}
    seams=[e for e in bm.edges if e.is_boundary and all(tuple(v.co) in locs for v in e.verts)]
    inner=bpy.data.materials.new('Inside the mineral jaw');inner.diffuse_color=(.045,.035,.031,1);mesh.data.materials.append(inner)
    for moving in [True,False]:
        border=[e for e in seams if all(v in lower for v in e.verts)==moving]
        verts={v for e in border for v in e.verts};assert verts
        inside=bm.verts.new(sum((v.co for v in verts),Vector())/len(verts))
        if moving:lower.add(inside)
        for e in border:bm.faces.new((e.verts[1],e.verts[0],inside)).material_index=len(mesh.data.materials)-1
    bm.verts.index_update();jaw_vertices=[v.index for v in lower];bm.to_mesh(mesh.data);bm.free()
    p=np.array([tuple(mw@v.co) for v in mesh.data.vertices])
groups=[mesh.vertex_groups.new(name=k) for k,a,end in parts]
dist=[]
for k,a,end in parts:
    v=end-a;f=np.clip((p-a)@v/(v@v),.16,.84)
    d=np.linalg.norm(p-a-f[:,None]*v,axis=1)
    if slug in ('warm_cairn_ram','antlered_cairn') and k=='skull':
        x=l+(p[:,0]-lo[0])*(r-l)/span[0];y=b-(p[:,2]-lo[2])*(b-t)/span[2]
        region=(x<(272 if slug=='warm_cairn_ram' else 265)) & (y<(185 if slug=='warm_cairn_ram' else 204))
        d[region]*=.05
    dist.append(d)
ds=np.stack(dist,axis=1);ids=np.argsort(ds,axis=1)[:,:4];wt=(np.take_along_axis(ds,ids,axis=1)**2+(.018*size)**2)**-3.2;wt/=wt.sum(axis=1,keepdims=True)
# Floating original stones and the original stone ear/jaw must follow their actual joints too.
def island_weights():
    from collections import defaultdict
    parents=list(range(len(p)))
    def root(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    # Weld UV-border duplicates for component classification only.
    points={}
    for i,pt in enumerate(p):
        u=tuple(np.round(pt,5));j=points.setdefault(u,i);parents[root(i)]=root(j)
    for e in mesh.data.edges:
        a,b0=e.vertices;parents[root(a)]=root(b0)
    components=defaultdict(list)
    for i in range(len(p)):components[root(i)].append(i)
    for ix in components.values():
        center=p[ix].mean(0)
        if len(ix)>5000:continue
        for name,a in controls.items():
            if np.linalg.norm((center-a)[[0,2]])<size*.038:
                yield name,ix;break
hard=dict.fromkeys(jaw_vertices,'jaw')
if slug=='antlered_cairn':
    for name,ix in island_weights():hard.update(dict.fromkeys(ix,name))
frontX=l+(p[:,0]-lo[0])*(r-l)/span[0];frontY=b-(p[:,2]-lo[2])*(b-t)/span[2]
if slug=='antlered_cairn':
    for i,(x,y,rx,ry) in enumerate([(299,197,12,12),(338,215,19,17)]):
        region=((frontX-x)/rx)**2+((frontY-y)/ry)**2<1
        hard.update(dict.fromkeys(np.where(region)[0],'satellite.'+str(i)))
if slug=='barrow_listener':
    mask=((frontX-111)/70)**2+((frontY-228)/82)**2<1
    hard.update(dict.fromkeys(np.where(mask)[0],'pinna'))
    # Hollow out the existing photographed surface, keeping its original grain
    # and irregular lip while giving the concentric interior a measurable depth.
    qx=(frontX-115+.25*(frontY-231))/61;qz=(frontY-231)/65
    radial=np.sqrt(qx*qx+qz*qz)
    shell=mask & (radial<1)
    center=surface(115,231);visible=np.maximum(0,1-abs(p[:,1]-center[1])/(.30*size))
    depression=size*(np.maximum(1-radial,0)**1.5*.091+.007*np.sin(radial*31)*np.sin(np.pi*np.minimum(1,radial)))*visible
    local=mw.inverted().to_3x3()@Vector((0,1,0))
    for i in np.where(shell)[0]:mesh.data.vertices[int(i)].co+=local*float(depression[i])
if slug=='warm_cairn_ram':
    meshfoot=(frontX>310)&(frontX<368)&(frontY>352)
    hard.update(dict.fromkeys(np.where(meshfoot)[0],'hind.R.foot'))
extra={k:(mesh.vertex_groups.get(k) or mesh.vertex_groups.new(name=k)) for k in set(hard.values())}
for i,(ns,ws) in enumerate(zip(ids,wt)):
    if i in hard:extra[hard[i]].add([i],1,'REPLACE');continue
    primary=parts[ns[0]][0]
    if primary.endswith(('.foot','.shin')):
        limb=primary.rsplit('.',1)[0]+'.'
        ws=ws*np.array([parts[j][0].startswith(limb) for j in ns]);ws/=ws.sum()
    for j,v in zip(ns,ws):
        if v:groups[j].add([i],float(v),'REPLACE')
mesh.parent=rig;mesh.matrix_world=mw;mesh.modifiers.new('Anatomical hide','ARMATURE').object=rig
def mat(n,c,metal=0,glow=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*c,1);s.inputs['Roughness'].default_value=.73;s.inputs['Metallic'].default_value=metal
    if glow:s.inputs['Emission Color'].default_value=(*c,1);s.inputs['Emission Strength'].default_value=glow
    return m
shale=mat('Weathered shale',(.118,.103,.086));edge=mat('Pale chipped edge',(.231,.204,.153));dark=mat('Recessed stone',(.046,.041,.038))
spark=mat('Amber fault light',(.67,.214,.037),.1,1.6);lichen=mat('Ochre lichen',(.31,.092,.023))
# Pack a tile from this creature's own mineral surface and a related relief
# normal map. Box-project each polygon after the geometry is finalized.
import subprocess
subprocess.run([str(w/'reconstruction-env/Scripts/python.exe'),str(w/'bake-cairn-stone.py'),slug],check=True)
for name,socket in [('shale-color.png','Base Color'),('shale-relief.png','Normal')]:
    img=bpy.data.images.load(str(folder/name));tx=shale.node_tree.nodes.new('ShaderNodeTexImage');tx.image=img
    sh=shale.node_tree.nodes.get('Principled BSDF')
    if socket=='Normal':
        img.colorspace_settings.name='Non-Color'
        bump=shale.node_tree.nodes.new('ShaderNodeNormalMap');bump.inputs['Strength'].default_value=.49
        shale.node_tree.links.new(tx.outputs[0],bump.inputs['Color']);shale.node_tree.links.new(bump.outputs[0],sh.inputs[socket])
    else:shale.node_tree.links.new(tx.outputs[0],sh.inputs[socket])
    img.pack()
def attach(o,k,m):
    if m==shale:
        uv=o.data.uv_layers.new(name='Mineral grain')
        for face in o.data.polygons:
            axes=np.delete(np.arange(3),np.argmax(np.abs(face.normal)))
            for i in face.loop_indices:
                coord=o.data.vertices[o.data.loops[i].vertex_index].co
                uv.data[i].uv=tuple(np.array(coord)[axes]/(.086*size))
    o.data.materials.append(m);world=o.matrix_world.copy();o.parent=rig;o.matrix_world=world
    g=o.vertex_groups.new(name=k);g.add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Encounter joint','ARMATURE').object=rig
def raw(name,v,f,k,m):
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update();o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);attach(o,k,m);return o
def pebble(name,point,rad,k,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=point)
    o=bpy.context.object;o.name=name
    for v in o.data.vertices:v.co.x*=rad[0]*size;v.co.y*=rad[1]*size;v.co.z*=rad[2]*size
    attach(o,k,m)
def tube(name,points,radii,k,m,n=8):
    v=[];f=[];qs=np.array(points)
    for i,(c,rad) in enumerate(zip(qs,radii)):
        a=qs[min(i+1,len(qs)-1)]-qs[max(0,i-1)];a/=np.linalg.norm(a);u=np.cross(a,[0,1,0])
        if np.linalg.norm(u)<.01:u=np.cross(a,[1,0,0])
        u/=np.linalg.norm(u);z=np.cross(a,u)
        for j in range(n):
            angle=math.tau*j/n;v.append(c+size*rad*(u*math.cos(angle)+z*math.sin(angle)))
            if i:h=(i-1)*n;f.append((h+j,h+(j+1)%n,h+n+(j+1)%n,h+n+j))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    raw(name,v,f,k,m)
def plate(k,c,length,width):
    # Broken upper facets over a shadowed undercut and irregular trailing edge.
    v=c+size*np.array([[-.45*length,0,0],[0,-width,.24*length],[.95*length,-width*.4,.49*length],[.62*length,.26*width,.26*length],[0,width,.19*length],[.23*length,-.34*width,.40*length],[.18*length,.1*width,-.015]])
    raw('Cleaved flint plate',v,[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5),(0,6,1),(1,6,2),(2,6,3),(3,6,4),(4,6,0)],k,shale)
    tube('Fresh mineral edge',[v[1],v[5],v[2]],[.0014,.0022,.0007],k,edge,5)
exec((w/'cairn-encounter-cues.py').read_text(encoding='utf-8-sig'))
bpy.ops.export_scene.gltf(filepath=str(folder/(slug.replace('_','-')+'-authored.glb')),export_animations=False)
