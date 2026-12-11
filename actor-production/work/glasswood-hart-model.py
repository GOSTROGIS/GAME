bone('spine',(390,209,17),(283,176,6));bone('chest',(283,176,6),(221,198,0),'spine');bone('neck',(225,194,0),(172,198,-3),'chest');bone('head',(169,183,-3),(174,240,-11),'neck');bone('haunch',(370,203,17),(431,249,22),'spine')
legs=[
 [(245,260,29),(252,291,41),(211,323,43),(152,385,37),(127,418,35)],
 [(218,246,-7),(260,274,-18),(299,320,-31),(272,377,-37),(302,405,-41)],
 [(363,265,29),(347,294,41),(395,320,39),(356,374,46),(334,408,45)],
 [(400,237,-6),(423,281,-10),(437,321,-16),(482,314,-22),(464,390,-24)],
 [(429,246,9),(472,272,2),(533,273,-6),(539,306,-3),(558,366,-2)]]
for i,p in enumerate(legs,1):
 bset('stilt.'+str(i),p,'chest' if i<3 else 'haunch',['upper','angle','shaft','pastern']);b=p[-1];tail=[(122,423,35),(313,418,-43),(327,416,46),(446,424,-25),(564,415,-8)][i-1]
 bone('hoof.'+str(i),b,tail,'stilt.'+str(i)+'.pastern')
bone('antler.left',(161,192,13),(136,112,15),'head');bone('antler.left.fan',(149,115,20),(175,26,32),'antler.left')
bone('antler.right',(174,193,-5),(214,107,-8),'head');bone('antler.right.fan',(217,105,-9),(300,63,9),'antler.right')
lines=[[(267,106,14),(304,85,15),(337,74,11),(373,77,10),(405,80,8),(433,81,11)],[(269,122,-2),(299,112,-3),(326,111,-6),(356,117,-9),(391,123,-9),(423,129,-7)],[(267,137,-9),(294,141,-9),(322,144,-12),(348,151,-15),(366,160,-17),(389,174,-16)]]
for i,p in enumerate(lines,1):bone('prism.'+str(i),p[0],p[-1],'antler.right.fan')
setup();getform('ribcage',['spine','chest']);getform('skull',['head']);getform('croup',['spine','haunch'])
for name in ['antler.left','antler.right']:getform(name,[name,name+'.fan'],scale=.33)
for i,p in enumerate(legs,1):
 for j,n in enumerate(['upper','angle','shaft','pastern']):
  if j>=len(p)-1:break
  a=np.array(p[j],dtype=float);b=np.array(p[j+1],dtype=float);bind='stilt.'+str(i)+'.'+n;r1=[8.7,5.6,4.2,3.0][j];r2=[6.2,4.6,3.5,2.7][j];paintsegment('Folded stilt joint',a,b,r1,r2,bind,3.1)
  joint('Obsidian stilt knuckle',a,r1*.90,bind)
  # Layer chipped armor in the line of each joint rather than filling the dark space between stilts.
  direction=(b-a)/np.linalg.norm(b-a);normal=np.cross(direction,[0,0,1]);normal/=max(.01,np.linalg.norm(normal))
  for f in [.18,.44,.74]:
   c=a*(1-f)+b*f;point=c+normal*(r1*.83);tip=point-direction*(7-1.2*j)+normal*(3.3-.5*j)+[0,0,-1]
   rod('Stilt thorn scale',[point,point*.45+tip*.55,tip],[2.8-j*.30,1.65,.08],paint,bind,7,1,True)
 foot=np.array(p[-1]);tip=np.array([(122,423,35),(313,418,-43),(327,416,46),(446,424,-25),(564,415,-8)][i-1]);span=tip-foot;sg=-1 if i%2 else 1
 for k in [-1,1]:
  off=np.array((k*2.6,0,k*1.67));curve=[foot+off,foot+.34*span+off+[sg*1.4,0,0],foot+.76*span+off*1.47,tip+off*1.7]
  rod('Split glass hoof',curve,[2.8,2.4,1.6,.16],paint,'hoof.'+str(i),10,.90,True)
 tests.extend([('stilt.'+str(i)+'.upper','hoof.'+str(i),'antler.right'),('stilt.'+str(i)+'.shaft','hoof.'+str(i),'head')])
