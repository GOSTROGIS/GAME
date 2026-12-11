def rib(n,p,q,width,depth,m,group,patch=None):
    p=np.array(p);q=np.array(q);v=(q-p);unit=v/np.linalg.norm(v)
    side=np.cross(unit,[0,0,1]);side=side/np.linalg.norm(side);normal=np.cross(unit,side)
    vs=[];fs=[];N=12
    for t,f in [(0,.66),(.035,.91),(.09,1),(.16,.91),(.56,.77),(.83,.84),(.92,1),(1,.74)]:
        for j in range(N):
            a=(j+.5)*math.tau/N;vs.append(p+v*t+side*np.cos(a)*width*f+normal*np.sin(a)*depth*f)
    for h in range(7):
        for j in range(N):fs.append((h*N+j,h*N+(j+1)%N,(h+1)*N+(j+1)%N,(h+1)*N+j))
    fs.extend([tuple(reversed(range(N))),tuple(range(7*N,8*N))])
    return solid(n,vs,fs,m,group,patch)
def plate(n,contour,front,back,m,group,patch=None):
    N=len(contour);vs=[(x,y,z) for z in (front,back) for x,y in contour]
    fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    return solid(n,vs,fs,m,group,patch)
bone('pelvis',(157,260,7),(152,234,7))
bone('vertebrae',(151,237,9),(152,143,6),'pelvis')
bone('skull',(151,143,6),(151,105,0),'vertebrae')
bone('plumb',(157,85,-3),(157,395,-3),'skull')
bone('weight',(157,394,-3),(156,434,-3),'plumb')
legs={'L':[(135,257,2),(134,306,-1),(140,380,-7)],'R':[(183,248,10),(175,325,17),(180,383,22)]}
arms={'L':[(107,150,-1),(95,182,-3),(83,277,-13),(73,341,-19)],'R':[(224,148,8),(242,193,14),(267,216,15),(225,275,3),(213,310,-4)]}
for side,pts in arms.items():
    p='vertebrae'
    for j,(a,c) in enumerate(zip(pts,pts[1:])):
        key=f'arm.{side}.{j}';bone(key,a,c,p);p=key
for side,pts in legs.items():
    p='pelvis'
    for j,(a,c) in enumerate(zip(pts,pts[1:])):
        key=f'leg.{side}.{j}';bone(key,a,c,p);p=key
for side,x in [('L',117),('R',191)]:bone('rib.'+side,(x,145,6),(x,218,0),'vertebrae')
b.addbones(bones)
# Two separated hanging mortuary rulers enclose the vertebrae. Their side rails and backs are physical.
for tag,coords in [('L',[(108,150),(138,135),(133,153),(131,218),(111,230),(109,212)]),('R',[(169,132),(197,139),(200,158),(193,220),(170,227),(173,184)])]:
    k='rib.'+tag;x=117 if tag=='L' else 183
    plate('Split ruler breastplate',coords,-7,10,paint,k)
    rib('Rear upright',(x,144,24),(x,216,21),6,4,paint,k,(189,175,3.2,24))
    for yy in [148,174,206]:
        rib('Bronze return strap',(x,yy,5),(x+3,yy+4,25),3,3,iron,k)
    for j in range(10):
        y=151+j*6.2
        rod('Engraved measure tick',[(x+2,y,-7.5),(x+2+(3.2 if j%3==0 else 1.6),y,-7.5)],[.37,.32],iron,k,N=5)
for i in range(12):
    y=145+i*7.1;x=153+1.6*math.sin(i*.52)
    ball('Dark vertebral core',(x,y,7),(6,5.3,8),iron,'vertebrae')
    rib('Stone vertebral process',(x-4,y-1,4),(x+4,y+2,4),4.3,6.8,paint,'vertebrae',(153,161+i*4,3,2))
