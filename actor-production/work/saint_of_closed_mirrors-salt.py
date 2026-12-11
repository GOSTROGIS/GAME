patch=(93,188,12,32);joint(root,(160,274,5),(163,199,4));joint('vault',(163,222,3),(162,52,3),root)
legs=[[(107,253,2),(95,344,0),(83,442,-4)],[(205,254,14),(207,345,19),(222,421,6)]]
for i,s in enumerate('LR'):
    joint('thigh.'+s,legs[i][0],legs[i][1],root);joint('foot.'+s,legs[i][1],legs[i][2],'thigh.'+s)
count=24
def segment(a,t):
    # An uneven shrine outline narrows around a long empty central chamber.
    cx=163+5*math.sin(a);cy=159
    rx=24*(1-t)+(98+6*math.sin(5*a)+2.2*math.cos(13*a))*t
    ry=69*(1-t)+(130+8*math.sin(7*a)+4*math.cos(11*a))*t
    return np.array([cx+rx*math.cos(a),cy+ry*math.sin(a),0.])
for i in range(count):
    a=i*math.tau/count;q=segment(a,.19);q[2]=-24
    joint('mirror.'+str(i),q,q+[4*math.cos(a),4*math.sin(a),12],'vault')
b.addbones(bones)
for i,s in enumerate('LR'):
    p,e,tip=map(np.array,legs[i]);surface('Pillar thigh',[p,(p+e)/2,e],[(24,18),(24,21),(19,17)],leather,'thigh.'+s,patch,wrinkle=.04)
    surface('Leg of mirror fragments',[e,(e+tip)/2,tip],[(19,16),(24,21),(28,23)],leather,'foot.'+s,patch,wrinkle=.06)
    ell('Shrine foundation boot',tip+[3,2,-7],(35,13,27),plate,'foot.'+s,patch)
for i in range(count):
    ang=i*math.tau/count;da=math.pi/count
    for band in range(3):
        t0,t1=[(.23,.55),(.51,.80),(.76,1.0)][band]
        V=[];F=[]
        for depth in [-23,21]:
            for a,t in [(ang-da*.96,t0),(ang+da*.96,t0),(ang+da,t1),(ang-da,t1)]:
                q=segment(a,t);q[2]=depth+3*math.cos(2*a+band);V.append(q)
        F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        put('Beveled masonry surrounding the void',V,F,plate,'vault')
        for a0,z in [(0,-22),(1,-21)]:
            q=segment(ang+(a0-.5)*da,t1);q[2]=z;ell('Rivet in the mirror wall',q,(1.3,1.5,1.1),gold,'vault')
    k='mirror.'+str(i)
    V=[]
    for depth in [-26,-22]:
        for a,t in [(ang-da*.92,.04),(ang+da*.92,.04),(ang+da*.85,.36),(ang-da*.85,.36)]:
            q=segment(a,t);q[2]=depth+.75*math.cos(a);V.append(q)
    F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];ob=put('Separate hinged mirror',V,F,plate,k);ob.data.materials[0]=glass
    for j in range(4):seam('Tarnished mirror frame',[V[j],V[(j+1)%4]],.85,k,gold)
    p=segment(ang,.95);p[2]=2;tip=p+[7*math.cos(ang),13*math.sin(ang),3]
    tube('Point of the shrine roof',[p,tip],[4.7,.45],plate,'vault',6)
for i,(x,y,rx,ry) in enumerate([(51,198,9,26),(259,125,12,27),(191,292,10,21)]):
    k='mirror.'+str([10,22,5][i]);lens('Outer hanging looking glass',(x,y,-22),rx,ry,4,k)
ell('Keystone beneath the empty chamber',(160,278,6),(15,9,12),plate,root,patch)
