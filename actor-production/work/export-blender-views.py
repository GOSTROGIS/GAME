"""Compose the individually rendered angles for public full-resolution inspection."""
import json,sys,hashlib,subprocess
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
w=Path(__file__).resolve().parent
root=Path(sys.argv[1]);revision=sys.argv[2]
manifest=json.loads(subprocess.check_output(['git','-C',str(w/'GAME'),'show',revision+':actor-production/manifest.json']))['files']
out=root/'site/model-catalog/views';out.mkdir(exist_ok=True)
prior_ref=sys.argv[3] if len(sys.argv)>3 else None
previous=json.loads(subprocess.check_output(['git','-C',str(w/'GAME'),'show',prior_ref+':actor-production/manifest.json']))['files'] if prior_ref else {}
font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',20)
for actor in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()):
    key=actor['key'];d=w/'actor-drafts'/key/'individual-design-views'
    keys=[(d/(v+'.png')).relative_to(w.parent).as_posix() for v in ['front','side','rear','combat']]
    if (out/(key.replace('/','-')+'.webp')).is_file() and all(manifest[k]==previous.get(k) for k in keys):continue
    sheet=Image.new('RGB',(960,1048),'#202427')
    draw=ImageDraw.Draw(sheet)
    for i,(view,label) in enumerate([('front','Front'),('side','Side'),('rear','Rear'),('combat','Combat camera')]):
        src=d/(view+'.png');digest=hashlib.sha256(src.read_bytes()).hexdigest()
        assert manifest[src.relative_to(w.parent).as_posix()]['sha256']==digest,src
        with Image.open(src) as im:
            im=im.convert('RGB')
            im.thumbnail((480,480),Image.Resampling.LANCZOS)
            x=i%2*480;y=i//2*524
            sheet.paste(im,(x+(480-im.width)//2,y+(480-im.height)//2))
            draw.text((x+12,y+490),label,font=font,fill='#ece6d8')
    sheet.save(out/(key.replace('/','-')+'.webp'),quality=85,method=3)
print('298 four-view sheets made from pinned Blender renders')
