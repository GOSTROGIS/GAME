from pathlib import Path
import sys
w=Path(__file__).resolve().parent;s=(w/'shape-glasswood.py').read_text(encoding='utf-8-sig').split('if moth:')[0].replace('W,H=(399,600) if moth else (660,440)',"W,H=(400,600) if actor=='culvert_bishop' else (600,400)")
exec(compile(s,'sluice forms','exec'))
mask=nd.binary_closing(sig>7,iterations=1)
def oval(x,y,rx,ry):return ((X-x)/rx)**2+((Y-y)/ry)**2 < 1
def smoothpiece(name,path,depth,scale):
 m=poly(path);form(name,m&((sig>5)|nd.binary_erosion(m,iterations=3)),depth,scale)
if actor=='puddle_face':
 exclude=np.zeros_like(mask)
 faceparts={'nose':[(254,151),(265,135),(284,146),(296,159),(303,180),(301,195),(286,203),(266,204),(248,190),(244,180)],'lips':[(246,214),(260,203),(281,200),(301,204),(316,218),(320,232),(303,248),(280,254),(259,250),(241,234)]}
 for n,outline in faceparts.items():
  m=poly(outline);exclude|=m;smoothpiece(n,outline,lambda x,y:-7-9*np.exp(-((x-274)/12)**2-((y-177)/16)**2),2.0)
 for x,y,rx,ry in [(382,129,37,24),(224,111,21,15),(192,183,12,18),(172,232,14,21),(246,275,16,20)]:exclude|=oval(x,y,rx,ry)
 form('surface_net',mask&~exclude,lambda x,y:3+.09*(x-280)+9*np.sin(x/44+y/60)+.026*(y-180),1.25,1.10)
elif actor=='culvert_bishop':
 areas={'mask':[(156,42),(158,26),(170,13),(190,10),(203,22),(209,43),(200,65),(181,88),(167,80)],'hand_near':[(74,251),(85,250),(87,266),(72,290),(66,313),(53,324),(51,313),(32,326),(28,322),(42,304),(23,311),(24,301),(42,286),(36,269),(39,263),(59,269)],'hand_far':[(311,249),(322,254),(330,264),(360,260),(361,266),(340,277),(358,293),(363,307),(359,314),(344,301),(345,321),(340,323),(330,301),(329,320),(320,319),(317,301),(307,313),(303,307),(310,286)]}
 exclude=np.zeros_like(mask)
 for n,outline in areas.items():
  exclude|=poly(outline);smoothpiece(n,outline,lambda x,y:1+3*np.sin(y/62),2.6 if n=='mask' else 1.0)
 arch=(X>99)&(X<249)&(Y>111)&(Y<265)
 # Extract the shadow-water trains, robe and limbs, leaving the arch and currents to separate fittings.
 m=mask&~exclude&~arch
 form('robes',m,lambda x,y:4+.14*(x-180)+13*np.sin(y/53+x/33)+13*np.sin(x/12)*np.clip((y-270)/110,0,1),2.75,1.24)
else:
 path=np.array([(68,344),(103,324),(142,286),(166,254),(205,224),(250,220),(288,229),(326,213),(333,180),(359,153),(384,136),(417,124),(451,114),(459,97),(435,79),(409,68),(414,56),(446,58),(479,60),(493,45),(516,37)])
 from scipy.spatial import cKDTree
 spans=np.linspace(0,len(path)-1,400);line=np.column_stack([np.interp(spans,np.arange(len(path)),path[:,i]) for i in range(2)])
 dist,_=cKDTree(line).query(np.column_stack((X.ravel(),Y.ravel())));dist=dist.reshape(X.shape)
 mask&=~oval(69,344,24,19)
 # The fringe remains thin where it leaves the central current; broad face forms are built separately.
 mask &= dist>np.where(X<180,12,8)
 form('spray',mask,lambda x,y:12*np.sin(x/59+y/42)+.035*(x-280),1.16,1.13)
