"""Verify each of the nine named Afterward mutants and their source and runtime receipts."""
import hashlib
import json
import sys
from pathlib import Path
front, rear, stage = map(Path, sys.argv[1:4])
actors = sys.argv[4:] or 'hesta_moor cella_under jeth_bow sera_tillow orven_tack mila_thrum davo_keel fara_winn irin_baleen'.split()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def require(value, note):
    if not value:
        raise ValueError(note)
for actor in actors:
    directory=stage/actor
    report=json.loads((directory/'review.json').read_text('utf8'))
    digest=sha(directory/'model.glb')
    require(digest==report['sha256']==report['webgl']['sha256'],actor+' shape digest')
    for v in ('front','side','rear','combat'):
        require(sha(directory/(v+'.webp'))==report['views'][v],actor+' '+v)
    require(sha(front/(actor+'.webp'))==report['referenceSha256'],actor+' front art')
    require(sha(rear/(actor+'-rear.webp'))==report['reversePainting']['sha256'],actor+' rear art')
    require(report['pose']['restError']<.0001 and all(t['movedVertices']>0 and t['stationaryVertices']>0 for t in report['pose']['controls'].values()),actor+' Blender deformation')
    p=report['webgl']
    require(0<p['movedVertices']<p['sampledVertices'] and p['changedPixels']>0 and p['modelPixels']>=170,actor+' client WebGL')
print(json.dumps({'mutants':len(actors),'renderHashes':4*len(actors),'referenceHashes':2*len(actors),'blenderProofs':len(actors),'webglProofs':len(actors)}))
