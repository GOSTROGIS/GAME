"""Bake one actor at a time, prioritizing completed rig experiments."""
import json
import runpy
from pathlib import Path
import shutil

work=Path(__file__).resolve().parent
repo=work/'GAME'
bake=runpy.run_path(str(work/'bake-actor-concept.py'))['bake']
rows=json.loads((repo/'assets/3d/actors/roster.json').read_text())
rows.sort(key=lambda r:r['key']!='bestiary/cairn_maggot')
for row in rows:
    folder=work/'actor-drafts'/row['key']
    mesh=folder/'mesh.glb'
    if row['key']=='origins/bell_warden':
        folder.mkdir(parents=True,exist_ok=True)
        mesh=work/'bell-warden-pilot.glb'
    source=repo/row['cutout'] if row['cutout'] else folder/'mask-draft.png'
    output=folder/'textured.glb'
    if output.exists() or not mesh.exists() or not source.exists():
        continue
    tmp=folder/'texture-in-progress.glb'
    bake(mesh,source,tmp)
    tmp.replace(output)
    print(row['key'],flush=True)
