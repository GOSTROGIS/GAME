exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(143,171,0),(109,264,4),(183,275,-43)],[(278,184,0),(300,272,1),(333,352,-19)]];legs=[[(166,307,0),(145,471,3),(136,569,-9)],[(242,306,10),(250,467,8),(266,555,-6)]];A,L=subject((207,308,0),(216,143,0),(224,54,0),arms,legs);bone('jaw',(196,112,6),(262,131,-18),'head');bone('teeth',(226,118,-25),(261,119,-24),'jaw');bone('bundle',(177,279,-40),(174,210,-39),A[0][-1]);setup()
garment([(213,133,2,35,23),(211,152,1,55,35),(208,185,0,65,41),(207,240,0,65,40),(209,295,1,62,39),(208,322,1,63,35)],'spine',fold=1.9)
garment([(211,292,1,61,39),(209,334,1,70,41),(205,414,3,86,46),(206,481,5,100,50)],'pelvis',(.23,5.94),fold=2,number=12,edgewear=17)
garment([(209,300,1,57,33),(208,357,3,64,36),(206,440,5,72,39)],'pelvis',fold=2.9,number=13,edgewear=7)
def pocket(cx,yy,hw,hh):
 vs=[]
 for t in np.linspace(0,1,5):
  y=yy+hh*(2*t-1);rx=np.interp(y,[292,334,414,481],[61,70,86,100]);rz=np.interp(y,[292,334,414,481],[39,41,46,50])
  for j in range(10):
   a=cx+(j/9-.5)*hw;vs.append((208+(rx+3)*np.sin(a),y,3-(rz+3+3.8*np.sin(t*np.pi))*np.cos(a)))
 section_geom(vs,[(r*10+j,r*10+j+1,(r+1)*10+j+1,(r+1)*10+j) for r in range(4) for j in range(9)],'pelvis',paint);fib('Worn pocket welt',vs[:10],[1.4]*10,'pelvis',stitch,7,2)
pocket(.63,364,.54,21);pocket(.61,414,.55,17);pocket(-1.13,356,.57,22)
for j in range(4):ring('Clerk belt',(211,287+j*4,0),(1,0,0),(0,.11,1),61,40,2.0,'spine',paint,46)
for i,p in enumerate(legs):
 fleshlimb(p,L[i],[26,19,12]);q=np.array(p[-1]);sgn=1 if i else -1;fib('Service boot',[q+[0,-15,5],q+[0,2,-4],q+[sgn*12,10,-18],q+[sgn*26,12,-29],q+[sgn*36,13,-34]],[13,17,19,15,4],L[i][-1],paint,18,4,.70)
for i,p in enumerate(arms):
 fleshlimb(p,A[i],[23,20,12]);q=np.array(p[-1]);hand(q+[0,8,-1],A[i][-1],1.65 if not i else 1.40)
 c=np.array(p[1]);a=np.array(p[0]);garment([(a[0],a[1]-16,0,19,21),(a[0],a[1]+6,0,33,30),(a[0]+(-11 if i==0 else 7),a[1]+52,0,35,34)],A[i][0],fold=1,edgewear=5)
 banded('Clerk cuff',c+(q-c)*.53,q,(21,20),A[i][-1],paint)
# Papers and the leather docket remain attached to the bent left hand.
for i in range(5):
 x=179+i*.7;y=255-i*1.8;z=-48+i*1.8;a=.20;u=np.array((np.cos(a),np.sin(a),0));v=np.array((-np.sin(a),np.cos(a),0));c=np.array((x,y,z));vs=[c+sx*31*u+sy*57*v+[0,0,sd*1] for sd in (-1,1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))];section_geom(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'bundle',paint if i in (0,4) else clay)
# The cylindrical slit physically interrupts the rounded head between its upper and lower surfaces.
headRows=[(227,51,0,5,6),(227,55,0,18,16),(227,67,0,37,28),(228,82,0,46,36),(231,96,0,50,39),(232,102,0,50,40)]
garment(headRows,'head',fold=.65,back=stitch);garment([(232,116,0,48,36),(232,127,0,45,33),(230,138,1,37,29),(226,153,1,24,20)],'jaw',fold=.82,back=stitch)
for j in range(2):
 y=102+j*14;pts=[]
 for a in np.linspace(-.32,1.40,28):pts.append((232+49*np.sin(a),y+5*np.sin(a),-39*np.cos(a)))
 fib('Carbon wicket lip',pts,[1.9]*len(pts),'head' if j==0 else 'jaw',iron,9,2)
# Wall and side cheeks arc around the cutout. A dark recessed paper strip carries 16 separate teeth.
garment([(231,98,0,49,40),(232,117,0,48,37)],'head',(1.44,5.96),fold=.45,back=stitch)
strip=[]
for a in np.linspace(-.32,1.40,30):
 x=231+44*np.sin(a);d=-28*np.cos(a);strip.extend([(x,102+5*np.sin(a),d),(x,116+5*np.sin(a),d)])
section_geom(strip,[(j,j+1,j+3,j+2) for j in range(0,len(strip)-2,2)],'head',coal)
for i,a in enumerate(np.linspace(-.27,1.35,16)):
 x=231+45*np.sin(a);y=115+5*np.sin(a);d=-32*np.cos(a);verts=[(x-1.15,y,d),(x+1.15,y,d),(x+.55,y-3.3-(i%3)*.6,d-.7),(x-.45,y-2.5,d-.8)];section_geom(verts,[(0,1,2,3)],'teeth',stitch)
for j in range(4):ring('Bandaged throat',(224,142+j*6,1),(1,.13,0),(0,.13,1),32+j*2.3,22+j,2.2,'spine',paint)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(k,k,'pelvis') for k in ('jaw','teeth','bundle','head')]
def inspect():
 b=rig.pose.bones['jaw'];b.rotation_mode='XYZ';b.rotation_euler.x=.52;dd=np.linalg.norm(coords()-rest,axis=1);teethMove=float(max(dd[gs=='teeth']));docket=float(max(dd[gs=='bundle']));assert teethMove>.04 and docket<1e-5;b.rotation_euler.x=0;coords();gap=first(239,111);lip=first(239,102);assert gap is not None and lip is not None and gap-lip>5,(gap,lip)
 return evidence(dict(slotBehindLip=gap-lip,carbonTeethCount=16,jawCarriesTeethThrough=teethMove,stillDocket=docket,independentPaperTeeth=assay(['teeth'],'head')))

