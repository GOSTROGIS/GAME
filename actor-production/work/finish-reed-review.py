from pathlib import Path
import json,struct,shutil
from PIL import Image,ImageDraw,ImageChops
w=Path(__file__).resolve().parent;out=w.parent/'outputs';repo=w/'GAME'
records=json.loads((repo/'assets/3d/actors/roster.json').read_text())
sheet=Image.new('RGB',(1240,580),'#272529');draw=ImageDraw.Draw(sheet)
for row,slug in enumerate(['charm_mite','knot_leg_magus']):
 r=next(r for r in records if r['key'].endswith('/'+slug));d=w/'actor-drafts'/r['key']
 model=d/(slug.replace('_','-')+'-authored.glb');raw=model.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
 doc=json.loads(raw[20:20+n]);assert not doc.get('animations')
 expected=14 if row==0 else 16
 assert len(doc['skins'][0]['joints'])==expected
 draw.text((9,row*290+4),r['name'],fill='#f2e8ce')
 views=[('Concept',repo/r['concept']),('Earlier cutout',d/'mask-draft.png'),('Rebuilt front',d/'reed-rest/front.png')]+[(v.capitalize()+' in step',d/'reed-step'/(v+'.png')) for v in ['side','rear','combat']]
 for j,(title,path) in enumerate(views):
  im=Image.open(path).convert('RGBA')
  if j>1:
   delta=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,im.getpixel((0,0))[:3]))
   im=im.crop(delta.convert('L').point(lambda v:255 if v>16 else 0).getbbox())
  im.thumbnail((192,225))
  sheet.paste(im,(j*205+(205-im.width)//2,row*290+24+(225-im.height)//2),im)
  draw.text((j*205+10,row*290+258),title,fill='white')
 target=d/'individual-design-views';target.mkdir(exist_ok=True)
 for v in ['front','side','rear','combat']:shutil.copyfile(d/'reed-rest'/(v+'.png'),target/(v+'.png'))
 (target/'review-source.json').write_text(json.dumps([model.name,model.stat().st_size,model.stat().st_mtime_ns]))
 shutil.copyfile(d/'metal-reference.png',d/'full-reference-mask.png');shutil.copyfile(model,out/(slug.replace('_','-')+'-rig.glb'))
 print(r['name'],expected,'joints, zero clips')
sheet.save(out/'reed-coven-pose-study.png')
