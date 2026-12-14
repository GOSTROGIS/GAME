"""Stage an approved studio submission in actor-production, then prepare its GAME Pages change."""
import argparse
import json
from pathlib import Path
import subprocess
import zipfile

from studio import ACTORS, INDEX, ROOT, digest, open_package, validate_submission

def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()

def promote(actor,prod,game,mode):
    sub=ROOT/'submissions'/actor
    validate_submission(sub)
    subrec=read(sub/'submission.json')
    group='bestiary' if INDEX['group']=='enemies' else 'cast'
    key=group+'/'+actor
    root=prod/'actor-production'
    catalog=read(game/'site/model-catalog/catalog.json')
    previous=catalog['actors'].get(key,{})
    modelpath=previous.get('model',f'work/actor-drafts/{key}/{actor.replace("_","-")}.glb')
    base=Path(modelpath).parent.as_posix()
    with open_package(actor) as z:
        portrait=z.read('march-concepts/'+actor+'.webp')
    files={modelpath:(sub/'model.glb').read_bytes(),base+'/individual-design-views/concept.webp':portrait,
           base+'/visual-release.json':(sub/'review.json').read_bytes(),base+'/webgl-pose-review.json':(sub/'webgl.json').read_bytes(),
           base+'/submission.json':(sub/'submission.json').read_bytes()}
    for angle in subrec['views']:files[base+'/individual-design-views/'+angle+'.webp']=(sub/(angle+'.webp')).read_bytes()
    for path in files:
        if path.endswith('.json'):files[path]=files[path].replace(b'\r\n',b'\n')
    if mode=='stage':
        manifest=read(root/'manifest.json')
        for path,blob in files.items():
            dst=root/path;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(blob)
            manifest['files'][path]={'bytes':len(blob),'sha256':digest(blob)}
        write(root/'manifest.json',manifest)
        print('Staged',key,'in',root)
        return
    # Compare with actual Git objects, including LFS pointers, before pinning the archive.
    rev=git(prod,'rev-parse','HEAD')
    upstream=git(prod,'ls-remote','origin','refs/heads/actor-production').split()[0]
    if upstream!=rev:raise ValueError('Push and synchronize actor-production before pinning it')
    for path,blob in files.items():
        stored=subprocess.check_output(['git','-C',str(prod),'show',rev+':actor-production/'+path])
        if stored.startswith(b'version https://git-lfs.github.com/spec/v1'):
            if ('oid sha256:'+digest(blob)).encode() not in stored.splitlines():raise ValueError(path)
        elif stored!=blob:raise ValueError(path)
    from PIL import Image, ImageDraw, ImageFont
    artdir=game/'site/march-roster';catdir=game/'site/model-catalog'
    row=ACTORS[actor];art=read(artdir/'art.json');reviews=read(artdir/'model-reviews.json')
    (artdir/'portraits'/(actor+'.webp')).write_bytes(portrait)
    art[actor]={'folio':row['folio'],'panel':row['panel'],'sha256':digest(portrait),'sourceSha256':row['sourceSha256']}
    sheet=Image.new('RGB',(960,1048),'#202427');draw=ImageDraw.Draw(sheet)
    try:font=ImageFont.truetype('DejaVuSerif.ttf',19)
    except OSError:font=ImageFont.load_default()
    for i,v in enumerate(('front','side','rear','combat')):
        img=Image.open(sub/(v+'.webp')).convert('RGB')
        if img.width!=img.height or img.width<480:raise ValueError(v+' must be square and at least 480px')
        img=img.resize((480,480),Image.Resampling.LANCZOS)
        x=i%2*480;y=i//2*524;sheet.paste(img,(x,y))
        draw.text((x+12,y+488),['Front study','Profile','Rear','Arena angle'][i],font=font,fill='#ece6d8')
        if i==0: img.resize((360,360),Image.Resampling.LANCZOS).save(catdir/'thumbs'/(group+'-'+actor+'.webp'),quality=88)
    sheetpath=catdir/'views'/(group+'-'+actor+'.webp');sheet.save(sheetpath,quality=90)
    notes=read(sub/'review.json')
    reviews[key]={'sha256':subrec['modelSha256'],'portraitSha256':digest(portrait),'silhouette':notes['silhouette'],'rear':notes['rear'],
                 'views':{'study' if v=='front' else v:h for v,h in subrec['views'].items()},'sheetSha256':digest(sheetpath.read_bytes())}
    catalog['actors'][key]={**previous,'model':modelpath,'bytes':len(files[modelpath]),'sha256':subrec['modelSha256'],'view':'render','webgl':True,
                            'studio':{'commit':rev,'timestamp':int(git(prod,'show','-s','--format=%ct',rev))}}
    catalog['revision']=rev;write(catdir/'catalog.json',catalog);write(artdir/'art.json',art);write(artdir/'model-reviews.json',reviews)
    print('Prepared',key,'for gallery build and Pages PR.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=['stage','integrate']);ap.add_argument('actor',choices=ACTORS)
    ap.add_argument('production',type=Path);ap.add_argument('game',type=Path)
    a=ap.parse_args();promote(a.actor,a.production.resolve(),a.game.resolve(),a.mode)
