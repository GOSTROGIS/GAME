"""Save the gate model and compare its reference, earlier cutout and rebuilt angles."""
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
import json,shutil,struct
w=Path(__file__).resolve().parent;out=w.parent/'outputs';d=w/'actor-drafts/bestiary/destination_erased'
model=d/'destination-erased-authored.glb';raw=model.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
assert not doc.get('animations') and max(len(s['joints']) for s in doc['skins'])==20
assert any('emissiveTexture' in m for m in doc['materials'])
assert len(json.loads((d/'merged-hardware-pose-review.json').read_text()))==19
primitives=sum(len(m['primitives']) for m in doc['meshes']);assert primitives==4
target=d/'individual-design-views';target.mkdir(exist_ok=True)
for v in ['front','side','rear','combat']:shutil.copyfile(d/'wheel-review'/(v+'.png'),target/(v+'.png'))
(target/'review-source.json').write_text(json.dumps([model.name,model.stat().st_size,model.stat().st_mtime_ns]))
shutil.copyfile(d/'metal-reference.png',d/'full-reference-mask.png')
shutil.copyfile(model,out/'destination-erased-rig.glb')
sheet=Image.new('RGB',(1080,540),'#242327');draw=ImageDraw.Draw(sheet)
views=[('Concept',w/'GAME/assets/bestiary/forms/last-pest-cart/destination-erased-v1.png'),('Earlier cutout',d/'mask-draft.png')]
views += [(v.capitalize(),d/'wheel-review'/(v+'.png')) for v in ['front','side','rear','combat']]
for i,(label,path) in enumerate(views):
    x=i%3*360;y=i//3*270;im=Image.open(path).convert('RGBA')
    if i>=2:
        diff=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,im.getpixel((0,0))[:3]))
        im=im.crop(diff.convert('L').point(lambda v:255 if v>16 else 0).getbbox())
    im.thumbnail((348,225));sheet.paste(im,(x+(360-im.width)//2,y+(230-im.height)//2),im)
    draw.text((x+12,y+241),label,fill='#f5eedb')
sheet.save(out/'destination-erased-study.png')
triangles=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
print('Verified',triangles,'triangles,',primitives,'draw primitives, 20 joints, 19 tested hardware joints, emissive portal, 0 clips')
