"""Seven land mammals; the spine, neck, facial profile and every leg are drawn separately for each plate."""
design={}
def head(name,rows,eyes,ears,tip,mat='fur'):
    facebone=joint('Head',rows[0][:3],'Neck' if 'Neck' in bones else 'Body',rows[-1][:3]);tube(name,rows,mat,facebone,n=32,shape=.90,flute=.021)
    for x,y,d,r in eyes:eye(x,y,d,r,facebone)
    for j,(a,b,wide) in enumerate(ears):
        mid=tuple(blend(t,z,.57) for t,z in zip(a,b))
        ribbon('pointed ear',[a,mid,b],[.32,wide,.025],mat,facebone,.75)
        wire([a,mid,b],.105,'horn',facebone)
    if tip:
        x,y,d,r=tip
        for s in [-1,1]:bead(x,y,d+s*r*.56,r*.52,r*.29,r*.28,'dark',facebone)
    return facebone
def mane(pts,n,drop,mat='fur',w='Neck'):
    for j in range(n):
        t=j/max(1,n-1)*(len(pts)-1);i=min(len(pts)-2,int(t));f=t-i;a=tuple(blend(p,q,f) for p,q in zip(pts[i],pts[i+1]))
        length=drop*(.55+.43*sin(j*1.279)**2);lean=length*(-.36+.17*sin(j*.9))
        m=(a[0]+lean*.42+sin(j),a[1]+length*.54,a[2]-.2)
        tip=(a[0]+lean,a[1]+length,a[2]+cos(j*1.14)*.57)
        ribbon('individual tapered lock',[a,m,tip],[.18,.36+.23*sin(j*2.8)**2,.02],mat,w,.13)
def bridle(a,b,c,w):
    for q in [a,b]:
        chain(q,c,.5,w)
    bead(*c,.63,.83,.4,'gold',w)
def fur_torso(rows,mat='fur'):
    tube('axial anatomy',rows,mat,'Body',n=36,steps=5,shape=.94,flute=.026)
def neck(rows):
    joint('Neck',rows[0][:3],'Body',rows[-1][:3]);tube('cervical muscles',rows,'fur',lambda t:multiple_weights('Body','Neck',t,.65),n=28,steps=5,flute=.025)
