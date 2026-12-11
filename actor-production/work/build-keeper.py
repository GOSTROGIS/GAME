from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1]
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');s=s[:s.index("exec(compile((w/('razorwing-model.py'")].replace("W,H=(399,600) if moth else (660,440)","W,H=(447,670)");exec(compile(s,'keeper-setup','exec'))
bone('drain',(211,312,16),(212,227,15));bone('chest',(212,227,15),(217,143,6),'drain');bone('head',(216,128,5),(217,57,-5),'chest');bone('grate',(214,295,-35),(219,144,-37),'drain')
for s,p in [('L',[(145,157,9),(125,252,4),(95,326,0),(79,408,-8)]),('R',[(299,147,12),(347,241,5),(353,313,2),(343,368,-8)])]:
 bset('arm.'+s,p,'chest',['shoulder','elbow','claw'])
for s,p in [('L',[(175,326,3),(166,453,5),(157,535,9),(147,614,9),(122,650,-4)]),('R',[(243,329,9),(279,393,-2),(310,508,-8),(330,600,-6),(329,653,-14)])]:
 bset('leg.'+s,p,'drain',['hip','knee','shin','foot'])
bone('spur',(79,406,-9),(33,532,-12),'arm.L.claw')
cells=[]
for layer in range(2):
 for row in range(4):
  for col in range(3):
   x=[149,202,258][col]-row*4.9+(7 if layer==1 else 0);y=[157,216,279,347][row]+(6 if layer else 0);z=(-4 if not layer else 26)+2.5*np.sin(col*1.8+row*.7);n=f'cell.{layer+1}.{row+1}.{col+1}'
   if row==1 and col==1 and not layer:x=191
   bone(n,(x,y+8,z),(x,y-7,z),'chest' if row<2 else 'drain');cells.append((n,x,y,z,row,col,layer))
tendrils={
 'crown.L':[(208,71,2),(213,43,8),(244,38,12),(255,25,10),(262,19,8)],'crown.R':[(219,67,1),(235,56,6),(257,52,11),(270,33,13),(288,29,10),(300,17,11)],
 'spray.L':[(137,180,11),(128,148,14),(145,115,17),(139,90,13),(129,69,14),(139,44,22)],'spray.R':[(327,193,13),(354,205,20),(372,225,21),(384,285,27),(415,327,31),(414,368,30)],
 'coil.L':[(155,445,16),(123,465,23),(103,487,32),(104,508,35),(119,535,26),(107,567,22),(79,597,23),(74,622,30),(96,650,31)],
 'coil.mid':[(209,445,19),(225,478,26),(227,515,30),(212,551,30),(213,569,27),(239,591,23),(236,613,22),(214,632,31)],
 'coil.R':[(296,428,25),(336,444,26),(374,454,18),(404,493,24),(410,535,24),(392,554,19),(367,556,18),(352,541,18)],
 'drip.R':[(352,365,11),(352,391,12),(362,402,7),(391,398,6),(413,417,8),(409,449,10),(396,466,12)]}
