"""Build the bell revenants and verify the same models in Blender and Chrome."""
import os
import subprocess
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

work = Path(__file__).resolve().parent
blender = next((work/'portable-blender').glob('*/blender.exe'))
joints = {'bell_without_tower':'front.R.0','ropewalker':'rope.outer','clapper_squire':'hammer',
          'cracked_acolyte':'half.R','echo_sutler':'price.7'}

def finish(actor):
    slug = actor.replace('_','-')
    folder = work/'polished-renders'/actor
    folder.mkdir(parents=True, exist_ok=True)
    model = folder/(slug+'-authored.glb')
    if actor == 'bell_without_tower':
        subprocess.run([sys.executable,work/'texture-towerless-bronze.py'],check=True)
    for script,args in [('build-'+slug,[]),('render-actor-studio',['--',model,folder])]:
        with (work/(slug+'-'+script+'.log')).open('w') as log:
            subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',work/(script+'.py'),*args],stdout=log,stderr=subprocess.STDOUT,check=True)
    env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
    name=slug+'-browser.log'
    with (work/name).open('w') as log:
        subprocess.run(['node',work/'GAME/tools/gallery/test-actor-runtime.mjs',model,joints[actor],work.parent/'outputs'/(slug+'-pose.png')],env=env,stdout=log,check=True)
    subprocess.run([sys.executable,work/'check-creature-studio.py',actor,name],check=True)

if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(finish,sys.argv[1:] or joints))
