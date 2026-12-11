root='signpost'
joint(root,(72,391,-95),(72,374,-95))
joint('hips',(183,218,4),(181,187,3),root);joint('body',(181,192,5),(176,100,8),'hips');joint('headWax',(176,99,7),(174,68,3),'body')
joint('letter',(68,387,-99),(72,382,-99),root)
arms={'L':[(152,103,5),(136,142,-2),(125,164,-9)],'R':[(203,101,9),(206,138,-1),(184,167,-14)]}
armr={'L':[(10,11),(9,10),(10,12)],'R':[(12,14),(11,12),(12,14)]}
legs={'L':[(163,222,2),(153,309,0),(144,383,-6),(129,404,-15)],'R':[(192,222,12),(205,314,15),(214,383,5),(207,404,-4)]}
tails={'train.L':[(155,187,-4,25),(144,226,-5,25),(146,274,-4,21),(144,353,-3,15),(135,398,-2,4)],
       'train.R':[(200,177,17,22),(215,218,17,23),(222,279,16,23),(230,350,15,17),(249,398,12,4)],
       'apron':[(181,175,-9,28),(174,222,-11,26),(167,267,-12,23),(164,313,-8,17),(160,363,-6,4)]}
exec((w/'breath-coat-controls.py').read_text().replace("p=root","p='hips'").replace("joint(name,p,q,root)","joint(name,p,q,'hips')"))
reins={'L':[(163,78,-3),(158,120,-15),(143,167,-33),(111,210,-52),(76,247,-67),(38,281,-88)],
       'R':[(181,75,-2),(184,121,-15),(179,169,-33),(155,208,-52),(130,245,-70),(100,288,-87)]}
for side,path in reins.items():
    par='headWax'
    for i,(p,q) in enumerate(zip(path,path[1:])):
        n=f'rein.{side}.{i}';joint(n,p,q,par);par=n
    p=path[-1];joint('seal.'+side,p,np.array(p)+[0,19,0],par)
b.addbones(bones)
clothpatch=(209,246,5,27)
# Full rear mantle carries the swept outer train. Open front reveals the two boots.
surface('Long driver mantle',[(180,93,9),(180,119,8),(180,175,10),(179,221,11),(186,283,12),(191,342,14),(192,391,17)],[(24,20),(36,25),(42,27),(43,27),(44,28),(48,30),(52,31)],leather,lambda t,a:blend('body','train.L' if math.cos(a)>0 else 'train.R',(t-.38)/.35),clothpatch,slit=(-.59,math.pi+.59),wrinkle=.14)
surface('Weighted belt',[(180,219,5),(180,207,4)],[(25,17),(25,18)],plate,'hips',(182,203,8,3),steps=10)
surface('Shoulder mantle',[(177,98,4),(180,116,4),(177,155,5),(177,192,6),(180,215,4)],[(23,18),(31,22),(31,20),(27,19),(25,18)],leather,'body',clothpatch,wrinkle=.13)
exec((w/'breath-coat-skin.py').read_text())
wax=b.mat('Old ochre seal wax',(.27,.133,.029),.08,.54)
sh=wax.node_tree.nodes.get('Principled BSDF');noise=wax.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=8.1
bump=wax.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.02;wax.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);wax.node_tree.links.new(bump.outputs[0],sh.inputs['Normal'])
ell('Sealed wax face',(174,79,5),(17.4,22.3,17.1),plate,'headWax',(175,74,7,10))
for i in range(32):
    a=i*math.tau/32;x=174+16.4*math.cos(a);z=5+15*math.sin(a);length=13+19*math.sin(i*2.3)**2
    p=(x,80,z);tube('Flowing wax off face',[p,(x+1.7,91,z+.8),(x-1,92+length*.36,z+1.2),(x-3,88+length,z+1.8)],[1.6,2.15,1.25,.75],wax,'headWax',8)
