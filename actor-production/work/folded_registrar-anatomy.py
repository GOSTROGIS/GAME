cent=(215,321,48)
bone('cage',cent,(215,240,48))
# Quad points run clockwise from upper left in the painted elevation. Distance bends each plane into the open chamber.
faceset={
 'left':[(67,184,-58),(148,220,40),(145,406,39),(64,452,-58)],
 'right':[(284,218,36),(365,183,-56),(366,450,-56),(286,408,36)],
 'ceiling':[(128,112,-46),(299,112,-46),(244,208,43),(185,208,43)],
 'floor':[(184,406,41),(249,406,41),(298,495,-44),(131,495,-44)],
 'rear':[(159,222,67),(271,220,67),(270,390,67),(161,391,67)],
 'door':[(228,251,-68),(285,228,-20),(284,381,-20),(228,407,-68)]}
mapping={'left':(108,324,21,45),'right':(326,325,21,45),'ceiling':(215,164,28,30),'floor':(215,458,31,25),'rear':(201,321,24,41),'door':(261,325,17,40)}
for n,q in faceset.items():
 a,b,c,d=map(np.asarray,q);parent='panel.'+n;bone(parent,a,d if n not in ('ceiling','floor') else b,'cage')
 x,y,rx,ry=mapping[n];bone('mouth.'+n,(x,y+ry*.42,np.mean([p[2] for p in q])),(x,y+ry*.8,np.mean([p[2] for p in q])),parent)
bone('void.square',(27,157,-72),(77,157,-72),'cage')
setup()
# Octagonal rail path with four through-depth struts reads as a cabinet from the front.
for side,dd in [('near',-65),('far',67)]:
 pts=[(30,144,dd),(215,53,dd),(404,144,dd),(404,492,dd),(216,584,dd),(30,492,dd)]
 if side=='far':pts=[(x*.83+36,y*.85+46,z) for x,y,z in pts]
 for i,a in enumerate(pts):
  b=pts[(i+1)%len(pts)];bandbeam(side+' frame '+str(i),a,b,9 if side=='near' else 6,'cage')
  sphere(side+' bolt '+str(i),a,(9,10,10),'cage',brass)
  if side=='near':
   bandbeam('depth rail'+str(i),a,(a[0]*.83+36,a[1]*.85+46,67),6,'cage')
   if i in (0,2,3,5):
    b_=np.array(b);a_=np.array(a);link('blackened ferrule',a_*.78+b_*.22,a_*.24+b_*.76,13,'cage',paint,steps=8)
for x,y,dz,sg in [(70,143,-65,1),(361,143,-65,-1),(70,496,-65,1),(360,496,-65,-1)]:
 verts=[(x+dx,y+dy+sg*dx*(-.14 if y<300 else .16),dz+dep) for dep in (-11,14) for dx,dy in ((-18,-10),(18,-10),(18,10),(-18,10))]
 polybody('Square mortise',verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'cage',iron)
 for i in range(4):link('Mortise edge',verts[i],verts[(i+1)%4],1.7,'cage',brass)
for x in (42,387):
 for lo,hi in ((228,307),(331,401)):
  bandbeam('Ivory sleeve',(x,lo,-63),(x,hi,-63),10,'cage')
