"""Build, browser-pose and render both restored arc models."""
from pathlib import Path
import hashlib,json,subprocess,os,sys
w=Path(__file__).resolve().parent;b=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
for slug,joint in [('meridian_widow','arc.L'),('horizon_kneeler','orbit')]:
    if len(sys.argv)>1 and slug not in sys.argv[1:]:continue
    d=w/'actor-drafts/bestiary'/slug
    model=d/(slug.replace('_','-')+'-authored.glb')
    with (w/(slug+'-build.log')).open('w') as log:
        subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/'restore-horizon-arcs.py','--',slug],stdout=log,stderr=subprocess.STDOUT,check=True)
    data=json.loads(subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',model,joint,w.parent/'outputs'/(slug+'-pose.png')],env=env,text=True).strip().splitlines()[-1])
    data.update(model=model.name,sha256=hashlib.sha256(model.read_bytes()).hexdigest());(d/'webgl-pose-review.json').write_text(json.dumps(data,indent=2))
    with (w/(slug+'-render.log')).open('w') as log:
        subprocess.run([b,'-b','-t','3','--python-exit-code','1','-P',w/'render-actor-studio.py','--',model,w/'polished-renders'/slug],stdout=log,stderr=subprocess.STDOUT,check=True)
    print(slug,data['changedPixels'],flush=True)

