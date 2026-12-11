"""Copy stable actor artifacts into the production checkout and record hashes."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

repo=Path(__file__).resolve().parents[2]
work=Path(sys.argv[1]).resolve()
root=repo/'actor-production'
root.mkdir(exist_ok=True)
manifest=root/'manifest.json'
previous=json.loads(manifest.read_text())['files'] if manifest.exists() else {}
records=dict(previous)
stamp=time.time()
count=0
def save(src,dst):
    global count
    key=dst.as_posix()
    target=root/dst
    first=src.stat()
    if first.st_mtime>stamp-4:return
    if key in previous and target.exists() and first.st_size==target.stat().st_size and first.st_mtime_ns==target.stat().st_mtime_ns:return
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_suffix(target.suffix+'.checkpoint-tmp')
    shutil.copy2(src,tmp)
    if (src.stat().st_mtime_ns,src.stat().st_size)!=(first.st_mtime_ns,first.st_size):
        tmp.unlink();return
    if src.suffix=='.glb':
        with tmp.open('rb') as stream:
            header=stream.read(12)
        if header[:4]!=b'glTF' or int.from_bytes(header[8:12],'little')!=first.st_size:
            tmp.unlink();return
    digest=hashlib.sha256(tmp.read_bytes()).hexdigest()
    tmp.replace(target)
    records[key]={'bytes':first.st_size,'sha256':digest}
    count+=1
for src in sorted((work/'actor-drafts').rglob('*')):
    if not src.is_file() or src.suffix not in {'.glb','.json','.png'}:continue
    if src.stem in {'partial','baking','texture-in-progress'}:continue
    save(src,Path('work')/src.relative_to(work))
for src in sorted(work.glob('*')):
    if src.is_file() and (src.suffix=='.py' or src.match('run-*.ps1') or src.name.startswith('bell-warden-') and src.suffix in {'.glb','.png'} or src.name=='triposr-config.yaml'):
        save(src,Path('work')/src.name)
for src in sorted((work/'triposr-cpu').rglob('*')):
    if src.is_file() and (src.suffix in {'.py','.txt','.json'} or src.name=='LICENSE'):
        save(src,Path('work')/src.relative_to(work))
for src in sorted((work.parent/'outputs').rglob('*')):
    if src.is_file() and src.suffix in {'.png','.jpg','.glb','.csv','.json','.html'}:
        save(src,Path('outputs')/src.relative_to(work.parent/'outputs'))
summary={'schema':1,'quality':'Production drafts. Pose results apply only to the tested exports.','files':dict(sorted(records.items()))}
tmp=manifest.with_suffix('.tmp')
tmp.write_text(json.dumps(summary,indent=1)+'\n')
tmp.replace(manifest)
print(f'{count} files saved; {len(records)} files indexed')
