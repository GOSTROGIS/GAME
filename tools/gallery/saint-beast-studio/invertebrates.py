"""Procession arthropods and flying membrane specialists."""
def folded_shell(anchor,outline,center,mat,w):
    """A closed shell with convex upper and concave inner surfaces."""
    loops=[]
    for z in range(11):
        t=z/10;row=[]
        for x,y,d in outline:
            u=blend(center[0],x,t);vv=blend(center[1],y,t);dd=blend(center[2],d,t*t)
            row.append(vert(point(u,vv,dd),(u/100,1-vv/100),w))
        if loops:
            for k in range(len(row)):face((loops[-1][k-1],row[k-1],row[k],loops[-1][k]),mat)
        loops.append(row)
    for j in range(1,8):
        t=1-j/7;row=[]
        for x,y,d in outline:
            u=blend(center[0],x,t);vv=blend(center[1],y,t);dd=blend(center[2]+3,d,t*t)
            row.append(vert(point(u,vv,dd),(u/100,1-vv/100),w))
        for k in range(len(row)):face((loops[-1][k-1],row[k-1],row[k],loops[-1][k]),mat)
        loops.append(row)
def moth():
    b=curving('Thorax abdomen',[(49,36,0),(49,43,0),(49,51,0),(49,61,1),(50,72,2)],[2.6,4.3,3.3,2.5,.4],'fur')
    for s in [-1,1]:
        wp=(49+3*s,42,s*.6);wing=joint('Forewing'+str(s),wp,end=(49+35*s,29,s*4))
        edges=[(49+s*x,y,d) for x,y,d in [(1,38,0),(12,35,1),(28,28,4),(43,25,7),(43,30,7),(39,35,6),(36,38,6),(37,41,5),(33,44,4),(34,46,4),(27,50,3),(25,52,2),(21,54,1),(12,53,0),(4,47,0)]]
        sail(wp,edges,'cloth',wing,-3.1)
        lo=joint('Hindwing'+str(s),(49+3*s,48,1),end=(49+24*s,61,4))
        sail((49+2*s,47,1),[(49+s*x,y,d) for x,y,d in [(3,44,2),(25,46,3),(34,45,5),(31,54,4),(27,59,3),(22,59,3),(20,65,2),(14,62,2),(10,64,1),(5,52,1)]],'veil',lo,2.1)
        tip=(49+s*20,26,0);ant=joint('Antenna'+str(s),(49+s,36,0),end=tip)
        wire([(49+s,36,0),(49+5*s,30,0),tip],.34,'horn',ant)
        for i in range(12):
            t=i/12;x=49+s*(4+16*t);y=31-5*t
            wire([(x,y,0),(x+s*(1.7+2*sin(t*pi)),y-3*sin(t*pi)-1,-.3)],.17,'horn',ant)
        eye(49+2*s,37,-1.8,.80,b[0])
    return ['Two independent pairs of pleated linen wings carry separate scalloped margins.','Feather-combed antennae and a segmented furry abdomen retain the moth silhouette.']
def beetle():
    bead(52,46,1,13,15,8,'horn','Body');bead(43,61,0,8,7,6,'horn','Body')
    for s in [-1,1]:
        a=(47,52,2) if s<0 else (60,47,3);c=(38,34,-5) if s<0 else (71,32,-4)
        outline=([(27,47,0),(25,35,1),(30,24,3),(42,13,5),(60,5,7),(54,16,5),(50,25,4),(47,38,3),(46,49,2)] if s<0 else [(58,48,1),(61,33,3),(68,9,7),(76,16,7),(82,27,4),(81,39,2),(71,48,0),(62,53,0)])
        w=joint('Elytron'+str(s),a,end=c);folded_shell(a,outline,c,'nacre',w);wire(outline+[outline[0]],.28,'gold',w)
        for j in range(3):
            x=40+j*6;y=58-j*5
            tip=(12+j*2,56+j*9,-4) if s<0 else (78+j*3,65-j*10,5)
            stalk('Tarsus'+str((s,j)),[(x,y,s*3),(x+5*s,y-1,s*7),((x+tip[0])/2,tip[1]-4,s*11),tip],[1.35,1.0,.78,.16],'horn')
        pts=([(41,64,-2),(36,70,-3),(30,74,-4),(26,82,-5),(30,79,-6)] if s<0 else [(47,65,1),(47,69,0),(44,76,-1),(39,82,-3),(37,80,-4)])
        stalk('Pincers'+str(s),pts,[2.9,2.4,1.9,.7,.09],'horn')
        eye(42+s*4,60,-4.4,.78,'Body')
    tube('reliquary tooth',[(54,21,-2,.35,.5),(55,25,-2,3.4,2.1),(56,29,-2,3.9,2.3),(55,34,-2,1.8,1.3),(56,38,-2,.14,.21)],'ivory')
    for j in range(7):chain((42+j*2,47,0),(51+j*1.4,28,-.7),1+j%2,'Body')
    return ['Open asymmetrical double-walled elytra expose a suspended tooth held by gold filaments.','Six jointed tarsi and forked mandibles give the beetle a stance beneath its spread shells.']
