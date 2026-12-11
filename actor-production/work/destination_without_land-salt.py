bone('horizon',(188,104,8),(172,44,5))
left=[(118,140,-5),(158,230,-6),(126,315,-10),(137,376,-13),(130,477,-15),(129,512,-17),(91,579,-25)]
right=[(278,153,17),(318,222,17),(281,313,13),(281,370,12),(309,466,15),(304,516,13),(290,592,1)]
L=makechain('channel.left',left,'horizon');R=makechain('channel.right',right,'horizon')
for side,p,keys in [('left',left,L),('right',right,R)]:
 x,y,d=p[-1]
 for j in range(3):bone(f'toe.{side}.{j}',p[-2],(x+(j-1)*11,y+9-4*(j%2),d+(j-1)*6),keys[-1])
# Paired internal skyline traces descend as the two walking leg channels. Small hanging gates are all one design.
gates=[(162,149,0,(138,105,-4),'horizon'),(215,177,3,(248,135,10),'horizon'),(188,254,-4,(157,220,-7),L[0]),(235,281,5,(282,219,11),R[0])]
for i,(x,y,z,anchor,bn) in enumerate(gates):bone('gate.'+str(i),anchor,(x,y+8,z),bn)
bone('flow',(145,252,-12),(136,292,-11),L[1]);bone('slope',(337,206,10),(326,265,7),R[1]);bone('cast.shadow',(284,371,-6),(307,472,-4),R[3])
setup();saltshell('mirage_arch',['horizon'],224,5.3,(.06,.1,-1))
for side,keys in [('left',L),('right',R)]:
 saltshell('bank.'+side,keys[:4],167,4.65,(.10,.1,-1))
 saltshell('foot.'+side,keys[3:]+['toe.'+side+'.'+str(i) for i in range(3)],149,4.3,(-.17,.12,-1))
# Refracting back edges curl into the main shell and form a city-shaped empty interior, continuous with the legs.
twilight=mat('Distant gray skyline edge',(.036,.033,.040),.28,.47)
def ledge(n,p,b,lit=False):
 for j,(a,q) in enumerate(zip(p,p[1:])):
  chippedbeam(n,a,q,.71 if lit else .56,b,mirage if lit and j%3==0 else twilight)
for j,(x,y,k) in enumerate([(113,149,0),(125,139,1),(138,129,2),(151,126,3),(166,82,4),(182,125,5),(196,115,6),(207,102,7),(223,142,8),(234,148,9)]):
 # Blank, narrow verticals are void outlines; no window or skyline is filled across the central opening.
 height=[9,13,8,15,14,8,12,11,10,8][j]
 ledge('Upper edge around an absent roof',[(x-3,y,11),(x-3,y-height*.7,12),(x,y-height,11),(x+3,y-height*.67,10),(x+3,y,10)],'horizon')
for side,path,keys in [('left',left,L),('right',right,R)]:
 sign=1 if side=='left' else -1
 for j,(a,q) in enumerate(zip(path,path[1:])):
  a=np.array(a);q=np.array(q);offset=np.array([sign*(8 if j<3 else 4),0,6])
  ledge('Skyline continuing into a walking channel',[a+offset,.66*a+.34*q+offset+[sign*1.6,0,2],.33*a+.67*q+offset+[sign*2.7,1,1],q+offset],keys[j],True)
# Gates have a full unfilled tunnel: front/reverse stone plates, jambs and inner soffit.
outer=[(-9.2,-11),(0,-20.0),(9.2,-11),(9.2,12),(0,18),(-9.2,12)]
inner=[(-2.75,-4.5),(0,-8.4),(2.75,-4.5),(2.75,8.4),(0,8.4),(-2.75,8.4)]
for j,(x,y,z,anchor,parent) in enumerate(gates):
 n='gate.'+str(j);vs=[];fs=[];N=len(outer)
 for zoff,shape in [(-2.8,outer),(-2.8,inner),(2.8,inner),(2.8,outer)]:
  vs.extend((x+u,y+v,z+zoff) for u,v in shape)
 for h in range(4):
  for k in range(N):
   k1=(k+1)%N;h1=(h+1)%4;fs.append((h*N+k,h*N+k1,h1*N+k1,h1*N+k))
 o=polybody('Repeated impossible gate fragment',vs,fs,n);o.data.materials.append(twilight);o.data.materials.append(halite)
 for f in o.data.polygons:
  f.use_smooth=False
  if N<=f.index<2*N:f.material_index=1
  elif f.index>=3*N:f.material_index=2
 a=np.array(anchor);q=np.array((x,y-19,z));reg('Hairline of suspended gate',[a,.48*a+.52*q+[.45,.79,.7],q],[.52,.42,.46],n,slate)
 tests.append((n,n,'horizon'))
# Three navigational cues on the shell, each deliberately attached rather than floating free.
flow=[(137,321,-17),(140,301,-25),(153,277,-26),(166,256,-20),(170,235,-14),(162,217,-14),(155,206,-15)]
reg('Surface-flow trace',flow,[.38,.79,.87,.80,.71,.63,.30],'flow',mirage)
for i in range(12):
 t=i/11;x=329-14*t+2.7*np.sin(t*5);y=206+66*t;d=-.2+3*np.sin(t*7);reg('Exposed stepped slope edge',[(x-5.8,y,d),(x,y+1.3,d-.8),(x+5.2,y+.4,d+.7)],[.67,1.02,.68],'slope',halite)
shadow=[(280,369,-7),(291,391,-9),(299,415,-10),(305,445,-6),(309,479,-6)]
reg('Cast-shadow strip on salt',shadow,[1.6,2.3,2.2,1.7,.57],'cast.shadow',violet)
for n in ['flow','slope','cast.shadow']:tests.append((n,n,'horizon'))
for keys in [L,R]:
 for n in keys:tests.append((n,keys[-1],'horizon'))
for side in ['left','right']:
 for j in range(3):
  n=f'toe.{side}.{j}';tests.append((n,n,'horizon'))
def inspect():
 openCity=[first(x,y) for x,y in [(180,177),(190,181),(200,204),(229,201),(238,223),(207,243),(219,275),(207,316),(192,337)]]
 assert openCity.count(None)>=7,openCity
 portal=[]
 for x,y,z,a,n in gates:
  hits=[first(x+u,y+v) for u,v in [(-1,-3),(1,-3),(-1,4),(1,4)]];assert all(h is None for h in hits),hits;portal.append(len(hits))
 return {'cityVoidClearRays':openCity.count(None),'identicalGateTunnelClearRays':portal,'walkingChannels':2,'integratedTerrainCues':['flow','slope','cast shadow']}
