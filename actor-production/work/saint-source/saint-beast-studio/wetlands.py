"""The amphibious, serpentine and avian procession animals."""
def stalk(name,points,radii,mat='hide',parent='Body'):
    rows=[(*p,r,r*.88) for p,r in zip(points,radii)]
    return limb(name,rows,mat,parent,foot='plain')
def curving(name,pts,rads,mat='hide',par='Body'):
    controls=[]
    for i in range(len(pts)-1):
        controls.append(joint(name+str(i),pts[i],controls[-1] if controls else par,pts[i+1]))
    def wt(q):
        i=min(len(controls)-1,int(q));return multiple_weights(controls[i],controls[min(i+1,len(controls)-1)],q-i,.8)
    tube(name,[(*p,r,r*.90) for p,r in zip(pts,rads)],mat,wt,n=24,steps=5)
    return controls
def ray():
    root=(50,35,0)
    tube('raised skate mantle',[(20,38,0,.3,.4),(32,36,0,3.5,3),(48,35,0,5.4,4),(61,35,0,4.4,3),(75,38,0,.4,.25)],'nacre')
    for s in [-1,1]:
        b=joint('Pectoral'+str(s),root,end=(61,40,s*16))
        edge=[(26,34,s*.5),(32,32,s*6),(55,31,s*13),(79,37,s*14),(85,44,s*16),(73,43,s*12),(56,42,s*9),(40,42,s*3),(33,40,s)]
        sail(root,edge,'nacre',b,s*1.8)
        for j in range(5):
            x=38+j*2;wire([(x,38,2*s),(x+2,39.5,s*3),(x+2,40,s*4.3)],.22,'dark',b)
        eye(36,33,s*1.9,1.18,b)
    curving('Whip tail',[(51,34,0),(45,30,1),(35,26,2),(30,19,4),(29,14,5)],[1.9,1.1,.72,.41,.04],'horn')
    return ['Paired cambered pectoral discs, a central raised mantle and a whip tail reconstruct the skate in the basin.','Five gill slits sit beneath each fin.']
def bird(kind):
    her=kind=='heron';cx,cy=(30,40) if her else (46,42)
    neckpts=[(32,43,0),(43,37,0),(57,28,0),(56,19,0),(62,14,0),(70,16,0)] if her else [(43,44,0),(32,40,0),(28,32,0),(34,23,0),(39,15,0),(35,12,0)]
    ns=curving('Cervical',neckpts,[6.5,4.1,2.9,2.1,2.3,2],'fur');h=ns[-1];x,y,_=neckpts[-1]
    bead(x,y,0,4.3,2.5,2.2,'fur',h)
    for s in [-1,1]:eye(x+.2,y-.4,1.9*s,.65,h)
    tip=(84,31,0) if her else (22,31,0)
    for dy in [-.55,.55]:tube('split bill',[(x,y+dy,0,1.4,1.35),((x+tip[0])*.5,(y+tip[1])*.5+dy,0,.93,.7),(tip[0],tip[1]+dy*.25,0,.06,.06)],'horn',h)
    bead(cx,cy,0,12.1,10.6,7.3,'fur','Body')
    for s in [-1,1]:
        r=(cx-1,cy-4,s*5.4);b=joint('Scapular wing'+str(s),r,end=(cx+3,cy+11,s*7.4))
        for band in range(3):
            tips=[(9+j*1.9+band*2,84-j*.86-band*7,s*(5+2*sin(j*.47))) if her else (92-j*1.24-band*2,61+j*1.1-band*6,s*(5+3*sin(j*.34))) for j in range(17)]
            fanfeathers('flight quill',(r[0]+band,r[1]+band*.8,r[2]+s*band*.38),tips,'fur',b,2.2 if band==0 else 1.65)
        pts=([(34,48,s*3),(33,59,s*4),(31,66,s*4),(46 if s<0 else 33,79,s*4),(50 if s<0 else 34,91,s*5)] if her else [(46,48,s*3),(47 if s<0 else 39,58,s*3),(52 if s<0 else 29,64,s*3),(50 if s<0 else 25,80 if s<0 else 65,s*4),(49 if s<0 else 24,90 if s<0 else 67,s*4)])
        foot=stalk('Wader leg'+str(s),pts,[2.1,1.05,1.25,.74,.55],'horn')
        xx,yy,dd=pts[-1]
        for j in [-1,0,1]:wire([(xx,yy,dd),(xx-1.8+j,yy+1.45,dd+j*1.2),(xx-4+j*1.7,yy+2,dd+j*2)],.34,'horn',foot)
    return ['Segmented S-neck, separate mandibles and three articulated toes follow the painting.','Three layers of overlapping flight feathers produce the '+('drooping heron train.' if her else 'diagonal crane quill fan and raised-foot silhouette.')]
