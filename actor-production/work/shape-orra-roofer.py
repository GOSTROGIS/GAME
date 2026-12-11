"""Reconstruct Orra's overlapping garments, boots, face and two forecast lungs from the portrait."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;out=w/'polished-renders/orra_rain_in_ribs';out.mkdir(exist_ok=True,parents=True)
im=Image.open(w/'GAME/assets/characters/npcs/charnel-households/orra-rain-in-ribs-v1.png').convert('RGB').resize((640,960),Image.Resampling.LANCZOS)
rgb=np.asarray(im);light=rgb.max(2)
# Polygon coordinates follow visible seams. Neighboring layers overlap at moving joints.
parts={
'hair':([(129,78),(134,45),(139,24),(149,15),(168,14),(181,23),(185,33),(182,59),(189,82),(183,96),(146,91)],22,10),
'face':([(143,50),(149,36),(154,29),(160,25),(171,23),(182,32),(184,45),(181,56),(181,63),(174,70),(161,72),(153,66),(147,60)],14,-11),
'neck':([(149,59),(171,63),(171,80),(182,88),(172,102),(145,94),(143,79)],12,-4),
'hood':([(130,74),(150,83),(165,92),(183,84),(198,77),(204,90),(186,103),(166,115),(141,102),(123,90)],10,-10),
'body':([(118,86),(146,90),(168,104),(194,88),(207,95),(207,135),(202,181),(210,199),(194,212),(143,214),(121,192),(123,133)],28,2),
'leftlung':([(148,98),(156,106),(163,121),(169,139),(168,149),(164,158),(152,166),(137,173),(136,149),(136,126),(141,107)],13,-24),
'rightlung':([(181,102),(190,104),(199,122),(205,142),(203,159),(197,166),(186,157),(179,142),(176,122)],11,-22),
'sash':([(126,172),(152,179),(169,180),(192,174),(204,178),(210,200),(182,208),(152,204),(127,205)],12,-20),
'lapel.L':([(121,95),(137,103),(135,151),(133,201),(120,250),(114,316),(103,360),(68,399),(72,360),(86,301),(99,241),(110,195)],8,-10),
'lapel.R':([(199,93),(209,89),(217,107),(215,157),(217,201),(229,271),(245,388),(246,406),(230,369),(220,365),(206,303),(201,239)],8,4),
'skirt.L':([(125,199),(161,206),(153,260),(145,311),(137,357),(117,363),(111,343),(115,276)],13,-8),
'skirt.R':([(182,202),(204,201),(211,248),(213,296),(217,346),(194,353),(187,354),(187,291)],12,1),
'tabard':([(155,201),(181,202),(183,246),(178,296),(170,301),(150,288)],9,-18),
'boot.L':([(109,346),(137,352),(135,370),(128,392),(123,426),(126,445),(129,455),(125,465),(107,465),(103,458),(107,425),(107,392)],13,-9),
'boot.R':([(168,336),(192,342),(195,371),(188,393),(190,417),(198,431),(217,442),(218,449),(205,451),(185,446),(168,439),(171,411),(167,379)],13,13),
'thigh.L':([(126,204),(157,205),(151,251),(148,294),(138,353),(111,368),(110,347),(119,278)],16,-1),
'thigh.R':([(162,204),(195,201),(201,248),(196,292),(194,357),(168,356),(161,312)],15,12),
'arm.L':([(90,91),(118,80),(124,106),(116,139),(116,163),(111,196),(107,229),(102,245),(89,243),(84,228),(87,206),(88,181),(93,154),(92,128)],13,-4),
'arm.R':([(197,85),(216,83),(220,120),(221,151),(226,175),(236,215),(236,236),(225,243),(216,222),(211,194),(204,161),(198,122)],11,9),
'hand.L':([(89,236),(103,236),(108,247),(108,259),(105,270),(100,272),(93,268),(90,260),(88,250)],6,-5),
'hand.R':([(222,236),(234,231),(238,246),(238,259),(232,266),(225,273),(222,268),(223,259)],5,7),
'pauldron.L':([(87,86),(96,78),(109,68),(124,67),(131,77),(126,88),(108,97),(94,108),(88,106)],14,2),
'pauldron.R':([(187,84),(198,76),(215,71),(219,87),(214,104),(203,100)],11,9),
}
for name,(poly,amplitude,depth) in parts.items():
    maskim=Image.new('L',(640,960));ImageDraw.Draw(maskim).polygon([(x*2,y*2) for x,y in poly],fill=255)
    mask=(np.asarray(maskim)>0)&(light>6);mask=ndi.binary_fill_holes(ndi.binary_closing(mask,iterations=2))
    if name.startswith('hand.'):
        mask[503:,:]=False
    labels,_=ndi.label(mask);counts=np.bincount(labels.ravel());counts[0]=0;mask=labels==counts.argmax()
    Y,X=np.nonzero(mask);y0=max(0,Y.min()-4);y1=Y.max()+5;x0=max(0,X.min()-4);x1=X.max()+5
    m=mask[y0:y1,x0:x1];y,x=np.mgrid[y0:y1,x0:x1]/2
    dist=ndi.distance_transform_edt(m)/2;wmax=ndi.maximum_filter1d(dist,129,axis=1)
    ratio=np.divide(dist,np.maximum(wmax,.6))
    thick=amplitude*np.sqrt(np.maximum(0,2*ratio-ratio*ratio))*np.minimum(1,np.sqrt(wmax/8))
    # Preserve the rounded ends of sleeves, skull and fingertips in profile.
    limit=ndi.gaussian_filter(wmax,3.2)*1.18+.9
    thick=np.minimum(thick,limit)
    thick=ndi.gaussian_filter(thick,1.7)*m
    off=np.full(m.shape,float(depth));relief=ndi.gaussian_filter(light[y0:y1,x0:x1].astype(float),2)/255
    if name=='face':
        off-=3*np.exp(-((x-161)/7)**2-((y-53)/6)**2) + 2*np.exp(-((x-178)/5)**2-((y-52)/5)**2)
        off-=7*np.exp(-((x-175)/4)**2-((y-49)/8)**2)+2*np.exp(-((x-172)/9)**2-((y-60)/4)**2)
    if name.startswith('lapel') or name.startswith('skirt') or name=='tabard':
        off+=4*np.cos((x-.14*y)/4.2)
    if name.startswith('arm.') or name.startswith('boot.'):off+=3*np.sin(y/17)
    zs=np.arange(np.floor(off.min()-amplitude-7),np.ceil(off.max()+amplitude+7),.90)
    field=np.minimum((dist-ndi.distance_transform_edt(~m)/2)[:,:,None],(thick+relief*1.5)[:,:,None]-np.abs(off[:,:,None]-zs))
    v,f,_,_=marching_cubes(field.astype('f'),0,allow_degenerate=False)
    np.savez_compressed(out/(name+'.npz'),v=np.column_stack([(v[:,1]+x0)/2,(v[:,0]+y0)/2,zs[0]+v[:,2]*.9]),f=f[:,::-1])
print(len(parts),'individually fitted layers')
