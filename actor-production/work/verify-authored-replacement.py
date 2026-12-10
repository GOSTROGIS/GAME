"""Render and runtime-test an authored replacement before updating its review record."""
from pathlib import Path
import hashlib,sys,shutil,subprocess,json,os
w=Path(__file__).resolve().parent
key,joint=sys.argv[1:]
d=w/'actor-drafts'/key
stem=d.name.replace('_','-');model=d/(stem+'-authored.glb')
out=d/'individual-design-views';bl=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
with (d/'authored-rest-render.log').open('w') as fp:
    subprocess.run([bl,'-b','-t','3','--python-exit-code','1','-P',w/'review-actor.py','--',model,out],check=True,stdout=fp,stderr=subprocess.STDOUT)
result=subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',model,joint,w.parent/'outputs'/(stem+'-pose.png')],env=env,text=True)
record=json.loads(result.splitlines()[-1]);record.update(model=model.name,sha256=hashlib.sha256(model.read_bytes()).hexdigest())
(d/'webgl-pose-review.json').write_text(json.dumps(record,indent=2))
(out/'review-source.json').write_text(json.dumps([model.name,model.stat().st_size,model.stat().st_mtime_ns]))
shutil.copy2(model,w.parent/'outputs'/(stem+'-rig.glb'))
print(key,record['bones'],'bones',record['changedPixels'],'changed pixels',flush=True)
