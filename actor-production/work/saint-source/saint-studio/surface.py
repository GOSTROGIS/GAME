"""Fitted forearms, chased bracers and the central liturgical garment; paint is sampled separately on each component."""
from math import sin,cos,pi
m=fabric
if m in meshes:
    vs,fs,ws,uv=meshes[m]
    # The new vestment envelops the body. Keep the earlier lining inside basin and hamper only.
    keep=[i for i,k in enumerate(ws) if k=='vessel'];mapping={n:i for i,n in enumerate(keep)}
    ff=[tuple(mapping[n] for n in f) for f in fs if all(n in mapping for n in f)]
    if ff:meshes[m]=([vs[i] for i in keep],ff,[ws[i] for i in keep],[uv[i] for i in keep])
    else:del meshes[m]
# Deep recesses under the filigree stay readable under the game's frontal illumination.
undercut=material('Recessed umber weave',(.096,.060,.030),.095,.71)
front_rect=(.395,.32,.62,.982) if vesper else ((.34,.48,.62,.96) if sile else (.43,.41,.67,.912))
def chest_panel(u,t):
    # Follows sternum, curved waist, flaring hips and weighted hem in one surface.
    a=2*u-1
    w=lerp([.10,.205,.181,.160,.19,.235,.325],t)
    theta=a*.93
    dep=lerp([.113,.189,.187,.182,.19,.213,.26],t)
    z=1.86-(1.82*t)
    q=V((sin(theta)*w*1.28,-dep*(.80+.20*cos(theta))-.023,t and z or 1.86))
    q.y-=.017*(sin(u*7*pi+t*2)+.55*cos(11*u+t*8));q.z+=.028*t**4*sin(19*u)
    if sile:q.x-=.051*t
    if not vesper and not sile:q.x+=.038*t
    return q*sc,(front_rect[0]+(front_rect[2]-front_rect[0])*u,front_rect[1]+(front_rect[3]-front_rect[1])*t)
panel(chest_panel,'hips',regalia,[(.16,.865,.014,.009),(.78,.945,.017,.021),(.29,.69,.008,.015)],64,73,.016)
for j in range(15):
    u=(j+.5)/15;st=chest_panel(u,.986)[0]/sc
    shaped_strip([st,st+V((.007*cos(j),-.002,-.016)),st+V((.017*sin(j),.009,-.023-.009*(j%3)))],[.006,.007,.002],'hips',regalia,front_rect)
def fitted_tube(a,b,axis_bias,start_radius,end_radius,key,rect,texture,fall=0):
    a,b=V(a),V(b);direction=(b-a).normalized();ac=direction.cross(V((0,0,1))).normalized();up=direction.cross(ac);vs=[];uv=[];fs=[];N=42;L=22
    for i in range(L+1):
        t=i/L;c=a.lerp(b,t)+axis_bias*sin(t*pi)
        for j in range(N+1):
            f=j/N;ang=tau*f;r=lerp([start_radius,start_radius*1.06,(end_radius+start_radius)*.49,end_radius],t)
            k=(.06+.055*t)*cos(8*ang+t*3)+.04*sin(13*ang-5*t)
            p=c+sc*r*(1+k)*(ac*cos(ang)+up*sin(ang));p.z-=fall*t*t*sc*(.5+.5*sin(ang))**1.3
            vs.append(p);uv.append(uv_rect(rect,.5+.46*cos(ang),t))
    for i in range(L):
        for j in range(N):
            n=i*(N+1)+j;fs.append((n,n+1,n+N+2,n+N+1))
    geometry(texture,vs,fs,key,uv)
    return vs[-N-1:]
for side,s in [('L',1),('R',-1)]:
    shoulder,elbow,wrist=shoulders[side],elbows[side],wrists[side]
    first='arm.'+side;second='forearm.'+side;hand='hand.'+side
    if vesper:
        sleeve_uv=(.105,.392,.337,.795) if s<0 else (.777,.478,.974,.846)
        fitted_tube(shoulder,elbow,V((s*.012,-.011,0))*sc,.116,.126,first,sleeve_uv,regalia,.055)
        ring=fitted_tube(elbow,wrist.lerp(elbow,.06),V((0,-.017,0))*sc,.121,.099,second,sleeve_uv,regalia,.068)
        pipe(ring,[.0031*sc,.0042*sc],second,brass,6,1)
        for i in range(4):
            q=elbow.lerp(wrist,.12+i*.18)/sc
            shaped_strip([q+V((s*.064,-.073,.012)),q+V((s*.092,-.078,-.09)),q+V((s*.102,-.019,-.27)),q+V((s*.11,.021,-.38-.071*i))],[.046,.063,.042,.012],second,regalia,sleeve_uv,1)
    else:
        sleeve_uv=(.43,.615,.84,.761) if sile else (.425,.475,.717,.605)
        fitted_tube(elbow,wrist,V((s*.005,-.007,-.005))*sc,.053,.034,second,sleeve_uv,flesh)
        if not sile:
            fitted_tube(elbow,wrist.lerp(elbow,.44),V((0,-.008,0))*sc,.081,.068,second,(.37,.458,.57,.703),regalia,.027)
        # Twisted tendon paths and scars remain attached to the moving wrist, all the way around the arm.
        for k in range(5):
            a=elbow+V((s*.025*cos(k),-.039,.019*sin(k)))*sc
            b=wrist+V((s*.016*cos(k),-.025,.015*sin(k)))*sc
            mid=a.lerp(b,.5)+V((.008*cos(k*2),-.012,.004))*sc
            pipe([a,mid,b],[.0013*sc,.0032*sc,.0007*sc],second,brass if k%3==0 else bone,6,6)
    palm=wrist+V((s*(.057 if vesper else -.037),-.062,.004))*sc
    # Smooth knuckle domes wrapped in the photographed hand and individual nail beds.
    for j in range(4):
        x=(j-1.5)*.016;p=palm+V((x,-.04,.015))*sc
        d=V((s*(.37 if vesper else -.62),-.88,.22 if vesper else .14)).normalized()
        target=p+d*(.084-.007*abs(j-1.5))*sc
        fitted_tube(p,target,V((0,0,.005))*sc,.0092,.0052,hand,(.435,.68,.586,.82) if vesper else ((.4,.7,.6,.783) if sile else (.463,.52,.64,.632)),flesh)
        orb(target+V((0,-.002,.002))*sc,(.004*sc,.006*sc,.0015*sc),hand,pearl,8,5)
# Distinct silhouettes for the carried hospice textiles. Torn open-work cloth conceals the rigid brass rim.
if not vesper:
    off=.072 if sile else -.099;depth_y=-.635 if sile else -.588
    rect=(.63,.585,.81,.99) if sile else (.59,.43,.73,.879)
    for j in range(5):
        x=off+(j-2)*.028;d=depth_y+.009*cos(j)
        shaped_strip([(x,d+.08,1.26),(x-.01,d,1.23),(x+.005,d-.012,1.13),(x+.011,d+.006,.99),(x+.008*cos(j),d+.017,.86+.029*(j%3))],[.016,.026,.023,.024,.018],'vessel',regalia,rect,1)
