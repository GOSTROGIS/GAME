"""Publish a reviewed bestiary family and record the public model, art and CI checks."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

work = Path(__file__).resolve().parent
pages = Path(sys.argv[1])
python = sys.executable
family = sys.argv[2] if len(sys.argv) > 2 else 'shuttered_ward'
slugs = sys.argv[3:] or ['wax_nurse','night_physician']
roster = json.loads((work/'GAME/assets/3d/actors/roster.json').read_text())
category = 'cast' if family == 'cast' else 'bestiary'
families = family.split(',')
members = {r['key'].split('/')[-1] for r in roster if r['family'] in families or (category=='cast' and r['key'].startswith('cast/'))}
assert slugs and set(slugs) <= members
title = ' and '.join(f.replace('_',' ').title() for f in families)
keys = [category+'/'+slug for slug in slugs]
def run(args, cwd=work):
    subprocess.run(args, check=True, cwd=cwd)

for key in keys:
    slug = key.split('/')[1]
    folder = work/'polished-renders'/slug
    hashes = [json.loads((folder/name).read_text(encoding='utf-8-sig'))['sha256']
              for name in ['encounter-pose-review.json','webgl-pose-review.json','polish-source.json']]
    assert len(set(hashes)) == 1, (slug,hashes)

if category == 'bestiary':
    for f in families:
        selected = [r['key'].split('/')[-1] for r in roster if r['family']==f and r['key'].split('/')[-1] in slugs]
        assert selected
        run([python,work/'family-studio-sheet.py',f,*selected])
partial = os.environ.get('GALLERY_RELEASE_MODE') == 'partial'
message = f'Complete {title} encounter rigs and studio renders' if category == 'bestiary' else 'Refine ' + ', '.join(r['name'] for r in roster if r['key'] in keys) + ' with articulated portrait details'
if partial:
    message = 'Rebuild ' + ', '.join(r['name'] for r in roster if r['key'] in keys)
run([python,work/'release-actor-repairs.py',pages,message,*keys])
sha = subprocess.check_output(['git','rev-parse','HEAD'],cwd=pages,text=True).strip()
if category == 'bestiary':
    for f in families:
        selected = [r['key'].split('/')[-1] for r in roster if r['family']==f and r['key'].split('/')[-1] in slugs]
        run([python,work/'check-four-public-families.py',pages,'--family',f,*(['--forms',*selected] if partial else [])])
    run([python,work/'sync-open-art-review.py',pages])
else:
    for key in keys:
        url='https://gostrogis.github.io/GAME/characters/'+key+'/?verify='+sha
        with urlopen(Request(url,headers={'User-Agent':'Hollow March gallery checks'}),timeout=30) as response:
            html=response.read()
        assert ('/models/front/'+key.replace('/','-')+'.webp').encode() in html
    run([python,work/'review-bestiary-outlines.py','--cast'])
for t in ['data','assets3d','raster-art-validator','concept-art-privacy']:
    run(['node','tests/'+t+'.mjs'],pages)
run([python,work/'GAME/tools/gallery/checkpoint-actors.py',work])
repo = work/'GAME'
run(['git','add','--','actor-production'],repo)
run(['git','-c','core.whitespace=cr-at-eol,-blank-at-eof','diff','--cached','--check'],repo)
changes = subprocess.run(['git','diff','--cached','--quiet'],cwd=repo).returncode
if changes == 1:
    run(['git','commit','-qm',f'Save verification records for the {title} gallery'],repo)
    run(['git','push','origin','actor-production'],repo)
else:
    assert changes == 0
run([python,repo/'tools/gallery/verify-actor-checkpoint.py','HEAD'])
url = 'https://api.github.com/repos/GOSTROGIS/GAME/actions/runs?head_sha='+sha
for attempt in range(100):
    try:
        with urlopen(Request(url,headers={'User-Agent':'Hollow March gallery review'}),timeout=25) as response:
            runs = json.load(response)['workflow_runs']
    except OSError:
        time.sleep(20)
        continue
    results = {r['name']:[r['status'],r['conclusion'],r['html_url']] for r in runs if r['head_sha']==sha}
    (work/(family+'-final-ci.json')).write_text(json.dumps(results,indent=2))
    if all(results.get(k,['missing'])[0]=='completed' for k in ['Gallery Pages','Acceptance']):
        assert all(results[k][1]=='success' for k in ['Gallery Pages','Acceptance']), results
        print(sha, results)
        break
    time.sleep(20)
else:
    raise TimeoutError('Still waiting for both workflows on '+sha)
