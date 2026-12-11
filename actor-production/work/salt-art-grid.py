from PIL import Image,ImageDraw
import json
from pathlib import Path
w=Path(__file__).resolve().parent
rows=[r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['family']=='salt_waste' and r['key'].split('/')[-1] not in ['compass_slug','mirror_beetle']]
for start in (0,4):
    board=Image.new('RGB',(1280,497));dr=ImageDraw.Draw(board)
    for ix,r in enumerate(rows[start:start+4]):
        im=Image.open(w/'GAME'/r['concept']).convert('RGB').resize((320,480));d=ImageDraw.Draw(im)
        for v in range(0,480,40):
            d.line((0,v,320,v),fill='#463d37');d.text((0,v),str(v))
        for v in range(0,320,40):
            d.line((v,0,v,480),fill='#463d37');d.text((v,0),str(v))
        board.paste(im,(ix*320,16));dr.text((ix*320,0),r['name'])
    board.save(w/f'salt-art-grid-{start}.jpg')
