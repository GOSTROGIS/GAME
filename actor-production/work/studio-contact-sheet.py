"""Make a visual audit sheet from canonical paintings and corresponding approved camera angles."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,sys
w=Path(__file__).resolve().parent;g=w/'GAME'
roster={r['key']:r for r in json.loads((g/'assets/3d/actors/roster.json').read_text())}
destination=Path(sys.argv[1]); keys=sys.argv[2:]
sheet=Image.new('RGB',(1200,240*len(keys)+28),'#191b1c');draw=ImageDraw.Draw(sheet)
ft=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',18)
for i,t in enumerate(['Concept','Studio front','Studio side','Studio rear','Combat camera']):draw.text((i*240+8,4),t,font=ft)
for i,key in enumerate(keys):
 r=roster[key];group,slug=key.split('/');d=w/'actor-drafts'/key;p=w/'studio-queue'/key
 if not (p/'polish-source.json').is_file(): p=w/'polished-renders'/slug
 assert set(json.loads((p/'polish-source.json').read_text())['views'])=={'front','side','rear','combat'}
 draw.text((8,28+240*i),r['name'],font=ft)
 for j,src in enumerate([g/r['concept'] if r['concept'] else d/'concept-candidate.png',*[p/(v+'.png') for v in ['front','side','rear','combat']]]):
  with Image.open(src) as im:
   if j:assert im.size==(480,480)
   im.thumbnail((238,212))
   sheet.paste(im,((j*240)+(240-im.width)//2,50+i*240+(212-im.height)//2))
destination.parent.mkdir(exist_ok=True,parents=True)
sheet.save(destination,quality=93)
print(len(keys),'concepts and',len(keys)*4,'renders decoded')
