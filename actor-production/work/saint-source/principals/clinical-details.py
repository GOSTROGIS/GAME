# Draperies, pierced carapace and hand-worked brass details catch the stage light at combat size.
def drape(corners,key,phase=0):
    ul,ur,lr,ll=[V(p)*sc for p in corners];vs=[];uv=[];fs=[];N=15;M=20
    for i in range(M):
        t=i/(M-1)
        for j in range(N):
            u=j/(N-1);q=ul.lerp(ur,u).lerp(ll.lerp(lr,u),t)
            q.y+=sc*(.018+.034*t)*math.sin(5*math.pi*u+.65*t+phase)
            q.z-=sc*.038*math.sin(math.pi*u)*(1-t)+sc*t*t*(.012*math.sin(tau*3.5*u))
            vs.append(q);uv.append((u*1.6,t*3.5))
    for i in range(M-1):
        for j in range(N-1):a=i*N+j;fs.append((a,a+1,a+N+1,a+N))
    geometry(fabric,vs,fs,key,uv)
    for j in [0,N-1]:
        ps=vs[j::N];pipe(ps,[.0028*sc,.0019*sc],key,vellum,5,1)
# Repeat the painted pearlescent flecks with browned pores along the back of each wing arch.
for side,s in [('L',1),('R',-1)]:
    hinge='wing.'+side
    for j in range(15 if vesper else 12):
        t=j/(14 if vesper else 11)
        if vesper:q=V((s*(.19+.52*t),.115+.097*t,1.70+.58*t**1.3))*sc
        else:q=V((s*(.15+.40*t),.10+.12*t,1.66+.17*math.sin(t*math.pi)-.05*t))*sc
        w0=(.028+.012*math.sin(j*1.87))*sc
        tor(q,(s,.17,.18),(0,.32,1),w0,w0*.72,.0033*sc,hinge,bone,18)
        if j%2==0:
            pipe([q,q+V((s*.034,.006,.029))*sc,q+V((s*.067,.021,.049))*sc],[.0076*sc,.0058*sc,.0013*sc],hinge,pearl,7)
    if vesper:
        drape([(s*.24,.015,1.69),(s*.48,-.16,1.40),(s*.48,-.11,.33),(s*.29,.02,.70)],'arm.'+side,.31*s)
        drape([(s*.42,-.11,1.40),(s*.55,-.27,1.34),(s*.48,-.18,.55),(s*.33,-.025,.28)],'forearm.'+side,.60*s)
        # Ornamental beaten leaves embroidered down each stole.
        for j in range(14):
            u=j/13;c=V((s*(.14+.038*u),-.168-.054*u,1.63-1.48*u))*sc
            a=c+V((0,-.003,-.031))*sc;b=c+V((s*.010,-.004,-.010))*sc;e=c+V((s*.010,-.004,.019))*sc
            pipe([a,b,e],[.002*sc,.0025*sc,.00045*sc],'chest',gold,5)
            if j%3!=0:pipe([a,c+V((-s*.013,-.005,-.011))*sc,c+V((-s*.017,-.003,.004))*sc],[.0018*sc,.0022*sc,.0004*sc],'chest',edge,5)
        # Layered hood comes around the rear skull, leaving the painted face clear.
        ps=[(s*.056,.075,2.25),(s*.108,.075,2.13),(s*.115,.096,1.96),(s*.146,.101,1.82),(s*.216,.085,1.68)]
        strip([V(q)*sc for q in ps],[.040*sc,.054*sc,.057*sc,.069*sc,.080*sc],'head',fold=.020*sc)
    else:
        # Irregular pores taper into solid bony bars at the elbow; the forearms retain recognizable human hands.
        a,b=shoulders[side],elbows[side];l=(b-a).normalized();u=l.cross(V((0,1,0))).normalized();v=l.cross(u)
        for j in range(24):
            t=(j+.5)/24;theta=(j*2.39996323+.27*s);rr=(.064*(1-t)+.041*t)*sc
            n=math.cos(theta)*u+math.sin(theta)*v;c=a.lerp(b,t)+n*rr
            if j%4:
                tor(c,l,(-math.sin(theta)*u+math.cos(theta)*v),(.020+.009*math.sin(j*2.4))*sc,(.009+.006*abs(math.cos(j*1.1)))*sc,.0033*sc,'arm.'+side,bone,18)
            if j%3==0:orb(c,(.014*sc,.012*sc,.017*sc),'arm.'+side,skin,10,7)
        for j in range(5):
            t=j*.12+.05;q=a.lerp(b,t)+V((s*.024,-.055,.0))*sc;e=a.lerp(b,t+.27)+V((s*.024,-.048,0))*sc;pipe([q,q.lerp(e,.46)+V((-.012*s,-.005,.008))*sc,e],[.0031*sc,.0020*sc,.00065*sc],'arm.'+side,gold,6)
        for j in range(5):
            t=j/5;c=V((s*(.082+.06*math.sin(t*math.pi)),-.069,1.71-.35*t))*sc
            pipe([c,c+V((-s*.03,-.020,-.023))*sc,c+V((-s*.081,-.040,-.052))*sc,c+V((-s*.086,-.029,-.084))*sc],[.009*sc,.013*sc,.009*sc,.0023*sc],'chest',bone,8)
        drape([(s*.15,.01,1.68),(s*.22,.01,1.61),(s*.14,.052,.22),(s*.086,.09,.08)],'chest',.5*s)
