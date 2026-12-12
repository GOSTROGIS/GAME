"""Register both orthographic paintings by silhouette width and build the packed two-view colour atlas."""
from pathlib import Path
import argparse,json
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter1d,gaussian_filter,binary_erosion
import onnxruntime as ort
p=argparse.ArgumentParser();p.add_argument('work',type=Path);p.add_argument('output',type=Path);p.add_argument('ids',nargs='+');args=p.parse_args()
w=args.work;opts=ort.SessionOptions();opts.intra_op_num_threads=2
session=ort.InferenceSession(str(w/'u2net.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
def cut(im):
    a=np.asarray(im.resize((320,320)),np.float32)/255
    a=(a-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    prob=session.run(None,{session.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0].squeeze()
    return np.asarray(Image.fromarray(np.uint8(np.clip((prob-prob.min())/max(.001,np.ptp(prob)),0,1)*255)).resize((S,S),Image.Resampling.BILINEAR))>114
def expand(im,mask):
    lab=distance_transform_edt(~binary_erosion(mask,iterations=2),return_distances=False,return_indices=True)
    return np.asarray(im.resize((S,S),Image.Resampling.LANCZOS))[lab[0],lab[1],:3]
def bounds(mask):
    ys=np.where(mask.any(axis=1))[0]
    v=np.arange(S);low=[];high=[]
    for y in ys:
        xs=np.where(mask[y])[0];low.append(xs.min());high.append(xs.max())
    return ys[0],ys[-1],gaussian_filter1d(np.interp(v,ys,low),4),gaussian_filter1d(np.interp(v,ys,high),4)
S=640
for id in args.ids:
    folder=args.output/id;folder.mkdir(exist_ok=True,parents=True)
    front=Image.open(w/'march-concepts'/(id+'.webp')).convert('RGB');rear=Image.open(w/'march-back-paintings'/(id+'-rear.webp')).convert('RGB')
    mask=np.asarray(Image.open(w/'march-source-final'/id/'clean-mask.png').convert('RGBA').getchannel('A').resize((S,S)))>106
    reverse=cut(rear);frontpaint=expand(front,mask);backpaint=expand(rear,reverse)
    a,b,left,right=bounds(mask);c,d,l2,r2=bounds(reverse)
    yy,xx=np.mgrid[:S,:S];dy=np.clip(np.rint(c+(yy-a)*(d-c)/max(1,b-a)).astype(int),0,S-1)
    frac=np.clip((xx-left[:,None])/np.maximum(2,(right-left)[:,None]),0,1)
    dx=np.clip(np.rint(r2[dy]-frac*(r2[dy]-l2[dy])).astype(int),0,S-1)
    aligned=backpaint[dy,dx]
    result=Image.new('RGB',(S*3,S*3))
    for i in range(9):
        f=i/8;f=f*f*(3-2*f)
        paint=np.uint8(frontpaint*(1-f)+aligned*f)
        result.paste(Image.fromarray(paint),(i%3*S,i//3*S))
    result.save(folder/'fitted-colour.jpg',quality=92,subsampling=0)
    print(id,flush=True)
