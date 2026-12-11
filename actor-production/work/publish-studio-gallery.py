"""Publish one reviewed actor-production checkpoint to the GAME Pages gallery."""
import argparse,concurrent.futures,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
w=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('pages',type=Path);parser.add_argument('revision')
parser.add_argument('message');parser.add_argument('sample',nargs='+',help='actor keys to verify live')
args=parser.parse_args();pages=args.pages.resolve();rev=args.revision
assert re.fullmatch(r'[a-f0-9]{40}',rev)
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
def run(command,cwd=w,output=False):
    if output:return subprocess.check_output(command,cwd=cwd,text=True,env=env).strip()
    subprocess.run(command,cwd=cwd,env=env,check=True)
git=lambda *a,output=False:run(['git',*a],pages,output)
def python(script,*params):run([sys.executable,w/script,*params])
assert git('status','--porcelain',output=True)=='','Publish from a clean Pages checkout'
old=json.loads((pages/'site/model-catalog/catalog.json').read_text())['revision']
assert rev in run(['git','ls-remote','origin','refs/heads/actor-production'],w/'GAME',True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    pending=[pool.submit(python,'export-actor-pages.py',pages,rev),
             pool.submit(python,'export-blender-views.py',pages,rev,old),
             pool.submit(python,'check-published-model-downloads.py',rev)]
    for job in pending:job.result()
def build():
    for file in ['build','check']:run(['node',f'tools/gallery/{file}.mjs'],pages)
with concurrent.futures.ThreadPoolExecutor(2) as pool:
    job=pool.submit(build)
    run(['node',w/'GAME/tools/gallery/check-catalog-runtime.mjs',pages/'site/model-catalog/catalog.json',w/'GAME/actor-production',w.parent/'outputs/full-roster-webgl.csv'])
    job.result()
git('add','--','site/model-catalog');git('diff','--cached','--check');git('commit','-qm',args.message);git('push','origin','HEAD:main')
main=git('rev-parse','HEAD',output=True)
print('Pushed Pages',main,'from',rev,flush=True)
base='https://gostrogis.github.io/GAME/'
def fetch(url):return urlopen(Request(url,headers={'User-Agent':'GAME gallery release check'}),timeout=20).read()
for i in range(60):
    try:
        if rev.encode() in fetch(base+'models/?verify='+main+'&n='+str(i)):break
    except OSError:pass
    time.sleep(8)
else:raise RuntimeError('Published model pin has not arrived')
catalog=json.loads((pages/'site/model-catalog/catalog.json').read_text())['actors']
for key in args.sample:
    assert key in catalog
    name=key.replace('/','-')+'.webp'
    for section in ('views','front'):
        rel='models/'+section+'/'+name
        expected=(pages/'dist/gallery'/rel).read_bytes()
        for i in range(4):
            if hashlib.sha256(fetch(base+rel+'?revision='+main+'&i='+str(i))).digest()==hashlib.sha256(expected).digest():break
            time.sleep(4)
        else:raise RuntimeError('Public image mismatch '+rel)
run(['node','tools/gallery/check-model-browser.mjs',base+'models/'],pages)
print('Public model pin, paired front images and four-view sheets verified for',', '.join(args.sample),flush=True)
