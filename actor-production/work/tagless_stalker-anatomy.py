exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(99,209,0),(80,277,0),(59,359,-16)],[(172,205,3),(191,274,4),(204,352,-9)]];legs=[[(109,320,1),(108,441,2),(110,557,-10)],[(155,319,7),(164,456,1),(175,576,-12)]];A,L=subject((132,314,0),(129,174,0),(128,112,0),arms,legs);bone('shadow',(177,554,5),(276,249,54),'pelvis');bone('mouth',(128,157,-19),(128,170,-24),'head');setup()
garment([(128,107,-1,5,6),(128,112,-1,14,12),(128,125,-2,20,19),(127,143,-2,17,18),(127,160,-3,12,13),(127,173,-3,5,5)],'head',fold=.35,back=stitch)
fib('Ash-black mouth',[(121,161,-16),(126,166,-19),(133,161,-15)],[1.3,3.,1.3],'mouth',coal,9,4)
garment([(129,165,1,10,11),(132,186,0,28,20),(132,205,0,42,25),(129,241,0,34,21),(130,276,0,29,20),(131,304,1,36,22),(131,323,0,32,20)],'spine',fold=1.2)
for j in range(7):
 c=(133,175+j*4,0);ring('Twisted scavenged cloth',c,(1,-.26,0),(0,.1,1),16+j*3.4,14+j*2,2.4,'spine',paint,38)
for i,p in enumerate(arms):
 fleshlimb(p,A[i],[9,7,4]);hand(np.array(p[-1])+[0,6,0],A[i][-1],.94)
for i,p in enumerate(legs):
 fleshlimb(p,L[i],[13,11,7]);q=np.array(p[-1]);fib('Bare foot',[q+[0,-7,2],q,q+[-6,8,-13],q+[-12-i*2,12,-23]],[8,10,11,5],L[i][-1],paint,14,5,.73)
 for j in range(5):fib('Toe',[q+[-8+(j-2)*3,10,-16],q+[-11+(j-2)*3,12,-23],q+[-12+(j-2)*3,12,-27+abs(j-2)]],[1.9,1.8,.8],L[i][-1],paint,7,3)
for i in range(13):
 a=i*math.tau/13;le=431+64*(.5+.5*np.cos(3*a+1.2));garment([(132,290,0,31,22),(131,327,0,36,24),(131,395,2,38,24),(134,le,5,40,23)],'pelvis',(a,a+.42),fold=2.1,edgewear=13)
for j in range(5):ring('Waist winding',(131,293+j*4,0),(1,-.08,0),(0,.12,1),34+j*.8,21+j*.6,2.2,'pelvis',paint)
# A source-derived alpha matte is draped over three curved layers; each has broken edges and depth.
mist=mat('Stolen drifting shadow',(.045,.042,.045),.02,.95);im=bpy.data.images.load(str(w/'stalker-shadow.png'));im.pack();tx=mist.node_tree.nodes.new('ShaderNodeTexImage');tx.image=im;surf=mist.node_tree.nodes.get('Principled BSDF');mist.node_tree.links.new(tx.outputs['Color'],surf.inputs['Base Color']);mist.node_tree.links.new(tx.outputs['Alpha'],surf.inputs['Alpha']);mist.surface_render_method='DITHERED'
for layer in range(3):
 vs=[];fs=[];N=24;M=44
 for i in range(M+1):
  yy=60+515*i/M
  for j in range(N+1):
   xx=176+247*j/N;dep=12+layer*11+(8+6*layer)*np.sin(yy*.025+xx*.029+layer*.75);vs.append((xx,yy,dep))
 for i in range(M):
  for j in range(N):
   k=i*(N+1)+j;cx=176+247*(j+.5)/N;cy=60+515*(i+.5)/M;u=(cy-60)/515
   lo=252-85*u+24*np.sin(u*6);hi=413-170*u**2
   if layer==0 or (lo-40<cx<hi+34):fs.append((k,k+1,k+N+2,k+N+1))
 section_geom(vs,fs,'shadow',mist)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(n,n,'pelvis') for n in ['head','shadow','mouth']]
def inspect():
 b=rig.pose.bones['shadow'];b.scale=(.69,.73,.9);b.location.x=-.31;p=coords();d=np.linalg.norm(p-rest,axis=1);travel=float(max(d[gs=='shadow']));still=max(float(max(d[gs==n])) for n in ['spine',L[0][-1],L[1][-1]]);assert travel>.25 and still<1e-5
 return evidence(dict(shadowTheftReach=travel,fixedBodyAndFeet=still,translucentShadowLayers=3))

