"""Compare two measured skin drafts per humanoid, recording the better tested export."""
import hashlib,json,os,subprocess
from pathlib import Path
w=Path(__file__).resolve().parent
blender=next((w/'portable-blender').glob('*/blender.exe'))
script=w/'rig-from-landmarks.py'
env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
for record in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()):
    if record['family']:continue
    d=w/'actor-drafts'/record['key']
    if not (d/'landmark-rig.glb').exists() or not (d/'deformation-review.json').exists():continue
    if list(d.glob('*-authored.glb')) or (d/'landmark-surface-tunic-rig.glb').exists():continue
    other=d/'landmark-surface-deformation.json'
    if not other.exists():
        with (d/'surface-trial.log').open('w') as log:
            subprocess.run([blender,'-b','-t','2','--python-exit-code','1','-P',script,'--',record['key'],'--surface'],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    def stats(path):
        p=json.loads(path.read_text())
        assert set(p)=={'upper_arm.L','upper_arm.R','thigh.L','thigh.R'}
        return dict(doubleEdges=sum(v['edgesStretchedDouble'] for v in p.values()),peak=max(v['maxStretch'] for v in p.values()),
                    mobile=all(v['distalVertices']>=8 and (v['medianTravel'] or 0)>.02 for v in p.values()))
    base=stats(d/'deformation-review.json');trial=stats(other)
    use=trial['mobile'] and (not base['mobile'] or (trial['peak']<=base['peak'] and trial['doubleEdges']<base['doubleEdges']))
    model=d/('landmark-surface-rig.glb' if use else 'landmark-rig.glb')
    report=dict(model=model.name,sha256=hashlib.sha256(model.read_bytes()).hexdigest(),base=base,surface=trial,
                quality='Draft selected from four isolated limb tests; visual review still required.')
    dest=d/'selected-skin-draft.json'
    content=json.dumps(report,indent=2)
    if not dest.exists() or dest.read_text()!=content:dest.write_text(content)
    print(record['key'],model.name,base['doubleEdges'],trial['doubleEdges'],flush=True)
