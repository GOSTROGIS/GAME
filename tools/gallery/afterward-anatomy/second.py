def sheet(name,outline,center,thick,w,mat='skin',pleats=7):
    """A lenticular two-sided volume. Edge curvature and thickness are authored in depth."""
    pts=outline+[outline[0]]
    contour=[lerp_rows(pts,j/4) for j in range((len(pts)-1)*4)]
    rings=[[],[]]
    for side in range(2):
        for j in range(15):
            r=(j+.01)/14.01;ring=[]
            for k,(a,b,c) in enumerate(contour):
                t=TAU*k/len(contour);x=blend(center[0],a,r);y=blend(center[1],b,r)
                dep=blend(center[2],c,r)+(1 if side else -1)*(thick*(1-r*r)**.7+.25)+.47*sin(t*pleats+.4*r)*sin(pi*r)
                ring.append(vert(point(x,y,dep),(x/100,1-y/100),w))
            if j:
                inn=rings[side][-1]
                for k in range(len(contour)):
                    face((inn[k-1],inn[k],ring[k],ring[k-1]) if not side else (inn[k-1],ring[k-1],ring[k],inn[k]),mat if not side else 'rear.'+mat)
            rings[side].append(ring)
    for k in range(len(contour)):face((rings[0][-1][k-1],rings[1][-1][k-1],rings[1][-1][k],rings[0][-1][k]),mat)
def sera():
    cloak=[(45,20,2,6.8,5.8),(44,27,2,13.1,8.1),(42,36,2,14,9),(41,48,2,16.9,9.7),(42,60,2,18,11.8),(43,71,2,17.7,12)]
    garment('stooped work coat',cloak,fields=15,rag=3.0,phase=.85);patchwork(cloak,11)
    body('curved shoulder axis',[(31,37,3,5,4.1),(36,29,3.1,7.6,6),(45,22,1,8.3,6),(53,16,-.3,6.3,5),(59,13,-1.4,4.6,4.4)],'cloth')
    n=neck('Stooped neck',[(53.4,19,0),(59,15,-1.2),(63,11,-2.4)],[4.6,3.3,2.8])
    head('Finger shepherd',65.5,8.5,-2.6,4.4,5.28,4.1,n,.65,.03,True,True,True)
    for s,(root,knee,foot) in enumerate([((31,62,3),(29,74,1),(28,82,-.1)),((53,64,1),(57,74,-2),(60,83,-4))]):
        w=limb('Root leg'+str(s),[root,knee,foot],[3.5,2.7,2.43])
        for j in range(6):
            z=j/5;dx=(z-.5)*(23 if s else 20);dy=6+5*sin(z*pi);x,y,d=foot
            a=(x+dx*.23,y+1.5,d-.65);b=(x+dx*.62,y+dy*.56,d-1.4);c=(x+dx*.88,y+dy*.69,d-2.2)
            end=(x+dx,y+dy,d-3.4-1.7*sin(z*pi));l=line('root knuckle',[foot,a,b,c,end],[1.43,1.28,.97,.77,.35],'skin',w,14)
            for k in [-1,1]:
                wire([c,(end[0]+k*.8,end[1]-.8,end[2]),(end[0]+k*1.6,end[1]+.11,end[2]-.3)],.16,'bone',w)
    for s,pp,ww,dd in [
        (-1,[(53,24,0),(55,31,-1.5),(56,39,-3.8)],[4.9,4.8,3.5],[(56,39,-3.8),(61,45,-4.4),(66,51,-5.2),(68,54,-5.6)]),
        (1,[(59,24,2),(65,28,3),(71,28,2.3)],[4.8,3.6,2.4],[(71,28,2.3),(75,24,.5),(78,19,-1),(80,16,-1.3)])]:
        sleevew=sleeve('Shepherd sleeve'+str(s),pp,ww)
        w=limb('Shepherd wrist'+str(s),dd,[2.3,1.8,1.27,1.0],parent=sleevew,hand=(.35,1,-1) if s<0 else (.75,-.15,1),size=.92)
    staff='Shepherd wrist1.distal'
    line('crooked shepherd crook',[(78,87,-1),(79,65,-.7),(79.3,39,-1),(81,18,-1.6),(82,9,-1.6),(85,5,-1.5),(89,5.2,-1),(90.5,8,-1),(89,12,-1)],[.65,.71,.73,.87,.78,.73,.64,.45,.22],'leather',staff,14)
    ring('crook bell hanger',(89,13.5,-1),.65,1.4,0,staff,'iron',.15)
    body('bell mouth',[(89,15.1,-1,.38,.36),(89,17.2,-1,.79,.72),(89,19.2,-1,1.45,1.36),(89,19.6,-1,1.38,1.27)],'vessel',staff)
    for j in range(3):
        x=33+j*6.2;y=38+(j%2)*2;d=-7.7
        wire([(44,32,-6),(x,y+2,d),(x-1.4,y+6,d-.4)],.23,'leather')
        body('outgrown hanging boot',[(x,y+3,d,1.45,1.55),(x-.5,y+8,d,1.7,1.85),(x-.8,y+13,d-.44,2.2,2.25),(x-2.4,y+15,d-1,2.65,2.09),(x-4,y+16,d-1,.57,1.35)],'leather')
    tassels([(26,30,1),(36,21,2),(48,16,0),(57,12,0)],25,.43,4.8)
    return ['The forward-curled spine puts the face above the crook hand and the bent rear silhouette within the shawl.','Two six-branched walking roots have separate knuckles, tapering nail branches and articulated shanks.','Three empty boots hang from her waist in front of the coat, with a modeled iron-rung bell on the crook.']