for side in ['L','R']:
    for j,(a,c) in enumerate(zip(arms[side],arms[side][1:])):
        k=f'arm.{side}.{j}';tip=j==len(arms[side])-2
        if tip:
            for dx in [-3.2,3.2]:
                a=np.array(a);c=np.array(c)
                v=c-a
                rod('Long dissecting tine',[a+[dx,0,0],a+v*.46+[dx*1.45,1,-1],c+[dx*1.65+(0 if side=='R' else -2),6,-2]],[3.1,2.2,.3],paint,k,(83,283,2,12),8)
        else:rib('Segmented measuring limb',a,c,4.2 if j else 5.3,4.1,paint,k)
        ball('Pin hinge',a,(5.3,5.9,5.4),paint,k)
    for j,(a,c) in enumerate(zip(legs[side],legs[side][1:])):
        k=f'leg.{side}.{j}'
        rib('Tapered ivory measuring leg',a,c,7.7 if j==0 else 5.8,6.4,paint,k)
        ball('Walking hinge',a,(8,9.5,8.4),paint,k)
        if j==1:ball('Square capped foot',c,(5.8,7,5.6),paint,k)
for x in [134,183]:
    ball('Hip mount',(x,252,6),(10.2,12.3,10),paint,'pelvis')
rib('Rear pelvic alignment bar',(134,254,13),(183,247,13),4.3,5,paint,'pelvis',(140,255,5,5))
rib('Shoulder alignment bar',(106,149,6),(226,150,8),4.1,4.2,paint,'vertebrae',(191,145,6,3))
# The skull is pierced top and bottom: the weighted line pivots through the actual empty bore.
for side in [-1,1]:
    x=157+side*7.3
    ball('Half skull',(x,114,2),(6.6,13.5,9.7),paint,'skull')
    rib('Skull jaw rail',(x+side*1.4,118,1),(x-side*.9,135,4),3.8,4.5,paint,'skull')
for yy in [105,122]:
    rod('Occipital arch',[(147,yy,4),(150,yy-2,12),(158,yy-3,16),(165,yy,9)],[2.6,3.6,3.4,2.5],paint,'skull',(153,113,3,6))
rod('Hanging plumb cord',[(158,37,-3),(157,82,-3),(157,130,-3),(157,250,-3),(157,393,-3)],[1.55,1.08,.90,.98,1.38],iron,'plumb',N=12)
for y,scale,k in [(36,1.05,'plumb'),(84,1.35,'plumb'),(393,1.15,'weight'),(402,2.4,'weight')]:
    rod('Turned ferrule',[(157,y-5,-3),(157,y-2,-3),(157,y,-3),(157,y+3,-3),(157,y+5,-3)],[1.5*scale,2.5*scale,4*scale,3.3*scale,1.8*scale],paint,k,(158,83,2.7,3),16)
rod('Pointed bob',[(157,404,-3),(157,407,-3),(157,416,-3),(156,436,-3)],[8.7,9.5,6.6,.35],paint,'weight',(156,412,4.6,9),10)

# Torn abdominal slings pin the parted chest to the hip bar around the open weighted line.
plate('Left hip sling',[(119,216),(128,212),(134,232),(145,241),(150,242),(148,265),(139,270),(127,265),(123,250)],0,11,paint,'pelvis')
rib('Butcher upper lumbar link',(150,217,10),(142,250,11),4.7,5.6,paint,'vertebrae',(145,238,3,10))
rib('Opposed hip tendon',(189,215,12),(182,251,11),4,4.9,paint,'pelvis',(185,229,3,8))

for sign in [-1,1]:
    x=156.2+sign*6.4
    ball('Dark orbital recess',(x,113.7,-6.6),(2.25,2.6,.7),oak,'skull')
    rod('Salt brow ridge',[(x-2.8,112.1,-6.8),(x,110.4,-7.2),(x+2.8,111.4,-6.3)],[.57,.95,.6],bonewhite,'skull',N=8)
    for j in range(3):
        x2=156+sign*(3.4+j*1.8)
        rod('Maxillary tooth',[(x2,123.4,-3.1),(x2,126.1-.2*j,-3.4)],[.90,.58],bonewhite,'skull',N=7)
