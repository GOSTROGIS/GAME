root='hips';joint(root,(135,238,3),(133,220,2));joint('cloak',(135,215,2),(133,143,2),root)
joint('mask',(140,148,1),(136,91,-8),'cloak');joint('prediction',(246,297,21),(258,207,21),root)
arms=[[(108,155,3),(81,184,3),(65,210,1),(46,264,-9)],[(160,151,3),(201,175,5),(211,199,2),(231,262,-8)]]
legs=[[(140,235,1),(122,276,-3),(115,312,-6),(101,394,-15)],[(150,231,9),(149,276,17),(154,324,13),(143,385,9)]]
limbs=[make_chain(('arm.' if i<2 else 'leg.')+str(i%2),path,'cloak' if i<2 else root) for i,path in enumerate(arms+legs)]
joint('wand',(43,266,-9),(16,340,-17),limbs[0][-1])
for i in range(5):
    joint(f'salt.line.{i}',(145,126+4*i,-21),(245,211+19*i,16),'mask')
b.addbones(bones)
ell('Diviner pelvic knot',(139,235,4),(17,13,12),leather,root)
reed_coat([(132,142,1),(134,160,3),(132,187,4),(133,206,3),(135,236,3)],[11,20,16,18,21],'cloak',28)
for i,path in enumerate(arms+legs):
    bundled('Braided divining limb',path,([8,8,6,3],[8,7,5,3],[11,10,7.5,4],[9,9,6.5,3])[i],limbs[i],18)
    if i>=2:spread('Long knotted cane foot',path[-1],limbs[i][-1],-.68 if i==2 else -.31,49 if i==2 else 31,6)
    else:spread('Rush-spindle hand',path[-1],limbs[i][-1],-.45 if i==0 else .31,21,4)
hood=[(121,151,4),(119,110,8),(118,70,4),(124,66,1),(135,79,-5)]
bundled('Peat hood',hood,[12,14,7,7,12],'mask',21)
path=[(136,77,-6),(143,95,-10),(145,119,-15),(151,145,-16),(155,174,-15),(156,195,-14)]
surf=bundled('Long salt-veined mask',path,[6,18,19,12,5,.45],'mask',10)
salt=glowmat('Pale salt in the clefts',(.33,.35,.29),.18)
for j in range(10):
    a=(j/10)*math.tau;t0=rng.uniform(.03,.18);ts=np.linspace(t0,rng.uniform(.70,.94),24)
    def channel(t):return surf(t,a+.23*math.sin(10*t+j)+.04*math.sin(27*t-2*j))
    pts=[channel(t) for t in ts];strand('Crystalline mask vein',pts,.42,salt,'mask')
    for t in [.28,.5,.68]:
        end=min(.97,t+.105);new=[surf(v,a+.23*math.sin(10*t+j)+.04*math.sin(27*t-2*j)+1.6*(v-t)) for v in np.linspace(t,end,8)]
        strand('Fine branching salt deposit',new,.23,salt,'mask')
for j in range(14):
    a=j*math.tau/14;p=np.array([121,68,3]);v=np.array([math.cos(a)*rng.uniform(7,23),rng.uniform(-23,-7),math.sin(a)*12])
    tube('Crown of salt wicker', [p,p+.45*v,p+v], [1.03,.64,.1],rush,'mask',6)
for j in range(7):
    x=90+j*9
    hanging('Diviner token',(x,155+6*math.sin(j),-7),(x-8,218+19*math.cos(j),-12),'cloak',3.7)
hanging('Wrist token',(46,263,-11),(50,300,-12),limbs[0][-1],3.2)
tube('Divining spindle',[(46,260,-9),(39,282,-11),(23,315,-15),(10,354,-17)],[1.5,1.85,1.15,.15],rush,'wand',7)
# The predicted runner is an open salt contour with the source pose and empty interior.
outline=[(273,158),(282,154),(288,158),(290,164),(288,173),(285,181),(279,186),(276,195),
(283,202),(287,218),(296,238),(306,256),(309,271),(309,281),(304,291),(302,291),(305,279),
(302,269),(301,277),(298,278),(299,263),(290,249),(280,235),(274,221),(267,238),(260,252),
(260,264),(267,280),(273,301),(278,315),(278,321),(269,338),(259,362),(253,388),(252,404),
(260,415),(256,415),(246,412),(243,408),(244,383),(248,355),(252,332),(259,322),(246,307),
(240,297),(237,322),(234,328),(218,335),(201,346),(191,359),(187,371),(182,375),(183,363),
(191,347),(208,331),(226,319),(230,298),(229,281),(226,267),(222,252),(222,235),(213,234),
(201,245),(193,250),(189,251),(188,248),(194,240),(206,229),(217,220),(235,208),(242,195),
(246,190),(250,187),(256,186),(264,186),(269,180),(270,166)]
silver=glowmat('Salt outline of the predicted step',(.32,.34,.32),.39)
line=[(x,y,20+1.5*math.sin(y*.025)) for x,y in outline];strand('Empty silhouette one dodge ahead',line,.68,silver,'prediction',True)
for i,(p,q) in enumerate([((150,126,-18),(273,206,20)),((151,143,-18),(215,237,20)),((148,163,-16),(252,266,19)),((131,214,-16),(278,220,19)),((157,260,-14),(248,294,20))]):
    ob=tube('Salt prediction filament',[p,.55*np.array(p)+.45*np.array(q),q],[.39,.39,.39],salt,f'salt.line.{i}',6)
    start=ob.vertex_groups[f'salt.line.{i}'];end=ob.vertex_groups.new(name='prediction')
    for k,weight in enumerate([0,.45,1]):
        indices=list(range(6*k,6*k+6));start.add(indices,1-weight,'REPLACE');end.add(indices,weight,'REPLACE')
