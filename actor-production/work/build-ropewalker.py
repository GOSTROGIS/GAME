"""Build the Ropewalker's open hooked rope around its preserved callused grips."""
from pathlib import Path
import json,math,runpy
import numpy as np
import bpy,bmesh
from mathutils import Vector
w=Path(__file__).resolve().parent
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,'ropewalker',True)
m=b.body
# Retain the textured, individually posed hands; the original reconstruction closed the loop.
bm=bmesh.new();bm.from_mesh(m.data)
verts=list(bm.verts);p=np.array([tuple(m.matrix_world@v.co) for v in verts])
xy=b.xy(p)
def hand(x,y):
    left=((x-203)/20)**2+((y-276)/27)**2
    right=((x-249)/22)**2+((y-275)/27)**2
    return (left<1 and x<224) or (right<1 and x>228)
bmesh.ops.delete(bm,geom=[v for v,(x,y) in zip(verts,xy) if not hand(x,y)],context='VERTS')
hide=b.mat('Dark callused palm heels',(.078,.059,.043),.08,.83)
m.data.materials.append(hide)
for face in bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)['faces']:
    face.material_index=len(m.data.materials)-1
bm.to_mesh(m.data);bm.free()
p=b.coords(m);xy=b.xy(p)
depth=(p[:,1]-b.center[1])/b.unit
def hand_z(x):
    select=(xy[:,0]<224) if x<224 else (xy[:,0]>228)
    return float(np.median(depth[select]))
lz,rz=hand_z(202),hand_z(250)
pts=np.array([(240,34,1),(239,73,2),(239,115,2),(238,165,1),(236,209,0),(233,229,1),
             (246,250,rz+4),(254,274,rz+5),(271,307,rz+12),(285,337,rz+15),
             (283,363,rz+10),(271,385,rz),(251,398,rz-8),(230,396,lz-7),(213,386,lz-11),(203,373,lz-17)],float)
anchors=[0,2,4,6,8,10,12,15]
names=['tether.high','tether.mid','knot','rope.shoulder','rope.outer','rope.turn','rope.tip']
bones=[]
for i,n in enumerate(names):bones.append((n,pts[anchors[i]],pts[anchors[i+1]],None if i==0 else names[i-1]))
bones += [('grip.R',(217,248,lz),(200,291,lz),'knot'),('grip.L',(245,250,rz),(254,293,rz),'rope.shoulder'),
          ('cup',(212,284,lz+3),(205,338,lz-14),'grip.R'),('tongue',(206,317,lz-8),(201,349,lz-19),'cup')]
for i,(x,y,z) in enumerate([(196,309,lz-2),(227,311,lz+4),(231,395,lz-6),(258,391,rz-3)]):
    bones.append((f'tassel.{i}',(x,y,z),(x,y+[34,31,41,42][i],z), 'cup' if i<2 else 'rope.tip' if i==2 else 'rope.turn'))
b.addbones(bones)
b.bind(m,[{'grip.R' if x<224 else 'grip.L':1} for x,y in xy])
fibres=[b.mat('Weather-black hemp '+str(i),c,.08,.87) for i,c in enumerate([(.044,.037,.031),(.067,.056,.041),(.083,.069,.049),(.059,.047,.034)])]
amber=b.mat('Scuffed ferrule bronze',(.151,.104,.052),.64,.54);edge=b.mat('Rim abrasion',(.235,.17,.095),.73,.46);dark=b.mat('Bell-blackened iron',(.055,.048,.034),.57,.65)
# Sample a cardinal spline through the profile. Twisted strands share smooth vertex weights.
def spline(keys,t):
    i=min(int(t),len(keys)-2);u=t-i
    a=keys[max(0,i-1)];q=keys[i];r=keys[i+1];s=keys[min(len(keys)-1,i+2)]
    return .5*((2*q)+(-a+r)*u+(2*a-5*q+4*r-s)*u*u+(-a+3*q-3*r+s)*u*u*u)
