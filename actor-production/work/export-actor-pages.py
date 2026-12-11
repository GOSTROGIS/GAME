"""Export Pages thumbnails, candidate portraits and pinned LFS metadata from a verified local catalog."""
import runpy
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
import base64,hashlib,json,subprocess,sys
from PIL import Image
w=Path(__file__).resolve().parent;repo=w/'GAME';target=Path(sys.argv[1])/'site/model-catalog';rev=sys.argv[2]
refs=json.loads(subprocess.check_output(['git','show',rev+':actor-production/manifest.json'],cwd=repo))['files']
prior_file=target/'catalog.json'
prior=json.loads(prior_file.read_text()) if prior_file.exists() else {}
prior_refs=json.loads(subprocess.check_output(['git','show',prior['revision']+':actor-production/manifest.json'],cwd=repo))['files'] if prior else {}
roster=json.loads((repo/'assets/3d/actors/roster.json').read_text());items=[]
class Reader(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article':items.append(dict(attrs=a))
        if tag=='img':items[-1]['webp']=base64.b64decode(a['src'].split(',',1)[1])
        if tag=='a' and a['href'].endswith('.glb'):items[-1]['model']=unquote(a['href'][3:])
Reader().feed((w.parent/'outputs/actor-production-gallery.html').read_text(encoding='utf-8'))
assert len(items)==len(roster)==298
(target/'thumbs').mkdir(parents=True,exist_ok=True);(target/'portraits').mkdir(exist_ok=True)
# Use the commit that changed each studio receipt so new releases retain their real review order.
history=subprocess.check_output(['git','log',rev,'--format=@%ct %H','--name-only','--',
    ':(glob)actor-production/work/actor-drafts/*/*/individual-design-views/studio-review.json'],cwd=repo,text=True)
updates={}
for line in history.splitlines():
    if line.startswith('@'):
        stamp,commit=line[1:].split()
    elif line.startswith('actor-production/'):
        updates.setdefault(line.removeprefix('actor-production/'),(int(stamp),commit))
data={}
for row,item in zip(roster,items):
    key=row['key'];a=item['attrs'];model=item['model']
    assert a['data-name']==row['name'].casefold() and model in refs
    assert hashlib.sha256((w.parent/model).read_bytes()).hexdigest()==refs[model]['sha256']
    slug=key.replace('/','-');(target/'thumbs'/(slug+'.webp')).write_bytes(item['webp'])
    entry={'model':model,'sha256':refs[model]['sha256'],'bytes':refs[model]['bytes'],
           'view':'render' if a['data-render']=='1' else 'concept','webgl':a['data-rig']=='1'}
    receipt_key='work/actor-drafts/'+key+'/individual-design-views/studio-review.json'
    if receipt_key in refs:
        snapshot=(w.parent/receipt_key).read_bytes()
        assert hashlib.sha256(snapshot).hexdigest()==refs[receipt_key]['sha256'],key
        receipt=json.loads(snapshot)
        assert receipt['sha256']==entry['sha256'] and set(receipt['views'])=={'front','side','rear','combat'},key
        stamp,commit=updates[receipt_key]
        entry['studio']={'timestamp':stamp,'commit':commit}
    if not row['concept']:
        p=w/'actor-drafts'/key/'concept-candidate.png'
        assert hashlib.sha256(p.read_bytes()).hexdigest()==refs[p.relative_to(w.parent).as_posix()]['sha256']
        portrait=target/'portraits'/(slug+'.webp')
        key_path=p.relative_to(w.parent).as_posix()
        if not portrait.is_file() or refs[key_path]!=prior_refs.get(key_path):
            img=Image.open(p).convert('RGBA');img=img.crop(img.getbbox());img.thumbnail((820,1000),Image.Resampling.LANCZOS)
            img.save(portrait,quality=87,method=6)
        entry['candidatePortrait']=True
    data[key]=entry
(target/'catalog.json').write_text(json.dumps({'revision':rev,'actors':data},indent=2)+'\n')
print(len(data),'models,',sum(x['view']=='render' for x in data.values()),'render previews,',sum(x['webgl'] for x in data.values()),'tested rigs,',sum(x.get('candidatePortrait',False) for x in data.values()),'candidate portraits')
runpy.run_path(str(w/'export-bestiary-worklist.py'))['export'](target/'catalog.json')
