"""Encounter hardware and physical cues fitted to each Drowned Parish form."""
def basin_mesh(n,p,levels,material,joint,squash=1,tilt=0):
    p=np.array(p,float);N=64;verts=[];faces=[]
    for height,radius in levels:
        for k in range(N):
            t=k*math.tau/N
            verts.append(b.at(*(p+[radius*math.cos(t),height+radius*tilt*math.sin(t),radius*squash*math.sin(t)])))
    for j in range(len(levels)-1):
        for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    result=b.mesh(n,verts,faces,material,joint)
    if material==paint:UV(result)
    return result
def bell(n,p,size,joint):
    levels=[(0,.05),(.12,.20),(.53,.26),(.73,.30),(.93,.44),(1,.48),(1.03,.44),(.88,.35),(.4,.16)]
    basin_mesh(n,p,[(size*y,size*r) for y,r in levels],brass,joint)
    x,y,z=p;tube('Narrow clapper',[(x,y+size*.4,z),(x,y+size*.96,z),(x,y+size*1.08,z)],[.66,.66,1.2],pewter,joint)
def tether(n,p,q,mat,joint,r=.55):
    p=np.array(p,float);q=np.array(q,float)
    tube(n,[p,p*.5+q*.5+[0,1.6,.6],q],[r,r*.84,r],mat,joint,7)
def trace_prop(name,points,r,mat,key):tube(name,points,[r]*len(points),mat,key,8)
if special=='basin':
    # Recessed bowl, stone underside and a separate blue surface beneath the broad rim.
    base=(cx+8,53,-1)
    basin_mesh('Carved baptismal stone',base,[(20,23),(17,30),(12,36),(6,48),(1.7,54),(0,55),(-1.5,53.8),(-1.8,49),(2,47),(8,36),(13,24),(14,1)],paint,'font',.59,.205)
    basin_mesh('Water reflecting clear sky',base,[(1.7,1),(1.7,47.3)],water,'font',.59,.205)
    for j in [0,1.8,4.2]:
        arc=[(base[0]+(53-j*.36)*math.cos(a),base[1]+j+(53-j*.36)*.205*math.sin(a),base[2]+(53-j*.36)*.59*math.sin(a)) for a in np.arange(80)*math.tau/80]
        loop('Stone basin rim moulding',arc,.52,pewter,'font')
    for j in range(5):
        t=np.linspace(-.45,1.25,28)+j*.9;r=25+j*3
        pts=[(base[0]+r*math.cos(a),base[1]+1.45+r*.205*math.sin(a),base[2]+r*.59*math.sin(a)) for a in t]
        trace_prop('Reflected ripple',pts,.22,foam,'font')
    for side in [-1,1]:
        tube('Stone corbel resting on shoulder',[(cx+side*18,top+6,1),(cx+side*22,top-4,1),(cx+side*30,top-10,2),(cx+side*36,top-13,2)],[3.8,4.5,4.1,2.8],paint,'font')
elif special=='fish':
    # Seven schooling fish run the length of the open chest, including silver forked tails.
    membrane=b.mat('Water suspended in the lungs',(.063,.115,.125),.19,.29)
    bs=membrane.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Alpha'].default_value=.30;bs.inputs['Coat Weight'].default_value=.38
    for side in [-1,1]:
        oval('Water-filled lung',(cx+side*8,top+44,4),(6.5,27,5.7),membrane,'ribcage')
    for i in range(7):
        phase=i*2.4;x=cx+math.sin(phase)*11;y=top+18+i*8;z=-1+math.cos(phase)*8
        key='fish.'+str(i);sign=1 if i%2 else -1
        oval('Fish inside the drowned lungs',(x,y,z),(3.7,1.42,1),pewter,key)
        for sy in [-1,1]:
            tube('Forked silver tail',[(x-2.5*sign,y,z),(x-4.4*sign,y+sy*.8,z),(x-6*sign,y+sy*2,z)],[1,.72,.13],pewter,key,7)
        oval('Fish eye',(x+2.5*sign,y-.24,z-.84),(.37,.39,.25),shadow,key)
        oval('Breath bubble',(x+4*sign,y-3.1,z-1),(.57,.62,.57),foam,key)
elif special=='grave':
    # The original plate shows an open grave suspended in a mat of thin roots.
    corners=np.array([(126,182,2),(175,183,12),(193,244,2),(141,242,-7)],float)
    for j in range(4):
        a=corners[j];q=corners[(j+1)%4];pts=[a*(1-t)+q*t+[math.sin(t*math.pi)*1.2,-math.sin(t*math.pi)*1.2,0] for t in np.linspace(0,1,16)]
        tube('Unfilled grave border',pts,[2.1]*16,paint,'grave')
        for k in range(16):
            t=(k+.30)/16;p=a*(1-t)+q*t
            dx=(-1 if j==3 else 1) if j in (1,3) else math.sin(k*1.7)*.7
            dy=(-1 if j==0 else 1) if j in (0,2) else math.sin(k*1.3)*.8
            end=p+[dx*(4+k%4),dy*(3+k%3),2*math.sin(k)]
            tube('Frayed edge reed',[p,p*.5+end*.5+[0,-1,-1],end],[.67,.42,.08],moss,'grave',6)
    for i in range(3):tether('Sexton wrist tether',(90,145,-10),(126+i*8,182,2+i),moss,'grave')
