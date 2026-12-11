"""Separate the Clapper Squire's swinging bronze assembly and fit its plated limbs."""
from pathlib import Path
import math
import runpy
import bpy
import bmesh
import numpy as np
from mathutils import Vector

work = Path(__file__).resolve().parent
actor = runpy.run_path(str(work / 'ward-prop-base.py'))['Ward'](work, 'clapper_squire', True)
body = actor.body
# Positions in the square orthographic studio view, with positive depth behind the figure.
chains = {
    'arm.R': [(183,135,47),(160,181,15),(166,197,4),(224,220,-2)],
    'arm.L': [(270,138,81),(299,180,54),(317,201,39),(284,226,9)],
    'leg.R': [(195,233,42),(166,316,13),(147,385,-7),(119,434,-43)],
    'leg.L': [(280,236,69),(309,316,35),(327,388,0),(356,435,-32)],
}
bones = [('case',(235,235,60),(234,126,66),None),('helmet',(234,129,65),(229,50,60),'case'),
         ('suspension',(235,151,31),(246,213,-1),'case'),
         ('hammer',(246,213,-1),(287,385,-79),'suspension'),
         ('striker',(285,370,-75),(294,423,-97),'hammer')]
parts = {}
for chain,points in chains.items():
    parent = 'case'
    for i,(start,end) in enumerate(zip(points,points[1:])):
        name = chain+'.'+str(i)
        bones.append((name,start,end,parent))
        parts[name] = (np.array(start),np.array(end))
        parent = name
actor.addbones(bones)

bm=bmesh.new()
bm.from_mesh(body.data)
verts=list(bm.verts)
points=np.array([tuple(body.matrix_world@v.co) for v in verts])
xy=actor.xy(points)
depth=(points[:,1]-actor.center[1])/actor.unit
remove=[]
for v,(x,y),z in zip(verts,xy,depth):
    if y<151 or y>435:continue
    center=np.interp(y,[151,214,300,369,427],[235,246,267,283,294])
    width=np.interp(y,[151,207,243,292,335,359,379,391,404,421,435],[8,11,17,16,23,40,62,63,33,18,4])
    if y<235:
        cut=abs(x-center)<width and z<53-(y-151)*.33
    else:
        # The source joins the hammer to the inner right shin. Keep the leg's rear surface.
        keep_leg=x>np.interp(y,[235,313,382,435],[266,291,312,337]) and z>np.interp(y,[235,313,382,435],[26,4,-40,-62])
        cut=abs(x-center)<width+4 and not keep_leg
        if 242<y<309 and 216<x<center+4 and x>218+(y-242)*.50:cut=True
    if cut:remove.append(v)
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(body.data)
bm.free()
p=actor.coords(body)
position=np.column_stack((actor.xy(p),(p[:,1]-actor.center[1])/actor.unit))
# Smooth transitions at armour junctions while keeping the two legs and the helmet separate.
labels=['case','helmet',*parts]
dist=[]
segments={'case':(np.array([234,222,58]),np.array([235,131,61])),
          'helmet':(np.array([235,111,58]),np.array([229,46,60])),**parts}
scale=np.array([1.,1.,.18])
for label in labels:
    start,end=segments[label]
    vec=(end-start)*scale
    delta=(position-start)*scale
    t=np.clip(delta@vec/(vec@vec),0,1)
    distance=np.linalg.norm(delta-t[:,None]*vec,axis=1)
    if label.startswith('leg'):distance+=np.clip(231-position[:,1],0,100)*1.7
    if label.startswith('arm'):distance+=np.clip(position[:,1]-234,0,100)*1.7
    if label=='case':distance-=6
    dist.append(distance)
dist=np.stack(dist,axis=1)
weights=[]
for row in dist:
    choice=np.argsort(row)[:3];weight=np.exp(-(row[choice]-row[choice[0]])/3.5)
    weights.append({labels[i]:v/weight.sum() for i,v in zip(choice,weight)})
actor.bind(body,weights)

brass=actor.mat('Worn bell bronze',(.255,.155,.065),.78,.43)
dark=actor.mat('Deep oxidised bronze',(.078,.058,.033),.76,.52)
high=actor.mat('Polished rim',(.37,.235,.094),.81,.36)
patina=actor.mat('Olive patina',(.113,.121,.071),.55,.58)
# A common tilted axis keeps the clapper, cast bell and collar concentric.
start=np.array([235.,151.,31.])
step=np.array([59.,272.,-128.])
axis=step/np.linalg.norm(step)
right=np.cross(axis,[0.,0.,1.]);right/=np.linalg.norm(right)
cross=np.cross(axis,right)
def ringpoint(y,radius,angle):
    center=start+step*((y-start[1])/step[1])
    return center+radius*(right*math.cos(angle)+cross*math.sin(angle))
def lathe(name,profile,material,bone):
    sides=64
    vertices=[actor.at(*ringpoint(y,rad,math.tau*i/sides)) for y,rad in profile for i in range(sides)]
    faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(len(profile)-1) for i in range(sides)]
    return actor.mesh(name,vertices,faces,material,bone)
lathe('Leather pinned upper link',[(149,3),(151,7),(160,7),(164,6),(203,7),(215,9),(218,6)],dark,'suspension')
lathe('Tapered cast shank',[(211,7),(217,9),(228,9),(248,7),(291,6),(307,9),(319,12),(329,10)],brass,'hammer')
for y,r in [(162,8),(172,8),(181,8),(198,9),(218,11),(228,10),(302,9),(310,11),(321,13)]:
    lathe('Raised casting bead',[(y-1.5,r-1),(y-1,r),(y+1,r),(y+1.5,r-1)],high,'suspension' if y<210 else 'hammer')
lathe('Flared bell wall and hollow reverse',[(316,9),(325,12),(332,16),(346,20),(356,27),(365,35),(370,43),(374,53),(378,59),(380,60),(382,58),(380,52),(376,45),(368,33),(353,23),(338,13),(323,7)],brass,'hammer')
for y,r in [(332,16),(347,21),(365,36),(378,59)]:
    lathe('Gilt wear line',[(y-1,r-.5),(y-.4,r+.7),(y+.5,r+1),(y+1,r-.3)],high,'hammer')
lathe('Suspended iron tongue',[(366,4),(384,5),(390,11),(397,15),(403,14),(410,10),(414,5),(419,4),(422,5),(425,3),(425.1,.3)],dark,'striker')
for i in range(12):
    angle=math.tau*i/12
    pts=[ringpoint(y,r,angle+.035*t) for t,(y,r) in enumerate([(334,16),(343,19),(351,24),(359,30)])]
    actor.tube('Cast verdigris flute',pts,[.4,.9,.85,.3],patina,'hammer',sides=6)
tests=[(name,name,'case',0) for name in ['helmet','suspension','hammer','striker',*parts]]
actor.export(tests)
