"""Bake the two opposing rest-pose shadows as a separate removable ground effect."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import trimesh

folder=Path(__file__).resolve().parent/'actor-drafts/cast/solenne_marrow_child_of_both_skies'
body=next(iter(trimesh.load(folder/'mesh.glb').geometry.values()))
pos=body.vertices
height=np.ptp(pos[:,1])
floor=pos[:,1].min()
center=(pos.max(0)+pos.min(0))/2
size=1024
extent=height*1.05
def project(positions,angle):
    # glTF Y is up. Positive Z points toward the source camera.
    h=positions[:,1]-floor
    x=(positions[:,0]-center[0]+angle*h)/extent
    z=(positions[:,2]-center[2]-.55*h)/extent
    return np.column_stack([(x*.5+.5)*size,(z*.5+.5)*size])
dark=Image.new('L',(size,size))
draw=ImageDraw.Draw(dark)
verts=project(pos,.79)
for face in body.faces:
    draw.polygon(verts[face].ravel().tolist(),fill=100)
dark=dark.filter(ImageFilter.GaussianBlur(4))
# Use fitted anatomical landmarks to draw the pale shadow inside the other projection.
import json
joints=np.array(json.loads((folder/'landmarks.json').read_text()))
def joint(i):
    u,v=joints[i,:2]
    x=pos[:,0].min()+u*np.ptp(pos[:,0])
    y=pos[:,1].max()-v*height
    nearest=np.argpartition((pos[:,0]-x)**2+(pos[:,1]-y)**2,64)[:64]
    return np.array([x,y,np.median(pos[nearest,2])])
pale=Image.new('L',(size,size))
pen=ImageDraw.Draw(pale)
def trace(points,width):
    pts=project(np.array(points),-.77)
    pen.line([tuple(v) for v in pts],fill=133,width=width,joint='curve')
for side in (0,1):
    for chain,w in [([11,13,15,19],4),([23,25,27,31],6)]:
        trace([joint(i+side) for i in chain],w)
pelvis=(joint(23)+joint(24))/2
shoulders=(joint(11)+joint(12))/2
ears=(joint(7)+joint(8))/2
trace([pelvis,shoulders,ears],5)
trace([joint(23),pelvis+[0,-.04*height,0],joint(24),joint(23)],5)
trace([joint(11),shoulders,joint(12)],4)
for n in range(7):
    point=shoulders*(1-n*.066)+pelvis*(n*.066)
    spread=(joint(11)-joint(12))*(.45-.018*n)
    trace([point-spread,point+[0,-.025*height,0],point+spread],3)
cx,cy=project(np.array([ears]),-.77)[0]
pen.ellipse((cx-11,cy-13,cx+11,cy+12),fill=125)
pale=pale.filter(ImageFilter.GaussianBlur(1.5))
rgba=Image.new('RGBA',(size,size),(20,18,26,0))
rgba.putalpha(dark)
overlay=Image.new('RGBA',(size,size),(218,219,210,0));overlay.putalpha(pale)
rgba=Image.alpha_composite(rgba,overlay)
corners=[[center[0]+sx*extent,floor+.0005*height,center[2]+sz*extent] for sx,sz in [(-1,-1),(-1,1),(1,1),(1,-1)]]
mat=trimesh.visual.material.PBRMaterial(name='Opposing shadows (rest pose)',baseColorTexture=rgba,alphaMode='BLEND',metallicFactor=0,roughnessFactor=1,doubleSided=True)
patch=trimesh.Trimesh(vertices=corners,faces=[[0,1,2],[0,2,3]],visual=trimesh.visual.TextureVisuals(uv=[[0,1],[0,0],[1,0],[1,1]],material=mat),process=False)
patch.export(folder/'two-shadows-rest-effect.glb')
rgba.save(folder/'two-shadows-rest-effect.png')
print('Built separate rest-pose effect from the body silhouette and fitted joints')
