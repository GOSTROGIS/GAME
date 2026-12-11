bone('neck',(320,165,-1),(213,135,-11),'chest');bone('skull',(212,130,-13),(173,188,-22),'neck')
for i,p in enumerate([[(198,137,-21),(300,84,-25),(384,65,-10)],[(165,135,8),(84,110,12),(17,62,8)]]):bone('horn.'+str(i),p[0],p[-1],'skull')
roots=[]
for j,path in enumerate(legs):
 a=np.array(path[-1],float)+[4,-2,4];length=[127,138,119,64][j];q=a+[length,length*.21,11+4*j];anchor=np.array([(344,211,22),(444,221,24),(482,218,35),(519,225,38)][j],float)
 name='root.'+str(j);bone(name,q,q+[0,-15,3],'trunk');roots.append((a,q,anchor,name))
setup();getform('hump',['chest','trunk'],scale=.34);getform('croup',['croup'],scale=.34);getform('skull',['skull'],scale=.38)
for i,n in enumerate(['horn_near','horn_far']):getform(n,['horn.'+str(i)],scale=.39)
reg('Angular neck core',[(181,159,-17),(209,146,-8),(249,140,5),(285,128,13),(326,128,10)],[14,22,25,21,15],'neck')
# Open flank is framed by shoulder and pelvis; iron roots bind the blackened ribs.
for sign in [-1,1]:
 z=sign*24
 reg('Hump spine',[(217,142,z*.5),(259,111,z*.77),(301,101,z),(350,109,z),(398,134,z),(433,159,z),(475,176,z*.7)],[10,12,10,9,7.5,6.4,5],'trunk')
 reg('Below the open flank',[(217,155,z),(220,188,z),(241,227,z),(269,251,z),(305,251,z),(342,236,z),(395,229,z),(426,209,z)],[6,8,7,6,5,5.4,6,4.6],'trunk')
 for i in range(7):
  x=245+i*24;y=127+max(0,i-3)*8;d=z;bottom=235+6*np.sin(i*.75)
  p=[(x,y,d*.72),(x+8,y+17,d),(x+14,(y+bottom)/2,d+sign*7),(x+12,bottom-13,d+sign*6),(x+2,bottom,d-sign*2)]
  reg('Exposed ox rib',p,[3.7,4.8,5,4.2,2.65],'trunk')
  for h in range(2):
   pp=[(a+1.8*np.cos(q+h*2.4),b+2*np.sin(q+h*1.4),c+1.4*np.cos(q+h)) for q,(a,b,c) in enumerate(p)]
   reg('Iron root laced around bone',pp,[1.1,1.3,1,1.3,.7],'trunk',cut if h==0 else bark)
for j,(a,q,anchor,key) in enumerate(roots):
 # The taut lower span runs back from each heel. Its return follows the outer flank to the root's insertion.
 path=[a,a*.60+q*.40,a*.2+q*.80,q,q*.88+anchor*.12+[2,-6,10],q*.65+anchor*.35+[-2,4,23],q*.28+anchor*.72+[0,-2,21],anchor];line=spline(path,9)
 for k in range(2):
  pts=[];r=[];weights=[]
  for i,p in enumerate(line):
   f=i/(len(line)-1);i0=i/9;pts.append(p+[.44*np.sin(i0*8+k),.64*np.cos(i0*7+k),k*1.3]);r.append(.76 if k==0 and i0<=3 else .41)
   if i0<=3:
    t=i0/3;weights.append([('hoof.'+str(j),1-t),(key,t)])
   else:
    t=(i0-3)/4;weights.append([(key,1-t),('croup' if j>=2 else 'trunk',t)])
  tube('Taut root from hoof to flank',pts,r,cut if k==0 else bark,weights,7)
 for k in range(3):
  t=.075+k*.035;p=a*(1-t)+q*t;reg('Heat-scarred root',[(p[0]-1.2,p[1]-.5,p[2]),p,(p[0]+2,p[1]+.5,p[2])],[.65,.77,.49],key,gold)
 tests.append((key,key,'skull'))
# Deep brisket and diagonal clavicular root fans carry the neck's weight between the shoulder blades.
sphere('Heavy forward brisket',(234,181,-1),(30,49,29),'chest')
sphere('Shoulder blade mass',(368,182,0),(29,44,31),'chest')
reg('Tapering sternum',[(228,212,0),(247,231,1),(263,251,5),(287,255,7),(312,249,9)],[15,17,14,9,4],'trunk')
for side in [-1,1]:
 z=side*20
 for i in range(6):
  x=219+i*4;points=[(x,144+i*.8,z*.60),(x+3,170+i*2,z+side*4),(x+12,202+i*3.3,z+side*7),(x+27,228+i*3,z+side*3),(x+42,243+i*1.5,z*.68)]
  reg('Pectoral root fan',points,[2.9,3.4,3.1,2.4,1.5],'chest')
 for i in range(7):
  x=271+i*18;y=147+i*1.55
  pts=[(x,y,z*.62),(x+4,y+21,z+side*1.2),(x+14,y+35,z+side*3),(x+19,y+47,z+side*4),(x+27,y+63,z)]
  reg('Diagonal iron-root lattice',pts,[1.2,2.5,2.3,2.0,1.4],'trunk',bark)
 for i in range(3):
  x=341+i*9
  reg('Scored shoulder plate',[(x,130,z*.55),(x+8,150,z+side*4),(x+14,178,z+side*8),(x+9,199,z+side*10),(x-4,224,z+side*6)],[3.0,5.8,5.4,3.7,1.8],'chest')
for j,(p,ns) in enumerate(zip(legs,keys)):
 for k in [0,1]:
  a=np.array(p[k]);b=np.array(p[k+1]);v=b-a;radius=([15,10.2] if j%2 else [10.7,8.1])[k]
  reg('Angular burden-bearing foreleg',[a,a+.22*v+[2,0,-2],a+.49*v+[-3,0,-2],a+.78*v,b],[radius*.67,radius,radius*.81,radius*.67,radius*.61],ns[k])
tests+= [('skull','skull','hoof.2'),('horn.0','horn.0','hoof.0'),('horn.1','horn.1','hoof.1')]
def inspect():
 gaps=[(x,y) for x in range(243,341,4) for y in range(168,229,5) if first(x,y) is None]
 assert len(gaps)>35,len(gaps)
 return {'clearOpenFlankSamples':len(gaps),'separatelyWeightedHoofRootTethers':len(roots),'separateHorns':2,'fourCleftHooves':4}

