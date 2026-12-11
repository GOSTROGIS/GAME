exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(169,155,0),(134,226,2),(95,314,-30)],[(268,148,0),(281,231,3),(300,319,-31)]];legs=[[(184,298,0),(180,432,2),(173,574,-5)],[(227,294,8),(234,447,5),(251,600,-7)]];A,L=subject((211,294,0),(219,110,0),(267,32,12),arms,legs)
stamps=[[(112,271,-19),(119,240,-33)],[(104,283,-24),(86,270,-43)],[(95,296,-27),(66,310,-46)],[(290,268,-22),(296,267,-48)],[(299,287,-22),(329,273,-43)],[(301,311,-30),(347,308,-46)]]
for i,(a,b) in enumerate(stamps):bone(f'seal.{i}',a,b,A[i//3][-1])
setup();garment([(214,112,0,25,22),(217,129,0,49,33),(218,161,1,57,38),(211,214,0,47,35),(201,258,1,45,33),(200,302,1,49,35)],'spine',fold=1.9)
garment([(202,254,0,45,33),(203,305,2,54,37),(206,368,2,66,39),(207,441,4,79,42),(210,498,7,97,46)],'pelvis',(.22,5.99),fold=3.4,edgewear=25)
for i in range(16):
 a=.23+i*5.76/16;le=502+60*(.5+.5*np.sin(a*3+.4))+30*np.sin(a*9)
 garment([(208,419,4,75,40),(210,478,8,93,46),(214,le,10,110,52)],'pelvis',(a,a+.37),fold=2.2,edgewear=11)
for i in range(7):ball((180+i*2,167+i*24,-34),(3.1,4,2.8),'spine',iron)
for i,s in enumerate((-1,1)):
 fib('Heavy folded lapel',[(221+s*18,106,-1),(213+s*30,127,-16),(205+s*31,149,-26),(196+s*20,190,-34),(194+s*15,205,-36)],[4,9,11,7,.3],'spine',paint,12,5,.46)
 fleshlimb(arms[i],A[i],[18,17,9]);q=np.array(arms[i][-1]);hand(q+[0,10,-3],A[i][-1],1.7,s)
 for j in range(3):
  c=q+[0,-18-j*12,0];ring('Sleeve binding',c,(1,0,0),(0,.29,1),13+j*2,10+j,2,A[i][-1],paint,25)
for i,(a,b) in enumerate(stamps):
 a,b=np.array(a),np.array(b);v=b-a;ax=norm(v);u=norm(np.cross(ax,[0,1,0]));v1=np.cross(ax,u);k=f'seal.{i}';banded('Finger stamp',a,b-.15*v,(5,4.1),k);cyl('Flared seal face',b-.18*v,b,6.7,9.4,k,paint);ring('Seal border',b+ax*.6,u,v1,8.4,8.4,.8,k,edge,28)
 for j in range(3):
  c=b+ax*1.0+(j-1)*2*u;fib('Individual notarial seal',[c-v1*(3+j*.5),c+u*1.4+v1,c+v1*3],[.49,.63,.45],k,iron,5,2)
s=np.array((211,91,-16));e=np.array((270,38,17));axis=norm(e-s);u=norm(np.cross(axis,[0,0,1]));v=np.cross(axis,u)
# The muzzle has a rolled oval lip and a dark lining, rather than a closed cap.
for j in range(56):
 a=j*math.tau/56;t=(j+1)*math.tau/56;ps=[c+r*(u*np.cos(h)+v*.84*np.sin(h)) for c,r in ((s,24),(s+(e-s)*.38,23),(e,25)) for h in (a,t)];section_geom(ps,[(0,1,3,2),(2,3,5,4)],'head',paint)
ring('Hood front lip',s,u,v,24,20,2.2,'head',paint,54);ring('Closed back hem',e,u,v,25,21,2,'head',paint,54);cyl('Recessed lining',s+axis*13,s+axis*15,19,20,'head',coal);cyl('Helmet crown',e-axis*2,e+axis*2,24,23,'head',paint)
for i,p in enumerate(legs):
 fleshlimb(p,L[i],[20,17,12]);q=np.array(p[-1]);fib('Long ash-black boot',[q+[0,-23,7],q+[0,0,1],q+[-11,9,-15],q+[-29,14,-26],q+[-43,16,-31]],[14,18,17,13,3],L[i][-1],paint,16,6,.67)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(f'seal.{i}',f'seal.{i}','pelvis') for i in range(6)]+[('head','head','pelvis')]
def inspect():
 records=[]
 for i in range(6):
  k=f'seal.{i}';b=rig.pose.bones[k];b.rotation_mode='XYZ';b.rotation_euler.y=1.0;d=np.linalg.norm(coords()-rest,axis=1);turn=float(max(d[gs==k]));st=max(float(max(d[gs==f'seal.{j}'])) for j in range(6) if j!=i);assert turn>.02 and st<1e-5;records.append([turn,st]);b.rotation_euler.y=0
 return evidence(dict(independentSealRotations=records,numberOfSeparateDies=6,rotatableCowl=assay(['head'],'pelvis')))
