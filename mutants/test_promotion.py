"""Exercise a reviewed submission against disposable production and gallery checkouts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from studio import ROOT,INDEX

submissions=sorted((ROOT/'submissions').glob('*/submission.json'))
if not submissions:
    print('No approved submission is present in this studio yet.')
    sys.exit(0)
actor=submissions[0].parent.name
with tempfile.TemporaryDirectory() as directory:
    scratch=Path(directory);prod=scratch/'production';game=scratch/'game';bare=scratch/'remote.git'
    def run(*args,cwd=scratch):
        subprocess.run(args,cwd=cwd,check=True,stdout=subprocess.DEVNULL)
    run('git','init','--bare','-q',bare);prod.mkdir();run('git','init','-qb','actor-production',cwd=prod)
    run('git','remote','add','origin',bare.as_posix(),cwd=prod)
    (prod/'actor-production').mkdir();(prod/'actor-production/manifest.json').write_text('{"files":{}}')
    for path in ['site/march-roster/portraits','site/model-catalog/thumbs','site/model-catalog/views']:(game/path).mkdir(parents=True,exist_ok=True)
    for path,obj in [('site/march-roster/art.json',{}),('site/march-roster/model-reviews.json',{}),('site/model-catalog/catalog.json',{'actors':{}})]:
        (game/path).write_text(json.dumps(obj))
    run(sys.executable,ROOT/'promote.py','stage',actor,prod,game)
    run('git','add','.',cwd=prod);run('git','-c','user.name=Studio Test','-c','user.email=studio@localhost','commit','-qm','Reviewed test submission',cwd=prod)
    run('git','push','-q','origin','actor-production',cwd=prod)
    run(sys.executable,ROOT/'promote.py','integrate',actor,prod,game)
    key=('bestiary/' if INDEX['group']=='enemies' else 'cast/')+actor
    catalog=json.loads((game/'site/model-catalog/catalog.json').read_text());review=json.loads((game/'site/march-roster/model-reviews.json').read_text())[key]
    assert catalog['actors'][key]['sha256']==review['sha256']
    from PIL import Image
    assert Image.open(game/'site/model-catalog/views'/(key.replace('/','-')+'.webp')).size==(960,1048)
print('Verified studio submission -> production Git commit -> gallery index and rendered sheet.')
