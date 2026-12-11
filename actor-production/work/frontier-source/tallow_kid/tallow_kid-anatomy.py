bone('body',(190,109,0),(273,116,0));bone('neck',(281,116,3),(384,177,-1),'body');bone('head',(386,175,-3),(424,253,-8),'neck');bone('tail',(110,82,5),(67,42,15),'body')
legs=[[(124,121,-16),(105,179,-18),(72,220,-24),(58,299,-31),(62,324,-33)],[(147,117,28),(160,175,33),(136,225,39),(161,292,39),(182,316,36)],[(267,143,-18),(263,208,-23),(260,237,-28),(259,304,-32),(268,339,-38)],[(274,127,27),(285,191,35),(305,243,40),(328,299,44),(348,332,46)]]
L=[makechain(f'hoof.{i}',p,'body') for i,p in enumerate(legs)]
for i,ps in enumerate([[(378,173,-15),(359,220,-28),(348,253,-40)],[(428,191,9),(443,215,17),(465,247,22)]]):bone(f'ear.{i}',ps[0],ps[-1],'head')
bone('wick',(424,167,-3),(446,118,-4),'head');forks=[[(444,120,-4),(441,104,-5),(430,87,-7),(427,76,-8)],[(444,120,-4),(452,102,-3),(473,89,-1),(483,75,1),(481,60,2)]]
for i,ps in enumerate(forks):bone(f'branch.{i}',ps[0],ps[-1],'wick');bone(f'ember.{i}',ps[-1],np.array(ps[-1])+[0,-8,0],f'branch.{i}')
bone('pith',(425,253,-12),(462,326,-24),'head');setup()
muscle([(97,90,5),(122,93,5),(164,97,4),(210,107,3),(256,114,2),(283,121,1),(308,133,1)],[(16,25),(45,37),(65,46),(70,51),(65,52),(49,39),(32,27)],'body',hair=1100,N=40)
muscle([(270,108,3),(294,115,3),(315,133,2),(348,151,1),(374,166,0),(394,174,-3)],[(48,35),(53,40),(43,33),(34,29),(27,24),(22,20)],'neck',hair=560,N=34)
muscle([(391,160,-2),(400,171,-4),(406,187,-5),(411,210,-5),(417,231,-5),(425,249,-8),(427,257,-9)],[(11,12),(25,21),(27,22),(23,18),(16,15),(12,11),(6,8)],'head',hair=200,N=32)
for i,(p,bs) in enumerate(zip(legs,L)):
 mammallegs(p,bs,([21,16,10,8.5,8] if i not in (1,3) else [17,12,8,7,7]),30);hooves(p[-1],bs[-1],12 if i in (0,2) else 10)
muscle([(115,88,1),(89,80,4),(69,65,11),(66,48,16),(77,28,16)],[(9,9),(10,8),(7,6),(4,4),(.3,.3)],'tail',hair=135,N=16)
for i,(p,rr) in enumerate([([(378,173,-15),(369,187,-27),(360,214,-36),(356,236,-39),(348,253,-42)],[3,10,12,8,1]),([(428,191,9),(437,204,15),(449,225,22),(465,247,23)],[3,6,7,1])]):thinEar(p,rr,f'ear.{i}')
for x,y,d,sz in [(408,201,-25,3.6),(424,193,11,2.6)]:
 ball((x,y,d),(sz,sz*.68,sz*.54),'head',amber);ball((x,y,d-1.4),(sz*.65,sz*.21,sz*.28),'head',blackIron)
for y in (247,253):fib('Muzzle and mouth',[ (414,y,-14),(422,y+2,-20),(431,y,-16)],[1,1.3,.7],'head',blackIron,7,3)
for j in range(12):
 a=j*math.tau/12;c=np.array((427+8*np.cos(a),160+4*np.sin(a),-5+9*np.sin(a)));fib('Dripped tallow root',[c,c+[2,5,0],c+[1,9+j%4*2,0]],[2.3,1.9,.4],'wick',paint,8,4)
fib('Forked candlewick stem',[(425,168,-4),(430,151,-4),(436,139,-5),(444,119,-4)],[9.5,8.3,6.6,5.4],'wick',paint,15,6,.83,.14)
for i,ps in enumerate(forks):
 rr=np.linspace(4.6,1.0,len(ps));fib('Visible braided wick',ps,rr,f'branch.{i}',paint,13,6,.92,.13);qq=np.array(ps[-1]);ball(qq,(2.2,2.0,1.8),f'ember.{i}',heat)
 for k in range(3):
  path=np.array(ps,float);dp=spline(path,6);pts=[v+[1.3*np.sin(j*.83+k*2),.7*np.sin(j*.5),1.5*np.cos(j*.8+k*2)] for j,v in enumerate(dp)];fib('Twisted wick strands',pts,[.7]*(len(pts)-1)+[.25],f'branch.{i}',wood,5,1)
for j in range(7):
 q=np.array((422+j*.8,255,-14+j*.32));end=(462+j*3,347+15*np.sin(j),-22+2*j);fib('Eaten rush',[q,q+[7+j*2,14,0],q+[15+j*2,38+j*2,0],end],[1.15,2.0,1.8,.16],'pith',paint,7,5,.45)
finish_meshes();tests=[(n,n,'body') for bs in L for n in bs]+[(k,k,'body') for k in ['neck','head','tail','wick','branch.0','branch.1','ear.0','ear.1','pith']]
def inspect():
 cues=[]
 for i in range(2):
  k=f'ember.{i}';b=rig.pose.bones[k];b.location.y=.065;d=np.linalg.norm(coords()-rest,axis=1);mv=float(max(d[gs==k]));still=float(max(d[gs==f'ember.{1-i}']));assert mv>.06 and still<1e-5;cues.append(mv);b.location.y=0
 return evidence(dict(twoIndependentWickEmbers=cues,forkedHorn=True,looseEarSwings=test_isolated(['ear.0','ear.1'],'wick'),fourHoofGait=test_isolated([bs[1] for bs in L],'body'),rushPith=test_isolated(['pith'],'body')))