def norm(v):return v/max(np.linalg.norm(v),1e-8)
def make_fibres(keys,radii,supports,fixed=None):
    ts=np.linspace(0,len(keys)-1,round(np.linalg.norm(np.diff(keys,axis=0),axis=1).sum()/1.5)+1)
    centers=np.array([spline(keys,t) for t in ts])
    tangent=np.array([norm(v) for v in np.gradient(centers,axis=0)])
    frame=np.array([norm(np.cross(v,[0,0,1])) for v in tangent]);up=np.cross(tangent,frame)
    rad=np.interp(ts,np.arange(len(keys)),radii);ds=np.linalg.norm(np.diff(centers,axis=0,prepend=centers[:1]),axis=1)
    twist=np.cumsum(ds/(rad*3.5+1))*math.tau
    rows=[]
    for t in ts:
        if fixed:rows.append({fixed:1});continue
        i=min(len(names)-1,np.searchsorted(supports[1:],t,side='right'))
        if i>0 and t<supports[i]+.4:
            a=.5+(t-supports[i])/.8;rows.append({names[i-1]:1-a,names[i]:a})
        elif i+1<len(names) and t>supports[i+1]-.4:
            a=.5+(t-supports[i+1])/.8;rows.append({names[i]:1-a,names[i+1]:a})
        else:rows.append({names[i]:1})
    for strand in range(4):
        phase=twist+strand*math.tau/4
        n=frame*np.cos(phase)[:,None]+up*np.sin(phase)[:,None]
        c=centers+n*(rad*.48)[:,None];sides=8
        vertices=[];faces=[];weights=[]
        for j in range(len(ts)):
            for k in range(sides):
                angle=k*math.tau/sides
                offset=(frame[j]*math.cos(angle)+up[j]*math.sin(angle))*rad[j]*.55
                vertices.append(b.at(*(c[j]+offset)));weights.append(rows[j])
        for j in range(len(ts)-1):
            for k in range(sides):
                a=j*sides;q=(j+1)*sides
                faces.append((a+k,a+(k+1)%sides,q+(k+1)%sides,q+k))
        faces.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(vertices)-sides,len(vertices)))])
        b.mesh('Four-strand twisted rope',vertices,faces,fibres[strand],weights)
make_fibres(pts,[.45,2.4,3.6,4.7,6,7,9,10,10.5,11,11,12,12.5,12,11,10],anchors)
make_fibres(np.array([(234,226,1),(223,238,lz+6),(211,255,lz+6),(204,275,lz+5)],float),[6,8,8,7],None,'grip.R')
# Frayed yarn follows the braid, particularly around its severed lower end.
rng=np.random.default_rng(317)
for _ in range(340):
    t=rng.uniform(.4,14.98);cen=spline(pts,t);direction=norm(spline(pts,t+.01)-spline(pts,t-.01))
    a=norm(np.cross(direction,[0,0,1.]));q=np.cross(direction,a);angle=rng.uniform(0,math.tau)
    normal=math.cos(angle)*a+math.sin(angle)*q
    r=np.interp(t,np.arange(16),[.45,2.4,3.6,4.7,6,7,9,10,10.5,11,11,12,12.5,12,11,10])
    root=cen+normal*r*.87;length=rng.uniform(1.5,4.2)
    joint=names[min(len(names)-1,np.searchsorted(anchors[1:],t,side='right'))]
    b.tube('Loose hemp fibril',[root,root+direction*length*.55+normal*.65,root+direction*length+normal*.75],[.18,.16,.05],fibres[1],joint,sides=4)
# Bind serving coils around the throat of the splice and at the free end.
for y in range(203,229,3):
    xx=236-(y-203)*.12;r=6.3+(y-203)*.09
    ring=[(xx+r*math.cos(a),y+.8*math.sin(a),r*math.sin(a)) for a in np.arange(28)*math.tau/28]
    b.tube('Whipping cord',ring,[1.15]*28,fibres[2],'knot',True,8)
def casting(name,base,direction,profile,mat,joint):
    ax=norm(np.array(direction,float))
    a=norm(np.cross(ax,[0,0,1]));c=np.cross(ax,a);N=40;vertices=[];faces=[]
    for h,r in profile:
        for k in range(N):
            angle=k*math.tau/N;vertices.append(b.at(*(np.array(base)+h*ax+r*(a*math.cos(angle)+c*math.sin(angle)))))
    for j in range(len(profile)-1):
        for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    b.mesh(name,vertices,faces,mat,joint)
base=(218,284,lz+3);direction=(-.23,1,-.42)
casting('Hollow ringer cup',base,direction,[(0,6),(4,8),(10,10),(21,15),(38,18),(53,21),(56,22),(57,21),(55,19),(38,16),(21,12),(10,7),(8,1)],amber,'cup')
for h,r in [(10,10),(18,14),(37,18),(55,22)]:casting('Cast lip',base,direction,[(h-1,r-.5),(h,r+.7),(h+1,r)],edge,'cup')
casting('Iron tongue',base,direction,[(27,1),(49,1.7),(53,4),(56,4.8),(60,2.5),(61,.5)],dark,'tongue')
for i in range(4):
    a,c=b.bones[f'tassel.{i}'];t=c-a
    b.tube('Dangling bell cord',[a,a+t*.55,c],[.76,.70,.55],fibres[1],f'tassel.{i}',sides=8)
    casting('Small open bell',c,(0,1,0),[(0,.5),(1,.9),(3,2.2),(6,3),(7,3.4),(7,2.8),(4,1.4),(2,.5)],amber,f'tassel.{i}')
def gap():
    from mathutils import Vector
    scene=bpy.context.scene
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for xy in [(251,350),(252,367),(243,377)]:
        hit,*_=scene.ray_cast(dg,b.at(*xy,-180),Vector((0,1,0)))
        assert not hit,xy
    return {'clear central rays':3}
b.combine_fittings()
b.export([(n,n,'tether.high',0) for n in [*names[1:],'grip.R','grip.L','cup','tongue',*[f'tassel.{i}' for i in range(4)]]],gap)
