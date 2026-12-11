root='ninth.shadow';joint(root,(282,252,23),(280,236,23))
joint('shell',(132,222,0),(132,140,0),root);joint('handle',(103,131,1),(144,53,2),'shell')
limbs=[
 [(101,169,0),(75,188,1),(48,205,-2),(57,149,-7)],
 [(165,177,2),(197,208,4),(218,193,-3),(240,182,-12)],
 [(108,243,3),(95,263,14),(136,300,7),(80,317,-5)],
 [(128,244,-6),(143,294,-10),(125,343,-13),(95,394,-17)]]
limbkeys=[make_chain('limb.'+str(i),path,'shell') for i,path in enumerate(limbs)]
for i in range(8):joint(f'shadow.{i}',(281,253,23),(222,249+i*8,12),root)
joint('keepsake',(202,40,8),(203,131,8),'handle');b.addbones(bones)
# A deep woven capsule open toward the lens. The strands cross over and under real ribs.
def wall(t,a):
    x=132+1.8*math.sin(a);y=181-2*math.sin(t*math.pi)
    rx=np.interp(t,[0,.28,.67,1],[23,37,41,9]);ry=np.interp(t,[0,.28,.67,1],[45,60,68,18])
    return np.array([x+rx*math.cos(a)+.09*ry*math.sin(a),y+ry*math.sin(a),-22+60*t])
for i in range(54):
    a=i*math.tau/54;ts=np.linspace(0,1,24)
    pos=[wall(t,a+.08*math.sin(3*t+i))+[0,0,.8*math.sin(t*math.pi*28)] for t in ts]
    tube('Woven basket upright',pos,[1.24]*len(pos),[rush,split,peat][i%3],'shell',6)
for i,t in enumerate(np.linspace(.01,.98,29)):
    aa=np.arange(100)*math.tau/100
    pos=[wall(t+.008*math.sin(27*a+i*math.pi),a) for a in aa]
    strand('Braided encircling willow',pos,1.07,rush if i%3 else split,'shell',True)
for j in range(4):
    aa=np.arange(110)*math.tau/110;pts=[wall(.023,a)+[1.4*math.cos(3*a+j),1.4*math.sin(3*a+j),-1.35*j] for a in aa]
    strand('Bound basket opening',pts,1.15,rush,'shell',True)
lit=glowmat('Soft light caught within the basket',(.092,.103,.025),.28)
for j in range(43):
    aa=rng.uniform(0,math.tau);tt=rng.uniform(.35,.84);q=wall(tt,aa);q[1]=rng.uniform(207,219)
    ell('Patch of living moss',q,(rng.uniform(.8,2.4),1.2,1.2),lit if j%4==0 else moss,'shell')
handle=[(101,147,-1),(96,108,0),(99,75,2),(112,54,4),(129,51,4),(147,62,4),(158,87,2),(163,119,1),(160,145,0)]
bundled('Braided basket handle',handle,[5,5,5,4,5,5,4,4,5],'handle',19)
for i,path in enumerate(limbs):
    radii=([6,7,6,2],[6,5,4,2],[8,10,8,3],[9,9,6,3])[i]
    bundled('Plaited limb',path,radii,limbkeys[i],12)
    if i==0:
        for j in range(4):
            x=54+j*2;end=(60+j*5,122+j*7,-11-j);tube('Uplifted twig finger',[(x,153,-7),(x+1,140+j*3,-10),end],[1.3,.9,.19],rush,limbkeys[i][-1],6)
    elif i==1:
        for j in range(4):
            tube('Reaching twig finger',[(237,184,-10),(249,179+j*2,-12),(266+j*2,174+j*9,-14)],[1.3,.9,.14],rush,limbkeys[i][-1],6)
    else:spread('Skipping foot',path[-1],limbkeys[i][-1],-1,38 if i==3 else 32)
hanging('Handle keepsake',(203,39,8),(205,92,8),'keepsake',2.2)
tube('Thread to handle',[(151,69,6),(171,93,8),(203,39,8)],[.37,.29,.32],rush,'keepsake',5)
ell('Knotted ninth shadow',(283,252,23),(11,13,9),leather,root,(282,252,8,9))
for j in range(8):
    p=np.array((281,249+j,20));q=np.array([(165,202,0),(167,214,2),(161,229,-3),(145,242,0),(146,276,0),(125,312,2),(105,361,-1),(94,408,-8)][j])
    pts=[p*(1-t)+q*t+[0,(j+3)*1.4*math.sin(math.pi*t),2*math.sin(t*math.pi)] for t in np.linspace(0,1,20)]
    strand('Reed shadow fixed to mud',pts,.48,peat,f'shadow.{j}')
# Deep moss forms a concave bed; retain the luminous hollow opening above it.
for j in range(120):
    a=rng.uniform(0,math.tau);r0=math.sqrt(rng.random())
    q=np.array([132+19*r0*math.cos(a),208+7*r0*math.sin(a),-13+29*r0*math.sin(a)])
    ell('Bioluminescent moss on the inside sill',q,(rng.uniform(.75,1.8),rng.uniform(.5,1.2),1.5),lit if j%3 else moss,'shell')
for j in range(52):
    a=rng.uniform(0,math.tau);t=rng.uniform(.06,.91);p=wall(t,a);h=rng.uniform(5,16)
    tube('Frayed ends of the basket binding',[p,p+[1,h*.45,0],p+[rng.uniform(-3,3),h,2]],[.62,.38,.09],rush,'shell',5)
