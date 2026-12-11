from pathlib import Path
import sys
w=Path(__file__).resolve().parent
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig').split("exec(compile((w/('razorwing-model.py'")[0].replace('W,H=(399,600) if moth else (660,440)','W,H=640,427')
exec(compile(s,'carillon-base','exec'))
out.mkdir(parents=True,exist_ok=True)
patina=mat('Green-black bell bronze',(.089,.075,.047),.69,.44)
brass=mat('Worn bell lip',(.24,.175,.075),.73,.42)
shadow=mat('Rain-black shadow edge',(.036,.028,.022),.36,.59)
wire=mat('Resonant brass filament',(.23,.171,.093),.65,.48)
bone('root',(333,222,0),(333,105,0))
rings=[('torso.outer',(333,157,0),62,69),('torso.middle',(326,155,-12),48,56),('torso.inner',(320,164,-25),32,45)]
for n,(x,y,d),rx,ry in rings:bone(n,(x,y,d),(x,y-ry,d),'root')
routes=[(156,81,4),(504,116,13),(323,377,-13)]
for i,(x,y,d) in enumerate(routes):bone('shadow.'+str(i),(x,y,d),(x,y-34,d),'root')
arms=[[(271,112,1),(214,185,0),(165,216,-8),(130,237,-13)],[(409,103,4),(449,152,0),(461,210,-6),(471,236,-13)]]
legs=[[(294,214,9),(253,284,0),(260,354,-5),(228,385,-22)],[(370,212,4),(390,296,-8),(399,367,-15),(414,400,-33)]]
for j,arr in enumerate(arms+legs):
 ns=['upper','lower','end'];p='root'
 for i,n in enumerate(ns):
  bn='limb.%d.%s'%(j,n);bone(bn,arr[i],arr[i+1],p);p=bn
 if j<2:
  for i in range(4):
   a=arr[-1];bone('digit.%d.%d'%(j,i),a,(a[0]+i*1.1,a[1]+20,a[2]-2*i),p)
bells=[(326,282,19,-8,'root'),(462,305,26,-13,'limb.1.end'),(404,207,9,3,'torso.outer'),(315,249,5,-29,'torso.inner')]
for i,(x,y,r,d,p) in enumerate(bells):bone('bell.'+str(i),(x,y-r*2,d),(x,y,d),p)
setup()
def outline(n,path,rad,m,b):
 return tube(n,path,[rad]*len(path),m,b,9)
def branch(n,p,r,b,material=paint):
 return rod(n,p,r,material,b,14,.95,material==paint)
def fitting(n,a,b,r,bind):
 a=np.array(a);b=np.array(b);axis=b-a
 for i,(f,k) in enumerate([(0,1),(.10,.91),(.75,.76),(.91,.95),(.97,1)]):
  pts=[a+(f+v)*axis for v in [-.024,0,.024]]
  branch(n+' collar',pts,[r*k*.86,r*k,r*k*.87],bind,brass if i in [1,3] else patina)
def circle(n,c,rx,ry,t,depth,b,metal=paint):
 x,y,d=c;vs=[];faces=[];S=104;K=12
 for i in range(S):
  a=math.tau*i/S
  for j in range(K):
   phi=math.tau*j/K;vs.append(pt(x+(rx+t*math.cos(phi))*math.cos(a),y+(ry+t*math.cos(phi))*math.sin(a),d+depth*math.sin(phi)+5*math.cos(a)))
 for i in range(S):
  for j in range(K):faces.append((i*K+j,((i+1)%S)*K+j,((i+1)%S)*K+(j+1)%K,i*K+(j+1)%K))
 o=obj(n,vs,faces,metal);skin(o,[[(b,1)]]*len(vs));uv(o)
def skinpoly(n,coords,d,thick,b,face=paint,edge=shadow):
 from mathutils.geometry import tessellate_polygon
 v=[pt(x,y,d) for x,y in coords];F=list(tessellate_polygon([v]));L=len(v)
 faces=[tuple(reversed(f)) for f in F]+[tuple(L+i for i in f) for f in F]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)]
 o=obj(n,v+[q+Vector((0,thick/220,0)) for q in v],faces,face);o.data.materials.append(edge)
 for f in list(o.data.polygons)[len(F)*2:]:f.material_index=1
 uv(o);skin(o,[[(b,1)]]*len(o.data.vertices))
