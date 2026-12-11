exec(compile((w/'census-feathers.py').read_text(),'census plumage','exec'))
bone('body',(238,228,1),(334,169,0));bone('neck',(329,172,1),(328,64,-2),'body');bone('head',(325,57,-1),(374,40,-3),'neck');bone('beak',(371,43,-4),(471,87,-8),'head')
legs=[[(251,268,-8),(231,341,-16),(204,449,-26),(201,482,-29)],[(298,263,18),(292,337,27),(319,440,33),(330,469,36)]];L=[makechain(f'leg.{i}',p,'body') for i,p in enumerate(legs)]
wings=[[(296,167,-14),(202,116,-46),(151,105,-69)],[(331,179,23),(409,143,57),(439,190,78)]];K=[makechain(f'folio.{i}',p,'body') for i,p in enumerate(wings)]
bone('train',(242,229,11),(149,425,32),'body');setup()
muscle([(170,318,8),(204,270,6),(235,231,3),(275,205,2),(310,187,1),(336,162,0)],[(5,5),(22,18),(31,24),(43,31),(35,26),(18,15)],'body',hair=180,N=30)
muscle([(329,189,1),(349,158,3),(363,119,4),(350,91,2),(322,69,-1),(322,52,-2),(342,39,-3)],[(21,16),(21,16),(14,14),(12,11),(14,10),(11,10),(9,9)],'neck',hair=180)
muscle([(316,46,0),(330,36,-1),(346,34,-2),(364,37,-3),(377,43,-3)],[(5,7),(10,10),(12,12),(8,9),(3.8,4)],'head',hair=85);eye((366,39,-12),3.5,'head',True);eye((365,38,5),3.1,'head',True)
for j in range(17):
 q=np.array([347+j*.65,31+(j%4),-4+(j-8)*.68]);ps=[q,q+[-31,-11+j%5,0],q+[-54,-19+(j%3)*13,2],q+[-75,-16+(j%6)*13,5],q+[-91-j*2,-6+(j%7)*13,10]];fib('Slender occipital plume',ps,[2.4,2.15,1.65,1.05,.08],'head',paint,7,4,.67)
fib('Long upper mandible',[(371,42,-4),(392,51,-4),(428,67,-6),(474,88,-8)],[4.4,3.8,2.4,.08],'beak',paint,13,5,.77);fib('Lower mandible',[(372,45,-4),(398,56,-4),(431,69,-6),(465,85,-8)],[2.7,2.5,1.3,.1],'beak',brassPatina,8,4,.8)
for i,p in enumerate(legs):
 for j,(a,b,k) in enumerate(zip(p,p[1:],L[i])):
  fib('Scaled wading leg',[a,b],[6.4-j,4.6-j*.40],k,paint,12,3);q=np.array(a);v=np.array(b)-q
  for t in np.linspace(.14,.94,10):c=q+t*v;cyl('Annular scute',c,c+v*.022,4.9-j*.1,5.1-j*.24,k,paint,11)
 birdfeet(p[-1],L[i][-1],1.22,True)
for i,(ps,bs) in enumerate(zip(wings,K)):
 for a,b,k in zip(ps,ps[1:],bs):fib('Articulated wing spars',[a,b],[13,7],k,paint,16,4)
for j in range(14):
 t=j/13
 if t<.40: tip=(10-4*t,144+t*230,-91+t*7)
 elif t<.72: tip=(5+(t-.4)*39,244+(t-.4)*327,-90+t*4)
 else:tip=(17+(t-.72)*169,350+(t-.72)*125,-89+t*5)
 root=(130+75*t,82+64*t,-64+t*22);quill(root,tip,16+t*5,K[0][1],curve=-9)
for j in range(15):
 t=j/14;quill((197+56*t,108+46*t,-49),(58+130*t,164+121*t,-78),14,K[0][0],curve=-12)
for j in range(17):
 t=j/16;quill((413-11*t,147+36*t,65),(456-95*t,229+175*t,77+15*t),13+4*t,K[1][1],curve=10)
for j in range(10):
 t=j/9;quill((344+51*t,177-28*t,36),(349+81*t,283-64*t,64+5*t),13,K[1][0],curve=6)
for j in range(17):
 t=j/16;quill((257+33*t,177+26*t,15),(126+38*t,395+48*np.sin(t*2),29),9.5,'train',curve=-7)
for j in range(18):
 t=j/17;quill((332+29*t,153-28*t,-19),(258+89*t,277+34*np.sin(t*3),-25-6*t),5.8,'body',curve=-6)
finish_meshes();tests=[(k,k,'body') for ks in L+K for k in ks]+[(k,k,'body') for k in ['train','neck','head','beak']]
def inspect():
 fold=[]
 for i in [0,1]:
  k=K[i][0];b=rig.pose.bones[k];b.rotation_mode='XYZ';b.rotation_euler.x=.64;delta=np.linalg.norm(coords()-rest,axis=1);travel=float(max(delta[gs==K[i][1]]));other=float(max(delta[gs==K[1-i][1]]));eyeDrift=float(max(delta[gs=='head']));assert travel>.17 and other<1e-5 and eyeDrift<1e-5;fold.append(round(travel,5));b.rotation_euler.x=0
 return evidence(dict(alternatingVellumLaneFolds=fold,independentEyeTurn=test_isolated(['head'],'body'),walkingSealFeet=test_isolated([ks[1] for ks in L],'body')))
