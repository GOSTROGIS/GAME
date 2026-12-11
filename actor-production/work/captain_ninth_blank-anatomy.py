exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(207,128,2);pelvis=(211,326,1);arms=[[(171,178,-3),(117,158,-16),(69,120,-32)],[(265,189,6),(293,246,-3),(334,324,-19)]];legs=[[(188,329,0),(155,424,2),(130,593,-5)],[(230,330,5),(257,436,9),(283,589,1)]]
A,L=puppet_controls(head,pelvis,arms,legs,[('finger',arms[0][-1],(40,100,-38),'arm.0.1'),('shield',arms[1][-1],(326,481,-25),'arm.1.1'),('standard',(249,173,15),(244,43,22),'breast'),('order',(200,194,-22),(200,277,-26),'breast')]);setup()
body=[(180,173),(229,168),(246,185),(238,293),(226,323),(187,323),(175,250)]
found=puppet_gear(head,arms,legs,A,L,(37,20,384,617),body)
garment([(209,162,1,18,12),(210,181,1,32,20),(209,221,1,31,19),(208,286,1,23,17),(210,329,1,17,13)],'breast',fold=.55)
# Pointing arm is an ash silhouette extending from shoulder to fingertip.
shadow=mat('Countermand outline',(.055,.027,.025),.15,.66)
for i,(a,b) in enumerate(zip(arms[0],arms[0][1:])):
 a,b=np.array(a),np.array(b);v=b-a;fib('Outstretched arm',[a,a+.35*v,b],[12-i*2,10-i*2,8-i*3],A[0][i],shadow,12,5,.75,.06)
p=np.array(arms[0][-1]);fib('Pointing index',[p,p+[-8,-9,-2],(39,99,-38)],[3.4,2.5,.35],'finger',shadow,10,4)
for j in range(3):fib('Bent fingers',[p+[-j,1+j,-1],p+[-11-j,3+j*2,-2],p+[-16-j,1+j,-3],p+[-11,-3+j,-4]],[2.2,1.9,1.6,.65],'finger',shadow,8,3)
crest_and_cape([(238,36,20),(218,565,30)],[(298,34,31),(276,309,28)],[(239,154,20),(271,197,24)],'standard')
kite(arms[1][-1],[(373,310,-27),(380,357,-28),(314,534,-43),(320,353,-34)],'shield')
for s in (-1,1):
 path=[(209+s*20,166,-14),(205+s*33,189,-18),(205+s*33,234,-25),(208+s*25,303,-24),(209+s*10,329,-25),(212-s*41,390,-23),(211-s*62,499,-17),(210-s*69,547,-13)];ribbon(path,9,'order');fib('Paper edge',path,[.6]*len(path),'order',stitch,5,3)
ribbon([(138,566,-14),(170,573,-15),(211,576,-15),(245,574,-15),(277,568,-15)],7,'order')
cyl('Connected neck',(205,149,1),(209,177,1),10,11,'breast',iron)
finish_meshes();tests=[(n,n,'hips') for bs in A+L for n in bs]+[(k,k,'hips') for k in ['finger','helm','shield','standard','order']]
def inspect():
 p=rig.pose.bones['helm'];p.rotation_mode='XYZ';p.rotation_euler.y=.62;d=np.linalg.norm(coords()-rest,axis=1);fixed=float(max(d[gs=='finger']));turn=float(max(d[gs=='helm']));assert turn>.02 and fixed<1e-5;p.rotation_euler.y=0
 return evidence(dict(originalScultpedArmor=found,headTurn=turn,fixedPointingDigit=fixed,pointMovement=assay(['finger',A[0][0],A[0][1]],'hips')))

