"""Tailor the Keeper of royal prohibitions from his portrait, with a separate case and caged staff."""
root='hips';joint(root,(156,217,4),(157,191,3))
joint('back',(157,193,4),(159,98,4),root);joint('neck',(158,101,4),(155,75,1),'back')
joint('head',(155,79,2),(156,34,0),'neck')
arms=[[(116,106,3),(108,150,4),(98,181,1),(91,234,-5),(91,252,-10)],[(201,107,8),(211,145,11),(215,165,7),(230,188,-10),(236,197,-18)]]
legs=[[(149,215,-1),(146,287,0),(148,350,-2),(146,416,-9),(138,448,-23)],[(168,215,8),(172,278,10),(172,343,9),(172,410,6),(181,435,-2)]]
def chain(prefix,names,path,parent):
    result=[]
    for name,p,q in zip(names,path,path[1:]):
        key=prefix+'.'+name;joint(key,p,q,parent);parent=key;result.append(key)
    return result
armkeys=[chain(side,['shoulder','upper','forearm','glove'],p,'back') for side,p in zip(['L','R'],arms)]
legkeys=[chain(side,['thigh','knee','shin','foot'],p,root) for side,p in zip(['L','R'],legs)]
for side,x in [('L',127),('R',188),('rear',157)]:joint('coat.'+side,(x,199,6),(x,382,7),root)
joint('staff',(237,194,-17),(245,82,-16),'R.glove')
joint('case',(88,255,-11),(83,329,-10),'L.glove');joint('lid',(74,277,-11),(92,275,-12),'case')
for i,x in enumerate([133,142,180,191]):
    joint(f'tube.{i}',(x,168,-15),(x+[-9,-6,6,8][i],210,-19),root)
b.addbones(bones)
gunmetal=b.mat('Blackened writ iron',(.044,.038,.033),.62,.43)
brass=b.mat('Worn dark brass edging',(.134,.095,.053),.64,.41)
calf=b.mat('Black calfskin',(.019,.016,.015),.08,.63)
oxblood=b.mat('Burgundy edge binding',(.053,.018,.021),.05,.84)
paper=b.mat('Folded parchment',(.24,.18,.117),.03,.89)
hair=b.mat('Silver hair shadow',(.083,.074,.067),.1,.72)
def make(n,nr,na,point,control,m=leather,cyclic=True):
    vs=[];uv=[];ws=[];fs=[]
    for i,t in enumerate(np.linspace(0,1,nr)):
        for j,a in enumerate(np.linspace(0,math.tau,na,endpoint=not cyclic)):
            p,x,y=point(t,a);vs.append(p);uv.append((x/320,1-y/480));key=control(t,a) if callable(control) else control;ws.append({key:1} if isinstance(key,str) else key)
            if i and (j<na-1 or cyclic):
                k=(i-1)*na+j;l=(i-1)*na+(j+1)%na;fs.append((k,l,l+na,k+na))
    return put(n,vs,[face[::-1] for face in fs],m,ws,uv)
def interpolate(rows,t):
    tt=np.linspace(0,1,len(rows));return np.array([np.interp(t,tt,col) for col in np.array(rows).T])
def roundcloth(n,rows,key,patch,split=False):
    def point(t,a):
        x,y,z,rx,rz=interpolate(rows,t)
        gap=.045+.31*t**1.4 if split else 0
        ang=-math.pi/2+gap+a*(1-gap/math.pi)
        fl=1+(.016 if not split else .068*t)*math.cos(12*ang+.9*t)
        p=np.array([x+fl*rx*math.cos(ang),y,z+fl*rz*math.sin(ang)])
        if split: p[1]+=t**8*(4.4*math.sin(13*ang)+2.6*math.sin(29*ang+1.3)+1.6*math.cos(41*ang))
        u,v=p[:2]
        if math.sin(ang)>.25:
            cx,cy,wx,hy=patch;u=cx+wx*math.cos(ang);v=cy+hy*(t-.5)*2
        return p,u,v
    make(n,24,40 if split else 32,point,key,cyclic=not split)
    if split:
        for a in (0,math.tau):
            ps=[point(t,a)[0] for t in np.linspace(0,1,41)];side='coat.R' if a==0 else 'coat.L'
            tube('Bound inner piping',ps,[.52]*len(ps),oxblood,side,7)
    return point
def layered(k,t):
    f=t*len(k)-.5;i=math.floor(f)
    if i<0:return k[0]
    if i>=len(k)-1:return k[-1]
    return blend(k[i],k[i+1],f-i)
