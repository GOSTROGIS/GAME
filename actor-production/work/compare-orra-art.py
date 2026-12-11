from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageChops
from pathlib import Path
w=Path('work');s='orra_rain_in_ribs';new=w/'polished-renders'/s;old=w/'studio-queue/cast'/s;ref=w/'GAME/assets/characters/npcs/charnel-households/orra-rain-in-ribs-v1.png'
def trim(im):
 bg=Image.new('RGB',im.size,im.getpixel((0,0)));dif=ImageChops.difference(im,bg).convert('L').point(lambda v:255 if v>25 else 0);box=dif.getbbox()
 return im.crop(box) if box else im
entries=[('Portrait',ref),('Previous front',old/'front.png'),('New front',new/'front.png'),('Previous combat',old/'combat.png'),('New combat',new/'combat.png')]
sheet=Image.new('RGB',(1240,640),'#15171a');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
for j,(title,p) in enumerate(entries):
 if not p.exists():continue
 im=trim(Image.open(p).convert('RGB'));d.text((j*248+5,5),title,font=font);im1=im.copy();im1.thumbnail((238,364));sheet.paste(im1,(j*248+(248-im1.width)//2,29))
 h=im.crop((0,0,im.width,int(im.height*.44)));h.thumbnail((242,150));sheet.paste(h,(j*248+(248-h.width)//2,400))
 icon=im.copy();icon.thumbnail((88,88));sheet.paste(icon,(j*248+(248-icon.width)//2,547))
sheet.save('outputs/orra-rain-in-ribs-art-review.jpg',quality=95)
