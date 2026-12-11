bone('body',(186,231,0),(311,233,0));bone('neck',(323,224,0),(380,114,0),'body');bone('head',(375,118,-1),(430,100,-5),'neck');bone('crown',(382,80,1),(382,47,2),'head');bone('tail',(139,208,12),(105,250,19),'body')
legs=[[(163,240,-14),(182,290,-21),(149,331,-28),(165,405,-34),(193,455,-40)],[(147,233,26),(131,279,34),(95,325,41),(83,409,45),(89,447,48)],[(323,254,-20),(316,303,-24),(298,354,-29),(278,428,-35),(289,461,-40)],[(344,246,18),(354,305,26),(361,361,32),(374,425,38),(391,453,41)]];L=[makechain(f'leg.{i}',p,'body') for i,p in enumerate(legs)]
ears=[[(370,87,-6),(350,77,-16),(334,54,-19)],[(402,82,4),(420,68,13),(439,50,14)]]
for i,p in enumerate(ears):bone(f'ear.{i}',p[0],p[-1],'head')
lamps=[((351,86,-4),(254,68,-18),(247,118,-22)),((358,75,-6),(300,44,-28),(295,95,-30)),((370,68,-3),(341,30,-16),(337,66,-19)),((384,63,5),(375,20,3),(376,50,3)),((395,68,12),(399,14,18),(400,47,18)),((404,77,10),(460,47,24),(466,95,27))]
for i,(a,b,c) in enumerate(lamps):bone(f'lamp.{i}',b,c,'crown')
setup()
muscle([(111,238,10),(136,223,7),(166,218,4),(207,222,1),(255,234,0),(298,237,0),(331,225,0),(345,209,0)],[(9,12),(30,27),(45,39),(52,44),(48,38),(47,35),(45,34),(23,22)],'body',hair=670,N=38)
muscle([(324,237,0),(339,211,0),(357,185,0),(373,155,0),(385,129,0),(389,112,-1)],[(37,31),(39,32),(29,24),(22,18),(17,15),(14,13)],'neck',hair=350,N=34)
muscle([(371,98,0),(381,92,-1),(394,91,-3),(405,94,-4),(417,98,-5),(430,102,-6)],[(11,12),(16,14),(16,14),(12,11),(8,8),(5.5,6)],'head',hair=76,N=30)
for i,(p,bs) in enumerate(zip(legs,L)):
 mammallegs(p,bs,[20 if i<2 else 14,14 if i<2 else 9,7.0,5.0,5.5],12);hooves(p[-1],bs[-1],9)
 if i<2:
  q=np.array(p[2]);waxMat=mat('Clotted tallow '+str(i),(.38,.279,.176),.035,.73)
  for j in range(12):
   a=j*math.tau/12;v=np.array((6*np.cos(a),0,5*np.sin(a)));c=q+v+[0,-6+(j%3)*2,0];fib('Hock tallow drip',[c,c+[np.cos(a),6,0],c+[np.sin(a),14+j%5*2,0]],[1.5,1.75,.27],bs[2],waxMat,8,4)
muscle([(141,211,12),(123,221,16),(110,237,18),(103,251,21)],[(7,7),(10,7),(7,6),(.4,.4)],'tail',hair=75,N=18)
for i,p in enumerate(ears):thinEar(p,[3,9,.4],f'ear.{i}')
for x,y,z in [(392,93,-16),(398,91,9)]:
 ball((x,y,z),(2.5,1.9,1.7),'head',blackIron);ball((x+.64,y-.77,z-1.1),(.53,.43,.45),'head',edge)
ball((431,100,-7),(3.5,2.9,3),'head',blackIron);fib('Downturned muzzle lip',[(410,109,-9),(423,108,-10),(430,105,-8)],[.4,.82,.32],'head',blackIron,6,3)
# Wicker coronet with four strands, basket supports, six separately suspended rushlights.
for j in range(4):
 pp=[]
 for a in np.linspace(0,math.tau,68):
  pp.append((381+(37+2*np.sin(10*a+j*1.57))*np.cos(a),77+7*np.sin(a)+1.6*np.cos(10*a+j*1.57),2+(20+1.7*np.sin(10*a+j*1.57))*np.sin(a)))
 fib('Twined coronet',pp,[1.45]*len(pp),'crown',wood,7,1,.80,.13)
for i,(a,b,c) in enumerate(lamps):
 a,b,c=map(lambda x:np.array(x,float),(a,b,c));mid=(a+b)*.5+[0,-35 if i not in (2,3,4) else -26,0];sag=(b-mid)*.5;k=f'lamp.{i}'
 fib('Bent wicker suspension',[a,a+.48*(mid-a),mid,b+[0,-5,0],b],[2.8,2.4,1.95,1.6,1.35],'crown',paint,10,6)
 fib('Swinging rush hanger',[b,b*.58+c*.42,c+[0,-13,0]],[1.25,1.03,.68],k,wood,7,4);ring('Hook',b,(1,0,0),(0,1,0),2.0,2.5,.58,k,brassPatina,15)
 for j in range(11):
  t=j*math.tau/11;off=np.array((3.7*np.cos(t),0,3*np.sin(t)));q=c+off;fib('Rushlight basket splint',[q+[0,-3,0],q+[0,6,0],q+off*.32+[0,15+j%3,0]],[.73,.8,.13],k,paint,6,4)
 for y in (0,4):ring('Woven cup rim',c+[0,y,0],(1,0,0),(0,.21,1),4.0,3.9,.9,k,wood,21)
 lanternFlame(c+[0,-2,0],13 if i<2 else 11,k)
for j in range(5):
 q=np.array((358+j*2,88,5+j));fib('Faded trailing crown ribbon',[q,q+[-12,34,4],q+[-23,82,4],q+[-36,142-j*12,3],q+[-43,178-j*19,3]],[1.6,2.4,1.7,1.3,.16],'crown',paint,8,5,.37)
finish_meshes();tests=[(n,n,'body') for bs in L for n in bs]+[(k,k,'body') for k in ['neck','head','crown','ear.0','ear.1']+[f'lamp.{i}' for i in range(6)]]
def inspect():
 p=rig.pose.bones['ear.0'];p.rotation_mode='XYZ';p.rotation_euler.y=.51;dd=np.linalg.norm(coords()-rest,axis=1);ear=float(max(dd[gs=='ear.0']));still=max(float(max(dd[gs==f'lamp.{i}'])) for i in range(6));assert ear>.006 and still<1e-5;p.rotation_euler.y=0
 return evidence(dict(earBeforeAllLamps=ear,lampDriftDuringEarTurn=still,sixIndependentSwings=test_isolated([f'lamp.{i}' for i in range(6)],'crown'),fourHocks=test_isolated([bs[2] for bs in L],'body')))
