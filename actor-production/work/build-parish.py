from pathlib import Path
import sys
w=Path(__file__).resolve().parent
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig').split("exec(compile((w/('razorwing-model.py'")[0].replace('W,H=(399,600) if moth else (660,440)','W,H=600,400')
exec(compile(s,'parish-base','exec'))
out.mkdir(parents=True,exist_ok=True)
eel=actor=='hymn_eel';paint.name='Drowned Parish vestment';paint.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.54
wood=mat('Wet pew oak',(.060,.043,.031),.16,.55); reed=mat('Drowned reed',(.068,.057,.037),.29,.58); cold=mat('Pale water filament',(.131,.194,.219),.50,.32);darkwater=mat('Blackwater',(.032,.054,.064),.48,.32);wick=mat('Wick-black fingertips',(.040,.035,.023),.21,.62);dent=mat('Tiny water-worn ivory',(.32,.27,.16),.35,.50)
def limb(n,p,r,b,m=paint):return rod(n,p,r,m,b,12,.89,m==paint)
def ribbon(n,path,widths,b,material=paint,fold=1):
 points=spline(path,8);width=np.interp(np.linspace(0,len(widths)-1,len(points)),np.arange(len(widths)),widths);vs=[];fs=[];weights=[]
 for i,(a,r) in enumerate(zip(points,width)):
  tan=points[min(len(points)-1,i+1)]-points[max(0,i-1)];vx,vy=tan[:2];norm=max(np.hypot(vx,vy),.001)
  for j,t in enumerate(np.linspace(-1,1,7)):
   v=a+np.array([-vy/norm*t*r,vx/norm*t*r,fold*r*(.18*np.cos(t*6.28+i*.07)+.19*t)]);vs.append(pt(*v))
   if isinstance(b,str):weights.append([(b,1)])
   else:
    f=i/(len(points)-1)*(len(b)-1);k=min(int(f),len(b)-2);weights.append([(b[k],1-(f-k)),(b[k+1],f-k)])
  if i:
   for j in range(6):
    k=(i-1)*7+j;fs.append((k,k+7,k+8,k+1))
 o=obj(n,vs,fs,material);uv(o);skin(o,weights);return o
def tapered(n,c,rr,bind,material=paint):
 x,y,d=c;rx,ry,rz=rr;vs=[];fs=[];L=22;N=40
 for j,a in enumerate(np.linspace(.012,np.pi-.012,L)):
  for k,b in enumerate(np.linspace(0,math.tau,N,endpoint=False)):
   vs.append(pt(x+rx*np.sin(a)*np.cos(b)*(1+.17*np.cos(a)),y-ry*np.cos(a),d+rz*np.sin(a)*np.sin(b)))
 for j in range(L-1):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 fs += [tuple(reversed(range(N))),tuple(range((L-1)*N,L*N))]
 o=obj(n,vs,fs,material);uv(o);skin(o,[[(bind,1)]]*len(vs))
def planline(pre,path,parent):
 ns=[]
 for i,(a,b) in enumerate(zip(path,path[1:])):
  n=pre+'.'+str(i);bone(n,a,b,ns[-1] if ns else parent);ns.append(n)
 return ns
cx=172 if eel else 177;top=113 if eel else 119;bot=231 if eel else 237;head=(174,65,-1) if eel else (166,70,-1)
bone('body',(cx,bot,0),(cx,top,0));bone('neck',(cx,top,0),(head[0],head[1]+9,0),'body');bone('mask',(head[0],head[1]+12,0),(head[0],head[1]-19,0),'neck')
bone('halo',(head[0],head[1],1),(head[0],head[1]-35,1),'neck')
if eel:arms=[[(138,130,7),(115,196,4),(65,224,-9),(47,231,-14)],[(214,120,6),(266,155,2),(323,178,-8),(348,178,-13)]]
else:arms=[[(148,125,7),(123,170,5),(80,220,-10),(65,235,-13)],[(222,117,4),(277,177,3),(302,233,-10),(313,262,-14)]]
armbones=[];fingers=[]
for j,arm in enumerate(arms):
 ns=planline('arm.'+str(j),arm,'body');armbones.append(ns)
 paths=[]
 for i in range(4):
  x,y,d=arm[-1]
  if eel:
   f=[(x,y,d),(x+(-1 if j==0 else 1)*(5+i*2),y+i-3,d+i-2),(x+(-1 if j==0 else 1)*(15+i*4),y+(-15+10*i),d+i*2),(x+(-1 if j==0 else 1)*(17+i*5),y+(-31+17*i),d+i*3)]
  else:
   f=[(x+1.8*i,y-2*i,d),(x+(4*i-12),y+12-2*i,d+i-3),(x+(5*i-21),y+20+i,d+i-5),(x+(5*i-22),y+34+i-2*(i%2),d+i-.4)]
   if j: f=[(2*x-a,b+4*i,z) for a,b,z in f]
  key='talon.%d.%d'%(j,i);bone(key,f[0],f[-1],ns[-1]);paths.append((key,f))
 fingers.append(paths)
