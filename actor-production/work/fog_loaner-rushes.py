root='hips';joint(root,(154,235,3),(152,209,4))
joint('cage',(152,221,3),(144,105,3),root);joint('hood',(148,103,1),(109,39,-6),'cage')
arms=[[(111,105,2),(95,171,4),(84,186,-6),(52,159,-11)],[(182,109,9),(208,165,12),(231,196,5),(263,229,-5)]]
legs=[[(138,229,4),(124,267,9),(102,315,0),(112,409,-10)],[(166,231,9),(182,270,14),(185,341,0),(219,423,-8)]]
limbs=[make_chain(('arm.' if i<2 else 'leg.')+str(i%2),p,('cage' if i<2 else root)) for i,p in enumerate(arms+legs)]
for i,x in enumerate([128,151,169]):joint('borrower.'+str(i),(x,211,-7),(x,140,-8),'cage')
for i,(x,y,z) in enumerate([(48,161,-12),(57,164,-11),(259,227,-6),(267,227,-4),(270,231,0)]):
    joint(f'debt.{i}',(x,y,z),(x+2,y+58,z-1),limbs[0 if i<2 else 1][-1])
b.addbones(bones)
ell('Knotted pelvis',(152,233,6),(20,15,11),leather,root,(151,233,12,8))
hood=[(151,103,3),(139,76,3),(126,48,0),(107,34,-3),(86,37,-6),(72,51,-9),(65,73,-13),(68,104,-17),(73,130,-22)]
bundled('Curved empty rush hood',hood,[11,13,13,13,15,17,14,7,.5],'hood',30)
for j in range(23):
    t=rng.uniform(.05,.44);p=spline(hood,t);x=rng.uniform(2,20);h=rng.uniform(6,26)
    tube('Frayed hood edge',[p,p+[x*.6,h*.5,2],p+[x,h,3]],[.85,.63,.13],rush,'hood',5)
for i,path in enumerate(arms+legs):
    bundled('Sinews of bundled cane',path,([8.5,7,4,3.5],[10,8,6,4],[11,10,7,3],[11,10,7,3])[i],limbs[i],13)
    if i>=2:spread('Rush foot',path[-1],limbs[i][-1],-1 if i==2 else .2,43,7)
    elif i==1:spread('Twisted loaner claw',path[-1],limbs[i][-1],.53,32,4)
    else:spread('Bent loaner claw',path[-1],limbs[i][-1],.2,24,4)
def cage(t,a):
    rx=np.interp(t,[0,.13,.39,.79,1],[17,36,50,38,18]);rz=rx*.69
    return np.array([148+7*t+rx*math.cos(a),232-150*t,3+rz*math.sin(a)])
for j in range(25):
    a=j*math.tau/25;ts=np.linspace(0,1,23);pts=[cage(t,a+.09*math.sin(6*t+j)) for t in ts]
    strand('Open rib of the fog cage',pts,1.23 if j%3 else 1.6,rush,'cage')
for j,t in enumerate([.02,.05,.12,.19,.30,.42,.55,.68,.78,.87,.95]):
    aa=np.arange(70)*math.tau/70
    pts=[cage(t+.009*math.sin(5*a+j),a) for a in aa]
    strand('Horizontal reed lashing',pts,1.08 if j%2 else 1.45,peat if j%3 else split,'cage',True)
# Flat silhouettes have real thickness and stand visibly separated in the cage.
shade=b.mat('Borrowed silhouette',(.014,.030,.027),0,.96);edge=glowmat('Pale green fog light',(.125,.177,.136),.29)
for i,(x,y,size,depth) in enumerate([(127,146,.76,-9),(150,146,1,-15),(171,157,.75,-1)]):
    key=f'borrower.{i}';shape=[(-3,0),(-5,3),(-4,9),(-2,12),(-6,15),(-9,31),(-8,40),(-6,39),(-4,26),(-4,46),(-5,63),(-2,64),(0,46),(2,63),(5,63),(4,44),(4,26),(8,38),(9,36),(6,17),(2,11),(4,6),(3,2)]
    boundary=[(x+size*u,y+size*v) for u,v in shape]
    panel('Borrowed outline',boundary,depth,depth+1.5,shade,key)
    strand('Silver lining of borrower',[(xx,yy,depth-.18) for xx,yy in boundary],.31,edge,key,True)
# Scattered drifting mist behind the captives leaves room to see the open ribs and other debts.
mist=b.mat('Breath on the rear reeds',(.18,.24,.205),0,.99)
mist.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.17
for j in range(24):
    t=rng.uniform(.18,.85);a=rng.uniform(.32,2.82);q=cage(t,a);q[2]-=2.5
    ell('Mist caught behind the borrowers',q,(rng.uniform(2,7),rng.uniform(4,12),1),mist,'cage')
for i,(p,q,r) in enumerate([((47,156,-12),(47,220,-12),3),((54,162,-12),(54,265,-12),5),((258,227,-6),(243,288,-9),5),((267,227,-4),(259,333,-3),5),((270,231,0),(273,350,2),6)]):
    hanging('Suspended debt',p,q,f'debt.{i}',r)
for j in range(23):
    a=rng.uniform(0,math.tau);p=cage(.08,a);h=rng.uniform(52,162);s=(p[0]-152)*.52
    pts=[p,p+[s*.17,16,2],p+[s*.36,h*.65,3],p+[s*.70,h,2]]
    tube('Trailing peat skirt',pts,[1.55,2.15,1.3,.16],peat,root,6)
