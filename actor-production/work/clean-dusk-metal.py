"""Discard the Collector's disconnected reconstruction specks before UV baking."""
from pathlib import Path
import runpy,trimesh
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/dusk_toll_collector'
m=trimesh.load(d/'metal-rebuilt.glb',force='mesh')
components=m.split(only_watertight=False)
main=max(components,key=lambda c:len(c.faces))
assert len(main.faces)>.97*len(m.faces)
main.export(d/'clean-metal.glb')
runpy.run_path(str(w/'bake-actor-concept.py'))['bake'](d/'clean-metal.glb',d/'metal-reference.png',d/'metal-textured.glb')
print('Removed',len(m.faces)-len(main.faces),'disconnected triangles')
