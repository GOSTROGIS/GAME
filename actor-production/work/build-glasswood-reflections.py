"""Build and exercise the two reflective Glasswood forms from the canonical illustrations."""
from pathlib import Path
import bpy,sys,math,json,numpy as np,runpy
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
def image_mat(name,path,metal,rough):
    mat=b.mat(name,(.13,.11,.12),metal,rough);tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path));tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);return mat
paint=image_mat('Glasswood illustration',w/'GAME'/row['concept'],.47,.41)
gold=b.mat('Gilt bark',(.213,.138,.061),.67,.44)
onyx=b.mat('Fractured obsidian',(.033,.023,.044),.58,.39)
dark=b.mat('Wound in the light',(.009,.008,.012),.56,.50)
edge=b.mat('Cool fractured edge',(.097,.096,.12),.57,.40)
def uv(ob,xy=None):
    pts=b.xy(b.coords(ob)) if xy is None else xy
    layer=ob.data.uv_layers.new(name='Reference')
    for lp in ob.data.loops:
        x,y=pts[lp.vertex_index];layer.data[lp.index].uv=(x/480,1-y/320)
def rod(name,path,radii,mat,key,sides=10):
    o=b.tube(name,path,radii,mat,key,sides=sides)
    if mat==paint:uv(o)
    return o
def ellip(name,center,radii,mat,key):
    vs=[];fs=[];N=24
    for k in range(15):
        t=math.pi*(k+.01)/14.02
        for j in range(N):
            a=j*math.tau/N;vs.append(b.at(*(np.array(center)+radii*np.array([math.sin(t)*math.cos(a),-math.cos(t),math.sin(t)*math.sin(a)]))))
    for k in range(14):
        for j in range(N):a=k*N+j;c=k*N+(j+1)%N;fs.append((a,c,c+N,a+N))
    ob=b.mesh(name,vs,fs,mat,key)
    if mat==paint:uv(ob)
    return ob
bones=[];tests=[]
def bone(n,h,t,parent=None):bones.append((n,h,t,parent))
exec(compile((w/('grove-'+slug.replace('_','-')+'.py')).read_text(encoding='utf-8-sig'),slug,'exec'))
b.combine_fittings();b.export(tests,verify)
