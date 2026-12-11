from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import hashlib,json,struct
w=Path('work');old=w/'ilyen-before';p=w/'polished-renders/ilyen_doorborn_outer_age';out=Path('outputs')
ft=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',17)
def compare(path,sources):
 sheet=Image.new('RGB',(250*len(sources),309),'#17191a');d=ImageDraw.Draw(sheet)
 for j,(cap,root) in enumerate(sources):
  im=Image.open(root).convert('RGB');im.thumbnail((245,267));sheet.paste(im,(250*j+(250-im.width)//2,32+(267-im.height)//2));d.text((250*j+6,5),cap,font=ft)
 sheet.save(out/path,quality=95)
compare('ilyen-delegate-studio-review.jpg',[('Original illustration',w/'ilyen-delegate-ref.jpg'),('Previous front',old/'front.png')]+[(cap,p/(key+'.png')) for cap,key in [('Rebuilt front','front'),('Side','side'),('Rear','rear'),('Combat','combat')]])
compare('ilyen-delegate-face-review.jpg',[('Portrait crop',w/'ilyen-face-study.jpg'),('Previous face',old/'old-face/front.png'),('Rebuilt face',old/'new-face/front.png'),('Rebuilt three-quarter',old/'new-face/combat.png')])
model=p/'ilyen-doorborn-outer-age-authored.glb';raw=model.read_bytes();sha=hashlib.sha256(raw).hexdigest()
assert all(json.loads((p/name).read_text())['sha256']==sha for name in ('anatomy-pose-review.json','encounter-pose-review.json','webgl-pose-review.json','polish-source.json'))
assert json.loads((old/'new-face/polish-source.json').read_text())['sha256']==sha
d=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);tri=sum(d['accessors'][prim['indices']]['count']//3 for m in d['meshes'] for prim in m['primitives'])
print(sha,tri,'triangles',len(raw),'bytes; four main views and two face views match final export')
