bone('body',(243,255,4),(243,199,0));bone('front.arch',(225,257,-24),(239,50,-32),'body');bone('back.arch',(270,249,48),(323,31,68),'body');bone('latch.L',(146,225,-37),(224,257,-43),'front.arch');bone('latch.R',(299,223,-36),(230,257,-43),'front.arch');bone('clutch',(233,258,-8),(234,298,-9),'body')
keys=[(189,344,407,-18),(206,368,426,-16),(226,347,415,-28),(241,392,461,-36),(259,363,422,-23),(278,341,391,-11),(299,351,403,1)]
for i,(x,y,tip,z) in enumerate(keys):bone(f'key.{i}',(x+(235-x)*.15,273,z+4),(x,tip,z),'clutch')
legs=[[(137,250,-24),(115,288,-48),(87,373,-68),(70,473,-81),(50,641,-96)],[(165,239,1),(102,226,-12),(55,297,-19),(26,437,-40),(7,580,-56)],[(204,252,34),(185,283,40),(161,344,52),(151,423,55),(135,540,66)],[(309,250,-26),(350,213,-33),(369,310,-55),(350,443,-74),(312,631,-92)],[(319,228,16),(403,196,21),(448,260,35),(467,397,47),(489,550,60)],[(313,263,37),(352,283,51),(411,276,64),(445,409,70),(470,600,78)]]
L=[makechain(f'stilt.{i}',p,'body') for i,p in enumerate(legs)];setup()
green=mat('Flaking green gate paint',(.080,.143,.116),.25,.77);verd=mat('Crumbling verdigris',(.090,.181,.141),.36,.73);gold=mat('Tarnished key brass',(.24,.164,.068),.62,.61);dark=mat('Inner timber in shade',(.063,.043,.021),.05,.88);moss1=mat('Long hanging gate moss',(.112,.111,.043),.03,.91)
ball((235,249,3),(66,40,38),'body',paint)
# Curved armored shell over the organic clutch. A ribbed face and eyes sit under the entrance.
for j in range(13):
 a=-np.pi*.52+j*np.pi/12;c=np.array((233+57*np.sin(a),241-38*np.cos(a),-25-4*np.cos(a)));q=c+[1,10,0];fib('Rear armoring',[c+[0,-3,28],c+[0,-1,18],q], [3.0,3.4,1.8],'body',paint,8,4)
for s in (-1,1):
 q=np.array((233+s*13,231,-32));ball(q,(5.6,5,3.8),'body',brassPatina);ball(q+[0,0,-2.6],(2.6,2.8,2),'body',blackIron)
 fib('Curved lower mouthpart',[q+[s*4,14,1],q+[s*1,23,-4],q+[-s*9,27,-3]],[4.5,4,1.1],'body',paint,10,4)
# Paired gothic arches surround a truly open void. Their molded tracks, iron ribs and curved infill are volumetric.
arches=[('front.arch',[(132,279,-32),(141,231,-32),(156,174,-30),(175,121,-31),(201,85,-32),(221,61,-33),(239,49,-31),(258,66,-29),(281,96,-28),(298,140,-25),(307,194,-23),(308,245,-25),(310,282,-26)],11),('back.arch',[(186,276,46),(205,204,51),(234,140,56),(266,79,60),(297,37,67),(323,25,70),(345,64,69),(362,115,64),(375,177,53),(372,228,43),(359,269,36)],8)]
for k,path,rad in arches:
 pp=np.array(path,float);radii=[rad*(.88+.23*np.sin(i*.87)) for i in range(len(pp))];fib('Warped gate rib',pp,radii,k,paint,17,7,.75,.14)
 for side in (-1,1):
  ext=[]
  for j,q in enumerate(pp):
   direction=pp[min(j+1,len(pp)-1)]-pp[max(j-1,0)];n=norm((-direction[1],direction[0],0));ext.append(q+n*side*(rad*.76)+[0,0,-rad*.42])
  fib('Stepped molding',ext,[2.1]*(len(ext)),k,green if side<0 else brassPatina,8,6,.84,.07)
 for j in range(len(pp)-1):
  a,b=pp[j:j+2];ax=norm(b-a);n=norm((-ax[1],ax[0],0));c=a+.41*(b-a);pts=[a+n*rad*.63+[0,0,-rad*.47],a+.28*(b-a)+n*rad*1.03+[0,0,-rad*.59],b+n*rad*.54+[0,0,-rad*.44],b-n*rad*.42+[0,0,-rad*.44],a-n*rad*.34+[0,0,-rad*.43]];hardplate(pts,0,k,paint,ironPatina,2.3)
  ball(c+[0,0,-rad*.85],(1.9,2.1,1.4),k,brassPatina)
 for j in range(46 if k=='front.arch' else 25):
  t=rng.uniform(.08,len(pp)-1.1);i=int(t);q=pp[i]*(1-t+i)+pp[i+1]*(t-i);off=np.array((rng.uniform(-8,8),-3,rng.uniform(-7,8)));le=rng.uniform(6,24);fib('Hanging moss on iron', [q+off,q+off+[2,le*.35,0],q+off+[1,le*.8,1],q+off+[3,le,0]],[1.25,1.17,.5,.09],k,moss1,5,3)
