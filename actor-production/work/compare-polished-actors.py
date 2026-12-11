from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
w=Path(__file__).resolve().parent
rows=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
keys=sys.argv[2:];lookup={r['key']:r for r in rows}
im=Image.new('RGB',(920,((len(keys)+1)//2)*214),'#191b1c');draw=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',16)
for i,key in enumerate(keys):
    r=lookup[key];slug=key.split('/')[-1];xx=i%2*460;yy=i//2*214;draw.text((xx+4,yy+3),r['name'],font=font,fill='#e0caa9')
    for j,p in enumerate([(w/'GAME'/r['concept'] if r['concept'] else w/'actor-drafts'/key/'concept-candidate.png'),w/'polished-renders'/slug/'front.png',w/'polished-renders'/slug/'combat.png']):
        t=Image.open(p).convert('RGBA');t.thumbnail((148,180),Image.Resampling.LANCZOS);im.paste(t,(xx+j*152+(152-t.width)//2,yy+23+(180-t.height)//2),t)
im.save(w.parent/'outputs'/sys.argv[1],quality=94)

