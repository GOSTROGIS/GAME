patch=(151,242,9,22);arms=[[(90,158,4),(80,182,0),(104,150,-28)],[(203,153,3),(236,176,-2),(229,119,-21)]]
legs=[[(124,262,4),(103,354,1),(78,445,-9)],[(170,260,7),(191,350,16),(226,447,0)]]
body((148,249,3),(141,127,0),(140,43,0),arms,legs)
joint('mirror',(133,132,-29),(151,60,-29),'sleeve.L')
corners=[(139,53),(195,54),(193,132),(142,132)]
for i,(x,y) in enumerate(corners):joint('seal.'+str(i),(x,y,-36),(x+2,y-11,-36),'mirror')
b.addbones(bones);limbs(arms,legs,(16,12,9),(16,11,11))
outer('Mirrorkeeper tunic',[(144,120,1,23,20),(145,145,3,56,33),(145,187,3,50,30),(146,235,4,43,25),(148,257,5,49,30)],'chest')
outer('Split coat',[(147,235,3,45,29),(146,280,4,56,36),(144,352,6,67,40),(142,424,8,83,47)],root,(-3.12,2.9),fold=3.6,wear=14)
for j in range(12):
    x=96+j*8.8;off=(j-5.5)*11;y=420+23*math.sin(j*1.7)
    pennon('Loose leaf of salt linen',[(x,228,-14),(x+off*.25,298,-24),(x+off*.7,369,-31),(x+off,y,-25)],[6,10,11,.5],root,2,4)
hood((143,78,3),40,52,mirror=False)
collar(147,140,24,'chest',32)
panel('Bronze mirror casing',[(132,48),(204,48),(204,141),(131,141)],-33,-24,gold,'mirror')
o=panel('Imperfect blue silver',[(139,54),(198,54),(198,135),(138,135)],-35,-32,plate,'mirror');o.data.materials[0]=glass
for i,(x,y) in enumerate(corners):
    s=-1 if i in [0,3] else 1
    panel('Turned bronze seal',[(x-6,y-7),(x+6,y-7),(x+9*s,y+3),(x+3,y+9),(x-6,y+6)],-40,-35,plate,'seal.'+str(i))
    ell('Seal pivot',(x,y,-41),(2,2,1),gold,'seal.'+str(i))
for i,s in enumerate('LR'):
    shoulder=np.array(arms[i][0]);elbow=np.array(arms[i][1]);sg=(-1,1)[i]
    for j in range(7):
        c=shoulder+[sg*(j*.8-1),j*.9,2*j-5]
        pennon('Layers of the free sleeve',[c,(c+elbow)*.5+[sg*10,3,j],elbow+[sg*(12+j),12+2*j,2*j],elbow+[sg*(16+1.2*j),50+5*j,4+j]],[6,9,7,.4],'arm.'+s,2.0,4)
rear_mantle(147,134,420,52,86,20,root,'full')
