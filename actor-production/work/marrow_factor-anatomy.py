bone('spine',(342,194,2),(362,158,0))
for j,x in enumerate([211,366,432]):bone('vertebra.'+str(j),(x,258,2),(x,131,3),'spine')
for j,(x,y) in enumerate([(141,192),(491,192)]):
 p='vertebra.'+str(0 if j==0 else 2);bone('skull.'+str(j),(x,y+9,1),(x,y-38,1),p);bone('jaw.'+str(j),(x-16,y+11,-1),(x+38,y+83,-2),'skull.'+str(j))
rows=[]
for j,y in enumerate([135,169,201,235,266]):
 n='rod.'+str(j);bone(n,(210,y,0),(458,y-8,2),'spine');beads=[]
 for k in range(3):
  x=[228,257,287][k]+[0,6,11,8,1][j];name='bead.%d.%d'%(j,k);bone(name,(x,y,0),(x,y-8,0),n);beads.append((name,x))
 rows.append((y,n,beads))
tethers=[((106,164,1),(60,148,-2)),((100,190,-2),(52,185,-5)),((110,211,1),(48,231,-5)),((116,233,7),(76,269,6)),((126,251,7),(102,306,-1))]
for j,(a,q) in enumerate(tethers):bone('fragment.'+str(j),a,q,'skull.0')
setup()
iv=mat('Aged bone dentin',(.24,.204,.139),.21,.65);lig=mat('Damp green ligament',(.081,.087,.060),.28,.62);marrow=mat('Wet marrow',(.29,.195,.139),.20,.43)
pbr.inputs['Metallic'].default_value=.17;pbr.inputs['Roughness'].default_value=.54
beadpaint=paint.copy();beadpaint.name='Damp living marrow';mb=beadpaint.node_tree.nodes.get('Principled BSDF');mb.inputs['Metallic'].default_value=.07;mb.inputs['Roughness'].default_value=.46
for j in range(2):
 n='skull.'+str(j);jaw='jaw.'+str(j);getform(n,[n],scale=.44);getform(jaw,[jaw],scale=.47)
 f=1 if j==0 else 1.1;ox=0 if j==0 else 351;cy=184
 def cv(x,y,z):return (ox+143+(x-143)*f,cy+(y-cy)*f,z)
 # Front/side sockets retain deep shadow with upper and lower dentition attached to distinct bones.
 for k in range(11):
  t=k/10;x=147+56*t;y=225+3*np.sin(t*math.pi)-3*max(0,t-.62);d=-9+9*(2*t-1)**2
  reg('Upper tooth', [cv(x,y-3,d),cv(x,y,d),cv(x+.1,y+4.1+1.9*np.cos(k*1.63)**2,d-.6)],[2.1,2.4,.6],n,iv)
  x=142+47*t;y=255+12*np.sin(t*math.pi*.83);d=-8+7*(t-.5)**2
  reg('Mandibular tooth',[cv(x,y+3,d),cv(x,y,d),cv(x+.9,y-3.2-1.7*np.cos(k)**2,d-.7)],[1.9,2.1,.42],jaw,iv)
 for side in [-1,1]:
  p=[cv(113,196,side*10),cv(121,203,side*15),cv(134,206,side*14),cv(147,202,side*12)]
  reg('Cheekbone zygomatic arch',p,[2.7,3.4,3,2.8],n)
 tests.extend([(n,n,'vertebra.1'),(jaw,jaw,'vertebra.1')])
for j,(y,n,beads) in enumerate(rows):
 pts=[(205,y+2,0),(255,y+.2,0),(324,y-2.7,0),(377,y-5,1),(425,y-6.3,1),(460,y-8,2)]
 reg('Polished rib-bone abacus rod',pts,[2.65,2.4,2.15,2.5,2.15,2.85],n,iv)
 for k,(key,x) in enumerate(beads):
  yy=y-(x-205)*.029;r=[13,14.3,14][k];sphere('Living marrow counter',(x,yy,-.6),(r,15.2,11.7),key,beadpaint,(x,yy,r,15.2))
  for side in [-1,1]:
   q=x+side*r*.94;reg('Bead socket bushing',[(q-.65,yy,0),(q,yy,0),(q+.66,yy,0)],[2.75,3.15,2.75],key,marrow)
  tests.append((key,key,'skull.1'))
for j,x in enumerate([211,366,432]):
 key='vertebra.'+str(j)
 for k,y in enumerate(np.arange(132,267,31.8)):
  p=np.array([x+2.6*np.sin(k*1.8),y,23.0 if j in [1,2] else 4.0]);sphere('Vertebral body',p,(7.1,9.2,8),key,paint)
  for side in [-1,1]:
   q=p+[side*(8.8+2*np.sin(k)), -3.5,5];reg('Vertebral process',[p,p*.4+q*.6,q],[4.8,3.4,1.3],key)
  if k<4:reg('Intervertebral cartilage',[p+[0,5,0],p+[2,15,0],p+[1,24,0]],[4,3.5,4.6],key,lig)
 for y in (129,261):reg('Splintered column end',[(x+2,y,22 if j else 3),(x-1,y-7,23 if j else 4),(x-4,y-13,24 if j else 5)],[3.8,2.5,.94],key,iv)
 tests.append((key,key,'skull.1' if j!=2 else 'skull.0'))
for j,(a,q) in enumerate(tethers):
 n='fragment.'+str(j);a=np.array(a);q=np.array(q);reg('Short mold-green fragment tether',[a,a*.56+q*.44+[0,1,1],q],[1.7,1.25,1.6],n,lig)
 f=.67+.17*(j%3);p=[q+[-7*f,-4*f,0],q+[-4*f,-5*f,0],q+[1,1,0],q+[5*f,3*f,0],q+[7*f,1,1]]
 reg('Borrowed loose bone fragment',p,[1.7,4.7,2.6,4.6,1.7],n);reg('Fracture spur',[q+[-1,1,0],q+[-2,4,-1],q+[-4,5,-1]],[2.8,1.6,.6],n,iv)
 tests.append((n,n,'skull.1'))
def inspect():
 gaps=[first(x,y) for x in (392,404,416) for y in (145,181,212,241)]
 assert gaps.count(None)==len(gaps)
 return {'mismatchedSkulls':2,'abacusRods':5,'wetCounters':15,'tetheredBoneFragments':5,'clearSamplesBetweenStarboardRods':len(gaps),'rightCounterMaxX':max(x for y,n,beads in rows for key,x in beads)+14}


