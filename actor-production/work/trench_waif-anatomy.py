exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
bone('waist',(209,378,0),(210,320,0));bone('trench',(208,342,0),(210,171,3),'waist');bone('helmet',(217,174,0),(216,113,0),'trench');arms=[[(135,186,5),(104,277,1),(81,354,-17)],[(298,191,7),(345,266,15),(333,396,-18)]];legs=[[(171,386,2),(153,453,0),(138,514,-16)],[(254,385,9),(273,464,1),(285,536,-15)]]
A=[makechain(f'arm.{i}',p,'trench') for i,p in enumerate(arms)];L=[makechain(f'leg.{i}',p,'waist') for i,p in enumerate(legs)];bone('spade',arms[0][-1],(58,508,-23),A[0][-1])
for i in range(5):bone(f'march.{i}',(166+i*15,306-i%2*6,-4),(166+i*15,290-i%2*6,-4),'trench')
setup()
regions=[('helmet',[(163,119),(191,103),(247,102),(276,120),(277,152),(260,178),(164,176),(152,160)])]
for i,p in enumerate(arms):
 r=20 if i==0 else 28;regions.extend([(A[i][0],ellregion(p[0][0],p[0][1],r,r*.9)),(A[i][-1],ellregion(p[-1][0],p[-1][1]-15,r*.76,26))])
for i,p in enumerate(legs):regions.append((L[i][-1],ellregion(p[-1][0],p[-1][1],39,39)))
def select(x,y,z):
 a=np.full(len(x),'',dtype='U20')
 for n,poly in regions:a[inside(x,y,poly)&(z<14)]=n
 return a
def fit(k,p):
 if k=='helmet':cx,rad,depth,base=216,60,47,0
 elif 'arm' in k:
  i=int(k.split('.')[1]);j=int(k.split('.')[2]);q=arms[i][0 if j==0 else -1];cx=q[0];rad=24;depth=17;base=q[2]
 else:
  i=int(k.split('.')[1]);q=legs[i][-1];cx=q[0];rad=42;depth=34;base=q[2]-5
 p[:,2]=base-depth*np.sqrt(np.maximum(.11,1-((p[:,0]-cx)/rad)**2))-np.clip((np.median(p[:,2])-p[:,2])*.16,0,8);return p
saved=salvage((34,102,404,572),select,fit)
# Heavy but hollow trench case: real floor, stepped timber walls, roof and dark rear wall.
box((207,341,-2),(70,10,37),'trench',paint);box((207,248,33),(54,76,5),'trench',coal);box((207,178,-2),(59,5,35),'trench',iron)
for i,s in enumerate((-1,1)):
 cx=207+s*56
 for j in range(6):box((cx,195+j*24,0),(6+abs(2-j),11,35),'trench',paint)
 for dep in (-36,14):banded('Shoring upright',(cx+s*13,333,dep),(cx-s*8,181,dep),(6.5,5.5),'trench')
 for y in (214,258,298):box((cx, y,-1),(8,3,37),'trench',iron)
for j in range(8):box((208,318-j*1.8,-23+j*6),(49,1.7,3.4),'trench',paint)
for i in range(5):
 x=166+i*15;y=306-i%2*6;d=-6+i%2*8;key=f'march.{i}';ball((x,y-13,d),(2.2,2.2,1.8),key,iron);fib('Marching torso',[(x,y-11,d),(x+1,y-6,d)],[2.7,2],key,coal,8,2)
 for s in (-1,1):
  fib('Marching leg',[(x,y-6,d),(x+s*2.1,y-3,d),(x+s*3.9,y,d)],[1.2,1,.5],key,iron,7,2);fib('Marching arm',[(x,y-10,d),(x+s*1.4,y-8,d),(x+s*3,y-9,d)],[1,.85,.4],key,iron,7,2)
banded('Helmet crown',(216,122,0),(216,171,0),(49,53),'helmet');ball((216,123,0),(50,19,41),'helmet',paint);ring('Helmet brim',(216,165,0),(1,0,0),(0,.14,1),56,45,4.3,'helmet',paint)
box((209,371,0),(66,22,36),'waist',paint)
for i,p in enumerate(arms):armored(p,A[i],[19 if i==0 else 26,15 if i==0 else 20]);grip(p[-1],A[i][-1])
for i,p in enumerate(legs):
 armored(p,L[i],[25,25]);q=np.array(p[-1]);ball(q+[0,2,-9],(36,25,35),L[i][-1],paint);box(q+[0,13,-9],(33,6,27),L[i][-1],paint)
banded('Bedroll drum',(364,288,4),(380,294,39),(23,23),A[1][0]);ring('Coiled bedroll end',(365,289,-2),(1,0,0),(0,1,0),18,19,2.6,A[1][0],paint,38)
cyl('Spade haft',(83,334,-18),(62,495,-24),3.7,4.3,'spade',heart);pg=[(46,475,-24),(86,481,-22),(74,521,-27),(49,547,-30),(35,529,-27),(35,506,-24)];c=(60,506,-31);section_geom(pg+[c],[(j,(j+1)%len(pg),len(pg)) for j in range(len(pg))],'spade',paint)
# Spare planks, bedroll and two canvas panniers fasten to the outside of the excavated chest.
for j in range(8):
 y=183+j*18.2;box((208,y,39),(54+j%3,8.4,3),'trench',paint)
 for side in (-1,1):ball((208+side*45,y,43),(2,1.6,1.4),'trench',iron)
for sx in (-1,1):
 x=208+sx*36;box((x,263,47),(22,30,9),'trench',paint);box((x,247,57),(23,9,2.7),'trench',paint)
 for j in (-1,1):fib('Rucksack attachment strap',[(x+j*14,188,40),(x+j*14,224,48),(x+j*14,255,58),(x+j*14,312,46)],[2.5,3.1,3.4,2.6],'trench',stitch,8,4)
for j in range(10):
 y=191+j*12.6;x=206+7*np.sin(j*1.3);fib('Far trench timbers',[(x-44,y+2,26),(x-5,y+4,29),(x+42,y,26)],[1.1,1.6,.9],'trench',stitch,8,3)
for j in range(7):
 x=149+j*19;d=-27-(1-abs(j-3)/3)*7;box((x,366+j%2*5,d),(7.6,17+j%3*2,6),'waist',paint);box((x,356+j%2*5,d-5),(8,4.7,2),'waist',iron)
finish_meshes();tests=[(n,n,'waist') for bs in A+L for n in bs]+[(k,k,'waist') for k in ['spade','helmet']+[f'march.{i}' for i in range(5)]]
def inspect():
 a=first(204,232);b=first(151,233);assert a is not None and b is not None and a-b>30,(a,b)
 motions=[]
 for i in range(5):
  k=f'march.{i}';p=rig.pose.bones[k];p.location.x=.033;d=np.linalg.norm(coords()-rest,axis=1);mv=float(max(d[gs==k]));still=float(max(d[gs=='trench']));assert mv>.03 and still<1e-5;motions.append(mv);p.location.x=0
 return evidence(dict(originalArmor=saved,cavityDepth=a-b,independentMarchers=motions,separateSpade=assay(['spade'],'trench')))

