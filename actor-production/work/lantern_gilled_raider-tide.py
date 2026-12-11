# The illustration remains the reference. The skinned mesh uses an unlit copy to remove baked gill highlights.
unlit=bpy.data.images.load(str(b.out/'raider-unlit-hide.png'));unlit.pack()
for material in (leather,plate):
    for nd in material.node_tree.nodes:
        if nd.type=='TEX_IMAGE':nd.image=unlit
arms=[[(122,106,3),(116,136,2),(101,176,0),(80,224,-8)],[(168,100,5),(198,133,6),(211,176,2),(221,227,-6)]]
legs=[[(136,203,5),(123,256,5),(120,313,4),(117,360,-2)],[(163,202,9),(181,247,11),(191,302,6),(194,370,-7)]]
skeleton((147,202,6),(148,171,4),(146,105,0),arms,legs,'puddle.bank')
gills=[(139,104,-14,7,-6),(131,150,-20,4,-6),(157,169,-20,8,3)]
for j,(x,y,z,w,h) in enumerate(gills):
    parent='skull' if j==0 else 'back';joint(f'gill.{j}',(x,y+4,z),(x+w,y+h,z),parent)
pool=[(78,321,14,7,34),(153,352,17,7,36),(228,327,18,7,34)]
for i,(x,y,z,rx,ry) in enumerate(pool):joint(f'pool.{i}',(x,y,z),(x,y-ry,z),'puddle.bank')
b.addbones(bones);swatch=(149,132,7,14)
organic('Layered blackwater chest',[(146,101,3),(148,116,3),(148,141,3),(150,166,4),(147,187,6),(148,204,6)],[(12,10),(26,16),(27,18),(26,18),(18,13),(15,11)],'back')
organic('Raider pelvis',[(146,187,6),(151,205,8),(152,219,9)],[(17,12),(22,14),(17,12)],'hips')
organic('Streamlined lantern hood',[(151,39,2),(150,61,2),(145,77,-1),(138,88,-4),(135,104,-7),(131,111,-8)],[(6,5),(14,12),(19,14),(15,12),(7,8),(1,2)],'skull',(145,73,5,9))
for j,(p,q,rad) in enumerate([((141,75,-2),(145,25,2),8),((151,67,0),(169,15,4),9),((155,72,1),(178,36,6),7),((132,77,-3),(125,40,4),5)]):
    fin('Jagged cranial sail',p,q,rad,3.3,'skull')
orbit((150,78,-13),2.5,'skull')
for i in range(12):
    s=-1 if i%2==0 else 1;p=(148+13*s,47+i*3.4,rng.uniform(-3,8));branching(p,8+3*math.sin(i),s,'skull')
bodyparts(arms,legs,[[(9,8),(7.6,7),(6.8,6),(3.3,3.2)],[(12,11),(10,9),(8.2,7.5),(6,5.5)]],[[(12,10),(9,8),(7.5,7),(5.6,5.2)],[(13,12),(11,10),(9,8),(7,6)]])
for i,s in enumerate(['L','R']):
    q=np.array(arms[i][-1]);p=q+[(-2 if i==0 else 2),9,0];ell('Shaped claw palm',p,(5.6,8.5,4.7),scale,'palm.'+s)
    tips=[p+[(j-1.5)*4-2,20+8*math.sin(.3+j),-3.4*j] for j in range(4)];membrane('Thin claw web',p+[0,3,0],tips,'palm.'+s)
    shoulder=np.array(arms[i][0])
    for j in range(6):
        sg=-1 if not i else 1;p=shoulder+[j*sg*.9,j*2.7,j*1.2];q=p+[sg*(13+2*j),11+j*.7,4]
        fin('Layered gill pauldron',p,q,7.7-j*.51,3,'upper.'+s)
    shell_studs(shoulder+[0,-1,-9],'upper.'+s)
membrane('Far webbed foot',legs[0][-1],[(84,386,-18),(94,388,-23),(103,383,-28),(121,372,-13)],'foot.L')
membrane('Forward webbed foot',legs[1][-1],[(159,409,-19),(176,418,-29),(192,412,-35),(200,417,-29),(207,405,-21)],'foot.R')
mantle((149,192,5),20,12,112,'hips',24)
for i in range(6):
    p=np.array([140,119+i*9,-11]);q=p+[28,15,-1]
    tube('Swept dark rib plate',[p,p+[8,8,-6],q],[2.3,2.8,1.1],scale,'back',8)
for j,(x,y,z,w,h) in enumerate(gills):
    # Three separate emitting ribbons sit on raised black gill beds. Each ribbon slides under a stationary lip.
    par='skull' if j==0 else 'back';key=f'gill.{j}'
    pts=[np.array([x+w*t,y+h*t+1.4*t*t,z-.8*math.cos(t)]) for t in np.linspace(-1,1,20)]
    tube('Black gill bed',pts,[3.1]*20,horn,par,12)
    emit=[p+[0,0,-2.9] for p in pts]
    tube('Lantern gill filament',emit,[.33+1.25*math.sin(math.pi*i/19)**.68 for i in range(20)],aqua,key,8)
    for k in range(4,17,4):ell('Bright gill photophore',emit[k]+[0,-.1,-.4],(1.15,.92,.82),aqua,key)
# Receding dorsal scales catch light on the back while the separate gill strips remain the only lit tissue.
for row in range(6):
    for col in range(7):
        a=(col-3)*.38;rz=16 if row<4 else 12;rx=25 if row<4 else 20
        p=np.array((148+rx*math.sin(a),111+row*12+2*math.sin(col),4+rz*math.cos(a)))
        q=p+[2.9*math.sin(a),15+3*math.cos(a),2+2*np.cos(a)]
        fin('Overlapping shingle of dorsal armor',p,q,4.9,2.6,'back',(160+(col-3)*1.1,124+row*4,2.2,4.3))
puddle_water=b.mat('Depth of pale water',(.003,.012,.016),.06,.28)
pb=puddle_water.node_tree.nodes.get('Principled BSDF');pb.inputs['Alpha'].default_value=.38;puddle_water.surface_render_method='DITHERED'
for j,(x,y,z,rx,ry) in enumerate(pool):
    pts=[(x+rx*math.cos(a)*(.77+.23*abs(math.cos(a))),y+ry*math.sin(a),z+2*math.cos(a)) for a in np.arange(50)*math.tau/50]
    ring('Slender boundary of brackish puddle',pts,.45,horn,'puddle.bank')
    ell('Deepening pool viewed edge-on',(x,y,z),(rx*.83,ry*.92,1.1),puddle_water,f'pool.{j}')


