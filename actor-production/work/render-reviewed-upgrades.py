from pathlib import Path
import subprocess,json
w=Path(__file__).resolve().parent
bl=next((w/'portable-blender').glob('*/blender.exe'))
for key in ['bestiary/crypt_assembler','bestiary/sapmirror_lynx','bestiary/mirror_beetle','bestiary/ledger_crawler','bestiary/shard_tick','cast/brin_oss_return_water_carrier']:
    d=w/'actor-drafts'/key
    model=d/(d.name.replace('_','-')+'-authored.glb');out=d/'individual-design-views'
    with (d/'authored-rest-render.log').open('w') as log:
        subprocess.run([bl,'-b','-t','3','--python-exit-code','1','-P',w/'review-actor.py','--',model,out],stdout=log,stderr=subprocess.STDOUT,check=True)
    (out/'review-source.json').write_text(json.dumps([model.name,model.stat().st_size,model.stat().st_mtime_ns]))
    print(key,'rendered',flush=True)
