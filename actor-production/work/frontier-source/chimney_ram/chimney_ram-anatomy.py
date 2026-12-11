exec(compile((w/'dunmire-geometry.py').read_text(),'Cinderward workshop','exec'))
bone('body',(121,246,3),(275,219,0));bone('neck',(255,219,0),(319,164,0),'body');bone('head',(310,158,0),(368,173,-4),'neck')
legs=[[(108,265,-15),(89,299,-25),(75,333,-32),(66,377,-39),(70,396,-42)],[(145,260,26),(157,300,36),(145,337,43),(164,367,48),(175,385,51)],[(241,256,-17),(235,296,-30),(223,331,-37),(214,385,-45),(219,406,-51)],[(265,242,23),(283,282,34),(303,322,43),(323,370,50),(339,393,54)]];L=chainlimbs(legs)
flues=[((185,194,-20),(202,34,-24),46,23),((281,147,26),(320,67,30),32,20)]
for i,(a,b,rr,r) in enumerate(flues):bone(f'flue.{i}',a,b,'body');bone(f'soot.{i}',b,at(b)+[3,-27,0],f'flue.{i}')
setup();muscle([(76,252,3),(108,238,3),(148,225,4),(193,222,3),(229,221,3),(266,218,1)],[(11,12),(45,38),(57,49),(60,54),(52,48),(33,36)],'body',hair=1080,N=33);muscle([(245,226,0),(263,206,1),(289,178,1),(307,164,0)],[(42,36),(46,39),(43,36),(27,26)],'neck',hair=520);muscle([(303,159,0),(325,153,0),(346,159,-2),(359,176,-4),(373,189,-6)],[(17,16),(29,23),(23,20),(16,13),(8,8)],'head',hair=245);legsegments(legs,L,[17,14,10,7.5,6.8])
for i,p in enumerate(legs):hooves(p[-1],L[i][-1],12.4)
for i in range(2):
 c=at((314+i*50,155-i*4,-23+42*i));ps=[];rs=[]
 for j,t in enumerate(np.linspace(0,1,49)):
  a=t*math.tau*1.16-1.06;rad=31*(1-t*.90);q=c+[rad*np.cos(a),rad*np.sin(a),-6*np.sin(t*np.pi)];ps.append(q);rs.append(9*(1-t*.79))
 strand('Spiral clinker horn',ps,rs,'head')
for i,(a,b,r0,r1) in enumerate(flues):
 a,b=at(a),at(b);v=b-a;axis=norm(v);u=norm(np.cross(axis,[0,0,1]));v2=norm(np.cross(axis,u));nn=33
 def sample(t,j,inner=False):
  theta=math.tau*j/nn;rad=(r1+(r0-r1)*(1-t)**3.1)-(2.9 if inner else 0);cut=6*(np.sin(theta*4)+.7*np.sin(theta*7)) if t==1 else 0;return a+v*t+axis*cut+rad*(np.cos(theta)*u+np.sin(theta)*v2)
 for j in range(nn):
  for t0,t1 in zip(np.linspace(0,.92,12),np.linspace(.08,1,12)):
   for inside in [False,True]:
    q=[sample(t,jj,inside) for t,jj in [(t0,j),(t0,j+1),(t1,j+1),(t1,j)]];section_geom(q,[(3,2,1,0) if inside else (0,1,2,3)],f'flue.{i}',blackIron if inside else paint)
  q=[sample(1,j),sample(1,j+1),sample(1,j+1,True),sample(1,j,True)];section_geom(q,[(0,1,2,3)],f'flue.{i}',edge)
 for t in (.05,.19,.46,.52,.76):r=r1+(r0-r1)*(1-t)**3.1;ring('Brick chimney iron hoop',a+v*t,u,v2,r,r,1.65,f'flue.{i}',iron,45)
 smoke=milky('Thin soot plume '+str(i),(.135,.115,.105),.19)
 for j in range(14):
  q=b+[(j%5-2)*3,-j*1.1,(j%3-1)*2];strand('Soot streak',[q,q+[1,-5,0],q+[-3-j*.4,-11-j*.8,2],q+[-9-j*.6,-17-j,4]],[.8,1.6,1.2,.12],f'soot.{i}',smoke)
tests=suite(['head','neck','flue.0','flue.1','soot.0','soot.1']+sum(L,[]))
def inspect():return proof([('leftFlueCoughRightDraw',['soot.0'],'soot.1'),('rightFlueCoughLeftDraw',['soot.1'],'soot.0'),('twoIndependentHollowStacks',['flue.0','flue.1'],'head'),('clovenHoofGait',[p[1] for p in L],'body')])
