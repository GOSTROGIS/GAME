# Three screen leaves per side; their folded outline, hinge elevations and fore/aft offsets come from the concept.
leaves=[]
for side,sign in [('L',-1),('R',1)]:
 for i,(xt,yt,xh,yh,xb,yb,d) in enumerate([(76,31,66,186,48,568,22),(96,86,79,258,63,550,10),(108,204,91,346,67,535,-3)],1):
  root=(218+sign*(31+i*4),184+i*8,14);tip=(218+sign*xt,yt,d+7);hinge=(218+sign*xh,yh,d);tail=(218+sign*xb,yb,d+13)
  n='wing.'+side+'.'+str(i);bone(n+'.hinge',root,hinge,'chest');bone(n+'.leaf',hinge,tip,n+'.hinge');leaves.append((n,root,tip,hinge,tail))
setup();import_body()
for n,root,tip,hinge,tail in leaves:
 base=n+'.hinge';leaf=n+'.leaf';root=np.array(root,dtype=float);tip=np.array(tip,dtype=float);hinge=np.array(hinge,dtype=float);tail=np.array(tail,dtype=float)
 pp=[root,root*.7+hinge*.3+[0,5,8],root*.25+hinge*.75+[0,9,7],hinge];rod('Dorsal surgical hinge',pp,[6.1,5.1,3.7,5.0],char,base,14,.90)
 joint('Covered wing bearing',hinge,7.0,leaf)
 # Broad porcelain tips narrow below the locked glass. Cross-section is convex outside, dark and concave on the reverse.
 stations=[(0,.32),(.08,6.4),(.15,11.0),(.30,13.6),(.42,12.4),(.5,11.0),(.59,10.6),(.76,9.4),(.88,6.8),(.96,3.4),(1,.28)]
 def center(t):
  if t<=.43:return tip+(hinge-tip)*t/.43+np.array([0,0,4.7*math.sin(math.pi*t/.43)])
  return hinge+(tail-hinge)*(t-.43)/.57+np.array([0,0,7.3*math.sin(math.pi*(t-.43)/.57)])
 def width(t):return float(np.interp(t,[a for a,b in stations],[b for a,b in stations]))
 def make_panel(nm,t0,t1,liner=False):
  vs=[];fs=[];slots=[];ts=np.linspace(t0,t1,42);N=8
  for t in ts:
   c=center(t);u=(t-t0)/(t1-t0)
   if liner:
    half=width(t)*.61*min(1.,math.sin(math.pi*u)**.53*2.2)+.05;offs=-4.65
    profile=[(-1,1),(-.84,-.60),(0,-1.28),(.84,-.60),(1,1),(.78,1.45),(0,1.8),(-.78,1.45)]
   else:
    half=width(t);offs=0;profile=[(-1,1.1),(-.80,-2.5),(0,-3.75),(.80,-2.5),(1,1.1),(.72,3.9),(0,5.0),(-.72,3.9)]
   for xx,dep in profile:vs.append(pt(c[0]+half*xx,c[1],c[2]+offs+dep))
  for i in range(len(ts)-1):
   for j in range(N):fs.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j));slots.append(0 if j<4 else 1)
  fs.extend([tuple(reversed(range(N))),tuple(range((len(ts)-1)*N,len(ts)*N))]);slots.extend([1,1]);o=obj(nm,vs,fs,glass if liner else iv);o.data.materials.append(char)
  for f,s in zip(o.data.polygons,slots):f.material_index=s
  skin(o,[[(leaf,1)]]*len(vs))
  if liner:
   for sg in [-1,1]:
    line=[]
    for t in ts:
     c=center(t);u=(t-t0)/(t1-t0);half=width(t)*.61*min(1.,math.sin(math.pi*u)**.53*2.2)+.05;line.append((c[0]+sg*half,c[1],c[2]-4.1))
    tube('Sealed golden interface',line,[.62]*len(line),gold,leaf,7)
 make_panel('Ivory memory reliquary leaf',0,1)
 make_panel('Upper shut black-glass panel',.075,.365,True);make_panel('Lower shut black-glass panel',.525,.855,True)
 for sg in [-1,1]:
  path=[]
  for t in np.linspace(.035,.97,69):
   c=center(t);path.append((c[0]+sg*width(t)*.96,c[1],c[2]+.52))
  tube('Burnished scalpel edge',path,[.70]*len(path),edge,leaf,7)
 for t in [.035,.408,.477,.94]:
  c=center(t);studs('Gilt wing fastener',[(c[0],c[1],c[2]-3.8)],1.22,gold,leaf)
 for ty in [.047,.385,.495,.889]:
  cy=center(ty);half=width(ty)
  for sg in [-1,1]:
   kk=[]
   for h in np.linspace(0,1,17):
    x=cy[0]+sg*(.7+half*.63*math.sin(math.pi*h)**.8);y=cy[1]+(h-.45)*min(23,half*2.5);z=cy[2]-4.1+.8*abs(x-cy[0])/max(half,1);kk.append((x,y,z))
   tube('Inlaid reliquary scroll',kk,[.40+.25*np.sin(math.pi*h) for h in np.linspace(0,1,17)],gold,leaf,6)
 for ty in [.404,.475]:
  c=center(ty);rimpts=[(c[0]+2.2*math.cos(t),c[1]+3.1*math.sin(t),c[2]-3.95) for t in np.linspace(0,math.tau,15,endpoint=False)];ring('Keyed hinge escutcheon',rimpts,.49,gold,leaf,6)
 tests.append((base,leaf,'helm'));tests.append((leaf,leaf,'helm'))
# Mantle is supported by a narrow segmented rear yoke, visible when wings fold.
for s,sign in [('L',-1),('R',1)]:
 p=[(215+sign*5,187,10),(216+sign*22,187,16),(216+sign*37,199,21),(218+sign*43,212,17)]
 rod('Wing harness yoke',p,[3.5,4.1,3.6,2.1],gold,'chest',12)
def verify_extra():
 # Check each closed glass upper panel directly in its local wing envelope.
 results=[]
 for n,root,tip,hinge,tail in leaves:
  t=.22;c=np.array(tip)+(np.array(hinge)-tip)*t/.43+np.array([0,0,4.7*np.sin(math.pi*t/.43)])
  origin=pt(c[0],c[1],c[2]-8);hit,pos,*_=bpy.context.scene.ray_cast(dg,origin,Vector((0,1,0)),distance=13/240);results.append(bool(hit))
 assert len(results)==6 and all(results),results
 return {'independentWingLeaves':6,'sealedGlassPanelsSampled':sum(results)}

