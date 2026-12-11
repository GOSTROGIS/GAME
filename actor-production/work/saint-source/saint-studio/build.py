"""Build selected saints in an explicitly supplied staging directory, then render the exported GLBs."""
from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
repo=here.parents[2]
args=sys.argv[sys.argv.index('--')+1:]
dest=Path(args[0]).resolve()
specs=json.loads((here/'landmarks.json').read_text(encoding='utf-8'))
for actor in args[1:]:
    folder=dest/actor
    folder.mkdir(parents=True,exist_ok=True)
    ref=repo/'site/infirmary/procession'/(actor+'.webp')
    env=dict(actor=actor,spec=specs.get(actor),ref=ref,out=folder/'model.glb',folder=folder,here=here,repo=repo)
    def run(source):
        path=here/source
        exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),env)
    if actor in specs:
        run('procession.py')
        run('wings_props.py')
    else:
        env['ref']=repo/'site/infirmary'/(actor+'.webp')
        run('principal.py')
    run('studio.py')

