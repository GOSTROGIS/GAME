"""Produce the four studio frames and browser pose receipt for each finalized reflective Glasswood creature."""
from pathlib import Path
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
w=Path(__file__).resolve().parent
actors={'reflection_finch':'vane.1','widow_in_the_glass':'leg.2.0'}
blender=next((w/'portable-blender').glob('*/blender.exe'))
def run(slug):
    name=slug.replace('_','-');d=w/'polished-renders'/slug;model=d/(name+'-authored.glb')
    subprocess.run([sys.executable,w/'shape-glasswood-reflections.py',slug],check=True)
    for script,args in [('build-glasswood-reflections',[slug]),('render-actor-studio',[model,d])]:
        with (w/(slug+'-'+script+'.log')).open('w') as log:subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',w/(script+'.py'),'--',*args],check=True,stdout=log,stderr=subprocess.STDOUT)
    logfile=slug+'-grove-browser.log'
    env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
    with (w/logfile).open('w') as log:subprocess.run(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',model,actors[slug],w.parent/'outputs'/(name+'-pose.png')],check=True,env=env,stdout=log)
    subprocess.run([sys.executable,w/'check-creature-studio.py',slug,logfile],check=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(run,sys.argv[1:] or actors))