def adder():
    pts=[(28,49,9),(54,48,12),(79,53,9),(86,63,3),(71,69,1),(43,66,2),(23,59,4),(13,63,0),(15,73,-6),(31,80,-8),(54,77,-6),(67,67,-2),(60,59,-4),(51,53,-5),(57,47,-3),(60,39,-2),(52,32,0),(44,23,0),(48,17,0),(56,16,0)]
    ctr=curving('Spinal coil',pts,[.08,2.1,3.7,4.2,4.4,4.3,4.4,4.6,5.4,5.8,6,6.1,5.7,4.9,3.7,3.3,3,2.7,2.6,2.8])
    h=ctr[-1];tube('viper cranium',[(48,18,0,2.8,3),(54,16,0,4.2,4.1),(61,14,0,3.6,3.3),(69,12,0,.6,1.5)],'nacre',h)
    tube('lower mandible',[(52,19,0,2,2.8),(59,22,0,1,2.3),(67,21,0,.4,1.3)],'hide',h)
    for s in [-1,1]:
        eye(58,13,s*3.1,1.0,h,True);tube('folding fang',[(64,15,s*1.8,.65,.57),(64.1,17,s*1.85,.46,.39),(63,19,s*1.7,.06,.04)],'ivory',h)
    return ['The viper is a single deforming spinal coil with asymmetrical depth and a lifted strike neck.','A separate jaw carries recessed eyes and paired recurved fangs.']
def lamprey():
    pts=[(39,96,4),(68,91,8),(86,82,5),(84,72,0),(68,66,0),(46,71,2),(26,75,-3),(15,67,-4),(18,57,-4),(32,50,-3),(47,45,-1),(57,37,0),(62,29,0)]
    cs=curving('Eel spine',pts,[.22,1.9,3.3,4.1,4.8,5.4,5.9,6.2,6.0,5.8,5.4,4.9,5.7])
    for j in range(1,10):
        a,b=pts[j:j+2];m=tuple((i+k)/2 for i,k in zip(a,b));sail(a,[(a[0],a[1]-2,a[2]),(m[0],m[1]-5,m[2]+.3),(b[0],b[1]-3,b[2])],'veil',cs[j],.23,False)
    h=cs[-1];bead(62,28,-1,6.2,6.9,3.6,'dark',h)
    for n in [0,1]:
        r=5.7-n*1.7
        for i in range(22-n*7):
            t=2*pi*i/(22-n*7);x=62+cos(t)*r;y=28+sin(t)*r*1.12
            tube('keratin tooth',[(x,y,-3.2,.49,.46),(x-.73*cos(t),y-.73*sin(t),-3.95,.32,.30),(x-1.26*cos(t),y-1.26*sin(t),-4.2,.06,.05)],'ivory',h,n=8)
    for s in [-1,1]:
        for j in range(7):bead(48+j*1.23,45-j*1.22,s*3.1,.32,.46,.18,'dark',cs[10])
    return ['A segmented S-spine carries a translucent dorsal fin and paired rows of seven gill pores.','Two concentric rings of modeled teeth surround the round feeding disc.']
