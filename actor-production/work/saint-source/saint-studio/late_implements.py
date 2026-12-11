"""Pattern-cut shroud, balance trays, wagon wheel and graft: details large enough to read in play."""
if kind=='shears':
    # The upper edge sags between two attachment points, then creases radiate from the lifted fingers.
    for key in list(parts):
        if key[0].startswith('Implement · veiling'):del parts[key]
    vs=[];uv=[];fs=[];N=30;L=40;ed=[[],[]];bottom=[]
    for j in range(L+1):
        t=j/L
        for i in range(N+1):
            f=i/N
            x=177+54*f+(.5-f)*5*t+f*15*t
            top=116-28*f+13*sin(pi*f)**1.3
            hem=203+32*f+9*sin(pi*f)+4*sin(9*f+.4)
            y=top*(1-t)+hem*t+2.4*sin(17*f*(.65+t*.35))*t
            dep=front-4-9*(1-f)+5.6*sin(5*pi*f+t)*(.33+.68*t)+2*cos(11*f+6*t)
            p=V((x,y,dep));vs.append(p);uv.append(proj(p))
            if i in (0,N):ed[int(i==N)].append(p)
            if j==L:bottom.append(p)
    for j in range(L):
        for i in range(N):
            if j>L*.83 and (i in [3,9,18,24] and (j+i)%6 in [0,1]):continue
            k=j*(N+1)+i;fs.append((k,k+1,k+N+2,k+N+1))
    geom('Patient shroud · scalloped suspended linen',paint,vs,fs,pk,uv)
    for line in ed+[bottom]:pipe('Patient shroud · bound selvedge',line,[.36,.25],pk,linen,6,len(line)-1)
    for j in range(21):
        f=(j+.3)/21;p=curve(bottom,f)
        pipe('Patient shroud · loose warp end',[p,p+V((.3,1.4,-.3)),p+V((.86*sin(j),2.1+.52*(j%4),-.6))],[.16,.09,.045],pk,linen,4,5)
elif kind=='wheel':
    # Notched radial rim is the diameter of the raised left wing's shoulder, distinct from the halo.
    r=35;roundel(tx,ty,r,r*.99,1.4,front-1,silk);roundel(tx,ty,r-2,r*.99-2,.68,front,rim)
    for j in range(10):
        a=tau*j/10;ps=[]
        for k in range(4):
            f=k/3;ang=a+.15*sin(pi*f);ps.append((tx+cos(ang)*(5+f*(r-6)),ty+sin(ang)*(5+f*(r-6)),front+2*sin(pi*f)))
        pipe('Wheel · bent bedstead spindle',ps,[1.15,.72,1.04],pk,rim,8,13)
        x=tx+r*cos(a);y=ty+r*sin(a);orb('Wheel · iron nail',(x,y,front+1),(1.4,1.4,.9),pk,brass if 'brass' in globals() else silk)
    for sign in [-1,1]:
        stick([(238+sign*1.1,148),(238+sign*5.6,154),(238+sign*5.0,164),(238,168)],.83,silk,'Lantern · arched cage')
    ribbon('Rider · knee exposed by riding slit',[(158,152,18),(156,176,22),(153,201,24),(152,226,23)],[4.5,5.7,5.6,2.8],'thigh.L',paint,.66)
elif kind=='scale':
    for sign in [-1,1]:
        x=tx+sign*24;y=uy+(4 if sign<0 else -4)
        roundel(x,y,8.2,1.8,.7,front+.88,rim)
        for j in range(3):
            a=tau*j/3-.3;orb('Dish · weighed enamel tooth',(x+3.6*cos(a),y-.7-1.45*sin(a),front+.2+j*.38),(1.6,2.2,1.2),pk,bone,10,7)
        for j in range(5):
            across=sign*(9+3*j);roundel(tx+across,ty+15+.30*j,1.7,1.4,.32,front,rim)
    orb('Sample · pearl molar',tuple(arms[0][-1]+V((1.8,4,2))),(2.7,3.7,2.1),'hand.R',bone,12,7)
elif kind=='thorn':
    for j in range(11):
        yy=ty+6+j*10;sign=(-1)**j
        for k in range(2):
            b=p3((tx+sign*(3+2*k),yy-2*k),front)
            ribbon('Graft · translucent leaf bud',[b,b+V((sign*4,-5,1)),b+V((sign*(8+3*k),-9-k,2))],[.5,2.3,.06],pk,pinion,.74)
elif kind=='keys':
    handpoint=arms[1][-1]
    bunch=p3((ux,uy),front)
    ps=[handpoint+V((0,2,1)),handpoint.lerp(bunch,.40)+V((-2,1,0)),bunch+V((0,-2,0))]
    pipe('Ward keys · leather suspension',ps,[.91,.68,.55],'hand.L',silk,8,14)
    for j in range(8):
        p=curve(ps,j/8);loop('Ward keys · interlocking brass links',p,.67 if j%2==0 else 1.04,1.25,'hand.L',rim,.27,17)
    loop('Ward keys · master ring',bunch+V((0,2,0)),5.1,4.2,'hand.L',rim,.70,38)
    for component in parts.values():
        vertices,faces,uvs,groups=component
        for i,(xx,yy,zz) in enumerate(vertices):
            if groups[i]=='implement' and 300-zz/scale>130:groups[i]='hand.L'
