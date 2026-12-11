"""Anatomical finishing by species: guard coats, load-bearing limbs and ceremonial fittings."""
def halo(x,y,d,rx,ry,w,tilt=.2):
    wire([(x+rx*cos(i*pi/24),y+ry*sin(i*pi/24),d+tilt*rx*cos(i*pi/24)) for i in range(49)],.19,'gold',w)
    for i in range(19):
        a=pi+pi*i/18;c,s=cos(a),sin(a);l=.7+1.0*(i%3==0)
        wire([(x+rx*c,y+ry*s,d+tilt*rx*c),(x+(rx+l)*c,y+(ry+l)*s,d+tilt*rx*c)],.12,'gold',w)
def locks(name,pts,n,mat='guard',w='Body'):
    # Section radii are image-plane and axial depth radii. Locks start on the
    # convex envelope, overlap their neighbours and hang away from gravity.
    for j in range(n):
        q=rng.uniform(.03,len(pts)-1.03);x,y,d,rx,rd,drop=lerp_rows(pts,q);a=rng.uniform(-pi,pi)
        xx=x+rx*cos(a);dd=d+rd*sin(a)
        lean=drop*rng.uniform(-.54,-.11);height=drop*rng.uniform(.66,1.28);sway=rng.uniform(-.7,.7)
        pts1=[(xx,y,dd),(xx+lean*.20,y+height*.32,dd+sin(a)*.6),(xx+lean*.68+sway,y+height*.73,dd+sin(a)*1.0),(xx+lean+sway,y+height,dd+sin(a)*.55)]
        radius=rng.uniform(.28,.69)
        tube(name,[(*p,radius*f,radius*g) for p,f,g in zip(pts1,[.22,1,.64,.035],[.5,.64,.34,.04])],mat,w,n=6,steps=2)
def cloak_strip(p,q,r,ww,mat='brocade'):
    thick=.2
    ribbon('embroidered trailing ribbon',[p,q,r],[.28,ww,.06],mat,'Body',thick)
    wire([p,(q[0]+ww*.78,q[1],q[2]-.15),r],.085,'gold','Body')
