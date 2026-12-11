exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(225,103,0);pelvis=(225,286,0);arms=[[(176,165,1),(153,246,1),(111,254,-18)],[(279,163,2),(314,244,3),(304,347,-12)]];legs=[[(194,282,2),(179,417,-4),(174,543,-8)],[(249,284,8),(268,421,4),(277,566,-8)]]
A,L=puppet_controls(head,pelvis,arms,legs,[('pike',arms[0][-1],(122,530,-20),'arm.0.1'),('satchel',arms[1][-1],(333,477,-20),'arm.1.1'),('stub',(341,412,-30),(348,490,-34),'satchel')]);setup()
body=[(180,157),(258,141),(279,161),(270,237),(257,269),(218,284),(178,266)];found=puppet_gear(head,arms,legs,A,L,(68,24,366,601),body)
garment([(223,134,0,20,17),(225,154,0,46,30),(223,184,0,48,32),(222,238,0,46,28),(220,272,0,40,25)],'breast',fold=.62)
banded('Round gorget',(225,128,2),(226,153,2),(18,25),'breast',paint)
garment([(221,258,1,43,28),(222,280,2,46,30),(224,320,3,48,31),(223,345,4,45,29)],'hips',fold=1.1)
for i,(p,bs) in enumerate(zip(arms+legs,A+L)):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);v=b-a;r=(13.5 if i<2 else 19)*(1-.16*j)
  banded('Guard under receipt plates',a+v*.08,b-v*.09,(r,r*.83),bs[j],paint);ball(a,(r*1.08,r*1.05,r*.97),bs[j],paint)
for j in range(3):
 c=(221,265+j*4,0);ring('Ration belt',c,(1,0,0),(0,.12,1),43,29,2.1,'hips',paint)
for i in range(7):
 a=-1.4+i*.43;x=218+46*np.sin(a);d=-26*np.cos(a);box((x,301+i%2*3,d),(8,28,3),'hips',paint)
for i,p in enumerate(legs):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);v=b-a;r=16-j*4
  for z in (.18,.62,.82):
   c=a+z*v;banded('Steel wrap',c,c+.10*v,(r,r*1.04),L[i][j],paint)
# A single skinned chain of paper sections spans breast, elbow, legs, and the armored knees.
def tendon(points,keys,width):
 ps=np.array(points,float);v=[];weights=[];N=12
 for i in range(len(ps)-1):
  a,b=ps[i:i+2];u=norm(np.cross(b-a,[0,0,1]));side=keys[i];nxt=keys[min(i+1,len(keys)-1)]
  for j in range(N+(i==len(ps)-2)):
   t=j/N;c=a*(1-t)+b*t;c[2]-=1.2*np.sin(t*np.pi);blend=max(0,min(1,(t-.78)/.22))
   v.extend([c-u*width*.5,c+u*width*.5]);weights.extend([[(side,1-blend),(nxt,blend)] if side!=nxt else [(side,1)]]*2)
 o=obj('Continuous paper tendon',[pt(*q) for q in v],[(i,i+1,i+3,i+2) for i in range(0,len(v)-2,2)],paint);skin(o,weights);uv(o)
for i,p in enumerate(legs):tendon([np.array(x)+[0,0,-15] for x in p],L[i],17)
for i,p in enumerate(arms):tendon([np.array(x)+[0,0,-12] for x in p],A[i],12)
cyl('Continuous pike shaft',(100,37,-17),(123,548,-20),3.6,3.2,'pike',paint);fib('Crooked pike',[ (100,52,-17),(100,33,-17),(93,29,-17),(80,46,-17),(68,70,-17)],[5,6,5,3,.2],'pike',paint,12,5)
for y in (104,121,232,284,533):ring('Pike binding',(100+(y-37)*.045,y,-18),(1,0,0),(0,0,1),5,5,1.4,'pike',iron,24)
for y in (128,309):ribbon([(108,y,-17),(117,y+21,-18),(126,y+68,-17)],10,'pike',paint)
q=np.array((326,439,-11));box(q,(21,64,12),'satchel',paint)
for y in (388,447,493):box((326,y,-11),(23,2.6,13),'satchel',iron)
for a in (-1,1):fib('Case strap',[(305,350,-11),(319+a*8,363,-12),(326+a*18,382,-12)],[2.4,2,2],'satchel',paint)
ribbon([(339,408,-26),(341,439,-28),(344,467,-29),(349,490,-31)],9,'stub',paint)
finish_meshes();tests=[(n,n,'hips') for bs in A+L for n in bs]+[(n,n,'hips') for n in ('stub','pike','satchel','helm')]
def inspect():
 key=L[1][1];b=rig.pose.bones[key];b.rotation_mode='XYZ';b.rotation_euler.x=.53;delta=np.linalg.norm(coords()-rest,axis=1);vary=float(max(delta[gs==key]));still=float(max(delta[gs==A[1][-1]]));assert vary>.1 and still<1e-5;b.rotation_euler.x=0
 return evidence(dict(originalArmor=found,movingPaperKnee=vary,stillHand=still,liveStub=assay(['stub'],'hips'),continuousTendonMeshes=4,receiptSkinInterpolation=True))