for side,path in reins.items():
    for i,(p,q) in enumerate(zip(path,path[1:])):
        p=np.array(p);q=np.array(q);f=i/(len(path)-1);k=f'rein.{side}.{i}'
        mid=(p+q)*.5+[1.4,.8,0]
        tube('Cast wax rein', [p,mid,q],[3.00-.85*f,2.85-.88*f,2.74-.84*f],wax,k,12)
        for h in [-1,1]:tube('Rills in wax rein',[p+[h*1.1,0,-1.2],mid+[h*1.15,.3,-1.6],q+[h*1.1,0,-1.2]],[.36,.45,.37],plate,k,7)
    p=np.array(path[-1]);k='seal.'+side
    ell('Wax encrusted pull weight',p+[0,8,0],(9.7,12,8.5),plate,k,(p[0],p[1]+5,4,6))
    for j in range(9):
        x=p[0]+6.8*math.cos(j*math.tau/9);z=p[2]+6*math.sin(j*math.tau/9)
        tube('Wax drips on weight',[(x,p[1]+7,z),(x+.5,p[1]+17,z),(x-.7,p[1]+21+3*np.sin(j),z)],[1.8,1.4,.34],wax,k)
    end=(41 if side=='L' else 98,371 if side=='L' else 381,-92)
    chains('Loose sign links',p+[0,20,0],end,11,k,iron)
panel('Weather-beaten direction board',[(31,369),(113,382),(111,417),(29,402)],-97,-88,leather,root)
for a,c in [((31,371,-97),(113,384,-97)),((30,402,-97),(111,416,-97))]:
    tube('Waxed wooden edge',[a,c],[2.1,2.4],plate,root)
for j in range(19):
    x=31+j*4.4;y=402+(x-31)*.17;z=-96.5
    tube('Old seal droplets',[(x,y,z),(x-.35,y+3,z-.5),(x-.5,y+4+5*np.sin(j*1.6)**2,z-.5)],[.93,.88,.28],wax,root)
litWax=glowmat('Lit amber destination seal',(.34,.16,.024),.65)
for i in range(5):
    x=45+11*i;y=384+1.72*i;n='letter' if i==2 else root
    for p,q in [((x,y+6),(x+2,y-4)),((x+2,y-4),(x+5,y-1)),((x,y+3),(x+4,y+1))]:
        tube('Stamped destination character',[(p[0],p[1],-98.2),(q[0],q[1],-98.3)],[.65,.62],litWax if i==2 else wax,n,7)
# Dense woven reverse and individually scalloped hem restore fabric weight at the combat angle.
backmat=b.mat('Soot-stained cloak weave',(.08,.057,.039),.015,.91)
tex=backmat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(b.out/'driver-weave.jpg'));tex.image.pack();backmat.node_tree.links.new(tex.outputs[0],backmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
backmat.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.14
for name,N,arange in [('Long driver mantle',50,(-.59,math.pi+.59)),('Shoulder mantle',50,None)]:
    ob=bpy.data.objects[name];ob.data.materials.append(backmat);layer=ob.data.uv_layers.active
    xy=b.xy(b.coords(ob));xyz=b.coords(ob)/b.unit
    for face in ob.data.polygons:
        i=face.index%(N-1 if arange else N);angle=arange[0]+(arange[1]-arange[0])*(i+.5)/(N-1) if arange else math.tau*(i+.5)/N
        if math.sin(angle)<.075:continue
        face.material_index=1
        for idx in face.loop_indices:
            j=ob.data.loops[idx].vertex_index
            layer.data[idx].uv=((xy[j,0]+.36*xyz[j,1])/37,(xy[j,1]+.13*xyz[j,1])/52)
for i in range(11):
    a=(i-5)*.23;orig=np.array([175+20*math.sin(a),86+4*math.cos(a),4-16*math.cos(a)])
    end=orig+[-5.4+4*math.sin(i),26+19*(.5+.5*math.cos(i*2.13)),1.7]
    tube('Wax veil over shoulder', [orig,.65*orig+.35*end+[1.2,0,-1],.35*orig+.65*end,end],[1.7,2.1,1.36,.32],wax,'headWax',8)
for tag,rows in [('L',[(154,101,-4,13),(148,118,-12,13),(146,148,-12,9),(138,176,-9,2)]),('R',[(195,95,3,13),(208,110,2,14),(211,148,0,9),(217,185,2,3)])]:
    strip('Scalloped shoulder drape '+tag,rows,leather,'shoulder.'+tag)
for tag,pts in legs.items():
    end=np.array(pts[-1]);ankle=np.array(pts[-2]);mid=.45*end+.55*ankle+[0,1,0]
    ell('Weathered boot vamp '+tag,mid+[0,4.8,-3],(8.7,6.5,12.5),plate,'foot.'+tag,(mid[0],mid[1],5,4))
