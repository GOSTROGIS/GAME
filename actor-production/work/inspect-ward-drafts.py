import json,struct
from pathlib import Path
for k in ('wax_nurse','night_physician','matron_empty_beds','house_that_cares'):
 p=Path('work/actor-drafts/bestiary')/k/'textured.glb'
 a=p.read_bytes();d=json.loads(a[20:20+struct.unpack_from('<I',a,12)[0]])
 print(k,len(d.get('skins',[])),len(d.get('animations',[])),[x.get('name') for x in d['nodes']][:35])