def courser():
    fur_torso([(28,38,3,1.1,1.1),(32.5,37,3,6.2,6.7),(38,38,2,7.6,7.1),(45,41,1,6.3,6.0),(50,41,0,6.8,7),(57,40,-1,9,8),(63,42,-2,8,7.5),(67,44,-2.8,3.5,4)])
    neck([(61,42,-2,7.5,6.2),(63,33,-2,7.7,6),(66,22,-1,6.8,5),(68.5,13,-1.6,4.6,4.4),(71,10,-2,3.5,3.45)])
    h=head('elongated equine skull',[(69.6,8,-2,3.2,3.7),(73.4,10,-2.4,3.8,3.6),(75.5,14,-2.7,2.8,2.9),(77.8,19,-3,2.1,2.25),(78.9,24,-3.2,1.05,1.5),(79.1,25.4,-3.15,.41,.67)],[(74.1,11.6,-5.7,.74),(74.1,11.6,.74,.67)],[((68.7,9,.2),(67.3,3.4,.3),.76),((71.8,8,-3.8),(73,3.1,-4.1),.70)],(78.3,22.8,-3,1.28))
    for label,rows in [
    ('HindNear',[(35,38,-3,6,4.3),(32.5,45,-3.8,4.6,3.2),(28.7,52,-4,3.2,2.6),(23.4,62,-4.1,2.2,1.8),(20.4,74,-4.6,1.18,1.28),(19.7,80,-4.9,1.2,1.15),(21.2,85.3,-5.1,1.47,1.34)]),
    ('HindFar',[(37.6,39,7,4.6,3.6),(40,48,8,3.1,2.45),(37.8,58,8.7,1.9,1.65),(38.5,67,8.5,1.9,1.35),(43,77,8,1.0,1.12),(46.2,82.1,7,1.55,1.32)]),
    ('ForeNear',[(60,40,-5.5,4.8,3.7),(61,49,-6,3,2.88),(58.7,58,-6.5,1.9,1.8),(56.7,66,-6.4,1.26,1.3),(54.8,75,-6.4,1.3,1.4),(57.8,81,-6.5,1.65,1.45)]),
    ('ForeLift',[(64,42,2,4.3,2.9),(64,47.5,3.5,2.7,2.1),(69,51.6,4.2,1.65,1.6),(73,54.8,4.5,1.55,1.6),(71.8,62,4.6,1.08,1.14),(69,68.9,4.6,1.32,1.23),(68.4,72.2,4.3,1.05,1.2)])]:limb(label,rows,split=3)
    mane([(66,9,-3),(62,17,-5),(59,27,-5),(52,34,-4)],23,13)
    joint('Tail',(29,34,4),'Body',(17,54,6));tube('tail dock',[(30,33,4,2,2),(23,38,4,3,2),(20,51,6,2.65,2),(17,59,6.7,1.4,1.6),(12,66,6.7,.7,.8)],'fur','Tail')
    for j in range(11):
        o=j*.57
        ribbon('swept tail',[(28-o*.65,34+o,4+.17*j),(19-o*.45,50+o,5+.16*j),(13+o*.34,63+o,5.6+.19*j),(8+o*.34,77+o*.5,7+.15*j),(3+o*.33,85.5+o*.55,7.8+.21*j)],[.55,1.15,.72,.45,.02],'fur','Tail')
    for j in range(8):
        x=36+j*3.4;y=31+3*sin(j*.86);le=8+6*sin(j*1.29)**2
        ribbon('funerary saddle fringe',[(x,y,-4),(x+1,y+le*.52,-5.9),(x-2,y+le,-6.1)],[1.05,1.55,.03],'cloth','Body')
    bridle((70,8,-5),(76,14,-5.1),(78,21,-4.7),h);bell(64.8,45,-5,1.35,'Body')
    return ['Long equine bridge and downward muzzle were fitted to the painted head; the two nostrils and ears have real separation.','Three planted legs and one high flexed foreleg follow four separately modelled chains.','Layered wind-torn mane, ragged saddlecloth and long tail locks extend behind the haunch.']
