"""Bake a linen back weave and tangent normal tile shared by Salt Waste garments."""
import numpy as np
from PIL import Image
from pathlib import Path
p=Path(__file__).resolve().parent
y,x=np.mgrid[0:256,0:256];wave=lambda z:.5+.5*np.cos(z*2*np.pi)
a=wave(x/4);b=wave(y/4);grain=np.random.default_rng(184).normal(0,.025,x.shape)
cross=((x//4+y//4)%2)
height=np.where(cross, .64*a+.20*b,.64*b+.20*a)
large=np.sin((x+y)*2*np.pi/128)*.04+np.sin(x*2*np.pi/32)*.014
val=np.clip(.63+.28*height+large+grain,0,1)
Image.fromarray(np.uint8(val[:,:,None]*np.array([107,98,84]))).save(p/'salt-linen-weave.png')
dx=np.roll(height,1,axis=1)-np.roll(height,-1,axis=1);dy=np.roll(height,1,axis=0)-np.roll(height,-1,axis=0)
n=np.stack([dx*.4,dy*.4,np.ones_like(dx)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(np.uint8(255*(.5+.5*n))).save(p/'salt-linen-normal.png')
