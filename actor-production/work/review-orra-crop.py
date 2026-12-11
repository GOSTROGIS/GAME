from PIL import Image,ImageDraw
from pathlib import Path
w=Path('work');p=w/'polished-renders/orra_rain_in_ribs';ref=Image.open(w/'GAME/assets/characters/npcs/charnel-households/orra-rain-in-ribs-v1.png').convert('RGB');W,H=ref.size
items=[('Canonical',ref.crop((int(.24*W),int(.018*H),int(.74*W),int(.28*H)))),('New front',Image.open(p/'front.png').crop((174,23,312,145))),('New combat',Image.open(p/'combat.png').crop((174,23,312,145)))]
out=Image.new('RGB',(840,244),'#141719');d=ImageDraw.Draw(out)
for j,(t,im) in enumerate(items):
 d.text((280*j+7,6),t);im.thumbnail((270,214));im=im.resize((int(im.width*min(270/im.width,214/im.height)),int(im.height*min(270/im.width,214/im.height))));out.paste(im,(280*j+(280-im.width)//2,24))
out.save('work/orra-crop-review.jpg')