def orven():
    rows=[(51,37,1,7.5,5.2),(50,43,1,10.2,5.8),(50,57,1,13.8,7),(50,72,1,16.6,8.6),(50,82,1,17.5,9)]
    garment('drummer undercoat',rows,fields=14,rag=1.9);patchwork(rows,11)
    straps('wrapped sash',[(50.3,36.6,0,7.35,5.42),(50,38,0,7.8,5.6),(50,40,0,8.85,6.0)])
    boot('Marcher left',42,79,0,-.8,1.43);boot('Marcher right',57,79,2,1,1.08)
    body('thin breastbone',[(50.5,39,0,5.2,4),(51,31,0,4.8,3.6),(51.7,24,0,3.2,3.2),(52,16.5,0,3.3,3)],'skin')
    n=neck('Central nape',[(51.6,22,0),(52.3,16.6,-1),(53.5,13.3,-2)],[2.9,2.6,2.3])
    head('Silent face',54,11.2,-2.8,3.4,3.75,3.0,n,.25,-.1,True,False)
    for s in [-1,1]:
        x=51.6
        p0=(x+s*2.4,17,.15);up=(x+s*14.8,3.2,3);outer=(x+s*30.5,27,2.2)
        w=joint('Rib drum'+str(s),p0,'Body',up)
        edge=[p0,(x+s*7.5,13,1.2),(x+s*13,5,2.3),up,(x+s*19,4.9,3.8),(x+s*22,9,4.8),(x+s*26,17,5.6),outer,(x+s*27,35,.7),(x+s*20,44,0),(x+s*16,51,1),(x+s*14,46,-.2),(x+s*10,40,-1),(x+s*4,35,-.6),(x+s*1.9,32,0)]
        center=(x+s*14.5,25,-3.3);sheet('rib membrane',edge,center,3.15,w,'drum',pleats=11)
        line('external costal crest',[p0,edge[1],up,edge[4],edge[6],outer],[1.4,1.36,1.65,1.5,1.36,1.05],'bone',w,14)
        for j in range(7):
            tc=j/6;dest=(x+s*(11+15*sin(pi*.77*tc+.3)),9+28*tc,.5-tc*2)
            pts=[(x+s*(2.5+j*.16),16+j*2,0),(x+s*(5.8+j*.65),18+j*1.85,-3.2),((dest[0]+x+s*6)*.5,dest[1]+1.8,-5.2),dest]
            line('arching rib to drum skin',pts,[.66,.59,.35,.12],'bone',w,12)
        palmroot=(x+s*30,27,0)
        a=sleeve('Wrist drapery'+str(s),[(palmroot[0],palmroot[1],1),(x+s*34,30,0),(x+s*34.5,34,-2)],[3.4,3.9,2.7],w)
        tip=(x+s*17,27,-8)
        limb('Beating arm'+str(s),[(x+s*33,30,-2),(x+s*28,27,-5),(x+s*22,24,-7),(tip[0]+s*2,25.5,-8)],[2.4,1.8,1.43,1.18],parent=a,hand=(-s*.49,1,1),size=.98)
        tassels([(x+s*31,24,1),(x+s*34,31,1),(x+s*33,36,1)],18,.57,13,a)
    return ['The drums are deep, flexible organs rooted in a single breastbone and framed by bony poles, not separate round instruments.','Seven raised ribs cross each drum membrane; the beating wrists can move independently from either membrane.','The head was sculpted at its painted scale between the organs. A ragged, layered undercoat and boots fill the lower silhouette.']
