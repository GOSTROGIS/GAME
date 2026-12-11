exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(155,164,1),(139,251,-7),(127,338,-20)],[(274,155,4),(264,245,-3),(250,333,-22)]];legs=[[(179,281,3),(164,450,7),(154,596,-5)],[(245,281,9),(251,453,9),(253,603,-9)]]
A,L=subject((209,283,0),(215,112,0),(211,36,0),arms,legs);bone('veil.L',(210,47,-15),(179,157,-29),'head');bone('veil.R',(212,47,-15),(199,165,-37),'head');bone('tag',(179,191,-45),(172,240,-46),'spine');setup();outfitlegs(legs,L,[16,13,10],18)
garment([(210,115,0,35,24),(215,143,1,57,34),(210,220,1,56,34),(207,282,1,54,31)],'spine',fold=2.2)
garment([(209,251,3,49,27),(211,320,4,61,37),(214,453,6,74,44),(219,531,8,76,49)],'pelvis',fold=6,number=17,edgewear=34)
for j in range(12):
 a=.16+j*math.tau/12;end=a+math.tau/12+.07;le=530+60*(1-np.cos(a))*.5+25*np.sin(a*2);garment([(211,218,2,52,30),(215,292,4,61,39),(216,373,5,69,43),(217,le-42,7,88,47),(222,le,10,94,55)],'pelvis',(a,end),fold=5,number=15,edgewear=17)
for i,p in enumerate(arms):fleshlimb(p,A[i],[16,15,8]);hand(np.array(p[-1])+[0,9,-1],A[i][-1],1.24)
# Shoulder mantle hangs diagonal from the right upper arm down across the left sternum.
mantleRows=[(213,103,2,27,20),(218,123,0,54,32),(222,146,0,65,40),(222,171,0,75,42)]
for j in range(22):
 a=-np.pi+j*math.tau/22;k=a+math.tau/22+.015;extra=52*(1-np.sin((a+k)/2))*.5;rr=mantleRows+[(218,192+extra,1,82,43)]
 garment(rr,'spine',(a,k),fold=1.9,number=13,edgewear=5)
hood=[(212,30,2,5,6),(212,35,2,17,14),(213,50,1,26,21),(212,75,1,31,25),(210,106,1,35,27),(205,128,1,40,31),(198,151,-2,34,30),(182,171,-11,10,16)]
garment(hood,'head',(.85,5.48),fold=2.5,number=11)
for s,key in [(-1,'veil.L'),(1,'veil.R')]:
 bounds=(-.94,.08) if s<0 else (-.06,.93)
 garment([(cx,yy,dd-2.2,rx,rz) for cx,yy,dd,rx,rz in hood],key,bounds,fold=2.1,number=9,edgewear=4)
for side in (-1,1):
 fib('Clay tag lanyard',[(201+side*16,138,-26),(189+side*13,162,-38),(177+side*8,193,-43)],[1.2,1.0,1.2],'spine',stitch,7,4)
tag(175,216,-47,28,60,'tag');finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(n,n,'pelvis') for n in ['veil.L','veil.R','tag']]
def inspect():
 mv=assay(['veil.L','veil.R'],'tag');b=rig.pose.bones['veil.L'];b.rotation_mode='XYZ';b.rotation_euler.z=.48;dd=np.linalg.norm(coords()-rest,axis=1);other=float(max(dd[gs=='veil.R']));assert other<1e-5;b.rotation_euler.z=0
 return evidence(dict(veilFoldParting=mv,oppositeFoldDrift=other,independentTablet=True))
