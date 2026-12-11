hips=(153,280,9);chest=(155,221,5);head=(151,167,0)
arms=[[(96,164,3),(68,185,4),(63,146,-8),(69,122,-14)],[(203,170,9),(242,221,10),(261,289,-1),(258,319,-10)]]
legs=[[(124,276,9),(75,336,8),(68,407,4),(44,433,-25)],[(174,275,11),(213,341,10),(241,422,3),(249,453,-26)]]
ksetup(hips,chest,head,arms,legs)
joint('hammer',(70,123,-17),(147,52,-12),'hand.L');joint('seal',(145,204,-29),(144,193,-29),'furnace')
for tag,x in [('L',109),('R',188)]:
    joint('vent.'+tag,(x-10,228,-35),(x-10,198,-35),'furnace')
joint('buckler',(213,163,27),(229,114,38),'arm.R')
joint('skirt.L',(120,274,12),(45,387,16),root);joint('skirt.R',(183,271,17),(268,394,22),root)
b.addbones(bones)
for i,side in enumerate(['L','R']):
    hands(arms[i],side,15.7 if not i else 21,False);boots(legs[i],side,35)
    p=np.array(arms[i][0]);q=np.array(arms[i][1]);v=unit(q-p)
    spindle('Knight pauldron',p-8*v,p+24*v,[(0,14,14),(.16,21,19),(.66,24,20),(1,22,19)],'arm.'+side)
    p=np.array(legs[i][1]);v=unit(np.array(legs[i][2])-p)
    spindle('Cupped knee guard',p-13*v,p+11*v,[(0,14,13),(.21,22,19),(.73,23,20),(1,20,16)],'shin.'+side)
    for frac in [.23,.61,.90]:
        a=np.array(legs[i][1])*(1-frac)+np.array(legs[i][2])*frac
        spindle('Layered greave bands',a-2*v,a+3*v,[(0,21,18),(1,22,19)],'shin.'+side)
furnacebody((155,235,5),(151,280,8),[(0,35,25),(.12,44,28),(.7,40,28),(.91,46,30),(1,39,26)],root)
spindle('Royal groin plate',(151,269,5),(150,333,6),[(0,22,18),(.36,26,19),(.88,15,14),(1,8,8)],root)
furnacebody((152,167,4),(156,245,4),[(0,37,29),(.14,51,35),(.58,54,36),(.85,45,32),(1,37,28)],'furnace')
front_kiln('Slit helm of the Kiln Knight',(149,110,2),(152,174,-3),25,'helmet',.5)
spindle('Armored neck ring',(151,164,-1),(152,180,1),[(0,26,19),(.64,30,22),(1,24,18)],'furnace')
frost=glowmat('Cold light at the vent',(.18,.49,.72),1.05)
for label,x in [('L',109),('R',188)]:
    y=214;z=-30;ringkey='vent.'+label
    ell('Blue counterphase vent',(x,y,z),(9.5,16.4,3.5),frost,'furnace')
    pts=[(x+10.6*math.cos(a),y+18.4*math.sin(a),z-1.6) for a in np.arange(44)*math.tau/44]
    ring('Wrought vent flange',pts,2.1,edge,'furnace')
    # The shutter is parked along the outer side in the illustrated pose. It rotates across the blue aperture.
    V=[];F=[];UV=[]
    for dz in [0,1.3]:
        for a in np.arange(32)*math.tau/32:
            X=x-10+.7*(1+math.cos(a))+dz;Y=y+16.8*math.sin(a);Z=-35-9.8*(1+math.cos(a))
            V.append((X,Y,Z));UV.append(((x-10+2*math.cos(a))/320,1-(y+15*math.sin(a))/480))
    F=[tuple(range(31,-1,-1)),tuple(range(32,64))]+[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)]
    put('Pivoting fire vent shutter',V,F,plate,ringkey,UV)
    for yy in [204,214,224]:
        tube('Vent grille',[(x-7,yy,z-4),(x+7,yy,z-4)],[.5,.5],edge,'furnace',7)
ell('Royal Cinder Seal',(144,204,-34),(11.2,12.5,3.1),plate,'seal',(144,204,9,10))
ring('Brass signet setting',[(144+11.2*math.cos(a),204+12.1*math.sin(a),-36) for a in np.arange(36)*math.tau/36],1.1,edge,'seal')
for j in range(9):
    t=j/8
    for tag,start,end in [('L',(118,272,15),(38,373,23)),('R',(181,272,19),(272,406,20))]:
        p=np.array(start)+[4*math.cos(j),0,j];q=np.array(end)+[j-3,3*math.sin(j),j-3]
        tube('Shingled hanging battle skirt',[p,.5*(p+q)+[3,0,3],q],[2.8,2.6,.65],plate,'skirt.'+tag,7)
