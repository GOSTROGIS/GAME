# The posterior silhouette comes from the same civilian's hair and coat, with a sewn rear yoke and split hem.
strand=mat('Dark wavy hair locks',(.020,.015,.012),.03,.66)
for j in range(21):
 u=(j-10)/10;start=(211+u*13,99+7*abs(u),2+4*(1-u*u));middle=(210+u*24,126+u*2,11+10*(1-u*u));bottom=(206+u*25,154-4*u,6+10*(1-u*u));end=(203+u*25+1.5*math.sin(j),171-8*abs(u),5+8*(1-u*u))
 pp=spline([start,middle,bottom,end]);t=np.linspace(0,1,len(pp));pp[:,0]+=1.2*np.sin(t*12+j)*np.sin(math.pi*t)
 tube('Swept rear hair lock',pp,.20+1.12*np.sin(math.pi*t)**.62,strand,'head',7,.63)
seam=mat('Coat piping',(.041,.036,.027),.07,.73)
for sg in [-1,1]:
 M,N=44,18;vs=[];fs=[];uvc=[];xy=[]
 for i in range(M):
  t=i/(M-1);yy=179+t*281
  for j in range(N):
   f=j/(N-1);half=np.interp(t,[0,.08,.19,.39,.52,.78,1],[30,54,56,50,49,56,65]);cx=211+3*t;split=(max(0,t-.65)/.35)**1.6*12
   x=cx+sg*(split+f*(half-split));y=yy+(1-t)*9*f-6*t*f+5*t*t*np.sin(f*2.4)
   mid=3+.10*(x-217)+5*np.sin(y/69)+6*np.sin((x-142)/12)*np.clip((y-320)/100,0,1)
   d=mid+7.5+30*(1-f*f)**.56+4.4*np.sin(f*math.pi*3.5+t*.65)*max(0,t-.32)
   vs.append(pt(x,y,d));xy.append((x,y));uvc.append(((228+11*f+2*np.sin(4*t))/440,1-(349+59*t+4*f)/660))
 for i in range(M-1):
  for j in range(N-1):
   a=i*N+j;fs.append((a,a+N,a+N+1,a+1))
 o=obj('Split rear coat panel',vs,fs,paint);lay=o.data.uv_layers.new(name='Paint')
 for lp in o.data.loops:lay.data[lp.index].uv=uvc[lp.vertex_index]
 skin(o,nearest(np.array(xy),['pelvis','spine','chest','hem.'+('L' if sg<0 else 'R')]))
 for k in [0,9]:
  path=[]
  for i in range(3,M):
   c=vs[i*N+k];path.append((220+c.x*240,650-c.z*240,c.y*240+.5))
  weights=nearest(np.array(path)[:,:2],['pelvis','spine','chest','hem.'+('L' if sg<0 else 'R')]);tube('Back seam piping',path,[.47]*len(path),seam,weights,7)