def bat():
    h=curving('Censer body',[(49,57,1),(53,48,0),(59,39,0),(66,30,0),(70,26,0)],[2,4.4,5.2,3.6,3.4],'fur')[-1]
    for s in [-1,1]:
        x=70+s*3;ribbon('lancet ear',[(x,27,s),(x+s*2,22,s*2),(x+s*2,17,s*2.7)],[1.3,1.7,.09],'skin',h);eye(x,26,-2,.66,h)
        root=(57 if s<0 else 62,38,s*3);wrist=(43,8,-3) if s<0 else (83,23,5)
        w=joint('Wing arm'+str(s),root,end=wrist);ww=joint('Finger fan'+str(s),wrist,w,end=(14,49,-4) if s<0 else (96,66,8))
        tube('wing arm',[(*root,2,2),((root[0]+wrist[0])/2,root[1]-2,s*5,1.6,1.4),(*wrist,.9,.85)],'horn',w)
        tips=([(0,19,-4),(2,36,-6),(14,53,-8),(28,44,-6),(39,48,-4),root] if s<0 else [(91,31,6),(96,47,8),(96,66,9),(85,54,7),(74,47,5),root])
        edge=[]
        for j,p in enumerate(tips):
            if j:
                q=tips[j-1];edge.append(((p[0]+q[0])*.5,(p[1]+q[1])*.5-3,(p[2]+q[2])*.5))
            edge.append(p);wire([wrist,((p[0]+wrist[0])*.5,(p[1]+wrist[1])*.5-2,(p[2]+wrist[2])*.5),p],.38,'horn',ww)
        sail(wrist,edge,'veil',ww,.87,False)
        chain((55+s*4,48,s*3),(48+s*4,65,s*3),2,'Body')
    tube('incense chamber',[(48,62,0,1.6,1.6),(48,66,0,4.9,4.4),(48,70,0,5.9,5.1),(48,74,0,3.4,3.2),(48,76,0,.7,.7)],'gold',n=22)
    for j in range(18):
        t=j*pi/9;bead(48+4.9*cos(t),69+.5*sin(3*t),4.5*sin(t),.58,.79,.43,'dark','Body')
    return ['The wing fingers anchor scalloped membrane panels at the wrist.','A pierced brass censer hangs beneath the furred body on separate chains.']
def centipede():
    knots=[(27,36,4),(41,30,6),(62,33,7),(74,42,6),(73,51,4),(63,58,1),(48,63,0),(36,69,-2),(30,76,-4)]
    path=[lerp_rows(knots,j*(len(knots)-1)/21).tolist() for j in range(22)];last='Body'
    for j,p in enumerate(path):
        x,y,d=p;last=joint('Ring%02d'%j,p,last,path[min(j+1,21)] if j<21 else (x-3,y+3,d));sz=1.55+3.1*sin((j+1)/24*pi)**.55
        bead(x,y,d,sz+1.85,sz+1.7,sz,'horn',last)
        if j<21:
            dx,dy=path[j+1][0]-x,path[j+1][1]-y;norm=math.hypot(dx,dy);dx/=norm;dy/=norm
            for s in [-1,1]:
                leg=[(x,y,d+s*1.2),(x-s*dy*4,y+s*dx*4+1,d+s*2),(x-s*dy*7-dx,y+s*dx*7-dy+4,d+s*5),(x-s*dy*9-2*dx,y+s*dx*9-2*dy+7.4,d+s*7)]
                tube('walking leg',[(*q,r,r) for q,r in zip(leg,[1.5,1.18,.91,.77])],'horn',last,n=10)
                bead(*leg[-1],.91,1.03,.94,'gold',last)
    for s in [-1,1]:
        x,y,d=path[-1];eye(x+s*1,y-.3,d-2,.61,last);wire([(x,y,d),(x-3+s*3,y+4,d+s*2),(x-3+s*9,y+7,d+s*4),(x-6+s*15,y+6,d+s*5)],.24,'gold',last)
    return ['Twenty-two articulated lacquered rings follow a continuous S-curve.','Paired walking legs carry individual gilt thimble tips and feelers extend beyond the head.']
