"""Restore March actors, validate a studio checkout, and package a reviewed sculpt for GAME."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import zipfile

ROOT = Path(__file__).resolve().parent
INDEX = json.loads((ROOT / 'roster.json').read_text(encoding='utf8'))
ACTORS = {item['id']: item for item in INDEX['actors']}
ANGLES = ('front','side','rear','combat')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def json_digest(value):
    return digest(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf8'))

def validated_glb(data):
    if data[:4] != b'glTF' or struct.unpack_from('<II',data,4) != (2,len(data)):
        raise ValueError('Invalid binary glTF')
    length = struct.unpack_from('<I',data,12)[0]
    obj = json.loads(data[20:20+length])
    if not obj.get('skins') or not obj.get('meshes'):
        raise ValueError('Expected poseable game mesh')
    return obj

def open_package(actor):
    path = ROOT / 'actors' / (actor+'.zip')
    if digest(path.read_bytes()) != ACTORS[actor]['sha256']:
        raise ValueError(f'{path} differs from its index. Run git lfs pull.')
    return zipfile.ZipFile(path)

def restore(actor, dest):
    with open_package(actor) as bundle:
        for entry in bundle.infolist():
            path = (dest / entry.filename).resolve()
            if not path.is_relative_to(dest.resolve()):
                raise ValueError('Unsafe archive entry')
        bundle.extractall(dest)
    extra = ROOT / 'rear-references' / (actor+'.webp')
    if extra.exists():
        p=dest/'march-back-paintings'/(actor+'-rear.webp')
        p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(extra,p)
    print(dest/'march-painted-candidates'/(actor+'.glb'))

def verify_base():
    proofs=json.loads((ROOT/'runtime-checks.json').read_text())
    if len(ACTORS)!=INDEX['expected'] or set(proofs)!={a+'.glb' for a in ACTORS}:
        raise ValueError('Roster or runtime proof set changed')
    for actor,row in ACTORS.items():
        with open_package(actor) as z:
            base='march-painted-candidates/'+actor
            model=z.read(base+'.glb');validated_glb(model)
            rec=json.loads(z.read(base+'-verified.json'));web=proofs[actor+'.glb']
            assert digest(model)==row['candidate']==rec['sha256']==web['sha256']
            assert web['movedVertices']>0 and web['changedPixels']>0
            assert digest(z.read('march-concepts/'+actor+'.webp'))==rec['sourcePainting']
            for v in ('study','side','rear','combat'):
                assert digest(z.read(base+'-'+v+'.webp'))==rec['views'][v]
        reverse=ROOT/'rear-references'/(actor+'.webp')
        if row.get('rearSha256'):assert digest(reverse.read_bytes())==row['rearSha256']
    for manifest in (ROOT/'submissions').glob('*/submission.json'):
        validate_submission(manifest.parent)
    print(f"Verified {len(ACTORS)} actor packages, paintings, four-angle renders and exact game-loader receipts.")

def validate_submission(folder, create=False):
    actor=folder.name
    if actor not in ACTORS:raise ValueError('Actor belongs in a different studio')
    model=(folder/'model.glb').read_bytes();validated_glb(model)
    web=json.loads((folder/'webgl.json').read_text())
    notes=json.loads((folder/'review.json').read_text())
    if web.get('sha256')!=digest(model) or not (0<web['movedVertices']<web['sampledVertices']) or web['changedPixels']<=0:
        raise ValueError('Supply a matching game-loader pose receipt')
    with open_package(actor) as z:
        original=digest(z.read('march-concepts/'+actor+'.webp'))
    if notes.get('decision')!='publish' or notes.get('portraitSha256')!=original or not all(str(notes.get(k,'')).strip() for k in ('silhouette','rear')):
        raise ValueError('Record individual front, profile and rear review against the source portrait')
    hashes={}
    for v in ANGLES:
        data=(folder/(v+'.webp')).read_bytes()
        if data[:4]!=b'RIFF' or data[8:12]!=b'WEBP':raise ValueError('Invalid '+v+' render')
        hashes[v]=digest(data)
    if len(set(hashes.values()))!=4:raise ValueError('Four distinct angles are required')
    manifest={'actor':actor,'group':INDEX['group'],'modelSha256':digest(model),'portraitSha256':original,'views':hashes,
              'reviewSha256':json_digest(notes),'webglSha256':json_digest(web)}
    path=folder/'submission.json'
    if create:path.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    elif json.loads(path.read_text())!=manifest:raise ValueError('Stale submission manifest: '+actor)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('verify')
    r=sub.add_parser('restore');r.add_argument('actor',choices=ACTORS);r.add_argument('dest',type=Path)
    p=sub.add_parser('submit');p.add_argument('actor',choices=ACTORS)
    args=parser.parse_args()
    if args.cmd=='verify':verify_base()
    if args.cmd=='restore':restore(args.actor,args.dest)
    if args.cmd=='submit':validate_submission(ROOT/'submissions'/args.actor,create=True)