# Fleur-de-lis at the keystone and open trefoil tracery in the front arch.
q=np.array((239,44,-40));fib('Fleur crown',[q+[0,12,0],q,q+[0,-20,1],q+[0,-36,1]],[3,4,4,.22],'front.arch',gold,10,5)
for s in (-1,1):
 fib('Fleur return',[q+[0,5,0],q+[s*7,-4,0],q+[s*12,-17,0],q+[s*9,-20,0],q+[s*4,-17,0],q+[s*2,-8,0]],[1.1,2.4,2,1.7,1.3,.6],'front.arch',gold,8,5)
 for i in range(3):
  x=230+s*(6+11*i);y=91+9*i;ring('Open trefoil tracery',(x,y,-38),(1,0,0),(0,1,0),6.5,6.4,1.15,'front.arch',gold,23)
# A hinged two-piece brace spans its gate and closes around a hooked central latch.
for side,k,p,q in [(-1,'latch.L',(140,223,-36),(220,258,-44)),(1,'latch.R',(305,221,-33),(229,260,-43))]:
 p,q=np.array(p),np.array(q);v=q-p;pp=[p,p+.32*v+[0,6,-2],q];fib('Upper lattice bar',pp,[2.8,2.5,2.7],k,paint,10,4);fib('Lower lattice bar',[p+[0,19,0],p+.54*v+[0,10,-1],q],[3,2.4,2.4],k,brassPatina,9,5)
 for j in range(4):
  c=p+(.16+j*.16)*v+[0,8,0];ring('Wrought brace perforation',c,(1,0,0),(0,1,0),3.3,4.1,1.2,k,ironPatina,14)
fib('Hook of the central latch',[(229,254,-45),(228,246,-46),(220,249,-48),(215,260,-49),(215,270,-47),(220,278,-46)],[2.4,3.4,4,3.6,2,.2],'latch.L',ironPatina,10,5)
for i,(p,bs) in enumerate(zip(legs,L)):
 rr=[10,10.7,8.5,4.5,.12] if i in (0,3) else [6.3,7.5,5.2,3,.15];tapered(p,bs,rr)
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);v=b-a;ax=norm(v);n=norm((-ax[1],ax[0],0));rad=rr[j]
  if j<3:
   po=[a+.09*v+n*rad*.34+[0,0,-rad*.6],a+.24*v+n*rad*.78+[0,0,-rad*.6],a+.70*v+n*rad*.42+[0,0,-rad*.5],a+.9*v-n*rad*.28+[0,0,-rad*.4],a+.18*v-n*rad*.51+[0,0,-rad*.59]];hardplate(po,0,bs[j],paint,green,1.45)
