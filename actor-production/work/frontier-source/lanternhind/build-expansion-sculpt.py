"""Build original expansion actors directly from their individual illustrations."""
from pathlib import Path
import sys,json,bpy,bmesh,numpy as np,math
from mathutils import Vector
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];g=w
family=next(q.parent.name for q in (w/'expansion-art').glob('*/'+actor+'.png'));concept=Path('expansion-art')/family/(actor+'.png')
out=w/'polished-renders'/actor;out.mkdir(exist_ok=True,parents=True)
row={'name':actor.replace('_',' ').title(),'concept':concept}
base=(w/'charnel-base.py').read_text(encoding='utf-8-sig');exec(compile(base[base.index('bpy.ops.wm.read_factory_settings'):],'rig components','exec'))
factor=560/max(native.size);W,H=round(native.size[0]*factor),round(native.size[1]*factor)
kit=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');exec(compile(kit[kit.index('def pt('):kit.index('def getform(')],'reference coordinates','exec'))
def makechain(name,p,parent):
 ns=[]
 for i,(a,b) in enumerate(zip(p,p[1:])):
  k=f'{name}.{i}';bone(k,a,b,ns[-1] if ns else parent);ns.append(k)
 return ns
pbr=paint.node_tree.nodes.get('Principled BSDF')
exec(compile((w/'measures-kit.py').read_text(encoding='utf-8-sig'),'pose receipts','exec'))
exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'workshop','exec'))
exec(compile((w/'threshold-crab-parts.py').read_text(encoding='utf-8-sig'),'carapace structures','exec'))
exec(compile((w/'expansion-animal-sculpt.py').read_text(encoding='utf-8-sig'),'animal sculpture','exec'))
exec(compile((w/(actor+'-anatomy.py')).read_text(encoding='utf-8-sig'),'individual anatomy','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'independent poses;',proof)



