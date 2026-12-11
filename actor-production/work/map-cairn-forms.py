from pathlib import Path
from PIL import Image,ImageDraw
import json
w=Path(__file__).resolve().parent
rows=[r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['family']=='cairn_beasts']
out=Image.new('RGB',(1000,((len(rows)+3)//4)*195))
dr=ImageDraw.Draw(out)
for i,r in enumerate(rows):
    img=Image.open(w/'studio-queue'/r['key']/'front.png').convert('RGB')
    img.thumbnail((180,172))
    x=i%4*250;y=i//4*195;out.paste(img,(x,y));dr.text((x,y+174),r['key'].split('/')[-1],fill='white')
out.save(w/'cairn-reference-rigs.jpg')
