"""Generate small labeled render sheets for the visual review of each completed batch."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys
w=Path(__file__).resolve().parent
keys=sys.argv[2:]
roster={r['key']:r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())}
canvas=Image.new('RGB',(1000,((len(keys)+4)//5)*226),'#16191b')
font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',14);draw=ImageDraw.Draw(canvas)
for i,key in enumerate(keys):
    r=roster[key];x=i%5*200;y=i//5*226
    src=w/'GAME'/r['concept'] if r['concept'] else w/'actor-drafts'/key/'concept-candidate.png'
    for j,path in enumerate((src,w/'studio-queue'/key/'front.png',w/'studio-queue'/key/'combat.png')):
        im=Image.open(path).convert('RGBA')
        if j==0:im.thumbnail((94,174),Image.Resampling.LANCZOS);xx=x+46-im.width//2;yy=y+98-im.height//2
        else:im.thumbnail((100,97),Image.Resampling.LANCZOS);xx=x+147-im.width//2;yy=y+(50 if j==1 else 148)-im.height//2
        canvas.paste(im,(xx,yy),im)
    draw.text((x+4,y+199),r['name'],font=font,fill='#ead9bf')
canvas.save(w.parent/'outputs'/sys.argv[1],quality=92)
