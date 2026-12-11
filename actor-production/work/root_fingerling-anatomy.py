rng=np.random.default_rng(203);moss=mat('Sodden root bark',(.087,.068,.041),.14,.84);umber=mat('Soil in furrows',(.044,.032,.021),.05,.91);fiber=mat('Fine pale rootlet',(.33,.265,.17),.10,.78);cork=mat('Worn cork ridges',(.187,.143,.093),.13,.72);horn=mat('Keratin border',(.365,.288,.188),.25,.51);earth=mat('Clotted heel soil',(.066,.044,.027),.06,.93);clod=mat('Crushed soil edge',(.100,.072,.048),.07,.91)
paths=[
 [(317,112,5),(280,139,10),(241,160,16),(226,183,17),(211,209,18),(199,239,18),(189,265,16),(181,294,12)],
 [(324,113,-7),(291,140,-9),(270,176,-13),(252,209,-17),(246,233,-19),(239,260,-20),(230,293,-18),(219,345,-14)],
 [(333,115,-8),(308,151,-13),(296,192,-18),(284,227,-22),(281,250,-23),(276,289,-21),(271,326,-21),(265,367,-20)],
 [(340,112,2),(328,150,0),(329,184,-3),(335,217,-4),(343,246,-7),(347,277,-9),(349,307,-9),(355,359,-6)],
 [(347,109,15),(353,147,19),(365,175,23),(383,201,28),(389,225,33),(395,251,34),(398,276,33),(402,313,28)]]
rads=[[12,16,15.2,10.1,8.4,6,3.7,.12],[11.8,15.7,14.6,13.4,11.4,8.4,4.75,.14],[13,15.8,15.3,13.8,11.3,8.8,4.85,.16],[13.5,15.6,14.5,12.2,10.4,8,4.8,.13],[12,14.8,13.2,12.4,9,6.7,4.1,.13]]
bone('sample.print',(306,342,49),(306,265,49));bone('emerge',(336,176,0),(333,104,0))
bone('rootstock',(335,135,0),(378,65,0),'emerge');bone('single.nail',(318,108,-23),(296,142,-25),'rootstock')
allbones=[]
for i,ps in enumerate(paths):
 bones=makechain('root.'+str(i+1),[ps[0],ps[2],ps[4],ps[6],ps[-1]],'rootstock');allbones.append(bones)
setup()
# Build continuous tapered, scaly branches with irregular eccentric cross sections and skinning across all joints.
def frames(ps,rs,n=7):
 pts=spline(ps,n);r=np.interp(np.arange(len(pts)),np.linspace(0,len(pts)-1,len(rs)),rs);dd=np.gradient(pts,axis=0);dd/=np.linalg.norm(dd,axis=1)[:,None];u=np.cross(dd,np.array([0.,0.,1.]));u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(dd,u);return pts,r,u,v
def skin_at(j,count,bind,ps=None):
 if isinstance(bind,str):return [(bind,1)]
 t=j/(count-1)*7;idx=0 if t<2 else 1 if t<4 else 2 if t<6 else 3
 for ix,k in enumerate((2,4,6)):
  if abs(t-k)<.4:
   f=(t-k+.4)/.8;return [(bind[ix],1-f),(bind[ix+1],f)]
 return [(bind[idx],1)]