def stag():
    fur_torso([(22,50,4,2,2),(28,49,4.6,5.8,5.6),(34,50,4.1,7.8,6.8),(43,50,2.3,8.1,7),(51,49,.2,9.2,7.5),(59,49,-2,9.5,7.55),(64.5,48,-2.2,5.2,5.3)])
    neck([(61,50,-2,7.2,5.3),(63.7,42,-2.9,7.4,5.5),(67.8,33,-3.6,6,4.6),(70.6,25,-3,4,3.45),(71.2,22,-3,2.4,2.7)])
    h=head('watchful deer',[(66.3,22,-2,2.1,2),(69,21,-3,3.6,3.2),(73.5,20.5,-3.8,2.9,2.7),(77,20,-4.3,1.45,1.75)],[(72,20,-6.4,.71),(72,20,-.44,.63)],[((67,21,-4),(57.5,18.5,-6),1.55),((69,20,-.4),(63,16.4,2.5),1.25)],(77,19.8,-4.4,.96))
    for n,a in [('HindNear',[(28,50,-.5,4.1,3.2),(27,59,-.8,2.8,2.5),(21,69,-1.5,1.8,1.56),(18.8,76,-1.6,1.05,.94),(17,84,-1.6,.96,.96),(17.6,88,-1.8,1.3,1.2)]),('HindFar',[(32.2,51,8.5,4,3),(34.5,58,9,2.4,1.9),(30.5,69,9,1.4,1.3),(33.2,78,9,1.1,1.02),(36.2,85,8.5,1.22,1.1)]),('ForeNear',[(58,50,-6.6,3.8,3.1),(57.5,57,-7.2,2.7,2.4),(56.8,68,-7.5,1.6,1.43),(57.3,79,-7.7,1,1.03),(57.3,85.7,-7.8,1.07,1.15),(59.2,89.2,-8,1.36,1.22)]),('ForeFar',[(61.5,49,2.2,3.6,2.8),(64,59,2.4,2.25,2),(63.5,70,2.9,1.5,1.3),(62.7,81,3.3,1.03,1.05),(65.6,87.2,2.9,1.29,1.15)])]:limb(n,a)
    for side,trunk in enumerate([[(70,18,-3),(62,16,-5),(53,14,-7),(46,16,-8),(37,21,-10),(30,23,-11),(26,24,-11)],[(71,18,-1),(77,15,1),(82,14,4),(88,16,7),(92,16,9)]]):
        rad=[max(.24,1.12*(1-j/len(trunk))) for j in range(len(trunk))]
        tube('antler beam',[(*p,r,r*.83) for p,r in zip(trunk,rad)],'horn',h)
        for j,p in enumerate(trunk[1:]):
            sign=-1 if side==0 else 1;lift=6+5*(j%3)
            end=(p[0]+sign*(3+sin(j)*2),max(.8,p[1]-lift),p[2]+(2.4 if side else -2.5))
            tube('wild tine',[(*p,.83,.70),(p[0]+sign*1.5,p[1]-3,p[2],.61,.48),(*end,.028,.038)],'horn',h)
            if j%2==0:tube('forked crown',[(*p,.66,.54),(p[0]-sign*.72,p[1]-4,p[2]-.5,.46,.38),(p[0]-sign*3,p[1]-7,p[2]-1.2,.035,.035)],'horn',h)
            if j%2==0 or side:
                wire([p,(p[0]-.12,p[1]+1.9,p[2])],.12,'gold',h);ribbon('patient wrist tag',[(p[0],p[1]+1,p[2]),(p[0],p[1]+4,p[2]),(p[0]-.26,p[1]+6.8,p[2])],[.65,.79,.65],'cloth',h,.12)
    mane([(68,26,-5),(63.5,35,-6),(60,43,-7)],17,11)
    for j in range(6):
        x=34+5.8*j;ribbon('threadbare stole',[(x,41-j*.45,-3),(x-1,49,-6),(x-.7,58,-7),(x-1,65+12*(j/5)**3,-6)],[1.6,1.9,1.7,.52],'cloth','Body')
    return ['Two independently branching antler beams follow the asymmetric painted rack; individual tines carry dangling patient wrist tags.','Bony deer hips, straight hocks, narrow cloven feet and lifted chin distinguish the stag from the courser.','The long front stole and neck filaments wrap around the chest.']
