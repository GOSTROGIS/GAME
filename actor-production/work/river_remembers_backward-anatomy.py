path=np.array([(91,331,-4),(103,326,-2),(140,284,-4),(168,250,2),(207,223,9),(248,219,13),(286,231,16),(325,217,18),(349,196,11),(330,177,8),(357,156,2),(381,137,-3),(417,125,-7),(450,114,-8),(460,98,-4),(434,80,0),(408,68,3),(392,66,7),(410,51,11),(449,54,13),(475,57,15),(491,46,17),(519,39,18)],float)
bone('outlet',(69,344,-4),(85,324,-4))
sections=makechain('reach',path,'outlet')
faces=[(139,281,19,26,-.48,2),(329,179,21,23,.21,9),(380,141,18,22,.51,11),(452,109,12,16,.70,13),(434,80,16,17,-.33,15),(392,65,12,15,.45,17),(485,48,9,11,-.04,20)]
for j,(x,y,rx,ry,tilt,k) in enumerate(faces):
 z=path[k,2];bone('memory.'+str(j),(x,y+9,z-5),(x+4*np.sin(tilt),y-11,z-6),sections[k])
for j in range(9):
 a=math.tau*j/9;x=69+18*np.cos(a);y=344+15*np.sin(a);bone('iris.'+str(j),(x,y,-12),(x,y-6,-12),'outlet')
