"""Open the Echo Sutler's counter and hang eight independent price bells from its shelves."""
from pathlib import Path
import bpy,bmesh,math,json,runpy
import numpy as np
from mathutils import Vector
work=Path(__file__).resolve().parent
b=runpy.run_path(str(work/'ward-prop-base.py'))['Ward'](work,'echo_sutler',True)
m=b.body
hood=b.mat('Inner cut edge',(.052,.039,.026),.32,.69)
bm=bmesh.new();bm.from_mesh(m.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
for e in bm.edges:e.tag=e.is_boundary
verts=list(bm.verts);xy=b.xy(np.array([tuple(m.matrix_world@v.co) for v in verts]))
def replace(x,y):
    if 128<y<290 and 211.5<x<np.interp(y,[128,178,290],[294,301,307]):return True
    if 288<y<383 and 233<x<267:return True
    if x<184 and y>np.interp(x,[119,142,173,184],[242,237,214,215]):return True
    if x>321 and y>250:return True
    return False
bmesh.ops.delete(bm,geom=[v for v,(x,y) in zip(verts,xy) if replace(x,y)],context='VERTS')
m.data.materials.append(hood)
def wrist_edge(e):
    x,y=b.xy(np.array([tuple(m.matrix_world@v.co) for v in e.verts])).mean(axis=0)
    return (x<178 and y>215) or (x>322 and y>245)
for f in bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary and not e.tag and wrist_edge(e)],sides=0)['faces']:
    f.material_index=len(m.data.materials)-1
bm.to_mesh(m.data);bm.free()
P=b.coords(m);xy=b.xy(P);coords=np.column_stack((xy,(P[:,1]-b.center[1])/b.unit))
chain={
    'arm.R':[(210,140,18),(184,198,-13),(152,234,-43),(136,257,-54)],
    'arm.L':[(287,140,50),(326,212,33),(339,246,23),(338,267,17)],
    'leg.R':[(226,280,10),(221,340,-6),(209,403,-13),(199,440,-25)],
    'leg.L':[(280,283,30),(281,337,37),(280,398,39),(301,429,19)],
}
bones=[('counter',(250,281,14),(250,129,14),None),('hood',(244,126,24),(239,48,20),'counter')]
parts={}
for k,pts in chain.items():
    for i,(a,c) in enumerate(zip(pts,pts[1:])):
        n=f'{k}.{i}';parts[n]=np.array([a,c]);bones.append((n,a,c,'counter' if i==0 else f'{k}.{i-1}'))
bells=[(235,131,-9,29),(261,131,-9,28),(285,131,-8,26),
       (240,178,-13,34),(289,178,-12,33),
       (240,233,-16,38),(267,233,-17,37),(293,233,-15,37)]
for i,(x,y,z,s) in enumerate(bells):
    bones.append((f'price.{i}',(x,y,z),(x,y+s+4,z),'counter'))
bones.append(('memory',(265,226,-13),(265,186,-13),'counter'))
pendants=[(167,223,-36,76,'arm.R.1'),(180,212,-25,49,'arm.R.0'),(218,281,-17,52,'counter'),(245,285,-17,81,'counter'),(273,284,-16,68,'counter'),(305,283,-4,60,'counter')]
for i,(x,y,z,size,parent) in enumerate(pendants):bones.append((f'chain.{i}',(x,y,z),(x,y+size,z),parent))
b.addbones(bones)
parts={'counter':np.array([(248,277,10),(246,135,18)]),'hood':np.array([(241,111,19),(239,45,20)]),**parts}
labels=list(parts);dist=[]
for n,(a,c) in parts.items():
    v=(c-a)*[1,1,.18];delta=(coords-a)*[1,1,.18];t=np.clip(delta@v/(v@v),0,1)
    ds=np.linalg.norm(delta-t[:,None]*v,axis=1)
    if n=='counter':ds-=9
    if n.startswith('leg'):ds+=np.maximum(0,282-coords[:,1])*1.5
    dist.append(ds)
weights=[]
for row in np.stack(dist,axis=1):
    inds=np.argsort(row)[:3];ww=np.exp(-(row[inds]-row[inds[0]])/4);weights.append({labels[i]:p/ww.sum() for i,p in zip(inds,ww)})
