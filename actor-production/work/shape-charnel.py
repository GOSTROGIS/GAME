from pathlib import Path
import sys,json,numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from skimage.measure import marching_cubes
w=Path(__file__).resolve().parent;g=w/'GAME';actor=sys.argv[1];out=w/'polished-renders'/actor;out.mkdir(exist_ok=True,parents=True)
row=next(r for r in json.loads((g/'assets/3d/actors/roster.json').read_text()) if r['key']=='cast/'+actor);source=g/row['concept'];im=Image.open(source).convert('RGB').resize((440,660),Image.Resampling.LANCZOS);lum=np.array(im).max(2)
y,x=np.mgrid[:660,:440]
def polygon(points):
 p=Image.new('L',(440,660));ImageDraw.Draw(p).polygon(points,fill=255);return np.array(p)>0
parts=[]
def emit(n,mask,mid,scale):
 cc,_=nd.label(mask);sz=np.bincount(cc.ravel());mask=np.isin(cc,np.flatnonzero(sz[1:]>7)+1);cc,_=nd.label(~mask);sz=np.bincount(cc.ravel());mask|=sz[cc]<9
 d=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);yy,xx=np.where(mask);st=1.42;xs=np.arange(xx.min()-2,xx.max()+4,st);ys=np.arange(yy.min()-2,yy.max()+4,st);Y,X=np.meshgrid(ys,xs,indexing='ij')
 D=nd.map_coordinates(d,[Y,X],order=1);center=mid(X,Y);th=.85+np.sqrt(np.maximum(D,0))*scale;zs=np.arange(np.floor((center-th).min()-3),np.ceil((center+th).max()+3),1.45)
 f=np.minimum(D[:,:,None],(th[:,:,None]-abs(zs[None,None,:]-center[:,:,None]))*.84)
 v,t,_,_=marching_cubes(f.astype('f'),0,allow_degenerate=False);np.savez_compressed(out/(n+'.npz'),v=np.column_stack((xs[0]+v[:,1]*st,ys[0]+v[:,0]*st,zs[0]+v[:,2]*1.45)),t=t);parts.append(n)
if actor=='mother_nacre_open_rib':
 outer=polygon([(162,10),(250,10),(274,35),(269,72),(311,62),(310,94),(283,124),(275,146),(268,177),(279,211),(278,281),(281,356),(279,403),(262,429),(260,482),(251,535),(224,590),(217,653),(203,653),(210,561),(222,515),(207,490),(202,455),(188,474),(180,524),(173,576),(146,650),(135,650),(156,567),(152,528),(142,469),(145,415),(132,389),(132,332),(134,271),(148,210),(155,164),(146,135),(125,112),(128,90),(166,99),(148,63)])
 door=polygon([(203,166),(214,180),(226,205),(235,234),(238,282),(237,344),(233,402),(217,415),(190,413),(177,403),(176,355),(176,295),(179,250),(183,212),(191,182)])
 mask=outer&~door&((lum>5)|((y>205)&(y<410)&(abs(x-204)<61)))
 emit('shell',mask,lambda X,Y: -7+5*np.sin(Y/65)+.10*(X-204)-10*np.exp(-((X-205)/33)**2-((Y-62)/42)**2),3.9)
 for side,pp in [('L',[(142,390),(160,403),(150,463),(145,531),(143,577),(137,608),(123,620),(46,629),(74,605),(102,577),(113,519),(116,453),(120,414)]),('R',[(252,384),(276,392),(295,417),(306,459),(315,535),(331,579),(359,602),(399,627),(369,637),(318,630),(288,609),(271,583),(257,533),(255,476)])]:
  emit('train.'+side,polygon(pp)&(lum>5),lambda X,Y:22+.18*abs(X-203)+7*np.sin(X/11+Y/71),3.3)
else:
 core=polygon([(200,115),(223,128),(237,117),(253,140),(275,161),(282,202),(276,234),(280,283),(288,323),(282,361),(289,407),(298,463),(321,511),(320,521),(290,507),(275,472),(278,524),(312,568),(345,586),(386,602),(345,609),(289,598),(271,581),(280,604),(311,628),(303,637),(278,632),(256,615),(247,589),(234,562),(233,421),(225,388),(218,408),(213,507),(202,590),(201,626),(194,649),(167,650),(169,628),(176,606),(162,613),(121,626),(44,627),(81,606),(110,587),(136,564),(78,578),(61,571),(106,538),(132,508),(148,470),(159,414),(166,368),(171,325),(180,274),(183,219),(176,181),(173,169),(188,155)])
 emit('regalia',core&((lum>6)|polygon([(201,135),(212,142),(223,142),(238,130),(249,161),(254,223),(251,280),(253,337),(250,394),(247,448),(245,502),(240,548),(235,571),(233,536),(234,490),(228,449),(226,400),(216,367),(215,319),(211,265),(208,217),(199,169)])),lambda X,Y:6*np.sin(Y/77)+.13*(X-220)+14*np.sin(X/15)*np.clip((Y-320)/110,0,1),3.55)
 for side,pp in [('L',[(164,218),(184,211),(181,245),(156,279),(148,314),(137,348),(149,358),(156,380),(140,369),(143,393),(151,406),(147,411),(133,394),(126,377),(129,398),(122,402),(117,383),(118,348),(121,306),(126,272),(139,241)]),('R',[(275,239),(287,249),(301,275),(311,307),(323,339),(335,353),(342,382),(338,402),(326,412),(328,394),(319,408),(310,410),(316,390),(319,375),(305,392),(301,383),(309,363),(316,348),(297,322),(282,301),(267,282)])]:
  emit('arm.'+side,polygon(pp)&(lum>6),lambda X,Y:1+np.sin(Y/61)*9+.1*(X-219),3.05)
(out/'forms.json').write_text(json.dumps(parts));print(actor,parts)

