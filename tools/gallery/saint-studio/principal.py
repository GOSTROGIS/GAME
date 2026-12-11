"""Apply individually fitted vestments to the established encounter rig before its original animation export."""
from pathlib import Path
original=here.parent/'saints'/'build.py'
code=original.read_text(encoding='utf-8-sig')
edits={
    "actor=sys.argv[sys.argv.index('--')+1]":"actor=studio_actor",
    "out=(repo/'site/fight/assets/vesper-cant.glb') if vesper else art/'saints'/(actor.replace('_','-')+'.glb')":"out=studio_out",
    "for m,(vs,fs,ws,uvs) in meshes.items():":"exec(compile(studio_hook.read_text(encoding='utf-8-sig'),str(studio_hook),'exec'))\nfor m,(vs,fs,ws,uvs) in meshes.items():"
}
for old,new in edits.items():
    assert code.count(old)==1,old
    code=code.replace(old,new)
ctx=dict(__file__=str(original),studio_actor=actor,studio_out=out,studio_hook=here/'vestments.py',rear_path=here/'references'/(actor+'-rear.webp'))
exec(compile(code,str(original),'exec'),ctx)
