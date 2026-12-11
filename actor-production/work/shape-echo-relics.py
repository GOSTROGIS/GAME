"""Trace the choir's illustrated fragments and give each relic an independent curved volume."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
def prep(slug):
    W,H=(480,320) if slug=='interval_thief' else (320,480)
    r=next(r for r in roster if r['key']=='bestiary/'+slug);out=w/'polished-renders'/slug;out.mkdir(parents=True,exist_ok=True)
    im=np.asarray(Image.open(w/'GAME'/r['concept']).convert('RGB').resize((W,H),Image.Resampling.LANCZOS))
    lum=im.max(2).astype(float);border=np.median(np.concatenate([lum[:,:5],lum[:,-5:]],axis=1),axis=1)
    def shape(name,points,depth,thick,keep=None,base=5):
        mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(points,fill=255)
        mask=(np.array(mask)>0)&(lum>border[:,None]+base)
        mask=ndimage.binary_closing(mask,iterations=1)
        if keep is not None:mask &=keep
        labs,_=ndimage.label(mask);sizes=np.bincount(labs.ravel());mask=np.isin(labs,np.flatnonzero(sizes[1:]>15)+1)
        holes,_=ndimage.label(~mask);size=np.bincount(holes.ravel());mask|=(holes!=0)&(size[holes]<12)
        yy,xx=np.where(mask);assert len(xx)>35,name
        signed=ndimage.distance_transform_edt(mask)-ndimage.distance_transform_edt(~mask)
        xs=np.arange(xx.min()-2,xx.max()+3,.97);ys=np.arange(yy.min()-2,yy.max()+3,.97);y,x=np.meshgrid(ys,xs,indexing='ij')
        dist=ndimage.map_coordinates(signed,[y,x],order=1);c=depth(x,y);h=.78+np.sqrt(np.maximum(0,dist))*thick
        zs=np.arange(np.floor((c-h).min()-2),np.ceil((c+h).max()+2),1.16)
        field=np.minimum(dist[:,:,None],h[:,:,None]-abs(zs-c[:,:,None])).astype('float32')
        v,f,_,_=marching_cubes(field,0,allow_degenerate=False)
        np.savez_compressed(out/(name+'.npz'),v=np.column_stack([xs[0]+v[:,1]*.97,ys[0]+v[:,0]*.97,zs[0]+v[:,2]*1.16]),f=f[:,::-1])
    if slug=='interval_thief':
        boxes=[(7,36,90,135),(123,27,234,123),(252,48,341,132),(428,91,462,160),(399,172,478,271),(261,221,335,276),(147,222,234,277),(9,195,144,286)]
        for i,(l,t,r,b) in enumerate(boxes):
            shape('rest.'+str(i),[(l,t),(r,t),(r,b),(l,b)],lambda x,y,i=i,l=l,t=t:9*np.sin((x-l)/26+i)+.13*(y-t)+8*mathcos(i),1.55)
        for side,off in [('left',0),('right',253)]:
            # Each lip follows its own silhouette; the open oral cavity is never meshed.
            def shifted(points):
                if side=='left':return points
                # The right mouth faces its partner and bulges further toward its outside corner.
                return [(np.interp(x,[35,82,111,145,184],[430,399,370,331,293]),y+np.interp(x,[35,111,184],[0,4,-1])) for x,y in points]
            shape('upper.'+side,shifted([(35,169),(50,144),(82,119),(96,107),(124,101),(144,113),(160,144),(181,153),(184,164),(156,167),(145,150),(128,132),(110,130),(92,137),(65,154),(45,171)]),lambda x,y,off=off:-8-14*np.sin((x-off-38)/142*np.pi)+.13*(y-145),2.6)
            shape('lower.'+side,shifted([(36,166),(62,179),(87,199),(113,204),(143,193),(154,174),(176,165),(185,165),(173,181),(157,197),(147,218),(129,230),(105,232),(80,221),(57,198),(36,181)]),lambda x,y,off=off:-11-12*np.sin((x-off-38)/142*np.pi)-.08*(y-185),2.8)
    elif slug=='stone_soprano':
        boxes=[[(65,150),(64,94),(101,40),(143,14),(187,7),(208,25),(174,42),(133,54),(100,90)],
               [(184,22),(211,13),(250,35),(272,81),(274,128),(255,94),(237,58)],
               [(177,68),(211,70),(238,97),(243,135),(226,169),(216,175),(223,131),(214,98)],
               [(219,197),(236,166),(266,120),(278,122),(269,164),(251,194)],
               [(234,192),(251,184),(286,215),(300,266),(284,326),(260,348),(272,309),(279,265),(263,221)],
               [(91,429),(128,436),(188,440),(233,415),(271,357),(281,351),(277,407),(232,447),(166,465),(116,453)],
               [(49,301),(62,317),(81,357),(122,389),(187,403),(167,419),(111,414),(71,391),(50,355)],
               [(183,405),(208,373),(224,308),(223,289),(245,305),(250,353),(238,390)],
               [(17,286),(10,255),(17,211),(54,166),(67,161),(45,208),(38,239),(40,279),(54,296)],
               [(56,231),(66,236),(58,272),(71,300),(103,319),(124,328),(97,332),(67,317),(52,292)]]
        for i,poly in enumerate(boxes):
            shape('note.'+str(i),poly,lambda x,y,i=i:10+23*np.sin((x-150)/80+i*.3)+16*np.cos((y-225)/96+i*.75),1.55)
        y,x=np.indices((H,W));head=((x-145)/13)**2+((y-151)/20)**2<1
        throat=((x-164)/15)**2+((y-196)/22)**2<1
        shell=[(95,77),(128,78),(165,94),(194,118),(219,167),(226,214),(219,268),(196,327),(175,369),(139,380),(134,357),(125,316),(112,298),(111,280),(97,261),(86,222),(85,167),(89,119)]
        shape('fossil',shell,lambda x,y:-12+15*((x-151)/67)**2+7*np.sin((y-94)/96),2.5,~(head|throat),3.7)
    elif slug=='cantor_oss':
        shape('lower.arc',[(41,303),(53,308),(85,376),(124,410),(186,408),(235,381),(264,312),(270,308),(277,359),(255,402),(208,436),(154,451),(92,436),(53,405),(37,365)],lambda x,y:8+27*np.sin((x-52)/88)+.07*(y-386),2.1)
    elif slug=='nave_resonator':
        crescents=[
            [(112,124),(119,98),(142,76),(168,62),(192,63),(209,76),(219,93),(221,118),(205,145),(198,140),(207,119),(207,102),(196,88),(181,84),(160,90),(139,103),(126,120)],
            [(237,209),(266,214),(291,227),(310,251),(317,276),(300,304),(280,323),(254,337),(225,334),(204,319),(190,294),(182,281),(198,285),(213,305),(230,316),(251,317),(273,305),(292,283),(299,267),(288,246),(270,232),(241,225)],
            [(125,303),(133,331),(145,351),(163,366),(188,365),(205,350),(211,333),(209,308),(201,286),(209,280),(225,302),(231,329),(224,355),(208,377),(187,389),(163,385),(141,376),(123,354),(117,327)]]
        for i,poly in enumerate(crescents):
            shape('resonance.'+str(i),poly,lambda x,y,i=i:-42+8*np.cos(x/27+i)+3*np.sin(y/25),1.5)
def mathcos(i):return np.cos(i*.83)
if __name__=='__main__':
 for slug in sys.argv[1:]:prep(slug)
