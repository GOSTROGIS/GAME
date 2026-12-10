"""Render and texture each available mesh once. Sleep only while the producer is live."""
import ctypes
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

work=Path(__file__).resolve().parent
repo=work/'GAME'
blender=next((work/'portable-blender').glob('*/blender.exe'))
rows=json.loads((repo/'assets/3d/actors/roster.json').read_text())
rows.sort(key=lambda row:(not bool(row['family']),row['family'] or '',row['key']))
bake=runpy.run_path(str(work/'bake-actor-concept.py'))['bake']
os.environ['OPENBLAS_NUM_THREADS']='1'
producer=int(sys.argv[1])
kernel=ctypes.windll.kernel32
kernel.OpenProcess.restype=ctypes.c_void_p
handle=kernel.OpenProcess(0x100000,False,producer)
def running():
    return bool(handle) and kernel.WaitForSingleObject(ctypes.c_void_p(handle),0)==258

def process(row):
    folder=work/'actor-drafts'/row['key']
    src=folder/'mesh.glb'
    canonical=repo/row['cutout'] if row['cutout'] else folder/'mask-draft.png'
    preferred=next((p for p in [folder/(row['key'].split('/')[-1].replace('_','-')+'-authored.glb'),
                                   folder/'rig-draft.glb',folder/'mantle-draft.glb',folder/'textured.glb'] if p.exists()),None)
    if preferred is None:
        if not src.exists() or not canonical.exists():return False
        tmp=folder/'baking.glb'
        bake(src,canonical,tmp)
        preferred=folder/'textured.glb'
        tmp.replace(preferred)
    output=folder/'individual-design-views'
    marker=output/'review-source.json'
    stamp=[preferred.name,preferred.stat().st_size,preferred.stat().st_mtime_ns]
    if marker.exists() and json.loads(marker.read_text())==stamp and all((output/(v+'.png')).exists() for v in ['front','side','rear','combat']):
        return False
    output.mkdir(exist_ok=True)
    with (output/'render.log').open('w') as log:
        subprocess.run([blender,'-b','-t','2','--python-exit-code','1','-P',work/'review-actor.py','--',preferred,output],
                       stdout=log,stderr=subprocess.STDOUT,check=True)
    marker.write_text(json.dumps(stamp))
    print(row['key'],preferred.name,flush=True)
    return True

while True:
    live_at_start=running()
    changed=0
    for row in rows:changed+=process(row)
    if not live_at_start:break
    if not changed:time.sleep(15)
