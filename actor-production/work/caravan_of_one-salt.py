patch=(149,233,12,17)
arms=[[(151,178,2),(134,214,0),(190,240,-22)],[(216,179,7),(221,215,9),(205,245,-12)]]
legs=[[(156,287,2),(145,369,2),(126,443,-8)],[(199,286,7),(212,367,14),(234,445,1)]]
body((180,254,4),(205,166,1),(213,112,0),arms,legs)
joint('crossbar',(115,68,15),(214,57,17),'chest')
packs=[(77,83,21,28,22,114,40),(167,83,20,29,33,164,45),(237,108,23,32,38,234,58),(103,151,18,29,37,124,40),(55,160,22,24,32,65,43),(80,235,20,29,43,117,115),(48,307,22,24,32,64,188)]
for i,(x,y,z,rx,ry,ax,ay) in enumerate(packs):joint('pack.'+str(i),(ax,ay,z),(x,y,z),'crossbar')
b.addbones(bones);limbs(arms,legs,(13,11,7),(15,12,9))
hood((211,142,0),24,31);collar(207,165,16,'chest',24,4)
outer('Porter tunic',[(205,158,1,19,18),(190,182,3,40,26),(181,214,4,38,25),(175,252,5,42,28)],'chest')
outer('Weighted undercoat',[(177,242,4,41,28),(171,304,5,54,32),(166,367,7,65,37),(163,424,8,72,38)],root,fold=3.5,wear=11)
for i in range(9):
    x=138+10*i;e=77+24*i
    pennon('Porter overcoat strip',[(x,227,0),(x+(e-x)*.3,286,-19),((x+e)*.5,354,-22),(e,413+16*math.sin(i),-16)],[5,12,9,.5],root,2,8)
for P in [[(114,24,18),(115,101,20),(119,170,18),(112,229,10)],[(57,41,21),(113,31,20),(177,42,21),(246,60,24)]]:
    tube('Warped yoke of the caravan',P,[4.2,4.8,4,3],plate,'crossbar',12)
for i,(x,y,z,rx,ry,ax,ay) in enumerate(packs):
    k='pack.'+str(i);ell('Individual salt-covered load',(x,y,z),(rx,ry,.68*rx),leather,k,(x,y,rx*.54,ry*.54))
    seam('Hanging cord',[(ax,ay,z),(ax+(x-ax)*.45,(ay+y-ry)*.5,z+1),(x,y-ry+2,z)],1.4,k)
    rim((x,y,z-rx*.43),rx*.77,ry*.87,2,k,thread,.85)
    if i==0:lens('Mirror on the leading pack',(x-11,y+3,z-rx*.52),rx*.43,ry*.55,4.2,k)
seam('Walking staff',[(196,217,-25),(185,298,-25),(173,379,-25),(161,457,-21)],2.4,'sleeve.L',gold)
rear_mantle(181,172,414,37,68,19,root,'full')
