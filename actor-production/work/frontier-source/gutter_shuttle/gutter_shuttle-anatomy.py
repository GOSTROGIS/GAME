exec(compile((w/'weaver-organs.py').read_text(),'weaver anatomy','exec'))
legs=[[(211,194,-8),(154,146,-16),(78,71,-32),(112,14,-40),(132,11,-43)],[(273,190,20),(436,190,28),(487,116,26),(469,51,22),(457,36,18)],[(211,200,21),(201,156,27),(171,191,38),(145,237,45),(129,299,47)],[(277,202,25),(404,78,45),(450,126,53),(441,174,59),(413,206,66)],[(217,204,-12),(144,178,-25),(79,221,-36),(57,267,-49),(43,319,-54)],[(235,211,-18),(249,211,-23),(240,247,-38),(227,294,-50),(207,352,-61)],[(263,213,-11),(306,198,-19),(340,244,-34),(356,295,-46),(373,344,-59)],[(280,210,8),(385,211,-2),(445,244,-4),(475,283,-11),(495,311,-19)]]
bone('body',(220,197,0),(289,184,11));L=[makechain(f'leg.{i}',p,'body') for i,p in enumerate(legs)];bone('bobbin',(275,181,13),(384,148,31),'body');bone('sheet',(458,38,18),(132,11,-43),'body');bone('drop',(278,162,0),(270,187,1),'body');setup()
arachnid_legs(legs,L,8.5);muscle([(182,215,-1),(207,201,1),(239,189,3),(269,184,8),(290,178,13)],[(10,11),(25,23),(30,29),(25,26),(16,15)],'body',hair=680)
spiderface((210,201,-22),23,'body')
A=np.array([296,187,-3]);B=np.array([375,150,39]);ax=norm(B-A);u=norm(np.cross(ax,[0,0,1]));v=norm(np.cross(ax,u));cyl('Copper axle',A-ax*7,B+ax*10,23,23,'bobbin',seam,40)
for t in np.linspace(.06,.94,35):
 c=A+t*(B-A);r=38+2*np.cos(t*12);ring('Spun copper thread',c,u,v,r,r,1.9,'bobbin',paint,44)
for c,r in [(A,47),(B,60)]:
 for rr in (r,r-5):ring('Copper flange',c,u,v,rr,rr,3.1,'bobbin',seam,60)
 for a in np.arange(14)*math.tau/14:
  q=np.cos(a)*u+np.sin(a)*v;cyl('Flange spoke',c+q*25,c+q*(r-2),3.7,3.0,'bobbin',paint)
silk=waterglass('Clear rain on silken sheets',(.28,.40,.42),.18);thread=mat('Silver dripping thread',(.26,.29,.27),.33,.32)
A,B,C=map(np.array,[(132,12,-43),(457,37,18),(274,159,-4)])
def span(t,s):
 q=(1-t)*A+t*B;q[1]+=41*4*t*(1-t);q=(1-s)*q+s*C;q[2]-=12*np.sin(s*np.pi);return q
for s in [.0,.25,.53,.76]:
 ps=[span(t,s) for t in np.linspace(0,1,25)];fib('Rain web selvage',ps,[1.0 if not s else .45]*len(ps),'sheet',thread,6,1)
for i in range(18):
 t=i/17;p=[span(t,s) for s in np.linspace(0,1,11)];fib('Radial silk',p,[.7]*(len(p)-1)+[.4],'sheet',thread,6,1)
 if i<17:
  for j in range(7):
   q=[span(tt,ss) for tt,ss in [(t,j/7),((i+1)/17,j/7),((i+1)/17,(j+1)/7),(t,(j+1)/7)]];section_geom(q,[(0,1,2,3)],'sheet',silk)
 if i%2==0:
  q=span(t,.28+(i%4)*.052);ball(q,(1.2,2.4,1.1),'sheet',silk)
fib('Pendant raindrop',[C,C+[0,7,0],C+[0,13,0]],[.4,2.7,.3],'drop',silk,10,4)
finish_meshes();tests=[(k,k,'body') for ks in L for k in ks]+[(k,k,'body') for k in ['sheet','drop','bobbin']]
def inspect():return evidence(dict(liftForeleg=test_isolated([L[0][1]],'bobbin'),holdAnchorWhileSheetLifts=test_isolated(['sheet'],L[1][-1]),releaseDrop=test_isolated(['drop'],'sheet'),groundLegs=test_isolated([ks[1] for ks in L[2:]],'body')))
