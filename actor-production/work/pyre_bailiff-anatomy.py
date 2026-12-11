exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
arms=[[(126,151,0),(96,239,-2),(81,324,-28)],[(284,151,0),(315,243,4),(336,324,-7)]];legs=[[(178,295,3),(151,426,-3),(145,578,-9)],[(250,295,8),(265,439,10),(278,562,-4)]];A,L=subject((216,291,0),(217,108,0),(218,32,0),arms,legs)
top=np.array((59.,226.,17.));end=np.array((117.,554.,-148.));ax=norm(end-top);grip=np.array((81,329,-34));bone('stamp',grip,end,A[0][-1]);setup()
garment([(214,103,0,30,24),(212,127,0,61,34),(213,160,0,75,38),(211,221,0,69,40),(210,273,0,61,36),(212,303,0,58,32)],'spine',fold=.8)
for i in range(8):
 y=145+i*32;rx=33 if i<4 else 26;box((228,y,-33),(rx,14,3.8),'spine' if i<4 else 'pelvis',paint)
garment([(212,251,0,61,38),(213,319,0,72,41),(211,419,2,92,46),(215,498,5,109,50)],'pelvis',(.31,5.96),fold=2.0,number=10,edgewear=23)
for j in range(14):
 a=j*math.tau/14;box((211+62*np.sin(a),260,-39*np.cos(a)),(7,6,3.4),'spine',iron)
box((227,261,-42),(11,7,2.4),'spine',paint);box((228,261,-44),(7,4,1.4),'spine',iron)
garment([(216,26,-2,9,10),(216,31,-2,22,19),(218,44,-2,23,19),(221,60,-3,24,22),(221,86,-6,22,21),(222,101,-8,12,13)],'head',fold=.4)
ring('Iron mask band',(217,43,-2),(1,0,0),(0,.1,1),23,20,2.5,'head',iron)
for i,(p,bs) in enumerate(zip(arms,A)):
 fleshlimb(p,bs,[24,21,12]);q=np.array(p[-1]);hand(q+[0,8,0],bs[-1],1.44);a=np.array(p[1]);banded('Wrist armor',a+[0,9,-2],q,(22,17),bs[-1])
for side in (-1,1):garment([(213+side*30,98,0,16,20),(211+side*47,116,0,26,30),(210+side*62,146,0,37,35),(210+side*67,169,0,39,33)],'spine',fold=1.4,number=7,edgewear=9)
outfitlegs(legs,L,[27,21,15],23)
for j in range(3):q=np.array((266+j*13,290+j*7,-36+j));banded('Fuel levy weights',q,q+[5,75+j*5,0],(7,7.3),'pelvis')
# Turned seal and continuous shaft share the gripped pivot and a single axis.
K='stamp';v=end-top;u=norm(np.cross(ax,[1,0,0]));v1=np.cross(ax,u)
for a,b,r,rr in [(0,.06,8,8),(.06,.70,5.7,8),(.70,.79,10,13),(.79,.89,12,20),(.89,.96,22,43),(.96,1,44,46)]:
 banded('Turned stamp segment',top+(end-top)*a,top+(end-top)*b,(r,rr),K)
seal=embermat('Hot engraved seal',(.35,.064,.014),(.83,.090,.012),.54)
cyl('Hot planar face',end,end+2.5*ax,45,45,K,seal,64);ring('Sealing rim',end+3*ax,u,v1,43,43,1.6,K,heat,64)
for r in [19,31]:ring('Crematory die',end+3.3*ax,u,v1,r,r,.85,K,iron,48)
for ang in np.arange(5)*math.tau/5:
 pp=[end+ax*3.5+(u*np.cos(ang+t)+v1*np.sin(ang+t))*rad for t,rad in [(0,29),(.19,23),(.26,14),(.44,9)]];fib('Fuel tax sigil',pp,[1.3,1.3,1,.4],K,iron,7,3)
finish_meshes();tests=[(n,n,'pelvis') for bs in A+L for n in bs]+[(K,K,'pelvis'),('head','head','pelvis')]
def inspect():
 from mathutils import Matrix,Quaternion,Vector
 b=rig.pose.bones[K];direction=Vector((ax[0],ax[2],-ax[1])).normalized();down=Vector((0,0,-1));mx=rig.matrix_world.copy();pivot=mx@b.head;rot=direction.rotation_difference(down);M=Matrix.Translation(pivot)@rot.to_matrix().to_4x4()@Matrix.Translation(-pivot);b.matrix=mx.inverted()@M@mx@b.matrix;dd=np.linalg.norm(coords()-rest,axis=1);feet=max(float(max(dd[gs==ll[-1]])) for ll in L);mv=float(max(dd[gs==K]));dot=float((rot@direction).dot(down));assert dot>.999 and feet<1e-5 and mv>.10
 return evidence(dict(planarSealNormalToGround=dot,stampReach=mv,twoBootsDrift=feet,faceDiameter=90))