def wheel(n,c,axis,r,depth,k,segs):
    axis=unit(np.array(axis,dtype=float));c=np.array(c,dtype=float);u=unit(np.cross(axis,[0,0,1]));v=unit(np.cross(axis,u))
    V=[];UV=[];F=[];N=segs*4
    for j,(h,factor) in enumerate([(-.50,.82),(-.48,1),(-.31,1.03),(.33,1.03),(.5,.88)]):
        for i,a in enumerate(np.arange(N)*math.tau/N):
            rad=r*factor*(1.13 if j in [1,2,3] and i%4 in [1,2] else 1)
            p=c+axis*depth*h+rad*(math.cos(a)*u+math.sin(a)*v);V.append(p);x,y=p[:2]
            if p[2]>c[2]+3:x,y=244+4*math.cos(a),394+6*math.sin(a)
            UV.append((x/320,1-y/480))
            if j:
                pre=(j-1)*N;k1=(i+1)%N;F.append((pre+i,pre+k1,pre+N+k1,pre+N+i))
    F+= [tuple(reversed(range(N))),tuple(range(4*N,5*N))]
    ob=put(n,V,F,plate,k,UV)
    for face in ob.data.polygons:face.use_smooth=False
    for sgn in [-1,1]:
        front=c+axis*depth*.51*sgn
        for radius,mat in [(r*.74,edge),(r*.47,black),(r*.16,edge)]:
            ring(n+' forged ring',[front+radius*(u*math.cos(a)+v*math.sin(a)) for a in np.arange(48)*math.tau/48],1.45,mat,k)
        for i,a in enumerate(np.arange(segs)*math.tau/segs):
            ray=math.cos(a)*u+math.sin(a)*v
            tube(n+' spoke',[front+.21*r*ray,front+.68*r*ray],[1.95,2.5],edge,k,7)
            q=front+.54*r*ray
            tube('Sliver of glowing slag',[q,q+3*ray],[1.2,1],coal,k,5)
# The haft passes through the left fist. A clear gap separates the crown from the helm under it.
end=np.array([178,30,-4]);base=np.array([15,171,-22]);axis=unit(end-base)
spindle('Great hammer shaft',base,end,[(0,5.7,5.5),(.04,7.8,6.8),(.13,5.4,5.3),(.52,5.3,5.3),(.72,7.2,6.7),(1,9,7)],'hammer')
for t in [.04,.09,.18,.41,.57,.67,.79]:
    c=base+t*(end-base);band('Reinforced shaft collar',c-axis,c+axis*1.4,6.2,6.8,'hammer')
wheel('Spiked kiln hammer',(145,51,-12),(.67,-.48,.57),35,40,'hammer',14)
wheel('Knight counterweight shield',(229,132,37),(.33,-.11,-.94),49,10,'buckler',9)
for i in range(24):
    t=i/23;p=np.array([61-18*math.sin(t*1.9),160+216*t,1+11*t]);axis=np.array([0,1.,0]);u=np.array([1.,0,0]) if i%2 else unit(np.array([.38,0,1]))
    link_ring('Mail from the raised gauntlet',p,axis,u,2,4.8,.85,'bracer.L',black)

# Interleaving skirt plates, elbow armor and gauntlets restore the knight's weight and the overlapping silhouette.
for side,sgn,xbase in [('L',-1,132),('R',1,175)]:
    key='skirt.'+side
    for j in range(6):
        tt=j/5;p=np.array([xbase+sgn*11*tt,268+5*tt,-8+tt*38])
        q=p+[sgn*(67+12*tt),73+tt*33,tt*4-3]
        spindle('Overlapping skirt tasset',p,q,[(0,5.8,3),(.13,9,4.3),(.55,11,4.8),(.87,9,4),(1,4.3,2.1)],key,N=12)
        fastener(p+[sgn*4,8,-3.3],1.3,key)
for i,side in enumerate(['L','R']):
    p=np.array(arms[i][0]);q=np.array(arms[i][1]);v=unit(q-p)
    spindle('Crowned shoulder guard',p-9*v,p+16*v,[(0,17.5,14),(.21,23.5,20),(.71,26,20),(1,25,21)],'arm.'+side)
    c=np.array(arms[i][2]);q=np.array(arms[i][-1]);v=unit(q-c)
    spindle('Heavy knuckle guard',c-3*v,q+2*v,[(0,13,11),(.18,14,12),(.65,15,13),(1,12,10)],'hand.'+side,N=16)
p=np.array(arms[1][1]);q=np.array(arms[1][2])
for j in range(13):
    a=math.tau*j/13;off=np.array([19*math.cos(a),0,17*math.sin(a)])
    tube('Vented vambrace iron',[(p*.7+q*.3)+off,(p*.12+q*.88)+off],[1.55,2.2],edge,'bracer.R',7)
for i in range(15):
    a=i*math.tau/15;off=np.array([math.cos(a),0,.74*math.sin(a)])
    tube('Fluted breastplate gorget',[np.array([154,168,2])+23*off,np.array([156,184,3])+46*off],[1.7,2.7],edge,'furnace',8)
for side,x in [('L',111),('R',189)]:
    for j in range(9):
        a=j*math.tau/9;fastener((x+12*math.cos(a),214+19*math.sin(a),-31.2),1.2,'furnace')