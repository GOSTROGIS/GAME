patch=(145,248,12,24)
arms=[[(111,136,3),(99,193,4),(131,257,-11)],[(193,137,5),(211,196,7),(232,255,-8)]]
legs=[[(143,265,3),(129,355,-6),(117,452,-14)],[(173,265,6),(188,346,13),(199,438,2)]]
body((155,243,2),(159,120,0),(160,26,-1),arms,legs)
joint('crescent',(202,76,-7),(234,75,-7),'skull')
joint('mirage',(166,78,-17),(174,43,-17),'skull')
b.addbones(bones)
limbs(arms,legs,(14,11,8),(16,12,10))
outer('Braced upper robe',[(159,108,1,21,20),(156,138,2,47,28),(151,179,2,44,26),(154,208,1,40,24)],'chest')
outer('Undercoat',[(153,199,4,40,23),(155,263,6,46,28),(156,337,9,57,34),(155,411,10,69,36)],root,(-2.96,2.66),fold=4,wear=12)
for j,(top,end,width,depth) in enumerate([(106,26,11,-4),(119,44,13,-13),(132,75,17,-18),(144,101,18,-20),(150,134,16,-22),(166,161,15,-23),(180,191,16,-22),(193,208,11,-13),(197,222,8,-5)]):
    y=420+15*math.sin(j*2);pennon('Salt-frayed outer panel',[(top,202,depth),((top+end)/2+5,295,depth-4),(end+9,y-45,depth-8),(end,y,depth-4)],[6,width,width*.70,.6],root,2.6,8)
hood((162,72,0),41,61,mirror=False);lens('Crowded mirror face',(159,69,-23),34,48,10,'mirage')
# Tiny asymmetric brow, lips and nose fragments occupy one side of the dark face.
for x,y,rx,ry in [(177,55,4.8,1.8),(189,58,3.1,1.8),(183,69,2.4,5),(189,75,3.9,1.3),(182,88,3.7,1.4),(185,99,2.7,1.6)]:
    ell('Crowded facial relief',(x,y,-32),(rx,ry,2),plate,'mirage',(182,70,5,12))
collar(160,113,22,'chest',30)
seam('Lateral hinge stem',[(194,76,-5),(212,74,-6),(223,73,-6)],1.4,'crescent',gold)
V=[];F=[]
for j,t in enumerate(np.linspace(0,1,40)):
    y=7+135*t;right=231-4*math.sin(t*math.pi);left=right-11*math.sin(t*math.pi)**.78
    V.extend([(left,y,-7),(right,y,-6),(right,y,-3),(left,y,-4)])
    if j:
        for k in range(4):h=4*(j-1);F.append((h+k,h+(k+1)%4,h+4+(k+1)%4,h+4+k))
put('Hinged crescent profile',V,F,plate,'crescent')
rear_mantle(155,123,413,42,77,18,root,'full')
