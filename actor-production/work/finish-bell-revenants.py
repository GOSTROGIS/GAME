"""Compare the two bell revenants at the same scale and publish the revised local views."""
from pathlib import Path
import json,shutil,struct,io,subprocess
from PIL import Image,ImageDraw,ImageChops
import numpy as np
w=Path(__file__).resolve().parent;repo=w/'GAME';out=w.parent/'outputs'
sheet=Image.new('RGB',(1240,620),'#232326');draw=ImageDraw.Draw(sheet);summary={}
def normalize(mask):
    im=Image.fromarray(mask.astype('uint8')*255);im=im.crop(im.getbbox())
    scale=288/max(im.size);im=im.resize(tuple(max(1,round(n*scale)) for n in im.size),Image.Resampling.LANCZOS)
    result=Image.new('L',(300,300));result.paste(im,((300-im.width)//2,(300-im.height)//2))
    return np.asarray(result)>127
def score(im,ref):
    a=np.asarray(im.convert('RGB')).astype(float);mask=np.abs(a-a[0,0]).max(axis=2)>17
    m=normalize(mask);return float((m&ref).sum()/(m|ref).sum())
for row,(slug,label) in enumerate([('dusk_toll_collector','Dusk-Toll Collector'),('verdigris_ringer','Verdigris Ringer')]):
    d=w/'actor-drafts/bestiary'/slug;model=d/(slug.replace('_','-')+'-authored.glb')
    pointer=subprocess.check_output(['git','show','92831f5:actor-production/work/actor-drafts/bestiary/'+slug+'/individual-design-views/front.png'],cwd=repo)
    old=Image.open(io.BytesIO(subprocess.check_output(['git','lfs','smudge'],cwd=repo,input=pointer) if pointer.startswith(b'version ') else pointer))
    new=Image.open(d/'rebuilt-rest/front.png');ref=normalize(np.asarray(Image.open(d/'metal-reference.png'))[:,:,3]>127)
    scores=[score(im,ref) for im in [old,new]]
    raw=model.read_bytes();n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    assert scores[1]>scores[0] and len(doc['skins'][0]['joints'])==16 and not doc.get('animations'),(slug,scores)
    assert len(json.loads((d/'bell-pose-review.json').read_text()))==5
    clapper=json.loads((d/'clapper-pose-review.json').read_text())
    assert clapper['clapperTravelInBellHeights']>.3 and clapper['shellTravel']<.0001
    views=[('Concept',Image.open(repo/('assets/bestiary/forms/bell-revenants/'+slug.replace('_','-')+'-v2.png'))),('First pass',old),('Rebuilt',new)]
    views.extend((v.capitalize()+' in step',Image.open(d/'rebuilt-step'/(v+'.png'))) for v in ['side','rear','combat'])
    draw.text((10,row*310+5),label,fill='#eee6ce')
    for i,(title,im) in enumerate(views):
        im=im.convert('RGB')
        if i:
            diff=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((0,0))))
            im=im.crop(diff.convert('L').point(lambda x:255 if x>16 else 0).getbbox())
        im.thumbnail((192,244));sheet.paste(im,(i*205+(205-im.width)//2,row*310+25+(244-im.height)//2))
        draw.text((i*205+11,row*310+280),title,fill='white')
    shutil.copyfile(model,out/(slug.replace('_','-')+'-rig.glb'))
    target=d/'individual-design-views'
    for v in ['front','side','rear','combat']:shutil.copyfile(d/'rebuilt-rest'/(v+'.png'),target/(v+'.png'))
    (target/'review-source.json').write_text(json.dumps([model.name,model.stat().st_size,model.stat().st_mtime_ns]))
    shutil.copyfile(d/'metal-reference.png',d/'full-reference-mask.png')
    summary[slug]=dict(before=scores[0],after=scores[1],clapper=clapper)
sheet.save(out/'bell-revenants-rebuild.png');print(json.dumps(summary))
