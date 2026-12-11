exec(compile((w/'veil-shapes.py').read_text(encoding='utf-8-sig'),'coast','exec'))
bone('court',(215,500,10),(215,367,12));bone('judge',(214,387,-10),(216,270,-9),'court');bone('mask',(215,270,-9),(214,213,-10),'judge');bone('charge',(214,495,-45),(215,468,-45),'court')
P=[(215,430,18),(332,402,39),(352,458,37),(320,524,39),(215,562,30),(126,514,34),(85,457,32),(100,408,36)]
for i,(x,y,r) in enumerate(P):
 bone(f'cup.{i}',(x,y,0),(x,y-15,-20),'court');bone(f'valve.{i}',(x,y,-32),(x,y-18,-52),f'cup.{i}')
arms=[[(180,285,-8),(167,313,-18),(167,339,-35)],[(250,285,-8),(263,313,-18),(261,339,-35)]]
L=[makechain(f'hand.{i}',p,'judge') for i,p in enumerate(arms)];setup()
# Reticulate coral courthouse, without a solid back wall.
for i in range(8):
 yy=115+i*33;wide=63+i*7
 for side in (-1,1):
  path=[(215,yy-88,32),(215+side*wide*.40,yy-40,33),(215+side*wide,yy+3,29),(215+side*wide*1.10,yy+40,22)]
  shoot(path,4.7 if i<3 else 5.6,'court',paint,6)
  x=215+side*wide;shoot([(x,yy+7,26),(x+side*14,yy-11,17),(x+side*16,yy-28,13),(x+side*12,yy-39,11)],3.7,'court',reef,4)
for s in (-1,1):
 for i in range(8):
  x=215+s*(46+11*i);endY=108+i*32;shoot([(x+s*5,416,31),(x+s*7,306+i*8,23),(x+s*10,202+i*17,17),(x,endY,13)],6.0 if i>3 else 4.5,'court',paint,7)
 for i in range(4):shoot([(215+s*(122+i*6),443+i*30,18),(215+s*(151+i*5),413+i*26,13),(215+s*(153+i*7),381+i*31,6)],4,'court',paint,5)
for i in range(70):
 t=i*math.tau/70;c=(215+154*np.cos(t),486+101*np.sin(t),11+9*np.sin(t*3));ball(c,(12+3*np.sin(t),12,14),'court',paint)
# The reef has a broad supporting foot and banks of barnacles behind each voting mouth.
for i in range(40):
 a=i*math.tau/40;r=1+.06*np.sin(i*2.3)
 p=np.array((214+120*r*np.cos(a),486+80*r*np.sin(a),15+16*np.sin(a*2.1)))
 ball(p,(26+6*np.cos(a*3),24,28),'court',paint)
 for j in range(3):
  q=p+[11*np.cos(j*2+i),-12+8*j,-25-3*np.cos(j+i)];ring('Calcified barnacle',q,(1,0,0),(0,1,.15),3.9+j*.8,4+j*.6,1.0,'court',shell,12)
for s in (-1,1):
 for i in range(5):
  base=np.array((215+s*(57+i*13),433+i*8,48));shoot([base,base+[s*11,-70,5],base+[s*6,-148,9],base+[-s*21,-247+i*12,2]],6.5,'court',paint,8)
for i,(x,y,r) in enumerate(P):
 bind=f'cup.{i}';bb=f'valve.{i}';c=np.array((x,y,-34));u=np.array((1,0,0));v=norm((0,.90,-.43));ax=norm(np.cross(u,v));N=30;rows=[(.31,18),(.8,13),(1.08,2),(.95,-11),(.75,-14),(.60,0),(.22,11)]
 vs=[c+r*rr*(u*np.cos(t)+v*np.sin(t))+ax*d for rr,d in rows for t in np.arange(N)*math.tau/N];section_geom(vs,[(h*N+j,h*N+(j+1)%N,(h+1)*N+(j+1)%N,(h+1)*N+j) for h in range(len(rows)-1) for j in range(N)],bind,paint)
 for t in np.arange(18)*math.tau/18:
  dv=u*np.cos(t)+v*np.sin(t);q=c+dv*r*.91-ax*10;ball(q,(1.8,2.5,2),bind,reef)
 for j in range(8):
  a=j*math.tau/8;spread=math.pi/8
  # Opening the valve uses the local scale control; petals are geometry, independent of the attached tube.
  vs=[c+r*.73*(u*np.cos(a+s*spread)+v*np.sin(a+s*spread))-ax*9 for s in (-1,0,1)]
  inner=r*(.1 if i in (0,4,7) else .35);vs+= [c+inner*(u*np.cos(a+s*.25)+v*np.sin(a+s*.25))+ax*2 for s in (1,-1)]
  section_geom(vs,[(0,1,2,3,4)],bb,reef if i!=7 else shell)
# Robed amphibious judge with tapered facial carapace, forearms and five separated fingers.
ball((214,319,3),(31,47,24),'judge');ball((214,256,-14),(22,24,17),'mask');fib('Judicial crest',[(214,270,-25),(214,249,-31),(214,224,-21),(214,199,-11)],[6,21,13,.2],'mask',paint,16,5,.65)
for side in (-1,1):
 ball((214+side*11,260,-29),(4,2.6,2),'mask',brine)
 for j in range(5):
  q=(214+side*(8+j*5),310,-13+j*3);fib('Torn robe',[q,(q[0]+side*5,360,-10),(q[0]+side*12,409-j*2,-15)],[7,7.5,.25],'judge',paint,9,5)
for i,(p,bs) in enumerate(zip(arms,L)):
 limb(p,bs,[12,8,6]);q=np.array(p[-1]);ball(q,(7,8,5),bs[-1])
 for j in range(5):
  x=(j-2)*2.6;fib('Clerk finger',[q+[x,2,0],q+[x*1.25,9,-3],q+[x*1.32,13-abs(j-2),-2]],[1.6,1.2,.25],bs[-1],paint,6,4)
fib('Charge stem',[(215,530,10),(215,514,-8),(214,495,-29)],[12,8,9],'charge',paint,12,5);ball((214,495,-34),(21,23,17),'charge',brine);ball((214,494,-47),(9,10,6),'charge',glint)
finish_meshes();tests=[(n,n,'court') for n in ['judge','mask','charge']+[f'valve.{i}' for i in range(8)]+[n for bs in L for n in bs]]
def inspect():
 aperture=[]
 for i in range(8):
  key=f'valve.{i}';b=rig.pose.bones[key];b.scale=(.43,.55,.43);d=np.linalg.norm(coords()-rest,axis=1);mv=float(max(d[gs==key]));other=float(max(d[gs==f'valve.{(i+1)%8}']));assert mv>.025 and other<1e-5;aperture.append(round(mv,5));b.scale=(1,1,1)
 return evidence(dict(clockwiseOpeningStrokes=aperture,independentJudgeAndCharge=independent(['judge','mask','charge'],'court'),countOfValves=8))

