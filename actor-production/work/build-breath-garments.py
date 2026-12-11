"""Tailored hollow skins, curved pipes, stitched seams and individual movement controls."""
from pathlib import Path
import math,sys,json,runpy,bpy,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
r=next(v for v in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if v['key']==('cast/' if slug=='teth_varo' else 'bestiary/')+slug)
im=bpy.data.images.load(str(w/'GAME'/r['concept']));im.pack()
def mapped(name,rough,metal):
    m=b.mat(name,(.14,.12,.09),metal,rough);nodes=m.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=im
    m.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    return m
leather=mapped('Weathered illustrated leather',.82,.08);plate=mapped('Engraved, tarnished fittings',.61,.38)
lining=b.mat('Unlit lining',(.016,.013,.012),.04,.88)
thread=b.mat('Weathered flax thread',(.16,.115,.072),.08,.85)
copper=b.mat('Dark copper',(.151,.081,.045),.62,.48)
iron=b.mat('Dark iron',(.054,.041,.029),.56,.61)
def glowmat(name,color,energy):
    m=b.mat(name,color,.06,.66);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=energy;return m
blue=glowmat('Pale blue flame',(.063,.29,.49),.9)
haze=glowmat('Blue-gray vapor',(.033,.095,.15),.3)
bones=[];tests=[]
def joint(n,p,q,parent=None):
    bones.append((n,p,q,parent))
    if parent:tests.append((n,n,root,0))
def put(n,vertices,faces,material,groups,uvs=None):
    ob=b.mesh(n,[b.at(*v) for v in vertices],faces,material,groups)
    if material in [leather,plate]:
        layer=ob.data.uv_layers.new(name='Illustration')
        if uvs is None:uvs=[(x/320,1-y/480) for x,y,z in vertices]
        ids=np.empty(len(ob.data.loops),np.int32);ob.data.loops.foreach_get('vertex_index',ids)
        layer.data.foreach_set('uv',np.asarray(uvs,'f')[ids].ravel())
    return ob
def tube(n,points,radii,m,key,sides=9):
    ob=b.tube(n,points,radii,m,key,sides=sides)
    if m in [leather,plate]:
        layer=ob.data.uv_layers.new(name='Illustration');xy=b.xy(b.coords(ob))
        for lp in ob.data.loops:
            x,y=xy[lp.vertex_index];layer.data[lp.index].uv=(x/320,1-y/480)
    return ob
def interp(points,t):
    pts=np.array(points,dtype=float);ts=np.linspace(0,1,len(pts))
    return np.array([np.interp(t,ts,pts[:,i]) for i in range(pts.shape[1])])
def spline(points,t):
    pts=np.array(points,dtype=float);q=min(1,max(0,t))*(len(pts)-1);i=min(len(pts)-2,int(q));u=q-i
    a,c,d,e=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
    return .5*((2*c)+(-a+d)*u+(2*a-5*c+4*d-e)*u*u+(-a+3*c-3*d+e)*u**3)
def unit(v):return v/max(np.linalg.norm(v),1e-8)
def frame(path,t):
    p=spline(path,t);axis=unit(spline(path,min(1,t+.002))-spline(path,max(0,t-.002)))
    # Cross section follows the painted silhouette while retaining physical depth.
    u=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.98 else [0,1,0]));v=unit(np.cross(axis,u))
    if v[2]<0:u=-u;v=-v
    return p,u,v
def surface(n,path,rs,m,control,patch=None,slit=None,wrinkle=0,steps=36,N=50):
    vertices=[];uv=[];weights=[];faces=[]
    def point(t,a,inside=0):
        p,u,v=frame(path,t);rx,rz=spline(rs,t);fact=1+wrinkle*(.55*math.sin(9*a+3*t)+.45*math.sin(17*a-4*t))
        return p+u*(rx*fact-inside)*math.cos(a)+v*(rz*fact-inside)*math.sin(a)
    angles=np.linspace(slit[0],slit[1],N) if slit else np.arange(N)*math.tau/N
    for i in range(steps+1):
        t=i/steps
        for a in angles:
            p=point(t,a);vertices.append(p);k=control(t,a) if callable(control) else control;weights.append({k:1} if isinstance(k,str) else k)
            x,y,z=p
            if math.sin(a)>.12 and patch:
                cx,cy,rx,ry=patch;x=cx+rx*math.cos(a);y=cy+ry*(2*t-1)
            uv.append((x/320,1-y/480))
    for i in range(steps):
        for j in range(N-1 if slit else N):
            j1=(j+1)%N;q=i*N;faces.append((q+j,q+j1,q+N+j1,q+N+j))
    put(n,vertices,faces,m,weights,uv)
    # Offset lining, closed lip and rear edge leave the lumen physically open.
    inner=[point(i/steps,a,min(.85,.25*min(spline(rs,i/steps)))) for i in range(steps+1) for a in angles]
    put(n+' inner wall',inner,[f[::-1] for f in faces],lining,weights)
    for i in [0,steps]:
        off=i*N;vtx=vertices[off:off+N]+inner[off:off+N]
        put(n+' lip',vtx,[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N-1 if slit else N)],m,weights[off:off+N]*2,uv[off:off+N]*2)
    return point