roundcloth('Fitted high-collared doublet',[(158,88,3,14,10),(156,103,4,42,21),(156,131,5,43,23),(155,159,4,35,20),(155,176,5,32,17),(157,218,5,29,17)],lambda t,a:blend('back',root,(t-.65)/.23),(124,139,4,13))
roundcloth('Standing collar',[(156,78,2,17,11),(157,87,2,20,12),(157,103,2,22,13)],'neck',(142,91,3,5),False)
roundcloth('Sash between coat and chest',[(155,164,3,31,18),(156,172,3,34,20),(156,183,4,33,19)],root,(153,172,8,3))
def coatbind(t,a):
    if t<.05:return root
    return 'coat.R' if a<1.24 else 'coat.L' if a>4.9 else 'coat.rear'
coat=roundcloth('Open skirts of the formal coat',[(155,179,6,33,20),(155,208,6,40,24),(156,256,7,47,27),(157,305,8,52,30),(157,358,8,57,34),(157,399,8,64,37)],coatbind,(116,304,7,47),True)
for i,path in enumerate(arms):
    k=armkeys[i];rows=[(*p,rx,rz) for p,(rx,rz) in zip(path,[(10,11),(10,11),(9,10),(7.5,7),(5.5,6)])]
    roundcloth('Tailored sleeve',rows,lambda t,a:layered(k,t),(108 if i==0 else 211,165,3,10))
    x,y,z=path[0]
    roundcloth('Stitched sleeve cap',[(x,y-7,z,7,8),(x,y-1,z,11,11),(x+(1 if i else -1)*3,y+18,z,13,13),(x+(1 if i else -1)*5,y+35,z,13.5,12)],k[0],(115 if not i else 199,121,4,10))
    p=np.array(path[-1]);ell('Shaped dark leather palm',p,(7,8,5),leather,k[-1],(91 if not i else 236,248 if not i else 196,4,4))
    for j in range(4):
        if i:
            q=p+[4, -6+j*2.6,-2];pts=[q+[2.5,0,3],q+[4,1,-1.5],q+[2,.5,-4],q+[-4,.7,-4.2]]
        else:
            q=p+[-4+j*2.5,1,-1];pts=[q,q+[0,5,-1],q+[.7,8,1],q+[1.3,7,3]]
        tube('Gloved finger',pts,[1.5,1.45,1.2,.82],calf,k[-1],8)
for i,path in enumerate(legs):
    k=legkeys[i]
    rows=[(*p,rx,rz) for p,(rx,rz) in zip(path[:4],[(14,13),(12,12),(10,10),(7,8)])]
    roundcloth('Dark trousers under slit coat',rows,lambda t,a:layered(k[:3],t),(147 if not i else 170,337,5,17))
    x,y,z=path[3];q=np.array(path[4])
    roundcloth('Wrinkled boot shaft',[(x,351,z,10,11),(x,372,z,9,9),(x,391,z,8,9),(x,417,z-1,7.6,8)],k[2],(147,386,5,25))
    ell('Boot vamp',.47*np.array(path[3])+.53*q+[0,3,0],(9,13,11),leather,k[3],(144 if not i else 170,427,5,8))
    ell('Turned boot toe',q+[-1,0,-1],(10,5,11),leather,k[3],(137 if not i else 177,444 if not i else 432,6,3))
def gauss(x,y,cx,cy,rx,ry):return math.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
# Calibrated cheekbones, eye sockets, short swept hair, nose, lip and beard follow the actual face.
headrows=[(157,31.1,1,1,2),(156,33.7,2,8,9),(156,40,2,14,13),(157,49,1,17,16),(157,58,0,18,17),(157.8,66,1,17,15.5),(159,74,0,14.6,12.5),(161,79.3,-1,10.5,9.3),(162,82.3,-2,4.6,5)]
def head(t,a):
    cx,y,cz,rx,rz=interpolate(headrows,t);x=cx+rx*math.cos(a);front=max(0,-math.sin(a));z=cz+rz*math.sin(a)
    z+=front*(2.5*gauss(x,y,157,54,4,2.1)+2*gauss(x,y,171,54,2.5,2.0)-6.2*gauss(x,y,167,59,2.8,7)-5.8*gauss(x,y,167.3,63,3.2,2)-2.5*gauss(x,y,158,61,5,4)-3.4*gauss(x,y,164,70,6,2)-3.0*gauss(x,y,164,77,7,3))
    if math.sin(a)>.08:return (x,y,z),143+2.7*math.cos(a),42+4*math.sin(a)
    return (x,y,z),x,y
