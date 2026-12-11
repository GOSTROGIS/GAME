exec(compile((w/'veil-shapes.py').read_text(encoding='utf-8-sig'),'coast','exec'))
bone('hull',(300,236,0),(440,161,0));bone('keel.ripple',(376,313,0),(418,349,0),'hull');bone('commander',(290,188,0),(282,97,0),'hull');bone('helm',(285,96,0),(277,47,0),'commander')
for i,pp in enumerate([[(244,106,-5),(226,147,-18),(207,192,-34)],[(304,115,11),(329,140,3),(370,154,-15)]]):makechain(f'arm.{i}',pp,'commander')
bone('prow',(462,143,0),(543,24,0),'hull');bone('stern',(173,213,0),(116,155,0),'hull');setup()
xx=[115,145,179,215,260,310,365,415,464,499,530,546];upper=[168,201,213,211,206,194,175,151,117,84,43,24];lower=[187,242,269,284,286,279,264,236,207,163,81,27];width=[3,16,32,42,52,57,54,48,33,20,7,1]
def ribpos(x,t,side):
 u=np.interp(x,xx,upper);l=np.interp(x,xx,lower);r=np.interp(x,xx,width);return np.array((x,(1-t)*u+t*l +side*4*np.sin(t*np.pi),side*r*(1-.87*t**2)))
for side in (-1,1):
 for t in (0,.11,.39,.76,.95):
  ps=[ribpos(x,t,side) for x in np.linspace(115,545,42)];fib('Long bowed strake',ps,[1.4+(2.5 if t<.12 else 1.1)*np.sin(i*np.pi/41) for i in range(42)],'hull',paint,8,2)
 for i,x in enumerate(np.linspace(137,525,20)):
  ps=[ribpos(x+5*np.sin(t*np.pi),t,side) for t in np.linspace(0,.97,7)];fib('Exposed bent frame',ps,[2,2.1,2,1.8,1.8,1.5,1.2],'hull',paint,8,2)
  for sign in (-1,1):
   reach=(12 if x>490 else 32)*sign;ps=[ribpos(np.clip(x+reach*t,115,545),.14+.54*t,side) for t in np.linspace(0,1,5)];fib('Fine crossing rigging',ps,[.86,.7,.69,.67,.71],'hull',rope,6,3)
  if i%3==0:
   p=ribpos(x,.06,side);shoot([p,p+[5,-8,1],p+[3,-16,0]],1.35,'hull',reef,2)
for x in np.linspace(155,501,11):
 p=ribpos(x,.07,-1);q=ribpos(x,.07,1);fib('Deck cross beam',[p,q],[2.2,2.2],'hull',heart,7,1)
for i in range(32):
 u=i/31;v=np.sin(i*2.16);d=34*np.cos(i*.71);far=i%2
 if far:pp=[(461+u*30,198-u*17,d),(443+13*u,254,d-4),(453+16*u,290,d*.9),(478+14*u,318,d*.7),(469+17*u,344,d*.7),(436+9*u,363,d*.6),(377+21*u,377,d*.5),(320+u*31,378,d*.4)]
 else:pp=[(132+u*25,221+u*27,d),(162+u*12,281+u*12,d*.94),(224+u*17,321+u*10,d*.87),(304+u*13,344+u*11,d*.79),(351+u*16,362+u*3,d*.67),(343+u*17,374,d*.51),(289+u*19,378,d*.4)]
 ps=spline(pp,6);n=len(ps);h=(2.1+1.4*u)*np.sin(np.linspace(.04,np.pi-.02,n));pts=[q+[0,-hh,0] for q,hh in zip(ps,h)]+[q+[0,hh,2] for q,hh in zip(ps,h)];section_geom(pts,[(j,j+1,n+j+1,n+j) for j in range(n-1)],'keel.ripple',glass)
 fib('Salt-edged ripple',pp,[.17]+[.52+.23*abs(v)]*(len(pp)-2)+[.12],'keel.ripple',brine,5,5)
 if i%3==0:
  for q in ps[4:-3:5]:ball(q+[rng.uniform(-2,2),rng.uniform(-1,1),0],(.67,.38,.45),'keel.ripple',shell)
for key,p in [('stern',[(183,209,0),(148,204,0),(113,174,1),(118,129,4),(146,109,4),(167,122,4),(170,139,4)]),('prow',[(463,161,0),(487,111,0),(502,74,0),(527,43,0),(548,22,0)])]:
 fib('Scalloped sea crest',p,([9,11,9,6,4,2,.2] if key=='stern' else [13,12,7,4,.14]),key,paint,12,6);shoot(p,4,key,brine,9)
for x in (190,387,475):
 p=ribpos(x,.43,-1);ball(p,(6,7,4),'hull',brine);ball(p+[0,0,-3],(2.2,2.9,1.4),'hull',glint)
ball((279,145,1),(37,60,22),'commander');ball((285,78,0),(18,25,16),'helm')
for i in range(10):
 x=252+i*6;q=(x,114,-13);fib('Ragged officers coat',[q,(x-5,158,-23),(x-12,193+i%3*4,-21)],[6,7,.7],'commander',paint,9,5)
for i,x in enumerate((266,277,289,300)):shoot([(x+7,87,0),(x+2,58,0),(x-5,41,2),(x-3,24+i*5,4)],5,'helm',paint,2)
for i,p in enumerate([[(244,106,-5),(226,147,-18),(207,192,-34)],[(304,115,11),(329,140,3),(370,154,-15)]]):limb(p,[f'arm.{i}.0',f'arm.{i}.1'],[14,9,5]);ball(p[-1],(7,6,6),f'arm.{i}.1')
ball((305,134,-21),(3.3,5,1.7),'commander',glint);finish_meshes();tests=[(n,n,'hull') for n in ('keel.ripple','commander','helm','prow','stern','arm.0.1','arm.1.1')]
def inspect():
 b=rig.pose.bones['keel.ripple'];b.location.y=.25;dd=np.linalg.norm(coords()-rest,axis=1);mv=float(max(dd[gs=='keel.ripple']));st=float(max(dd[gs=='hull']));assert mv>.24 and st<1e-5;b.location.y=0
 return evidence(dict(independentCurrentTravel=mv,riggingDrift=st,hullFrames=40,riggingLines=80,officer=independent(['helm','arm.0.1','arm.1.1'],'hull')))

