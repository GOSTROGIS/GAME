"""Export the exact tested GLB hash and joint for every completed browser test."""
import csv,hashlib,json
from pathlib import Path
w=Path(__file__).resolve().parent
rows=[]
for f in sorted((w/'actor-drafts').rglob('webgl-pose-review.json')):
    r=json.loads(f.read_text(encoding='utf-8-sig'))
    d=f.parent
    model=d/r['model']
    if not model.exists():model=w/r['model']
    assert r['sha256']==hashlib.sha256(model.read_bytes()).hexdigest(),f
    assert r['animationClips']==0 and min(r['changedPixels'],r['movedVertices'])>0,f
    rows.append([d.relative_to(w/'actor-drafts').as_posix(),r['joint'],r['bones'],r['skinnedMeshes'],r['changedPixels'],r['peakTravelInModelDiagonals'],r['sha256']])
out=w.parent/'outputs/actor-webgl-joint-checks.csv'
tmp=out.with_suffix('.pending')
with tmp.open('w',newline='') as fp:
    writer=csv.writer(fp)
    writer.writerow(['actor','testedJoint','bones','skinnedMeshes','changedPixels','maximumDisplacementInModelDiagonals','modelSha256'])
    writer.writerows(rows)
tmp.replace(out)
print(len(rows),'matching model hashes, moving joints, zero animation clips')
