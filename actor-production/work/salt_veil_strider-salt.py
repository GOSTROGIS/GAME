patch=(122,249,12,21)
arms=[[(144,96,1),(125,140,2),(115,180,-2)],[(191,96,4),(214,143,5),(231,179,0)]]
legs=[[(149,270,3),(127,343,3),(112,429,-8)],[(184,269,9),(198,335,12),(212,424,-5)]]
body((164,256,5),(171,88,1),(175,29,0),arms,legs)
for i,(x,s) in enumerate([(146,-1),(190,1)]):joint('horizon.'+str(i),(x,130,-6),(x+s*60,195,-6),'chest')
b.addbones(bones);limbs(arms,legs,(10,8,5),(11,9,8))
hood((173,55,0),25,36);collar(174,88,18,'chest',22,5)
outer('Hooded shoulder mantle',[(174,80,1,15,12),(171,94,1,34,20),(167,112,4,51,24),(166,134,4,51,24)],'chest',(-2.72,2.90),fold=2.7,wear=8)
outer('Recessed rear lining',[(166,127,11,28,16),(166,193,16,33,18),(164,252,13,33,18),(160,283,12,31,17)],root,(1.58,4.66),fold=1.2)
for j in range(7):
    y=126+25*j;rx=13+1.4*j
    pts=[(174-rx,y,0),(167-rx*.4,y+12,-10),(175,y+18,-13),(176+rx*.64,y+10,-10),(175+rx,y-4,1)]
    tube('Open salt rib around the hollow',pts,[2.6,2.8,2.7,2.4,1.9],plate,'chest' if j<3 else root,9)
for i,(s,k) in enumerate([(-1,'horizon.0'),(1,'horizon.1')]):
    a=np.array((168+21*s,112,0));e=np.array((160+s*152,198,-9));m=np.array((170+67*s,184,-7))
    for j in range(4):
        pennon('Separate edge of the raised horizon',[a+[2*s*j,0,j],m+[3*s*j,j*2,j],(e+m)*.5+[0,j*1.5,j],e+[s*j*.7,j*.5,j]],[5,7.5,3.2,.2],k,1.5)
for i in range(10):
    side=-1 if i<5 else 1;j=i%5;x=(148 if side<0 else 188)+side*3*j
    ex=(65-13*j if side<0 else 211+16*j)
    pennon('Trailing strider linen',[(x,196,2+j),(x+side*12,248,1+j),((x+ex)*.49,309,0),(ex,384+18*math.sin(j*2+i),-6+j)],[5,9,7,.6],root,2.7,9)
for j in range(14):
    s=(-1,1)[j%2];i=j//2;p=np.array((168+s*(14+i*1.8),85+i*1.8,i))
    pennon('Crusted shoulder fringe',[p,p+[s*12,11,2],p+[s*(21+2*i),26+2*i,3],p+[s*(29+2*i),38+2.6*i,2]],[3,6.1,4.5,.4],'chest',1.8,3)
rear_mantle(167,101,368,41,73,16,root,'ribbed')
