seam=mat('Dark linen stitching',(.100,.079,.053),.15,.73);lining=mapped('Stained coat lining',.88)
def linenpanel(name,sections,n,keyfun,cut,phase=.0):
 # Sew a complete rear and individually bounded fronts. The local loft is hollow at its open ends.
 rows=[]
 for y,cx,rx,rz,cy,drop in sections:
  row=[]
  for i in range(n+1):
   a=math.tau*i/n;f=1+(.038+.09*drop)*np.cos(a*13+drop*2+phase)+.046*np.sin(a*9-.7*drop)
   x=cx+rx*np.sin(a)*f;d=cy-rz*np.cos(a)*f;yy=y+(.5+3.6*drop)*np.sin(3*a+.7)+drop**3*(3*np.sin(7*a)+4.7*np.cos(13*a));row.append(np.array([x,yy,d]))
  rows.append(row)
 for j in range(len(rows)-1):
  for i in range(n):
   a=math.tau*(i+.5)/n;vs=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]];q=np.mean(vs,axis=0)
   if cut(q,a,j):continue
   back=np.cos(a)<-.25;g=[keyfun(*v,a) for v in vs]
   add(vs,[(0,1,2,3)],g,cloth)
   if back:
    # A continuous grain direction on the rear prevents identical tiles appearing between cloth folds.
    rearuv=[]
    for x,y,z in vs:
     if actor=='wax_nurse':
      u=199+(x-212)*.24;v=319+(y-98)*.32
     else:
      u=244+(x-211)*.09;v=314+(y-76)*.34
     rearuv.append((u/W,1-v/H))
    buffers[cloth][3][-4:]=rearuv
def sewn_strip(p,q,ws,key,matl=cloth,jag=.0,patch=None):
 p=np.array(p);q=np.array(q);axis=q-p;perp=np.array([axis[1],-axis[0],0.]);perp/=max(np.linalg.norm(perp),.1);points=[];fs=[]
 for j,t in enumerate(np.linspace(0,1,25)):
  c=p*(1-t)+q*t+[1.6*np.sin(t*7+jag),0,2.2*np.sin(t*6+jag)];r=np.interp(t,np.linspace(0,1,len(ws)),ws)
  for k,s in enumerate([-1,-.48,0,.52,1]):
   points.append(c+s*r*perp+[0,.25*np.cos(j*2+k)*jag,r*.16*np.cos(s*5+t*4)])
   if j and k:
    n=j*5+k;fs.append((n-6,n-5,n,n-1))
 add(points,fs,key,matl,patch)
def loftsleeve(name,path,rads,keys,source):
 # Path runs from the shoulder to the lip of the hanging sleeve. Cap only the deep end of the lining.
 p=spline(path,7);rads=np.interp(np.linspace(0,len(rads)-1,len(p)),np.arange(len(rads)),rads);N=36;rings=[];ns=[]
 for i,c in enumerate(p):
  u=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]);u/=np.linalg.norm(u)
  # Keep axis-projected local X stable, with taller, narrower elliptical cuffs at the end.
  right=np.array([1.,0,0])-u*u[0];right/=np.linalg.norm(right);down=np.cross(u,right);t=i/(len(p)-1);rad=rads[i]
  ring=[c+rad*(1+.037*np.sin(7*a+i*.3)+.024*np.cos(3*a-i*.52))*(right*np.cos(a)*(.92-.16*t)+down*np.sin(a)*(1+.19*t)) for a in np.arange(N)*math.tau/N]
  rings.append(ring);ns.append(keys[0 if t<.33 else 1 if t<.77 else 2])
 for i in range(len(rings)-1):
  for k in range(N):add([rings[i][k],rings[i][(k+1)%N],rings[i+1][(k+1)%N],rings[i+1][k]],[(0,1,2,3)],[ns[i],ns[i],ns[i+1],ns[i+1]],cloth)
 lip=rings[-1];c=p[-1];u=(p[-1]-p[-2]);u/=np.linalg.norm(u)
 inner=[c+(q-c)*.82-u*.7 for q in lip];rear=[c+(q-c)*.74-u*19 for q in lip]
 for k,q in enumerate(lip):
  z=(k+1)%N;quad([q,lip[z],inner[z],inner[k]],keys[2],cloth,source);quad([inner[k],inner[z],rear[z],rear[k]],keys[2],lining,source)
 add(rear,[tuple(range(N))],keys[2],pitch)
def collar(rings,key,patch):
 N=56;rows=[]
 for cx,cy,rx,ry,d,slant in rings:
  rows.append([np.array([cx+rx*np.cos(a),cy+ry*np.sin(a),d+slant*np.sin(a)+2*np.cos(3*a)]) for a in np.arange(N)*math.tau/N])
 for j in range(len(rows)-1):
  for i in range(N):
   k=(i+1)%N;quad([rows[j][i],rows[j][k],rows[j+1][k],rows[j+1][i]],key,cloth)
 last=rows[-1];cx,cy,rx,ry,d,slant=rings[-1];inner=[np.array([cx+(q[0]-cx)*.89,cy+(q[1]-cy)*.89,q[2]+2]) for q in last];far=[q+[0,0,24] for q in inner]
 for k in range(N):
  i=(k+1)%N;quad([last[k],last[i],inner[i],inner[k]],key,cloth,patch);quad([inner[k],inner[i],far[i],far[k]],key,lining,patch)
 add(far,[tuple(range(N))],key,pitch)

