exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(184,181,-14);pelvis=(215,349,0);arms=[[(171,216,-3),(161,306,-12),(140,492,-24)],[(259,193,6),(296,229,5),(309,290,-14)]];legs=[[(198,343,0),(191,455,1),(195,562,-9)],[(250,340,6),(250,443,4),(248,567,-3)]]
props=[('shield',arms[1][-1],(327,405,-28),'arm.1.1'),('gauntlet',arms[0][-1],(132,554,-40),'arm.0.1'),('standard',(224,198,17),(204,46,18),'breast'),('page',(126,576,-48),(143,576,-66),None),('wax',(130,574,-50),(138,574,-62),'page')]
A,L=puppet_controls(head,pelvis,arms,legs,props);setup();found=puppet_gear(head,arms,legs,A,L,(72,15,359,596),[(191,209),(235,200),(248,235),(241,307),(222,350),(202,337)],True)
garment([(201,201,0,17,17),(212,218,0,30,20),(216,254,0,28,22),(216,306,1,22,17),(214,350,1,16,13)],'breast',fold=1.3)
crest_and_cape([(204,40,20),(201,366,20)],[(290,44,27),(251,336,23)],[(217,167,21),(256,188,25)],'standard')
kite(arms[1][-1],[(351,238,-26),(358,277,-27),(326,440,-36),(309,320,-32)],'shield')
# Long stitched setting tool terminates in separate articulated steel fingers.
p=np.array(arms[0][1]);q=np.array(arms[0][-1]);v=q-p;banded('Long ground tool',p,q,(9,8),'arm.0.1');ribbon([p+[0,0,-8],(p+q)*.5+[0,0,-10],q+[0,0,-8]],14,'arm.0.1',paper)
for j in range(30):
 t=j/30;c=p+t*v+[0,0,-10];fib('Crisscrossed wax stitches',[c+[-3,-1,0],c+[2,2,0]],[.65,.6],'arm.0.1',wax,5,1)
for j in range(4):
 x=130+(j-1.5)*6.2;pp=[q+[j*2-4,0,0],(x+9,514,-29),(x+2,540,-36),(x-4,573,-47)];fib('Page-setting claw',pp,[3.9,4.5,3.5,1.5],'gauntlet',paint,11,4)
# A ground-aligned paper seal stays planted when the whole sapper steps back.
vs=[(79,577,-67),(166,577,-66),(167,577,-27),(82,577,-27),(79,579,-67),(166,579,-66),(167,579,-27),(82,579,-27)];section_geom(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'page',paper)
for a,b in zip(vs[:4],vs[1:4]+vs[:1]):
 fib('Red wax page border',[(a[0],575,a[2]),(b[0],575,b[2])],[2.1,2.1],'wax',wax,9,2)
cyl('Ground seal',(139,575,-43),(139,571,-43),7,7,'wax',wax,20)
finish_meshes();tests=[(k,k,'hips') for k in ('shield','gauntlet','standard','wax','helm')]+[(n,n,'hips') for bs in A+L for n in bs]
def inspect():
 p=rig.pose.bones['hips'];p.location.x=.22;d1=np.linalg.norm(coords()-rest,axis=1);claw=float(max(d1[gs=='gauntlet']));fixed=float(max(d1[gs=='page']));assert claw>.21 and fixed<1e-5;p.location.x=0;coords();close=float(min(np.linalg.norm(rest[gs=='gauntlet']-np.array(pt(131,577,-48)),axis=1)));assert close<.08,close
 return evidence(dict(armoredSurface=found,retreatingGauntlet=claw,plantedWaxPage=fixed,tipToPageContact=close,independentShield=assay(['shield'],'page')))
