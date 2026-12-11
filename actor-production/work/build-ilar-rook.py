"""Build Ilar Rook as an articulated charcoal shadow within a separate, open threshold."""
from pathlib import Path
import bpy,math,numpy as np,json
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'polished-renders/ilar_rook_unhoused_shadow';d.mkdir(exist_ok=True)
src=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='cast/ilar_rook_unhoused_shadow')
bpy.ops.wm.read_factory_settings(use_empty=True)
def pt(x,y,h=0):return Vector(((x-239)/205,h/205,(460-y)/205))
rig=bpy.data.objects.new('Ilar Rook',bpy.data.armatures.new('Witness and threshold'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,par=None):
    q=rig.data.edit_bones.new(n);q.head=pt(*a);q.tail=pt(*b)
    if par:q.parent=rig.data.edit_bones[par]
bone('root',(237,256),(237,214));bone('chest',(237,214),(237,135),'root');bone('head',(237,122),(237,58),'chest')
for suffix,sh,el,wr,palm,hip,knee,ank,toe in [('R',(202,137),(177,204),(143,251),(132,279),(217,246),(214,343),(210,432),(188,454)),('L',(271,137),(297,197),(330,248),(341,279),(253,246),(258,344),(260,431),(278,456))]:
    bone('upper.'+suffix,sh,el,'chest');bone('fore.'+suffix,el,wr,'upper.'+suffix);bone('fingers.'+suffix,wr,palm,'fore.'+suffix)
    bone('thigh.'+suffix,hip,knee,'root');bone('shin.'+suffix,knee,ank,'thigh.'+suffix);bone('toes.'+suffix,ank,toe,'shin.'+suffix)
bone('threshold',(236,77,20),(236,26,20),'root');bone('seal',(240,146,-8),(240,172,-8),'chest')
bpy.ops.object.mode_set(mode='OBJECT')
def material(name,col,metal,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
ink=material('Light-absorbing shadow',(.018,.019,.022),.12,.66);edge=material('Graphite edge',(.057,.06,.063),.29,.61);frame=material('Charcoal lintel',(.028,.027,.031),.14,.78)
bronze=material('Worn bronze seal',(.29,.19,.096),.76,.42);rim=material('Old bronze setting',(.104,.067,.034),.76,.58)
paint=bpy.data.images.load(str(w/'GAME'/src['concept']));paint.pack()
surface=material('Painted charcoal grain',(.04,.04,.04),.1,.65);tree=surface.node_tree;n=tree.nodes.new('ShaderNodeTexImage');n.image=paint;tree.links.new(n.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
def make(name,vs,fs,mat,labels,use_uv=False):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
    if use_uv:
        W,H=paint.size;scale=480/max(W,H);off=(480-W*scale)/2;uv=me.uv_layers.new(name='Charcoal portrait')
    for poly in me.polygons:
        poly.use_smooth=mat!=frame
        if use_uv:
            for li in poly.loop_indices:
                p=vs[me.loops[li].vertex_index];x=239+p.x*205;y=460-p.z*205;uv.data[li].uv=((x-off)/(W*scale),1-y/(H*scale))
    groups={}
    for i,label in enumerate(labels):
        if isinstance(label,str):label={label:1}
        for k,v in label.items():
            if k not in groups:groups[k]=o.vertex_groups.new(name=k)
            if v>0:groups[k].add([i],float(v),'REPLACE')
    o.parent=rig;o.modifiers.new('Shadow articulation','ARMATURE').object=rig;return o
def blend(a,b,t):
    t=float(np.clip(t,0,1));t=t*t*(3-2*t);return {a:1-t,b:t}
def loft(name,st,n,mat,labels,use_uv=True):
    vs=[];fs=[];weights=[]
    for i,(x,y,z,rx,rz) in enumerate(st):
        for j in range(n):
            a=j*math.tau/n;vs.append(pt(x+rx*math.cos(a),y,z+rz*math.sin(a)));weights.append(labels[i])
            if i:
                k=(j+1)%n;A=(i-1)*n;B=i*n;fs.append((A+j,A+k,B+k,B+j))
    fs.extend([tuple(reversed(range(n))),tuple((len(st)-1)*n+j for j in range(n))]);return make(name,vs,fs,mat,weights,use_uv)
st=[(237,52,-1,3,2),(237,54,-1,9,5),(238,62,-1,15,8),(238,76,-2,17,9),(238,90,-1,15,9),(238,103,0,10,7),(238,115,0,6,5),(238,122,0,8,5),(237,129,0,18,6),(237,133,0,37,9),(237,141,0,36,10),(237,159,0,33,11),(237,188,1,31,11),(237,218,1,29,10),(237,241,1,28,10),(237,255,1,26,8),(237,258,1,24,6)]
loft('Featureless witness',st,42,surface,[('head' if y<116 else blend('head','chest',(y-116)/17) if y<134 else blend('chest','root',(y-174)/75)) for x,y,z,rx,rz in st])
def strand(name,path,rx,rz,material,labels,use_uv=False):
    pts=[pt(*p) for p in path];vs=[];fs=[];groups=[];N=12
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();a=t.cross(Vector((0,1,0)) if abs(t.y)<.9 else Vector((1,0,0))).normalized();b=t.cross(a)
        for j in range(N):
            th=j*math.tau/N;vs.append(p+(a*rx[i]*math.cos(th)+b*rz[i]*math.sin(th))/205);groups.append(labels[i])
            if i:
                k=(j+1)%N;A=(i-1)*N;B=i*N;fs.append((A+j,A+k,B+k,B+j))
    fs.extend([tuple(reversed(range(N))),tuple((len(pts)-1)*N+j for j in range(N))]);make(name,vs,fs,material,groups,use_uv)
for side,sg in [('R',-1),('L',1)]:
    arm=[(237+sg*33,134,0),(237+sg*38,146,-.3),(237+sg*48,172,1),(237+sg*62,201,1.5),(237+sg*75,222,-1),(237+sg*90,243,-2),(237+sg*96,254,-3)]
    A='upper.'+side;B='fore.'+side;C='fingers.'+side
    strand('Tapered shadow arm',arm,[6,5.8,4.7,4.8,3.1,2.4,2.3],[5,4,3.7,3.9,3,2,1.8],surface,[A,A,A,blend(A,B,.5),B,B,C],True)
    for j in range(4):
        start=237+sg*96;fan=(j-1.5)*3;end=start+sg*(8+j*3.0)
        strand('Long articulated digit',[(start+fan*.3,252,-3),(start+sg*4+fan*.5,263,-4+j),(end,278,-5+j),(end+sg*(j-1.5),290+(3-abs(1.5-j))*2,-4+j)],[1.4,1.3,.9,.22],[1,1,.6,.18],ink,[C]*4)
    leg=[(237+sg*18,246,1),(237+sg*17,256,1),(237+sg*19,278,3),(237+sg*21,308,4),(237+sg*22,344,5),(237+sg*23,382,3),(237+sg*24,422,-1),(237+sg*26,433,-3)]
    a='thigh.'+side;b='shin.'+side;c='toes.'+side
    strand('Long tapering leg',leg,[11.7,11.8,9.7,7.8,6,5.4,5.2,5.2],[6.6,6.8,6.1,5.6,5.4,4.5,3.7,3.2],surface,[a,a,a,a,blend(a,b,.5),b,b,c],True)
    for j in range(3):
        x=237+sg*26;fan=(j-1)*4.7;strand('Split shadow toe',[(x+fan*.3,428,-2),(x+sg*3+fan*.7,439,-6),(x+sg*10+fan,449,-10),(x+sg*17+fan*1.4,456-abs(j-1)*2,-14)],[2.9,2.7,1.8,.36],[2.2,1.8,1,.25],ink,[c]*4)
# A unified charcoal contour makes the waist flow into the long legs and shoulders.
# The reference deliberately leaves the face featureless.
for ob in list(bpy.context.scene.objects):
    if ob.name.startswith(('Featureless witness','Tapered shadow arm','Long tapering leg')):bpy.data.objects.remove(ob,do_unlink=True)
srcmesh=np.load(d/'continuous-body.npz');points=srcmesh['points'];names=[b.name for b in rig.data.bones if b.name not in ('threshold','seal')];ds=[]
for name in names:
    b=rig.data.bones[name];a=np.array([239+b.head_local.x*205,460-b.head_local.z*205,b.head_local.y*205]);end=np.array([239+b.tail_local.x*205,460-b.tail_local.z*205,b.tail_local.y*205]);axis=end-a
    t=np.clip(((points-a)@axis)/(axis@axis),.10,.90);dist=np.linalg.norm((points-a-t[:,None]*axis)*np.array([1,1,.25]),axis=1)
    if name.startswith(('upper.','fore.','fingers.')):dist+=np.maximum(0,25-abs(points[:,0]-237))
    ds.append(dist)
field=(np.stack(ds,axis=1)+3)**-5.2;ids=np.argsort(field,axis=1)[:,-4:];wt=np.take_along_axis(field,ids,axis=1);wt/=wt.sum(1,keepdims=True)
make('Continuous charcoal witness',[pt(*p) for p in points],srcmesh['faces'],surface,[{names[i]:v for i,v in zip(indices,row)} for indices,row in zip(ids,wt)],True)
# The portal is open at its foot, equal to the threshold in the portrait.
def plank(name,poly,d0,d1):
    L=len(poly);vs=[pt(x,y,z) for z in [d0,d1] for x,y in poly];fs=[tuple(reversed(range(L))),tuple(range(L,L*2))]+[(j,(j+1)%L,(j+1)%L+L,j+L) for j in range(L)]
    make(name,vs,fs,surface,['threshold']*len(vs),True)
plank('Far jamb',[(148,70),(168,72),(168,439),(148,442)],21,33);plank('Near jamb',[(295,81),(311,76),(311,419),(295,423)],17,29)
plank('Skewed lintel',[(148,72),(165,19),(322,42),(310,82)],18,33)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=pt(240,161,-11));seal=bpy.context.object;seal.name='Convex bronze witness seal';seal.scale=(8.7/205,4.8/205,12.8/205);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);seal.data.materials.append(bronze)
for f in seal.data.polygons:f.use_smooth=True
g=seal.vertex_groups.new(name='seal');g.add([v.index for v in seal.data.vertices],1,'REPLACE');seal.parent=rig;seal.modifiers.new('Seal articulation','ARMATURE').object=rig
a=np.linspace(0,math.tau,44);path=[(240+8.8*math.cos(t),161+13*math.sin(t),-10) for t in a];strand('Seal bezel',path,[.86]*len(a),[.66]*len(a),rim,['seal']*len(a))
dest=d/'ilar-rook-unhoused-shadow-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)

