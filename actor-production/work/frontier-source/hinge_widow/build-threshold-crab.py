"""Build original expansion actors directly from their individual illustrations."""
from pathlib import Path
import sys,json,bpy,bmesh,numpy as np,math
from mathutils import Vector
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];g=w
concept=Path('expansion-art/threshold_crabs')/(actor+'.png')
out=w/'polished-renders'/actor;out.mkdir(exist_ok=True,parents=True)
row={'name':actor.replace('_',' ').title(),'concept':concept}
base=(w/'charnel-base.py').read_text(encoding='utf-8-sig');exec(compile(base[base.index('bpy.ops.wm.read_factory_settings'):],'rig components','exec'))
W,H=(700,394) if actor=='knucklelatch' else (500,650)
kit=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');exec(compile(kit[kit.index('def pt('):kit.index('def getform(')],'reference coordinates','exec'))
if actor=='hinge_widow':
 aspect=(native.size[0]/native.size[1])/(W/H)
 def pt(x,y,d=0):return Vector(((x-W*.5)*aspect/220,d/220,(H*.96-y)/220))
 def uv(o):
  l=o.data.uv_layers.new(name='Paint')
  for lp in o.data.loops:
   v=o.data.vertices[lp.vertex_index].co;l.data[lp.index].uv=((W*.5+v.x*220/aspect)/W,1-(H*.96-v.z*220)/H)
def makechain(name,p,parent):
 ns=[]
 for i,(a,b) in enumerate(zip(p,p[1:])):
  k=f'{name}.{i}';bone(k,a,b,ns[-1] if ns else parent);ns.append(k)
 return ns
pbr=paint.node_tree.nodes.get('Principled BSDF')
exec(compile((w/'measures-kit.py').read_text(encoding='utf-8-sig'),'pose receipts','exec'))
exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'workshop','exec'))
exec(compile((w/'threshold-crab-parts.py').read_text(encoding='utf-8-sig'),'carapace structures','exec'))
exec(compile((w/(actor+'-anatomy.py')).read_text(encoding='utf-8-sig'),'individual anatomy','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'independent poses;',proof)