# Twisted cords in front, cloth cut more broadly on either side of the narrow tabard.
if vesper:
    for s in [-1,1]:
        drape([(s*.055,.10,1.77),(s*.226,.11,1.70),(s*.319,.172,.055),(s*.099,.231,.034)],'chest',.3*s)
        for j in range(3):
            q=V((s*(.08+.025*j),-.141,1.72-.039*j))*sc
            pipe([q,q+V((-s*.037,-.022,-.030))*sc,q+V((-s*.075,-.032,-.042))*sc],[.0041*sc,.0032*sc,.0044*sc],'chest',brass,7)
    for j in range(21):
        a=j*tau/21+math.pi*.03;c=V((.008,.13,2.17))*sc+V((.278*math.cos(a),0,.293*math.sin(a)))*sc
        pipe([c,c+V((.011*math.cos(a+.43),-.001,.011*math.sin(a+.43)))*sc,c+V((.023*math.cos(a+.52),-.002,.023*math.sin(a+.52)))*sc],[.0034*sc,.0024*sc,.0004*sc],'halo',edge,5)
else:
    # Sile's skull fans backwards past the near temple. Orrin has shorter, close-set channels.
    for j in range(8 if sile else 6):
        a=V((-.055,.010,2.03+.026*j))*sc;b=V((-.126-.010*j,.086+.011*j,2.03+.028*j))*sc;c=V((-.20-.013*j,.155+.016*j,1.99+.031*j))*sc
        pipe([a,b,c,c+V((-.074 if sile else -.048,.051,-.058))*sc],[.010*sc,.013*sc,.0068*sc,.0006*sc],'head',skin,9)
        if j%2==0:
            tor(b,(1,0,0),(.13,.35,1),.028*sc,.015*sc,.0045*sc,'head',bone,24)
    if sile:
        for j in range(30):
            a=j*tau/30;c=V((.005,-.409,1.20))*sc
            p=c+V((.222*math.cos(a),.202*math.sin(a),-.029))*sc
            da=V((-math.sin(a),math.cos(a),0));dv=V((math.cos(a),math.sin(a),0))
            pipe([p-da*.009*sc,p+dv*.005*sc+V((0,0,.011))*sc,p+da*.010*sc],[.0026*sc,.0033*sc,.0021*sc],'vessel',gold,6)
