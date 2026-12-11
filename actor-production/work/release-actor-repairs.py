"""Release a visually reviewed set of models and verify the matching public Pages deployment."""
import argparse,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
w=Path(__file__).resolve().parent;repo=w/'GAME'
p=argparse.ArgumentParser();p.add_argument('pages',type=Path);p.add_argument('message');p.add_argument('keys',nargs='+');a=p.parse_args()
def run(*cmd,cwd=w):subprocess.run(cmd,cwd=cwd,check=True)
def script(name,*args):run(sys.executable,w/name,*args)
for key in a.keys:
    assert len(key.split('/'))==2 and '..' not in key
    slug=key.split('/')[1];src=w/'polished-renders'/slug;dest=w/'actor-drafts'/key
    r=json.loads((src/'webgl-pose-review.json').read_text(encoding='utf-8-sig'));model=src/r['model']
    assert hashlib.sha256(model.read_bytes()).hexdigest()==r['sha256']==json.loads((src/'polish-source.json').read_text())['sha256']
    assert r['animationClips']==0 and min(r['changedPixels'],r['movedVertices'])>0
    for f in [model,*src.glob('*-review.json')]:shutil.copy2(f,dest/f.name)
script('export-pose-checks.py');script('build-actor-production-gallery.py');script('studio-roster.py','promote',*a.keys)
script('build-actor-production-gallery.py')
if any(key.startswith('bestiary/') for key in a.keys):
    script('review-bestiary-outlines.py')
# The checkpoint skips files still being written by running Blender workers.
time.sleep(4.1)
run(sys.executable,repo/'tools/gallery/checkpoint-actors.py',w)
manifest=json.loads((repo/'actor-production/manifest.json').read_text())['files']
for key in a.keys:
    base='work/actor-drafts/'+key+'/'
    for name in ['webgl-pose-review.json','individual-design-views/studio-review.json',*['individual-design-views/'+v+'.png' for v in ['front','side','rear','combat']]]:
        assert manifest[base+name]['sha256']==hashlib.sha256((w.parent/(base+name)).read_bytes()).hexdigest()
run('git','add','--','actor-production',cwd=repo)
run('git','-c','core.whitespace=cr-at-eol,-blank-at-eof','diff','--cached','--check',cwd=repo)
run('git','commit','-qm',a.message,cwd=repo);run('git','push','origin','actor-production',cwd=repo)
rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
script('publish-studio-gallery.py',a.pages.resolve(),rev,a.message,*a.keys)

