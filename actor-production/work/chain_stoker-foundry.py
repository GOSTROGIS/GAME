hips=(128,299,4);chest=(145,167,2);head=(174,93,-4)
arms=[[(110,115,3),(83,176,3),(43,249,-10),(30,280,-14)],[(194,128,7),(212,181,9),(261,260,-1),(274,278,-6)]]
legs=[[(103,302,2),(74,345,3),(55,412,-2),(31,432,-21)],[(154,300,9),(200,339,8),(198,416,0),(177,445,-29)]]
ksetup(hips,chest,head,arms,legs)
path=[(158,68,14),(123,54,13),(117,46,10),(150,29,4),(191,19,-1),(230,23,-7),(266,39,-11),(293,66,-16),(306,98,-20),(304,123,-23),(289,148,-24),(264,169,-23),(237,186,-21),(214,205,-22),(202,226,-26),(201,248,-30),(208,271,-34)]
whips=['whip.%02d'%j for j in range(len(path)-1)]
link_chain(whips,path,'furnace');joint('barb',path[-1],(215,285,-35),whips[-1])
joint('tail.drive',(130,304,3),(133,268,3),root);joint('fork',(274,278,-6),(278,383,-12),'hand.R')
b.addbones(bones)
for i,side in enumerate(['L','R']):
    hands(arms[i],side,15.3 if not i else 13.8,True);boots(legs[i],side,25.2)
claw(arms[0][-1],(14,346,-20),'hand.L',20)
sleeve('Fork handle',arms[1][-1],(283,379,-12),5.7,4.9,'fork')
tube('Square forging fork crossbar',[(257,384,-12),(300,392,-12)],[4.5,4.2],plate,'fork',8)
for j in range(4):
    x=258+14*j;y=382+2.4*j
    tube('Tapered fork tine',[(x,y,-13),(x-6,y+26,-15),(x-11,y+43,-17)],[3.9,3.15,1.15],plate,'fork',6)
furnacebody((128,293,6),(128,318,5),[(0,23,17),(.15,30,21),(.80,30,21),(1,21,17)],root)
spindle('Lower chain socket',(128,291,3),(128,307,3),[(0,15,10),(1,18,13)],root)
front_kiln('Bellows drum',(135,214,1),(128,265,2),32,'tail.drive',.46)
for p,q,k in [((129,302,3),(131,260,1),'tail.drive'),((131,224,1),(139,173,1),'furnace')]:
    p,q=np.array(p),np.array(q);tube('Spinal drawbar',[p,q],[5.5,6.4],black,k)
    for j in range(10):
        t=(j+.4)/10;c=p*(1-t)+q*t
        spindle('Square chain vertebra',c-[0,1.3,0],c+[0,1.3,0],[(0,7,6),(1,7,6)],k,N=10)
furnacebody((161,104,3),(141,181,4),[(0,31,24),(.13,48,29),(.57,48,32),(.83,35,25),(1,27,18)],'furnace')
for j in range(17):
    a=j*math.tau/17;v=np.array([math.cos(a),0,.74*math.sin(a)])
    p=np.array([159,107,2])+33*v;q=np.array([148,132,2])+47*v
    tube('Radial collar stave',[p,q],[3,2.15],plate,'furnace',8)
front_kiln('Canted stoker helm',(182,52,-2),(170,101,-4),18,'helmet',.31)
samples=np.array([spline(path,t) for t in np.linspace(0,1,1001)])
dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(samples,axis=0),axis=1))]
for j,s in enumerate(np.linspace(0,dist[-1],int(dist[-1]/5.8)+1)):
    i=min(len(samples)-1,int(np.searchsorted(dist,s)));p=samples[i];axis=unit(samples[min(1000,i+2)]-samples[max(0,i-2)])
    u=unit(np.cross(axis,[0,0,1]));v=unit(np.cross(axis,u));side=u if j%2==0 else unit(.25*u+.97*v)
    key=whips[min(len(whips)-1,i*len(whips)//1000)]
    link_ring('Alternating spine chain link',p,axis,side,3.15,4.8,1.39,key,edge if j%3 else black)
spindle('Spur on the chain',path[-1],(214,286,-37),[(0,3.6,2.7),(.35,3,2),(1,.23,.2)],'barb')
# Shoulder bell, hollow collar and the visible return of the drive chain connect the three drums.
spindle('Neck coupling',(166,86,3),(157,112,3),[(0,16,13),(.7,17,14),(1,22,17)],'furnace')
for j in range(3):
    aa=np.arange(60)*math.tau/60;pts=[np.array([162+39*math.cos(a),101+j*2+5*math.cos(a),2+26*math.sin(a)]) for a in aa]
    ring('Rolled neck collar',pts,1.45,edge,'furnace')
for i,side in enumerate(['L','R']):
    p=np.array(arms[i][0]);v=unit(np.array(arms[i][1])-p)
    spindle('Bolted shoulder bell',p-3*v,p+19*v,[(0,13,12),(.26,18,15),(.77,17,14),(1,15,13)],'arm.'+side)
    p=np.array(arms[i][2]);q=np.array(arms[i][3])
    sleeve('Heavy tool cuff',p-4*v,q,12.2,9,'hand.'+side)
for side,x in [('L',108),('R',150)]:
    tube('Drive chain guide rail',[(x,262,6),(x-2,275,7),(x-8 if side=='L' else x+5,291,7),(x-12 if side=='L' else x+9,302,6)],[2.5,3.2,3,1.9],plate,root,9)
for j in range(22):
    t=j/21;p=np.array([125+5*math.sin(t*math.pi),307+t*85,8-5*math.sin(t*2)])
    if t>.65:p+=np.array([72*((t-.65)/.35)**1.65,-10*((t-.65)/.35),0])
    axis=unit(np.array([0 if t<.65 else 75*((t-.65)/.35),24,0]))
    u=unit(np.cross(axis,[0,0,1]));link_ring('Return chain below the chassis',p,axis,u if j%2 else unit(.27*u+np.array([0,0,1])),3,4.2,1.27,'tail.drive',black)
