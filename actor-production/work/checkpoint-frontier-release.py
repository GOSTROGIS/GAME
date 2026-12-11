"""Checkpoint approved frontier models, pin their Pages previews and index finished illustrations."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
w=Path(__file__).resolve().parent;repo=w/'GAME';pages=Path(sys.argv[1]);keys=sys.argv[2:]
release=repo/'actor-production'
def run(args,cwd):subprocess.run(args,cwd=cwd,check=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
def digest(src):return hashlib.sha256(src.read_bytes()).hexdigest()
families=json.loads((pages/'packages/content/src/frontier-bestiary.json').read_text(encoding='utf-8-sig'))
forms={f['id']:family['id'] for family in families for f in family['forms']}
manifest=json.loads((release/'manifest.json').read_text())
records=manifest['files']
def save(src,relative):
    dst=release/relative;dst.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(src,dst)
    if relative.suffix in ('.py','.mjs','.ps1'):
        data=dst.read_bytes()
        dst.write_bytes(bytes([10]).join(line.rstrip() for line in data.splitlines())+bytes([10]))
    records[relative.as_posix()]={'bytes':dst.stat().st_size,'sha256':digest(dst)}
models={}
for k in keys:
    assert k in forms
    folder=w/'polished-renders'/k;web=json.loads((folder/'webgl-pose-review.json').read_text(encoding='utf-8-sig'));source=folder/web['model']
    h=digest(source)
    assert all(json.loads((folder/n).read_text(encoding='utf-8-sig'))['sha256']==h for n in ['webgl-pose-review.json','encounter-pose-review.json','polish-source.json'])
    assert web['animationClips']==0 and web['changedPixels']>0 and web['movedVertices']>0
    dest=Path('work/actor-drafts/bestiary')/k
    for src in [source,*folder.glob('*review.json')]:save(src,dest/src.name)
    for view in ['front','side','rear','combat']:save(folder/(view+'.png'),dest/'individual-design-views'/(view+'.png'))
    save(folder/'polish-source.json',dest/'individual-design-views/studio-review.json')
    for src in (folder/'source').glob('*'):
        if src.is_file():save(src,Path('work/frontier-source')/k/src.name)
    models[k]={'model':(dest/source.name).as_posix(),'sha256':h,'bytes':source.stat().st_size,'view':'render','webgl':True}
for src in [Path(__file__),w/'reconstruct-frontier-art.py']:
    save(src,Path('work')/src.name)
(release/'manifest.json').write_text(json.dumps(manifest,indent=1)+'\n')
git('add','--','actor-production')
diff=subprocess.run(['git','diff','--cached','--quiet'],cwd=repo).returncode
if diff:
    git('-c','core.whitespace=cr-at-eol,-blank-at-eof','diff','--cached','--check')
    git('commit','-qm','Checkpoint new frontier illustrations, model sources and Blender reviews')
    run(['git','push','origin','actor-production'],repo)
rev=git('rev-parse','HEAD');stamp=int(git('show','-s','--format=%ct',rev))
target=pages/'site/model-catalog';catalog=json.loads((target/'catalog.json').read_text())
for key,item in catalog['actors'].items():
    expected=models.get(key.removeprefix('bestiary/'),item) if key.startswith('bestiary/') else item
    assert records[expected['model']]['sha256']==expected['sha256'],key
catalog['revision']=rev
font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',20)
for k,item in models.items():
    item['studio']={'timestamp':stamp,'commit':rev};catalog['actors']['bestiary/'+k]=item
    folder=w/'polished-renders'/k;sheet=Image.new('RGB',(960,1048),'#202427');dr=ImageDraw.Draw(sheet)
    for i,v in enumerate(['front','side','rear','combat']):
        with Image.open(folder/(v+'.png')) as im:
            assert im.size==(480,480);x=i%2*480;y=i//2*524;sheet.paste(im,(x,y));dr.text((x+12,y+490),v.title() if i<3 else 'Combat camera',font=font,fill='#ece6d8')
            if i==0:
                im.thumbnail((360,360));im.save(target/'thumbs'/('bestiary-'+k+'.webp'),quality=87)
    sheet.save(target/'views'/('bestiary-'+k+'.webp'),quality=85,method=3)
(target/'catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')
index=pages/'assets/bestiary/frontier-art.json'
art=json.loads(index.read_text()) if index.exists() else {}
for k,f in forms.items():
    source=w/'expansion-art'/f/(k+'.png')
    if not source.exists():continue
    with Image.open(source) as im:im.verify()
    dest=Path('assets/bestiary/forms')/f/(k.replace('_','-')+'-v1.png')
    dst=pages/dest;dst.parent.mkdir(exist_ok=True,parents=True)
    raw=source.read_bytes()
    clean=bytearray(raw[:8]);offset=8
    while offset<len(raw):
        end=offset+12+int.from_bytes(raw[offset:offset+4],'big')
        if raw[offset+4:offset+8] not in {b'caBX',b'eXIf',b'iTXt',b'tEXt',b'zTXt'}:clean.extend(raw[offset:end])
        offset=end
    sha=hashlib.sha256(clean).hexdigest()
    if not dst.exists() or digest(dst)!=sha:dst.write_bytes(clean)
    art[k]={'path':dest.as_posix(),'sha256':sha}
index.write_text(json.dumps(art,indent=2,sort_keys=True)+'\n')
print(len(art),'individual expansion illustrations,',len(catalog['actors']),'models at',rev,flush=True)
provenance=[]
for key,item in sorted(art.items()):
    png=pages/item['path']
    with Image.open(png) as im:width,height=im.size
    provenance.append(dict(id='frontier.'+key, familyId=forms[key],role='concept_master',path=item['path'],sha256=item['sha256'],bytes=png.stat().st_size,dimensions=dict(width=width,height=height),colorSpace='sRGB',alphaPolicy='opaque',generation=dict(sourceSha256=digest(w/'expansion-art'/forms[key]/(key+'.png')),outputSha256=item['sha256'],tool=dict(name='built-in image generation')),promptSource='packages/content/src/frontier-bestiary.json',maturity=dict(concept_master='authored',runtime_integrated=False)))
(index.parent/'frontier.provenance.json').write_text(json.dumps(dict(schema='FrontierConceptProvenanceV1',tool='built-in image generation',rightsDeclaration='Owner-directed original project concept artwork generated for The Hollow March.',records=provenance),indent=2)+'\n')


