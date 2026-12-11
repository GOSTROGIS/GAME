"""Render resumable four-view sets from the actual selected gallery models using portable Blender."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote
import argparse, hashlib, json, shutil, subprocess, tempfile
from PIL import Image, ImageStat
w=Path(__file__).resolve().parent
angles=('front','side','rear','combat')
studio=w/'render-actor-studio.py'
digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
version=digest(studio)
blender=next((w/'portable-blender').glob('*/blender.exe'))
class DownloadLinks(HTMLParser):
    def __init__(self):
        super().__init__();self.models=[]
    def handle_starttag(self,tag,attrs):
        href=dict(attrs).get('href','')
        if tag=='a' and href.endswith('.glb'):self.models.append((w.parent/'outputs'/unquote(href)).resolve())
links=DownloadLinks()
links.feed((w.parent/'outputs/actor-production-gallery.html').read_text(encoding='utf-8'))
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
assert len(links.models)==len(roster)==298
lookup={entry['key']:source for entry,source in zip(roster,links.models)}
parser=argparse.ArgumentParser()
parser.add_argument('action',choices=['render','promote'])
parser.add_argument('keys',nargs='*')
parser.add_argument('--jobs',type=int,default=2)
args=parser.parse_args()
hand={'bestiary/'+slug for slug in ('urn_moth','finger_mice','sleeve_crawler','borrowed_spine')}
def validate(path,key):
    receipt=json.loads((path/'polish-source.json').read_text())
    assert receipt['sha256']==digest(lookup[key]) and set(receipt['views'])==set(angles),key
    for angle in angles:
        with Image.open(path/(angle+'.png')) as im:
            im.load()
            assert im.size==(480,480) and max(ImageStat.Stat(im.convert('RGB')).stddev)>2,(key,angle)
    return receipt
def run(key):
    src=lookup[key]
    custom=w/'polished-renders'/key.split('/')[1]
    manual=key in hand or (args.action=='promote' and (custom/'polish-source.json').exists() and json.loads((custom/'polish-source.json').read_text())['sha256']==digest(src))
    if manual:
        path=w/'polished-renders'/key.split('/')[1]
    else:
        path=w/'studio-queue'/key
    stamp=path/'studio-version.txt'
    if args.action=='render':
        if key in hand:return
        if stamp.is_file() and stamp.read_text()==version:
            try:
                validate(path,key);return
            except (AssertionError,ValueError,OSError):pass
        path.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path) as folder:
            trial=Path(folder)
            with (path/'blender.log').open('w') as log:
                subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',studio,'--',src,trial],stdout=log,stderr=subprocess.STDOUT,check=True)
            validate(trial,key)
            for file in trial.iterdir():file.replace(path/file.name)
        stamp.write_text(version)
    else:
        assert manual or stamp.read_text()==version,key
        receipt=validate(path,key)
        dest=w/'actor-drafts'/key/'individual-design-views'
        for angle in angles:shutil.copy2(path/(angle+'.png'),dest/(angle+'.png'))
        (dest/'studio-review.json').write_text(json.dumps(dict(receipt,rendererSha256=version),indent=2))
        (dest/'review-source.json').write_text(json.dumps([src.name,src.stat().st_size,src.stat().st_mtime_ns]))
    print(args.action,key,flush=True)
keys=args.keys or list(lookup)
assert set(keys)<=lookup.keys()
if args.action=='promote' and not args.keys:parser.error('Supply the reviewed actor keys to promote')
with ThreadPoolExecutor(max_workers=args.jobs) as pool:list(pool.map(run,keys))
