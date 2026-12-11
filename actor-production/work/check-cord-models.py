from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,json,os,hashlib,sys
w=Path(__file__).resolve().parent;b=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe',OPENBLAS_NUM_THREADS='1')
def run(slug):
    d=w/'actor-drafts/bestiary'/slug
    with (w/('cord-rig-'+slug+'.log')).open('w') as log:
        subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/'rig-open-cords.py','--',slug],stdout=log,stderr=subprocess.STDOUT,env=env,check=True)
    model=d/(slug.replace('_','-')+'-rope.glb');out=w/'polished-renders'/slug;out.mkdir(parents=True,exist_ok=True)
    result=subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',model,'shoulder.L',out/'posed.png'],text=True,env=env)
    r=json.loads(result.strip().splitlines()[-1]);r.update(model=model.name,sha256=hashlib.sha256(model.read_bytes()).hexdigest())
    (out/'webgl-pose-review.json').write_text(json.dumps(r,indent=2))
    with (out/'blender.log').open('w') as log:
        subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/'render-actor-studio.py','--',model,out],stdout=log,stderr=subprocess.STDOUT,check=True)
    print(slug,r['changedPixels'],flush=True)
with ThreadPoolExecutor(2) as pool:
    tasks={name:pool.submit(run,name) for name in sys.argv[1:]};errors=[]
    for name,task in tasks.items():
        try:task.result()
        except Exception as e:errors.append((name,str(e)))
if errors:sys.exit(str(errors))
