"""Recheck saved skinned drafts in the client loader when their file digest changes."""
from pathlib import Path
import hashlib,json,os,shutil,struct,subprocess
w=Path(__file__).resolve().parent
runner=w/'GAME/tools/gallery/test-actor-runtime.mjs'
browser=os.getenv('ACTOR_REVIEW_BROWSER') or shutil.which('chrome') or 'C:/Program Files/Google/Chrome/Application/chrome.exe'
env=dict(os.environ,ACTOR_REVIEW_BROWSER=browser)
rows=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
preferred=['screen.hinge','axle.01','port.strut','charm.port.outer','port.return','hawser.4','toll.bell','upper_arm.L','arm.L','fore.near.upper','tail.2']
success=0;failures=[]
for row in rows:
 d=w/'actor-drafts'/row['key'];name=d.name.replace('_','-')
 models=[d/(name+'-authored.glb'),d/'landmark-surface-tunic-rig.glb',d/'rig-draft.glb',d/'landmark-rig.glb']
 selection=d/'selected-skin-draft.json'
 if selection.exists():
  selected=json.loads(selection.read_text())
  candidate=d/selected['model']
  if candidate.is_file() and hashlib.sha256(candidate.read_bytes()).hexdigest()==selected['sha256']:
   models.insert(3,candidate)
 supported=d/'supported-skin-draft.json'
 if supported.exists():
  trial=json.loads(supported.read_text())
  candidate=d/trial['model']
  if trial['accepted'] and candidate.is_file() and hashlib.sha256(candidate.read_bytes()).hexdigest()==trial['sha256']:
   models.insert(3,candidate)
 if row['key']=='origins/bell_warden':models.insert(0,w/'bell-warden-rig-draft.glb')
 model=next((g for g in models if g.is_file()),None)
 if model is None:continue
 raw=model.read_bytes();doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 if not doc.get('skins'):continue
 joints=[doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
 joint=next((j for j in preferred if j in joints),joints[1])
 digest=hashlib.sha256(raw).hexdigest();target=d/'webgl-pose-review.json'
 if target.exists():
  old=json.loads(target.read_text())
  if old.get('sha256')==digest and old.get('joint')==joint and old.get('changedPixels',0)>0:
   success+=1;continue
 result=subprocess.run(['node',runner,model,joint],env=env,capture_output=True,text=True)
 if result.returncode:
  failures.append(row['key']);(d/'webgl-pose-failure.log').write_text(result.stderr);continue
 record=json.loads(result.stdout.strip().splitlines()[-1])
 record.update(model=model.name,sha256=digest);target.write_text(json.dumps(record,indent=2))
 success+=1;print(row['key'],joint,record['changedPixels'],flush=True)
print('Passed',success,'failed',failures,flush=True)
if failures:raise SystemExit(1)

import sys
subprocess.run([sys.executable,w/'export-pose-checks.py'],check=True)