b.bind(m,weights)
brass=b.mat('Umber engraved bronze',(.124,.086,.043),.70,.53);high=b.mat('Worn chased edges',(.216,.145,.064),.72,.48)
husk=b.mat('Dry corded knuckles',(.085,.068,.046),.27,.71)
shade=b.mat('Oxidised tray interiors',(.063,.057,.041),.59,.65)
glow=b.mat('Remembered amber',(.50,.21,.043),.56,.40)
g=glow.node_tree.nodes.get('Principled BSDF');g.inputs['Emission Color'].default_value=(.47,.14,.022,1);g.inputs['Emission Strength'].default_value=.33
pic=bpy.data.images.load(str(work/'GAME'/next(r['concept'] for r in json.loads((work/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/echo_sutler')));pic.pack()
engraved=b.mat('Trade bell illustrated patina',(.23,.18,.11),.47,.59)
t=engraved.node_tree.nodes.new('ShaderNodeTexImage');t.image=pic;engraved.node_tree.links.new(t.outputs['Color'],engraved.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def tube(name,points,r,mat,bone,sides=10):return b.tube(name,points,r,mat,bone,sides=sides)
for y in [129,175,230,282]:
    left=217;right=294+(y-129)*.058;front=-18-(y-129)*.04;back=24
    vs=[];faces=[];N=8
    for dy,off in [(-2.5,-1),(-1.5,0),(1.5,0),(2.6,-1.3)]:
        rect=[(left-off+2,front-off),(right+off-2,front-off),(right+off,front-off+2),(right+off,back+off-2),(right+off-2,back+off),(left-off+2,back+off),(left-off,back+off-2),(left-off,front-off+2)]
        vs.extend(b.at(x,y+dy,z) for x,z in rect)
    for j in range(3):
        for i in range(N):faces.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    faces.extend([tuple(range(N-1,-1,-1)),tuple(range(3*N,4*N))]);b.mesh('Bevelled memory shelf',vs,faces,shade,'counter')
    tube('Worn shelf nosing',[(left,y,front),(right,y,front)],[1.45,1.45],high,'counter')
for x,dx in [(217,-2),(293,9)]:
    for z in [-17,22]:
        tube('Frame upright',[(x,127,z),(x+dx*.3,178,z),(x+dx*.65,230,z),(x+dx,284,z-3)],[2.8,2.4,2.5,3.2],brass,'counter')
for i,(x,y,z,size) in enumerate(bells):
    key=f'price.{i}';h=size*.68;top=y+size-h+1
    # Each bell has an arched hanger and a wall returning up inside its mouth.
    loop=[(x+2*math.cos(k*math.tau/18),y+5+3.7*math.sin(k*math.tau/18),z) for k in range(18)]
    b.tube('Price bell hanger',loop,[.65]*18,high,key,True,6)
    tube('Bell suspension',[(x,y+1,z),(x,y+4,z),(x,top+1,z)],[.75,.62,.76],brass,key)
    profile=[(0,.045),(.1,.16),(.22,.21),(.42,.23),(.78,.30),(.91,.34),(.97,.40),(1,.415),(1.015,.387),(.94,.35),(.81,.28),(.4,.195),(.16,.11)]
    vs=[];uv=[];faces=[];N=40
    for pct,r in profile:
        for j in range(N):
            a=math.tau*j/N;vs.append(b.at(x+math.sin(a)*r*h,top+h*pct,z-math.cos(a)*r*h))
            uv.append(((143+math.sin(a)*r*19)/293,1-(166+pct*19)/440))
    for j in range(len(profile)-1):
        for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    ob=b.mesh('Hanging bronze price bell',vs,faces,engraved,key);layer=ob.data.uv_layers.new()
    for lp in ob.data.loops:layer.data[lp.index].uv=uv[lp.vertex_index]
    rim=[(x+math.sin(a)*h*.41,top+h,z-math.cos(a)*h*.41) for a in np.arange(40)*math.tau/40]
    b.tube('Worn soundbow',rim,[.54]*40,high,key,True,6)
    if i!=7:tube('Trade clapper',[(x,top+h*.43,z),(x,top+h*.91,z),(x,top+h*1.04,z),(x,top+h*1.10,z)],[.65,.65,1.55,.75],brass,key)
# Small three-dimensional memory figure on the central shelf.
for name,pts,r in [
 ('Head',[(265,187,-13),(265,190,-13),(265,194,-13)],[1.7,2.6,1.7]),
 ('Coat',[(265,194,-13),(265,198,-13),(265,206,-13),(265,213,-13)],[1.6,3.4,2,3.0])]:
    tube(name,pts,r,glow,'memory')
for s in [-1,1]:
    tube('Arms',[(265+s*2,198,-13),(265+s*4.7,204,-14),(265+s*5.3,209,-15)],[1.1,.85,.65],glow,'memory')
    tube('Legs',[(265+s*1.3,212,-13),(265+s*2,218,-13),(265+s*2.6,225,-14)],[1.4,1,.75],glow,'memory')
for key in ['arm.L','arm.R']:
    wrist=np.array(chain[key][2]);tip=np.array(chain[key][3]);d=tip-wrist
    tube('Cuffed palm',[wrist-d*.24,wrist,wrist+d*.6,tip],[5,5.7,5,3.2],husk,key+'.2')
    for i in range(5):
        root=tip+np.array([(i-2)*2.,-abs(i-2)*1.4,(2-i)*.65])
        bend=root+d*.3+np.array([(i-2)*1.32,3,-1.9]);end=bend+d*.28+np.array([(i-2)*.6,2,-2.8])
        tube('Tapering jointed digit',[root,bend,end,end+[-.5,2.5,-2]],[1.5,1.4,.98,.22],husk,key+'.2',8)
for i,(x,y,z,size,parent) in enumerate(pendants):
    n=f'chain.{i}';tube('Fine ledger chain',[(x,y,z),(x+1,y+size*.5,z),(x+1,y+size,z)],[.60,.53,.50],brass,n,6)
    tube('Pendant weight',[(x+1,y+size-1,z),(x+1,y+size+2,z),(x+1,y+size+3.4,z)],[.85,2.15,1.9],high,n,10)
def openings():
    scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for x,y in [(247,144),(273,145),(227,197),(250,207),(280,204),(253,248),(282,252)]:
        hit,*_=scene.ray_cast(dg,b.at(x,y,-170),Vector((0,1,0)))
        assert not hit,(x,y)
    return {'open shelf bays':7,'price bells':8,'empty price bell':'price.7'}
b.combine_fittings()
b.export([(n,n,'counter',0) for n in ['hood',*[n for n in parts if n.startswith(('arm','leg'))],*[f'price.{i}' for i in range(8)],'memory',*[f'chain.{i}' for i in range(6)]]],openings)
