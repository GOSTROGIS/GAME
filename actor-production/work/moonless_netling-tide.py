arms=[[(142,116,8),(103,149,6),(72,180,1),(47,212,-10)],[(192,113,10),(213,141,10),(239,175,3),(253,205,-10)]]
legs=[[(147,165,9),(119,190,6),(110,221,-3),(131,261,-16)],[(184,163,11),(172,190,8),(167,224,-4),(201,273,-16)]]
skeleton((165,169,6),(160,146,5),(128,114,1),arms,legs)
joint('cast.net',(153,322,-24),(155,274,-24),'hips')
handles={'knot':(153,322,-24),'A':(44,218,-17),'B':(255,218,-17),'C':(51,395,-25),'D':(254,400,-25)}
for name,p in handles.items():joint('net.'+name,p,np.array(p)+[0,10,0],'cast.net')
b.addbones(bones);swatch=(124,179,5,11)
organic('Compact blue-backed swimmer',[(122,113,4),(140,115,5),(161,125,5),(168,143,5),(164,163,7),(157,178,8)],[(13,11),(22,16),(29,20),(27,20),(22,16),(14,12)],'back')
ell('Compact frog pelvis',(163,165,7),(24,18,18),scale,'hips',(160,168,8,7))
organic('Moonless triangular skull',[(133,69,3),(129,81,4),(118,96,3),(105,116,1),(89,132,-4),(79,141,-7)],[(13,11),(22,17),(25,21),(21,16),(11,10),(1.5,3)],'skull',(122,85,11,10))
orbit((102,119,-14),9,'skull')
for j,(p,q,wd) in enumerate([((77,126,2),(78,48,3),7),((89,106,3),(92,23,6),12),((107,91,6),(123,22,7),14),((128,81,9),(143,28,13),11)]):
    fin('Blackwater dorsal sail',p,q,wd,3.3,'skull')
    branching(q,6,1,'skull')
for i in range(13):
    p=(rng.uniform(106,143),rng.uniform(68,90),rng.uniform(-7,8));branching(p,rng.uniform(8,22),1,'skull')
bodyparts(arms,legs,[[(8,7),(7.4,6),(6.4,5),(4,4)],[(10,9),(9,8),(7.6,6.8),(5.5,5)]],[[(16,14),(16,13),(14,12),(6,6)],[(18,14),(16,13),(13,11),(6,6)]])
for i,s in enumerate(['L','R']):
    q=np.array(arms[i][-1]);sg=-1 if not i else 1
    palm=q+[sg*3,5,-2];ell('Netling palm',palm,(6.6,8.7,4.2),scale,'palm.'+s)
    tips=[palm+[sg*(7+j*9),13+j*7,-j-1] for j in range(4)] if i else [(35,234,-18),(41,237,-21),(44,225,-22),(48,226,-18)]
    membrane('Thin netling hand web',palm,tips,'palm.'+s)
    q=np.array(arms[i][0])
    for j in range(6):
        fin('Horned shoulder scale',q+[0,j*1.7,j],q+[sg*(24+j*1.4),-7+j*4,j+4],5.1,3.2,'upper.'+s)
membrane('Web below folded left leg',legs[0][-1],[(98,308,-25),(113,303,-31),(126,316,-30),(142,290,-20)],'foot.L')
membrane('Web below folded right leg',legs[1][-1],[(172,322,-26),(191,323,-31),(202,338,-26),(217,302,-18)],'foot.R')
for j,(x,y,r,k) in enumerate([(150,161,8,'back'),(171,124,4,'back'),(174,187,6,'thigh.R')]):
    ell('Moonlit shell node',(x,y,-14),(r,r*1.05,r*.49),aqua,k)
    for a in [0,1.3,2.6]:filament('Veined shell over node',[(x+r*math.cos(a)*t,y+r*math.sin(a)*t,-17-.37*r*(1-abs(t))) for t in np.linspace(-1,1,9)],.56,k,horn)
mantle((161,147,8),28,15,50,'back',16)
def netpoint(u,v):
    top=np.array([44+211*u,217+92*(math.sin(math.pi*u)**.86),-18-6*math.sin(math.pi*u)])
    end=np.array([51+203*u,395+27*math.sin(math.pi*u)+5*u,-25-5*math.sin(math.pi*u)])
    pos=(1-v)*top+v*end;pos[0]+=2.6*math.sin(math.pi*v)*math.sin(u*7);pos[1]+=4.4*math.sin(2*math.pi*u+v*3)*math.sin(math.pi*v);pos[2]-=3*math.sin(math.pi*v)*math.sin(2*math.pi*u)
    return pos
def net_weights(u,v):
    mid=math.sin(u*math.pi)**1.4*(1-v)**2
    return {'net.A':(1-mid)*(1-u)*(1-v),'net.B':(1-mid)*u*(1-v),'net.C':(1-mid)*(1-u)*v,'net.D':(1-mid)*u*v,'net.knot':mid}
def netcord(UV,radius):
    pts=[netpoint(u,v) for u,v in UV];ob=b.tube('Knotted fishing line',pts,[radius]*len(pts),kelp,'cast.net',sides=6)
    ob.vertex_groups.clear()
    for i,(u,v) in enumerate(UV):
        for k,weight0 in net_weights(u,v).items():
            if weight0<.00001:continue
            g=ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k);g.add(list(range(i*6,(i+1)*6)),weight0,'REPLACE')
# Paired diagonal families cross actual open diamonds; only the wet bottom fringe has membranes.
for sign in [-1,1]:
    for start in np.arange(-1,2,.1666667):
        a,b0=sorted([(0-start)/(.50*sign),(1-start)/(.50*sign)])
        lo=max(0,a);hi=min(1,b0)
        if hi-lo<.015:continue
        netcord([(float(np.clip(start+.5*sign*v,0,1)),v) for v in np.linspace(lo,hi,17)],.61)
for u in [0,1]:netcord([(u,v) for v in np.linspace(0,1,28)],1.1)
for v in [0,1]:netcord([(u,v) for u in np.linspace(0,1,35)],.93)
for j in range(6):
    for i in range(7):
        u=np.clip(i/6+(j%2)*.083,0,1);v=j/6
        k=max(net_weights(u,v),key=net_weights(u,v).get);p=netpoint(u,v)
        link=[p+[.95*math.cos(a),1.15*math.sin(a),-.35*math.cos(a)] for a in np.arange(10)*math.tau/10]
        ring('Hand-tied fishing knot',link,.43,kelp,k)
for j in range(12):
    a=j*math.tau/12;p=netpoint(.5,0);filament('Central binding',[p+[2*math.cos(a),2*math.sin(a),0],p+[5*math.cos(a),5*math.sin(a),-1],p+[5.5*math.cos(a),5.5*math.sin(a),0]],.66,'net.knot',horn)
for j in range(18):
    u=j/17;p=netpoint(u,1);key='net.C' if u<.5 else 'net.D'
    tip=p+[(u-.5)*22,6+24*(.5+.5*math.cos(22*u)),.9]
    fin('Tattered shadow caught at the hem',p,tip,8.3,1.2,key,(49,398,3,5))
# Ring on the net frame provides a grip for throwing the entire assembly.
ell('Casting knot at the waist',netpoint(.5,0),(2.1,2.9,1.6),kelp,'cast.net')

