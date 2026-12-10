from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,quote
from urllib.request import Request,urlopen
import csv,json,struct,subprocess,time
w=Path(__file__).resolve().parent;rev='9c5b936de1e4877d630ab5d653a70cff05783008'
files=json.loads(subprocess.check_output(['git','-C',str(w/'GAME'),'show',rev+':actor-production/manifest.json']))['files']
class Models(HTMLParser):
 def __init__(self):super().__init__();self.paths=[]
 def handle_starttag(self,t,attrs):
  url=dict(attrs).get('href','')
  if t=='a' and url.startswith('../work/') and url.endswith('.glb'):self.paths.append(unquote(url[3:]))
parser=Models();parser.feed((w.parent/'outputs/actor-production-gallery.html').read_text(encoding='utf-8'))
def verify(path):
 url=f'https://media.githubusercontent.com/media/GOSTROGIS/GAME/{rev}/actor-production/'+quote(path)
 for trial in range(3):
  try:
   with urlopen(Request(url,headers={'Range':'bytes=0-11','User-Agent':'Hollow-March-model-verification'}),timeout=25) as res:
    magic,version,size=struct.unpack('<4sII',res.read(12))
    assert magic==b'glTF' and version==2 and size==files[path]['bytes'],path
    return path,res.status,size
  except Exception:
   if trial==2:raise
   time.sleep(2+trial)
assert len(set(parser.paths))==298
with ThreadPoolExecutor(max_workers=6) as pool:rows=list(pool.map(verify,parser.paths))
with (w.parent/'outputs/public-model-download-check.csv').open('w',newline='') as fp:
 writer=csv.writer(fp);writer.writerow(['productionFile','httpStatus','glbDeclaredBytes']);writer.writerows(rows)
print('Verified 298 public GLB headers and declared sizes at',rev)
