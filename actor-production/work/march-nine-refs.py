from pathlib import Path
from PIL import Image,ImageDraw
import json
w=Path('work');a=['armistice_giant','bannerless_scout','captain_ninth_blank','command_leech','marshal_vesk_unreported','receipt_soldier','sealed_sapper','trench_waif','wax_seal_archer']
r=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text());sheet=Image.new('RGB',(1000,1710));d=ImageDraw.Draw(sheet)
for i,k in enumerate(a):
 q=next(x for x in r if x['key']=='bestiary/'+k);im=Image.open(w/'GAME'/q['concept']).convert('RGBA');bg=Image.new('RGB',im.size);bg.paste(im,mask=im.getchannel('A'));sz=(600,400) if im.width>im.height else (433,650);bg=bg.resize(sz);bg.save(w/(k+'-ref.jpg'));bg.thumbnail((290,165));sheet.paste(bg,(0,i*190));d.text((5,i*190+165),k)
 for n,v in enumerate(('front','combat','side','rear')):
  path=w/'studio-queue/bestiary'/k/(v+'.png')
  if path.exists():
   p=Image.open(path);p.thumbnail((165,165));sheet.paste(p,(300+n*172,i*190))
 print(k,sz)
sheet.save(w/'march-nine-comparison.jpg')


