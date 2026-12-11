"""Build each Shuttered Ward specimen, render four views and test its skinned GLB in WebGL."""
import hashlib,sys,json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
w=Path(__file__).resolve().parent;b=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
def finish(slug):
    s=slug.replace('_','-');d=w/'polished-renders'/slug;m=d/(s+'-authored.glb');joint={'sheet_orderly':'fore.near.L','curtain_listener':'cloth.hem'}[slug]
    for script,params in [('build-'+s,[]),('render-actor-studio',['--',m,d])]:
        with (w/(s+'-'+script+'.log')).open('w') as log:subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/(script+'.py'),*params],stdout=log,stderr=subprocess.STDOUT,check=True)
    result=json.loads(subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',m,joint,w.parent/'outputs'/(s+'-pose.png')],env=env,text=True).strip().splitlines()[-1])
    result.update(model=m.name,sha256=hashlib.sha256(m.read_bytes()).hexdigest());(d/'webgl-pose-review.json').write_text(json.dumps(result,indent=2));print(s,result['changedPixels'],flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(finish,sys.argv[1:]))
