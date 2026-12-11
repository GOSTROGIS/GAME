import subprocess,requests,sys,zipfile,io
auth=dict(x.split('=',1) for x in subprocess.check_output(['git','credential','fill'],cwd='work/GAME',input='protocol=https\nhost=github.com\n\n',text=True).splitlines() if '=' in x)
base='https://api.github.com/repos/GOSTROGIS/GAME/actions/runs/'+sys.argv[1]
headers={'Authorization':'Bearer '+auth['password']}
if '--retry' in sys.argv:
    r=requests.post(base+'/rerun-failed-jobs',headers=headers);r.raise_for_status();print(r.status_code);quit()
r=requests.get(base+'/logs',headers=headers,allow_redirects=False);r.raise_for_status()
z=zipfile.ZipFile(io.BytesIO(requests.get(r.headers['Location']).content))
for n in z.namelist():
    if n.endswith('.txt'):
        lines=z.read(n).decode('utf-8-sig',errors='replace').splitlines()
        if '--detail' in sys.argv and '10_Run' in n:
            for i,s in enumerate(lines):
                if '##[error]' in s: print('\n'.join(lines[max(0,i-90):i+1]));break
            continue
        for i,s in enumerate(lines):
            if ('Timeout 30000' in s or ('waiting for' in s and ('button' in s or 'locator' in s)) or 'TimeoutError' in s or 'AssertionError' in s or '##[error]' in s) and '/' in n:
                print(n, '\n'.join(lines[max(0,i-2):i+4])[:700])
