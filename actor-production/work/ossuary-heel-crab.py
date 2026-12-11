bone('trail',(158,95,18),(173,71,16))
bone('carapace',(242,191,2),(245,143,1),'trail')
bone('heel.right',(239,184,-4),(197,137,-12),'carapace')
bone('heel.left',(262,187,-5),(278,124,-16),'carapace')
legs=[]
for side in [-1,1]:
    for i,t in enumerate(np.linspace(-.73,1.41,12)):
        sign='L' if side<0 else 'R';tag=f'{sign}.{i:02d}'
        alter=3.1*math.cos(i*1.64+side)
        def pos(sx,sy,sz):
            return np.array([248+side*math.cos(t)*sx+6*math.sin(t),174+sy*math.sin(t)+alter,sz])
        a=pos(53,24,11+3*math.sin(t))
        knee=pos(82,44 if t<0 else 55,7+4*math.cos(i))
        mid=pos(123 if side<0 else 117,48 if t<0 else 90,-2+4*math.sin(t))
        end=pos(153 if side<0 else 139,44 if t<0 else 116,13+6*math.sin(t))
        knee[1]-=9; mid[1]-=8; end[0]-=side*(7+3*math.cos(t)); end[1]+=11 if t<0 else 6;end[0]-=8*math.sin(t);end[1]+=4*np.cos(i*.63)
        legs.append((tag,[a,knee,mid,end]))
        for j,(p,q) in enumerate(zip([a,knee,mid],[knee,mid,end])):bone(f'toe.{tag}.{j}',p,q,'carapace' if j==0 else f'toe.{tag}.{j-1}')
tracks=[(177,108,30,.86,-.45),(153,70,35,1.,.31),(176,32,41,.83,-.48),(235,79,39,.75,.82)]
for i,(x,y,z,scale,twist) in enumerate(tracks):bone(f'print.{i}',(x,y+8,z),(x,y-8,z),'trail')
b.addbones(bones)
for k in ['heel.right','heel.left']:
    data=np.load(b.out/(k+'.npz'));v=data['v'];me=bpy.data.meshes.new(k);me.from_pydata([b.at(*p) for p in v],[],data['f'].tolist());me.update()
    ob=bpy.data.objects.new('Porous calcaneus '+k,me);bpy.context.collection.objects.link(ob);me.materials.append(paint);bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Preserve cortical ridges','DECIMATE');mod.ratio=.36;bpy.ops.object.modifier_apply(modifier=mod.name)
    for f in me.polygons:f.use_smooth=True
    uv(ob);b.bind(ob,k)
for i,(x,y) in enumerate([(228,160),(251,163),(268,168),(222,181),(246,184),(266,188),(237,198),(256,198)]):
    tooth('Ventral tarsal plate',(x,y+11,19),(x+2,y-12,19),12,8,'knuckle',enamel,'carapace')
for tag,path in legs:
    for j,(p,q) in enumerate(zip(path,path[1:])):
        key=f'toe.{tag}.{j}';v=q-p
        for k in range(3):
            start=p+v*(k/3);end=p+v*((k+1)/3)+norm(v)*.34
            radius=(5.7-j*1.12)*(1-k*.095)
            end[2]-=1.4*math.sin((k+1)*math.pi/3)
            tooth('Toe phalanx',start,end,radius,radius*.77,'fang' if j==2 and k==2 else 'knuckle',paint,key,.52)
            if k!=2 or j!=2:tooth('Knuckle cap',start-norm(v)*.68,start+norm(v)*1.0,radius*.84,radius*.70,'molar',enamel,key)
    tests.extend([(f'toe.{tag}.{j}',f'toe.{tag}.{j}','carapace',0) for j in range(3)])
# The dusty sole is a shallow positive shape. Older traces ahead are empty and outlined.
for i,(x,y,z,scale,ang) in enumerate(tracks):
    key=f'print.{i}';rot=np.array([[math.cos(ang),-math.sin(ang)],[math.sin(ang),math.cos(ang)]])
    def footpoint(u,v,offset=0):
        p=np.array([x,y])+rot@np.array([u*scale,v*scale]);return (p[0],p[1],z+offset+.13*v)
    outline=[(-5,18),(2,20),(7,17),(7,12),(4,8),(4,3),(8,-2),(12,-6),(13,-10),(11,-13),(7,-15),(-2,-16),(-8,-14),(-10,-10),(-10,-4),(-8,1),(-8,7),(-9,13)]
    points=[footpoint(u,v) for u,v in outline]
    ob=b.tube('Fine footprint in ossuary dust',points,[.65 if i==2 else .48]*len(points),powder if i==2 else root,key,True,6)
    if i==2:
        mid=b.at(*footpoint(0,0));vs=[mid,*[b.at(*p) for p in points]];fs=[(0,k+1,(k+1)%len(points)+1) for k in range(len(points))]
        o=b.mesh('White dust filling earliest sole',vs,fs,powder,key)
    for n in range(5):
        u=-8+n*4.65;v=-19.2+abs(n-2)*.8;r=1.15+n*.27
        pts=[footpoint(u+r*math.cos(a),v+r*.74*math.sin(a)) for a in np.arange(18)*math.tau/18]
        b.tube('Toe print',pts,[.32]*18,powder if i==2 else root,key,True,6)
        if i==2:
            tooth('Dust mound',footpoint(u,v-.7),footpoint(u,v+.8),r,r*.72,'molar',powder,key)
tests.extend([(n,n,'carapace',0) for n in ['heel.right','heel.left',*[f'print.{i}' for i in range(4)]]])
def verify():
    dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene
    samples=[(x,y) for x in range(90,392,7) for y in range(238,287,5)]
    return {'raysBetweenToeRows':clear(samples,200),'pairedWalkingRows':len(legs)//2,'heelBones':2,'dustTrails':len(tracks)}
