exec(compile((w/'veil-shapes.py').read_text(encoding='utf-8-sig'),'coast','exec'))
nose=np.array((194,239,-54));tail=np.array((355,38,61));bone('keel',nose,tail);bone('ridge',(238,266,-50),(298,302,-70),'keel')
paths=[[(112,198,-20),(122,143,-16),(177,106,5),(228,79,30),(288,64,49),(348,56,65)],[(298,209,-56),(303,165,-44),(316,120,-21),(337,89,11),(351,69,49),(351,55,64)]]
sides=['port','starboard'];channels=[]
for key,p in zip(sides,paths):bone(key,p[2],p[0],'keel');bone(key+'.mask',p[0],np.array(p[0])+[-7,58,-9],key)
legs=[[(95,165,2),(65,185,3),(55,216,-9),(42,236,-22)],[(176,105,30),(141,124,55),(112,151,68),(96,161,69)],[(253,81,55),(234,88,86),(204,102,93),(197,113,100)],[(360,165,-19),(404,227,-39),(415,287,-53),(411,315,-75)],[(374,114,0),(427,151,26),(466,230,-3),(478,260,-23)],[(375,90,33),(432,111,55),(497,172,44),(525,202,28)]]
L=[makechain(f'crawl.{i}',p,sides[i//3]) for i,p in enumerate(legs)]
setup()
for side,(p,key) in enumerate(zip(paths,sides)):
 rr=([38,48,43,34,23,7] if side==0 else [37,44,39,32,22,7]);fib('Divergent body half',p,rr,key,paint,26,7,1.02,.09);q=np.array(p[0]);b=key+'.mask'
 for j in range(5):
  x=(j-2)*11;ps=[q+[x,-19,0],q+[x*1.12,2,-19],q+[x*.95,33+4*(j%2),-28],q+[x-5,66+(4-j)*4,-32]];fib('Face lappet',ps,[8,9,4,.15],b,paint,11,5,.63,.12)
 for j in (-1,1):
  q1=q+[j*13,17,-26];ball(q1,(7,10,4),b,brine);ball(q1+[0,0,-3],(2.2,3.5,2),b,glint)
 for i in range(16):
  t=(i+.3)/16*(len(p)-1);n=int(t);f=t-n;q1=np.array(p[n])*(1-f)+np.array(p[n+1])*f;r=rr[n]*(1-f)+rr[n+1]*f
  for side1 in (-1,1):
   c=q1+[side1*r*.46,-r*.72,-r*.34];shoot([c,c+[3,-7,2],c+[7,-12,4]],1.1,key,reef,2)
  if i%2==0:
   c=q1+[-r*.32,-r*.53,-r*.67];ring('Barnacle',c,(1,0,0),(0,.86,.5),4,4,1.35,key,shell,15)
# Tall longitudinal weathered backbone with tapered crest and transverse timbers spanning true empty bays.
rib=[(194,256,-52),(200,201,-38),(234,156,-17),(280,109,4),(322,70,35),(356,28,61)];fib('Ship keel',rib,[2,8,9,8,6,.32],'keel',paint,14,6,.67,.12)
for z in (-1,1):
 fib('Keel ridge',[(x+z*2,y-1,d+z*4) for x,y,d in rib],[.3,1.4,1.9,1.5,1.3,.15],'keel',shell,6,4)
for i in range(1,6):
 t=i/6*4;n=int(t);f=t-n;ends=[np.array(p[n])*(1-f)+np.array(p[n+1])*f for p in paths];fib('Exposed cross timber',[ends[0],(ends[0]+ends[1])*.5+[0,4,-1],ends[1]],[2.6,3.2,2.6],'keel',heart,8,3)
for i,(p,bs) in enumerate(zip(legs,L)):
 limb(p,bs,[18 if i>2 else 12,17 if i>2 else 10,9,5]);webfoot(p[-1],51 if i>2 else 33,34 if i>2 else 22,bs[-1])
front=[(174,324,-88),(191,270,-69),(207,245,-52),(246,269,-49),(287,288,-45),(323,284,-41),(349,266,-39)];fib('Ridge of dry land',front,[.25,5,8,7,5,4,.3],'ridge',paint,12,6,.77,.18)
for i,(x,y,d) in enumerate(front[1:-1]):
 for j in range(4):fib('Swell crest',[np.array((x,y,d))+[j*3,0,0],np.array((x,y,d))+[j*3-3,10,2],np.array((x,y,d))+[j*3-5,21+3*j,1]],[1.5,1,.1],'ridge',weed,6,3)
finish_meshes();tests=[(n,n,'keel') for n in sides+['ridge','port.mask','starboard.mask']+[n for bs in L for n in bs]]
def inspect():
 controls=independent(['ridge','port.mask','starboard.mask']+[bs[1] for bs in L],'keel');b=rig.pose.bones['port'];b.rotation_mode='XYZ';b.rotation_euler.x=.31;d=np.linalg.norm(coords()-rest,axis=1);gap=float(max(d[gs=='port']));st=float(max(d[gs=='starboard']));assert gap>.05 and st<1e-5;b.rotation_euler.x=0
 return evidence(dict(exposedKeel=gap,oppositeBodyDrift=st,legChains=len(L),independentSwellAndLegs=controls,openCrossbeamBays=4))