def bark(n,ps,rs,bind,seed,depth=.87):
 pts,rr,ux,vz=frames(ps,rs,6);vs=[];ww=[];fs=[];N=30;rg=np.random.default_rng(seed)
 for j,(p,r,u,v) in enumerate(zip(pts,rr,ux,vz)):
  station=j/(len(pts)-1);tw=.6*station+.10*np.sin(j*.15+seed)
  for k in range(N):
   a=k*math.tau/N;rad=r*(1+.067*np.cos(7*(a+tw))+.047*np.sin(3*a-j*.08+seed)+.024*np.cos(11*a+j*.09))
   vs.append(p+rad*(u*np.cos(a)+v*depth*np.sin(a)));ww.append(skin_at(j,len(pts),bind))
 for j in range(len(pts)-1):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))]);o=polybody(n,vs,fs,ww)
 # These fibers track the material and weight of their local segment under curling poses.
 for k in range(13):
  a0=k*math.tau/13+rg.uniform(-.13,.13);start=int(rg.integers(0,4));end=len(pts)-int(rg.integers(1,7));linepts=[];lineweights=[];radii=[]
  for j in range(start,end):
   t=(j-start)/max(1,end-start-1);a=a0+.3*np.sin(j*.087+k)+.27*j/len(pts);rad=rr[j]*(.99+.025*np.sin(7*a));linepts.append(pts[j]+rad*(ux[j]*np.cos(a)+vz[j]*depth*np.sin(a)));lineweights.append(skin_at(j,len(pts),bind));radii.append(max(.10,min(.88,rr[j]*.066))*(.23+.77*np.sin(np.pi*t)**.40))
  tube('Raised longitudinal bark',linepts,radii,cork if k%4==0 else moss,lineweights,6)
 for k in range(26 if isinstance(bind,str) else 22):
  j=int(rg.integers(3,len(pts)-3));a=rg.uniform(0,math.tau);direction=ux[j]*np.cos(a)+vz[j]*depth*np.sin(a);q=pts[j]+rr[j]*direction;length=rg.uniform(3,10)*(1+.2*int(isinstance(bind,str)));off=direction*rg.uniform(1.5,4.0);pp=[q,q+off*.65+[0,length*.24,0],q+off+[.5,length*.66,.3],q+off*.9+[rg.uniform(-1.6,1.6),length,0]];one=skin_at(j,len(pts),bind);tube('Root hair',pp,[.58,.42,.25,.055],fiber if k%5==0 else moss,[one]*4,6)
 return o
for k,ps in enumerate(paths):bark('Pale hand root '+str(k+1),ps,rads[k],allbones[k],60+k)
# A common bent stock bridges all five roots. Its broken tip has an asymmetrical, layered bark crown.
bark('Bent rhizome',[(310,145,6),(318,130,1),(328,110,0),(340,89,0),(354,73,1),(370,64,0),(390,62,1),(409,69,2),(424,81,2)],[8,18,25,27,25,23,17,11,3.8],'rootstock',221,.94)
for k in range(15):
 a=math.tau*k/15;start=np.array([374+7*np.cos(a),51+8*np.sin(a),13*np.sin(a)]);tip=np.array([410+20*np.cos(.5*a),73+(k%5)*6,13*np.sin(a+.42)]);mid=(start+tip)*.5+[1,-9+.8*(k%5),0]
 pp=[start,mid,tip,tip+[3,4+2*(k%4),1]];rr=[2.3,4.8+(k%3)*.5,3,.20];reg('Peeling rootstock splinter',pp,rr,'rootstock',paint)
 for j in range(2):
  q=tip*.90+mid*.1;ps=[q,q+[.6,5.3,0],q+[1.4*j,13+k%7,-1],q+[1.3-2*j,17+k%13,-2]];tube('Soil fibril',ps,[.50,.35,.16,.04],moss,'rootstock',5)
# A single asymmetrical keratin plate lies over the left-front rootstock. It has a cuticle and a tapering free edge.
base=np.array((308,127,-25));length=np.array((-13,17,-4));wide=np.array((8.1,6,-1));normal=np.cross(length,wide);normal/=np.linalg.norm(normal)
if normal[2]>0:normal=-normal
vs=[];fs=[];N=28;M=14
for layer in (0,1):
 for j in range(M+1):
  t=j/M;mid=base+(2*t-1)*length;radius=max(.035,np.sin(np.pi*t)**.62)*(1.13-.26*t)
  for i in range(N+1):
   u=2*i/N-1;p=mid+u*wide*radius+normal*(0.5 if layer else 2.4+2.5*(1-u*u)*radius);vs.append(p)
st=(M+1)*(N+1)
for j in range(M):
 for i in range(N):
  k=j*(N+1)+i;p=(k,k+1,k+N+2,k+N+1);fs.extend([p,tuple(st+h for h in reversed(p))])
edge=list(range(N+1))+[j*(N+1)+N for j in range(1,M+1)]+list(range(st-2,st-2-N,-1))+[j*(N+1) for j in range(M-1,0,-1)]
for j,i in enumerate(edge):
 h=edge[(j+1)%len(edge)];fs.append((i,h,h+st,i+st))
