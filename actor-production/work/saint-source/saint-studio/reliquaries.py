"""Distinct cranial fenestrae, scarred shoulder shells, weighted wing pinions and distressed robes."""
from math import sin,cos,pi,exp
# Retire the former bird fan and paired combs at source. The original rig and attack curves stay intact.
for m,(vs,fs,ws,uv) in list(meshes.items()):
    def keep(i):
        k=ws[i]
        if k.startswith(('wing.','wingtip.')):return False
        if not vesper and k in ('head','neck') and m in (bone,pearl):return False
        return True
    used=[i for i in range(len(vs)) if keep(i)];ids={n:i for i,n in enumerate(used)}
    ff=[tuple(ids[n] for n in f) for f in fs if all(n in ids for n in f)]
    meshes[m]=([vs[i] for i in used],ff,[ws[i] for i in used],[uv[i] for i in used])
porcelain=textile('Living ceramic · gilded fissures',tex,.18,.44)
ivory=textile('Porous enamel · original pigment',tex,.12,.55)
wingskin=textile('Pinion · iridescent dermis',tex,.23,.38)
flesh=textile('Knuckle, nail and tendon',tex,.12,.49)
regalia=textile('Coronation and hospice brocade',tex,.08,.83)
def project(u,v):return (u,1-v)
def panel(sample,key,m,holes=(),N=62,L=36,depth=.014):
    # Punched openings are milled through the closed plate, leaving actual inner walls.
    front=[];back=[];uv=[];faces=[];edges={}
    for j in range(L+1):
        t=j/L
        for i in range(N+1):
            f=i/N;p,texcoord=sample(f,t);front.append(tuple(p));back.append(tuple(p+V((0,depth*sc,0))));uv.append(project(*texcoord))
    off=len(front)
    for j in range(L):
        for i in range(N):
            x=(i+.5)/N;y=(j+.5)/L
            if any(((x-cx)/rx)**2+((y-cy)/ry)**2<1 for cx,cy,rx,ry in holes):continue
            n=j*(N+1)+i;q=(n,n+1,n+N+2,n+N+1);faces.extend([q,tuple(off+k for k in reversed(q))])
            for a,b in zip(q,q[1:]+q[:1]):
                if (b,a) in edges:edges.pop((b,a))
                else:edges[a,b]=True
    faces.extend((b,a,a+off,b+off) for a,b in edges)
    geometry(m,front+back,faces,key,uv+uv)
