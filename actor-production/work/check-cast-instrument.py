from pathlib import Path
import sys,subprocess,json,os,hashlib
from PIL import Image,ImageDraw,ImageFont
w=Path(__file__).resolve().parent
key=sys.argv[1];art=w/'polished-renders'/key;stem=key.replace('_','-');src=art/(stem+'-authored.glb')
bl=next((w/'portable-blender').glob('*/blender.exe'))
for script,arg in [('rebuild-cast-instruments.py',[key]),('render-actor-studio.py',[src,art])]:
 with (w/(key+'-'+script+'.log')).open('w') as f:subprocess.run([bl,'-b','-t','3','--python-exit-code','1','-P',w/script,'--',*arg],check=True,stdout=f,stderr=subprocess.STDOUT)
side='L' if key=='seln_clause' else 'R';env=dict(os.environ,ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe')
pose=w.parent/'outputs'/(stem+'-prop-pose.png')
result=subprocess.check_output(['node',w/'GAME/tools/gallery/test-actor-runtime.mjs',src,'hand.'+side,pose],text=True,env=env)
r=json.loads(result.splitlines()[-1]);s=hashlib.sha256(src.read_bytes()).hexdigest();r.update(model=src.name,sha256=s);(art/'webgl-pose-review.json').write_text(json.dumps(r,indent=2))
assert len(json.loads((art/'prop-pose-review.json').read_text()))==6 and r['changedPixels']>0 and r['animationClips']==0 and json.loads((art/'polish-source.json').read_text())['sha256']==s
for v in ['front','side','rear','combat']:
 im=Image.open(art/(v+'.png'));im.load();assert im.size==(480,480)
sheet=Image.new('RGB',(1200,345),'#141516');dr=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',18)
for i,(title,path) in enumerate([('Original concept',w/(key+'-reference.png')),('Previous render',w/'studio-queue'/('origins' if key=='starved_seer' else 'cast')/key/'front.png'),('Repaired instrument',art/'front.png'),('Combat camera',art/'combat.png')]):
 dr.text((i*300+8,6),title,font=font);im=Image.open(path);im.thumbnail((296,306));sheet.paste(im,(i*300+(300-im.width)//2,31+(306-im.height)//2))
sheet.save(w.parent/'outputs'/(stem+'-prop-comparison.jpg'),quality=93)
print(key,s,r['changedPixels'],'changed pixels; six reimported pose checks; zero clips; four matching studio renders')
