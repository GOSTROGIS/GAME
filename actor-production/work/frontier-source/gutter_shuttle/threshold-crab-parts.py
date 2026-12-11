pbr.inputs['Metallic'].default_value=.35;pbr.inputs['Roughness'].default_value=.72
slate=mat('Broken gray roofing slate',(.114,.10,.092),.08,.81);wood=mat('Splintered oak heartwood',(.215,.124,.066),.03,.87);ironPatina=mat('Rusted wrought iron',(.145,.079,.046),.53,.72);blackIron=mat('Black oxide hinge iron',(.077,.058,.047),.58,.64);brassPatina=mat('Worn brass latch edges',(.265,.173,.079),.66,.61);ochre=mat('Lichen along slate edges',(.142,.137,.047),.07,.92);amber=embermat('Honey amber eye',(.41,.14,.026),(.34,.091,.014),.35)
def hardplate(poly,zdepth,key,surface=paint,side=slate,thick=4):
 front=np.array(poly,float);front=np.column_stack((front,np.ones(len(front))*zdepth)) if front.shape[1]==2 else front;back=front.copy();back[:,2]+=thick;n=len(poly);section_geom(front,[tuple(range(n))],key,surface);section_geom(back,[tuple(reversed(range(n)))],key,side);section_geom(list(front)+list(back),[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],key,side)
def tapered(p,keys,rr):
 for i,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);q=b-a;bind=keys[i];fib('Forged tapering leg section',[a,a+.23*q,a+.70*q,b],[rr[i]*.74,rr[i],rr[i]*.68,rr[i+1]],bind,paint,15,5,.71,.093);ball(a,(rr[i]*.90,rr[i]*.85,rr[i]*.74),bind,paint)
  for t in (.13,.83):
   c=a+t*q;d=rr[i]*(1-t)+rr[i+1]*t;banded('Bark and iron joint band',c,c+.04*q,(d*.92,d*.89),bind,ironPatina)
def rosette(p,r,bind):
 p=np.array(p);cyl('Worn cut nail',p+[0,0,2],p-[0,0,1],r,r*.90,bind,ironPatina,13);fib('Slot of forged nail',[p+[-r*.65,-r*.4,-1.2],p+[r*.65,r*.43,-1.2]],[.55,.6],bind,blackIron,5,1)
def test_isolated(keys,fixed):
 results={}
 for k in keys:
  b=rig.pose.bones[k];b.rotation_mode='XYZ';b.rotation_euler.x=.41;delta=np.linalg.norm(coords()-rest,axis=1);mv=float(max(delta[gs==k]));st=float(max(delta[gs==fixed]));assert mv>.003 and st<1e-5,(k,mv,st);results[k]=round(mv,5);b.rotation_euler.x=0
 return results
