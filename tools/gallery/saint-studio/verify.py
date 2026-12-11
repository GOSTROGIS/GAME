"""Reimport staged GLBs. Exercise arms, head, wings and tools independently and preserve the four Vesper clips."""
from pathlib import Path
import json,sys,hashlib,struct
here=Path(__file__).resolve().parent
repo=here.parents[2];args=sys.argv[sys.argv.index('--')+1:];dest=Path(args[0])
specs=json.loads((here/'landmarks.json').read_text(encoding='utf-8-sig'))
decisions={
'vesper_cant':'Split pearl cope, asymmetrical shoulder lamellae, vials and perforated distal pinions. Vesper keeps her independently folding wings and delayed sweep.',
'sister_sile':'Broad gathered hospice mantle, scalloped narrow shoulder plates and a pearl-inlaid foot to the washing basin.',
'orrin_wake':'A narrower tailored back and layered cloth pockets keep his wire hamper visible between his hands.'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
for actor in args[1:]:
    person=actor in specs
    d=dest/actor;model=d/'model.glb'
    orig=here.parent/'saints'/'verify.py'
    check=orig.read_text(encoding='utf-8-sig')
    start=check.index('here=Path(');stop=check.index('bpy.ops.wm.read_factory',start)
    check=check[:start]+"vesper=actor=='vesper_cant'\n"+check[stop:]
    if person:
        check=check.replace("controlNames=['wing.L'", "controlNames=['wing.L'",1)
        a=check.index('controlNames=');b=check.index('record={}',a)
        check=check[:a]+"controlNames=['wing.L','wing.R','pinions.L','pinions.R','head','hand.L','hand.R','implement']\n"+check[b:]
        check=check.replace("fixed='wingtip.R' if n.endswith('.L') else ('wingtip.L' if n.endswith('.R') else 'head')","fixed='pinions.R' if n.endswith('.L') else ('pinions.L' if n.endswith('.R') else 'shin.L')")
    env=dict(actor=actor,d=d,model=model)
    exec(compile(check,str(orig),'exec'),env)
    ref=repo/'site/infirmary'/('procession' if person else '')/(actor+'.webp')
    report=env['r'];data=model.read_bytes();n=struct.unpack_from('<I',data,12)[0];gltf=json.loads(data[20:20+n])
    assert gltf['skins'] and len(gltf.get('images',[]))>=2 and all('bufferView' in i for i in gltf['images'])
    model_meshes=env['scene'].objects
    report.update(id=actor,referenceSha256=sha(ref),rearReferenceSha256=sha(here/'references'/(actor+'-rear.webp')),views={n:sha(d/(n+'.webp')) for n in ['front','side','rear','combat']},pose={'controls':report['independentControls'],'vertices':sum(len(o.data.vertices) for o in model_meshes if o.type=='MESH'),'bones':len(env['rig'].pose.bones)},visualDecisions=[specs[actor]['decision'] if person else decisions[actor]],embeddedImages=len(gltf['images']))
    (d/'review.json').write_text(json.dumps(report,indent=2))
