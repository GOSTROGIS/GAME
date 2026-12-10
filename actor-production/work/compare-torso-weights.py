"""Try torso-supported weights. Keep an export only if strain and matched movement improve."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
w=Path(__file__).resolve().parent
bl=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
distal='--distal' in sys.argv
variant='landmark-distal-torso-inset' if distal else 'landmark-torso-inset'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def measure(path):
    v=json.loads(path.read_text()).values()
    return {'doubleEdges':sum(s['edgesStretchedDouble'] for s in v),'peak':max(s['maxStretch'] for s in v)}
def run(script,args,log):
    with log.open('w') as stream:
        subprocess.run([bl,'-b','-t','2','--python-exit-code','1','-P',w/script,'--',*args],env=env,stdout=stream,stderr=subprocess.STDOUT,check=True)
for entry in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()):
    if entry['family']:continue
    d=w/'actor-drafts'/entry['key'];pick=d/'selected-skin-draft.json'
    if not pick.exists() or list(d.glob('*-authored.glb')) or (d/'landmark-surface-tunic-rig.glb').exists():continue
    base=d/json.loads(pick.read_text())['model']
    if not base.is_file():continue
    model=d/(variant+'-rig.glb');report=d/'supported-skin-draft.json';basehash=digest(base)
    if report.exists():
        old=json.loads(report.read_text())
        if old.get('priorSha256')==basehash and (old['accepted'] or (model.exists() and old.get('sha256')==digest(model))):continue
    run('rig-from-landmarks.py',[entry['key'],'--inset','--torso-residual']+(['--distal-emphasis'] if distal else []),d/'torso-trial.log')
    old_report=d/('deformation-review.json' if base.name=='landmark-rig.glb' else base.name.replace('-rig.glb','-deformation.json'))
    previous=measure(old_report);trial=measure(d/(variant+'-deformation.json'))
    motion=d/('distal-motion-review.json' if distal else 'torso-motion-review.json')
    run('compare-exported-motion.py',[base,model,motion],d/'torso-motion.log')
    ok=(json.loads(motion.read_text())['preserved'] and trial['peak']<previous['peak'] and trial['doubleEdges']<previous['doubleEdges'])
    record=dict(accepted=ok,model=model.name,sha256=digest(model),prior=base.name,priorSha256=basehash,previous=previous,trial=trial)
    report.write_text(json.dumps(record,indent=2))
    print(entry['key'],ok,round(previous['peak'],2),round(trial['peak'],2),flush=True)