for n,p in tendrils.items():
 bone(n,p[0],p[len(p)//2],'head' if n.startswith('crown') else 'arm.R.claw' if n=='drip.R' else 'chest' if n.startswith('spray') else 'drain');bone(n+'.tip',p[len(p)//2],p[-1],n)
setup();getform('skull',['head','chest']);getform('spur',['spur'])
for s in ['L','R']:
 getform('arm.'+s,['arm.'+s+'.'+n for n in ['shoulder','elbow','claw']]);getform('leg.'+s,['leg.'+s+'.'+n for n in ['hip','knee','shin','foot']])
iron=mat('Immersed wrought iron',(.060,.067,.066),.79,.38);wet=mat('Sealed liquid facets',(1,1,1),.38,.29);t=wet.node_tree;node=t.nodes.new('ShaderNodeTexImage');node.image=native;t.links.new(node.outputs['Color'],t.nodes.get('Principled BSDF').inputs['Base Color'])
sludge=mat('Black wet sides',(.014,.019,.022),.32,.25);patina=mat('Raised edges of wet metal',(.104,.107,.098),.68,.33);brass=mat('Brass key reflection',(.444,.295,.103),.70,.37)
def grate_z(x,y):return -35+.075*(x-217)+4.1*np.sin((y-105)/130)
def bar(name,xy,r):
 pp=spline([(x,y,grate_z(x,y)) for x,y in xy]);ts=np.linspace(0,1,len(pp));rr=r*(.90+.10*np.cos(ts*12.5)+.16*np.sin(ts*math.pi));tube(name,pp,rr,iron,'grate',12,.88)
for p,r in [([(90,140),(165,130),(229,124),(287,119),(365,116)],3.0), ([(90,197),(150,192),(213,184),(279,178),(375,178)],3.5), ([(79,255),(150,250),(213,246),(275,244),(317,243)],3.45), ([(81,323),(148,319),(210,315),(275,314),(318,314)],3.25), ([(98,395),(141,392),(208,391)],3.2), ([(145,102),(137,136),(123,194),(110,254),(99,319),(98,395)],2.85), ([(175,105),(169,129),(156,190),(150,250),(146,319),(140,390),(134,453)],3.6), ([(231,98),(226,126),(216,184),(214,246),(211,314),(208,391),(207,462)],3.75), ([(290,92),(287,121),(279,177),(275,243),(275,315)],3.55), ([(334,79),(329,118),(327,169)],3.2)]:
 bar('Tapered sluice grille bar',p,r)
for x,y in [(137,136),(169,129),(226,126),(287,121),(329,118),(122,194),(156,190),(216,184),(279,177),(110,254),(150,250),(214,246),(275,243),(99,319),(146,319),(211,314),(275,315),(140,391),(208,391)]:
 d=grate_z(x,y);rod('Forged square intersection',[(x,y-5,d),(x,y-2,d-.6),(x,y+2,d-.6),(x,y+5,d)],[3.1,5.0,5.0,3.2],iron,'grate',8)
 # Wet glint is physically raised from the front face of the forged joint.
 tube('Rivet pin',[(x,y,d-3),(x,y,d-5.3),(x,y,d-6)],[2.6,2.2,1.3],patina,'grate',8)
# A narrow rear crosspiece anchors the grate in front of the creature without closing its openings.
for x,y in [(163,142),(275,137),(207,315)]:rod('Tethered grille lug',[(x,y,grate_z(x,y)),(x+2,y+5,-19),(x+4,y+6,-6)],[2.5,2.1,2.7],iron,'grate',9)
def power(a,p):return math.copysign(abs(a)**p,a)
for idx,(n,x,y,z,row,col,layer) in enumerate(cells):
 w0=([21.5,23.5,21][col]-.77*row)*(1-.085*layer);hh=[24,25,27,22.5][row];dd=9+3.5*np.cos(idx*.71);N=28;vs=[];fs=[];slots=[];uvpos=[]
 sample=[(246,211),(243,274),(167,279),(190,348),(251,151),(170,346),(292,263)][idx%7];u0,v0=sample
 # Rounded-square drops retain separated edges even when an outer square trades places with a rear square.
 for j,(fac,dep) in enumerate([(.03,-1.05),(.55,-1.07),(.87,-.98),(1.,-.70),(1.0,.71),(.87,.96),(.5,1.04),(.03,1.03)]):
  for k in range(N):
   a=k*math.tau/N;u=power(math.cos(a),.51);v=power(math.sin(a),.55);wob=1+.033*np.sin(5*a+idx)+.030*np.cos(3*a-idx*.51);xx=w0*fac*u*wob;yy=hh*fac*v*wob
   vs.append(pt(x+xx+.07*yy,y+yy,z+dep*dd+1.2*math.sin(2*a+idx)*fac+.055*xx));uvpos.append(((u0+xx*.50)/447,1-(v0+yy*.61)/670))
 for j in range(7):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k));slots.append(0 if j<4 else 1)
 fs.extend([tuple(reversed(range(N))),tuple(range(7*N,8*N))]);slots.extend([0,1]);o=obj('Distributed liquid square '+str(idx+1),vs,fs,wet);o.data.materials.append(sludge);lay=o.data.uv_layers.new(name='Paint')
 for lp in o.data.loops:lay.data[lp.index].uv=uvpos[lp.vertex_index]
 for f,s in zip(o.data.polygons,slots):f.material_index=s
 skin(o,[[(n,1)]]*len(vs));tests.append((n,n,'head'))
 # Thin wet planes fold over each independent square before tapering into hanging drops.
 for fil in range(2):
  side=1 if (idx+fil)%2 else -1;off=side*w0*(.58+.14*fil);px=x+off
  path=[(px-2.8,y-hh*.77,z-dd*.87),(px+1.3,y-hh*.38,z-dd*1.04),(px-1.4,y+hh*.07,z-dd*1.06),(px+2.6,y+hh*.56,z-dd*1.03),(px+.8,y+hh*.94,z-dd*.71),(px-.5,y+hh*(1.10+.12*fil),z-dd*.55)]
  rod('Sagging shoulder of liquid square',path,[.31,.66,1.26,1.4,1.19,.28],sludge,n,8)
 if idx%3==1:
  px=x-w0*.52;py=y+hh*1.07;rod('Attached sluice drop',[(px,py,z-dd*.75),(px-.3,py+2.4,z-dd*.70),(px,py+4.3,z-dd*.60)],[.60,1.18,.20],patina,n,7)
 if n=='cell.1.2.2':
  keydep=z-1.15*dd-1.5;bow=[(x+5.8*math.cos(t),y-11+4.6*math.sin(t),keydep) for t in np.linspace(0,math.tau,33)]
  tube('Single key reflection bow',bow,[.95]*len(bow),brass,n,9)
  rod('Reflected brass key stem',[(x,y-6.7,keydep),(x-1,y+.3,keydep-.7),(x-2.4,y+12.7,keydep-.8)],[1.1,1.4,1.12],brass,n,9)
  for k in [0,1]:rod('Reflected key bit',[(x-2.1,y+8.5+3.0*k,keydep-.6),(x-5.6,y+8.4+3.0*k,keydep-.6)],[1.15,1.0],brass,n,7)
