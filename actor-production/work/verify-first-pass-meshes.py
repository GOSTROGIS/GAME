"""Verify one saved first-pass mesh per canonical actor, with a recoverable file hash."""
from pathlib import Path
import csv,hashlib,json,struct
import numpy as np
w=Path(__file__).resolve().parent;repo=w/'GAME';report=w.parent/'outputs/actor-mesh-inventory.csv'
roster=json.loads((repo/'assets/3d/actors/roster.json').read_text())
assert len(roster)==len({r['key'] for r in roster})==298
records=[]
for row in roster:
    key=row['key'];d=w/'actor-drafts'/key
    path=w/'bell-warden-rig-draft.glb' if key=='origins/bell_warden' else d/'mesh.glb'
    raw=path.read_bytes()
    magic,version,total,n,kind=struct.unpack_from('<4sIIII',raw)
    assert (magic,version,total,kind)==(b'glTF',2,len(raw),0x4e4f534a),key
    doc=json.loads(raw[20:20+n]);bn,bk=struct.unpack_from('<II',raw,20+n)
    assert bk==0x004e4942 and 28+n+bn==len(raw),key
    def array(index):
        a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
        dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        width={'VEC3':3,'SCALAR':1}[a['type']]
        start=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],width),dtype=dt,buffer=raw,offset=start,strides=(v.get('byteStride',dt.itemsize*width),dt.itemsize))
    vertices=triangles=0
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            assert p.get('mode',4)==4,key
            pos=array(p['attributes']['POSITION']);idx=array(p['indices']).ravel()
            assert len(pos)>=3 and np.isfinite(pos).all() and idx.size%3==0 and idx.max()<len(pos),key
            assert np.any(np.ptp(pos,axis=0)>1.e-6),key
            vertices+=len(pos);triangles+=idx.size//3
    assert triangles>0,key
    records.append((key,row['name'],row['family'] or '',path.relative_to(w).as_posix(),vertices,triangles,hashlib.sha256(raw).hexdigest()))
with report.open('w',newline='',encoding='utf-8') as stream:
    writer=csv.writer(stream);writer.writerow(['actor','name','family','firstPassFileUnderWork','vertices','triangles','sha256']);writer.writerows(records)
for group in ['origins','cast','bestiary']:print(group,sum(r[0].startswith(group+'/') for r in records))
print('Validated 298 GLB containers, finite positions and triangle indices;',len({r[-1] for r in records}),'distinct payload hashes.')
