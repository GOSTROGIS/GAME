"""Build a searchable local production index using the saved actor models and review views."""
from pathlib import Path
from PIL import Image,ImageChops
from collections import Counter
import base64,hashlib,html,io,json,os
from urllib.parse import quote
w=Path(__file__).resolve().parent;repo=w/'GAME';out=w.parent/'outputs'
roster=json.loads((repo/'assets/3d/actors/roster.json').read_text());cards=[];families=set();counts=Counter()
def esc(s):return html.escape(str(s),quote=True)
def local(p):
    assert p.is_file(),p
    return quote(os.path.relpath(p,out).replace(os.sep,'/'),safe='/.-_')
for r in roster:
    key=r['key'];group,slug=key.split('/');d=w/'actor-drafts'/key
    family=(r['family'] or '').replace('_',' ').title()
    if family:families.add(family)
    posed=d/'webgl-pose-review.json';test=json.loads(posed.read_text()) if posed.exists() else {}
    selected=d/test.get('model','absent')
    if key=='origins/bell_warden' and not selected.is_file():selected=w/'bell-warden-rig-draft.glb'
    verified=selected.is_file() and hashlib.sha256(selected.read_bytes()).hexdigest()==test.get('sha256') and test.get('changedPixels',0)>0
    if not verified:
        selected=next(p for p in [d/(slug.replace('_','-')+'-authored.glb'),d/'rig-draft.glb',d/'landmark-rig.glb',d/'textured.glb',d/'mesh.glb',w/'bell-warden-rig-draft.glb' if key=='origins/bell_warden' else d/'absent'] if p.is_file())
    ref=(repo/r['concept']) if r['concept'] else d/'concept-candidate.png';assert ref.is_file()
    views=d/'individual-design-views';rendered=all((views/(v+'.png')).is_file() for v in ['front','side','rear','combat'])
    thumbnail=views/'combat.png' if rendered else ref
    counts['views']+=rendered;counts['webgl']+=bool(verified);counts[group]+=1
    im=Image.open(thumbnail).convert('RGBA')
    if rendered:
        diff=ImageChops.difference(im.convert('RGB'),Image.new('RGB',im.size,im.getpixel((0,0))[:3]))
        box=diff.convert('L').point(lambda v:255 if v>12 else 0).getbbox()
        if box:im=im.crop(box)
    im.thumbnail((208,177),Image.Resampling.LANCZOS)
    canvas=Image.new('RGB',(222,188),im.getpixel((0,0))[:3] if rendered else '#29282b')
    canvas.paste(im,((222-im.width)//2,(188-im.height)//2),im)
    buf=io.BytesIO();canvas.save(buf,'WEBP',quality=78,method=4)
    img='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
    link='bestiary/forms/'+slug if group=='bestiary' else 'characters/'+key
    status='WebGL joint checked' if verified else '3D draft'
    links='<a href="'+local(selected)+'" download>Save GLB</a><a href="https://gostrogis.github.io/GAME/'+link+'/">Profile</a>'
    if rendered:links+='<a href="'+local(views/'front.png')+'">Front render</a>'
    subtitle=family or ('Playable origin' if group=='origins' else 'Character')
    cards.append(f'<article data-group="{group}" data-family="{esc(family)}" data-rig="{int(bool(verified))}" data-render="{int(rendered)}" data-name="{esc(r["name"].casefold())}"><figure><img loading="lazy" alt="{esc(r["name"])}" src="{img}"><figcaption>{"Blender · combat view" if rendered else "Concept reference"}</figcaption></figure><section><small>{esc(subtitle)}</small><h2>{esc(r["name"])}</h2><p>{status}</p><div class="links">{links}</div></section></article>')
options=''.join(f'<option>{esc(f)}</option>' for f in sorted(families))
head='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Hollow March · 3D production gallery</title><style>
:root{color-scheme:dark;font-family:"Segoe UI",sans-serif;color:#e6e1d6;background:#1b1b1a}*{box-sizing:border-box}body{margin:0}main{max-width:1520px;margin:auto;padding:clamp(18px,4vw,64px)}header{border-bottom:1px solid #605c4d;padding-bottom:22px}header p{color:#cabf9e;margin:0 0 8px}h1,h2{font-family:Georgia,serif;font-weight:normal}h1{font-size:clamp(32px,5vw,68px);margin:0 0 12px}header a,.links a{color:#e6cf91}form{display:flex;flex-wrap:wrap;gap:10px;margin:24px 0 12px}label{display:grid;gap:5px;font-size:.8rem}input,select{font:inherit;font-size:1rem;padding:9px;border:1px solid #736c59;border-radius:4px;background:#282824;color:#f5f0e4}input{width:min(280px,80vw)}a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #f8cf69}#results{color:#c8c2b5}#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(200px,100%),1fr));gap:15px}article{border:1px solid #4c493e;background:#252521;display:flex;flex-direction:column}article[hidden]{display:none}figure{margin:0;position:relative}img{width:100%;aspect-ratio:222/188;object-fit:cover;display:block}figcaption{position:absolute;bottom:5px;left:5px;background:#161616e8;color:#e6e1d6;font-size:.69rem;padding:3px 5px}section{padding:13px;flex:1;display:flex;flex-direction:column}small{color:#c9b68a}h2{margin:5px 0;font-size:1.3rem}section p{font-size:.8rem;margin:0 0 14px;color:#c5c0b3}.links{display:flex;gap:10px;flex-wrap:wrap;margin-top:auto;font-size:.8rem}.links a{padding:4px 0}
</style><main><header><p>The Hollow March</p><h1>3D production gallery</h1>'''
header=f'{len(roster)} first-pass models · {counts["views"]} four-view render sets · {counts["webgl"]} WebGL joint checks</header>'
form='<form onsubmit="return false"><label>Find an actor<input id="query" type="search"></label><label>Roster<select id="group"><option value="">All actors</option><option value="origins">Origins</option><option value="cast">Cast</option><option value="bestiary">Bestiary</option></select></label><label>Creature family<select id="family"><option value="">All families</option>'+options+'</select></label><label>Review<select id="review"><option value="">All stages</option><option value="rig">WebGL joint checked</option><option value="render">Four views available</option><option value="pending">Awaiting four views</option></select></label></form><p id="results" aria-live="polite"></p><div id="grid">'
script='''</div></main><script>
const cards=Array.from(document.querySelectorAll('article')), byId=id=>document.getElementById(id);
function filter(){const q=byId('query').value.toLowerCase().trim(),g=byId('group').value,f=byId('family').value,s=byId('review').value;let n=0;
for(const c of cards){const d=c.dataset;c.hidden=!(d.name.includes(q)&&(!g||d.group===g)&&(!f||d.family===f)&&(!s||(s==='pending'?d.render==='0':d[s]==='1')));if(!c.hidden)n++;}
byId('results').textContent=n+' of '+cards.length+' actors';}document.querySelector('form').addEventListener('input',filter);filter();
</script></html>'''
(out/'actor-production-gallery.html').write_text(head+header+form+''.join(cards)+script,encoding='utf-8')
print('Gallery:',len(cards),'actors,',len(families),'families,',counts)

