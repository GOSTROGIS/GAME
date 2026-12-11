# Two differently aligned, solid oak planks with ragged end grain, exposed drip tips.
for i,(start,end,width,dep) in enumerate([((63,142,4),(565,207,4),14,5),((42,157,-7),(392,217,-8),10,4)]):
 n='pew.'+str(i);a=np.array(start);b=np.array(end);vs=[];fs=[]
 for j in range(29):
  t=j/28;c=a*(1-t)+b*t;f=np.sin(13*t+i)*.65
  for dy,dz in [(0,-width),(dep,-width),(dep,width),(0,width)]:vs.append(pt(c[0],c[1]+dy+f+(1.8 if dz<0 else -1.8),c[2]+dz))
 for j in range(28):
  for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 fs+=[(3,2,1,0),(112,113,114,115)];o=obj('Transfixed pew board',vs,fs,paint);uv(o);skin(o,[[(n,1)]]*len(vs));o.data.materials.append(wood)
 for f in o.data.polygons:
  f.use_smooth=False
  if f.index%4==1 or f.index>=112:f.material_index=1
 for k in range(6):
  t=.96+.007*k;p=a*(1-t)+b*t;v=p+[0,6,0];limb('Exposed wet splinter',[p,v,v+[0,4+3*(k%3),.4]],[.72,.51,.16],n,wood)
 tests.append((n,n,'body'))
# Parallel ripple bands remain isolated through space, each following its own control.
for i in range(2):
 n='ripple.'+str(i)
 for k in range(5):
  path=[]
  for t in np.linspace(0,1,22):
   x=42+(513-3*k)*t;y=(86+18*t-6*np.sin(t*4.8) if i==0 else 308+32*np.sin(t*2.65)+12*t)+1.5*(k-2)+1.8*np.sin(t*35+k*1.4);d=5+(k-2)*2+2*np.sin(t*19+k);path.append((x,y,d))
  ribbon('Parallel aisle ripple',path,[.08,.72,.51,.08],n,cold if k in [0,3] else darkwater,.15)
 tests.append((n,n,'body'))
mechanics={'transfixedPews':2,'parallelRippleBands':2,'veilTrains':len(veils)}
