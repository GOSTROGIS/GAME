from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
from scipy import ndimage as ndi
w=Path(__file__).resolve().parent
p=next((w/'GAME/assets/bestiary').rglob('sapmirror-lynx-v4.png'))
d=w/'actor-drafts/bestiary/sapmirror_lynx'
im=Image.open(p).convert('RGB')
a=np.array(im)
# Its plate has a nearly black background. Include the dark outlines of all four limbs.
signal=a.max(2)
fg=ndi.binary_closing(signal>6,iterations=4)
fg=ndi.binary_propagation(signal>18,mask=fg)
components,n=ndi.label(fg)
sizes=np.bincount(components.ravel());sizes[0]=0
fg=sizes[components]>110
fg=ndi.binary_fill_holes(ndi.binary_closing(fg,iterations=4))
alpha=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))
im.putalpha(alpha)
im.save(d/'lynx-recovered-cutout.png')
# Lift dark values only on the guide used to infer depth. Bake the original palette later.
guide=Image.fromarray(np.uint8(np.clip((a/255.)**.68*255,0,255)));guide.putalpha(alpha)
guide.save(d/'lynx-depth-guide.png')
im.thumbnail((600,400));preview=Image.new('RGB',im.size,'#666');preview.paste(im,mask=im.getchannel('A'));preview.save(w/'lynx-mask-review.jpg')