if eel:
 trunk=[(173,218,4),(199,249,4),(238,274,3),(283,294,-2),(338,311,-6),(395,318,-5),(445,307,0),(491,287,5),(520,295,10),(546,326,15)]
 swim=planline('flank',trunk,'body')
 bone('note',(182,83,-14),(406,108,-15),'mask')
else:
 for i,y in enumerate([150,169]):bone('pew.'+str(i),(170,y,-1),(432,y+38,-4),'body')
 for i,y in enumerate([88,332]):bone('ripple.'+str(i),(174,y,0),(403,y+6,0))
veils=[]
if eel:
 anchors=[(207,125,5),(204,152,13),(225,216,6),(210,228,2),(82,220,-3),(110,202,0),(325,176,1),(277,157,0),(337,319,7),(491,288,9)]
 tips=[(325,139,20),(338,218,16),(355,249,26),(310,262,21),(203,354,15),(152,314,17),(451,248,9),(405,252,19),(485,343,16),(578,314,16)]
else:
 anchors=[(210,110,7),(224,116,13),(222,122,18),(219,131,3),(209,179,3),(214,195,8),(199,202,6),(183,219,3),(172,231,9),(121,170,5),(110,183,8)]
 tips=[(360,133,16),(443,151,25),(491,167,18),(458,181,13),(477,229,17),(454,251,11),(515,288,9),(478,300,13),(407,323,8),(142,254,3),(125,251,17)]
for i,(a,b) in enumerate(zip(anchors,tips)):
 a=np.array(a);b=np.array(b);sw=(np.array([0,8+i%3*3,4]) if (eel and i in (4,5,6,7)) or not eel and i>8 else np.array([0,9+4*(i%3),5]))
 mid=a*.45+b*.55+sw
 par=('flank.4' if i==8 else 'flank.7' if i==9 else armbones[0 if i in [4,5] else 1][1] if i in [4,5,6,7] else 'body') if eel else (armbones[0][1] if i>8 else 'body')
 path=[a,a*.72+mid*.28+sw*.3,mid,mid*.4+b*.6-sw*.4,b];ns=planline('veil.'+str(i),[a,mid,b],par);veils.append((ns,path))
setup()
# Individually lashed pew ribs with a real nave between rib tiers.
for i,y in enumerate(np.linspace(top+6,bot-9,9)):
 t=(y-top)/(bot-top);wide=(24 if eel else 27)*(1-.43*max(0,t-.59))*(.65+.35*np.sin(np.pi*t)**.55)
 for sgn in [-1,1]:
  xx=cx+sgn*wide;path=[(cx+sgn*3,y+2,-15),(cx+sgn*wide*.55,y,-22),(xx,y-5,-13),(xx+sgn*2,y-5,2),(cx+sgn*wide*.60,y-2,17),(cx+sgn*6,y,17)]
  limb('Warped pew rib',path,[1.4,2.5,2.35,2.25,1.95,1.3],'body')
for sgn in [-1,1]:
 p=[(cx+sgn*8,top-8,5),(cx+sgn*26,top+7,6),(cx+sgn*30,(bot+top)*.5,8),(cx+sgn*23,bot-10,6),(cx+sgn*6,bot+1,4)]
 limb('Tapered nave frame',p,[2.8,3.2,3.3,2.3,1.6],'body')
