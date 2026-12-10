"""Build and measure individually traced humanoid bestiary skins; prepare paired visual reviews."""
import os,subprocess,json
from pathlib import Path
w=Path(__file__).resolve().parent
bl=next((w/'portable-blender').glob('*/blender.exe'))
env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
for trace in sorted((w/'actor-drafts/bestiary').glob('*/traced-joints.json')):
    d=trace.parent;key='bestiary/'+d.name
    def run(script,args,name):
        with (d/(name+'.log')).open('w') as f:
            subprocess.run([bl,'-b','-t','2','--python-exit-code','1','-P',w/script,'--',*args],stdout=f,stderr=subprocess.STDOUT,check=True,env=env)
    run('rig-from-landmarks.py',[key,'--traced','--inset'],'traced-base')
    run('rig-from-landmarks.py',[key,'--traced','--inset','--torso-residual','--distal-emphasis'],'traced-torso')
    base=d/'landmark-traced-inset-rig.glb';trial=d/'landmark-traced-distal-torso-inset-rig.glb'
    motion=d/'traced-motion.json'
    run('compare-exported-motion.py',[base,trial,motion],'traced-motion')
    summary={}
    for model in (base,trial):
        report=json.loads((d/(model.name.replace('-rig.glb','-deformation.json'))).read_text())
        summary[model.name]=dict(peak=max(p['maxStretch'] for p in report.values()),doubled=sum(p['edgesStretchedDouble'] for p in report.values()),distal=all(p['distalVertices']>=8 and (p['medianTravel'] or 0)>.02 for p in report.values()))
    a,b=summary[base.name],summary[trial.name]
    pick=trial if b['distal'] and json.loads(motion.read_text())['preserved'] and b['peak']<a['peak'] and b['doubled']<a['doubled'] else base
    summary['selected']=pick.name
    (d/'traced-trial-review.json').write_text(json.dumps(summary,indent=2))
    run('review-actor.py',[pick,d/'traced-step-views','--step'],'traced-step')
    print(key,pick.name,summary[pick.name],flush=True)
