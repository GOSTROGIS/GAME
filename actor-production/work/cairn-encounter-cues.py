def offset(x,y,z):return size*np.array([x,y,z])
if slug=='cairn_hound':
    c=controls['jaw']
    a=surface(47,257);mid=surface(69,245)
    tube('Lower flint mandible',[c,mid+offset(0,-.006,-.008),a+offset(0,-.002,-.008)],[.025,.020,.007],'jaw',dark,9)
    for i in range(6):
        t=i/6;q=(1-t)*mid+t*c
        tube('Pale fractured tooth',[q,q+offset(-.005,0,.018+i%2*.005)],[.006,.0007],'jaw',edge,6)
    for k,c in controls.items():
        if k.startswith('scute.'):plate(k,c,.109,.038)
elif slug=='flint_pelt':
    for i,(k,c) in enumerate(controls.items()):
        for side in [-1,0,1]:
            q=c+offset(0,side*.033,-.018*abs(side))
            plate(k,q,.072+.018*math.sin(i),.021)
        q=c+offset(.023,-.02,.021);pebble('Flint striking facet',q,(.009,.004,.005),k,spark)
elif slug=='barrow_listener':
    # A slim broken dark lip at the inner bore sits on the displaced original ear.
    c=surface(116,233);pts=[c+offset(.018*math.cos(a),.020,.022*math.sin(a)) for a in np.linspace(0,math.tau,32)]
    tube('Inner listening bore',pts,[.0019]*len(pts),'pinna',dark)
elif slug=='graveheat_matron':
    for i,(k,c) in enumerate(controls.items()):
        c=c+offset(0,-.010,0)
        pebble('Cavity behind the nursery stone',c,(.032,.012,.019),'spine',dark)
        for sign in [-1,1]:
            pebble('Eye in the cairn',c+offset(sign*.010,-.011,0),(.005,.004,.004),'spine',spark)
        pebble('Movable shale lid',c+offset(0,-.018,0),(.033,.009,.020),k,shale)
elif slug=='lichen_back':
    for i,(k,c) in enumerate(controls.items()):
        for j in range(3):
            q=c+offset((j-1)*.018,0,-abs(j-1)*.007)
            tip=q+offset(.005,0,.017+.005*((i+j)%3))
            tube('Lichen fruiting stalk',[q,tip],[.004,.0026],k,dark)
            pebble('Pale underside of lichen cap',tip,(.015,.012,.0025),k,edge)
            pebble('Ochre cap',tip+offset(0,0,.003),(.015,.012,.0045),k,lichen)
elif slug=='antlered_cairn':
    # Original floating stones have been rebound by actual connected component.
    for k,c in controls.items():
        pebble('Fractured edge on orbiting stone',c,(.016,.008,.009),k,shale)
    for x,y,dx,dy in [(49,111,12,-30),(87,127,15,-29),(199,112,-12,-34),(227,109,15,-32)]:
        start=surface(x,y)
        tube('Slender divided antler tine',[start,start+offset(.009,-.015,.025),start+offset(dx/500,-.028,-dy/460)],[.015,.008,.001],'skull',edge)
elif slug=='warm_cairn_ram':
    # Restore the load-bearing shank above the far hind hoof. The source
    # reconstruction left this hoof as a floating island beneath the belly.
    leg=limbs[3]
    fitted=[pos(fit_distal_depth(q,f)) for q,f in zip(leg,(.18,.65,.93,1))]
    for n,a,z,ra,rz in zip(('hind.R.upper','hind.R.shin','hind.R.foot'),fitted,fitted[1:],(.067,.050,.040),(.050,.038,.048)):
        mid=(a+z)*.5
        tube('Weathered hind limb',[a,mid,z],[ra,ra*.51+rz*.49,rz],n,shale,15)
        pebble('Hock stone',z,(rz,rz,rz),n,shale)
    for i,(k,c) in enumerate(controls.items()):
        # A broad tapered pair of spirals is mounted proud of the stone head.
        # Real channels between turns and an inset fault follow each whorl.
        pts=[];glints=[];rr=[]
        for j,t0 in enumerate(np.linspace(0,1,120)):
            ang=(.2+1.38*t0)*math.tau;rad=(.118 if i else .084)*(1-.81*t0)
            q=c+offset(rad*math.cos(ang)*(.94 if i else .63),-.027-.048*t0,rad*math.sin(ang))
            pts.append(q);rr.append(.018*(1-.69*t0));glints.append(q+offset(0,-rr[-1],0))
        tube('Weathered channelled whorl',pts,rr,'skull',shale,12)
        for start in [8,30,52,74,96]:
            tube('Amber fault segment',glints[start:start+15],[.0022]*15,k,spark,6)
