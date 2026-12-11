"""Refit each identified cast face and four limbs to its own portrait, then render and pose the candidate."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import importlib.util,sys,json,os,subprocess,hashlib
import numpy as np
from scipy.interpolate import RBFInterpolator
from PIL import Image
w=Path(__file__).resolve().parent;b=next((w/'portable-blender').glob('*/blender.exe'))
spec=importlib.util.spec_from_file_location('bake',w/'bake-actor-concept.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
rows={r['key']:r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())}
env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
def cast(slug):
    key='cast/'+slug;d=w/'actor-drafts'/key;out=w/'polished-renders'/slug;out.mkdir(exist_ok=True)
    evidence=json.loads((d/'cast-correspondences.json').read_text());model=np.array(evidence['model']);source=np.array(evidence['source']);confidence=np.array(evidence['confidence'])
    ref=(w/'GAME'/rows[key]['cutout'] if rows[key]['cutout'] else d/'mask-draft.png');im=Image.open(ref).convert('RGBA');yy,xx=np.where(np.asarray(im)[:,:,3]>127);ext=np.array([np.ptp(xx),np.ptp(yy)]);offset=np.array([xx.min(),yy.min()])
    # Global contour guards damp extrapolation away from the face and measured joints.
    aspect=ext[0]/ext[1]; scale=np.array([aspect,1.]);ids=np.array([0,2,5,7,8,9,10,11,12,13,14,15,16,19,20,23,24,25,26,27,28,31,32])
    ids=ids[confidence[ids]>.62]
    anchors=np.array([[0,0],[1,0],[0,.5],[1,.5],[0,1],[1,1],[.5,1]])
    src=np.vstack([model[ids],anchors]);correct=(source[ids]*im.size-offset)/ext-model[ids]
    residual=np.vstack([correct,np.zeros_like(anchors)])
    # Fit the face closely, leaving uncertain clothing and distal landmarks softly registered.
    smooth=np.r_[np.where(ids<11,.000012,.00045),np.repeat(.003,len(anchors))]
    warp=RBFInterpolator(src*scale,residual*scale,smoothing=smooth)
    def project(xy,shape):return (xy+warp(xy*scale)/scale)*ext+offset
    module.bake(d/'mesh.glb',ref,d/'registered.glb',project)
    with (out/'rig.log').open('w') as log:
        subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/'rig-from-landmarks.py','--',key,'--registered','--traced','--distal-emphasis','--torso-residual','--inset','--spread','.085'],stdout=log,stderr=subprocess.STDOUT,check=True)
    if '--prepare' in sys.argv:return
    model=d/'landmark-traced-distal-torso-inset-spread-0.085-rig.glb'
    report=json.loads(model.with_name(model.name.replace('-rig.glb','-deformation.json')).read_text())
    assert all(r['distalVertices']>8 and r['medianTravel']>.008 for r in report.values()),(slug,report)
    outmodel=out/(slug.replace('_','-')+'-cast-rig.glb')
    import shutil
    shutil.copy2(model,outmodel)
    with (out/'render.log').open('w') as log:
        subprocess.run([b,'-b','-t','2','--python-exit-code','1','-P',w/'render-actor-studio.py','--',outmodel,out],stdout=log,stderr=subprocess.STDOUT,check=True)
    result=json.loads(subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',outmodel,'upper_arm.R',out/'pose.png'],env=env,text=True).strip().splitlines()[-1])
    result.update(model=outmodel.name,sha256=hashlib.sha256(outmodel.read_bytes()).hexdigest());(out/'webgl-pose-review.json').write_text(json.dumps(result,indent=2));print(slug,result['changedPixels'],flush=True)
with ThreadPoolExecutor(2) as pool:
    jobs={slug:pool.submit(cast,slug) for slug in sys.argv[1:] if slug != '--prepare'};errors=[]
    for slug,j in jobs.items():
        try:j.result()
        except Exception as exc:errors.append((slug,str(exc)))
if errors:sys.exit(str(errors))