def shaped_strip(points,width,key,m,rect,tear=0):
    ps=path([V(p)*sc for p in points],8);vs=[];uv=[];fs=[];N=14
    for i,p in enumerate(ps):
        t=i/(len(ps)-1);w=lerp(width,t);dr=ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]
        right=V((-dr.z,0,dr.x)).normalized()
        for j in range(N+1):
            f=j/N;a=2*f-1;q=p+right*(w*sc*a)+V((0,sc*(.012+.008*t)*sin(8*f+t*2),sc*(tear*.017*sin(17*f)**2*t**6)))
            vs.append(q);uv.append(uv_rect(rect,f,t))
    for i in range(len(ps)-1):
        for j in range(N):
            if tear and i>len(ps)*.63 and (j in (2,10) and (i//3+j)%5<2):continue
            q=i*(N+1)+j;fs.append((q,q+1,q+N+2,q+N+1))
    geometry(m,vs,fs,key,uv)
if not vesper:
    # Anatomical atlas coordinates are normalized to each different portrait. Sile's crest grows far
    # aft of her jaw. Orrin's breaks into a shorter, sharply ascending lattice.
    tip=(-.53,.31,2.20) if sile else (-.26,.26,2.26)
    topA=(.11,-.02,2.235) if sile else (.095,-.018,2.255)
    baseA=(.063,-.022,1.94) if sile else (.081,-.028,1.97)
    ux0,ux1,uy0,uy1=(.12,.78,.083,.342) if sile else (.31,.545,.095,.331)
    for sign in (-1,1):
        X=1 if sign==-1 else -.75
        def skull(u,t):
            root=V(baseA).lerp(V(topA),t);end=V(tip)
            shape=sin(pi*u)**.7
            p=root.lerp(end,u**.91)
            p.x*=X;p.x+=X*(.026*sin(2*pi*t)+.018*cos(5*u))*shape
            p.z+=.085*shape*sin(t*pi*.80)-.025*shape*(1-t)
            p.y-=.084*shape*sin(t*pi*.96);p.y+=.033*sign
            return p*sc,(ux1+(ux0-ux1)*u,uy1+(uy0-uy1)*t-.028*shape)
        vents=[(.17,.32,.075,.10),(.29,.55,.085,.13),(.48,.70,.097,.12),(.66,.58,.07,.14),(.31,.84,.048,.077),(.15,.79,.049,.08),(.55,.34,.061,.092),(.76,.75,.068,.102)]
        panel(skull,'head',ivory,vents,63,39,.019)
        for j,(x,y,rx,ry) in enumerate(vents):
            ring=[skull(x+rx*cos(i*tau/28),y+ry*sin(i*tau/28))[0]+V((0,-.003,0))*sc for i in range(29)]
            pipe(ring,[.0033*sc,.0057*sc,.0028*sc],'head',brass if j%4==1 else bone,7,1)
        for j in range(3):
            a=skull(.42,.42+j*.18)[0];e=V(tip)*sc;e.x*=X;e.z+=(j-1)*.065*sc;e.y+=.034*j*sc
            pipe([a,a.lerp(e,.48)+V((0,-.021,.023))*sc,e],[.017*sc,.011*sc,.0008*sc],'head',bone,9,9)
    # Broad porous shoulder pad follows Sile's forward deltoid and Orrin's raised, emaciated shoulder.
    for side,sign in [('L',1),('R',-1)]:
        def clavicle(u,t):
            ang=(u-.5)*pi*1.35
            q=V((sign*(.10+(.255 if sile else .200)*u),-.057-.102*sin(pi*u)*sin(pi*t),1.64+.23*sin(pi*u)**.64+(.19 if sile else .14)*(t-.5)))
            q.y+=.122*(t-.6)**2;q.z+=.052*(1-u) if not sile else 0
            return q*sc,((.30+.42*u if sile else .31+.26*u),(.40+.21*(1-t) if sile else .33+.16*(1-t)))
        holes=[(.18,.51,.06,.14),(.45,.76,.067,.10),(.72,.39,.085,.105),(.38,.36,.055,.097),(.83,.74,.043,.085)]
        panel(clavicle,'arm.'+side,ivory,holes,44,27,.025)
        for row in range(3):
            pts=[clavicle(.12+.13*i,.25+row*.22)[0] for i in range(7)]
            pipe(pts,[.0051*sc,.0082*sc,.002*sc],'arm.'+side,bone,8,4)
        for n in range(5):
            t=n/4;vertical=.84+.22*t
            shaped_strip([(sign*(.14+.025*n),-.074,1.67),(sign*(.20+.025*n),-.127,1.52),(sign*(.19+.037*n),-.06,1.34),(sign*(.20+.042*n),.018,vertical)],[.019,.048,.038,.006],'arm.'+side,regalia,(.425,.532,.56,.95) if sile else (.45,.53,.66,.90),1)
else:
    # The veiled crown is raised away from the skin, held up by pins, pearls and a comb of leaves.
    for side,s in [('L',1),('R',-1)]:
        for j in range(5):
            spread=(j-2)*.026
            shaped_strip([(s*(.055+spread),-.030,2.245),(s*(.098+spread),-.005,2.17),(s*(.13+spread),.008,2.02),(s*(.19+spread*1.5),.01,1.85),(s*(.31+spread*1.8),.055,1.76)],[.016,.034,.043,.049,.021],'head',regalia,(.245+j*.018,.16,.355+j*.015,.46),1)
        for j in range(8):
            p=V((s*(.043+.011*j),-.078+.006*j,2.207+.007*j))*sc
            q=p+V((s*.018,.004,.022+.004*(j%3)))*sc
            pipe([p,q,p+V((s*.021,.006,.041))*sc],[.0038*sc,.009*sc,.0008*sc],'head',edge,9,4,.41)
        for j in range(4):
            x=s*(.112+j*.015)
            shaped_strip([(x,-.085,1.91),(s*(.18+j*.018),-.182,1.73),(s*(.13+j*.019),-.216,1.44),(s*(.15+j*.025),-.25,.97),(s*(.17+j*.032),-.24,.35),(s*(.16+j*.037),-.22,.065)],[.023,.039,.040,.045,.053,.023],'chest',regalia,(.31+j*.025,.3,.395+j*.032,.95),1)
        for j in range(4):
            st=shoulders[side].lerp(elbows[side],j/4)
            p=st/sc
            shaped_strip([p+V((s*.025,-.095,.065)),p+V((s*.052,-.12,-.05)),p+V((s*.078,-.12,-.24)),p+V((s*.123,-.07,-.51-.084*j))],[.054,.087,.074,.035],'arm.'+side,regalia,(.082+.035*j,.46,.24+.037*j,.98),1)
# Asymmetrical layered wings. The blade profiles are individually tapered and bunched on a bent radius.
for side,side_s in [('L',1),('R',-1)]:
    sign=side_s;root=V((sign*.12,.13,1.64));wrist=V((sign*(.78 if vesper else .39),.27,(2.49 if vesper else (1.91 if sile else 1.88))+.08*(sign<0)))
    tips=([(.91,2.49),(1.08,2.36),(1.25,2.17),(1.34,1.96),(1.36,1.72),(1.32,1.51),(1.24,1.29),(1.12,1.13),(.98,1.02)] if vesper else ([(.59,1.87),(.72,1.74),(.86,1.52),(.91,1.30),(.95,1.10),(.91,.91),(.86,.75),(.72,.61)] if sile else [(.63,1.91),(.76,1.69),(.81,1.48),(.85,1.27),(.84,1.05),(.76,.90),(.70,.78)]))
    for j in range(len(tips)):
        frac=j/(len(tips)-1);st=root.lerp(wrist,(1-frac*.85));end=V((sign*tips[j][0],.29+frac*.20,tips[j][1]+(.04*frac if sign<0 else 0)))
        bend=st.lerp(end,.44)+V((sign*(.16 if vesper else .075),-.08,.21 if vesper else .08))
        for row in (0,1):
            if row:st2=root.lerp(st,.84)+V((0,-.049,.025));end2=st.lerp(end,.57)+V((0,-.035,-.025));b2=bend.lerp(st,.28)+V((0,-.03,0))
            else:st2,end2,b2=st,end,bend
            def blade(u,t):
                v=(1-t)**2*st2+2*t*(1-t)*b2+t*t*end2
                d=2*(1-t)*(b2-st2)+2*t*(end2-b2);ac=V((-d.z,0,d.x)).normalized()
                width=(.135 if vesper else .098)*(.58+.45*sin(pi*frac))*sin(pi*(.05+.95*t))**.63
                z=2*u-1;v+=ac*(z*width)+V((0,-.034*(1-z*z)*sin(pi*t)+.010*cos(8*u+t*5),0))
                xx=(.72+.23*u if vesper else (.012+.30*u if sile else .04+.23*u));yy=(.055+.24*t if vesper else (.31+.25*t if sile else .29+.31*t))
                return v*sc,(xx,yy+.018*sin(2*t+j))
            holes=[(.22,.35,.075,.074),(.68,.26,.09,.062),(.37,.58,.049,.055)] if j<5 and row==1 else []
            panel(blade,('wing.' if row else 'wingtip.')+side,wingskin,holes,17,26,.011)
            seq=[blade(.54,t/15)[0] for t in range(16)]
            pipe(seq,[.011*sc,.0067*sc,.0007*sc],('wing.' if row else 'wingtip.')+side,bone,7,1)
    def wingroot(u,t):
        center=root.lerp(wrist,t);width=(.085+.062*sin(pi*t))*(1-.55*t)
        p=center+V((sign*width*(2*u-1),-.052*sin(pi*u),.067*sin(pi*u)-.032*t))
        return p*sc,((.59+.28*t if vesper else .38+.24*t),(.42-.29*t if vesper else .48-.18*t)+.037*u)
    panel(wingroot,'wing.'+side,ivory,[(.31,.2,.10,.047),(.59,.37,.092,.050),(.34,.54,.10,.061),(.65,.75,.11,.053)],28,45,.025)
    # Tendon cords run over knuckles and recede into each independently rigged hand.
    for j in range(4):
        q=wrists[side];p=q+V((sign*(.035 if vesper else -.036)+.013*(j-1.5),-.064,.022))*sc
        pipe([q+V((.014*(j-1.5),0,.018))*sc,p,p+V((sign*.015,-.043,.006))*sc],[.0034*sc,.0028*sc,.0010*sc],'hand.'+side,brass,6,3)
# Skin relief reads under moving light at three-quarter angles.
if vesper:
    for path_xy,rad in [
        ([(.440,.330),(.492,.309),(.546,.308),(.601,.325)],.0035),
        ([(.661,.331),(.707,.312),(.749,.323),(.782,.339)],.0031),
        ([(.616,.350),(.639,.396),(.676,.433),(.718,.452),(.738,.440)],.0042),
        ([(.592,.534),(.646,.522),(.695,.525),(.739,.510)],.0031),
        ([(.585,.544),(.646,.555),(.693,.548),(.738,.525)],.0034)]:
        ps=[facePoint(x,y)+V((0,-.0014*sc,0)) for x,y in path_xy]
        # Each lip and lid samples local skin pigment, including its specular variation.
        vs=[];uv=[];fs=[]
        for i,(point,(x,y)) in enumerate(zip(ps,path_xy)):
            for j in range(10):
                a=tau*j/10;vs.append(point+V((0,rad*cos(a),rad*sin(a)))*sc);uv.append(portraitUV(x,y+rad*sin(a)))
        for i in range(len(ps)-1):
            for j in range(10):fs.append((i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j))
        geometry(face,vs,fs,'head',uv)
# The acolytes dip their chins into their carapaces. Vesper's brow and jaw are fuller beneath her veil.
for m,(vs,fs,groups,uvs) in meshes.items():
    for i,(v,key) in enumerate(zip(vs,groups)):
        x,y,zp=v
        if key=='head':
            if vesper:vs[i]=(x*1.18,y*1.24,Z(2.05)+(zp-Z(2.05))*1.13)
            else:vs[i]=(x*(1.08 if sile else .97),y-.035*sc,zp-(.105 if sile else .075)*sc)
        elif key=='neck' and not vesper:vs[i]=(x*1.19,y*1.26,Z(1.73)+(zp-Z(1.73))*.76)
        elif key=='chest' and not vesper and m not in (regalia,cope,reverse):
            vs[i]=(x*(1.21 if sile else .91),y*(1.12 if sile else .92),zp)
