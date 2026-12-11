exec(compile((w/'cart-kit.py').read_text(encoding='utf-8-sig'),'Cart hardware','exec'))
# Track direction varies continuously around the procession. Long and short axes live in 3D; contours follow the actual painting.
cars=[(207,270,-68,91,27,.96,.18,-.29),(111,223,-33,58,27,.85,.38,-.52),(127,146,30,68,30,.82,-.32,.57),(249,125,75,78,27,.99,-.08,.10),(358,114,60,62,33,.71,-.27,.71),(444,165,13,74,27,.83,.35,-.56)]
def loc(i,l=0,h=0,z=0):
 x,y,d,L,R,ux,uy,uz=cars[i];return np.array([x+ux*l-uz*z,y+uy*l-h+.16*z,d+uz*l+ux*z])
bone('drawbar',(319,278,-55),(388,274,-53))
for i,car in enumerate(cars):
 base=f'cart.{i+1}';bone(base,loc(i,-car[3]*.48),loc(i,car[3]*.48),'drawbar' if i==0 else f'cart.{i}');bone(f'canopy.{i+1}',loc(i,0,6),loc(i,0,44),base);bone(f'line.{i+1}',loc(i,0,-4,-17),loc(i,0,-25,-17),base)
 for sg in (-1,1):bone(f'axle.{i+1}.{sg}',loc(i,0,-22,sg*car[4]),loc(i,0,-22,sg*(car[4]+12)),base)
bone('guide.lantern',(522,177,-12),(565,234,-10),'drawbar')
setup()
for i,car in enumerate(cars):
 x,y,d,L,R,*_=car;base=f'cart.{i+1}';hood=f'canopy.{i+1}';ll=L/2;floor=-1
 # Distinct bowed canvas covering, planked body and deeply recessed bench cases. Both ends stay open.
 nlong=20;narc=24;vs=[];fs=[]
 for j in range(nlong+1):
  l=-ll+L*j/nlong
  for k in range(narc+1):
   a=np.pi*k/narc;ripple=1.3*np.cos(4*np.pi*j/nlong)+.5*np.sin(3*a+j*.7);vs.append(loc(i,l,8+(R+9+ripple)*np.sin(a), (R+ripple)*np.cos(a)))
 for j in range(nlong):
  for k in range(narc):
   q=j*(narc+1)+k;fs.append((q,q+1,q+narc+2,q+narc+1))
 o=polybody('Open canvas roof '+str(i+1),vs,fs,hood);mod=o.modifiers.new('Canvas inside','SOLIDIFY');mod.thickness=.006;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 for l in (-ll,-ll*.5,ll*.35,ll):
  ps=[loc(i,l,8+(R+9)*np.sin(a),R*np.cos(a)) for a in np.linspace(0,np.pi,29)];line('Canvas welt',ps,1.65,hood,iron)
  for sg in (-1,1):line('Iron eave hook',[loc(i,l,8,sg*R),loc(i,l,-5,sg*(R+1))],1.2,base,brass)
 for sg in (-1,1):
  for hh in (-4,0,6):timber('Wagon wainscot',loc(i,-ll,hh,sg*(R-2)),loc(i,ll,hh,sg*(R-2)),2.5,base)
  for l in (-ll,ll,-ll*.6,ll*.6):timber('Recessed jamb',loc(i,l,-4,sg*(R-2)),loc(i,l,13,sg*(R-2)),2,base)
 for q in range(7):
  z=(q-3)*R/3.6;timber('Floor plank',loc(i,-ll,-5,z),loc(i,ll,-5,z),2.7,base)
 for l in (-ll*.5,ll*.48):
  pp=[loc(i,l+dl,4,zz) for dl,zz in [(-3,-R*.73),(3,-R*.73),(3,R*.73),(-3,R*.73)]];polybody('Unoccupied bench',pp,[(0,1,2,3)],base,soot)
  for zz in (-R*.63,R*.63):link('Bench leg',loc(i,l,-5,zz),loc(i,l,4,zz),1.4,base,iron)
 for sg in (-1,1):
  a=loc(i,0,-25,sg*(R+2));axis=loc(i,0,-25,sg*(R+3))-a;axis[1]=0;wheel('Cart wheel',a,17 if i==0 else 13.7,axis,f'axle.{i+1}.{sg}')
  link('Axle fitting',loc(i,0,-24,0),a,2.8,base,iron)
 for end in (-1,1):
  for side in (-1,1):link('Cart post',loc(i,end*ll,-12,side*R),loc(i,end*ll,9,side*R),2.2,base,brass)
 # Patched valances, brass lamps and split tassels shadow the open benches. Gradual variations distinguish the six wagons.
 for sg in (-1,1):
  for k in range(13):
   l=(-.98+1.96*k/12)*ll;wide=L*.039;edge=-5-5*np.cos(k*.9+i*.7);p=[loc(i,l-wide,8,sg*(R+.6)),loc(i,l+wide,8,sg*(R+.6)),loc(i,l+wide*.86,edge+2,sg*(R+1.3)),loc(i,l-wide*.23,edge-2,sg*(R+1.7)),loc(i,l-wide,edge+3,sg*(R+.9))]
   polybody('Weathered canvas valance',p,[(0,1,2,3,4)],hood,paint)
   if k%3==0:
    a=loc(i,l,edge,sg*R);b=loc(i,l-1,edge-5-(k+i)%7,sg*(R+1));link('Hanging tally',a,b,1.1,hood,brass)
  for end in (-1,1):
   a=loc(i,end*ll,0,sg*R);b=loc(i,end*ll,-15,sg*R);link('Corner pendant',a,b,1.4,base,iron);sphere('Pendant knob',b,(2.2,3.2,2.2),base,brass)
 # A strip in every wagon can be erased separately. One unfurled vellum strip is visible at rest.
 end=-1 if i==4 else 1;xc=loc(i,end*(ll+1),2,0);length=46 if i==4 else 8;bind=f'line.{i+1}'
 def ticket(v,t):
  return xc+np.array([v*(14 if i==4 else 6)-6*t*t,t*length,-3-5*t*t])
 vv=[ticket(v,t) for t in np.linspace(0,1,8) for v in (-.55,.55)];polybody('Manifest tag',vv,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(7)],base,paper if i==4 else soot)
 pp=[ticket(v,t)+np.array((0,0,-.5)) for v,t in [(-.46,.43),(.42,.43),(.42,.48),(-.46,.48)]];polybody('Erasable red ledger entry',pp,[(0,1,2,3)],bind,ink)
 # Each intervertebral draw chain has a short articulated pin at its midpoint.
 if i:
  prev=loc(i-1,0,-8,0);cur=loc(i,0,-8,0);start=.27*prev+.73*cur;endp=.72*prev+.28*cur;mid=(start+endp)*.5
  timber('Coupling',start,mid,3,base);timber('Coupling',mid,endp,3,f'cart.{i}');sphere('Spinal hinge',mid,(4,4,4),base,brass)
