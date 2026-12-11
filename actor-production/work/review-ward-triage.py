from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
w=Path('work');G=w/'GAME';rows=json.load(open(G/'assets/3d/actors/roster.json'));sheet=Image.new('RGB',(1000,740),'#14191c');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
for index,slug in enumerate(('wax_nurse','night_physician','matron_empty_beds','house_that_cares')):
 r=next(r for r in rows if r['key']=='bestiary/'+slug);x=(index%2)*500;y=(index//2)*370
 draw.text((x+8,y+6),r['name'],font=font);studio=w/'studio-queue/bestiary'/slug
 for dx,name,p in [(0,'Concept',G/r['concept']),(164,'Draft front',studio/'front.png'),(329,'Combat camera',studio/'combat.png')]:
  im=Image.open(p).convert('RGB');im.thumbnail((163,208));sheet.paste(im,(x+dx+(163-im.width)//2,y+36+(210-im.height)//2));draw.text((x+dx+5,y+246),name,font=font)
 im=Image.open(studio/'combat.png').convert('RGB');im.thumbnail((88,88));sheet.paste(im,(x+208,y+274));draw.text((x+9,y+298),'88 px combat preview',font=font)
sheet.save('outputs/shuttered-ward-triage.jpg',quality=95)
