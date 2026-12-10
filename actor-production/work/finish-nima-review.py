"""Assemble the Nima comparison and retain a reference mask for the apparatus."""
from PIL import Image,ImageChops,ImageDraw
from pathlib import Path
import json,shutil,subprocess,io
w=Path(__file__).resolve().parent;out=w.parent/'outputs'
d=w/'actor-drafts/cast/nima_sorn_keeper_of_one_shadow'
art=Image.open(w/'GAME/assets/characters/npcs/remaining-hands/nima-sorn-keeper-of-one-shadow-v1.png').convert('RGBA')
mask=Image.open(d/'body-cutout.png').getchannel('A')
draw=ImageDraw.Draw(mask)
def pts(points):return [(round(x*mask.width/240),round(y*mask.height/360)) for x,y in points]
draw.polygon(pts([(40,44),(72,19),(96,8),(121,9),(189,21),(224,31),(224,34),(194,46),(164,67),(133,60),(95,47),(45,47)]),fill=255)
draw.polygon(pts([(125,92),(180,92),(185,195),(135,195)]),fill=255)
for points in [[(42,44),(58,87),(55,117)],[(95,11),(60,87),(57,119)],[(124,47),(122,90),(181,89),(177,59)],[(134,198),(186,198)]]:
 draw.line(pts(points),fill=255,width=round(mask.width/155))
art=art.resize(mask.size,Image.Resampling.LANCZOS);art.putalpha(mask);art.save(d/'full-reference-mask.png')
authored=d/'nima-sorn-keeper-of-one-shadow-authored.glb'
src=Image.open(w/'GAME/assets/characters/npcs/remaining-hands/nima-sorn-keeper-of-one-shadow-v1.png')
sheet=Image.new('RGB',(1008,278),'#29282a');draw=ImageDraw.Draw(sheet)
repo=w/'GAME'
path='actor-production/work/actor-drafts/cast/nima_sorn_keeper_of_one_shadow/individual-design-views/front.png'
original_blob=subprocess.check_output(['git','show','492cce1:'+path],cwd=repo)
first_render=subprocess.check_output(['git','lfs','smudge'],cwd=repo,input=original_blob) if original_blob.startswith(b'version ') else original_blob
views=[('Concept',src),('First pass',Image.open(io.BytesIO(first_render)))]+[(v.capitalize(),Image.open(d/'canopy-views'/(v+'.png'))) for v in ['front','side','rear','combat']]
for i,(name,im) in enumerate(views):
 im=im.convert('RGB')
 if i:
  delta=ImageChops.difference(Image.new('RGB',im.size,im.getpixel((0,0))),im)
  im=im.crop(delta.convert('L').point(lambda v:255 if v>16 else 0).getbbox())
 im.thumbnail((162,240));sheet.paste(im,(168*i+(168-im.width)//2,(244-im.height)//2))
 draw.text((168*i+9,252),name,fill='white')
sheet.save(out/'nima-sorn-canopy-study.png')
shutil.copyfile(authored,out/'nima-sorn-canopy-rig.glb')
# Publish the reviewed front, side, rear and combat views to the local roster.
target=d/'individual-design-views'
for v in ['front','side','rear','combat']:shutil.copyfile(d/'canopy-views'/(v+'.png'),target/(v+'.png'))
(target/'review-source.json').write_text(json.dumps([authored.name,authored.stat().st_size,authored.stat().st_mtime_ns]))