# Front of the circle is intentionally hollow. Only the ornate pole and two pendant lamps bridge its outside edge.
pole=[(258,276,-68),(300,278,-66),(325,250,-63),(354,265,-57),(402,268,-53),(455,254,-44),(491,231,-36),(509,196,-23),(528,168,-7),(574,166,-3)]
reg('Curving processional drawbar',pole,[5,5,5,7,6,6,5,4,3,2],'drawbar',paint)
for j,(a,b) in enumerate(zip(pole,pole[1:])):
 collar('Drawbar clamp',a,b,5 if j<7 else 3.5,'drawbar',brass)
for x,y,d in [(294,260,-67),(400,266,-53),(470,246,-38),(576,166,-3)]:
 sg='guide.lantern' if x==576 else 'drawbar';h=57 if x==576 else 28;reg('Pendant suspension',[(x,y,d),(x-1,y+h*.34,d),(x-3,y+h*.65,d)], [1.0,.7,1],sg,brass)
 cen=(x-4,y+h,d);sphere('Lantern body',cen,(5 if x<570 else 9,6 if x<570 else 12,5 if x<570 else 8),sg,paint)
 for k in range(4):
  ang=k*math.pi*.5;ps=[(cen[0],cen[1]-h*.30,d),(cen[0]+np.cos(ang)*h*.21,cen[1]-h*.10,d+np.sin(ang)*h*.21),(cen[0]+np.cos(ang)*h*.13,cen[1]+h*.22,d+np.sin(ang)*h*.13),(cen[0],cen[1]+h*.29,d)];line('Lantern cage',ps,1.15,sg,brass)
for x,y,d,r in ((191,319,-80,21),(318,328,-62,22)):
 wheel('Pilot bogie',(x,y,d),r,(.2,0,1),'drawbar');link('Pilot bracket',(x,y,d),(x+2,y-48,d),3,'drawbar',iron)
tests=[(f'cart.{i}',f'cart.{i}','drawbar') for i in range(1,7)]+[(f'canopy.{i}',f'canopy.{i}','drawbar') for i in range(1,7)]+[(f'axle.{i}.-1',f'axle.{i}.-1','drawbar') for i in range(1,7)]+[('guide.lantern','guide.lantern','drawbar')]
def inspect():
 area=[first(x,y) for x,y in ((275,195),(304,207),(339,211),(381,220),(271,213),(369,235))];assert area.count(None)>=5,area
 metrics={}
 for i in range(1,7):
  k=f'canopy.{i}';b=rig.pose.bones[k];b.scale.y=1.40;posed=coords();select=gs==k;vv=float(np.ptp(posed[select,2])/np.ptp(rest[select,2]));other=gs==f'canopy.{i%6+1}';d=float(np.max(np.linalg.norm(posed[other]-rest[other],axis=1)));assert vv>1.38 and d<1e-5;(metrics.update({k:[vv,d]}));b.scale.y=1
 return evidence(dict(carts=6,vacantBenches=12,ledgerLines=6,processionalCenterOpenRays=area.count(None),individualBulges=metrics))

