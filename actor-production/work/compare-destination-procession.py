from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
w=Path('work');out=w.parent/'outputs';p=w/'polished-renders/destination_erased';old=w/'studio-queue/bestiary/destination_erased'
sheet=Image.new('RGB',(1330,565),'#17191a');d=ImageDraw.Draw(sheet);f=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
for j,view in enumerate(['front','combat']):
 for i,(root,label) in enumerate([(old,'Previous'),(p,'Revised')]):
  im=Image.open(root/(view+'.png')).convert('RGB');im.thumbnail((325,249));x=310+i*335;y=j*278;sheet.paste(im,(x+(325-im.width)//2,y+24));d.text((x+5,y+2),label+' '+view,font=f)
src=Image.open(w/'GAME/assets/bestiary/forms/last-pest-cart/destination-erased-v1.png').convert('RGB');src.thumbnail((306,415));sheet.paste(src,(0,130));d.text((7,103),'Original illustration',font=f)
for j,view in enumerate(['side','rear']):
 im=Image.open(p/(view+'.png')).convert('RGB');im.thumbnail((325,249));sheet.paste(im,(1010,j*278+24));d.text((1015,j*278+2),'Revised '+view,font=f)
sheet.save(out/'destination-erased-procession-comparison.jpg',quality=94)
