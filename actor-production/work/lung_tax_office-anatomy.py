bone('foundation',(300,316,40),(300,267,40))
bone('breathing.house',(299,305,42),(300,105,42),'foundation')
# Four flared walking feet are visible around the hall, with a fifth shadowed foot beyond the near pair.
feet=[[(79,277,89),(70,324,76),(69,367,61)],[(206,279,-52),(192,324,-67),(186,380,-77)],[(419,280,-45),(451,327,-60),(458,377,-67)],[(496,273,97),(524,320,93),(535,362,84)],[(340,265,163),(365,306,167),(379,355,178)]]
limbs=[makechain('pile.'+str(i),ps,'foundation') for i,ps in enumerate(feet)]
vents=[[(143,104,64),(143,74,64),(137,58,56),(118,52,47)],[(339,76,-61),(337,51,-60),(336,28,-62),(336,9,-62)],[(446,110,74),(450,84,71),(456,68,65),(475,62,52)]]
for i,p in enumerate(vents):bone('vent.'+str(i),p[0],p[-1],'breathing.house')
for i in range(3):bone('meter.'+str(i),(342,230-i*47,-105),(342,210-i*47,-105),'breathing.house')
# The walking house uses spatial coordinates. Each outer arcade is connected to the next at a real corner.
corners=np.array([(54,83),(344,-106),(533,85),(239,233)],float);topYs=[179,109,180,149];bottomYs=[274,301,277,253];ridges=np.array([(143,91,75),(337,53,-61),(452,99,77),(249,68,179)],float)
def balcony(face,u,t):
 j=(face+1)%4;q=corners[face]*(1-u)+corners[j]*u;yy=(1-t)*(topYs[face]*(1-u)+topYs[j]*u)+t*(bottomYs[face]*(1-u)+bottomYs[j]*u);return np.array((q[0],yy,q[1]))
for side in range(4):
 for level in range(2):
  for bay in range(6):
   u=(bay+.5)/6;cen=balcony(side,u,.12+level*.48);bone(f'coat.{side}.{level}.{bay}',cen,cen+np.array((0,24,1)),'breathing.house')
setup()
timber=mat('Soot lacquered gallery wood',(.045,.039,.033),.31,.67);soot=mat('Hollow workers coats',(.035,.033,.031),.09,.82);seam=mat('Soot on copper roof',(.050,.039,.034),.23,.76);burn=mat('Blue breath behind soot glass',(.015,.064,.12),.41,.3);bb=burn.node_tree.nodes.get('Principled BSDF');bb.inputs['Emission Color'].default_value=(.02,.15,.36,1);bb.inputs['Emission Strength'].default_value=1.35
# Thick canted roof tiles rise towards the four vents and the shared ridge, broken by seams and spikes.
for i in range(4):
 j=(i+1)%4;row0=[balcony(i,k/14,0) for k in range(15)];row1=[ridges[i]*(1-k/14)+ridges[j]*(k/14) for k in range(15)]
 segs=[]
 for k in range(15):
  low=row0[k];high=row1[k];mid=.52*low+.48*high;mid[1]+=7*np.sin(np.pi*k/14);segs.append([low,mid,high])
 for k in range(14):
  for m in range(2):
   aa,bb_,cc,dd=segs[k][m],segs[k+1][m],segs[k+1][m+1],segs[k][m+1];polybody('Hammered roofing',[aa,bb_,cc,dd],[(0,1,2,3)],'breathing.house',paint if i==0 else seam)
 for k in range(0,15,2):line('Standing roof seam',segs[k],1.7,'breathing.house',iron)
 for k in (0,7,14):
  a=row1[k];link('Vent parapet finial',a,a-np.array((0,14 if k!=7 else 9,0)),1.8,'breathing.house',brass,.3)
 line('Ridge flashing',row1,2,'breathing.house',brass);line('Eave drip',row0,3,'breathing.house',iron)
 # Each freestanding arcade is pierced. Roof and gallery plates provide the enclosure and the rear cabinet stays dark.
 for s in (0,.49,1):
  a=balcony(i,0,s);b=balcony(i,1,s);bandbeam('Gallery cornice',a,b,3.8,'breathing.house');line('Raised casing',[a+[0,3,0],b+[0,3,0]],1.1,'breathing.house',brass)
 for k in range(7):
  a=balcony(i,k/6,0);b=balcony(i,k/6,1);bandbeam('Arcade upright',a,b,3.3 if k%3==0 else 2.1,'breathing.house')
 for level in range(2):
  for bay in range(6):
   aa=balcony(i,bay/6,level*.5+.15);cc=balcony(i,(bay+1)/6,level*.5+.15);bb_=(aa+cc)*.5;bb_[1]-=8;line('Shallow arch',[aa,bb_,cc],1.5,'breathing.house',iron)
 for k in range(4):
  a=balcony(i,k/3,1);link('Counting hall bracket',a,a+np.array([0,12+(k%2)*8,0]),3,'breathing.house',iron,.7)
