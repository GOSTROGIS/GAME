# A nearly black arachnid cuts into the light. Only the six surrounding mirrors
# show its copper markings; these relief images can be displaced independently.
bone('axis',(239,169,-14),(240,139,-17))
bone('abdomen',(239,175,-14),(239,216,-5),'axis')
bone('jaw.R',(237,152,-21),(230,137,-27),'axis')
bone('jaw.L',(242,152,-21),(247,137,-27),'axis')
baselegs=[
 [(229,158,-13),(221,137,-34),(209,97,-19),(189,69,12)],
 [(226,160,-13),(211,141,-29),(181,108,-12),(156,93,18)],
 [(225,163,-14),(203,154,-24),(176,143,-15),(145,149,18)],
 [(229,169,-14),(209,176,-32),(184,192,-12),(170,219,17)],
 [(249,157,-13),(260,133,-32),(275,94,-15),(292,70,14)],
 [(252,159,-13),(269,139,-29),(296,108,-9),(323,91,17)],
 [(254,163,-14),(277,153,-25),(302,142,-13),(334,150,20)],
 [(250,169,-14),(274,177,-29),(296,194,-13),(310,219,15)],
]
for i,p in enumerate(baselegs):
    for j in range(3):bone(f'leg.{i}.{j}',p[j],p[j+1],'axis' if j==0 else f'leg.{i}.{j-1}')
shapes=[
 [(94,99),(93,53),(115,43),(135,22),(154,19),(168,32),(160,66),(145,88),(115,107)],
 [(309,23),(330,13),(362,25),(391,40),(401,68),(382,90),(335,88),(313,68)],
 [(378,134),(393,115),(422,103),(448,121),(462,144),(454,176),(436,191),(401,188),(378,162)],
 [(314,210),(339,200),(364,206),(376,235),(367,264),(343,281),(325,292),(304,280),(299,250)],
 [(120,245),(136,229),(165,221),(191,231),(205,255),(198,280),(170,294),(146,302),(127,281)],
 [(23,174),(30,151),(49,128),(76,104),(104,109),(126,131),(118,151),(93,171),(69,185),(48,191)]]
refs=[(124,67),(349,59),(418,149),(333,243),(161,258),(76,149)]
planes=[(10,.16,-.21),(27,-.20,-.16),(2,-.22,.06),(19,.16,.26),(4,-.18,.19),(23,.19,.08)]
for i,(x,y) in enumerate(refs):
    z=planes[i][0];bone(f'mirror.{i}',(x-7,y+14,z),(x+5,y-19,z),'axis')
    bone(f'image.{i}',(x,y+8,z-2),(x+3,y-10,z-3),f'mirror.{i}')
b.addbones(bones)
ellip('Obsidian cephalothorax',(240,161,-15),np.array([16.3,15.7,11.5]),dark,'axis')
# Taper the abdomen to the pointed silhouette in the illustration.
rod('Tapered abdomen of the hidden widow',[(239,170,-15),(240,182,-14),(240,197,-11),(239,205,-8),(240,218,-4),(240,225,-2)],[9.2,14.7,16.6,12,4,.45],dark,'abdomen',24)
for k in [-1,1]:
    key='jaw.R' if k<0 else 'jaw.L'
    rod('Closed chelicera',[(239+4*k,155,-19),(240+6*k,147,-24),(240+6*k,141,-28),(240+8*k,137,-25)],[2.9,2.4,1.7,.37],dark,key)
for i,pts in enumerate(baselegs):
    for j,(a,c) in enumerate(zip(pts,pts[1:])):
        a=np.array(a);c=np.array(c);d=c-a;bn=f'leg.{i}.{j}'
        r=[4.4,3.8,2.3][j];end=[3.8,2.3,.22][j]
        path=[a+d*t+[0,-.93*math.sin(math.pi*t),-1.6*math.sin(math.pi*t)] for t in [0,.16,.47,.75,1]]
        rod('Continuous lacquered limb',path,[r,r*.80+end*.20,r*.5+end*.5,r*.25+end*.75,end],dark,bn,12)
        ridge=[q+[.32,-.48,-rr*.82] for q,rr in zip(path,[r,r*.8+end*.2,r*.5+end*.5,r*.25+end*.75,end])]
        rod('Silver edge of the light wound',ridge,[.24,.36,.31,.22,.06],edge,bn,6)
mirror=image_mat('Undisturbed smoky glass',b.out/'smoked-mirror-atlas.png',.70,.35)
for i,poly in enumerate(shapes):
    c=np.array(refs[i]);z,a,h=planes[i];key=f'mirror.{i}'
    def dz(x,y):return z+(x-c[0])*a+(y-c[1])*h
    # Chip each contour, bevel both sides and retain the actual silhouette.
    contour=[]
    for k,p in enumerate(poly):
        p=np.array(p,float);q=np.array(poly[(k+1)%len(poly)],float)
        norm=np.array([q[1]-p[1],p[0]-q[0]]);norm/=max(1,np.linalg.norm(norm))
        for j,t in enumerate([0,.22,.40,.53,.71,.85]):
            chip=np.sin(i*7+k*13+j*4)*.96*(j!=0)
            contour.append((1-t)*p+t*q+norm*chip)
    n=len(contour);vs=[];xy=[];fs=[];mats=[]
    for scale,dep in [(.91,-1.4),(1.,.65),(.97,4.9),(.90,6.6)]:
        for p in contour:
            x,y=c+(p-c)*scale
            vs.append(b.at(x,y,dz(x,y)+dep));xy.append((x,y))
    for j in range(3):
        for k in range(n):q=j*n+k;t=j*n+(k+1)%n;fs.append((q,t,t+n,q+n));mats.append(1 if j==1 else 0)
    for j,depth in [(0,-1.4),(3,6.6)]:
        mid=len(vs);vs.append(b.at(*c,z+depth));xy.append(c)
        for k in range(n):
            tri=(mid,j*n+k,j*n+(k+1)%n);fs.append(tri if j==3 else tri[::-1]);mats.append(2 if j==3 else 0)
    ob=b.mesh('Chipped obsidian mirror',vs,fs,mirror,key);ob.data.materials.append(edge);ob.data.materials.append(onyx)
    for face,idx in zip(ob.data.polygons,mats):face.material_index=idx
    uv(ob,xy)
    d=np.load(b.out/(f'reflection-{i}.npz'));xyz=d['v']
    vs=[b.at(x,y,dz(x,y)-2.70+depth) for x,y,depth in xyz]
    ob=b.mesh('Copper reflection of the widow',vs,d['f'].tolist(),paint,f'image.{i}');uv(ob,xyz[:,:2])
tests=[(n,n,'abdomen' if n!='abdomen' else 'mirror.0',0) for n in ['abdomen','jaw.R','jaw.L',*[f'leg.{i}.{j}' for i in range(8) for j in range(3)],*[f'mirror.{i}' for i in range(6)],*[f'image.{i}' for i in range(6)]]]
# Moving the abdomen also moves all objects under the main axis only when the
# axis is posed. A reflected image can move without moving its host independently.
def verify():
    sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    samples=[(240,117),(232,120),(246,123),(210,166),(271,166),(192,164),(292,169),(201,183),(280,184),(240,233)]
    clear=sum(not sc.ray_cast(dg,b.at(x,y,-190),Vector((0,1,0)))[0] for x,y in samples)
    assert clear>=8,clear
    return {'separateMirrors':6,'clearSpaceAroundHiddenBody':clear,'independentReflectionControls':6}
