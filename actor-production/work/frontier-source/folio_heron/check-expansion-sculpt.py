from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,sys
w=Path(__file__).resolve().parent;k=sys.argv[1];p=w/'polished-renders'/k;file=next(p.glob('*-authored.glb'));src=next((w/'expansion-art').glob('*/'+k+'.png'));sha=hashlib.sha256(file.read_bytes()).hexdigest();raw=(w/(k+'-webgl.txt')).read_bytes();r=json.loads(raw.decode('utf-16' if raw.startswith(bytes([255,254])) else 'utf-8-sig').strip());assert r['changedPixels']>0 and r['animationClips']==0;r.update(model=file.name,sha256=sha);(p/'webgl-pose-review.json').write_text(json.dumps(r,indent=2))
for f in ('encounter-pose-review','polish-source','webgl-pose-review'):assert json.loads((p/(f+'.json')).read_text())['sha256']==sha
sheet=Image.new('RGB',(1250,306),'#16181a');d=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',17)
for i,(title,pth) in enumerate([('Illustration',src)]+[(v.title(),p/(v+'.png')) for v in ('front','side','rear','combat')]):
 im=Image.open(pth).convert('RGB')
 if i:assert im.size==(480,480)
 im.thumbnail((246,258));sheet.paste(im,(i*250+(250-im.width)//2,34+(258-im.height)//2));d.text((i*250+5,6),title,font=font)
sheet.save(w.parent/'outputs'/(k.replace('_','-')+'-studio-review.jpg'),quality=94);print(k,sha,r['changedPixels'],'pixels; 4 angle renders and 3 matching receipts')
mobile=Image.new('RGB',(475,118),'#15191a');dr=ImageDraw.Draw(mobile);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',11)
for i,(title,img) in enumerate([('Concept',src)]+[(v.title(),p/(v+'.png')) for v in ('front','side','rear','combat')]):
 frame=Image.open(img).convert('RGB');frame.thumbnail((88,88),Image.Resampling.LANCZOS);mobile.paste(frame,(i*95+(95-frame.width)//2,16+(88-frame.height)//2));dr.text((i*95+3,2),title,font=small)
mobile.save(w.parent/'outputs'/(k.replace('_','-')+'-88px.png'))
