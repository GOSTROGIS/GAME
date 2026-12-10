"""Repair nonfinite normals in a pre-existing baked GLB while preserving its UV atlas."""
from pathlib import Path
import json,struct,sys
import numpy as np
src,dst=map(Path,sys.argv[1:])
raw=src.read_bytes();length=struct.unpack_from('<I',raw,12)[0]
doc=json.loads(raw[20:20+length]);binary=bytearray(raw[28+length:])
def view(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
 dt={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
 width={'VEC3':3,'SCALAR':1}[a['type']]
 assert v.get('byteStride',np.dtype(dt).itemsize*width)==np.dtype(dt).itemsize*width
 return np.frombuffer(binary,dtype=dt,count=a['count']*width,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
fixed=0
for mesh in doc['meshes']:
 for prim in mesh['primitives']:
  attrs=prim['attributes'];accessor=attrs['NORMAL'];norm=view(accessor)
  bad=~np.isfinite(norm).all(1)|(np.linalg.norm(norm,axis=1)<1.e-6)
  if not bad.any():continue
  pos=view(attrs['POSITION']);tri=view(prim['indices']).reshape(-1,3)
  xyz=pos[tri];area=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
  sums=np.zeros_like(norm)
  for k in range(3):np.add.at(sums,tri[:,k],area)
  # A degenerate UV-seam vertex may represent the same point as a valid neighbour.
  available=np.isfinite(norm).all(1)&~bad
  from scipy.spatial import cKDTree
  for i in np.flatnonzero(bad):
   size=np.linalg.norm(sums[i])
   if size>1.e-12:norm[i]=sums[i]/size
   else:
    if 'tree' not in locals():tree=cKDTree(pos[available]);valid_ids=np.flatnonzero(available)
    norm[i]=norm[valid_ids[tree.query(pos[i])[1]]]
  assert np.isfinite(norm).all()
  doc['accessors'][accessor].update(min=norm.min(0).tolist(),max=norm.max(0).tolist())
  fixed+=int(bad.sum())
encoded=json.dumps(doc,allow_nan=False,separators=(',',':')).encode();encoded+=b' '*((-len(encoded))%4)
out=struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(binary),len(encoded),0x4e4f534a)+encoded+struct.pack('<II',len(binary),0x004e4942)+binary
dst.write_bytes(out);print('Repaired',fixed,'normals in existing atlas')