# Thousands of hanging coats have hollow hems, individual sleeves, modeled shoulders and variable angles. Batch each rack.
rng=np.random.default_rng(14);coatCount=0
for side in range(4):
 e=corners[(side+1)%4]-corners[side];el=e/np.linalg.norm(e);front=np.array([-el[1],el[0]]);midpoint=(corners[side]+corners[(side+1)%4])*.5
 if np.dot(front,np.array([291,68])-midpoint)<0:front=-front
 for level in range(2):
  for bay in range(6):
   points=[];faces=[];bind=f'coat.{side}.{level}.{bay}'
   for depth in range(8):
    for pos in range(6):
     coatCount+=1;u=(bay+.10+.80*(pos+.40+rng.uniform(-.18,.18))/6)/6;origin=balcony(side,u,.03+level*.49);origin[[0,2]]+=front*(2+depth*4.1);origin[1]+=3+rng.uniform(-1,2);size=rng.uniform(.77,1.17);ang=rng.uniform(-.58,.58);axis=el*np.cos(ang)+front*np.sin(ang);outward=-el*np.sin(ang)+front*np.cos(ang)
     def loc(h,y,z):
      po=axis*h+outward*z;return origin+np.array([po[0],y*(1.63 if depth<2 else 1.26),po[1]])*size
     rings=[(0,1,.7),(3.3,3,1.65),(7,2.4,1.35),(13,2.5,1.55),(20,3.35,1.75)]
     base=len(points)
     for y,rx,rz in rings:
      for jj in range(8):
       t=math.tau*jj/8;points.append(loc(rx*np.cos(t)+.035*y,y+.7*np.cos(3*t)*y/20,rz*np.sin(t)))
     for kk in range(4):
      for jj in range(8):faces.append(tuple(base+q for q in (kk*8+jj,kk*8+(jj+1)%8,(kk+1)*8+(jj+1)%8,(kk+1)*8+jj)))
     for sg in (-1,1):
      base=len(points)
      for y,h,rad in [(3.4,2,1.35),(8,3.8,1.4),(14,4.9,1.05)]:
       for jj in range(4):
        t=math.tau*jj/4;points.append(loc(sg*h+rad*np.cos(t),y,.45+rad*np.sin(t)))
      for kk in range(2):
       for jj in range(4):faces.append(tuple(base+q for q in (kk*4+jj,kk*4+(jj+1)%4,(kk+1)*4+(jj+1)%4,(kk+1)*4+jj)))
   o=polybody('Rack of open coats',points,faces,bind,soot if side>1 else paint)
# Faceted central roof closes the attic at reverse and combat angles, with a dark undercroft behind the rack silhouettes.
peak=np.array([292,49,63])
for i in range(4):
 j=(i+1)%4;a=ridges[i];b=ridges[j]
 polybody('Lead attic roof',[a,b,peak],[(0,1,2)],'breathing.house',seam)
 for t in (.16,.33,.5,.67,.83):line('Attic standing seam',[a*(1-t)+b*t,peak*.97+(a*(1-t)+b*t)*.03],1.0,'breathing.house',iron)
 q=[balcony(i,u,h) for u,h in ((0,0),(1,0),(1,1),(0,1))]
 for vtx in q:vtx[[0,2]]=vtx[[0,2]]*.65+np.array((289,65))*.35
 polybody('Soot inner wall',q,[(0,1,2,3)],'breathing.house',timber)
