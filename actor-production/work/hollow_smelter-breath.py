root='girdle'
joint(root,(157,243,2),(155,214,1));joint('body',(155,217,1),(158,104,4),root);joint('hood',(157,114,3),(173,40,4),'body')
joint('draft',(154,124,0),(167,226,-5),'body');joint('jet',(173,224,-8),(257,297,-12),'draft')
joint('outlet',(251,288,4),(269,323,-6),root)
arms={'L':[(101,93,5),(89,147,0),(80,222,-17)],'R':[(211,110,12),(230,158,14),(249,221,-4)]}
armr={'L':[(21,23),(15,16),(19,23)],'R':[(18,19),(13,15),(17,19)]}
legs={'L':[(138,249,0),(122,337,0),(103,423,-10),(97,458,-13)],'R':[(172,249,8),(191,333,19),(219,400,23),(239,433,14)]}
tails={'side.L':[(123,214,2,19),(115,254,5,25),(104,303,4,27),(86,351,3,23),(68,380,2,7)],'side.R':[(195,213,13,15),(205,249,10,21),(218,303,10,28),(229,345,9,19),(248,386,6,5)],
       'apron.L':[(142,238,-16,18),(137,265,-17,18),(131,308,-12,18),(125,351,-10,12),(117,375,-8,4)],'apron.R':[(161,238,-14,18),(171,262,-15,17),(171,301,-14,16),(168,348,-12,12),(163,364,-9,3)]}
exec((w/'breath-coat-controls.py').read_text());b.addbones(bones)
clothpatch=(112,285,5,22)
waist=surface('Split furnace apron waist',[(155,255,5),(154,248,5),(153,239,5)],[(39,26),(44,28),(42,26)],plate,root,(151,246,13,4),wrinkle=.04)
bodyshape=surface('Open furnace coat around negative',[(153,241,4),(152,206,6),(157,160,8),(161,121,10),(161,97,10)],[(40,30),(43,34),(44,34),(45,30),(42,25)],leather,'body',clothpatch,slit=(-.65,math.pi+.63),wrinkle=.055)
hoodshape=surface('Hood surrounding empty chimney',[(161,124,11),(158,105,12),(160,79,14),(168,48,14),(177,29,13),(184,24,12)],[(44,31),(37,29),(31,26),(19,19),(9,11),(2,4)],leather,'hood',(142,74,4,20),slit=(-.72,math.pi+.67),wrinkle=.043,N=54)
for shape,k in [(bodyshape,'body'),(hoodshape,'hood')]:
    for a in [-.65,math.pi+.63]:
        pts=[shape(t,a) for t in np.linspace(0,1,45)]
        tube('Soot-black bound edge',pts,[1.5]*45,iron,k,8)
        for j in range(0,43,3):tube('Laced edge seam',[pts[j],pts[j+1]],[.65,.55],thread,k,6)
for tag,p,c in [('L',(105,103,11),(83,101,-7)),('R',(208,115,16),(225,118,-1))]:
    sh=surface('Ribbed furnace shoulder '+tag,[p,c],[(21,20),(17,16)],plate,'shoulder.'+tag,(100,96,6,10),steps=12,N=40)
    for t in [.11,.32,.54,.77,.98]:hoop('Shoulder ferrule',sh,t,1.45,iron,'shoulder.'+tag)
exec((w/'breath-coat-skin.py').read_text())
vent=surface('Draft outlet',[(242,292,9),(254,302,8),(262,312,2),(270,323,-11)],[(8,8),(9,9),(11,12),(13,12)],plate,'outlet',(268,316,5,4),steps=24,N=38)
for t in [.5,.90,.99]:hoop('Exhaust collar',vent,t,1.23,copper,'outlet')
for side,leg in legs.items():
    p,q=leg[1],leg[2]
    for t in [.12,.30,.51,.79]:
        c=np.array(p)*(1-t)+np.array(q)*t
        strap('Boot strap',[(c[0]+6*math.cos(a),c[1]-1,c[2]+7*math.sin(a)) for a in np.linspace(0,math.tau,22)],1.12,copper,'shin.'+side)
