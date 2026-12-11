from pathlib import Path
import csv,json,re
from PIL import Image,ImageDraw,ImageFont
w=Path('work');g=w/'GAME';p=w/'remaining-art-review';p.mkdir(exist_ok=True);rows=list(csv.DictReader(open('outputs/bestiary-production-status.csv',encoding='utf-8-sig')));canon={a['key']:a for a in json.load(open(g/'assets/3d/actors/roster.json'))};groups={}
for r in rows:
 if not r['Exported rig'].startswith('Needs'):continue
 slug=r['Public profile'].split('/')[-2];groups.setdefault(r['Family'],[]).append(slug)
for fam,slugs in groups.items():
 print(fam,slugs)
 for start in range(0,len(slugs),5):
  batch=slugs[start:start+5];canvas=Image.new('RGB',(860,169*len(batch)),'#242424');d=ImageDraw.Draw(canvas)
  for j,k in enumerate(batch):
   ro=canon['bestiary/'+k];root=w/'studio-queue/bestiary'/k
   for i,file in enumerate([g/ro['concept'],root/'front.png',root/'side.png',root/'combat.png']):
    im=Image.open(file).convert('RGB');im.thumbnail((211,146));canvas.paste(im,(i*215+(215-im.width)//2,j*169+20+(146-im.height)//2))
   d.text((5,j*169+2),k,fill='#fff4cc')
  canvas.save(p/f'{fam}-{start}.jpg',quality=88)