def mila():
    rows=[(50,42,1,6.9,4.1),(50,49,1,9.6,5.7),(50,59,1,12.7,7.7),(50,72,2,14.3,9),(50,87,1,14.4,9.6)]
    garment('spindle skirt',rows,fields=13,rag=2.1);patchwork(rows,13)
    boot('Spindle step left',47,85,1,-.5,1.02);boot('Spindle step right',52,85,3,-.44,1.01)
    n=neck('Raised thread-throat',[(51,23,0),(52,17,-1),(53,12,-1.7),(54,8,-2.2)],[3.2,2.75,2.1,2.2])
    head('Thread keeper',54,4.9,-2.75,4.0,4.63,3.47,n,.26,-.21,True,True)
    for s in [-1,1]:
        points=[(50+s*2.2,45,1),(50+s*6.2,39,0),(50+s*8.0,33,-1),(51+s*7.1,27,-.3),(51+s*4,23,0),(52,20,.4)]
        b=branch('Split torso'+str(s),points,[2.7,2.0,1.55,1.72,2.0,2.4],'skin')
        p=(28,27,-1) if s<0 else (71,34,-1);elbow=(31,28,-3) if s<0 else (69,34,-3)
        armpts=[(51+s*3.7,23,0),(51+s*10,24.8,0),p,elbow]
        ww=sleeve('Loom sleeve'+str(s),armpts,[2.45,2.5,2.1,2],b)
        dest=(17,24,-5.4) if s<0 else (87,25,-5.5)
        h=limb('Loom wrist'+str(s),[elbow,((elbow[0]+dest[0])*.5,elbow[1]-.8,-4.1),dest],[1.9,1.52,.91],parent=ww,hand=(s,.3,1),size=.83)
        # Each five-strand fan actually stretches between the head and the sleeve.
        for j in range(7):
            a=(53+s*(2+j*.16),9+j*.64,-1.4+j*.3);target=(elbow[0]+s*j*1.47,elbow[1]-j*.46,-3+j*.3)
            wire([a,(a[0]+s*(6+j*.43),a[1]+9.6,-.6),((target[0]+a[0])*.5,target[1]-1.4,-1.1),target],.095,'thread',b)
        for j in range(3):
            x,y,d=dest;reach=22+7*j
            wire([(x,y,d),(x+s*.8,y+reach*.7,d-1),(x+s*.6,y+reach,d-1.5),(x-s*2,y+reach*1.04,d-1.5),(x-s*3.6,y+reach*.53,d-.4)],.062,'thread',h)
    spindle=joint('Central spindle',(51,39,0),'Body',(51,25,0))
    body('loom spool',[(51,25,0,.63,.7),(51,27,0,3.35,2.7),(51,29,0,2.1,2.2),(51,35,0,2.3,2.13),(51,37,0,3.38,2.8),(51,39.4,0,.58,.64)],'leather',spindle)
    for j in range(16):
        y=28+j*.52;ring('wrapped yarn',(51,y,0),2.56,.12,2.16,spindle,'thread',.15)
    for j in range(3):ribbon('crossed sash',[(43,40+j*.5,0),(47,44+j*.5,-4.1),(55,47+j*.6,-4.9),(60,49+j*.65,-2.2)],[.54,1.1,.99,.22],'cloth','Body')
    return ['Twin torso rails twist around an open space with a modeled bobbin and sixteen thread windings.','Grey strands link the jaw, elbows and wrists. The two lifted arms, sleeve tatters and hanging thread loops are separately articulated.','The narrow skirt and long exposed throat preserve the figure’s painted balance, visible in the side views.']
designs.update(sera_tillow=sera,orven_tack=orven,mila_thrum=mila)