for i,(n,c,rx,ry) in enumerate(rings):
 broad=[7,5,8][i];circle('Chased bronze carillon',c,rx,ry,broad,[13,12,11][i],n)
 for k in [-1,1]:circle('Reeded frame lip',(c[0],c[1],c[2]-6),rx+k*broad*.85,ry+k*broad*.85,1.1,2,n,brass)
 for k in range(18-i*3):
  a=math.tau*k/(18-i*3);p=(c[0]+rx*math.cos(a),c[1]+ry*math.sin(a),c[2]-10+5*math.cos(a));joint('Bronze rivet',p,1.65,n)
# inward cheeks cut the distinctive neck, with flared shoulders around the empty ringer.
for flip in [-1,1]:
 shape=[(9,136),(18,140),(23,150),(23,174),(18,188),(11,189),(8,169),(12,162),(15,158),(15,149),(13,141)]
 skinpoly('Inner ringer cheek',[(321+flip*x,y) for x,y in shape],-35,17,'torso.inner')
 p=[(321+flip*x,y,-36) for x,y in [(9,136),(15,144),(15,155),(11,162),(8,166),(12,181),(15,192)]]
 outline('Keyhole worn inner edge',p,.95,brass,'torso.inner')
for x,y in [(334,94),(279,157),(392,154),(331,222)]:
 branch('Bearing axle',[(x,y,-22),(x,y,1),(x,y,20)],[3.7,4,5],'root',patina)
# Open bronze lantern and pointed roof on top.
for y,rx in [(69,36),(75,37),(94,34)]:
 p=[(335+rx*math.cos(t),y+4*math.sin(t),22*math.sin(t)) for t in np.linspace(0,math.tau,65)];outline('Lantern ring',p,2.2,patina,'root')
for i in range(9):
 a=i*math.tau/9; path=[(335+math.cos(a)*r,y,math.sin(a)*z) for r,y,z in [(35,94,22),(35,72,22),(32,58,20),(25,48,15),(12,42,9),(4,35,3)]]
 branch('Lantern bronze rib',path,[2,2.2,2,2.4,1.6,2],'root')
branch('Fluted lantern spire',[(335,49,0),(335,41,0),(335,35,0),(335,27,0),(335,22,0),(335,8,0)],[21,12,6,4.5,2,.5],'root')
for j,arr in enumerate(arms+legs):
 for i in range(3):
  bn='limb.%d.%s'%(j,['upper','lower','end'][i]);a=np.array(arr[i]);b=np.array(arr[i+1]);R=([6.4,7,6] if j<2 else [10.5,9.4,9])[i];joint('Bearing knuckle',a,R*1.30,bn)
  if i==2 and j>=2:
   branch('Sabaton',[(a[0],a[1],a[2]),(a[0],a[1]+13,a[2]),(b[0],b[1],b[2]),(b[0]+(-17 if j==2 else 10),b[1]+3,b[2]-12)],[8,13,9,.8],bn)
  else:
   branch('Hammered carillon vambrace',[a,a*.84+b*.16,a*.3+b*.7,b],[R*.88,R,R*.66,R*.88],bn);fitting('Edge',a,b,R*1.10,bn)
for j in range(2):
 for i in range(4):
  b='digit.%d.%d'%(j,i)
  if j==0:p=[(130+10*i,235-4*i,-15+i*4),(122+12*i,244-4*i,-18+i*4),(118+14*i,256-2*i,-22+i*5),(117+16*i,273-3*i,-20+i*6),(118+16*i,276-3*i,-18+i*6)]
  else:p=[(450+8*i,221+i*1.5,-15+i*3),(445+10*i,233+i,-17+i*3),(442+12*i,249,-20+i*4),(443+12*i,259+i*2,-19+i*4)]
  branch('Articulated bronze talon',p,[3.1,2.6,2,1,.32] if j==0 else [3.2,2.4,1.8,.36],b)
for i,(x,y,r,d,parent) in enumerate(bells):
 bn='bell.'+str(i);branch('Bell tether',[(x,y-r*3.3,d),(x-.5,y-r*2.1,d),(x,y-r*1.55,d)],[1.4,1,1.2],bn,wire)
 profile=[(.05,-1.6),(.32,-1.5),(.50,-1.25),(.56,-.55),(.73,-.18),(.95,-.08),(1,0),(.89,.04),(.76,-.12),(.46,-.57),(.38,-1.22),(.03,-1.31)]
 vs=[];fs=[]
 for rr,yy in profile:
  for a in np.linspace(0,math.tau,40,endpoint=False):vs.append(pt(x+rr*r*np.cos(a),y+yy*r,d+r*rr*np.sin(a)))
 for k in range(len(profile)-1):
  for h in range(40):fs.append((40*k+h,40*k+(h+1)%40,40*(k+1)+(h+1)%40,40*(k+1)+h))
 o=obj('Open flared bell',vs,fs,paint);skin(o,[[(bn,1)]]*len(vs));uv(o);joint('Bell clapper',(x,y-2,d),r*.16,bn)
