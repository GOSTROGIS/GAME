bone('axis',(321,214,25),(322,179,25))
for i in range(7):
 bone('girdle.'+str(i),(322,211,4+8.5*i),(322,179,4+8.5*i),'axis');rig.data.edit_bones['girdle.'+str(i)].align_roll(Vector((1,0,0)))
tail=np.array([(336,200,59),(337,223,60),(338,242,50),(347,259,35),(359,280,17),(369,303,0),(371,327,-11),(370,349,-20),(365,375,-27),(361,400,-35)])
tails=makechain('tail',tail,'axis');setup()
pbr.inputs['Metallic'].default_value=.16;pbr.inputs['Roughness'].default_value=.60
aged=mat('Weathered pelvic ivory',(.32,.253,.159),.21,.61);lig=mat('Tight olive ligaments',(.071,.077,.044),.16,.77)
for j,(rx,ry) in enumerate([(178,189),(148,151),(123,128),(100,108),(81,86),(66,68),(49,49)]):
 key='girdle.'+str(j);objj=getform('pelvis.'+str(j),[key],scale=.31)
 # Preserve porosity on portions oriented away from the plate and on otherwise black hidden shell surfaces.
 buf=np.empty(len(native.pixels),dtype=np.float32);native.pixels.foreach_get(buf);buf=buf.reshape(native.size[1],native.size[0],4);layer=objj.data.uv_layers.active
 for f in objj.data.polygons:
  c=f.center;sx=(W*.5+c.x*220)/W;sy=1-(H*.96-c.z*220)/H
  if buf[min(max(0,int(sy*native.size[1])),native.size[1]-1),min(max(0,int(sx*native.size[0])),native.size[0]-1),:3].max()>.06:continue
  for lp in f.loop_indices:
   v=objj.data.vertices[objj.data.loops[lp].vertex_index].co;x=W*.5+v.x*220;y=H*.96-v.z*220
   xx=277+9*np.sin(x*.079+j*.4)+5*np.sin(y*.16);yy=46+11*np.cos(y*.103+j*.37)+3.35*np.sin(x*.075);layer.data[lp].uv=(xx/W,1-yy/H)
 # Each socket has a molded bevel. Rings deeper in the tunnel remain independently bindable.
 for sign,cx in [(-1,176),(1,464)]:
  cy=216 if sign==-1 else 214;z=4+j*8.5+4*np.sin((cx-322)/rx*2.7+.27*j)+2.3+.023*(cx-322)
  ovalring('Socket lip on pelvic layer',(cx,cy,z-2.2),17.75,23.8,1.0,.80 if j<2 else .46,key,aged)
 for k in range(4):
  ang=[-.33,-2.82,.37,2.76][k];c=np.array([322+(rx-4)*np.cos(ang),211+(ry-5)*np.sin(ang),4+j*8.5]);v=np.array([-np.sin(ang),np.cos(ang),0.0]);s=c-v*4;q=c+v*4
  reg('Small ligament binding',[s,s*.64+q*.36+[0,0,-1.8],q],[.66,1,.56],key,lig)
 # Flared iliac ala on both sides of the sacrum: a scooped plate and an inferior foramen.
 for sign in [-1,1]:
  for vertical in [-1,1]:
   xx=322+sign*.38*rx;yy=211+vertical*.80*ry
   XX=rx*.243;YY=ry*(.21 if vertical==-1 else .16)
   ang=sign*vertical*.40
   origin=np.array([xx,yy]);matrix=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])
   depth=4+j*8.5+4*np.sin((xx-322)/rx*2.7+.27*j)+2.3*np.cos((yy-211)/ry*2.2)+.023*(xx-322)
   pts=[];fs=[];N=48
   for t,back in [(0,0),(.18,0),(.55,0),(.84,0),(1,0),(1,1),(.7,1),(.3,1),(0,1)]:
    for v in np.arange(N)*math.tau/N:
     rim=np.array([XX*np.cos(v)*(1+.14*np.sin(v)),YY*np.sin(v)])
     hole=np.array([sign*-.08*XX+XX*.28*np.cos(v),-vertical*.43*YY+YY*.29*np.sin(v)])
     xy=origin+matrix@(hole*(1-t)+rim*t)
     z=depth-6.2+np.sin(np.pi*t)*3.4+(3.3 if back else 0)+.095*(xy[1]-yy)
     pts.append((xy[0],xy[1],z))
   for l in range(9):
    for k in range(N):fs.append((l*N+k,l*N+(k+1)%N,((l+1)%9)*N+(k+1)%N,((l+1)%9)*N+k))
   o=polybody('Scooped iliac wing with foramen',pts,fs,key)
   lay=o.data.uv_layers.active
   for lp in o.data.loops:
    point=pts[lp.vertex_index];xl=(point[0]-xx)/max(XX,1);yl=(point[1]-yy)/max(YY,1);lay.data[lp.index].uv=((278+17*xl+3*yl)/W,1-(47+18*yl+3*xl)/H)
 for vertical in [-1,1]:
  zz=4+j*8.5
  pts=[(322+rx*t,211+vertical*ry*(.886+.042*(1-(t/.36)**2)),zz-1.3+3*np.sin(t*6)) for t in np.linspace(-.36,.36,15)]
  tube('Pubic and sacral bridge',pts,[1.3+1.6*(1-j/9)+.9*np.cos(t*4)**2 for t in np.linspace(-.36,.36,15)],aged,key,9)
 tests.append((key,key,'tail.6'))
for j,(a,q,n) in enumerate(zip(tail,tail[1:],tails)):
 v=q-a;count=3
 for k in range(count):
  p=a+v*(k/count);e=a+v*((k+1)/count);r=1.35+2.35*np.sin(np.pi*(j+.68)/len(tails))
  if j==len(tails)-1:r*=1-.7*k/count
  reg('Segmented needle counterweight',[p,p*.75+e*.25,p*.25+e*.75,e],[r*.55,r*.91,r*.68,r*.42 if j!=8 else r*.19],n)
  reg('Tail knuckle',[p+[0,-.6,-.2],p,p+[0,.5,.2]],[r*.48,r*.86,r*.58],n,aged)
 tests.append((n,n,'girdle.3'))
def inspect():
 stats={}
 for side,x,y in [('left',176,216),('right',464,214)]:
  rays=[first(x+i,y+j) for i in (-8,0,8) for j in (-11,0,11)]
  assert all(v is None for v in rays),(side,rays);stats[side]=len(rays)
 return {'separatePelvicHoops':7,'alignedSocketClearRays':stats,'segmentedCounterbalanceTail':len(tails)}

