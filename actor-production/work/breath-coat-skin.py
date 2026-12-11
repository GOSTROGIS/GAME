for tag,arm in arms.items():
    def sleeve_ctrl(t,a):return blend('shoulder.'+tag,'cuff.'+tag,(t-.43)/.18)
    rr=armr[tag]
    skin=surface('Empty sleeve '+tag,arm,rr,leather,sleeve_ctrl,clothpatch,wrinkle=.052,N=42)
    for t in [.91,.975]:hoop('Raised cuff welt',skin,t,.92,copper,'cuff.'+tag)
    for j in range(19):
        ang=j*math.tau/14;pt=skin(1,ang);length=13+24*(.5+.5*math.sin(j*2.1+2))
        pts=[pt,pt+[.8,length*.39,1.3],pt+[-1.9,length*.73,.4],pt+[-3.4,length,-2]]
        tube('Frayed leather cuff',pts,[2.35,1.8,.99,.23],leather,'fringe.'+tag,7)
for tag,leg in legs.items():
    for idx,(n,rr) in enumerate([('thigh',[(9.1,10),(7.6,8.1)]),('shin',[(8.8,9.1),(5.9,7.6)]),('foot',[(5.3,6.1),(1.0,2.3)])]):
        p,q=np.array(leg[idx]),np.array(leg[idx+1]);mid=(p+q)*.5
        if n=='foot':mid[1]+=2.3;mid[2]-=3.1
        key=n+'.'+tag;skin=surface('Articulated boot '+key,[p,mid,q],rr,leather,key,clothpatch,steps=14,N=24)
        if idx<2:
            for t in [.05,.14,.8,.91]:hoop('Strapped leg ferrule',skin,t,.83,iron,key)
for name,rows in tails.items():
    strip('Weighted split coat '+name,rows,leather,name,fold=2.6)