# Each rib curves around the empty torso and supports a discrete amber chamber under the front lip.
for k,(xs,ys,wid,h) in enumerate([(250,181,24,78),(282,187,30,86),(315,197,30,79),(348,203,28,71)]):
 bind='chest' if k<2 else 'spine';pp=[(xs,ys,4),(xs+10,ys+17,-7),(xs+9,ys+37,-15),(xs+5,ys+h*.76,-14),(xs-6,ys+h,-3),(xs-13,ys+h+1,8)]
 rod('Crescent ironwood rib',pp,[3.5,4.5,4.2,3.6,2.7,1.2],paint,bind,11,1,True)
 rear=[(x+1,y,z+36) for x,y,z in pp];rod('Far rib arch',rear,[2.8,3.3,3.0,2.8,2.0,.9],bronze,bind,10)
 if k:
  q=[(xs+wid*.57,ys+4,14),(xs+wid*.71,ys+13,6),(xs+wid*.72,ys+29,1),(xs+wid*.55,ys+45,3),(xs+wid*.27,ys+54,10)]
  rod('Suspended amber vessel',q,[1.1,3.9,5.2,3.9,.72],sap,bind,14,.83)
for i in range(15):
 t=i/14;x=204+255*t;y=152+103*t;z=7+5*np.sin(t*10)
 if i<3:y-=4*math.sin(t*math.pi)
 base=(x,y,z);end=(x+11+10*t,y-6-(i%3)*4,z+3*np.sin(i));rod('Chipped back vane',[base,(x+7,y-3,z-1),end],[2.7,2.1,.1],obsidian,'chest' if i<5 else 'spine' if i<11 else 'haunch',8)
for i,p in enumerate(lines,1):
 bind='prism.'+str(i);arr=spline(p);ts=np.linspace(0,1,len(arr));tube('Separated amber refraction line',arr,.36+.38*np.sin(ts*math.pi)**.7,sap,bind,8)
 c=np.array(p[-2]);b=np.array(p[-1]);vector=(b-c)/np.linalg.norm(b-c);base=c-vector*2
 rod('Thorn of divided light',[base,c+vector*5,c+vector*11,b],[.45,2.50,2.10,.1],sap,bind,9,.72)
 tests.append((bind,bind,'antler.left'))
tests.extend([('antler.left','antler.left.fan','antler.right'),('antler.right','prism.3','antler.left'),('head','antler.left.fan','hoof.4'),('neck','head','hoof.1')])
def checks():
 rib=[first(*q) for q in [(252,208),(275,226),(313,220),(348,231),(278,204),(305,241)]];assert rib.count(None)>=2,rib
 gap=[first(x,y) for x,y in [(368,95),(370,140),(395,102),(396,148)]];assert gap.count(None)>=3,gap
 return {'stiltChains':len(legs),'dividedLightLines':len(lines),'openChestRays':rib.count(None),'darkPrismGapRays':gap.count(None)}

# Flexible cervical trusses link the skull to the shoulders around the open space under the antlers.
for k in range(3):
 xyz=[(179+k*2.0,230-k*4,-3+k*7),(193,240-k*5,0+k*6),(209,242-k*3,2+k*6),(223,245-k*5,6+k*5),(237,254-k*5,10+k*5)]
 pp=spline(xyz);ts=np.linspace(0,1,len(pp));ww=[]
 for t in ts:
  h=max(0,1-t*2);c=max(0,2*t-1);ww.append([('head',h),('neck',1-h-c),('chest',c)])
 tube('Articulated cervical truss',pp,2.8+1.15*np.sin(ts*math.pi),bronze if k==1 else paint,ww,10,1,k!=1)
for i,p in enumerate(legs,1):
 for j in [1,2,3]:
  n='stilt.'+str(i)+'.'+['upper','angle','shaft','pastern'][j];v=np.array(p[j]);s=(-1 if j%2 else 1);r=(6.0 if j==1 else 4.7 if j==2 else 3.6)
  # Overlapping glass caps have individual rear faces and pointed edges.
  vv=[pt(*(v+[-r*.75,-r*.4,-1])),pt(*(v+[r*.8,-r*.65,0])),pt(*(v+[r*.73,r*.89,1])),pt(*(v+[-r*.72,r*.9,1])),pt(*(v+[.5,-r*.02,-r*.82])),pt(*(v+[-1,r*.15,r*.52]))]
  ff=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)];o=obj('Chipped stilt knuckle',vv,ff,violet);o.data.materials.append(bronze)
  for f in o.data.polygons:f.use_smooth=False;f.material_index=1 if f.index in [2,6,7] else 0
  skin(o,[[(n,1)]]*len(vv))
