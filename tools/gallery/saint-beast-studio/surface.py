"""Prepare a small repeatable material swatch from each matched rear painting."""
from PIL import Image, ImageOps
from pathlib import Path
import argparse,json,hashlib
args=argparse.ArgumentParser()
args.add_argument('paintings',type=Path)
args.add_argument('site',type=Path)
ns=args.parse_args()
here=Path(__file__).resolve().parent
directory=here/'surface'
directory.mkdir(exist_ok=True)
samples={
'pall_courser':(53,41),'vigil_stag':(42,47),'linen_moth':(71,34),'basin_skate':(53,34),'votive_hound':(45,45),'reliquary_beetle':(52,39),'mercy_heron':(45,42),'chalice_adder':(54,69),
'winding_hare':(53,54),'paten_tortoise':(49,47),'censer_bat':(61,47),'gilt_lamprey':(49,57),'processional_ram':(47,48),'lacquer_centipede':(58,51),'cradle_spider':(61,37),'pearl_nautilus':(54,38),'testament_crane':(49,43),'wick_fox':(49,48),'suture_scorpion':(48,53),'shrine_bison':(52,44)}
from statistics import mean
report={}
for k,(x,y) in samples.items():
    path=ns.paintings/(k+'-rear.webp')
    if not path.exists():continue
    im=Image.open(path).convert('RGB');w,h=im.size
    tile=im.crop((round((x-4)*w/100),round((y-5)*h/100),round((x+4)*w/100),round((y+5)*h/100))).resize((96,112),Image.Resampling.LANCZOS)
    rep=Image.new('RGB',(192,224))
    rep.paste(tile,(0,0));rep.paste(ImageOps.mirror(tile),(96,0));rep.paste(ImageOps.flip(rep.crop((0,0,192,112))),(0,112))
    rep.save(directory/(k+'.png'),optimize=True)
    report[k]={'source':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'centerPercent':[x,y]}
old=directory/'sources.json'
if old.exists():report={**json.loads(old.read_text('utf8')),**report}
old.write_text(json.dumps(report,indent=2)+'\n','utf8')