make('Teth Varo sculpted portrait',48,76,head,'head')
roundcloth('Delegate neck',[(155,75,3,9,8),(156,85,4,9,8),(158,94,5,10,9)],'neck',(146,77,2,3))
ell('Ear and lobe',(141.3,62.3,-1.8),(3.3,5.8,2.9),leather,'head',(141,62,1.8,3))
# Three prohibition plaques and their rivets lie on the chest, with four separate scroll cases hung at the waist.
for i in range(3):
    y=113+i*17;panel('Prohibition plaque',[(146,y),(171,y),(175,y+3),(173,y+13),(147,y+13),(143,y+10)],-19.7,-16.5,plate,'back')
    for x in [146,171]:ell('Recessed plaque rivet',(x,y+2,-20.1),(.7,.7,.45),brass,'back')
for i,x in enumerate([133,142,180,191]):
    k=f'tube.{i}';p=np.array([x,168,-17]);q=p+[[-9,-6,6,8][i],44+(i%2)*5,-4]
    tube('Stoppered prohibition cylinder',[p,q],[3.9,4],gunmetal,k,20)
    for t in [.035,.14,.79,.96]:
        mid=p*(1-t)+q*t;u=(q-p)/np.linalg.norm(q-p)
        tube('Embossed collar on document tube',[mid-1.1*u,mid+1.1*u],[4.31,4.31],brass,k,18)
def shaft(y):return np.array([244-(y-81)*.057,y,-18+.022*(y-81)])
for i,(y,Y,r,R) in enumerate([(81,84,9,9),(126,129,9,8),(129,142,6,4),(142,387,3.3,2.0),(387,426,2.1,2.6),(426,444,2.7,5.0),(444,447,6.1,6.2)]):
    tube('Iron staff ferrule', [shaft(y),shaft(Y)],[r,R],gunmetal,'staff',28)
for y in [83,100,125,131,140,148,384,424,441]:
    r=9 if y<=125 else 5 if y<=148 or y>=441 else 3
    tube('Worn staff ring',[shaft(y-1),shaft(y+1)],[r,r],brass,'staff',24)
for i in range(8):
    a=i*math.tau/8;off=np.array([7.5*math.cos(a),0,7.5*math.sin(a)])
    tube('Open cage on the writ staff',[shaft(83)+off,shaft(126)+off],[.91,1.03],gunmetal,'staff',10)
# A narrow hinged carrying case includes actual recessed parchment and a separately moving lid.
contour=[(69,268),(91,264),(96,267),(94,337),(69,343),(66,339)]
panel('Lacquered folio case',contour,-13,0,calf,'case')
panel('Interior stack of sealed orders',[(70,269),(91,267),(92,335),(69,340)],-14.5,-13,paper,'case')
panel('Folio hinged cover',contour,-16.2,-14.8,leather,'lid')
for x in [69,91]:
    tube('Brass folio corner spine',[(x,268,-16.7),(x-1,339,-16.7)],[.79,.79],brass,'lid',9)
for y in [273,307,336]:
    tube('Folio corner strap',[(68,y,-16.5),(92,y-3,-16.5)],[.64,.64],brass,'lid',8)
tube('Folio carry handle',[(77,267,-7),(78,260,-7),(82,256,-7),(88,255,-7),(91,257,-7),(90,265,-7)],[1.6,1.5,1.7,1.65,1.5,1.5],calf,'case',9)

# Build the boot from joined ankle, instep, heel and sole, including the surface between the earlier shin and vamp.
for i,path in enumerate(legs):
    x,y,z=path[3];tx,ty,tz=path[4];key=legkeys[i][3]
    c=(x+tx)*.5;roundcloth('Boot ankle and instep',[(x,410,z,7.6,8),(x,418,z,8.1,9.4),(c,ty-12,(z+tz)*.5,9,11),(tx,ty-5,tz,10,12),(tx,ty,tz-1,10.3,12.1)],key,(144 if not i else 171,418,4,13))
    ell('Dark boot heel',(x,ty-1,z+4),(6.7,4.2,6.8),calf,key)
    for j in range(4):
        yy=417+j*4;u=min(1,(yy-411)/(ty-411));cc=np.array([x*(1-u)+tx*u,yy,z*(1-u)+tz*u-8.3])
        tube('Worn instep fastening',[cc+[-4,1,0],cc+[0,0,-.6],cc+[4,-1,0]],[.48,.55,.48],calf,key,6)
# Well-defined bevels preserve face normals on the small metal plaques and book corners.
for ob in list(bpy.context.scene.objects):
    if ob.type=='MESH' and ob.name.startswith(('Prohibition plaque','Folio hinged cover','Lacquered folio case','Interior stack')):
        for poly in ob.data.polygons:poly.use_smooth=False
        bevel=ob.modifiers.new('Hammered bevel','BEVEL');bevel.width=.0013;bevel.segments=2
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=bevel.name)
rng=np.random.default_rng(1789)
# Frayed burgundy and charcoal folds taper below the coat. Keep individual tails on the same panels as their seams.
for j in range(94):
    a=rng.uniform(0,math.tau);key=coatbind(1,a);t=rng.uniform(.956,.995)
    q=coat(t,a)[0];length=rng.uniform(2,12)*(.45+.55*abs(math.sin(2*a+.3)))
    col=oxblood if j%5==0 else calf
    tube('Threadbare edge of the writ coat',[q,q+[.35,length*.46,.25],q+[rng.uniform(-1.5,1.5),length,1]],[rng.uniform(.5,1.5),.71,.10],col,key,6)
