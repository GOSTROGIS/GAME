"""Verify each requested public actor profile, full GLB, thumbnail and four-view sheet for the deployed revision."""
import concurrent.futures, hashlib, json, re, sys, time
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
pages=Path(sys.argv[1]);keys=sys.argv[2:];assert len(set(keys))==len(keys)>0
catalog=json.loads((pages/'site/model-catalog/catalog.json').read_text())
base='https://gostrogis.github.io/GAME/'
revision=catalog['revision']
def fetch(url):
    req=Request(url,headers={'User-Agent':'Hollow March published artwork check'})
    for i in range(3):
        try:
            with urlopen(req,timeout=60) as response:return response.read()
        except OSError:
            if i==2:raise
            time.sleep(2**i)
def check(key):
    item=catalog['actors'][key];prefix,slug=key.split('/')
    profile='bestiary/forms/'+slug+'/' if prefix=='bestiary' else 'characters/'+key+'/'
    html=fetch(base+profile+'?verification='+revision).decode()
    name=key.replace('/','-')+'.webp'
    assert '/models/front/'+name in html, key
    for mode in ('front','views'):
        path='models/'+mode+'/'+name
        assert hashlib.sha256(fetch(base+path+'?verification='+revision)).digest()==hashlib.sha256((pages/'dist/gallery'/path).read_bytes()).digest()
    model=fetch('https://media.githubusercontent.com/media/GOSTROGIS/GAME/'+revision+'/actor-production/'+quote(item['model'])+'?fullcheck=1')
    assert model.startswith(b'glTF') and len(model)==item['bytes'] and hashlib.sha256(model).hexdigest()==item['sha256'] and item['webgl'],key
    return len(model)
assert revision in fetch(base+'models/?verification='+revision).decode()
with concurrent.futures.ThreadPoolExecutor(3) as pool:sizes=list(pool.map(check,keys))
print(f'{len(keys)} linked public profiles, {2*len(keys)} byte-matched Pages images and {len(keys)} full public GLBs verified ({sum(sizes):,} bytes) at {revision}')
