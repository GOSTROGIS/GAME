"""Hash-check the studio frames and the final WebGL pose for one newly authored creature."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
w=Path(__file__).resolve().parent
key,log=sys.argv[1:3];category=sys.argv[3] if len(sys.argv)>3 else 'bestiary';p=w/'polished-renders'/key
g=w/'GAME';row=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']==category+'/'+key)
model=p/(key.replace('_','-')+'-authored.glb');sha=hashlib.sha256(model.read_bytes()).hexdigest()
b=(w/log).read_bytes();report=json.loads(b.decode('utf-16' if b.startswith(b'\xff\xfe') else 'utf-8-sig').strip())
report.update(model=model.name,sha256=sha);assert report['changedPixels']>0 and report['animationClips']==0
(p/'webgl-pose-review.json').write_text(json.dumps(report,indent=2))
receipt=json.loads((p/'polish-source.json').read_text());assert receipt['sha256']==sha
for v in ('front','side','rear','combat'):
 im=Image.open(p/(v+'.png'));im.load();assert im.size==(480,480)
sheet=Image.new('RGB',(1250,355),'#17191a');dr=ImageDraw.Draw(sheet);ft=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',17)
for i,(label,path) in enumerate([('Concept',g/row['concept']),('Previous draft',w/'studio-queue'/category/key/'front.png'),('Rebuilt front',p/'front.png'),('Reverse',p/'rear.png'),('Combat camera',p/'combat.png')]):
 dr.text((250*i+5,6),label,font=ft);im=Image.open(path);im.thumbnail((246,310));sheet.paste(im,(i*250+(250-im.width)//2,35+(310-im.height)//2))
sheet.save(w.parent/'outputs'/(key.replace('_','-')+'-rebuild.jpg'),quality=93)
print(key,sha,report['changedPixels'],'changed pixels, 4 matching renders')
