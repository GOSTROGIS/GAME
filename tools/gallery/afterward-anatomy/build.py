"""Blender -b -t 2 --python-exit-code 1 -P build.py -- FRONT_DIR REAR_DIR STAGE [IDs]."""
from pathlib import Path
import bpy, sys, json, math, random, hashlib
from math import sin,cos,pi
from mathutils import Vector as V
import numpy as np
here=Path(__file__).resolve().parent
repo=here.parents[2]
args=sys.argv[sys.argv.index('--')+1:]
frontdir,reardir,out=[Path(v).resolve() for v in args[:3]]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
TAU=2*pi
texture_types=('skin','cloth','hair','leather','bone','shell','vessel','hoof')
fixed={'gold':(.36,.19,.064,.72,.33),'iron':(.066,.060,.054,.79,.38),'ivory':(.57,.44,.28,.12,.41),'tear':(.34,.43,.43,.08,.21),'eyewhite':(.39,.30,.22,0,.30),'iris':(.115,.090,.047,.12,.22),'pupil':(.024,.014,.01,0,.27),'crease':(.088,.040,.029,0,.75),'lip':(.25,.126,.092,.01,.56),'wick':(.86,.39,.091,.07,.34),'thread':(.38,.32,.24,.12,.58),'scar':(.33,.23,.15,.04,.61),'hairline':(.11,.076,.056,.02,.73)}
def material(key):
    m=bpy.data.materials.new(key);m.use_nodes=True;nodes=m.node_tree.nodes;l=m.node_tree.links;bs=nodes.get('Principled BSDF')
    if key in fixed:
        c=fixed[key];bs.inputs['Base Color'].default_value=(*c[:3],1);bs.inputs['Metallic'].default_value=c[3];bs.inputs['Roughness'].default_value=c[4]
        if key=='wick':bs.inputs['Emission Color'].default_value=(.9,.24,.012,1);bs.inputs['Emission Strength'].default_value=.95
        return m
    base=key.partition('.')[-1] if '.' in key else key
    bs.inputs['Roughness'].default_value={'vessel':.33,'shell':.37,'skin':.54,'leather':.60,'bone':.47,'cloth':.85,'hair':.61}.get(base,.60)
    bs.inputs['Metallic'].default_value={'vessel':.49,'shell':.23,'leather':.045,'bone':.066}.get(base,.015)
    tex=nodes.new('ShaderNodeTexImage');tex.image=wrapped if key.startswith('wrap.') else reverse_im if key.startswith('rear.') else clothmap if key in ('textile','drum') else atlas
    if key.startswith('rear.'):
        uv=nodes.new('ShaderNodeTexCoord');sca=nodes.new('ShaderNodeVectorMath');sca.operation='MULTIPLY_ADD';sca.inputs[1].default_value=(-1,1,1);sca.inputs[2].default_value=(1,0,0);l.new(uv.outputs['UV'],sca.inputs[0]);l.new(sca.outputs[0],tex.inputs['Vector'])
    l.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if base in ('shell','vessel'):bs.inputs['Coat Weight'].default_value=.17
    return m
for file in ['studio.py','anatomy.py','cast.py','second.py','faces.py','last.py','tailor.py']:
    exec(compile((here/file).read_text('utf8'),file,'exec'))
for record in json.loads((repo/'packages/content/src/march-roster.json').read_text('utf8'))['mutants']:
    k=record['id']
    if k not in designs or (args[3:] and k not in args[3:]):continue
    folder=out/k;folder.mkdir(parents=True,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
    front=frontdir/(k+'.webp');rear=reardir/(k+'-rear.webp')
    atlas=bpy.data.images.load(str(front));atlas.file_format='JPEG';atlas.pack()
    reverse_im=bpy.data.images.load(str(rear));reverse_im.file_format='JPEG';reverse_im.pack()
    paint_pixels=image_pixels(atlas);rear_pixels=image_pixels(reverse_im)
    sw,sh=reverse_im.size;x,y=swatches[k];sample=rear_pixels[int((1-y-.055)*sh):int((1-y+.055)*sh),int((x-.05)*sw):int((x+.05)*sw)]
    side_pixels=np.tile(np.concatenate((sample,sample[:,::-1]),axis=1),(2,1,1))
    rng=random.Random(k);bones={};v=[];texcoords=[];weights=[];faces=[];face_mats=[];patches=[];wrap_uv={}
    clothmap=clean_plate()
    joint('Body',(50,55,0),None);notes=designs[k]();finish_form(k)
    assemble_patches();arm,ob=make_skin();model=folder/'model.glb'
    bpy.ops.export_scene.gltf(filepath=str(model),export_format='GLB',export_animations=False,export_materials='EXPORT',export_yup=True)
    render(folder,ob);proof=validate(model)
    report={'id':k,'sha256':sha(model),'referenceSha256':sha(front),'reversePainting':{'source':rear.name,'sha256':sha(rear)},'views':{s:sha(folder/(s+'.webp')) for s in ('front','side','rear','combat')},'pose':proof,'visualDecisions':notes}
    (folder/'review.json').write_text(json.dumps(report,indent=2)+'\n','utf8')
    print('VERIFIED',k,proof['vertices'],proof['bones'],flush=True)
