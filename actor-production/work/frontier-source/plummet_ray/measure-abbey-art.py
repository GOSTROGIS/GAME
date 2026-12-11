from pathlib import Path
import json,sys
from PIL import Image
w=Path(__file__).resolve().parent
for p in (w/'expansion-art').glob('*/*.png'):
 k=p.stem;rgb=Image.open(p).convert('RGB');raw=rgb.convert('L').point(lambda x:255 if x>40 else 0);b=raw.getbbox()
 (w/(k+'-concept-box.json')).write_text(json.dumps(dict(box=b,image=rgb.size)))
