root='hips'
joint(root,(145,217,4),(146,193,4));joint('body',(145,200,4),(160,122,3),root)
joint('collar',(165,128,3),(167,100,-2),'body')
arms={'L':[(115,145,-2),(92,195,-9),(74,250,-21)],'R':[(184,148,7),(213,193,12),(258,222,1)]}
armr={'L':[(14,16),(12,14),(17,19)],'R':[(12,14),(11,14),(20,18)]}
legs={'L':[(131,233,2),(124,318,9),(117,401,14),(134,428,3)],'R':[(158,223,1),(178,326,-6),(211,419,-13),(231,457,-18)]}
tails={'back.L':[(131,191,19,22),(121,244,23,30),(92,314,28,33),(63,376,21,27),(50,400,18,4)],'back.R':[(176,192,22,18),(185,251,26,26),(199,319,21,19),(222,381,15,18),(222,403,10,4)],
       'panel.L':[(128,186,-11,21),(125,240,-19,24),(111,296,-18,21),(93,352,-13,19),(75,389,-12,4)],'panel.R':[(166,182,-19,20),(175,244,-20,26),(191,309,-19,26),(205,369,-16,23),(222,401,-14,10)],
       'tippet':[(147,178,-21,10),(144,212,-22,10),(149,264,-19,5),(151,331,-17,3)]}
exec((w/'breath-coat-controls.py').read_text())
horns=[[(153,103,2),(150,76,5),(137,45,5),(125,37,1),(109,58,-12)],
       [(165,101,-2),(170,74,-2),(177,43,-2),(185,30,-6),(197,35,-12)],
       [(175,108,3),(184,81,6),(195,69,4),(209,54,0),(225,70,-13)],
       [(149,112,0),(144,89,-5),(130,69,-6),(109,76,-9),(99,98,-14)],
       [(181,115,9),(189,95,17),(200,85,14),(214,91,10),(218,106,4)],
       [(150,116,6),(145,105,11),(133,94,11),(120,100,9),(113,113,2)]]
for i,pts in enumerate(horns):
    joint('tube.'+str(i),pts[0],pts[2],'collar');joint('bell.'+str(i),pts[2],pts[-1],'tube.'+str(i))
    end,u,v=frame(pts,1);pivot=end-unit(np.array(pts[-1])-np.array(pts[-2]))*.9
    joint('reed.'+str(i),pivot,pivot+v*7.,'bell.'+str(i))
tests[:]=[row for row in tests if not row[0].startswith('reed.')];b.addbones(bones)
clothpatch=(152,247,6.1,30)
torso=surface('Robed torso',[(142,222,7),(145,191,6),(151,158,3),(157,136,2)],[(24,20),(30,23),(39,26),(33,21)],leather,'body',(131,166,8,13),wrinkle=.06)
# A cap at the waist binds the coat panels to the hips.
surface('Rigid waist belt',[(145,218,5),(144,209,5)],[(27,19),(28,21)],plate,root,(145,204,11,3),N=48)
neck=surface('Hollow sockets collar',[(155,143,3),(162,129,0),(166,114,0),(167,100,1)],[(34,23),(28,22),(25,18),(22,15)],plate,'collar',(164,124,10,4),wrinkle=.025)
for t in [.45,.63,.86,.99]:hoop('Collar lip',neck,t,.94,copper,'collar')
exec((w/'breath-coat-skin.py').read_text())
for i,path in enumerate(horns):
    k='tube.'+str(i);end='bell.'+str(i);active='reed.'+str(i)
    def g(t,a):return blend(k,end,(t-.49)/.13)
    rr=[(4.35,4.4),(4.1,4.05),(3.4,3.4),(2.5,2.5),(2.85,2.85)]
    sh=surface('Open copper listening tube '+str(i),path,rr,plate,g,(159,120,2.4,3),wrinkle=.028,steps=34,N=22)
    for t in [.095,.17,.31,.48,.65,.82,.985]:hoop('Brass coupling',sh,t,.52,copper,k if t<.54 else end)
    p,u,v=frame(path,1);axis=unit(np.array(path[-1])-np.array(path[-2]))
    # Two faces of a small hinged reed: oxidized copper outside, luminous enamel behind.
    # Turning it half a revolution around the lip reveals or conceals this particular voice.
    loc=p-axis*.9
    for face,mat,delta in [('Luminous enamel',blue if i==0 else copper,.20),('Return',copper if i==0 else blue,-.20)]:
        c=loc+axis*delta
        verts=[c,*[c+2.3*(u*math.cos(a)+v*math.sin(a)) for a in np.arange(28)*math.tau/28]]
        put(face+' of voice '+str(i),verts,[(0,1+k,1+(k+1)%28) for k in range(28)],mat,active)
    tube('Indicator lever '+str(i),[p+u*2.55,p+u*3.35-axis*.8,p+u*3.45-axis*5.8],[.48,.48,.38],copper,active,7)
for tag,curve in [('L',[(118,139,-12),(139,146,-24),(153,156,-25),(165,174,-27),(152,180,-26),(139,171,-23),(133,155,-23)]),
                  ('R',[(178,135,-13),(180,148,-20),(192,158,-17),(198,171,-13),(188,174,-16),(181,163,-23)])]:
    rosette('Embossed listening conduit '+tag,curve,2.5,plate,'body')
# A continuous rear habit closes the gap between the swinging front panels.
back=surface('Long pleated assessor habit',[(145,213,8),(148,252,11),(147,317,12),(142,367,14)],[(26,21),(34,24),(52,29),(71,32)],leather,lambda t,a:blend(root,'back.L' if math.cos(a)>0 else 'back.R',(t-.18)/.43),clothpatch,slit=(-.18,math.pi+.16),wrinkle=.105)
for sgn,tag in [(-1,'L'),(1,'R')]:
    x=156+sgn*29
    strip('Layered coat shoulder '+tag,[(x,130,0,18),(x+sgn*6,139,-12,22),(x+sgn*8,149,-12,18),(x+sgn*9,157,-9,11)],plate,'shoulder.'+tag)
strip('Central leather stole',[(147,188,-16,17),(149,208,-18,20),(145,236,-21,16),(138,274,-14,10),(137,302,-12,4)],leather,'tippet')
