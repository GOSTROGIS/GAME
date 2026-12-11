def pt(u,v,h):
    # The eight observed corner positions include the slight taper of the cabinet.
    low=(1-v)*((1-u)*np.array([207,204])+u*np.array([423,173]))+v*((1-u)*np.array([61,163])+u*np.array([281,140]))
    high=(1-v)*((1-u)*np.array([208,99])+u*np.array([421,80]))+v*((1-u)*np.array([61,79])+u*np.array([282,61]))
    xy=low*(1-h)+high*h
    return np.array([*xy,132*v+80*u-79-13*h])
def box(n,ext,m,k,patch=None):
    l,r,f,a,d,h=ext
    vs=[pt(u,v,z) for z in [d,h] for u,v in [(l,f),(r,f),(r,a),(l,a)]]
    return solid(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,k,patch)
bone('cabinet',pt(.5,.5,.40),pt(.5,.5,.76))
bone('drawer',pt(.5,.24,.44),pt(.5,-.22,.44),'cabinet')
wheelspots=[(.055,.05),(.93,.06),(.07,.90),(.94,.90)]
for i,(u,v) in enumerate(wheelspots):
    c=pt(u,v,-.27)
    bone('wheel.'+str(i),c,c+[8,-16,0],'cabinet')
for i in range(3):
    p=pt(.20+i*.23,.08,.60);bone('label.'+str(i),p,p+[5,-2,-6],'drawer')
for i,(u,v) in enumerate([(0,0),(1,0),(0,1),(1,1)]):
    p=pt(u,v,.02);bone('axis.'+str(i),p,p+([9,-2,7] if i%2 else [-8,-2,6]),'cabinet')
b.addbones(bones)
for name,e in [('Rear wall',(0,1,.93,1,.05,.92)),('Left wall',(0,.08,0,1,.05,.95)),('Right wall',(.93,1,0,1,.05,.95)),('Carcass floor',(0,1,0,1,0,.105))]:
    box(name,e,paint,'cabinet',(119,132,38,23) if name in ['Rear wall','Right wall'] else None)
lid=b.mat('Mortuary oak top',(.21,.15,.1),.04,.84)
node=lid.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(b.out/'lid-wood.jpg'));node.image.pack()
lid.node_tree.links.new(node.outputs[0],lid.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
shader=paint.node_tree.nodes.get('Principled BSDF')
shader.inputs['Metallic'].default_value=.05
shader.inputs['Specular IOR Level'].default_value=.18
for i in range(8):
    l=i/8+.001;r=(i+1)/8-.001
    ob=box('Capped oak top board',(l,r,0,1,.91,1),lid,'cabinet')
    layer=ob.data.uv_layers.new(name='Top plank grain')
    coords=[(l,0),(r,0),(r,1),(l,1)]*2
    for lp in ob.data.loops:layer.data[lp.index].uv=coords[lp.vertex_index]
for v in [.0,.95]:
    for z in [0,.84]:box('Iron bound edge',(0,1,v,v+.052,z,z+.13),paint,'cabinet',(283,103,54,4) if v else None)
for u in [0,.945]:
    for z in [0,.84]:box('Side rail',(u,u+.055,0,1,z,z+.13),paint,'cabinet',(118,170,36,4) if u else None)
for u,v in [(0,0),(.927,0),(0,.93),(.927,.93)]:
    box('Upright corner iron',(u,u+.073,v,v+.07,-.03,1.035),paint,'cabinet')
    for h in [.08,.90,1.045]:
        c=pt(u+.034,v+.033,h)
        ball('Blackened corner rivet',c,(4.4,3.4,4.1),iron,'cabinet')
for name,e in [('Drawer face',(.1,.906,-.013,.027,.174,.67)),('Sliding bottom',(.10,.91,.014,.86,.19,.24)),('Sliding side',(.10,.13,.02,.85,.21,.66)),('Far sliding side',(.87,.91,.02,.85,.21,.66)),('Drawer back',(.1,.91,.82,.85,.21,.67))]:
    box(name,e,paint if name=='Drawer face' else oak,'drawer')
for i in range(3):
    u=.18+i*.23;z=.72+(.015 if i==1 else 0)
    box('Fluttering folded inventory slip',(u,u+.14,.012,.29,z,z+.016),paint,'label.'+str(i),(281,79,37,2))
c=pt(.54,-.02,.43)
rod('Brass knob stem',[c,c+[1,0,-6]],[4.2,3.8],iron,'drawer')
ball('Cabinet knob',c+[1,0,-8],(6,6,5.3),paint,'drawer',(330,152,4,4))
for i,(u,v) in enumerate(wheelspots):
    key='wheel.'+str(i);c=pt(u,v,-.27)
    # The roller axle runs along the cabinet width. Three rings of phalanges surround it.
    axial=np.array([.83,-.1,.55]);fore=np.cross(axial,[0,1,0]);fore/=np.linalg.norm(fore)
    vert=np.cross(fore,axial);vert/=np.linalg.norm(vert)
    R=25 if i<2 else 22
    rod('Axle', [c-axial*18,c+axial*18],[5.1,5.1],iron,key)
    rod('Roller hub',[c-axial*12,c+axial*13],[R*.64,R*.69],iron,key,N=18)
    for j in range(5):
        offset=(j-2)*7.5
        def finger(angle):
            angle+=2.0
            return c+axial*offset+R*(fore*math.cos(angle)+vert*math.sin(angle))
        for q0,q1 in [(-.86,-.17),(-.17,.55),(.55,1.22),(1.22,1.80)]:
            # Each wheel wears five parallel, articulated-looking knuckle chains.
            p0=finger(q0);p1=finger(q1);r0=4.25+.24*math.cos(j)
            rod('Roller phalanx',[p0,p0*.70+p1*.30,p0*.24+p1*.76,p1],[r0,r0*.79,r0*.82,r0*.98],bonewhite,key,N=10)
            ball('Finger condyle',p1,(r0*1.08,r0,r0*.97),bonewhite,key)
    for axoff in [-14,14]:
        ball('Axle cap',c+axial*axoff,(4.9,4.7,4.9),iron,key)
for i,(u,v) in enumerate([(0,0),(1,0),(0,1),(1,1)]):
    p=pt(u,v,.015);axis=np.array([1 if u else -1,-.14,.25 if v else -.4])
    rod('Chalk axis inset',[p,p+axis*4.0],[1.35,.92],chalk,'axis.'+str(i))
# Axle carriers bolt the wheels to the case even when seen from beneath.
bonewhite.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.18,.132,.093,1)
grain=bonewhite.node_tree.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=68
rough=bonewhite.node_tree.nodes.new('ShaderNodeBump');rough.inputs['Strength'].default_value=.22;rough.inputs['Distance'].default_value=.011
bonewhite.node_tree.links.new(grain.outputs['Fac'],rough.inputs['Height'])
bonewhite.node_tree.links.new(rough.outputs['Normal'],bonewhite.node_tree.nodes.get('Principled BSDF').inputs['Normal'])
for u,v in wheelspots:
    c=pt(u,v,-.27)
    for sign in [-1,1]:
        p=pt(u,v,.015)+axial*sign*15
        q=c+axial*sign*16
        rod('Axle carrier',[p,p+[0,7,0],q],[3.9,3.5,3.1],iron,'cabinet',N=7)