elif special=='wake':
    for side in [-1,1]:
        for i in range(4):
            pts=[]
            for t in np.linspace(0,1,38):
                spread=side*t*(88+i*2)
                pts.append((100+spread,292-t*(139+i*6)+1.15*math.sin(t*28+i),-16+t*26+i*2))
            tube('V of disturbed blackwater',pts,[.33+(.52 if i==1 else .20)*math.sin(k/37*math.pi) for k in range(38)],water if i!=1 else foam,'wake',7)
    # Two trapped bladders give the robe volume in rear and side views.
    for i,(x,y,z) in enumerate([(78,136,10),(106,152,16)]):
        oval('Air caught inside robes',(x,y,z),(6,15,8),paint,'hem.'+str(i+1))
elif special=='reeds':
    for i,r in enumerate([6,15,25]):
        circle('Ripples from the childhood knock',(34,68,-14-i*1.3),(r,r*.96),water if i==2 else pewter,'knock',.39)
    for j in range(3):
        pts=[]
        for t in np.linspace(0,1,48):
            pts.append((150+(16+j*5)*math.sin(t*math.tau*.81)+t*(6-j*10),128+96*t+3*j*t, -12+16*math.sin(t*math.tau+j*.45)))
        tube('Grasping reed',pts,[1.28*(1-k/48)+.23 for k in range(48)],moss,'reed.'+str(j))
elif special=='congregation':
    for i,p in enumerate([(24,143,-14),(110,147,-15),(83,96,-2)]):
        tether('Memory handbell cord',p,(p[0],p[1]+5,p[2]),moss,'bell.'+str(i))
        bell('Communal chapel bell',(p[0],p[1]+5,p[2]),12 if i<2 else 21,'bell.'+str(i))
    for y in [84,106,128]:
        for s in [-1,1]:
            tube('Locked arm of the congregation',[(cx+s*shoulder,y,4),(cx+s*(shoulder-2),y+6,-4),(cx+s*10,y+5,-9),(cx+s*5,y+1,-8)],[2.2,2.5,2.1,.8],paint,'ribcage')
elif special=='flames':
    cold=b.mat('Blue vigil fire',(.102,.283,.52),.15,.36)
    cold_bs=cold.node_tree.nodes.get('Principled BSDF');cold_bs.inputs['Emission Color'].default_value=(.095,.31,.62,1);cold_bs.inputs['Emission Strength'].default_value=1.9
    for name,_,_,tip in ropes:
        tip=np.array(tip);side,index=map(int,name.split('.')[1:]);factor=[.8,1.05,1.30,.97,.75][index]
        tube('Cold vigil flame',[tip,tip+[0,-1,0],tip+[.5,-4*factor,0],tip+[-.45,-8.5*factor,0]], [.5,1.4,.79,.09],cold,name)
        tube('Blue wick',[tip,tip+[0,-2.3,0],tip+[.15,-4*factor,0]],[.52,.50,.12],water,name)
elif special=='chapel':
    # Raised pointed roof has a real open space between the paired buttresses.
    for z in [-6,12]:
        pts=[(54,93,z+3),(62,62,z),(76,57,z),(91,44,z),(102,28,z),(109,49,z),(124,59,z),(133,73,z),(135,100,z+3)]
        tube('Vault rib',pts,[4.2,4.8,3.6,3.8,2.3,3.2,4.2,4.6,3.5],paint,'roof')
    for side,points in enumerate([[(54,93),(62,62),(76,57),(91,44),(102,28)],[(102,28),(109,49),(124,59),(133,73),(135,100)]]):
        vs=[];faces=[]
        for x,y in points:
            for z in [-7,-3,4,9,13]:vs.append(b.at(x,y+math.cos(z*.5)*1.3,z))
        for j in range(len(points)-1):
            for i in range(4):
                a=j*5+i;faces.append((a,a+1,a+6,a+5))
        o=b.mesh('Weathered chapel roof plane',vs,faces,paint,'roof');UV(o)
    for i,path in enumerate(f['legs']):
        a=np.array(path[-2]);q=np.array(path[-1]);key=f'leg.{i}.2'
        tube('Splayed stone buttress',[a,a+(q-a)*.45,q+[0,-9,0],q,q+[0,3,0]],[5.8,7.4,9.8,12,11.8],paint,key,8)
    loop('Open processional bay outline',[(67,246,8),(94,234,20),(126,242,11),(93,252,-2)],.65,water,'floor')
# Masked joints, price-bell openings and the cue mechanisms have their own geometry.
def verify_prop():
    scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    gaps=0;solid=0
    for x in np.linspace(cx-shoulder*.60,cx+shoulder*.60,11):
        for y in np.linspace(top+8,bot-9,35):
            hit,*_=scene.ray_cast(dg,b.at(x,y,-65),Vector((0,1,0)),distance=62*b.unit)
            if hit:solid+=1
            else:gaps+=1
    assert gaps>30 and solid>15,(slug,gaps,solid)
    result={'form':slug,'clear rays into chest':gaps,'solid chest samples':solid}
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    result['articulated legs']=sum(n.name.startswith('leg.') and n.name.endswith('.0') for n in rig.data.bones)
    assert result['articulated legs']==len(f['legs'])
    if special=='basin':
        hit,loc,normal,face,ob,_=scene.ray_cast(dg,b.at(cx+30,-2,-2),Vector((0,0,-1)))
        assert hit and ob.data.materials[ob.data.polygons[face].material_index].name.startswith('Blackwater'),(hit,ob)
        result['first material under rim']='reflected sky on water'
    if special=='flames':
        assert sum(n.name.startswith('finger.') for n in rig.data.bones)==10
    return result