for i in range(9):rig.data.edit_bones['iris.'+str(i)].align_roll(Vector((1,0,0)))
foam_paths=[[(103,326,-2),(78,292,-1),(77,260,5),(87,229,9)],[(145,288,2),(180,309,14),(222,309,19),(257,291,17),(303,308,13)],[(197,228,10),(186,206,13),(183,183,20),(201,170,21)],[(236,217,9),(267,195,16),(298,199,18),(318,186,15)],[(333,182,8),(360,206,14),(404,206,22),(448,230,20),(490,203,18)],[(384,139,-3),(409,148,9),(473,158,14),(519,129,17)],[(382,143,-3),(346,112,8),(295,120,18),(268,130,19),(263,101,19)],[(434,77,3),(453,83,10),(501,94,14),(548,74,17),(549,56,16)],[(408,60,6),(375,65,14),(346,54,19),(337,30,25)],[(483,52,15),(504,40,20),(531,42,23),(554,28,27)]]
foamkeys=[]
for j,p in enumerate(foam_paths):
 near=np.argmin(np.linalg.norm(path[:-1,:2]-np.array(p[0])[:2],axis=1));foamkeys.append(makechain('foam.'+str(j),[p[0],p[len(p)//2],p[-1]],sections[near]))
setup()
getform('spray',sections+sum(foamkeys,[]),scale=.27)
# A single smooth connected surface spans the entire stream and follows local bends through all reaches.
curve=spline(path,8);rads=np.interp(np.linspace(0,22,len(curve)),np.arange(23),[5.8,10,18,14,12,6.3,7,10,13,17,12,15,8,12,8,14,8,10,6,5.5,6.5,5.5,1.3]);vs=[];fs=[];weights=[];N=34
for i,(q,r) in enumerate(zip(curve,rads)):
 v=curve[min(len(curve)-1,i+1)]-curve[max(i-1,0)];v=v/np.linalg.norm(v);n=np.cross([0,0,1],v);n/=np.linalg.norm(n);z=np.cross(v,n)
 u=np.clip(i/8-.44,0,len(sections)-1);k=int(u);blend=[(sections[k],1-u+k),(sections[min(k+1,len(sections)-1)],u-k)]
 for h in range(N):
  a=h*math.tau/N;rr=r*(1+.068*np.sin(a*3+i*.13));vs.append(q+rr*(n*np.cos(a)+z*.81*np.sin(a)));weights.append(blend)
 if i:
  for h in range(N):fs.append(((i-1)*N+h,(i-1)*N+(h+1)%N,i*N+(h+1)%N,i*N+h))
fs.extend([tuple(reversed(range(N))),tuple(range((len(curve)-1)*N,len(curve)*N))]);polybody('Continuous reversed river channel',vs,fs,weights)
for j,(x,y,rx,ry,angle,k) in enumerate(faces):
 key='memory.'+str(j);cz=path[k,2]-3;S=64;L=26;vs=[];fs=[]
 # Sculpt nose ridge, eye sockets, lips, chin and cheekbones in each front surface.
 for l in range(L+1):
  t=.008+(np.pi-.016)*l/L
  for h in range(S):
   a=h*math.tau/S;u=np.sin(t)*np.cos(a);v=-np.cos(t);d=np.sin(t)*np.sin(a)
   def g(u0,v0,wr,hr):return np.exp(-((u-u0)/wr)**2-((v-v0)/hr)**2)
   bump=1.9*(g(-.48,-.09,.30,.12)+g(.48,-.09,.30,.12))-2.1*(g(-.42,-.22,.31,.105)+g(.42,-.22,.31,.105))-4.8*g(0,.02,.17,.32)-4.7*g(0,.21,.225,.15)-2.0*g(0,.51,.35,.095)-1.6*g(0,.75,.39,.16)
   px=u*rx*(1-.19*max(v,0));py=v*ry;vs.append((x+px*np.cos(angle)-py*np.sin(angle),y+px*np.sin(angle)+py*np.cos(angle),cz+d*rx*.82+bump*(max(0,-d)**1.7)*rx/19))
 for l in range(L):
  for h in range(S):fs.append((l*S+h,l*S+(h+1)%S,(l+1)*S+(h+1)%S,(l+1)*S+h))
 fs.extend([tuple(reversed(range(S))),tuple(range(L*S,(L+1)*S))]);polybody('Face in continuous stream',vs,fs,key)
 tests.append((key,key,'outlet'))
for j,p in enumerate(foam_paths):
 pp=spline(p,8);keys=foamkeys[j]
 for strand in range(2):
  points=[];r=[];bind=[]
  for i,q in enumerate(pp):
   t=i/(len(pp)-1);a=t*math.tau*1.5+strand*math.pi;points.append(q+[1.8*np.cos(a),1.6*np.sin(a),2.0*np.sin(a+.7)]);r.append((1-t)*.74+.13);bind.append([(keys[0],1-t),(keys[1],t)])
  tube('Reversing upstream foam curl',points,r,black if strand else silver,bind,8)
 for k in range(7):
  t=.42+.085*k;q=pp[min(len(pp)-1,int(t*(len(pp)-1)))]+[.9*np.sin(k),2+.4*k,.5*np.cos(k)];sphere('Trailing upstream foam bead',q,(.7,.72,.63),keys[int(t>.58)],silver)
 tests.append((keys[0],keys[-1],'outlet'))
# Build one closed optical iris. The stream stops at its rim, allowing an actual outlet to open.
for f in [1.12,1.01,.91]:ovalring('Outlet iron housing',(69,344,-11),21.4*f,17.8*f,1.0,.92,'outlet',steel)
for j in range(9):
 a=j*math.tau/9;angle=math.tau/9;blade='iris.'+str(j)
 def ip(r,t,d):return (69+21.4*r*np.cos(t),344+17.8*r*np.sin(t),d+.6*r*np.cos(t))
 # Overlapping radial blades make a closed diaphragm. Each draws back on its own outer pivot.
 A=ip(0,a,-12.3);outer=[ip(.92,t,-11.8) for t in np.linspace(a-.09,a+angle+.10,8)];vs=[A]+outer;fs=[(0,k,k+1) for k in range(1,len(vs)-1)]
 polybody('Radial outlet iris blade',vs,fs,blade,steel if j%3 else black)
 pts=[ip(r,a-.06+.31*(1-r),-12.65) for r in np.linspace(.065,.91,14)];tube('Spiral iris blade edge',pts,[.26]*len(pts),silver,blade,6)
 tests.append((blade,blade,'memory.0'))
for n in sections[1::3]:tests.append((n,n,'outlet'))
def inspect():
 gap=[first(x,y) for x,y in [(203,274),(270,171),(349,101),(480,180),(103,205),(413,186)]]
 assert gap.count(None)>=4,gap
 assert first(69,344) is not None
 return {'sequentialSculptedFaces':len(faces),'singleContinuousBodySections':len(sections),'independentIrisBlades':9,'upstreamFoamCurls':len(foam_paths),'clearWaveGaps':gap.count(None)}


