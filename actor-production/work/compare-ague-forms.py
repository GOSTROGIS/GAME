from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
w=Path('work');rows=json.load(open(w/'GAME/assets/3d/actors/roster.json'))
for actor in ('eastmost_penitent','destination_without_land'):
 p=w/'polished-renders'/actor;row=next(r for r in rows if r['key']=='bestiary/'+actor);sheet=Image.new('RGB',(1250,305),'#16181a');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',17)
 for j,(name,file) in enumerate([('Illustration',w/'GAME'/row['concept'])]+[(v.title(),p/(v+'.png')) for v in ('front','side','rear','combat')]):
  im=Image.open(file).convert('RGB');im.thumbnail((247,253));sheet.paste(im,(j*250+(250-im.width)//2,32+(260-im.height)//2));d.text((j*250+7,7),name,font=font)
 sheet.save('outputs/'+actor.replace('_','-')+'-studio-review.jpg',quality=95)

