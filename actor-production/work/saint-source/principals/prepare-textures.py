"""Make compact neutral linen and nacre atlases from the actual illustration, plus a tonal robe surface."""
from pathlib import Path
import sys, math
import numpy as np
from PIL import Image, ImageFilter
d=Path(__file__).resolve().parent;repo=d.parents[2];o=d/'textures';o.mkdir(exist_ok=True)
for name in ['vesper_cant','sister_sile','orrin_wake']:
 im=Image.open(repo/'site/infirmary'/(name+'.webp')).convert('RGB');im.thumbnail((1000,580));im=im.resize((round(im.width*580/im.height),580))
 # Crop textile only; remove low-frequency illumination and source jewelry from tileable albedo.
 region={'vesper_cant':(54,290,91,344),'sister_sile':(227,398,254,468),'orrin_wake':(271,239,302,302)}[name]
 tile=im.crop(region).resize((96,96),Image.Resampling.LANCZOS).convert('L')
 l=np.asarray(tile,float);al=np.asarray(tile.filter(ImageFilter.GaussianBlur(7)),float);detail=np.clip((l-al)/255,-.14,.14)
 detail=np.concatenate((detail,detail[:,::-1]),1);detail=np.concatenate((detail,detail[::-1]),0);detail=np.tile(detail,(3,3))
 yy,xx=np.indices(detail.shape);rng=np.random.default_rng(19);weave=.017*np.cos(xx*math.pi*.71)+.019*np.cos(yy*math.pi*.53+.2*np.cos(xx*.17))+.013*rng.normal(size=detail.shape)
 base={'vesper_cant':np.array([.67,.566,.43]),'sister_sile':np.array([.59,.493,.365]),'orrin_wake':np.array([.62,.535,.432])}[name]
 rgb=base[None,None,:]*(1+(detail*.72+weave)[:,:,None]);Image.fromarray(np.uint8(np.clip(rgb,0,1)*255)).save(o/(name+'-linen.jpg'),quality=90)

