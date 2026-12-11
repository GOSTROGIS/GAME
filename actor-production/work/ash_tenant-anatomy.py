exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'tailor','exec'))
arms=[[(158,118,5),(128,210,-1),(88,297,-16)],[(275,114,7),(299,210,3),(326,295,-11)]];legs=[[(170,350,0),(155,449,-7),(147,580,-9)],[(239,352,8),(247,459,-1),(255,595,-3)]];A,L=subject((207,345,0),(206,98,0),(188,37,-6),arms,legs)
bone('door',(231,324,-26),(231,162,-26),'spine');bone('latch',(218,246,-26),(201,246,-26),'door');setup()
# Open front sector, thick masonry reveals and a black back wall 48 reference pixels behind the sill.
garment([(212,91,6,35,25),(216,112,5,62,34),(216,146,5,64,37),(211,213,6,55,35),(211,300,6,53,33),(207,339,6,50,31)],'spine',(.63,5.64),fold=2.4)
arch=[(177,331),(177,167)]+[(204+27*np.cos(a),163-36*np.sin(a)) for a in np.linspace(np.pi,0,20)]+[(231,331)]
for j,(a,b) in enumerate(zip(arch,arch[1:])):
 x,y=a;u,v=b;w0=6 if j not in (0,len(arch)-2) else 7;d=-32;fib('Clay frame',[(x,y,d),(u,v,d)],[w0,w0],'spine',paint,12,2,.89,.06);section_geom([(x,y,-31),(u,v,-31),(u,v,15),(x,y,15)],[(0,1,2,3)],'spine',coal)
section_geom([(x,y,16) for x,y in arch],[tuple(range(len(arch)))],'spine',coal);box((204,333,-7),(32,5,23),'spine',paint)
# The leaf is nearly edge-on at rest, as in the illustration, and pivots from a real hinge.
vs=[(x,y,z) for y in (161,329) for x,z in ((230,-27),(212,-53),(214,-55),(232,-29))];section_geom(vs,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'door',paint)
for y in (175,308):cyl('Hinge',(230,y-5,-27),(230,y+5,-27),3,3,'spine',iron)
fib('Bent handle',[(222,247,-41),(217,247,-48),(211,249,-55),(208,249,-57)],[2.0,1.7,1.5,1.8],'latch',iron,9,3)
garment([(195,34,-4,8,9),(196,40,-5,17,18),(196,57,-8,23,22),(196,79,-11,21,20),(195,99,-12,12,14)],'head',face=True,fold=.9,back=stitch)
for i,p in enumerate(arms):fleshlimb(p,A[i],[15,15,8]);hand(np.array(p[-1])+[0,11,-2],A[i][-1],1.45,(-1,1)[i])
outfitlegs(legs,L,[21,16,8],17)
garment([(205,336,2,47,30),(205,360,3,51,33),(210,419,5,43,29),(203,502,9,17,19)],'pelvis',(.43,5.82),fold=4,edgewear=33)
for i,(x,y) in enumerate([(152,133),(282,144),(151,257),(272,247),(148,356),(258,353),(272,89)]):
 tag(x,y,-19,12 if i!=6 else 16,25 if i!=6 else 19,'spine' if i<4 or i==6 else 'pelvis')
for j in range(11):
 a=j*math.tau/11
 x=207+44*np.sin(a);z=5-28*np.cos(a)
 fib('Ash coat fringe',[(x,324,z),(x+3,353,z+1),(x+4,383+j%4*15,z+2)],[4.6,4.2,.19],'pelvis',paint,7,4)
for j in range(5):ring('Gathered hood',(213,91+j*4,1),(1,0,0),(0,.44,1),25+j*3,19+j*2,2.8,'spine',paint,34)
for i,q in enumerate((arms[0][0],arms[1][0])):ball(q,(16,21,18),A[i][0],paint)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(n,n,'pelvis') for n in ('door','latch','head')]
def inspect():
 latch=assay(['latch'],'spine');q=rig.pose.bones['door'];q.rotation_mode='XYZ';q.rotation_euler.y=1.0;dd=np.linalg.norm(coords()-rest,axis=1);swing=float(max(dd[gs=='door']));drift=float(max(dd[gs=='spine']));assert swing>.06 and drift<1e-5;q.rotation_euler.y=0;coords()
 a=first(204,220);b=first(176,220);assert a is not None and b is not None and a-b>25,(a,b)
 return evidence(dict(hingeSwing=swing,latchLift=latch,recessDepth=a-b,stationaryJamb=drift))

