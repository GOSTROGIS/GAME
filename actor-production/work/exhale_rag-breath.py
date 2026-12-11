root='cuff'
path=[(229,358,-28),(220,335,-5),(187,304,2),(157,267,8),(143,217,14),(137,169,16),(146,126,12),(165,100,9),(196,83,5),(228,79,2),(255,92,-5)]
radii=[(33,28),(24,22),(32,29),(59,46),(80,60),(79,58),(67,49),(51,40),(29,26),(13,13),(3.5,4)]
joint(root,path[0],path[1])
for i,(n,par) in enumerate([('lower',root),('belly','lower'),('crest','belly'),('tip','crest')]):
    j=[1,3,6,8][i];joint(n,path[j],path[j+1],par)
joint('chain',(222,379,-20),(229,434,-21),root)
joint('plummet',(229,434,-21),(229,461,-21),'chain')
joint('exhaust',path[0],(250,390,-36),root)
joint('whistle',path[-1],(246,58,-7),'tip')
b.addbones(bones)
names=[root,'lower','belly','crest','tip']
def section(t,a):
    for j,edge in enumerate([.11,.35,.60,.84]):
        if t<edge-.035:return names[j]
        if t<edge+.035:return blend(names[j],names[j+1],(t-edge+.035)/.07)
    return names[-1]
cloth=surface('Inflated crescent soot cloth',path,radii,leather,section,(163,148,13,45),wrinkle=.033,steps=72,N=80)
def key(t):
    k=section(t,0);return k if isinstance(k,str) else max(k,key=k.get)
for t,width in [(.01,1.65),(.055,1.2),(.105,.9),(.44,1.7),(.71,1.2)]:
    hoop('Burnished stitched binding',cloth,t,width,iron,key(t))
for h,a in enumerate([4.11,4.89,5.63,2.65]):
    for i,t in enumerate(np.linspace(.075,.95,86)):
        ang=a+.17*math.sin(t*9+h)
        p=cloth(t,ang);q=cloth(t+.004,ang+.009)
        tube('Individual saddle stitch',[p,q],[.57,.49],thread,key(t),6)
for y in range(387,430,5):
    pts=[(226+2*math.cos(a),y+3.3*math.sin(a),-21+1.2*math.cos(a+y)) for a in np.arange(18)*math.tau/18]
    b.tube('Plummet chain link',pts,[.62]*18,copper,'chain',True,6)
tube('Tapered plummet',[(227,429,-21),(227,436,-21),(228,440,-21),(228,445,-21),(229,463,-21)],[2.1,3.4,6.4,4.9,.25],plate,'plummet',12)
for side,base,ctrl in [(1,[(228,358,-29),(238,379,-43),(256,389,-44),(245,410,-39),(235,423,-34)],'exhaust'),(-1,[(254,92,-6),(270,76,-8),(259,64,-5),(221,52,-1),(204,16,1)],'whistle')]:
    for i in range(5):
        pts=[(x+i*1.1*math.sin(j*2.1),y+i*.8*math.cos(j),z+i*1.2) for j,(x,y,z) in enumerate(base)]
        if i==2:ember('Fine breath spine',pts,haze,ctrl,.38)
# Soft, intersecting textured wisps leave a hollow throat and fade into the air.
vapor=b.mat('Translucent breath',(.05,.15,.23),0,.9);nodes=vapor.node_tree.nodes;links=vapor.node_tree.links
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(w/'polished-renders/hollow_smelter/blue-combustion.png'));tex.image.pack()
sh=nodes.get('Principled BSDF');links.new(tex.outputs[0],sh.inputs['Base Color']);links.new(tex.outputs[0],sh.inputs['Emission Color']);sh.inputs['Emission Strength'].default_value=.42
mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.68
links.new(tex.outputs['Alpha'],mul.inputs[0]);links.new(mul.outputs[0],sh.inputs['Alpha']);vapor.surface_render_method='BLENDED'
for n,pts,k in [('Whistling curl',[(250,92,-4),(267,97,-9),(269,78,-9),(255,67,-8),(221,49,-2),(214,33,1),(200,14,2)],'whistle'),('Escaping breath',[(219,345,-10),(233,366,-28),(247,378,-34),(260,392,-34),(246,401,-34),(247,416,-29),(237,427,-25)],'exhaust')]:
    for i in range(4):
        verts=[];ff=[];UV=[]
        for j in range(42):
            t=j/41;p,u,v=frame(pts,t);s=math.pi*i/4+.24*math.sin(t*7+i)
            for h in range(5):
                f=h/4-.5;verts.append(p+(12+5*t)*f*(u*math.cos(s)+v*math.sin(s)));UV.append((h/4,1-t))
        for j in range(41):
            for h in range(4):
                a=j*5+h;ff.append((a,a+1,a+6,a+5))
        ob=put(n,verts,ff,vapor,k);layer=ob.data.uv_layers.new(name='Breath wisp')
        for lp in ob.data.loops:layer.data[lp.index].uv=UV[lp.vertex_index]
