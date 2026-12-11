"""Articulate the Nerve Gardener's trunk, two digging hands, brush feet and five aerial roots."""
from pathlib import Path
import bpy,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/nerve_gardener'
bpy.ops.wm.read_factory_settings(use_empty=True)
def world(p):return Vector(((p[0]-195)/215,p[2]/215,(529-p[1])/215))
def center(x,y):
    return 7*np.sin((y-102)/56)+7*np.sin((x-183)/30)-17*np.exp(-((y-258)/32)**2)-9*np.exp(-((y-120)/25)**2)+(8*np.sin((x-185)/42) if y>390 else 0)
rig=bpy.data.objects.new('Nerve Gardener',bpy.data.armatures.new('Mycelial skeleton'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');segments={}
def bone(n,a,b,par=None):
    a=tuple(a) if len(a)==3 else (*a,center(*a));b=tuple(b) if len(b)==3 else (*b,center(*b))
    v=rig.data.edit_bones.new(n);v.head=world(a);v.tail=world(b)
    if par:v.parent=rig.data.edit_bones[par]
    segments[n]=(np.array(a[:2]),np.array(b[:2]))
bone('trunk',(198,300),(194,203));bone('chest',(194,203),(192,151),'trunk');bone('crown',(192,151),(181,87),'chest')
for tag,s,e,p,g,h,k,f in [('R',(177,171),(161,211),(135,252),(119,278),(185,320),(159,396),(65,487)),('L',(215,161),(235,208),(254,252),(269,285),(210,329),(222,417),(297,510))]:
    bone('arm.'+tag,s,e,'chest');bone('forearm.'+tag,e,p,'arm.'+tag);bone('palm.'+tag,p,g,'forearm.'+tag)
    bone('hip.'+tag,h,k,'trunk');bone('brush.'+tag,k,f,'hip.'+tag)
roots=[[(202,119,10),(239,139,27),(296,160,39),(328,193,31),(344,249,40),(333,301,16),(340,345,5),(318,373,-4),(281,369,0)],
[(207,133,6),(254,150,31),(310,175,48),(331,220,46),(316,267,40),(300,305,23),(324,346,1),(310,389,2),(274,420,4),(230,423,3)],
[(219,150,13),(259,175,34),(289,200,44),(306,234,48),(293,269,25),(277,289,18)],
[(217,147,20),(252,161,40),(297,180,57),(322,213,62),(329,260,58),(321,319,46),(309,367,26),(284,403,8),(240,413,5)],
[(192,125,8),(225,141,28),(270,168,54),(307,200,67),(321,241,68),(306,291,43),(289,333,29),(269,371,14),(235,404,4)]]
for i,pts in enumerate(roots):
    k=len(pts)//2;bone(f'root.{i}',pts[0],pts[k],'chest');bone(f'tip.{i}',pts[k],pts[-1],f'root.{i}')
bpy.ops.object.mode_set(mode='OBJECT')
data=np.load(out/'body.npz');points=data['points'];faces=data['faces']
def obj(name,vs,fs):
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    for poly in m.polygons:poly.use_smooth=True
    return o
body=obj('Bark mantle, fungal crown and brush limbs',[world(p) for p in points],faces)
uv=body.data.uv_layers.new(name='Reference');idx=np.empty(len(body.data.loops),dtype=np.int32);body.data.loops.foreach_get('vertex_index',idx)
uv.data.foreach_set('uv',np.column_stack((points[idx,0]/400,1-points[idx,1]/600)).astype('f').ravel())
bark=bpy.data.materials.new('Lichen and bark');bark.use_nodes=True;tree=bark.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(out/'bark-paint.png'));tex.image.pack()
bs=tree.nodes.get('Principled BSDF');tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.86;body.data.materials.append(bark)
names=[n for n in segments if not (n.startswith('root.') or n.startswith('tip.'))];groups=[body.vertex_groups.new(name=n) for n in names]
# Local joint weights retain the hanging bark skirt on the trunk; each free foot follows its own knee.
xy=points[:,:2];x,y=xy.T;dist=[]
for n in names:
    a,b=segments[n];axis=b-a;t=np.clip(((xy-a)@axis)/(axis@axis),0,1);ds=np.linalg.norm(xy-a-t[:,None]*axis,axis=1)
    if n.startswith(('hip','brush')):ds+=np.where(y<374,80,0)
    if n.startswith(('arm','forearm','palm')):
        ds+=np.where((y>280)&(abs(x-199)<49),95,0)
    dist.append(ds)
wt=(np.stack(dist,axis=1)+5)**-4.4
for i,row in enumerate(wt):
    ids=np.argsort(row)[-4:];total=row[ids].sum()
    for j in ids:groups[j].add([i],float(row[j]/total),'REPLACE')
def rigging(o):
    o.parent=rig;o.modifiers.new('Gardener articulation','ARMATURE').object=rig
rigging(body)
# Join strands by role so the many branches retain their texture and articulation in one draw group.
colors=[(.097,.061,.028),(.17,.111,.056),(.23,.18,.105),(.075,.082,.038)]
materials=[]
for i,c in enumerate(colors):
    m=bpy.data.materials.new(['Dark root bark','Tawny sapwood','Pale root tips','Dried moss'][i]);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.89;materials.append(m)
vs=[];fs=[];shades=[];bindings=[];rng=np.random.default_rng(58)
def smoothpath(pts):
    pts=np.asarray(pts,float);extended=np.vstack([pts[0],pts,pts[-1]]);span=[]
    for j in range(len(pts)-1):
        a,b,c,d=extended[j:j+4]
        for t in np.arange(5)/5:span.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array([*span,pts[-1]])
def strand(points,radius,shade,bind,tip=.1):
    path=smoothpath(points);L=len(path);start=len(vs);sides=6
    for i,p in enumerate(path):
        t=i/(L-1);u=world(path[min(i+1,L-1)])-world(path[max(i-1,0)]);u.normalize()
        n=u.cross(Vector((0,1,0)) if abs(u.y)<.85 else Vector((1,0,0))).normalized();q=u.cross(n)
        R=radius*((1-t)**.72*(1-tip)+tip)*(1+.085*math.sin(t*37+shade))
        weights=bind(t) if callable(bind) else ({bind:1.} if isinstance(bind,str) else bind)
        for j in range(sides):
            a=2*math.pi*j/sides;vs.append(world(p)+(n*math.cos(a)+q*math.sin(a))*float(R/215));bindings.append(weights)
        if i:
            for j in range(sides):
                A=start+(i-1)*sides;B=A+sides;k=(j+1)%sides;fs.append((A+j,A+k,B+k,B+j));shades.append(shade)
    return path
for i,pts in enumerate(roots):
    def labels(t,i=i):
        mix=float(np.clip((t-.38)/.24,0,1));return {f'root.{i}':1-mix,f'tip.{i}':mix}
    path=strand(pts,2.35 if i<2 else 1.65,i%4,labels)
    for j in range(2):
        twisted=[p+np.array([math.sin(k*.58+j*3)*1.0,0,math.cos(k*.58+j*3)*1.1]) for k,p in enumerate(path[::3])]
        strand(twisted,.63,(i+j+1)%4,labels)
    for k in range(4,len(path)-2,3):
        p=path[k];dr=float(rng.uniform(-5,5));strand([p,p+[dr,3,1],p+[dr*1.6,7,1.5]],.53,3,labels(k/(len(path)-1)))
hands={'R':[(129,251),[(81,324),(88,351),(107,363),(138,366),(166,389)]],'L':[(256,252),[(215,373),(237,383),(263,360),(299,355),(327,337)]]}
for side,(origin,tips) in hands.items():
    for j,(ex,ey) in enumerate(tips):
        ox,oy=origin;dx=ex-ox;dy=ey-oy;dep=center(ox,oy)-2;offset=(j-2)*5.2
        pts=[(ox+offset*.55,oy,dep),(ox+.30*dx+offset,oy+.22*dy,dep-7),(ox+.73*dx+offset*.5,oy+.5*dy,dep-11+2*j),(ex+2*np.sin(j),oy+.77*dy,dep-4*j),(ex,ey,dep+4-j)]
        path=strand(pts,2.65 if j in (1,2,3) else 2.0,j%3,'palm.'+side)
        for k in range(6,len(path)-2,2):
            p=path[k];dr=(-1 if (j+k//2)%2 else 1)*float(rng.uniform(5,11));dy=float(rng.uniform(8,18));q=p+np.array([dr*.65,dy*.42,-3]);end=p+np.array([dr,dy,2])
            strand([p,q,end],.92,1+(k%2),'palm.'+side);strand([q,q+[dr*.55,1,0],q+[dr*.84,5,2]],.4,2,'palm.'+side)
o=obj('Creeping aerial roots and branched fingers',vs,fs)
for m in materials:o.data.materials.append(m)
o.data.polygons.foreach_set('material_index',np.asarray(shades,dtype=np.int32))
gr={n:o.vertex_groups.new(name=n) for n in sorted({k for row in bindings for k in row})}
for i,row in enumerate(bindings):
    for n,wt in row.items():
        if wt:gr[n].add([i],wt,'REPLACE')
rigging(o)
dest=out/'nerve-gardener-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)

