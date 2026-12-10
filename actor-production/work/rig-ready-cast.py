"""Fit and measure available humanoid drafts. Preserve authored rigs."""
import json
import os
from pathlib import Path
import subprocess
import sys

work = Path(__file__).resolve().parent
rows = json.loads((work / 'GAME/assets/3d/actors/roster.json').read_text())
blender = next((work / 'portable-blender').glob('*/blender.exe'))
script = work / 'rig-from-landmarks.py'
required = [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]
env = dict(os.environ, OPENBLAS_NUM_THREADS='1')
failures = []
for row in rows:
    if row['family']:
        continue
    folder = work / 'actor-drafts' / row['key']
    landmarks = folder / 'landmarks.json'
    texture = folder / 'textured.glb'
    if not landmarks.exists() or not texture.exists():
        continue
    confidence = min(json.loads(landmarks.read_text())[i][2] for i in required)
    if confidence < .7:
        continue
    review = folder / 'deformation-review.json'
    rig = folder / 'landmark-rig.glb'
    source = folder / 'mantle-draft.glb'
    inputs = [landmarks, source if source.exists() else texture, script]
    if review.exists() and rig.exists() and review.stat().st_mtime >= max(p.stat().st_mtime for p in inputs):
        continue
    with (folder / 'landmark-rig.log').open('w') as log:
        result = subprocess.run([blender, '-b', '-t', '2', '--python-exit-code', '1',
                                 '-P', script, '--', row['key']], env=env,
                                stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        failures.append(row['key'])
        continue
    poses = json.loads(review.read_text())
    print(row['key'], 'poses', len(poses), 'worst edge stretch',
          round(max(p['maxStretch'] for p in poses.values()), 2), flush=True)
if failures:
    sys.exit('Blender failures: ' + ', '.join(failures))
