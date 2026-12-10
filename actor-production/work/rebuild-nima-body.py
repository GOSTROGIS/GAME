"""Extract the connected body and prepare Nima's original screen artwork."""
from pathlib import Path
import json,runpy
import numpy as np,trimesh
from PIL import Image
w=Path(__file__).resolve().parent
d=w/'actor-drafts/cast/nima_sorn_keeper_of_one_shadow'
source=w/'GAME/assets/characters/npcs/remaining-hands/nima-sorn-keeper-of-one-shadow-v1.png'
im=Image.open(d/'mask-draft.png').convert('RGBA')
a=np.array(im);h,b=a.shape[:2]
def bounds(data):
    y,x=np.where(data[:,:,3]>127)
    return [int(x.min()),int(y.min()),int(x.max()),int(y.max())]
original=bounds(a)
a[:int(.148*h),:,3]=0
a[:,int(.64*b):,3]=0
a[:int(.263*h),:int(.30*b),3]=0
Image.fromarray(a).save(d/'body-cutout.png')
(d/'body-reference-bounds.json').write_text(json.dumps(dict(original=original,body=bounds(a),size=[b,h])))
mesh=trimesh.load(d/'mesh.glb',force='mesh')
main=max(mesh.split(only_watertight=False),key=lambda c:len(c.faces))
main.export(d/'body-rebuilt.glb')
runpy.run_path(str(w/'bake-actor-concept.py'))['bake'](d/'body-rebuilt.glb',d/'body-cutout.png',d/'body-textured.glb')
# The right edge of the original screen is slightly slanted.
art=Image.open(source).convert('RGB')
corners=[(127,94),(139,192),(182,191),(178,94)]
quad=tuple(c*sz/base for pt in corners for c,sz,base in zip(pt,art.size,(240,360)))
panel=art.transform((320,560),Image.Transform.QUAD,quad,Image.Resampling.BICUBIC)
# Lift the linen midtones so the painted figure stays legible at combat distance.
panel.point([min(255,round(v + 42*min(1,max(0,(v-12)/22)))) for v in range(256)]*3).save(d/'shadow-screen.png')