# A physically empty apron encloses curved wisps which can be compressed toward the outlet.
fire=b.mat('Translucent blue combustion',(.26,.53,.77),0,.82);tree=fire.node_tree
image=tree.nodes.new('ShaderNodeTexImage');image.image=bpy.data.images.load(str(b.out/'blue-combustion.png'));image.image.pack()
shader=tree.nodes.get('Principled BSDF');tree.links.new(image.outputs['Color'],shader.inputs['Base Color'])
tree.links.new(image.outputs['Color'],shader.inputs['Emission Color']);shader.inputs['Emission Strength'].default_value=1.12;tree.links.new(image.outputs['Alpha'],shader.inputs['Alpha']);fire.surface_render_method='BLENDED'
for i in range(6):
    path=[(162,112,3),(155,143,3),(147,176,-1),(153,207,-4),(167,226,-7),(197,245,-10),(214,269,-10),(246,283,-8),(266,308,-3)]
    pts=[];faces=[];groups=[];uvs=[]
    for j in range(57):
        t=j/56;p,u,v=frame(path,t);a=i*math.pi/6+.48*math.sin(t*8+i)
        width=6+18*math.sin(t*math.pi)**.8
        for h in range(11):
            k=h/10-.5;pos=p+width*2*k*(u*math.cos(a)+v*math.sin(a))+v*(2.8*math.sin(t*18+i+3*k)+i-2.5)
            pts.append(pos);groups.append(blend('draft','jet',(t-.45)/.19));uvs.append((h/10,1-t))
    for j in range(56):
        for h in range(10):
            a=j*11+h;faces.append((a,a+11,a+12,a+1))
    ob=put('Curled flame vane',pts,faces,fire,groups);layer=ob.data.uv_layers.new(name='Combustion');ids=np.empty(len(ob.data.loops),np.int32);ob.data.loops.foreach_get('vertex_index',ids);layer.data.foreach_set('uv',np.asarray(uvs,'f')[ids].ravel())
# Deep pleated apron, the overhead strap and an exposed copper air valve.
back=surface('Scorched pleated furnace skirt',[(154,246,10),(155,264,11),(150,306,13),(145,348,14)],[(35,25),(40,28),(50,34),(62,36)],leather,lambda t,a:blend(root,'side.L' if math.cos(a)>0 else 'side.R',t),clothpatch,slit=(.18,math.pi-.18),wrinkle=.14)
for tag,rows in [('L',[(144,38,12,7),(135,66,9,13),(125,104,7,18),(125,141,1,14),(127,188,1,14),(134,223,-9,12),(146,236,-16,8)]),('R',[(184,29,14,6),(195,63,9,10),(201,103,6,13),(204,140,5,11),(208,185,5,11),(205,222,-8,12),(190,238,-14,7)])]:
    strip('Leather channel edging '+tag,rows,leather,lambda t:blend('hood','body',(t-.32)/.18),fold=2.3)
rosette('Upper sagging furnace strap',[(96,77,-3),(115,78,-11),(140,93,-19),(164,111,-22),(186,121,-17),(204,116,-5)],2.15,plate,'hood')
rosette('Rolled apron lip',[(120,209,-4),(130,225,-15),(141,237,-23),(161,246,-25),(183,245,-24),(200,234,-16)],3.4,plate,'body')
valve=surface('Hip draft valve',[(119,262,0),(113,262,-7),(108,262,-17)],[(9,10),(10,10),(9,8)],plate,root,(115,261,4.5,6),N=34)
hoop('Valve rim',valve,.96,1.05,copper,root)
for t in np.linspace(.20,.75,8):
    a,bp=np.array(legs['L'][1]),np.array(legs['L'][2]);c=a*(1-t)+bp*t
    tube('Articulated greave scale',[c+[0,-2.4,0],c+[0,1.5,0],c+[0,3,0]],[7.6,8.1,7.2],plate,'shin.L',12)
