from pathlib import Path
from PIL import Image,ImageDraw
import sys
w=Path(__file__).resolve().parent
slugs=sys.argv[1:];sheet=Image.new('RGB',(960,((len(slugs)+1)//2)*198),'#161919');draw=ImageDraw.Draw(sheet)
for i,slug in enumerate(slugs):
    x=i%2*480;y=i//2*198;draw.text((x+6,y+2),slug.replace('_',' ').title(),fill='white')
    for j,v in enumerate(('front','rear','combat')):
        im=Image.open(w/'polished-renders'/slug/(v+'.png'));im.thumbnail((158,161));sheet.paste(im,(x+j*159+2,y+21))
sheet.save(w/'salt-final-camera-review.jpg')