def tortoise():
    tube('arched shell',[(11,52,0,.5,.5),(21,44,0,10,9),(36,39,0,15,13),(51,40,0,16,15),(66,44,0,12,13),(77,49,0,4,6)],'nacre',n=32)
    for s in [-1,1]:
        for j in range(5):
            x=22+j*9.3;y=43-4*sin(pi*j/4);bead(x,y,s*(8+3*sin(j*pi/4)),6.6,7.6,3.7,'nacre','Body')
        for i,x in enumerate([26,64]):
            low=stalk('Splayed foot'+str((s,i)),[(x,50,s*7),(x-3+i*5,57,s*9),(x-5+i*6,63,s*10),(x-7+i*7,66,s*11)],[4.5,3.3,2.4,2.3])
            for j in [-1,0,1]:wire([(x-7+i*7,66,s*11+j),(x-6+i*7,66.6,s*12+j)],.48,'ivory',low)
    h=curving('Neck',[(67,50,0),(75,40,0),(81,32,0),(86,27,0)],[5.3,3.7,3.4,3.2])[-1];bead(87,26,0,5.4,3.1,3.4,'hide',h)
    for s in [-1,1]:eye(88,25,s*3,.85,h)
    for j in range(8):
        t=j/7;x=43+1.3*sin(j*2.9);y=28-j*1.25;rad=16-4*t+1.6*sin(2*j)
        tube('nested alms dish',[(x,y+2.3,1,rad*.60,rad*.56),(x,y+.8,1,rad*.91,rad*.82),(x,y,1,rad,rad*.90),(x,y+.4,1,rad*.89,rad*.79),(x,y+1.2,1,rad*.58,rad*.52)],'nacre',n=36,steps=2)
    return ['The dome has separate side scutes, a low wide stance and a telescoping neck.','Eight nested alms dishes have modeled inner lips and concave bowls.']
def nautilus():
    c=(59,33);pts=[];rads=[]
    for j in range(32):
        t=j/31;ang=-2.4+t*2*pi*1.48;rad=1+31*t**1.5;pts.append((c[0]+rad*cos(ang),c[1]+rad*sin(ang),2.5*t));rads.append(.75+10*t)
    tube('chambered coil',[(*p,r,r*1.12) for p,r in zip(pts,rads)],'nacre',n=28)
    for j in range(10,31,2):
        x,y,d=pts[j];r=rads[j];a=math.atan2(pts[j+1][1]-pts[j-1][1],pts[j+1][0]-pts[j-1][0]);dx=-sin(a);dy=cos(a)
        wire([(x+dx*r*cos(k*pi/7),y+dy*r*cos(k*pi/7),d-r*1.10*sin(k*pi/7)) for k in range(8)],.19,'gold')
    bead(36,45,0,9.5,10,8,'skin','Body')
    for s in [-1,1]:eye(34,41,s*6.8,2,'Body',True)
    for j in range(13):
        t=j/12;x=34+j*.48;y=48+j*.4;d=(j-6)*1.2;xx=5+t*85;yy=62+30*sin(t*pi)
        pp=[(x,y,d),(x-6+14*t,y+8,d-2),(xx-6,yy-7,d-3),(xx,yy,d),(xx+3.1*sin(j),yy-4,d+2)]
        end=stalk('Palp'+str(j),pp,[2.25,1.65,1.03,.48,.05],'skin')
        for k in range(4):q=k/4;bead(blend(pp[2][0],xx,q),blend(pp[2][1],yy,q),d-3.6+3*q,.35,.37,.22,'ivory',end)
    return ['A thick open logarithmic coil carries transverse chamber sutures and a nacre aperture.','Thirteen individually jointed palps carry tapered tips and raised suckers.']
design.update(ray=ray,heron=lambda:bird('heron'),crane=lambda:bird('crane'),adder=adder,lamprey=lamprey,tortoise=tortoise,nautilus=nautilus)
