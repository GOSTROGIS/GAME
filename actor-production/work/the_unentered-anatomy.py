exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(157,199,1),(138,270,3),(121,349,-13)],[(269,193,5),(280,263,-1),(285,350,-21)]];legs=[[(173,312,0),(161,462,3),(153,585,-12)],[(248,313,9),(252,463,9),(254,595,-14)]];A,L=subject((213,306,0),(207,177,0),(207,104,0),arms,legs)
slates=[(105,211,-31,31,54,-.12),(68,143,-5,29,62,.98),(126,80,29,34,59,.48),(213,42,46,39,51,-.12),(296,77,32,35,57,-.48),(356,141,-6,28,67,-.97),(327,209,-33,31,57,.22)]
bone('orbit',(213,143,0),(213,86,0),'spine')
for i,(x,y,d,width,h,t) in enumerate(slates):bone(f'tablet.{i}',(x,y,d),(x,y-h/2,d),'orbit')
setup();outfitlegs(legs,L,[19,15,11],17)
garment([(208,186,0,25,20),(214,199,1,52,33),(213,249,1,55,32),(214,287,1,47,28),(213,309,0,47,32)],'spine',fold=2)
garment([(214,273,1,49,32),(211,330,2,57,35),(209,427,4,68,43),(216,536,6,86,46),(217,590,9,100,49)],'pelvis',fold=5,number=19,edgewear=13)
for i in range(14):
 a=.42+i*5.46/14;f=a+5.46/14+.04;extra=15*np.sin(a*3)+20*np.sin(a*5);garment([(212,232,4,52,30),(216,280,4,53,34),(217,375,5,67,43),(216,503,8,90,47),(213,584+extra,15,126,57)],'pelvis',(a,f),fold=4,number=15,edgewear=11)
# A long flat stole hangs well away from the skirt.
section_geom([(175,297,-39),(214,295,-39),(208,526,-55),(174,526,-51)],[(0,1,2,3)],'pelvis',paint)
for i in range(5):ring('Twisted black sash',(210,277+i*4,0),(1,-.10,0),(0,.12,1),49,31,2.4,'spine',paint)
for i,p in enumerate(arms):
 fleshlimb(p,A[i],[16,14,7]);q=np.array(p[-1]);hand(q+[0,7,-2],A[i][-1],1.2)
 key=A[i][-1];a=np.array(p[1]);garment([(a[0],a[1]-13,0,16,19),(a[0],a[1]+10,0,21,20),(q[0],q[1]+4,0,17,17)],key,fold=2)
 s=1 if i else -1;garment([(a[0],a[1],1,19,16),(q[0]+s*4,q[1]+9,2,21,19),(q[0]+s*6,q[1]+80,9,19,17)],key,(.82,5.53),fold=2,edgewear=17)
# A continuous hood curves behind the head opening; its two raised points part at the crown.
for i in range(28):
 a=-np.pi+math.tau*i/28;b=a+math.tau/28+.01;mid=(a+b)/2;side=abs(np.sin(mid));front=np.cos(mid);peak=103-12*side+49*max(0,front)**5+8*max(0,-front)
 rows=[(205,peak,2,34+16*side,22),(206,132,2,49,31),(208,161,3,39,31),(207,190,2,32,28),(205,212,1,27,24)]
 if -.78<front<.78:garment(rows,'head',(a,b),fold=1.6)
for s in (-1,1):
 fib('Broad turned lapel',[(207+s*36,173,-6),(205+s*36,195,-27),(203+s*26,219,-36),(194+s*14,247,-36),(188+s*3,257,-31)],[7,11,10,8,.3],'spine',paint,14,5,.47)
for i,(x,y,d,width,h,a) in enumerate(slates):
 c=np.array((x,y,d));u=norm((np.cos(a),-.10*np.sin(a),np.sin(a)));v=norm((.065*np.sin(a*2),1,.055*np.cos(a)));normal=norm(np.cross(u,v));points=[]
 for thick in (-1.9,1.9):
  for l,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:points.append(c+u*width*l/2+v*h*j/2+normal*thick)
 k=f'tablet.{i}';section_geom(points,[(0,1,2,3),(4,7,6,5)],k,paint);section_geom(points,[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k,clay)
 for sign in (-1,1):fib('Tablet incisions',[c+u*width*.18*sign-v*h*.16-normal*2.01,c+u*width*.13*sign+v*h*.07-normal*2.01],[.48,.24],k,stitch,6,2)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(f'tablet.{i}',f'tablet.{i}','pelvis') for i in range(len(slates))]+[('head','head','pelvis')]
def inspect():
 from mathutils import Matrix,Vector
 results=[]
 for i,sl in enumerate(slates):
  k=f'tablet.{i}';p=rig.pose.bones[k];mx=rig.matrix_world.copy();pivot=mx@p.head;R=Matrix.Rotation(math.pi/2-sl[-1],4,'Z');p.matrix=mx.inverted()@Matrix.Translation(pivot)@R@Matrix.Translation(-pivot)@mx@p.matrix
  v=coords();ratio=float(np.ptp(v[gs==k,0])/np.ptp(rest[gs==k,0]));still=float(max(np.linalg.norm(v-rest,axis=1)[gs==f'tablet.{(i+1)%7}']));assert ratio<.53 and still<1e-5,(k,ratio,still);results.append(round(ratio,4));p.matrix_basis=Matrix.Identity(4);coords()
 good=sum(first(x,y) is None for x in (201,204,209,213,218) for y in (107,114,122));assert good>=8,good
 return evidence(dict(sevenEdgeOnProjectedWidths=results,clearHoodSightlines=good,tabletThicknessPixels=3.8))