# Hollow trumpet vents: concentric front and back rings, with a true bore that leads around each elbow.
for i,ps in enumerate(vents):
 bind='vent.'+str(i);rr=[7,6,9,14] if i!=1 else [15,13,17,24];path=spline(ps,8);radius=np.interp(np.arange(len(path)),np.linspace(0,len(path)-1,4),rr);vs=[];fs=[];N=22
 for inner in (False,True):
  for j,p in enumerate(path):
   axis=path[min(j+1,len(path)-1)]-path[max(0,j-1)];axis/=np.linalg.norm(axis);u=np.cross(axis,[0,0,1]);u/=np.linalg.norm(u);v=np.cross(axis,u)
   for k in range(N):
    t=math.tau*k/N;vs.append(p+(np.cos(t)*u+np.sin(t)*v)*(radius[j]-(2 if inner else 0)))
 length=len(path);offset=length*N
 for j in range(length-1):
  for k in range(N):
   inx=[j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k];fs.extend([inx,[q+offset for q in reversed(inx)]])
 for j in (0,length-1):
  for k in range(N):
   a=j*N+k;b=j*N+(k+1)%N;fs.append((a,b,b+offset,a+offset))
 o=polybody('Flared open vent',vs,fs,bind);o.data.materials.append(deep)
 for f in o.data.polygons:
  if f.index<2*(length-1)*N and f.index%2:f.material_index=1
 for j in (3,11,length-2):line('Raised copper seam',vs[j*N:(j+1)*N]+[vs[j*N]],1.2,bind,brass)
# Turret projection carries three separately moving blue breath counters inside soot-black mullions.
for i in range(3):
 yy=227-46*i
 for k in range(11):
  theta=np.pi*(k/10);x=342+24*np.cos(theta);dd=-106-15*np.sin(theta)
  link('Soot glass bar',(x,yy+3,dd),(x,yy-22,dd),1.35,'breathing.house',brass)
  if k%2 and 1<k<10:
   o=polybody('Breath meter glass',[(x-3,yy,dd-1.4),(x+3,yy,dd-1.4),(x+3,yy-10,dd-1.4),(x,yy-20,dd-1.4),(x-3,yy-10,dd-1.4)],[(0,1,2,3,4)],f'meter.{i}',burn)
 for h in (yy+4,yy-23):
  line('Curved sill',[(342+25*np.cos(t),h,-106-16*np.sin(t)) for t in np.linspace(0,np.pi,20)],2.2,'breathing.house',brass)
# Articulated riveted copper piles and a broad weathered shoe carry the house.
for i,ps in enumerate(feet):
 for j,(a,b) in enumerate(zip(ps,ps[1:])):
  a=np.array(a);b=np.array(b);bind=limbs[i][j];rr=[11,16,20] if j==0 else [19,29,43];p1=a*.54+b*.46
  tube('Flared iron piling',[a,p1,b],rr,paint,bind,20,.82,True)
  for f,rad in zip((.08,.54,.95),rr):
   p=a+f*(b-a);link('Pier band',p,p+.046*(b-a),rad*1.02,bind,iron,steps=20)
  for k in range(6):
   t=math.tau*k/6;off=np.array((np.cos(t),0,np.sin(t)*.76));line('Piling vertical strap',[a+off*rr[0],p1+off*rr[1],b+off*rr[2]],1.8,bind,brass)
for i in range(4):bandbeam('Foundation girders',balcony(i,0,1)+[0,3,0],balcony(i,1,1)+[0,3,0],4,'foundation')
tests=[('breathing.house','breathing.house','foundation')]+[(n,n,'breathing.house') for group in limbs for n in group]+[(f'vent.{i}',f'vent.{i}','foundation') for i in range(3)]+[(f'meter.{i}',f'meter.{i}','foundation') for i in range(3)]+[(f'coat.{i}.0.2',f'coat.{i}.0.2','foundation') for i in range(4)]
def inspect():
 b=rig.pose.bones['breathing.house'];b.scale.y=.82;b.scale.x=1.12;pos=coords();sel=gs=='breathing.house';ratio=float(np.ptp(pos[sel,2])/np.ptp(rest[sel,2]));drift=float(np.max(np.linalg.norm(pos[gs==limbs[0][-1]]-rest[gs==limbs[0][-1]],axis=1)));assert .80<ratio<.84 and drift<1e-5
 return evidence(dict(hollowCoats=coatCount,racks=48,majorVents=3,meterStages=3,walkingPiles=5,hallCompressedHeightRatio=ratio,footDrift=drift))