def hound():
    fur_torso([(64,39,4,2,2),(61,39,4,5.9,5.2),(54,39,2.7,6.5,5.2),(46,40,1.4,4.9,4.3),(36,41,-.5,6.8,5.7),(30,44,-2,7.15,5.8),(26,43,-2.6,3.7,3.7)])
    neck([(30,43,-2.1,5.6,4.7),(26,36,-2.6,6.1,4.8),(23,26,-3.4,5.25,4.4),(22,19,-2.9,3.85,3.2)])
    h=head('upraised scenting muzzle',[(25,20,-2.6,3,2.8),(22,16,-3,4.3,3.75),(18.5,12,-3.2,3.05,2.6),(15.6,8,-3.7,1.85,1.9),(13.4,4.1,-3.8,.91,1.14)],[(21.2,12.2,-6.35,.65),(21.3,12,.08,.55)],[((25,16,-5),(33,20,-5.8),1.75),((23.4,17,-.4),(28,22.8,1.8),1.58)],(13.6,4.4,-3.8,.9))
    for n,rows in [('ForeNear',[(32,43,-5,3.8,2.7),(33,55,-5.8,2.7,2.1),(27.4,61,-6.3,1.8,1.4),(22,66,-6.6,1.65,1.48),(19,77,-6.8,1.2,1.04),(18.7,82,-7.1,1.5,1.3)]),('ForeFar',[(29,43,1.4,3.2,2.4),(30.5,54,2.3,2,1.9),(32.5,65,2,1.37,1.19),(33,77,2.1,.91,.94),(30,83.8,1.8,1.7,1.2)]),('HindNear',[(57,39,.3,4.3,3),(59,47,-.5,3.2,2.4),(56.1,58,-1.1,1.8,1.55),(52,68,-1.1,1.25,1),(47.7,74.8,-1.5,1.47,1.19)]),('HindFar',[(61,40,7.3,4.1,2.9),(63,47,7.9,2.7,2.24),(62.2,55,7.7,2,1.4),(69.9,63,8.5,1.1,1.06),(73,73,8.4,1.33,1.14)])]:limb(n,rows,foot='paw')
    joint('Tail',(63,38,4),'Body',(78,55,8));tube('detached flowing brush',[(61,36,4,2,1.8),(67,42,5,3.5,2.8),(74,50,7,3.25,2.2),(79,57,7,2.7,1.9),(81,62,8,1.9,1.6),(78,67,8,.13,.15)],'fur','Tail')
    mane([(64,39,4),(70,47,5.2),(78,56,6),(80,60,6.5)],15,6,'fur','Tail')
    for j in range(11):
        a=TAU*j/11;x=25+11*cos(a);d=-3+4.6*sin(a);y=29+2*sin(a);height=3.7+2.4*(j%3)/2
        tube('votive candle',[(x,y,d,.49,.54),(x,y-height*.5,d,.5,.51),(x,y-height,d,.45,.47)],'wax','Neck')
        bead(x,y-height-.57,d,.37,.72,.33,'flame','Neck')
        q=a+TAU/11;wire([(x,y,d),(25+11*cos(q),29+2*sin(q),-3+4.6*sin(q))],.46,'gold','Neck')
    return ['Raised scenting muzzle, narrow tucked waist and running limbs were traced separately from the votive-hound illustration.','Eleven physical wax candles and flames surround the neck on a connected collar.','A swept tail with individual locks continues behind the body in depth.']
def hare():
    fur_torso([(12,77,2,1,1),(18,71,2.5,7,6.7),(25,64,3,10,8.3),(34,55,2,10.1,8.6),(43,49,-.4,9,7.4),(51,46,-2,7,6),(56,43,-2.4,3.7,3.2)])
    neck([(49,47,-2,5.4,4.6),(57,42,-3,4.8,4.2),(62,37,-4,3.65,3.6)])
    h=head('alert hare head',[(61,36,-3.7,3,3.3),(66,35,-4.2,4.1,4.0),(72,35,-4.6,3.5,3.1),(78,36,-5,1.8,2.1),(81.2,35,-5.4,.8,1.14)],[(70,34.1,-8,.88),(70,33.7,-1,.75)],[],(81,35,-5.3,.85))
    for i,(a,m,b,width) in enumerate([((65,34,-4),(40,19,-5),(20,6,-4.7),6.3),((65,33,-2),(78,14,.7),(91,.5,2.4),5.2)]):
        j=joint('Ear.'+str(i),a,h,b);ribbon('hollow nacre ear',[a,m,b],[1,width,.07],'nacre',j,2.0);wire([a,m,b],.19,'gold',j)
    for label,rows in [('SpringNear',[(31,59,-3,9,6),(35,64,-5.5,7.2,5.4),(32,71,-6.3,5.6,4),(27,81,-6.8,2.7,2),(25,88,-7.2,1.97,1.8),(38,89,-7.7,2.0,2.13),(51,89.5,-7.7,1.9,1.65)]),('SpringFar',[(25,62,7,7.7,5.5),(24,72,9,5.4,4),(20,81,9.2,2.4,2),(22,87,9.2,1.55,1.5),(36,86.8,9.9,1.5,1.3)]),('ForeNear',[(49,49,-7,3.8,3),(50,62,-7.7,2.4,2),(53,71,-7.5,1.5,1.4),(56,82,-7.1,1.2,1.0),(63,86,-7.4,1.45,1.24)]),('ForeRaised',[(52,46,1.9,3,2.3),(56,58,2.7,2,1.65),(65,58,2.4,1.5,1.3),(74,52,2.3,1.25,1.1),(82,44.6,1.9,1.05,.94)])]:limb(label,rows,foot='paw')
    bead(13,79,5.8,4.8,6.3,4,'fur','Body');mane([(12,75,4),(10,80,4),(15,84,4)],9,3,'fur','Body')
    for j in range(6):
        x=20+j*5.8;y=50-1.7*j;ribbon('jacket plate',[(x,y,-1),(x-2,y+3,-4),(x-3.5,y+7,-5.5)],[.4,2.6,.2],'nacre','Body')
    for j in range(5):wire([(76,36,-7),(81,35+j*.48,-8),(86+j*.75,35+j*.8,-10)],.052,'ivory',h)
    return ['Long nacre pinnae are independently articulated, cupped shells attached at different angles.','Folded haunches, long rear feet and one raised forepaw reproduce the hare testing the hospice door.','Overlapping pearl plates sit over the arched back, with a separate tufted tail.']