o=polybody('One ridged fingernail',vs,fs,'single.nail');linepts=[vs[i] for i in edge];tube('Single keratin edge',linepts+[linepts[0]],[.55]*(len(linepts)+1),horn,'single.nail',6)
# A compressed boot print is a separate sample site. Individual staggered tread blocks leave open dark furrows.
def imprint():
 outline=[(298,244),(312,246),(324,256),(330,276),(330,295),(325,313),(323,348),(318,365),(308,370),(292,365),(286,355),(285,330),(284,314),(278,295),(279,273),(285,251)]
 p=[(x,y,48) for x,y in outline];c=(304,310,54);vs=p+[c]+[(x,y,57) for x,y in outline];L=len(p);fs=[(i,(i+1)%L,L) for i in range(L)]+[(i,L+1+i,L+1+(i+1)%L,(i+1)%L) for i in range(L)];polybody('Compressed sole hollow',vs,fs,'sample.print',umber)
 for row in range(12):
  yy=251+row*9.5;wid=np.interp(yy,[251,265,285,306,323,349,360],[13,20,24,20,17,17,13]);cx=304+(1 if row>5 else 0)
  for col in (-1,0,1):
   x=cx+col*wid*.60;rr=wid*.27;slant=(-1 if col<0 else 1)*2.0;top=45+rng.uniform(-1.5,1)
   pts=[(x-rr,yy-3+slant,top),(x+rr*.8,yy-3-slant,top),(x+rr,yy+2.6-slant,top-1),(x-rr*.72,yy+3.2+slant,top)];lower=[(x,y,51) for x,y,d in pts];polybody('Earth tread lug',pts+lower,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'sample.print',paint)
 for k in range(65):
  j=int(rng.integers(len(p)));a=np.array(p[j]);b=np.array(p[(j+1)%L]);tt=rng.random();q=a*(1-tt)+b*tt;rad=rng.uniform(.3,1.6);sphere('Earth crumb',q,(rad,rad*1.3,rad*.8),'sample.print',clod)
imprint()
# The original silhouette supplies the bark texture on both sides. Sample adjacent bark under the modeled nail so the opposite flank carries no phantom nail.
for obj_ in bpy.context.scene.objects:
 if obj_.type!='MESH' or obj_.name.startswith(('One ridged fingernail','Single keratin edge')) or not obj_.data.uv_layers.active:continue
 layer=obj_.data.uv_layers.active
 for lp in layer.data:
  x,y=lp.uv.x*W,(1-lp.uv.y)*H;ax=(x-308)*(-.607)+(y-127)*.795;ac=(x-308)*.795+(y-127)*.607;ell=(ax/23)**2+(ac/12.2)**2
  if ell<1.5:
   t=np.clip((1.5-ell)/.5,0,1);lp.uv.x+=float(17*t/W);lp.uv.y-=float(6*t/H)
tests=[(n,n,'sample.print') for bs in allbones for n in bs]+[('single.nail','single.nail','sample.print'),('emerge','root.3.3','sample.print'),('sample.print','sample.print','rootstock')]
def inspect():
 b=rig.pose.bones['emerge'];b.location.y=.33;posed=coords();drift=float(np.max(np.linalg.norm(posed[gs=='sample.print']-rest[gs=='sample.print'],axis=1)));motion=[float(np.median(np.linalg.norm(posed[gs==q[-1]]-rest[gs==q[-1]],axis=1))) for q in allbones];assert min(motion)>.32 and drift<1e-5;b.location.y=0;bpy.context.view_layer.update()
 results={}
 for i,bs in enumerate(allbones):
  n=bs[-1];bone_=rig.pose.bones[n];bone_.rotation_mode='XYZ';bone_.rotation_euler.x=.83;pp=coords();sel=gs==n;other=gs==allbones[(i+1)%5][-1];travel=float(np.quantile(np.linalg.norm(pp[sel]-rest[sel],axis=1),.9));still=float(np.max(np.linalg.norm(pp[other]-rest[other],axis=1)));assert travel>.035 and still<1e-5;results[n]=dict(travel=travel,adjacentTip=still);bone_.rotation_euler.x=0
 return evidence(dict(roots=5,nails=1,distinctCurlTests=results,tipRiseWhenEmerging=motion,markDrift=drift))