def spider():
    bead(76,25,3,11,13,10,'nacre','Body');bead(65,35,0,8,7,7,'horn','Body');bead(58,43,-2,5,5,5,'skin','Body')
    for s in [-1,1]:
        for j in range(4):
            start=(62+j*2,40-j*2,s*3)
            if s<0:mid=(33-j*6,24+j*4,-5-j);tip=(16-j*3,58+j*5,-8-j)
            else:mid=(81+j*4,41-j*5,5+j);tip=(70+j*8,94-j*6,4+j)
            stalk('Spinner leg'+str((s,j)),[start,((start[0]+mid[0])*.5,mid[1]+2,s*6),mid,((mid[0]+tip[0])*.5,(mid[1]+tip[1])*.5,s*9),tip],[1.7,1.4,1.2,.83,.14],'horn')
        for j in range(3):eye(56+j*1.4,41+.5*abs(1-j),-5.8+s*.4,.39,'Body')
        stalk('Chelicera'+str(s),[(57+s*2,45,-3),(56+s*2,48,-4),(54+s*2,50,-4.6)],[1.2,.67,.06],'ivory')
    return ['Eight articulated legs fan around the suspended pearl abdomen at different depths.','Multiple inset eyes and hooked chelicerae sit beneath the compact cephalothorax.']
def scorpion():
    p=[(46,62,0),(54,58,0),(62,51,1),(69,44,2),(74,37,3),(75,29,4),(67,21,5),(56,17,5),(44,18,3)]
    cs=curving('Tail chain',p,[5.6,6.3,5.8,5,4.4,3.9,3.7,3.2,2.5],'horn')
    for j in range(4,9):bead(*p[j],3.1,2.9,2.7,'nacre',cs[min(j,7)])
    for j in [0,1]:
        tube('suture needle',[(44,18+j*1.1,3+j*.9,1.6,1),(39,17+j*2.2,2+j,1,.8),(34+j*4,21+j*2,1+j,.07,.08)],'ivory',cs[-1])
    bead(44,64,0,8.6,6.5,7,'horn','Body')
    for s in [-1,1]:
        for j in range(4):
            x=47+j*3;y=64-j*2
            stalk('Scorpion foot'+str((s,j)),[(x,y,s*3),(x+s*(6+j),y+2,s*6),(x+s*(12+j),y+4,s*9),(x+s*(13+j),y+10,s*10)],[1.35,1.05,.81,.17],'horn')
        a=(22,68,-4) if s<0 else (66,67,3);end=stalk('Pedipalp'+str(s),[(42,64,s*3),(40+s*8,62,s*5),a],[3.8,3.1,3.2],'horn')
        x,y,d=a;bead(x,y,d,4.7,5.6,3.7,'nacre',end)
        for j in [0,1]:
            pts=([(x-2+j*4,y+2,d),(x-3+j*6,y+7,d),(x+1+j*4,y+12-j,d),(x+4,y+13-j*2,d)] if s<0 else [(x-2+j*4,y+2,d),(x-6+j*6,y+8,d),(x-14+j*4,y+15-j,d),(x-18+j*3,y+17-j,d)])
            tube('pincer', [(*q,r,r*.9) for q,r in zip(pts,[2.4,1.7,.87,.08])],'horn',end)
    return ['Jointed segments curve up to a paired surgical-needle sting.','Asymmetrical pedipalps each end in two modeled hooked fingers.']
design.update(moth=moth,beetle=beetle,bat=bat,centipede=centipede,spider=spider,scorpion=scorpion)