def ram():
    fur_torso([(16,50,4,2.2,2.7),(22,47,4.2,6.7,6.3),(30,46,3.4,8.2,7.5),(40,46,1.8,8.3,7.6),(49,45,.1,9.7,8.8),(57,43,-1.3,11.3,9.5),(63,44,-2.4,7.1,6.5)])
    neck([(58,44,-1.3,7.1,6),(63,35,-2.1,8.2,6.3),(66,25,-3.4,7.1,5.6),(69,17,-3.8,4,3.5)])
    h=head('lifted ram jaw',[(65,16,-3,3.7,3.9),(70,13,-3.6,4.25,3.7),(75.4,13.7,-4.1,3.8,3.3),(79.8,13.3,-4.7,2.5,2.3)],[(73,12.4,-7,.8),(73,12,.1,.72)],[((68,15,-5),(59,14,-8),1.82),((68,14,-.5),(62,10.5,3),1.5)],(79.5,13,-4.5,1.2))
    for side,c,xrad,yrad,dep in [('Near',(55.8,16),14,12.8,-7.8),('Far',(82.7,17),9.4,10.5,.1)]:
        arr=[]
        for j in range(23):
            t=j/22;ang=-.5*pi+TAU*1.15*t;r=1-.74*t;x=c[0]+xrad*r*cos(ang)*(1 if side=='Far' else -1);y=c[1]+yrad*r*sin(ang);d=dep+2.5*sin(ang)
            arr.append((x,y,d,max(.12,3.1*(1-t)**.66),max(.13,2.85*(1-t)**.68)))
        neckpt=(67,10,-5.5 if side=='Near' else .3,3,3)
        tube('curling nacre horn',[neckpt]+arr,'nacre',h,n=24,steps=3,flute=.08)
        for j in range(2,20,3):
            x,y,d,r,rr=arr[j];wire([(x-r*.68,y-r*.71,d),(x,y,d-rr),(x+r*.62,y+r*.68,d)],.15,'gold',h)
    for n,a in [('HindNear',[(24,47,-.2,5.8,4.9),(20,58,-1.8,3.4,2.9),(19.1,70,-2.8,2,1.6),(16.7,80,-3.4,1.54,1.4),(17.2,88,-3.4,1.6,1.45)]),('HindFar',[(29,49,8,5.1,3.9),(33,60,8.8,2.8,2.2),(34,73,8.5,1.5,1.3),(38,85,8.5,1.45,1.35)]),('ForeNear',[(60,46,-7.3,4.3,3.6),(62.8,59,-7.6,3.6,2.8),(63.7,69,-7.9,2,1.8),(63.9,82,-8,1.4,1.22),(67,91,-8,1.75,1.55)]),('ForeLift',[(64,47,1,4.1,2.9),(69,55,2,3.2,2.2),(76,61,1.8,2.3,1.7),(74,70,2.1,1.52,1.35),(70.6,77,2.1,1.42,1.2)])]:limb(n,a)
    mane([(56,43,-7),(57,48,-8),(61,52,-7)],20,18,'fur','Body')
    for j in range(6):
        x=28+j*6.1;y=37.3-1.4*j
        ribbon('procession harness',[(x,y,-2),(x+1,y+6,-6),(x,y+15,-7.2),(x-1,y+23,-7.)],[.82,1.5,1,.5],'cloth','Body');bell(x-.8,y+24.4,-7.3,.72,'Body')
    bell(77,39,-4,3.1,'Neck')
    return ['Two asymmetrically foreshortened pearl horns curve around the head in real spirals, each with gilded growth ridges.','One foreleg is folded below the chest while the planted leg has a split hoof.','The wool bib, hanging procession bells and separate linen straps reproduce the painted load.']
