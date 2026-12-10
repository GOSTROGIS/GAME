"""Render and texture each available mesh once. Sleep only while the producer is live."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time
import traceback

work=Path(__file__).resolve().parent
repo=work/'GAME'
blender=next((work/'portable-blender').glob('*/blender.exe'))
rows=json.loads((repo/'assets/3d/actors/roster.json').read_text())
rows.sort(key=lambda row:(not bool(row['family']),row['family'] or '',row['key']))
bake=runpy.run_path(str(work/'bake-actor-concept.py'))['bake']
os.environ['OPENBLAS_NUM_THREADS']='1'
producer=int(sys.argv[1])
kernel=ctypes.windll.kernel32
kernel.CreateMutexW.restype=ctypes.c_void_p
mutex_name='Local\\HollowMarchRender'+hashlib.sha256(str(work).encode()).hexdigest()[:20]
render_lock=kernel.CreateMutexW(None,False,mutex_name)
if not render_lock or kernel.WaitForSingleObject(ctypes.c_void_p(render_lock),0xffffffff) not in (0,128):
    raise OSError('Could not acquire the actor render lock')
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

try:
    while True:
        live_at_start=running()
        changed=0
        failures=[]
        for row in rows:
            try:
                changed+=process(row)
            except Exception:
                failures.append(row['key'])
                print(row['key'],traceback.format_exc(),file=sys.stderr,flush=True)
        if not live_at_start:break
        if not changed:time.sleep(15)
    if failures:raise SystemExit('Failed to render: '+', '.join(failures))
finally:
    kernel.ReleaseMutex(ctypes.c_void_p(render_lock))
    kernel.CloseHandle(ctypes.c_void_p(render_lock))
