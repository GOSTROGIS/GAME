from pathlib import Path
import sys
w=Path(__file__).resolve().parent;s=(w/'shape-glasswood.py').read_text(encoding='utf-8-sig').split('if moth:')[0].replace('W,H=(399,600) if moth else (660,440)','W,H=630,420');exec(compile(s,'pelvis volume','exec'))
C=322;V=211
def ell(cx,cy,rx,ry):return ((X-cx)/rx)**2+((Y-cy)/ry)**2
for j,(rx,ry,wall) in enumerate([(178,189,15),(148,151,13),(123,128,12),(100,108,11),(81,86,10),(66,68,9),(49,49,9)]):
 nx=(X-C)/rx;ny=(Y-V)/ry;t=np.arctan2(ny,nx)
 outer=np.sqrt(nx**2+ny**2)
 lobes=1.0+.047*np.sin(3*t+.42*j)+.029*np.cos(7*t+.1*j)-.112*np.exp(-((np.abs(nx)-.02)/.15)**2)*(np.abs(ny)>.52)
 # At each iliac wing a flared crest widens the hoop. The central obturator opening stays unobstructed.
 mid=1-wall/min(rx,ry)-.19*np.abs(np.sin(2*t))**3-.08*(ny<-.42)*(1+np.cos(4*t))
 m=(outer<lobes)&(outer>mid)
 # Twin axial socket cups share an axis even where the more deeply nested hip girdles narrow.
 for side,cx in [(-1,176),(1,464)]:
  cy=216 if side==-1 else 214
  m|=(ell(cx,cy,24-j*.88,32-j*1.07)<1)&(ell(cx,cy,16.8,22.8)>1)
  inner=C+side*rx*.925;lo,hi=sorted([inner,cx]);span=max(hi-lo,1);frac=np.clip((X-lo)/span,0,1)
  for zsign in [-1,1]:
   yy=cy+zsign*(25-j*.60+6.0*np.sin(frac*np.pi));m|=(X>=lo)&(X<=hi)&(np.abs(Y-yy)<(2.35+.30*np.cos(frac*2*np.pi)))
  m&=ell(cx,cy,16.8,22.8)>1
 # Bone fenestrae punched into the wings vary as the nested pelvises turn.
 for side in [-1,1]:
  for y0,xx,dx,dy in [(-.64,.42,.073,.068),(.67,.43,.068,.071)]:
   m&=ell(C+rx*(side*xx+.032*np.sin(j)),V+ry*(y0+.012*np.cos(j)),max(3.3,rx*dx),max(3.6,ry*dy))>1
 depth=lambda x,y,j=j,rx=rx,ry=ry:4+j*8.5+4*np.sin((x-C)/rx*2.7+.27*j)+2.3*np.cos((y-V)/ry*2.2)+.023*(x-C)
 form('pelvis.'+str(j),m,depth,2.08 if j<2 else 1.73,1.08)
