"""Cross-check the twenty staged character deliveries against canonical art and the measured pose receipts."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def image_size(path):
    raw=path.read_bytes()
    assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP',path
    kind=raw[12:16]
    if kind==b'VP8X':
        return 1+int.from_bytes(raw[24:27],'little'),1+int.from_bytes(raw[27:30],'little')
    if kind==b'VP8 ':
        return struct.unpack_from('<HH',raw,26)
    if kind==b'VP8L':
        bits=struct.unpack_from('<I',raw,21)[0]
        return (bits&16383)+1,((bits>>14)&16383)+1
    raise ValueError((path,kind))

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('stage',type=Path)
parser.add_argument('--output',type=Path)
options=parser.parse_args()
here=Path(__file__).resolve().parent
repo=here.parents[2]
specs=json.loads((here/'landmarks.json').read_text(encoding='utf-8-sig'))
ids=['vesper_cant','sister_sile','orrin_wake',*specs]
assert len(ids)==20 and len(set(ids))==20
audit={}
seen=set()
for id in ids:
    folder=options.stage/id
    ref=repo/'site/infirmary'/('procession' if id in specs else '')/(id+'.webp')
    model=folder/'model.glb'
    check=json.loads((folder/'review.json').read_text())
    assert sha(model)==check['sha256'] and sha(ref)==check['referenceSha256'],id
    assert sha(here/'references'/(id+'-rear.webp'))==check['rearReferenceSha256'],id
    assert check['sha256'] not in seen
    seen.add(check['sha256'])
    payload=model.read_bytes()
    magic,version,total,json_size,kind=struct.unpack_from('<4sIIII',payload)
    assert (magic,version,total,kind)==(b'glTF',2,len(payload),0x4e4f534a),id
    gltf=json.loads(payload[20:20+json_size])
    assert len(gltf['skins'][0]['joints'])>=18
    assert all('bufferView' in im and im['mimeType'] in ('image/jpeg','image/png') for im in gltf['images'])
    assert len(gltf['images'])>=2
    assert all('JOINTS_0' in pr['attributes'] and 'WEIGHTS_0' in pr['attributes'] for mesh in gltf['meshes'] for pr in mesh['primitives'])
    names={clip['name'] for clip in gltf.get('animations',[])}
    assert names==({'Idle','Move','Attack','Hit'} if id=='vesper_cant' else set()),id
    for angle in ['front','side','rear','combat']:
        view=folder/(angle+'.webp')
        assert sha(view)==check['views'][angle] and image_size(view)==(512,512),(id,angle)
    assert len(set(check['views'].values()))==4
    assert all(row['travel']>.003 and row['drift']<.00005 for row in check['independentControls'].values())
    # Read the positive-weight joint indices out of the final embedded binary.
    # This catches a secondary tool that appears correctly placed but follows the wrong wrist.
    witnesses={'ada_quill':('Writing quill','hand.R'),'iria_lens':('Hand-ground glass','hand.L'),
        'aurel_seam':('Patient shroud','hand.L'),'mother_tallow':('Spoon bowl','hand.L'),
        'cera_loom':('Implement · chased shaft','hand.L'),'tomas_vane':('Implement · document','hand.L'),
        'linn_spoke':('Side lantern','hand.L'),'edda_key':('Ward keys','hand.L')}
    if id in witnesses:
        term,wrist=witnesses[id];joint_names=[gltf['nodes'][n]['name'] for n in gltf['skins'][0]['joints']]
        bi=28+json_size
        def packed_rows(index):
            accessor=gltf['accessors'][index];view=gltf['bufferViews'][accessor['bufferView']]
            fmt={5121:'B',5123:'H',5126:'f'}[accessor['componentType']]
            stride=view.get('byteStride',struct.calcsize('<4'+fmt));first=bi+view.get('byteOffset',0)+accessor.get('byteOffset',0)
            return (struct.unpack_from('<4'+fmt,payload,first+i*stride) for i in range(accessor['count']))
        weighted=set()
        for mesh in gltf['meshes']:
            if term not in mesh['name']:continue
            for pr in mesh['primitives']:
                attrs=pr['attributes']
                for js,weights in zip(packed_rows(attrs['JOINTS_0']),packed_rows(attrs['WEIGHTS_0'])):
                    weighted.update(joint_names[j] for j,w in zip(js,weights) if w>0)
        assert wrist in weighted,(id,term,wrist,weighted)
    audit[id]={'sha256':check['sha256'],'encodedBytes':len(payload),'poseControls':len(check['independentControls']),'joints':len(gltf['skins'][0]['joints']),'images':len(gltf['images']),'clips':sorted(names)}
if options.output:
    options.output.write_text(json.dumps(audit,indent=2))
print(f"Validated {len(audit)} independent skinned GLBs, 80 square Cycles views, 40 reference paintings and {sum(r['poseControls'] for r in audit.values())} independently exercised controls.")