for a in [.32,1.7,3.07,4.37,5.86]:
    pts=[coat(t,a)[0] for t in np.linspace(.06,.98,40)]
    tube('Felled coat seam',pts,[.45]*len(pts),calf,coatbind(.5,a),6)
# Hairline rises over the forehead, drops behind both ears and reaches the collar at the nape.
def scalp(t,a):
    front=max(0,-math.sin(a));rear=max(0,math.sin(a));cx=156.3
    boundary=56-15*front**1.5+17*rear
    y=31+(boundary-31)*t
    rows=np.array(headrows);rx=np.interp(y,rows[:,1],rows[:,3]);rz=np.interp(y,rows[:,1],rows[:,4])
    x=np.interp(y,rows[:,1],rows[:,0])+(rx+.65)*math.cos(a);z=np.interp(y,rows[:,1],rows[:,2])+(rz+.67)*math.sin(a)
    return np.array([x,y-.19,z])
# Color is sampled only in the silver-temple region, independent of camera direction.
def scalpUV(t,a):
    q=scalp(t,a)
    return q,142.9+1.8*math.sin(3*a+.9*t),42+4.0*math.sin(2.9*t+.32*a)
make('Swept-back gray hair',27,58,scalpUV,'head')
gray=b.mat('Ash-gray hair highlights',(.130,.119,.108),.0,.81)
deep=b.mat('Deep hair parting',(.047,.042,.037),0,.92)
for j in range(160):
    a=j*math.tau/160+rng.normal(0,.012);start=rng.uniform(.06,.35);stop=rng.uniform(.84,.998)
    pts=[]
    for t in np.linspace(start,stop,13):
        aa=a+.44*(1-t)+.095*math.sin(4*t+a)
        q=scalp(t,aa);q+=np.array([math.cos(aa),0,math.sin(aa)])*.22
        pts.append(q)
    col=deep if j%4!=0 else gray
    tube('Combed gray strands',pts,[.055]+[rng.uniform(.10,.18)]*11+[.045],col,'head',5)
face=next(o for o in bpy.context.scene.objects if o.name.startswith('Teth Varo sculpted'))
skin=leather.copy();skin.name='Weathered portrait skin';face.data.materials[0]=skin
nodes=skin.node_tree.nodes;links=skin.node_tree.links;shader=nodes.get('Principled BSDF')
shader.inputs['Metallic'].default_value=0;shader.inputs['Specular IOR Level'].default_value=.23
mul=nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(.85,.77,.72,1)
links.new(next(n for n in nodes if n.type=='TEX_IMAGE').outputs[0],mul.inputs[1]);links.new(mul.outputs[0],shader.inputs['Base Color'])# Portrait film covers the front. The back uses actual repeating cloth and fitted yoke seams.
weave=b.mat('Worn charcoal twill on coat back',(.08,.055,.052),0,.9)
tex=weave.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(b.out/'coat-weave.jpg'));tex.image.pack()
weave.node_tree.links.new(tex.outputs[0],weave.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for ob in list(bpy.context.scene.objects):
    if ob.type!='MESH' or not ob.name.startswith(('Open skirts','Fitted high','Tailored sleeve','Stitched sleeve cap')):continue
    xyz=b.coords(ob);xy=b.xy(xyz);ob.data.materials.append(weave);uv=ob.data.uv_layers.active
    for face in ob.data.polygons:
        if face.normal.y<.26:continue
        face.material_index=len(ob.data.materials)-1
        for idx in face.loop_indices:
            j=ob.data.loops[idx].vertex_index;x,y=xy[j]
            uv.data[idx].uv=(x/43+.07*math.sin(y*.024),y/70+.03*math.sin(x*.09))
yoke=[(119,107,12),(128,113,21),(141,119,26),(157,122,29),(174,117,26),(188,111,20),(198,107,14)]
for dy in [0,.9]:
    tube('Double stitched back yoke',[(x,y+dy,z) for x,y,z in yoke],[.39]*len(yoke),calf,'back',6)
for side in [-1,1]:
    ps=[coat(t,math.pi+side*(.03+.045*t))[0] for t in np.linspace(.12,.99,40)]
    tube('Back pleat in the tailored skirt',ps,[.73]*len(ps),calf,'coat.rear',7)
