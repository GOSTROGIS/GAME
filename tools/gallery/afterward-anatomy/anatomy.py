"""Shared anatomy tools; the shapes, centers and duct systems are authored per portrait."""
def body(name,rows,mat='skin',w='Body',n=24):
    tube(name,rows,mat,w,n=n,steps=4,flute=.018 if mat=='skin' else .028)
def oval(x,y,d,rx,ry,rd,mat,w='Body'):
    body(mat,[(x,y-ry,d,.07,.09),(x,y-.72*ry,d,.72*rx,.70*rd),(x,y,d,rx,rd),(x,y+.76*ry,d,.7*rx,.65*rd),(x,y+ry,d,.07,.09)],mat,w,20)
def branch(name,points,rads,mat,parent='Body'):
    pivot=len(points)//2
    a=joint(name+'.proximal',points[0],parent,points[pivot]); b=joint(name+'.distal',points[pivot],a,points[-1])
    body(name,[(*p,r,r*.84) for p,r in zip(points,rads)],mat,lambda q:multiple_weights(a,b,q,pivot),20)
    return b
def palm(name,p,dir,s,w,scale=1):
    x,y,d=p;dx,dy=dir;ln=math.hypot(dx,dy);dx/=ln;dy/=ln;u=(-dy,dx)
    oval(x,y,d,1.08*scale,1.12*scale,.81*scale,'skin',w)
    end=(x+dx*2.7*scale,y+dy*2.7*scale,d-.22)
    body(name,[(*p,1.05*scale,.68*scale),(x+dx*scale,y+dy*scale,d-.18,1.44*scale,.75*scale),(*end,1.1*scale,.56*scale)],'skin',w,18)
    for j,r in enumerate([.78,1.0,1.05,.85]):
        q=(j-1.5)*.61*scale;ex=end[0]+u[0]*q;ey=end[1]+u[1]*q;length=(2.5+.6*r)*r*scale
        pts=[(ex,ey,d-.32),(ex+dx*length*.48+u[0]*q*.28,ey+dy*length*.48+u[1]*q*.28,d-.54),(ex+dx*length+u[0]*q*.55,ey+dy*length+u[1]*q*.55,d-.91),(ex+dx*length*.99+u[0]*q*.64,ey+dy*length*.99+u[1]*q*.64,d-1.14)]
        body('jointed digit',[(*b,rad*scale,rad*.83*scale) for b,rad in zip(pts,[.35,.30,.24,.12])],'skin',w,10)
    thumb=(x+u[0]*s*1.7*scale+dx*scale,y+u[1]*s*1.7*scale+dy*scale,d-.48)
    body('opposed thumb',[(*p,.62*scale,.51*scale),(*thumb,.47*scale,.42*scale),(thumb[0]+dx*1.7*scale,thumb[1]+dy*1.7*scale,d-1,.22,.25)],'skin',w,12)
def limb(name,points,rads,mat='skin',parent='Body',hand=None,size=1):
    w=branch(name,points,rads,mat,parent)
    if hand:palm(name+' hand',points[-1],hand[:2],hand[2],w,size)
    return w
def neck(name,pts,rads,parent='Body'):
    bone=joint(name,pts[0],parent,pts[-1]);body(name,[(*p,r,r*.85) for p,r in zip(pts,rads)],'skin',bone)
    for s in [-1,1]:
        a=[(x+s*r*.63,y,d-r*.61) for (x,y,d),r in zip(pts,rads)]
        wire(a,.14,'scar',bone)
    return bone
