"""Verify committed recovery records against Git blobs and local LFS payloads."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

repo=Path(__file__).resolve().parents[2]
rev=sys.argv[1] if len(sys.argv)>1 else 'HEAD'
def git(*args):
    return subprocess.check_output(['git',*args],cwd=repo)
records=json.loads(git('show',rev+':actor-production/manifest.json'))['files']
paths=git('ls-tree','-rz',rev,'--','actor-production').split(b'\0')
oids={}
for line in filter(None,paths):
    meta,name=line.split(b'\t',1)
    oids[name.decode()]=meta.split()[-1]
gitdir=Path(git('rev-parse','--absolute-git-dir').decode().strip())
lfs=0
with subprocess.Popen(['git','cat-file','--batch'],cwd=repo,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    for name,record in records.items():
        proc.stdin.write(oids['actor-production/'+name]+b'\n')
        proc.stdin.flush()
        size=int(proc.stdout.readline().split()[-1])
        value=proc.stdout.read(size)
        assert proc.stdout.read(1)==b'\n'
        if value.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
            digest=value.splitlines()[1].decode().removeprefix('oid sha256:')
            assert digest==record['sha256'],name
            value=(gitdir/'lfs/objects'/digest[:2]/digest[2:4]/digest).read_bytes()
            lfs+=1
        assert len(value)==record['bytes'] and hashlib.sha256(value).hexdigest()==record['sha256'],name
    proc.stdin.close()
    assert proc.wait()==0
print(f'Verified {len(records)} committed recovery files including {lfs} LFS payloads')
