"""Unwrap the Drawerling lid and clean duplicate hardware from the projected cabinet material."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import json
w=Path(__file__).resolve().parent;out=w/'polished-renders/drawerling'
row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/drawerling')
im=Image.open(w/'GAME'/row['concept']).convert('RGB').resize((1440,960),Image.Resampling.LANCZOS)
# The independent modeled knob and papers supply these details on the moving drawer.
mask=Image.new('L',im.size);dr=ImageDraw.Draw(mask);dr.ellipse((317*3,139*3,343*3,166*3),fill=255)
shift=Image.new('RGB',im.size);shift.paste(im,(31*3,-3*3));im.paste(shift,(0,0),mask.filter(ImageFilter.GaussianBlur(4)))
dr=ImageDraw.Draw(im);dr.polygon([(x*3,y*3) for x,y in [(237,126),(398,108),(398,121),(237,139)]],fill=(15,12,10))
im.save(out/'cabinet-surface.jpg',quality=96)
coords=[(87,79),(209,94),(390,81),(281,67)]
lid=im.transform((720,380),Image.Transform.QUAD,tuple(c*3 for p in coords for c in p),Image.Resampling.BICUBIC)
lid.save(out/'lid-wood.jpg',quality=96)