for i,(n,p) in enumerate(tendrils.items()):
 pp=spline(p);ts=np.linspace(0,1,len(pp));mix=np.clip((ts-.43)/.16,0,1);ww=[[(n,1-v),(n+'.tip',v)] for v in mix];r=(3.2 if not n.startswith('coil') else 4.6)*(1-ts*.85)*(1+.20*np.sin(ts*14+i));tube('Trailing twisted water strand',pp,r,sludge,ww,10)
 for j in range(2):
  phase=i+j*2.7;pp2=pp.copy();pp2[:,0]+=r*.6*np.sin(ts*35+phase);pp2[:,2]+=r*.65*np.cos(ts*35+phase);tube('Silver water ridge',pp2,.28+r*.12,patina,ww,7)
 tests.append((n,n+'.tip','grate'))
for s in ['L','R']:
 for n,dist,still in [('arm.'+s+'.shoulder','arm.'+s+'.claw','head'),('leg.'+s+'.hip','leg.'+s+'.foot','head'),('leg.'+s+'.knee','leg.'+s+'.foot','grate')]:tests.append((n,dist,still))
tests.extend([('grate','grate','cell.1.2.2'),('head','head','grate'),('spur','spur','head')])
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
win=[]
for x,y in [(139,165),(195,159),(251,152),(134,223),(190,221),(248,209),(129,285),(186,281),(246,277),(177,355),(239,350)]:
 dg=bpy.context.evaluated_depsgraph_get();hit,*_=bpy.context.scene.ray_cast(dg,pt(x,y,grate_z(x,y)-6),Vector((0,1,0)),distance=13/220);win.append(not hit)
assert all(win),win
gaps=[first(x,y) is None for x,y in [(110,447),(121,543),(201,545),(253,497),(272,554),(281,611)]];assert sum(gaps)>=3,gaps
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'discreteWetCells':len(cells),'reflectedBrassKeys':1,'openGrilleRays':sum(win),'clearLowerRays':sum(gaps)},indent=2));print(len(report),'pose checks;',sum(win),'open grate bays and',sum(gaps),'lower clearances')