for j,arr in enumerate(arms+legs):
 for idx in range(2):
  n='limb.%d.%s'%(j,['upper','lower'][idx]);a=np.array(arr[idx]);b=np.array(arr[idx+1])
  for k in range(2):
   p=a*.3+b*.7+np.array([k*9-4,0,3]);q=p+np.array([.9,24+7*(j%2)+k*8,1])
   branch('Hanging chime cord',[p,(p+q)/2,q],[.68,.5,.62],n,wire);branch('Small bronze chime',[q-[0,3,0],q,q+[0,3,0]],[1.3,2,3.3],n,patina)
tower=[(-17,44),(-14,40),(-12,24),(-11,18),(-13,17),(-11,12),(-9,12),(-10,2),(-12,2),(-9,-3),(-9,-13),(-11,-15),(-8,-17),(-8,-29),(-7,-22),(-4,-26),(-3,-38),(-2,-42),(0,-55),(2,-43),(4,-38),(5,-24),(8,-20),(10,-27),(9,-16),(12,-14),(10,-12),(10,-4),(13,1),(10,2),(10,12),(13,17),(11,17),(13,39),(17,44)]
for i,(x,y,d) in enumerate(routes):
 f=[1,.87,.91][i];b='shadow.'+str(i);p=[(x+dx*f,y+dy*f) for dx,dy in tower];skinpoly('Rain-black optical tower',p,d,1.4,b)
 outline('Shadow outline',[(a,c,d-.1) for a,c in p+[p[0]]],.48,wire,b)
 # Each side is one continuous resonant filament whose ends follow the two optical markers.
 j=(i+1)%3;a=np.array(routes[i]);bb=np.array(routes[j]);ts=np.linspace(0,1,27);pts=[a*(1-t)+bb*t for t in ts];weights=[[('shadow.'+str(i),1-t),('shadow.'+str(j),t)] for t in ts];tube('Resonant route filament',pts,[.57]*len(ts),wire,weights,8)
# Cast shoulder yokes couple the rotating assembly to the arm hinges.
for p,q,r in [((290,124,6),(271,112,1),7),((374,116,6),(409,103,4),8)]:
 a=np.array(p);b=np.array(q);mid=(a+b)*.5-np.array([0,3,0]);branch('Bronze shoulder yoke',[a,mid,b],[r,r*.73,r],'root',patina);fitting('Yoke',a,b,r,'root')
for x,y,d in [(271,112,1),(409,103,4)]:
 joint('Shoulder bearing housing',(x,y,d),9,'root');joint('Pin boss',(x,y,d-7),4.3,'root')
arch=[(321+15.3*np.cos(t),150+16.5*np.sin(t),-36) for t in np.linspace(np.pi,2*np.pi,41)]
outline('Joined arch above absent ringer',arch,2.05,patina,'torso.inner')
outline('Reeded forehead of keyhole',[(x,y-1.05,d-.7) for x,y,d in arch],.75,brass,'torso.inner')
for n,*_ in rings:tests.append((n,n,'limb.3.lower'))
for i in range(3):tests.append(('shadow.'+str(i),'shadow.'+str(i),'shadow.'+str((i+1)%3)))
for i in range(4):
 tests.append(('bell.'+str(i),'bell.'+str(i),'limb.3.lower'))
 for n in ['upper','lower','end']:tests.append(('limb.%d.%s'%(i,n),'limb.%d.end'%i,'torso.outer'))
for i in range(2):
 for j in range(4):tests.append(('digit.%d.%d'%(i,j),'digit.%d.%d'%(i,j),'torso.outer'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
samples=[first(x,y) for x,y in [(320,143),(320,151),(320,160),(320,170),(320,180),(322,190)]]
assert all(x is None for x in samples),samples
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'ringerOpenSamples':len(samples),'torsoFrames':3,'opticalMarkers':3,'continuousRouteLines':3},indent=2))
print(len(report),'independent pose checks;',len(samples),'clear rays through ringer')