def fox():
    fur_torso([(74,38,4,2,2.1),(69,38,3.8,5.6,5.2),(62,40,2.1,6.15,5.6),(55,43,.9,5.95,5.1),(48,48,-1,7.1,6),(43,54,-3,6.45,5.7),(39,58,-3.9,4,4.4)])
    neck([(44,53,-2,5.3,4.3),(39,57,-3,4.95,4.3),(34,60,-5,3.3,3.55)])
    h=head('sharp fox mask',[(33,59,-4.3,3.7,3.35),(31,62,-5.5,4.1,3.7),(29.8,65,-6.2,2.7,2.75),(30.5,69,-6.8,1.18,1.5)],[(27.7,62.8,-8.1,.80),(33.7,61.4,-7.7,.70)],[((29.9,60,-6),(17,49.5,-8.4),2.45),((34,58,-3.4),(42,45.4,-2.3),2.35)],(30.8,69,-7.1,1))
    for n,rows in [('ForeNear',[(43.2,54,-6,3.2,2.7),(45,64,-7.1,2.6,1.9),(39.6,75,-8.3,1.67,1.45),(35.3,86,-8.5,1.16,1.09),(32.2,92.6,-9,1.52,1.3)]),('ForeFar',[(48.6,50,1.1,3.5,2.65),(51.4,61,1.5,2.15,1.71),(46.6,69,1.7,1.47,1.26),(43.1,80,1.3,1.31,1.14)]),('HindNear',[(67.2,39,.2,5.35,3.5),(66,48,-1,3.6,2.8),(60.8,57,-1.5,2.26,1.76),(54,66,-1.9,1.69,1.42),(51,75.5,-1.9,1.27,1.1)]),('HindFar',[(70.4,39,7.7,4.3,3.0),(72,49,8,2.8,2.16),(76,55,8.4,1.8,1.44),(72.5,66,8.2,1.12,1.01),(66.5,73,7.7,1.2,.97)])]:limb(n,rows,foot='paw')
    for j,a in enumerate([[(69,37,4),(76,35,4),(80,28,4),(77,22,4),(68,20,3),(56,18,3)],[(68,38,5),(76,32,6),(82,23,6),(80,17,7),(73,13,7)],[(71,39,5),(82,39,6),(91,36,7),(94,28,7),(94,18,8)]]):
        name=joint('WickTail.'+str(j),a[0],'Body',a[2]);tube('living tail wick',[(*p,r,r*.77) for p,r in zip(a,[2.7,4.3,4.75,3.95,2.5,.7] if j==0 else [2.5,4.2,4.4,3.5,.9])],'fur',name,n=25,flute=.05)
        end=a[-1];ribbon('burning wick',[end,(end[0]-1,end[1]-4,end[2]),(end[0]+1.5,end[1]-7,end[2])],[.72,1.1,.03],'flame',name,.21)
    for j in range(7):ribbon('shoulder pearl',[(48+j*2.5,40-j*.9,-1),(47+j*2.4,43-j*.8,-4),(43+j*2,48-j*.8,-5)],[.42,1.8,.04],'nacre','Body')
    return ['Three separate brush tails curve upward into independent candle wicks.','The tilted hunting pose has four separately bent limb chains, a long triangular mask, sharp ears and whisker pads.','Pearl scales along the shoulder follow the animal’s downhill spine.']