# Seven complete keys hang beneath the cutout on separate wires with individually patterned wards.
ball((232,265,2),(31,10,16),'clutch',dark)
for i,(x,y,end,z) in enumerate(keys):
 k=f'key.{i}';anchor=np.array((x+(235-x)*.15,273,z+4));q=np.array((x,y,z));fib('Key-clutch suspension',[anchor,anchor*.48+q*.52+[(i%3)-1,0,1],q+[0,-8,0]],[.82,.68,.56],k,gold,7,5)
 if i in (0,4):ring('Open bow',q,(1,0,0),(0,1,0),8.2,8.1,1.3,k,gold,25)
 elif i==6:
  pts=[q+[sx,sy,0] for sx,sy in [(-8,-6),(7,-6),(8,6),(-8,6),(-8,-6)]];fib('Squared key bow',pts,[1.4]*5,k,gold,8,2)
 else:
  for j in range(4 if i in (1,2) else 7):
   a=j*math.tau/(4 if i in (1,2) else 7);c=q+[4.9*np.cos(a),5.3*np.sin(a),0];ring('Pierced floral key bow',c,(1,0,0),(0,1,0),3.6,4.7,1.0,k,gold,15)
 for u0,u1,r1,r2 in [(y+7,y+12,2.3,2.5),(y+12,end,1.5,1.9),(end-2,end+1,2.8,2.1)]:cyl('Ward shaft',(x,u0,z),(x,u1,z),r1,r2,k,gold,12)
 for j in range(3):box((x+3+j%2,end-5-j*3,z),(3.2 if j!=1 else 1.9,1.1,1.5),k,gold)
# Longitudinal crown rails tie the two gates into a three-dimensional carapace.
# The high intersections and narrow lateral ribs preserve the open vault.
for side in (-1,1):
 frontx=239+side*63;backx=323+side*43
 for h,ww in ((196,5.3),(107,3.2)):
  if h<120:frontx=239+side*45;backx=323+side*29
  a=np.array((frontx,h,-24));b=np.array((backx,h-28,58));path=[a,a*.69+b*.31+[0,-9,0],a*.38+b*.62+[0,-13,0],b];fib('Moss covered vault rail',path,[ww,ww*.92,ww*.85,ww],'body',paint,13,6,.83)
  for j in range(8):
   f=(j+.4)/8;q=a*(1-f)+b*f+[0,-8*np.sin(f*np.pi),0];fib('Drooping moss on side rail',[q,q+[.7,4,-1],q+[1.6,14+j%3*3,0]],[1.2,.9,.13],'body',moss1,6,4)
  if h>120:
   a=a+[0,14,0];b=b+[0,13,0];fib('Curved side bracket',[a,(a+b)*.5+[0,4,0],b],[1.4,1.7,1.5],'body',green,8,5)
for j in range(15):
 t=j/14;ang=-1.43+t*2.86;c=np.array((234+53*np.sin(ang),243-31*np.cos(ang),5));end=c+[5,13,22];pp=[c+[-5,0,-13],c+[7,0,-13],end+[9,0,0],end+[3,0,6],end+[-5,0,0]];hardplate(pp,0,'body',paint,ironPatina,2.0)
finish_meshes();tests=[(n,n,'body') for bs in L for n in bs]+[(k,k,'body') for k in ['front.arch','back.arch','latch.L','latch.R','clutch']+[f'key.{i}' for i in range(len(keys))]]
def inspect():
 gap=[first(x,y) is None for x in (208,219,246,255) for y in (148,158,168,178)];n=sum(gap);assert n>=6,(gap,n)
 motion=test_isolated([f'key.{i}' for i in range(7)],'body');b=rig.pose.bones['key.3'];b.rotation_mode='XYZ';b.rotation_euler.x=.48;d=np.linalg.norm(coords()-rest,axis=1);isolation=max(float(max(d[gs==f'key.{i}'])) for i in (0,1,2,4,5,6));assert isolation<1e-5;b.rotation_euler.x=0
 return evidence(dict(clearArchRays=n,totalArchRays=len(gap),sevenKeyPendula=motion,adjacentKeyDrift=isolation,stiltKnees=test_isolated([bs[1] for bs in L],'body'),independentGateBraces=test_isolated(['latch.L','latch.R'],'body')))

