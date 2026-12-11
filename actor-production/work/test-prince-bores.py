from pathlib import Path
import ast,bpy,json,hashlib
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/prince_thirteen_throats';dest=out/'prince-thirteen-throats-authored.glb'
nodes=ast.parse((w/'prince-model.py').read_text(encoding='utf-8-sig'));paths=next(ast.literal_eval(n.value) for n in nodes.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='throats')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));dg=bpy.context.evaluated_depsgraph_get()
def co(p):return Vector(((p[0]-220)/240,p[2]/240,(650-p[1])/240))
review={}
for i,p in enumerate(paths,1):
 c=co(p[-1]);a=(c-co(p[-2])).normalized();hit,pos,*_=bpy.context.scene.ray_cast(dg,c+a*.017,-a)
 assert hit,(i,'missing back throat');depth=(c-pos).dot(a)*240;assert depth>7,(i,depth);review[str(i)]=round(depth,3)
(out/'bore-review.json').write_text(json.dumps({'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'measuredDepthInReferencePixels':review},indent=2));print('13 distinct recessed throat bores verified',review)
