patch=(135,242,10,18);arms=[[(99,126,1),(97,159,-2),(119,182,-18)],[(172,126,4),(192,174,4),(208,231,-8)]]
legs=[[(133,246,1),(143,330,-3),(157,408,-14)],[(153,244,8),(144,315,18),(138,375,12)]]
joint('ground',(100,427,30),(118,427,30))
body((144,221,2),(146,106,0),(150,43,-1),arms,legs);bones[1]=(*bones[1][:3],'ground')
figs=[(38,220,2,-1),(275,128,6,1),(267,286,2,1)]
for i,(x,y,z,s) in enumerate(figs):joint('foretelling.'+str(i),(x,y-16,z),(x+s*12,y+35,z),'ground')
b.addbones(bones);limbs(arms,legs,(11,9,6),(14,11,8))
ell('Salt at the oracle footprint',(157,429,20),(10,.6,5),salt,'ground')
hood((147,71,0),28,35);collar(145,103,19,'chest',24,3)
outer('Braided bodice',[(146,98,0,17,16),(142,121,3,39,23),(141,155,2,34,23),(143,197,1,29,18),(144,213,1,33,19)],'chest')
outer('Oracle undercoat',[(143,200,4,32,20),(143,257,4,40,24),(142,319,5,48,27),(138,371,8,49,30)],root,(-2.48,2.51),fold=3.1,wear=7)
for i,(x,ex) in enumerate([(107,43),(118,52),(127,72),(142,101),(156,185),(170,204),(178,212)]):
    y=370+18*math.sin(i*2)
    pennon('Separate oracle robe',[(x,201,2-i*.7),(x+(ex-x)*.28,263,-18),((x+ex)*.50,318,-20),(ex,y,-11)],[5,9,10,.5],root,2.8,8)
for i,(x,y,z,s) in enumerate(figs):
    k='foretelling.'+str(i);base=np.array([x,y,z]);ell('Apparition face',base+[0,-42,0],(5.5,8,3),plate,k)
    tube('Salt figure spine',[base+[0,-32,0],base+[s*2,-20,1],base+[0,5,0]],[2.1,3.5,2.2],plate,k,7)
    arms2=[(-1,-6,-18,-19,8),(1,15,-17,22,-35)] if i==1 else ([(-1,-16,-23,-23,-4),(1,17,-37,33,-40)] if i==2 else [(-1,-10,-14,-22,10),(1,15,-12,17,8)])
    for sg,ex,ey,hx,hy in arms2:
        pts=[base+[sg*4,-28,0],base+[ex,ey,-1],base+[hx,hy,-3]]
        tube('Prophesied gesture',pts,[2.5,1.8,.9],plate,k,7)
    for sg in [-1,1]:
        pts=[base+[sg*3,3,0],base+[sg*(7+i*2),21,2],base+[sg*(15+i*4),42+6*sg,0]]
        tube('Striding salt eidolon',pts,[2.6,2.3,.8],plate,k,7)
    for j in range(22):
        q=base+[rng.uniform(-5,5),rng.uniform(-30,4),rng.uniform(-2,2)]
        ell('Flake of divination',q,(rng.uniform(1,2.5),rng.uniform(2,4),1.1),plate,k)
    origin=np.array((144+s*29,115+13*i,-4));P=[origin,origin+[s*26,26+i*12,1],base+[s*-16,-13,0],base+[0,-20,0]]
    points=[spline(P,t) for t in np.linspace(0,1,35)]
    ob=b.tube('Thread to the apparition',points,[.48]*35,thread,'chest',sides=6);ob.vertex_groups.clear()
    for j,t in enumerate(np.linspace(0,1,35)):
        for n,v in [('chest',1-t),(k,t)]:
            if v:
                g=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n);g.add(list(range(j*6,j*6+6)),v,'REPLACE')
rear_mantle(144,112,371,37,64,17,root,'oracle')
