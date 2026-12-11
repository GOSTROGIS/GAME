p=spline(trunk,8);rad=np.interp(np.linspace(0,9,len(p)),np.arange(10),[18,22,23,23,21,18,15,13,10,1.5]);vs=[];fs=[];ws=[];N=32
def blend(t):
 t=min(max(t,0),len(swim)-1);a=int(t);return [(swim[a],1-(t-a)),(swim[min(len(swim)-1,a+1)],t-a)]
frames=[]
for i,(c,r) in enumerate(zip(p,rad)):
 v=p[min(len(p)-1,i+1)]-p[max(0,i-1)];v=v/np.linalg.norm(v);n=np.cross([0,0,1],v);n=n/np.linalg.norm(n);back=np.cross(v,n);frames.append((n,back))
 for k in range(N):
  a=math.tau*k/N;vs.append(pt(*(c+r*(n*np.cos(a)+back*.83*np.sin(a)))));ws.append(blend(i/8-.5))
 if i:
  for k in range(N):fs.append(((i-1)*N+k,(i-1)*N+(k+1)%N,i*N+(k+1)%N,i*N+k))
fs.extend([tuple(reversed(range(N))),tuple(range((len(p)-1)*N,len(p)*N))]);o=obj('Translucent scaled flank',vs,fs,paint);uv(o);skin(o,ws)
for j in range(3):
 for i in range(7+j*3,64,2):
  idx=i+int(j==2);n,back=frames[idx];a=-1.4+(j-1)*.45+.08*np.sin(i*.66);normal=n*np.cos(a)+back*.83*np.sin(a);c=p[idx]+rad[idx]*normal;key=swim[min(len(swim)-1,int(idx/8))];r=(1.35+.45*np.cos(idx*1.2+j))*(1-.004*idx)
  limb('Tiny flank tooth',[(c-.25*normal),(c+1.3*normal),(c+2.6*normal+n*.4)],[r,r*.82,r*.35],key,dent)
for j in [-1,1]:
 ns=swim[-3:];base=np.array(trunk[-3]);end=np.array(trunk[-1]);apex=end+[10,5*j,4]
 for k in range(4):
  pp=[base,base*.54+end*.46+[0,j*(7+3*k),2*k],end+[2+2*k,j*(9+6*k),3*k],apex+[27+k*4,j*(5+9*k),k]]
  ribbon('Frayed caudal fin',pp,[1,4.5,2.8,.1],ns)
for k in range(9):
 pp=[]
 for t in np.linspace(0,1,26):
  x=182+391*t;y=82+58*t+(.8+10*t)*np.sin(t*9+.46*k)+t*(k-4)*1.88;d=-15+t*(k-4)*2.1+3*t*np.sin(t*13+k*.5);pp.append((x,y,d))
 ribbon('Held-note pressure ribbon',pp,[.22,.6,1.02,.12],'note',cold if k%3==0 else darkwater,.45)
for j,n in enumerate(swim):tests.append((n,n,'body'))
tests.append(('note','note','body'))
mechanics={'swimmingSections':len(swim),'flankToothRows':3,'continuousPressureRibbon':1,'veilTrains':len(veils)}
