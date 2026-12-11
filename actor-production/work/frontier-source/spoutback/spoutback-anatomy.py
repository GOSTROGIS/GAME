exec(compile((w/'weaver-organs.py').read_text(),'weaver anatomy','exec'))
legs=[[(210,197,19),(84,144,44),(50,174,50),(35,231,61),(22,293,67)],[(202,202,15),(129,168,32),(96,191,42),(112,230,52),(125,274,57)],[(314,199,19),(383,143,33),(414,167,39),(434,217,51),(430,281,56)],[(305,202,29),(351,172,43),(379,192,54),(392,228,63),(382,258,68)],[(215,204,-12),(122,176,-31),(78,226,-47),(60,281,-54),(44,327,-66)],[(247,227,-12),(216,195,-27),(188,253,-47),(178,307,-60),(175,357,-71)],[(274,220,-11),(265,201,-28),(297,251,-46),(315,301,-59),(351,351,-73)],[(351,203,-5),(410,157,-21),(477,182,-36),(509,233,-53),(537,311,-67)]]
bone('body',(230,173,0),(333,193,0));L=[makechain(f'leg.{i}',p,'body') for i,p in enumerate(legs)];bone('bladder',(275,143,22),(145,66,20),'body');bone('spout',(292,122,0),(428,74,-6),'body');bone('bubble',(424,96,-1),(437,128,-3),'spout');bone('anchor',(160,153,-28),(152,207,-28),'body');setup()
arachnid_legs(legs,L,14);muscle([(170,157,10),(216,173,9),(266,179,6),(306,181,2),(344,194,-2),(357,209,-5)],[(33,39),(62,55),(49,54),(32,41),(21,25),(9,16)],'body',hair=520);spiderface((334,199,-28),29,'body');water=waterglass('Water beneath leaded glass',(.095,.34,.35),.80)
muscle([(84,121,22),(108,101,22),(151,85,22),(200,76,22),(242,68,22),(281,65,22),(310,77,22)],[(13,12),(42,40),(67,61),(65,62),(51,54),(32,31),(5,7)],'bladder',N=46)
for j in range(7):
 t=(j+.6)/7;xx=83+222*t;yy=116-49*t;rr=63*np.sin(t*np.pi)**.60
 for sign in [-1,1]:
  ps=[]
  for a in np.linspace(0,math.tau,55):
   ps.append([xx+15*np.sin(a+sign*.6),yy+rr*np.cos(a),22+(rr-1)*np.sin(a)])
  fib('Knotted bladder harness',ps,[1.65]*len(ps),'bladder',wood,7,1)
for j in range(3):
 q=np.array([211+j*11,134,-32-j*2]);hardplate([q,q+[13,0,0],q+[-8,38,-4],q+[-33,71,-6],q+[-21,31,2]],0,'body',paint,wood,2)
ps=spline([(278,128,0),(306,121,0),(337,111,0),(354,79,0),(371,48,-2),(400,38,-3),(424,57,-5),(439,84,-7),(447,91,-8)],4);uvec=[];rr=np.interp(range(len(ps)),[0,9,16,22,len(ps)-7,len(ps)-1],[19,19,12,14,12,22]);N=24
for i,c in enumerate(ps):
 ax=norm(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]);u=norm(np.cross(ax,[0,0,1]));v=norm(np.cross(ax,u));uvec.append((u,v))
for inside in [False,True]:
 vv=[]
 for c,(u,v),r in zip(ps,uvec,rr):
  for a in np.arange(N)*math.tau/N:vv.append(c+(r-(2 if inside else 0))*(u*np.cos(a)+v*np.sin(a)))
 ff=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(ps)-1) for j in range(N)];section_geom(vv,([f[::-1] for f in ff] if inside else ff),'spout',blackIron if inside else paint)
for i in [0,6,13,20,26,len(ps)-1]:ring('Cast leaded lip',ps[i],*uvec[i],rr[i],rr[i],1.8,'spout',edge)
fib('Gurgling droplet',[(439,101,-7),(436,119,-9),(436,133,-10),(436,140,-10)],[2.2,.6,3,.4],'bubble',water,12,4)
fib('Silk anchor',[(160,153,-28),(149,173,-29),(136,192,-29),(118,209,-33)],[1.3,.9,.6,.55],'anchor',chalk,6,6)
finish_meshes();tests=[(k,k,'body') for ks in L for k in ks]+[(k,k,'body') for k in ['spout','bubble','anchor','bladder']]
def inspect():
 b=rig.pose.bones['bubble'];tr=[]
 for z in [.023,0,.039,0]:
  b.location.y=z;delta=np.linalg.norm(coords()-rest,axis=1);assert max(delta[gs=='spout'])<1e-5;tr.append(round(float(max(delta[gs=='bubble'])),5))
 assert tr[0]>.02 and tr[2]>.035 and tr[-1]<1e-5
 return evidence(dict(twoPulsesBeforeSpoutTurn=tr,spoutTurn=test_isolated(['spout'],'anchor'),releaseSilk=test_isolated(['anchor'],'bladder'),eightSeparateLegs=test_isolated([ks[1] for ks in L],'body')))
