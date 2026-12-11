"""Show the lowest measured cast outlines alongside the actual studio frames for visual review."""
import csv, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

work = Path(__file__).resolve().parent
out = work.parent / 'outputs'
with (out/'cast-outline-review.csv').open() as f:
    queue = sorted(csv.DictReader(f), key=lambda r:float(r['front outline overlap']))[:6]
roster = {r['key']:r for r in json.loads((work/'GAME/assets/3d/actors/roster.json').read_text())}
sheet = Image.new('RGB',(1110,950),'#17191a')
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',18)
for i,row in enumerate(queue):
    actor = roster[row['actor']]
    folder = work/'actor-drafts'/row['actor']
    art = actor['cutout'] or actor['concept']
    source = work/'GAME'/art if art else folder/'concept-candidate.png'
    x = (i%2)*555
    y = (i//2)*315
    draw.text((x+10,y+5),actor['name'],font=font)
    for j,(label,file) in enumerate([('Flat artwork',source),('Front',folder/'individual-design-views/front.png'),('Combat',folder/'individual-design-views/combat.png')]):
        with Image.open(file) as im:
            im = im.convert('RGBA')
            im.thumbnail((177,244),Image.Resampling.LANCZOS)
            start=x+j*185
            sheet.paste(im,(start+(185-im.width)//2,y+36+(244-im.height)//2),im)
            draw.text((start+10,y+281),label,font=font)
sheet.save(out/'cast-silhouette-triage.jpg',quality=93)
print('Reviewed input and studio images for', len(queue),'cast members')
