"""Finish and assess cast candidates independently so a rejected pose never replaces live artwork."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,os,sys,json,hashlib
w=Path(__file__).resolve().parent;b=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
def candidate(s):
    out=w/'polished-renders'/s;model=out/(s.replace('_','-')+'-cast-rig.glb')
    def blender(script,params):
        with (out/(script+'.log')).open('w') as log:
            subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/(script+'.py'),'--',*params],stdout=log,stderr=subprocess.STDOUT,check=True)
    blender('finish-cast-skin',[s]);blender('check-measured-extremities',[s])
    blender('render-actor-studio',[model,out])
    result=json.loads(subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',model,'hand.R',out/'pose.png'],env=env,text=True).strip().splitlines()[-1]);result.update(model=model.name,sha256=hashlib.sha256(model.read_bytes()).hexdigest());(out/'webgl-pose-review.json').write_text(json.dumps(result,indent=2));print(s,result['changedPixels'],flush=True)
with ThreadPoolExecutor(2) as pool:
    tasks={s:pool.submit(candidate,s) for s in sys.argv[1:]};errors=[]
    for s,j in tasks.items():
        try:j.result()
        except Exception as exc:errors.append((s,str(exc)))
if errors:sys.exit(str(errors))
