"""Verify every staged beast model, its source art, all four render hashes, and both rig proofs."""
import argparse
import hashlib
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('stage', type=Path)
args = parser.parse_args()
repo = Path(__file__).resolve().parents[3]
here = Path(__file__).resolve().parent
beasts = json.loads((repo / 'packages/content/src/saint-procession.json').read_text('utf8'))['beasts']
reverse = json.loads((here / 'surface/sources.json').read_text('utf8'))
views = ('front', 'side', 'rear', 'combat')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def require(condition, issue):
    if not condition:
        raise ValueError(issue)
require(len(beasts) == len({r['id'] for r in beasts}) == 20, 'Canonical saint beast roster changed')
total_bytes = 0
for record in beasts:
    actor = record['id']
    folder = args.stage / actor
    report = json.loads((folder / 'review.json').read_text('utf8'))
    model = folder / 'model.glb'
    hashed = digest(model)
    require(report['id'] == actor and report['sha256'] == hashed, actor + ' model hash mismatch')
    total_bytes += model.stat().st_size
    require(report['referenceSha256'] == digest(repo / 'site/infirmary/procession' / (actor + '.webp')), actor + ' art hash mismatch')
    require(report['reversePainting'] == reverse[actor], actor + ' reverse study mismatch')
    for view in views:
        png = folder / (view + '.webp')
        require(report['views'][view] == digest(png) and png.read_bytes()[8:12] == b'WEBP', actor + ' view ' + view)
    pose = report['pose']
    require(pose['restError'] < .0001 and len(pose['controls']) >= 2, actor + ' Blender pose')
    for name, proof in pose['controls'].items():
        require(proof['movedVertices'] > 0 and proof['stationaryVertices'] > 0, actor + ' Blender control ' + name)
    web = report['webgl']
    require(web['sha256'] == hashed and web['changedPixels'] > 0 and web['modelPixels'] >= 170, actor + ' WebGL framebuffer')
    require(0 < web['movedVertices'] < web['sampledVertices'], actor + ' WebGL selective movement')
print(json.dumps({'beasts':len(beasts),'hashedRenders':len(beasts)*len(views),'blenderProofs':len(beasts),'webglProofs':len(beasts),'totalModelBytes':total_bytes}))
