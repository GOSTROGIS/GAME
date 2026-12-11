"""Author individual bone volumes, joint bindings and measured movement for the ossuary forms."""
from pathlib import Path
import sys,math,bpy,numpy as np,json,runpy
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
W,H=(480,320) if slug=='heel_crab' else (320,480)
r=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
def textured(name,path,rough,metal):
    mat=b.mat(name,(.25,.21,.15),metal,rough);tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path));tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);return mat
paint=textured('Illustrated porous bone',w/'GAME'/r['concept'],.68,.16)
enamel=textured('Worn enamel grain',b.out/'enamel-grain.png',.47,.16)
root=b.mat('Cementum and old marrow',(.112,.085,.047),.12,.69)
jointmat=b.mat('Recessed dry socket',(.051,.041,.029),.09,.81)
ivory=b.mat('Worn occlusal edge',(.35,.29,.19),.16,.48)
powder=b.mat('Oldest print in pale dust',(.50,.48,.42),.06,.89)
def uv(o):
    xy=b.xy(b.coords(o));layer=o.data.uv_layers.new(name='Source projection')
    for lp in o.data.loops:
        x,y=xy[lp.vertex_index];layer.data[lp.index].uv=(x/W,1-y/H)
def grain_uv(o):
    layer=o.data.uv_layers.new(name='Enamel grain');xyz=b.coords(o)
    for lp in o.data.loops:
        x,y,z=xyz[lp.vertex_index];layer.data[lp.index].uv=(x*4+y*1.7,z*4-y*.8)
def rod(name,p,r,mat,key,N=10):
    o=b.tube(name,p,r,mat,key,sides=N)
    if mat==paint:uv(o)
    elif mat==enamel:grain_uv(o)
    return o
def norm(v):return v/max(np.linalg.norm(v),1e-8)
def tooth(name,a,c,width,depth,kind,mat,bn,lean=.0):
    a=np.array(a,float);c=np.array(c,float);t=norm(c-a)
    side=norm(np.cross(t,[0.,0.,1.] if abs(t[2])<.87 else [1.,0.,0.]));up=norm(np.cross(t,side))
    levels={'molar':[(0,.46),(.08,.74),(.27,.94),(.59,1),(.88,.94),(.99,.69),(1,.15)],
            'fang':[(0,.38),(.08,.78),(.24,1),(.46,.89),(.71,.62),(.91,.31),(1,.045)],
            'incisor':[(0,.38),(.18,.60),(.43,.78),(.66,1),(.88,.95),(.97,.70),(1,.08)],
            'knuckle':[(0,.44),(.09,.86),(.20,1),(.36,.77),(.65,.64),(.84,.91),(.94,.85),(1,.49)]}[kind]
    N=12;vs=[];fs=[]
    for h,rr in levels:
        center=a+(c-a)*h+up*lean*math.sin(math.pi*h)
        for j in range(N):
            ang=j*math.tau/N;ridge=1+.047*math.sin(3*ang+.8)+.034*math.cos(4*ang)
            xx=math.cos(ang);yy=math.sin(ang)
            if kind=='molar':xx=np.sign(xx)*abs(xx)**.67;yy=np.sign(yy)*abs(yy)**.67
            vs.append(b.at(*(center+rr*ridge*(width*side*xx+depth*up*yy))))
    for j in range(len(levels)-1):
        for k in range(N):
            q=j*N+k;p=j*N+(k+1)%N;fs.append((q,p,p+N,q+N))
    fs.extend([tuple(range(N-1,-1,-1)),tuple(range(len(vs)-N,len(vs)))])
    ob=b.mesh(name,vs,fs,mat,bn)
    if mat==paint:uv(ob)
    elif mat==enamel:grain_uv(ob)
    return ob
def clear(samples,need):
    sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    n=sum(not sc.ray_cast(dg,b.at(x,y,-180),Vector((0,1,0)))[0] for x,y in samples)
    assert n>=need,(slug,n,need)
    return n
bones=[];tests=[]
def bone(n,h,t,par=None):bones.append((n,h,t,par))
exec(compile((w/('ossuary-'+slug.replace('_','-')+'.py')).read_text(encoding='utf-8-sig'),slug,'exec'))
b.combine_fittings();b.export(tests,verify)
