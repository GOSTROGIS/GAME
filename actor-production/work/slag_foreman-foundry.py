hips=(150,265,8);chest=(160,177,4);head=(157,105,0)
arms=[[(104,128,1),(79,178,5),(53,278,-1),(39,330,-8)],[(217,128,8),(240,178,10),(258,279,1),(249,359,-6)]]
legs=[[(119,259,5),(104,313,6),(89,396,1),(58,430,-26)],[(172,259,10),(187,313,12),(204,408,3),(186,447,-22)]]
ksetup(hips,chest,head,arms,legs)
hub=np.array([160,147,39]);joint('clock',hub,hub+[0,-29,0],'furnace')
def sector(a,rad,z):
    return hub+np.array([rad*math.sin(a),-.94*rad*math.cos(a),z])
for i in range(12):
    a=i*math.tau/12;mid=sector(a,130,0);joint(f'mark.{i:02d}',mid,sector(a,140,-2),'clock')
joint('tongs',arms[0][-1],(27,384,-12),'hand.L');joint('rake',arms[1][-1],(245,437,-15),'hand.R')
b.addbones(bones)
for i,side in enumerate(['L','R']):
    hands(arms[i],side,14 if not i else 15,True);boots(legs[i],side,34)
    p=np.array(arms[i][0]);v=unit(np.array(arms[i][1])-p)
    spindle('Overseer shoulder bell',p-4*v,p+15*v,[(0,14,10),(.3,19,15),(1,16,13)],'arm.'+side)
    p=np.array(legs[i][1]);q=np.array(legs[i][2]);v=unit(q-p)
    for t in [.11,.72]:
        c=p+t*(q-p);spindle('Braced greave flange',c-3*v,c+3*v,[(0,21,17),(1,21,17)],'shin.'+side)
claw(arms[0][-1],(23,390,-14),'tongs',17)
tube('Rake grip',[(249,357,-5),(249,379,-9),(244,391,-12)],[4.8,4.9,3.3],plate,'rake',14)
tube('Rake bridge',[(224,388,-10),(271,394,-12)],[5,5],plate,'rake',9)
for j in range(4):
    p=np.array([225+14*j,389+1.5*j,-12]);grub('Rake tine',[p,p+[-3,25,-3],p+[-8,49,-6]],[4.1,3.6,1.7],plate,'rake')
furnacebody((156,218,4),(152,269,6),[(0,34,27),(.12,42,30),(.71,46,33),(.86,48,32),(1,39,28)],root)
spindle('Bolted hip apron',(148,256,7),(149,282,7),[(0,34,20),(.6,32,22),(1,22,17)],root)
furnacebody((165,111,4),(158,218,5),[(0,32,24),(.17,53,34),(.49,44,30),(.67,37,27),(1,28,22)],'furnace')
for j in range(18):
    a=j*math.tau/18;u=np.array([math.cos(a),0,.75*math.sin(a)])
    p=np.array([157,105,3])+31*u;q=np.array([159,133,2])+62*u
    # Flattened radial shoulder plates sit above a separate black grate.
    spindle('Slatted foreman gorget',p,q,[(0,2.2,2.3),(.32,2.9,2.6),(1,4.2,2.1)],'furnace',N=8)
spindle('Neck bearing',(156,97,2),(156,113,2),[(0,16,13),(1,21,15)],'furnace')
front_kiln('Watchman visor',(155,50,0),(159,109,1),20,'helmet',.36)
# The hot sectors are separate shallow castings with beveled gaps and real bridges.
for i in range(12):
    k=f'mark.{i:02d}';mid=i*math.tau/12;V=[];UV=[];F=[];N=12
    for j in range(N+1):
        a=mid+(j/N-.5)*.409
        for rad,d in [(119,-2),(121,-4),(141,-4),(144,-1),(144,4),(141,6),(121,6),(119,4)]:
            q=sector(a,rad,d);V.append(q);x,y=q[:2]
            # Back plates are dark iron with a rim warmed by the open furnace.
            if d>0:x,y=101+(rad-131)*.29,371+(j/N-.5)*13
            UV.append((x/320,1-y/480))
        if j:
            for h in range(8):
                ix=(j-1)*8;hh=(h+1)%8;F.append((ix+h,ix+hh,ix+8+hh,ix+8+h))
    F.extend([tuple(range(7,-1,-1)),tuple(range(8*N,8*N+8))])
    ob=put('Clock sector of the mandatory shift',V,F,plate,k,UV)
    for f in ob.data.polygons:f.use_smooth=False
    for rad in [121,141]:
        pts=[sector(mid+d,rad,-4.55) for d in np.linspace(-.201,.201,N+1)]
        tube('Rolled rim of clock plate',pts,[.72]*(N+1),edge,k,7)
    for d in [-.178,.178]:
        for rr in [122,140]:fastener(sector(mid+d,rr,-4.55),1.45,k)
    if i!=1:
        pts=[sector(mid+d,122.5,-4.68) for d in np.linspace(-.17,.17,13)]
        tube('Molten clock index',pts,[.60]*len(pts),coal,k,6)
    for rr in [125,135]:
        pts=[sector(mid+d,rr,1) for d in np.linspace(.20,.33,5)]
        tube('Short clock hinge bridge',pts,[1.75]*5,black,'clock')
for a in [2.65,3.6]:
    q=sector(a,125,1);tube('Back attachment for clock',[(158,154,20),(158,166,35),q],[4.6,3.4,2.5],black,'clock',9)