def mammal_trim(form):
    if form=='courser':
        halo(71.8,9.3,-.2,6.1,8.1,'Head',.32)
        locks('crest and mane',[(67.5,9,-1.5,2.8,3.8,12),(63,18,-1,4,4.5,15),(60,27,-1,4,4.8,16),(55,34,-1,3,5.5,13)],68,w='Neck')
        locks('tail hair',[(28,34,4,1.8,1.8,13),(22,46,5,2.3,1.8,20),(16,60,6,1.5,1.5,18),(10,73,7,1.3,1,12)],70,w='Tail')
        for j in range(24):
            t=j/23;x=37+j*1.07;y=34+3*sin(pi*t)-3*t
            lengths=10+5.4*sin(j*.83)**2
            pts=[(x,y,0),(x-1.12,y+5,-5.2),(x-2.9,y+lengths*.73,-6.25),(x-4.1+sin(j),y+lengths,-5.98)]
            tube('worn shroud fringe',[(*p,r,r*.47) for p,r in zip(pts,[.11,.49,.32,.037])],'brocade','Body',n=7,steps=3)
        for j in range(23):
            t=j/22;x=69.2-12.8*t;y=9.8+22.6*t;ll=4+6*sin(t*pi)
            pts=[(x,y,-2.7),(x-ll*.33,y-3,-3.1),(x-ll*.72,y-3.7-t*2,-3.6),(x-ll,y-1+t*2,-3.3)]
            tube('wind-torn mane crest',[(*p,r,r*.53) for p,r in zip(pts,[.4,.32,.23,.022])],'guard','Neck',n=6,steps=2)
        for s in [-1,1]:
            chain((70,9,-2+s*3.1),(74,18,-2+s*2.6),.5,'Head')
            chain((74,18,-2+s*2.6),(69,29,-2+s*4.6),2.1,'Neck')
    if form=='stag':
        locks('throat ruff',[(69,24,-3,2.9,3.3,7),(66,31,-3,3.5,4.6,12),(63,39,-2,4.3,5.2,12),(61,44,-2,5,5.4,10)],62,w='Neck')
        locks('flanks',[(28,45,4,3.2,5,10),(38,44,3,3.3,6.5,9),(49,43,1,3.3,6,9),(58,42,-1,2.3,6,14)],46)
        for s in [-1,1]:
            for j in range(8):
                x=29+j*4.1;d=(5.0+.23*j)*s+3-j*.47;cloak_strip((x,43+2*cos(j*.6),d*.7),(x-1.8,49,d),(x-4.2,58+10*abs(sin(j*1.53)),d),.66)
    if form=='hound':
        locks('ruff',[(24,20,-3,3.2,3,7),(24,28,-3,3.9,4.1,9),(27,35,-2,4,4.2,10),(31,39,-2,4.8,4.4,9)],65,w='Neck')
        locks('coat',[(32,38,-1,3.3,5,9),(42,36,1,4,4,5),(54,35,3,3.8,4.5,8),(61,37,5,3.4,4.7,8)],46)
        locks('tail guard hair',[(67,40,5,1.7,2.5,8),(74,50,7,2,2,10),(80,58,7,1.8,1.9,8)],32,w='Tail')
    if form=='hare':
        locks('silky hindquarters',[(15,69,3,2.8,5.2,4.5),(23,62,3,4,6.8,6),(33,54,2,4.3,6.9,4.2),(44,46,0,2.6,5,3.4)],47)
        for s in [-1,1]:
            for j in range(4):
                x=27+j*5;d=(4+j*.5)*s;chain((x,51-j*2,d),(x+5,47-j*2,d),1.3,'Body')
    if form=='ram':
        locks('neck wool',[(69,17,-3,2.8,3.4,7),(66,26,-3,4.4,5.7,12),(62,35,-2,5.2,6,14),(59,39,-1,5.6,6.7,14)],78,w='Neck')
        locks('heavy fleece',[(20,43,4,2.8,5.8,11),(30,39,3,3.6,6.2,13),(42,40,2,3,7.2,13),(55,35,0,5,8.2,16)],80)
        chain((69,20,-4),(76,30,-4),1.1,'Head');bell(76,31,-4,1.5,'Head')
    if form=='fox':
        locks('mane',[(33,58,-4.2,2,2.6,5),(40,54,-3.0,2.8,3.4,6),(46,49,-1.4,3.1,4.1,7),(55,42,.7,2.5,4,6)],55)
        for name in list(bones):
            if name.startswith('Wick'):
                o,e,_=bones[name];x=o.x/.0375+50;y=100-o.z/.0375;d=o.y/.0375
                locks('brush fur',[(x,y,d,1.4,2.4,4),(x+3,y-1,d,1.7,2.6,5),(x+5,y-3,d,1.7,2.1,5)],27,w=name)
    if form=='bison':
        bead(74,45,5.5,10.9,11,9.9,'fur','Body')
        for x,y,d,rx,ry,rd in [(78,51,10,6.4,7.4,5.8),(74,51,-.8,7.5,8,6.3),(47,50,-9,7.6,9,6.6),(56,50,1,7.3,8.5,6.1)]:
            bead(x,y,d,rx,ry,rd,'fur','Body')
        tube('felt shrine saddle',[(45,31,1,2.1,3),(52,30,1,4,8.2),(60,29,2,5.3,9),(68,30,3,3.8,7.8),(75,33,4,2.2,3)],'brocade','Body')
        locks('heavy guard coat',[(26,49,-7,4,7.5,13),(30,43,-5,4.3,8.5,18),(39,38,-2,4.4,9.4,18),(50,38,0,4.8,10.1,13),(67,43,4,3.8,8,11),(78,48,7,2.7,6.8,11)],165)
        for s in [-1,1]:
            for j in range(12):
                x=35+j*3.65;y=28+1.8*cos(j*.71);d=(9+cos(j))*s
                cloak_strip((x,y,d*.66),(x+.7*sin(j),y+10,d),(x-1+sin(j),y+16+11*sin(j*1.44)**2,d),.94)
