"""Reproduce fitted Drowned Parish meshes, studio renders and real browser poses."""
import os,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
work=Path(__file__).resolve().parent
blender=next((work/'portable-blender').glob('*/blender.exe'))
joints={'font_bearer':'font','drowned_deacon':'arm.1.0','mirebound':'reed.1','vestry_drifter':'hem.3',
        'sexton_below':'grave','parish_that_walks':'leg.4.0','tide_sacristan':'arm.1.0','drowned_nave':'leg.1.0'}
def finish(slug):
    name=slug.replace('_','-');out=work/'polished-renders'/slug;model=out/(name+'-authored.glb')
    for script,args in [('build-drowned-parish',[slug]),('render-actor-studio',[model,out])]:
        dest=work/(name+'-'+script+'.log')
        with dest.open('w') as log:
            result=subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',work/(script+'.py'),'--',*args],stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:
            print(slug,dest.read_text(errors='replace')[-650:],flush=True);return False
    env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
    logname=name+'-parish-browser.log'
    with (work/logname).open('w') as log:
        result=subprocess.run(['node',work/'GAME/tools/gallery/test-actor-runtime.mjs',model,joints[slug],work.parent/'outputs'/(name+'-pose.png')],env=env,stdout=log)
    if result.returncode:return False
    return subprocess.run([sys.executable,work/'check-creature-studio.py',slug,logname]).returncode==0
if __name__=='__main__':
    actors=sys.argv[1:] or list(joints)
    subprocess.run([sys.executable,work/'shape-drowned-parish.py',*actors],check=True)
    with ThreadPoolExecutor(2) as pool:passed=list(pool.map(finish,actors))
    sys.exit(0 if all(passed) else 1)
