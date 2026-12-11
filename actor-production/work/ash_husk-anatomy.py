exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(155,145,3),(131,244,-6),(115,335,-22)],[(273,142,2),(296,240,-4),(285,336,-22)]];legs=[[(177,267,6),(164,433,4),(154,571,-8)],[(246,267,6),(251,435,9),(264,594,-11)]];A,L=subject((211,268,0),(205,111,0),(198,37,-4),arms,legs);bone('tablet',(207,162,-40),(206,208,-40),'spine');setup()
garment([(211,104,0,23,19),(212,125,2,51,32),(215,150,2,62,39),(214,205,0,56,36),(211,241,0,49,29),(210,270,0,51,32)],'spine',fold=2)
garment([(211,245,0,48,29),(210,306,0,56,33),(212,395,3,65,38),(211,473,4,72,42),(211,496,5,74,43)],'pelvis',fold=4,number=17,edgewear=17)
garment([(213,242,0,50,33),(212,320,0,60,35),(211,440,4,73,41),(213,548,7,83,45)],'pelvis',(.47,5.82),fold=4.6,edgewear=24)
garment([(201,33,-2,8,8),(200,40,-3,21,19),(199,55,-5,27,23),(199,78,-6,27,25),(197,96,-6,21,20),(198,111,-3,13,13)],'head',fold=.43,face=True,back=stitch)
for i in range(4):ring('Funeral collar',(205,108+i*5,2),(1,0,0),(0,.31,1),26+i*3,17+i*2,2.5,'spine',paint)
tag(206,183,-40,73,66,'tablet')
for i,(p,bs) in enumerate(zip(arms,A)):
 s=(-1,1)[i];a=np.array(p[0]);e=np.array(p[1]);q=np.array(p[-1]);garment([(a[0],a[1]-15,0,16,17),(a[0]+s*4,a[1]+4,0,26,25),(e[0],e[1]+2,-3,21,21)],bs[0],fold=2.3)
 # The sleeve has an asymmetric hanging back while the hand escapes through a high forward cuff.
 rows=[(e[0],e[1]-6,-3,22,23),(q[0]-s*3,294,-5,23,24),(q[0]+s*4,332,-3,27,28)]
 garment(rows,bs[1],fold=2.5)
 for j in range(18):
  theta=np.pi*.30+j*(math.tau-np.pi*.6)/18;phi=theta+(math.tau-np.pi*.6)/18+.014;le=42+65*(.5-.5*np.cos(theta))+13*np.sin(theta*3)
  garment([rows[-1],(q[0]+s*8,351,-1,30,32),(q[0]+s*15,332+le,6,34,34)],bs[1],(theta,phi),fold=1.2,edgewear=7)
 hand(q+[0,15,-11],bs[-1],1.2,s)
outfitlegs(legs,L,[16,13,10],17);finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[('head','head','pelvis'),('tablet','tablet','pelvis')]
def inspect():return evidence(dict(flurryAndElbowTravel=assay([n for bs in A for n in bs],'tablet'),fixedHemDuringInwardCuff=assay([bs[-1] for bs in A],'pelvis'),distinctSleeves=2))