def hoop(n,surface_point,t,r,m,k):
    pts=[surface_point(t,a) for a in np.arange(48)*math.tau/48]
    return b.tube(n,pts,[r]*len(pts),m,k,True,8)
def strap(n,pts,width,m,k):
    return tube(n,pts,[width]*len(pts),m,k)
def blend(a,c,t):
    t=min(1,max(0,t));return {a:1-t,c:t}
def ember(n,path,m,k,width=1):
    pts=[spline(path,t) for t in np.linspace(0,1,35)]
    tube(n,pts,[max(.08,width*math.sin(math.pi*(i+.5)/35)**.68) for i in range(35)],m,k,7)
if r['family']=='salt_waste' and (w/(slug+'-salt.py')).is_file():
    exec(compile((w/'convoy-model-parts.py').read_text(),'Fittings','exec'))
    exec(compile((w/'salt-linen.py').read_text(),'Mirror and linen construction','exec'))
    exec(compile((w/(slug+'-salt.py')).read_text(),'Individual salt waste anatomy','exec'))
elif r['family']=='veil_coast' and (w/(slug+'-tide.py')).is_file():
    exec(compile((w/'convoy-model-parts.py').read_text(),'Organic fittings','exec'))
    exec(compile((w/'tide-skin.py').read_text(),'Veil Coast skin','exec'))
    exec(compile((w/(slug+'-tide.py')).read_text(),'Individual Veil Coast anatomy','exec'))
elif r['family']=='kilnforged' and (w/(slug+'-foundry.py')).is_file():
    exec(compile((w/'convoy-model-parts.py').read_text(),'Mesh fittings','exec'))
    exec(compile((w/'kiln-armor.py').read_text(),'Kiln armor','exec'))
    exec(compile((w/(slug+'-foundry.py')).read_text(),'Kilnforged anatomy','exec'))
elif slug=='teth_varo':
    exec(compile((w/'convoy-model-parts.py').read_text(),'Solid fittings','exec'))
    exec(compile((w/'teth-legate.py').read_text(),'Teth Varo portrait','exec'))
elif r['family']=='reed_coven' and (w/(slug+'-rushes.py')).is_file():
    exec(compile((w/'convoy-model-parts.py').read_text(),'Mesh primitives','exec'))
    exec(compile((w/'basket-work.py').read_text(),'Basket construction','exec'))
    exec(compile((w/(slug+'-rushes.py')).read_text(),'Reed Coven anatomy','exec'))
elif slug=='pallid_sexton':
    exec(compile((w/'convoy-model-parts.py').read_text(),'Mesh primitives','exec'))
    exec(compile((w/'pallid-sexton-mycelium.py').read_text(),'Pallid Sexton anatomy','exec'))
elif slug=='grave_cap':
    exec(compile((w/'grave-cap-mycelium.py').read_text(),'Grave Cap anatomy','exec'))
elif r['family']=='last_pest_cart':
    exec(compile((w/'convoy-model-parts.py').read_text(),'Convoy hardware','exec'))
    exec(compile((w/(slug+'-convoy.py')).read_text(),'Last Pest Cart anatomy','exec'))
else:
    exec(compile((w/(slug+'-breath.py')).read_text(),'Breath Tithe anatomy','exec'))
b.combine_fittings()
if slug=='latitude_abductor':
    # Its landscape illustration was traced on the same numbered grid. Restore
    # its physical proportions on the mesh and skeleton before skin export.
    from mathutils import Matrix
    factor=(im.size[0]/im.size[1])/(320/480)
    T=Matrix.Diagonal((factor,math.sqrt(factor),1,1))
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH':
            world=ob.matrix_world;ob.data.transform(world.inverted()@T@world)
    bpy.context.view_layer.objects.active=b.rig
    bpy.ops.object.mode_set(mode='EDIT')
    for bone in b.rig.data.edit_bones:
        bone.head=T@bone.head;bone.tail=T@bone.tail
    bpy.ops.object.mode_set(mode='OBJECT')
b.export(tests)