# Closed backed relief surfaces, independently jaw-weighted, with high enough topology to retain brow, nose and lips.
for n,raw in faceset.items():
 q=np.array(raw,dtype=float);a,b,c,d=q;parent='panel.'+n;x0,y0,rx,ry=mapping[n];vs=[];fs=[];weights=[];N=42;M=54
 norm=np.cross(b-a,d-a);norm/=np.linalg.norm(norm)
 if norm[2]>0:norm*=-1
 def qpt(u,v):return (1-v)*((1-u)*a+u*b)+v*((1-u)*d+u*c)
 for reverse in (False,True):
  for j in range(M+1):
   for i in range(N+1):
    u=i/N;v=j/M;p=qpt(u,v);xx=(p[0]-x0)/rx;yy=(p[1]-y0)/ry
    def bump(cx,cy,sx,sy):return float(np.exp(-((xx-cx)/sx)**2-((yy-cy)/sy)**2))
    relief=9*bump(0,0,1.05,1.3)+8*bump(0,-.08,.23,.63)+5*bump(0,.14,.38,.2)+3*bump(0,.76,.48,.29)
    for k in (-1,1):relief+=3.8*bump(k*.48,-.45,.43,.17)-2.7*bump(k*.50,-.22,.34,.17)+3*bump(k*.54,.13,.33,.38)
    relief+=2.7*bump(0,.53,.52,.095)-1.9*bump(0,.46,.50,.049)
    vs.append(p+norm*(-4 if reverse else relief));jaw=0 if reverse else min(.97,bump(0,.66,.64,.23)*1.21);weights.append([(parent,1-jaw),('mouth.'+n,jaw)])
 stride=(N+1)*(M+1)
 for j in range(M):
  for i in range(N):
   fi=j*(N+1)+i;inds=(fi,fi+1,fi+N+2,fi+N+1);fs.extend([inds,tuple(t+stride for t in reversed(inds))])
 edge=list(range(N+1))+[j*(N+1)+N for j in range(1,M+1)]+list(range(stride-2,stride-2-N,-1))+[j*(N+1) for j in range(M-1,0,-1)]
 for k,i in enumerate(edge):
  h=edge[(k+1)%len(edge)];fs.append((i,h,h+stride,i+stride))
 o=polybody(n+' single carved face',vs,fs,weights)
 o.data.materials.append(iron)
 for face in o.data.polygons:
  if face.index<2*N*M and face.index%2==1:face.material_index=1
 # Rear ring of chased rivets on an iron backing.
 for u0,v0 in ((.07,.08),(.93,.08),(.07,.92),(.93,.92),(.5,.08),(.5,.92)):
  p=qpt(u0,v0)-norm*4.1;sphere('Back plate rivet',p,(2,2,2),parent,brass)
 # Anchor native colors to the undeformed carving; no texture skating across the deepest nose/cheeks.
 lay=o.data.uv_layers.active
 for lp in o.data.loops:
  idx=lp.vertex_index%stride;p=qpt((idx%(N+1))/N,(idx//(N+1))/M);lay.data[lp.index].uv=(p[0]/W,1-p[1]/H)
 for j,aa in enumerate(q):bandbeam(n+' fillet '+str(j),aa,q[(j+1)%4],2.8,parent)
 for j in range(3):
  p=a*.85+d*.15+(d-a)*.30*j;link(n+' pin',p,p+.09*(d-a),5,parent,brass)
tests=[]
for nm in faceset:
 tests.extend([('panel.'+nm,'panel.'+nm,'cage'),('mouth.'+nm,'mouth.'+nm,'panel.rear' if nm!='rear' else 'cage')])
# Chalk aperture, deliberately empty. Counterplay can displace its guide without folding an adjacent carved surface.
p0=np.array((36,150,-62));u=np.array((61,-29,0));v=np.array((0,0,80))
for i,(a,b) in enumerate(zip([p0,p0+u,p0+u+v,p0+v],[p0+u,p0+u+v,p0+v,p0])):link('Empty chalk guide '+str(i),a,b,1.3,'void.square',chalk)
tests.append(('void.square','void.square','panel.door'))
def inspect():
 probes=[first(x,y) for x,y in [(100,203),(122,168),(327,167),(115,457),(314,455)]]
 assert probes.count(None)>=2,probes
 return evidence(dict(carvedFaces=len(faceset),independentMouths=sum(k.startswith('mouth.') for k in report),emptyFrameRays=probes.count(None),rearPanelDepth=first(189,301),frontDoorDepth=first(252,304)))

