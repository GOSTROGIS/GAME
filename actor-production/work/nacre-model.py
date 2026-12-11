bone('pelvis',(202,421,1),(202,371,0));bone('shell',(202,370,0),(201,147,-5),'pelvis');bone('mask',(204,131,-5),(204,40,-13),'shell')
for side,x in [('L',154),('R',252)]:
 bone('rib.'+side,(202,152,-7),(x,319,-8),'shell')
 j=-1 if side=='L' else 1
 leg=[(202+j*26,429,1),(202+j*29,503,0),(202+j*31,566,3),(202+j*53,634,-8)] if side=='L' else [(229,425,3),(233,507,6),(221,565,4),(214,640,-5)]
 for i,n in enumerate(['leg','shin','talon']):bone(n+'.'+side,leg[i],leg[i+1],'pelvis' if i==0 else ['leg','shin'][i-1]+'.'+side)
 train=[(202+j*62,402,16),(202+j*81,505,26),(202+j*94,571,28),(202+j*143,619,37)]
 for i,n in enumerate(['drape','skirt','hem']):bone(n+'.'+side,train[i],train[i+1],'pelvis' if i==0 else ['drape','skirt'][i-1]+'.'+side)
# Three folding shelter arms per side and an outer load-bearing sickle. Elbows stay well apart under rotation.
arches={
'L.high':[(162,112,-5),(134,103,-9),(101,133,-10),(69,168,-12),(80,184,-16),(111,205,-20),(150,219,-23)],
'R.high':[(248,112,-4),(289,91,-7),(327,118,-12),(372,155,-15),(354,179,-19),(317,203,-23),(270,218,-24)],
'L.mid':[(159,153,2),(132,179,-6),(97,220,-10),(61,248,-8),(65,269,-3),(84,301,-4),(101,331,-8)],
'R.mid':[(258,146,5),(289,181,0),(332,215,-8),(375,247,-9),(361,271,-4),(345,303,1),(329,329,4)],
'L.low':[(157,210,4),(133,249,9),(107,297,1),(85,340,-6),(98,357,-12),(118,370,-17),(149,375,-20)],
'R.low':[(251,208,2),(283,247,9),(310,289,5),(338,343,-3),(318,362,-10),(291,381,-16),(254,390,-20)],
'L.arch':[(148,402,17),(107,363,27),(77,290,34),(66,199,39),(88,120,36),(112,65,25),(146,37,17)],
'R.arch':[(264,416,18),(315,368,27),(357,296,37),(383,216,38),(368,135,34),(327,55,24),(277,24,17)]}
for arm,p in arches.items():
 bone(arm+'.base',p[0],p[3],'shell' if 'arch' not in arm else 'pelvis');bone(arm+'.distal',p[3],p[-1],arm+'.base')
setup();import_form('shell',['pelvis','shell','mask','rib.L','rib.R','leg.L','leg.R','shin.L','shin.R','talon.L','talon.R'])
for side in ['L','R']:import_form('train.'+side,[s+'.'+side for s in ['drape','skirt','hem']])
for name,knots in arches.items():
 pp=spline(knots);ts=np.linspace(0,1,len(pp));rs=[10,9,6.3,5.4,4.6,3.9,1.8] if 'arch' not in name else [9,8,7.2,6.8,5.8,4,.25];r=np.interp(ts,np.linspace(0,1,7),rs);blend=np.clip((ts-.42)/.14,0,1);ww=[[(name+'.base',1-v),(name+'.distal',v)] for v in blend]
 tube('Articulated shelter limb '+name,pp,r,paint,ww,14,.83,True)
 joint('Nacre elbow',knots[3],r[len(pp)//2]*.88,name+'.distal')
 if 'arch' not in name:
  end=np.asarray(knots[-1]);j=-1 if name[0]=='R' else 1
  for k in range(3):
   po=[end+[-j*8,k*1.4-2,0],end+[j*3,k*3.0-3,-1],end+[j*(12-k),6+k*2,-3],end+[j*(17-k),9+k*3,-5]]
   rod('Protective terminal claw',po,[1.8,1.45,.90,.16],shell,name+'.distal',9)
# The single rib door has genuine thickness, a deep curved lining and a dark interior relief.
door=[(203,161),(218,185),(229,211),(237,245),(239,296),(238,348),(234,399),(224,413),(206,420),(184,415),(175,403),(174,352),(174,291),(177,246),(182,210),(191,178)]
rings=[];vs=[];fs=[]
for depth,scale in [(-8,1.0),(3,.99),(23,.95),(48,.88),(64,.80)]:
 ring=[]
 for x,y in door:
  ring.append(len(vs));vs.append(pt(204+(x-204)*scale,298+(y-298)*scale,depth))
 rings.append(ring)
for a,b in zip(rings,rings[1:]):
 for j in range(len(a)):fs.append((a[j],a[(j+1)%len(a)],b[(j+1)%len(a)],b[j]))
fs.append(tuple(rings[-1]));o=obj('Recessed sanctuary',vs,fs,crevice);skin(o,[[('shell',1)]]*len(vs))
for side,j in [('L',-1),('R',1)]:
 for k in range(22):
  t=k/21;y=188+t*211;gap=12+20*(1-math.exp(-4*t));w0=8+4*math.sin(math.pi*t)
  a=(204+j*(gap+w0+3),y-4,-11);b=(204+j*(gap+4),y-1,-15);c=(204+j*gap,y+3,-8)
  rod('Rib door hinge', [a,b,c],[1.6,2.4,1.3],shell,'rib.'+side,8)
# Tiny cold window-depths sit deep in the recess. Each is smaller than a rib hinge.
dim=mat('Cold far recess',(.023,.034,.045),.20,.60)
for i,(x,y) in enumerate([(193,271),(204,285),(219,277),(202,322),(210,318),(196,348),(216,361)]):rod('Distant nacre depth',[(x,y,56),(x+.3,y+1.8,56)],[.6,.35],dim,'shell',6)
for n in arches:tests.append((n+'.distal',n+'.distal','mask'))
for n,target,still in [('shell','mask','talon.L'),('mask','mask','leg.R'),('rib.L','rib.L','rib.R'),('rib.R','rib.R','rib.L'),('leg.L','talon.L','leg.R'),('leg.R','talon.R','leg.L'),('skirt.L','hem.L','mask'),('skirt.R','hem.R','mask')]:tests.append((n,target,still))