def bison():
    fur_torso([(83,45,6,3,4),(77,43,5.5,10,8.6),(68,42,3.4,14.3,11.3),(58,43,1.2,16,13.6),(49,44,-1,16.5,14),(42,47,-3.3,15.5,13.8),(36,50,-5.3,9.4,9.3)])
    neck([(45,49,-2.9,9.1,9.3),(37,53,-5.3,11.5,8.5),(30,56,-6.4,10.2,7.8),(26,58,-6.6,7.7,6.1)])
    h=head('heavy lowered bison face',[(27.1,51,-6.9,6.9,6.1),(25.7,57,-7.5,7.4,7.2),(23.6,62,-8.6,6.1,6.1),(20.9,67,-9.8,4.15,4.45),(21.4,69.8,-9.8,2.43,3.05)],[(24.7,57.8,-14.1,.90),(21.2,58,-4.4,.69)],[],(21,68.4,-10,2.1))
    for side,rows in [('Near',[(32,52,-12,3.1,2.9),(39,50,-14.8,2.84,2.62),(43.2,46,-16.1,2.23,2.05),(43.5,41,-17,1.52,1.30),(39.7,36.5,-17.2,.095,.12)]),('Far',[(18.8,54,-3.1,2.75,2.2),(12.2,55,-.7,2.4,2.01),(6,52,1.1,1.75,1.62),(4.7,46.5,2,.13,.18)])]:tube('crescent horn',rows,'nacre',h,n=24,flute=.042)
    for n,rows in [('ForeNear',[(47,53,-10,7.6,6.6),(46,65,-12.4,6.1,5.2),(43.8,73,-13.7,4.3,3.8),(42.4,84,-14,2.9,2.8),(40.8,92,-15,3.6,3.2)]),('ForeFar',[(57,51,.8,6.4,5.4),(59,65,1.4,5.2,4.2),(61,77,1.5,2.75,2.6),(62.9,89,1.7,2.92,2.8)]),('HindNear',[(74,50,-.5,8.2,6.4),(78.4,62,-2.1,5.6,4.7),(77.8,75,-3.1,3.2,2.8),(80.8,86.8,-4,2.6,2.5),(84,92,-4.6,3,3)]),('HindFar',[(80,49,11.6,6.5,5.5),(82,65,12.7,4.25,3.4),(82.8,77,12.3,2.75,2.62),(84.2,86.6,12,2.66,2.4)])]:limb(n,rows)
    bead(60.2,15,2,16.6,13.8,12,'nacre','Body')
    for j in range(25):
        t=j/24;x=31+52*t;y=28-9*sin(t*pi)+3*cos(j*.5);length=15+12*sin(j*4.13)**2;d=-7+(t-.5)**2*24
        ribbon('wax-sealed petition',[(x,y,d),(x+.8,y+4,d-1.8),(x+2.3*sin(j),y+length*.53,d-2.6),(x+3.8*sin(j*1.7),y+length,d-2.54)],[.59,1.4,1.55,1.08],'cloth','Body',.25)
        bead(x,y,d-.6,.47,.43,.35,'gold','Body')
        if j%4==0:chain((x,y,d),(x+4,y+2,d-.65),2.7,'Body')
    mane([(22,55,-12),(23,61,-15),(30,62,-12),(36,62,-11)],29,16,'fur',h)
    return ['A nacre dome and 25 separately folded petition ribbons build the shrine on the animal’s actual high hump.','The low bison skull, crescent horns, hanging beard and wide cloven forefeet reproduce its forward weight.','Draped petitions turn around the far side with attached wax seals and ties.']
design.update(courser=courser,stag=stag,hound=hound,hare=hare,ram=ram,fox=fox,bison=bison)
