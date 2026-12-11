"""Verify the four released families against their actual public profiles and images."""
import concurrent.futures, hashlib, json, sys, time
from pathlib import Path
from urllib.request import Request, urlopen

work = Path(__file__).resolve().parent
pages = Path(sys.argv[1]).resolve()
catalog = json.loads((pages/'site/model-catalog/catalog.json').read_text())
actors = catalog['actors']
families = {'black_sluice','echo_choir','glasswood','ossuary_vermin'}
if '--ward' in sys.argv[2:]:
    families.add('shuttered_ward')
if '--family' in sys.argv:
    families = {sys.argv[sys.argv.index('--family')+1]}
roster = json.loads((work/'GAME/assets/3d/actors/roster.json').read_text())
selected = [row for row in roster if row['family'] in families]
base = 'https://gostrogis.github.io/GAME/'
def live(path):
    for i in range(4):
        try:
            return urlopen(Request(base+path+'?revision='+catalog['revision'],headers={'User-Agent':'Hollow March gallery QA'}),timeout=35).read()
        except OSError:
            if i == 3: raise
            time.sleep(2+i*2)
family_forms = {r['key'].split('/')[1] for r in selected}
required_forms = set(sys.argv[sys.argv.index('--forms')+1:]) if '--forms' in sys.argv else family_forms
assert required_forms and required_forms <= family_forms
def check(row):
    key = row['key']
    slug = key.split('/')[1]
    if slug in required_forms: assert actors[key]['webgl']
    contents = live('bestiary/forms/'+slug+'/')
    flat = row['name'].encode()
    assert flat in contents or slug.encode() in contents
    for section in ('front','views'):
        path = 'models/'+section+'/'+key.replace('/','-')+'.webp'
        assert hashlib.sha256(live(path)).digest() == hashlib.sha256((pages/'dist/gallery'/path).read_bytes()).digest()
assert len(actors) == len({a['sha256'] for a in actors.values()}) == 298
assert selected and (len(families) == 1 or len(selected) == (42 if len(families) == 5 else 36)), [(f,len([r for r in selected if r['family']==f])) for f in families]
for f in families:
    index = live('bestiary/families/'+f+'/')
    for row in selected:
        if row['family'] == f: assert ('/forms/'+row['key'].split('/')[1]+'/').encode() in index
with concurrent.futures.ThreadPoolExecutor(8) as pool: list(pool.map(check,selected))
print(f'{len(families)} family indexes, {len(selected)} linked profiles, {2*len(selected)} exact public images, {len(actors)} distinct GLBs')
print('Tested rigs by section', {s:sum(v['webgl'] for k,v in actors.items() if k.startswith(s+'/')) for s in {k.split('/')[0] for k in actors}})