def head(name,x,y,d,rx,ry,rd,parent,turn=.20,gaze=0,mouth=True,hair=True,old=False):
    bone=joint(name,(x,y+ry*.69,d),parent,(x,y-ry*.7,d))
    # Nose and cheek volumes follow the same ellipsoid in depth. Beard, pupil
    # and lids use this bone so the whole skull moves as one.
    rows=[(x+turn*rx*.1,y-ry,d,.10,.10),(x,y-ry*.79,d,rx*.70,rd*.78),(x,y-ry*.42,d,rx*.96,rd*.98),(x+turn*rx*.1,y,d,rx,rd),(x+turn*rx*.26,y+.34*ry,d-.12,rx*.86,rd*.90),(x+turn*rx*.45,y+.73*ry,d-.28,rx*.67,rd*.68),(x+turn*rx*.58,y+.97*ry,d-.35,rx*.24,rd*.38)]
    body('shaped cranium',rows,'skin',bone,36)
    def facept(u,v,off=0):
        uu=u*cos(turn)+sin(turn)*math.sqrt(max(.06,1-u*u));dd=-math.sqrt(max(.10,1-u*u))*cos(turn)+u*sin(turn)
        return (x+uu*rx*(1-.17*max(0,v)),y+v*ry+gaze*u*.25,d+dd*rd*math.sqrt(max(.20,1-v*v)) + off)
    for s in [-1,1]:
        ey=facept(.43*s,-.14,-.07);oval(*ey,.255*rx,.095*ry,.13*rd,'eyewhite',bone)
        ir=(ey[0]+.06*rx*turn,ey[1],ey[2]-.115*rd);oval(*ir,.105*rx,.09*ry,.033*rd,'iris',bone);oval(ir[0],ir[1],ir[2]-.025*rd,.044*rx,.06*ry,.022*rd,'pupil',bone)
        for upper in [True,False]:
            pts=[facept(s*.43+(.23*t),-.14+(-1 if upper else .70)*.09*(1-t*t),-.12*rd) for t in [-1,-.5,0,.5,1]]
            wire(pts,.065*rx,'skin',bone)
        arch=[facept(s*(.19+i*.14),-.26-.07*sin(i*pi/4),-.075*rd) for i in range(5)]
        wire(arch,.079*rx,'hairline',bone)
        ear=facept(.98*s,.03,.13);oval(*ear,.16*rx,.23*ry,.20*rd,'skin',bone)
        if old:
            for j in range(3):
                wire([facept(s*(.42+.16*t),.04+.06*j+.03*t,-.06) for t in [0,.5,1,1.5,2]],.045,'scar',bone)
    brow=facept(0,-.24,-.03);bridge=facept(0,.07,-.15*rd);tip=facept(0,.24,-.29*rd)
    body('nasal bridge',[(*brow,.15*rx,.11*rd),(*bridge,.16*rx,.19*rd),(*tip,.24*rx,.22*rd),(tip[0],tip[1]+.07*ry,tip[2]+.07*rd,.15*rx,.13*rd)],'skin',bone,18)
    for s in [-1,1]:
        a=facept(s*.19,.24,-.14*rd);oval(*a,.13*rx,.10*ry,.12*rd,'skin',bone)
    if mouth:
        for j in [-1,1]:
            pts=[facept(t*.31,.51+j*(1-abs(t))*.06,-.10*rd) for t in [-1,-.5,0,.5,1]]
            wire(pts,.064*rx,'lip',bone)
    if hair:
        for j in range(29):
            a=2*pi*j/29;side=cos(a);dep=sin(a)
            r=ry*(.65+.38*(1+dep)*.5);ex=x+rx*side*.91;ey=y-ry*.52;dd=d+rd*dep
            pts=[(x+rx*.27*side,y-.89*ry,d+.3*rd*dep),(ex,ey,dd),(ex+side*.13*rx,y+.08*ry,dd+.14*rd),(ex+.13*rx*side,y+r,dd+.18*rd)]
            if dep<-.38:pts=pts[:2]+[(ex,y-ry*(.55-.14*abs(side)),dd)]
            rr=[.12,.19,.12,.027] if len(pts)==4 else [.10,.15,.042]
            body('overlapping scalp lock',[(*p,r*rx,r*rx*.62) for p,r in zip(pts,rr)],'hair',bone,8)
    return bone
def garment(name,rows,w='Body',n=64,fields=12,rag=1.5,flare=.095,phase=0,mat='textile'):
    # Cross sections are horizontal only here; the hem and fullness vary all the way around.
    N=(len(rows)-1)*5+1;grids=[]
    for row in range(N):
        t=row/(N-1);x,y,d,rx,rd=lerp_rows(rows,row/5);ring=[]
        for i in range(n):
            a=i*TAU/n;wave=sin(fields*a+.47*sin(3*a+phase)+phase+.68*t)+.29*sin(2*fields*a+phase-.55*t)
            scale=1+flare*(.38+.62*t)*wave;xx=x+rx*scale*cos(a);dd=d+rd*scale*sin(a);yy=y+rag*(t**3)*(sin(9*a+phase)+.41*sin(21*a+phase))
            ring.append(vert(point(xx,yy,dd),(xx/100,1-yy/100),w))
        if row:
            for i in range(n):
                a=(i+.5)*TAU/n;face((grids[-1][i],grids[-1][(i+1)%n],ring[(i+1)%n],ring[i]),'rear.'+mat if sin(a)>.16 else mat)
        grids.append(ring)
    face(grids[0][::-1],mat);face(grids[-1],mat)
def straps(name,rows,w='Body',mat='leather'):
    garment(name,rows,w,n=52,fields=7,rag=.14,flare=.025,mat=mat)