def fine_anatomy(f):
    if f in ['courser','stag','hound','hare','ram','fox','bison']:mammal_trim(f)
    if f=='moth':
        halo(49,33,1,4.1,6.5,'Body')
        for s in [-1,1]:
            for j in range(3):
                x=49+s*(2+j*.5);stalk('Linen walking leg'+str((s,j)),[(x,49+j*4,s*2),(x+s*(9+j*2),64-j*3,s*4),(x+s*(13+j*4),78+j*.7,s*7),(x+s*(14+j*6),87-j*.6,s*8)],[1.35,1.05,.44,.12],'brocade')
        locks('sleeping moth thorax',[(49,35,0,1.7,2.9,5.2),(49,40,0,3.2,3.9,6.9),(49,48,0,3.2,3.5,4.8)],32)
    if f=='ray':
        for s in [-1,1]:
            w='Pectoral'+str(s)
            for j in range(7):
                x=43+j*3.4;wire([(x,34,s*.9),(x+1,36,s*4),(x+5,39,s*9),(x+8.2,40.1,s*11.4)],.18,'brocade',w)
        for j in range(8):bead(33+j*1.65,33.3,0,.36,.33,.33,'ivory','Body')
    if f in ['heron','crane']:
        her=f=='heron';cx,cy=(30,40) if her else (46,42)
        for s in [-1,1]:
            w='Scapular wing'+str(s)
            for j in range(19):
                t=j/18;a=(cx+2*sin(j),cy-5+4*t,s*(5.7+t*1.3));tip=((cx-16+5*t) if her else (cx+22-5*t),cy+12+t*(12 if her else 10),s*(5.3+.9*sin(j)))
                ribbon('overlapping scapular', [a,((a[0]+tip[0])*.5,(a[1]+tip[1])*.5,a[2]+s),tip],[.22,1.95,.05],'brocade',w,.43)
        if her:
            for j in range(6):wire([(65,13+j*.18,1),(61,10-j*.28,1),(55-j,9.3+j*.48,1.3)],.15,'brocade','Cervical4')
        else:halo(34,15,1.2,6.8,8,'Cervical4')
    if f=='adder':
        for j in range(18):
            a=j*pi/9;x=49+3.1*cos(a);y=19+4.7*sin(a);wire([(x,y,1),(x-3*cos(a),y-3*sin(a),-2.5),(x-3.5*cos(a),y-3.4*sin(a),-3.4)],.22,'brocade','Spinal coil17')
        wire([(64,20,-1),(69,20,-2),(73,23,-3),(74,26,-3)],.23,'skin','Spinal coil18')
    if f=='lamprey':
        for j in range(12):
            t=j*pi/6; x=62+3.7*cos(t);y=28+4.5*sin(t)
            bead(x,y,-2.2,.49,.57,.46,'brocade','Eel spine11')
    if f=='tortoise':
        for j in range(9):
            x=26+j*4.3;y=38-3.2*sin(j*pi/8)
            tube('hammered alms bowl',[(x,y+1,5*cos(j),2.1,2),(x,y,5*cos(j),3.3,3),(x,y-1,5*cos(j),4,3.5),(x,y-.55,5*cos(j),3.4,3),(x,y+.35,5*cos(j),1.5,1.45)],'brocade',n=18,steps=2)
    if f=='beetle':
        for j in range(6):
            x=48+j*2;bead(x,35+2*sin(j),-1,.9,.8,.7,'ivory','Body')
    if f=='bat':
        for j in range(13):
            t=j*TAU/13
            wire([(48+2.1*cos(t),63,2.1*sin(t)),(48+5.8*cos(t),67,5.8*sin(t)),(48+6*cos(t),70,6*sin(t)),(48+3*cos(t),74,3*sin(t))],.22,'brocade','Body')
        bead(48,75.6,0,.83,1.2,.8,'ivory','Body')
    if f=='centipede':
        for j in range(2,21):
            b='Ring%02d'%j;o,e,_=bones[b];x=o.x/.0375+50;y=100-o.z/.0375;d=o.y/.0375
            for s in [-1,1]:
                wire([(x,y-2.3,d+s*.4),(x+.3,y-1.4,d+s*2.4),(x+.4,y+.6,d+s*2.8)],.19,'gold',b)
    if f=='spider':
        for j in range(5):
            x=57+.7*j;bead(x,43+(j%2)*.7,-6.7,.43,.39,.29,'eye','Body')
        for j in range(7):
            x=68+j*1.9;wire([(x,20,2),(x+1,21,-2),(x+1.5,24,-4.3)],.18,'gold','Body')
    if f=='nautilus':
        # Solid vaulted back of the shell closes the spiral; its opening seats
        # the hood beneath the first chamber. Spiral relief remains proud.
        bead(58,35,4.5,24.6,25.4,10.6,'nacre','Body');bead(38,41,1.9,10.4,12.4,8.1,'brocade','Body')
        for j in range(17):
            a=j/16*1.75*pi-.7;px=58+23*cos(a);py=35+23*sin(a)
            wire([(px,py,4.4),(58+22*cos(a+.04),35+22*sin(a+.04),-1.9),(58+18*cos(a+.12),35+18*sin(a+.12),-4.6)],.33,'gold','Body')
    if f=='scorpion':
        for j in [0,1]:
            tube('long twin suture lancet',[(35+j*5,20+j*1.2,1+j,1.03,.84),(31+j*5,27,1+j,.46,.36),(23+j*5,43,1+j,.24,.18),(17+j*6,56+j,1+j,.035,.03)],'ivory','Tail chain7',n=12)
        for j in range(4):
            x=44+j*4.1;y=64-j*3
            for s in [-1,1]:
                name='Scorpion foot'+str((s,j))+'.Lower'
                p=(x+s*(13+j),y+10,s*10)
                tube('tarsal hook',[(*p,.7,.6),(p[0]+s*1.7,p[1]+2.3,p[2]+s*1.1,.44,.39),(p[0]+s*1.8,p[1]+5.1,p[2]+s*2,.075,.065)],'brocade',name,n=8)
        for j in range(7):
            w='Tail chain'+str(j);a,b,_=bones[w];x=a.x/.0375+50;y=100-a.z/.0375;d=a.y/.0375
            for s in [-1,1]:wire([(x+2,y-2,d+s),(x+2.7,y-1,d+s*2.6),(x+2.6,y+.7,d+s*3)],.32,'brocade',w)
