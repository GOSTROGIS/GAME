"""Lay out the source illustration beside the current combat view for every family member."""
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
w=Path(__file__).resolve().parent
family=sys.argv[1]
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
rows=[r for r in roster if r['family']==family]
assert rows
title=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',32)
label=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',20)
board=Image.new('RGB',(1180,85+((len(rows)+1)//2)*237),'#161818')
draw=ImageDraw.Draw(board)
draw.text((25,14),family.replace('_',' ').title(),font=title,fill='#ebddc0')
draw.text((27,57),'Original illustration  /  Blender combat view',font=label,fill='#c5b38f')
for i,row in enumerate(rows):
    x=20+i%2*580;y=85+i//2*237
    draw.text((x+6,y+2),row['name'],font=label,fill='#e2cfaa')
    folder=w/'actor-drafts'/row['key']/'individual-design-views'
    if row['key'].split('/')[-1] in sys.argv[2:]:
        folder=w/'polished-renders'/row['key'].split('/')[-1]
        assert json.loads((folder/'webgl-pose-review.json').read_text())['sha256']==json.loads((folder/'polish-source.json').read_text())['sha256']
    for j,p in enumerate([w/'GAME'/row['concept'],folder/'combat.png']):
        im=Image.open(p).convert('RGBA');im.thumbnail((263,199),Image.Resampling.LANCZOS)
        board.paste(im,(x+j*279+(272-im.width)//2,y+29+(199-im.height)//2),im)
board.save(w.parent/'outputs'/(family.replace('_','-')+'-field-sheet.jpg'),quality=94)
print(len(rows),'paired family profiles')
