from pathlib import Path
import csv,json,hashlib
from PIL import Image,ImageDraw,ImageFont
w=Path('work');actors=[row['Actor key'].split('/')[1] for row in csv.DictReader(open('outputs/remaining-creature-art-review.csv',encoding='utf-8-sig')) if row['Family']=='march_deserters'];assert len(set(actors))==9
im=Image.new('RGB',(1260,1191),'#141518');font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',20);draw=ImageDraw.Draw(im)
for i,k in enumerate(actors):
 d=w/'polished-renders'/k;h=hashlib.sha256(next(d.glob('*.glb')).read_bytes()).hexdigest()
 for f in ['polish-source','webgl-pose-review','encounter-pose-review']:assert json.loads((d/(f+'.json')).read_text())['sha256']==h
 assert (d/'source'/(k+'-anatomy.py')).read_bytes()==(w/(k+'-anatomy.py')).read_bytes()
 for view in ['front','rear','side','combat']:
  with Image.open(d/(view+'.png')) as v:assert v.size==(480,480)
 col=i%3;row=i//3;x=col*420;y=row*397;draw.text((x+12,y+11),k.replace('_',' ').title(),font=font,fill='#e8d9bd')
 for j,p in enumerate((w/(k+'-ref.jpg'),d/'combat.png')):
  a=Image.open(p).convert('RGB');a.thumbnail((205,338));im.paste(a,(x+j*207+(207-a.width)//2,y+42+(316-a.height)//2))
im.save('outputs/march-deserters-illustration-combat.jpg',quality=94);print('9 model hashes, 27 receipts, 36 studio images, 9 saved source scripts and family comparison verified.')