limb('Flooded spinal wick',[(cx,top-10,11),(cx+1,top+30,14),(cx+3,bot-30,15),(cx,bot,8)],[5,6,6,4],'body',darkwater)
limb('Flooded neck',[(cx,top+5,4),(head[0]+5,top-12,1),(head[0]+3,head[1]+15,2)],[8,5.5,6],'neck')
tapered('Reflective water-film face',head,(18,24,13.3),'mask')
for j in range(3):
 x,y,d=head;r=22+6*j
 p=[(x+r*np.cos(a),y+(r+6)*np.sin(a),d+7+j+3*np.cos(a)) for a in np.linspace(0,math.tau,82)];limb('Bound reed halo',p,[1.65-j*.27]*len(p),'halo',reed)
 for k in range(14):
  a=(k+.28*j)*math.tau/14;vx=np.cos(a);vy=np.sin(a);px=x+r*vx;py=y+(r+6)*vy
  limb('Reed thistle',[(px,py,d+8),(px+2*vx-vy,py+2*vy+vx,d+7),(px+3.3*vx-vy,py+3.3*vy+vx,d+8)],[.65,.38,.1],'halo',reed)
for j,(arm,ns) in enumerate(zip(arms,armbones)):
 for i,(a,b,n) in enumerate(zip(arm,arm[1:],ns)):
  a=np.array(a);b=np.array(b);r=[8.3,7.1,4.4][i];limb('Robe-covered arm',[a,a*.77+b*.23,a*.27+b*.73,b],[r,r*1.2,r*.69,r*.64],n);joint('Drowned joint',a,r*.9,n)
 for key,p in fingers[j]:limb('Wick-tipped hand',p,[2.75,2.1,1.55,.28],key)
for i,(ns,path) in enumerate(veils):
 for j in range(3):
  pp=np.array(path,float);pp[1:,1]+=np.array([1.2,3,4,3])*(j-1);pp[1:,2]+=np.array([1,3,5,8])*(j-1)
  ribbon('Frayed streamed robe',pp,[3.8,6.2,4.5,2.9,.1],ns)

# Collarbones join the water-film neck and both shoulder sockets.
for j,arm in enumerate(arms):
 a=np.array((cx,top-10,4));b=np.array(arm[0]);mid=(a+b)*.50+[0,-4,0]
 limb('Submerged clavicle',[a,mid,b],[4,4.5,5],'body',wood)
 ribbon('Collar mantle',[a,mid+[0,2,-2],b+[0,4,-3]],[3.2,6.6,6.2],'body')
 limb('Trailing neck tendon',[(head[0]+(j*2-1)*7,head[1]+13,2),a+[j*4-2,-2,-2],b],[1.6,2.1,2],'body',wood)
# The nave's ragged stole locks to the rim and splits into separate pointed trains.
for j in range(4):
 base=np.array((cx+8+j*4,bot-12+j,8+j*2))
 if eel:
  mid=base+[47+j*7,50+j*2,j*2];end=base+[93+j*9,77+j*4,j*3];names=[swim[0],swim[1],swim[2]]
 else:
  mid=base+[44+j*7,52+j,3+j*2];end=base+[105+j*13,78+j*3,j*3];names=veils[8][0]
 ribbon('Lower streaming stole',[base,base*.45+mid*.55+[0,8,2],mid,end],[3.5,7,4,.12],names)
exec(compile((w/('hymn-eel-geometry.py' if eel else 'aisle-floater-geometry.py')).read_text(encoding='utf-8-sig'),'swimmer anatomy','exec'))
for j,ns in enumerate(armbones):
 for n in ns:tests.append((n,ns[-1],'body'))
 for key,_ in fingers[j]:tests.append((key,key,'body'))
for ns,_ in veils:tests.append((ns[0],ns[-1],'body'))
tests.extend([('mask','mask','body'),('halo','halo','body')])
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
gaps=[(x,y) for x in (cx-15,cx+14) for y in np.arange((113 if eel else 119)+11,bot-11,1) if first(x,y) is None]
assert len(gaps)>28,len(gaps)
(out/'anatomy-pose-review.json').write_text(json.dumps({'independentControls':report,'emptyRibRays':len(gaps),'mechanics':mechanics},indent=2))
print(len(report),'independent poses,',len(gaps),'clear samples between ribs')


