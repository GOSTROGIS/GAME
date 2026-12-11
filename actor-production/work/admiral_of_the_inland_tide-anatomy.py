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
for i in range(13):
 side=(-1)**i;depth=side*(5+3*i);xs=np.linspace(134+i*2,508-i*.5,55);ps=[ribpos(x,.81,side)+[0,8,0] for x in xs];qs=[]
 for j,q in enumerate(ps):
  f=j/(len(ps)-1);h=(35+86*np.sin(f*np.pi)**1.4)*np.sin(f*np.pi)**.4;qs.append(q+[32*np.sin(f*1.8*np.pi)+28,-h*.03+h,depth*.55])
 # Curved, partial ribbons with open intervals through the current.
 pts=[q+[0,-2.1,0] for q in qs]+[q+[0,2.6,1.7] for q in qs];section_geom(pts,[(j,j+1,55+j+1,55+j) for j in range(54)],'keel.ripple',glass)
 fib('Crest strand',qs,[.35+.45*np.sin(j*np.pi/54) for j in range(55)],'keel.ripple',brine,6,1)
for i in range(22):
 x=142+i*16;p=ribpos(x,.86,(-1)**i);end=np.array((304+65*np.sin(i*.22),376-10*np.cos(i*.2),p[2]*.42));points=[p,p+[(-1 if i<12 else -2)*10,29,3],(p+end)*.5+[(-25 if i<12 else -37),16,0],end+[31,-12,1],end];fib('Sweep of the wave',points,[1.6,3.7,5.5,3.4,.15],'keel.ripple',glass,8,5)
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