def line(name,pts,rads,mat,w='Body',n=10):
    tube(name,[(*p,r,r*.86) for p,r in zip(pts,rads)],mat,w,n=n,steps=3)
def boot(name,x,y,d,shift=0,sz=1):
    a=(x,y,d);w=joint(name,a,'Body',(x+shift,y+9*sz,d))
    body('leather ankle',[(x,y,d,2.5*sz,2.3*sz),(x+shift*.5,y+4*sz,d,2.1*sz,2.2*sz),(x+shift,y+8*sz,d,1.9*sz,2.05*sz),(x+shift,y+9*sz,d-1.1,2.1*sz,2.85*sz)],'leather',w)
    oval(x+shift,y+9.3*sz,d-2*sz,2.65*sz,1.27*sz,4.05*sz,'leather',w)
    for j in range(4):
        yy=y+2+j*1.3*sz; wire([(x-1.4*sz,yy,d-1.8*sz),(x,yy+.38,d-2.2*sz),(x+1.5*sz,yy-.28,d-1.6*sz)],.13,'thread',w)
    return w
def patchwork(rows,amount=12,phase=0):
    for j in range(amount):
        a=TAU*j/amount+phase;points=[]
        for x,y,d,rx,rd in rows:
            points.append((x+rx*cos(a),y+.55*sin(j),d+rd*sin(a)))
        wire(points,.09,'thread')
        for k in range(1,len(points)):
            u,vv=points[k-1:k+1]
            for q in [.22,.45,.68,.89]:
                b=tuple(blend(p,t,q) for p,t in zip(u,vv));wire([(b[0]-.21*sin(a),b[1]-.14,b[2]+.22*cos(a)),(b[0]+.24*sin(a),b[1]+.17,b[2]-.22*cos(a))],.067,'thread')
def sleeve(name,pts,rads,parent='Body'):
    w=branch(name,pts,rads,'cloth',parent)
    root=pts[0];rx=rads[0]
    oval(*root,rx*.98,rx*.94,rx*.86,'cloth',name+'.proximal')
    joins={'Boiler sleeve-1':(43,21,0),'Boiler sleeve1':(53,23,0),'Shepherd sleeve-1':(47,24,1),'Shepherd sleeve1':(52,23,2),'Saltwork sleeve-1':(43,23,1),'Saltwork sleeve1':(56,23,1),'Carrier sleeve-1':(43,24,2),'Carrier sleeve1':(56,23,1)}
    if name in joins:
        a=joins[name];mid=tuple((u+v)*.5 for u,v in zip(root,a))
        body('rounded deltoid',[(*a,rx*.79,rx*.72),(*mid,rx*.9,rx*.79),(*root,rx*.90,rx*.81)],'cloth',name+'.proximal',20)
    x,y,d=pts[-1];r=rads[-1];garment('frayed cuff',[(x,y-.83,d,r*.96,r*.84),(x,y+.11,d,r*1.05,r*.90),(x,y+1.2,d,r*.94,r*.86)],w,n=27,fields=8,rag=.65,flare=.08)
    return w
def ring(name,c,rx,ry,rd,w='Body',mat='iron',rad=.22):
    x,y,d=c;wire([(x+rx*cos(i*TAU/32),y+ry*sin(i*TAU/32),d+rd*sin(i*TAU/32)) for i in range(33)],rad,mat,w)
def pail(x,y,d,sz,w):
    body('hollow vessel',[(x,y,d,sz,sz*.83),(x,y+sz*.10,d,sz*.87,sz*.73),(x,y+sz*1.25,d,sz*.67,sz*.55),(x,y+sz*1.36,d,sz*.68,sz*.57)],'vessel',w)
    for yy,rr in [(y,sz),(y+.35*sz,.93*sz),(y+1.24*sz,.7*sz)]:ring('hoop',(x,yy,d),rr,.04,rr*.86,w,'iron',.17)
    wire([(x+sz*cos(t*pi/14),y-sz*1.5*sin(t*pi/14),d) for t in range(15)],.19,'iron',w)
def tassels(pts,n,width,reach,w='Body'):
    for j in range(n):
        q=rng.uniform(0,len(pts)-1.001);x,y,d=lerp_rows(pts,q);length=reach*rng.uniform(.40,1)
        pp=[(x,y,d),(x+.43*sin(j),y+length*.42,d-.3),(x+1.05*sin(j*.78),y+length,d-.48)]
        ribbon('unravelled edge',pp,[.07,width*rng.uniform(.44,1.12),.034],'cloth',w,.20)
