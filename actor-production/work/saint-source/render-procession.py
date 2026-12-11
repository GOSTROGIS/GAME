"""Portable Blender: blender -b -P render-procession.py -- OUTPUT [actor ID or form ...]."""
import bpy, json, math, sys, random, hashlib
from math import sin, cos, pi, exp
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(exist_ok=True,parents=True)
roster=json.loads((Path(__file__).resolve().parents[2]/'packages/content/src/saint-procession.json').read_text())
palette={'ivory':(.48,.38,.25),'skin':(.31,.215,.15),'linen':(.14,.105,.079),'iron':(.048,.055,.053),'brass':(.38,.205,.069),'umber':(.083,.041,.034),'verdigris':(.115,.21,.18),'wax':(.69,.51,.30),'eye':(.007,.009,.008),'amber':(.78,.35,.095)}
metal={'iron':.60,'brass':.79,'verdigris':.50}
def material(key):
    if key in bpy.data.materials:return bpy.data.materials[key]
    m=bpy.data.materials.new(key);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value=metal.get(key,.045)
    bs.inputs['Roughness'].default_value=.36 if key in ('eye','brass','amber') else .63
    # Tileable, reproducible albedo includes worn substrate, mineral cracks and fine grain.
    # Store the bitmap in the model so the game and the studio see the same marks.
    import numpy as np
    from mathutils import noise
    size=256
    yy,xx=np.mgrid[0:size,0:size]/size
    rng=np.random.default_rng(340+list(palette).index(key))
    def clouds(cells):
        grid=rng.uniform(-1,1,(cells,cells))
        gx=xx*cells;gy=yy*cells;ix=gx.astype(int);iy=gy.astype(int)
        u=gx-ix;v=gy-iy;u=u*u*(3-2*u);v=v*v*(3-2*v)
        return ((1-u)*(1-v)*grid[iy,ix]+u*(1-v)*grid[iy,(ix+1)%cells]+(1-u)*v*grid[(iy+1)%cells,ix]+u*v*grid[(iy+1)%cells,(ix+1)%cells])
    wide=clouds(5);grain=clouds(28);fine=clouds(64)
    seam=np.exp(-abs(clouds(6)+.29*grain)*49)
    streak=np.sin(2*pi*(yy*24+.37*wide+.24*grain))
    brightness=np.clip(.82+.39*wide+.23*grain+.15*fine-.53*seam+.07*streak,.18,1.48)
    base=np.array(palette[key])
    pixels=np.ones((size,size,4),dtype=np.float32)
    pigment=base[None,None,:]*brightness[:,:,None]
    if key in ('brass','iron','verdigris'):
        patina=np.clip((wide+.39*grain-.14)*1.1,0,.70)[:,:,None]
        pigment=pigment*(1-patina)+np.array([.058,.12,.093])*patina
    if key=='linen':
        weave=(.09*np.cos(2*pi*xx*54)+.085*np.cos(2*pi*yy*61))
        pigment*=1+weave[:,:,None]
    # Blender-generated PNG uses scene linear pixels; packing embeds it for glTF.
    pixels[:,:,:3]=np.clip(pigment,0,1)
    im=bpy.data.images.new(key+' worn surface',width=size,height=size);im.pixels.foreach_set(pixels.ravel());im.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.018
    m.node_tree.links.new(tex.outputs['Color'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
def mesh(name,vs,fs,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material(mat))
    colors=me.color_attributes.new(name='Patina',type='FLOAT_COLOR',domain='POINT')
    rgb=palette[mat]
    for v,c in zip(me.vertices,colors.data):
        x,y,z=v.co
        amp=.15+.10*(mat in ('ivory','brass','linen','skin'))
        n=1+amp*(sin(21*x+sin(y*16))*cos(18*z+y)+.54*sin(42*z+39*y+31*x)+.50*sin(z*4-y*7))
        c.color=(*[min(1.,.87+.23*(n-1))]*3,1)
    uv=me.uv_layers.new(name='Patina projection')
    for p in me.polygons:
        p.use_smooth=True
        wall=max(range(3),key=lambda j:abs(p.normal[j]))
        a,b=((1,2),(0,2),(0,1))[wall]
        for ix in p.loop_indices:
            pos=me.vertices[me.loops[ix].vertex_index].co
            uv.data[ix].uv=(pos[a]*1.15,pos[b]*1.15)
    if current_joint:
        obj.parent=current_joint
        if 'attachment' not in current_joint:
            current_joint['attachment']=list(Vector(vs[0]))
    return obj
def joint(name):
    global current_joint
    current_joint=bpy.data.objects.get(name)
    if current_joint is None:
        current_joint=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(current_joint)
def tube(name,points,radii,mat,n=9):
    pts=list(map(Vector,points)); vs=[]; fs=[]
    last=None
    for i,(p,r) in enumerate(zip(pts,radii)):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        a=last if last is not None else (Vector((1,0,0)) if abs(t.x)<.88 else Vector((0,1,0)))
        a=(a-t*a.dot(t)).normalized(); b=t.cross(a);last=a
        rx,ry=(r,r) if isinstance(r,(int,float)) else r
        for j in range(n):vs.append(p+rx*cos(j*2*pi/n)*a+ry*sin(j*2*pi/n)*b)
        if i:
            for j in range(n):
                k=(j+1)%n;fs.append(((i-1)*n+j,(i-1)*n+k,i*n+k,i*n+j))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh(name,vs,fs,mat)
def line(name,pts,r,mat='brass'):
    return tube(name,pts,[r]*len(pts),mat,6)
def oval(name,p,sc,mat):
    x,y,z=p;a,b,c=sc
    return tube(name,[(x,y,z+c*sin(t*pi/12-pi/2)) for t in range(13)],[(max(.002,a*sin(t*pi/12)),max(.002,b*sin(t*pi/12))) for t in range(13)],mat,18)
def ring(name,p,rx,rz,mat='brass',rad=.019,plane='xz'):
    x,y,z=p
    pts=[(x+rx*cos(k*pi/20),y+(rz*sin(k*pi/20) if plane=='xy' else 0),z+(0 if plane=='xy' else rz*sin(k*pi/20))) for k in range(41)]
    return line(name,pts,rad,mat)
def membrane(name,root,edge,mat,fold=.05):
    p=Vector(root);vs=[];fs=[]
    for k in range(7):
        t=.003+.997*k/6
        for j,e in enumerate(edge):
            q=p.lerp(Vector(e),t);q.z+=fold*sin(t*pi)*(.4+sin(j*2.2));vs.append(q)
            if k and j:
                h=len(edge);i=len(vs)-1;fs.append((i-h-1,i-h,i,i-1))
    return mesh(name,vs,fs,mat)
def blade(name,a,b,width,mat):
    a,b=Vector(a),Vector(b);d=b-a
    return tube(name,[a,a+d*.22,a+d*.52,a+d*.83,b],[.009,(width*.65,width*.30),(width,width*.28),(width*.53,width*.17),.002],mat)
def claw(name,a,b,rad=.045):
    a,b=Vector(a),Vector(b)
    tube(name,[a,a.lerp(b,.54)+Vector((0,0,.023)),b],[rad,rad*.67,.002],'ivory')
def beast(i,r):
    f=r['form'];joint('Torso')
    quad={'courser':(.93,.36,1.06),'stag':(.80,.30,1.11),'hound':(.82,.25,.77),'hare':(.44,.28,.44),'ram':(.66,.37,.79),'fox':(.63,.23,.66),'bison':(.94,.54,1.02),'tortoise':(.65,.49,.35)}
    if f=='tortoise':
        # A reptile's horizontal plastron sits below the shell and leaves the scutes visible.
        oval('Plastron',(0,.03,.255),(.455,.63,.134),'linen')
        oval('Carapace',(0,.065,.38),(.49,.67,.27),'verdigris')
        def top(x,y):
            return .38+.27*max(.001,1-(x/.49)**2-((y-.065)/.67)**2)**.5
        for k in range(30):
            a=k*pi/15
            x=.472*cos(a);y=.065+.645*sin(a)
            bead=(x,y,top(x,y))
            cap=(x*1.02,.065+(y-.065)*1.02,.331)
            blade('Marginal scute',bead,cap,.071,'brass' if k%3==0 else 'ivory')
        for k in range(5):
            y=-.33+.17*k
            outline=[(-.135,y-.055),(-.11,y+.08),(0,y+.135),(.11,y+.08),(.135,y-.055),(0,y-.106)]
            pts=[(x,yy,top(x,yy)+.014) for x,yy in outline]
            line('Vertebral scute boundary',pts+[pts[0]],.012,'brass')
        for sx in (-1,1):
            for k in range(3):
                y=-.20+.21*k;x=.237*sx
                rim=[(x+.078*cos(j*pi/12),y+.085*sin(j*pi/12),top(x,y)+.026) for j in range(25)]
                oval('Cast offertory cup',(x,y,top(x,y)+.004),(.088,.092,.033),'brass')
                line('Dished lip',rim,.011,'ivory')
            for k in (-1,1):
                joint('Fore limb '+str(sx) if k==-1 else 'Hind limb '+str(sx))
                hip=(sx*.31,k*.32+.04,.29);elbow=(sx*.47,k*.37+.07,.185);foot=(sx*.52,k*.45+.03,.066)
                tube('Reptile limb',[hip,elbow,foot],[.109,.088,.054],'skin')
                for j in (-1,0,1):
                    claw('Horny toe',(foot[0]+.025*j,foot[1],.066),(foot[0]+.043*j+sx*.038,foot[1]-.076,.029),.022)
        joint('Skull and ears')
        tube('Low extended neck',[(0,-.37,.30),(0,-.60,.30),(0,-.73,.331)],[.112,.090,.088],'skin')
        tube('Beaked reptile skull',[(0,-.64,.344),(0,-.77,.368),(0,-.89,.347),(0,-.964,.315)],[(.070,.058),(.125,.085),(.112,.071),(.054,.041)],'ivory')
        for sx in (-1,1):oval('Lidded eye',(sx*.103,-.843,.392),(.022,.035,.020),'eye')
        joint('Tail');tube('Short tortoise tail',[(0,.52,.27),(.02,.70,.24),(.045,.81,.19)],[.085,.045,.004],'skin')
        return
    if f in quad:
        L,W,H=quad[f]
        pts=[(0,L*.99,H-.03),(0,L*.77,H+.02),(0,L*.36,H+.05),(0,L*.02,H+.06),(0,-L*.43,H+.11),(0,-L*.73,H+.13),(0,-L*.9,H+.12)]
        tube('Tucked abdomen and deep brisket',pts,[(.035,.07),(W*.88,W*.83),(W*.91,W*.90),(W*.73,W*.78),(W,W*1.24),(W*.81,W*1.05),(.14,.13)],'umber' if f in ('hound','bison','fox') else 'linen',18)
        for sign in (-1,1):
            for rear in (False,True):
                yy=L*(.60 if rear else -.44)
                tube('Haunch' if rear else 'Scapula',[(sign*W*.42, yy+.12, H+W*.79),(sign*W*.68,yy,H+.06),(sign*W*.74,yy-.04,H-.16)],[(W*.34,W*.41),(W*.38,W*.51),(.056,.07)],'umber' if f in ('hound','bison','fox') else 'linen',14)
        if f in ('courser','bison','ram','fox'):
            for j in range(13):
                t=j/12; yy=-L*(.48+.49*t)
                base=(.018*sin(13*t),yy,H+.22+(.42*t if f=='courser' else .13))
                blade('Layered mane locks',base,(base[0]+.035*sin(j*2),yy+.18,H+.12+(.41*t if f=='courser' else .07)),.050,'iron')
        neck={'stag':.54,'courser':.48,'bison':.04,'hare':.22,'tortoise':.03}.get(f,.19)
        y=-L*1.04;z=H+.23+neck
        tube('Arched neck',[(0,-L*.54,H+.13),(0,-L*.77,H+.26),(0,y,z)],[(W*.73,W*.8),(.15,.20),(.115,.14)],'skin')
        joint('Skull and ears'); long={'courser':.39,'stag':.32,'hound':.34,'tortoise':.12}.get(f,.22)
        tube('Brow, cheeks and tapered muzzle',[(0,y+.12,z+.05),(0,y,z+.06),(0,y-.13,z+.02),(0,y-long,z-.07)],[(.08,.09),(.162,.168),(.142,.107),(.078,.061)],'ivory',14)
        oval('Dark nose',(0,y-long-.008,z-.06),(.074,.045,.046),'iron')
        for s in (-1,1):
            oval('Deep set eye',(s*.137,y-.092,z+.078),(.022,.039,.026),'eye')
            if f!='tortoise':
                hh=.47 if f=='hare' else -.19 if f=='hound' else .26 if f=='fox' else .18
                blade('Notched ear',(s*.10,y+.03,z+.12),(s*.23,y+.11,z+.12+hh),.071,'skin')
            if f in ('stag','ram','bison'):
                if f=='ram':
                    ps=[(s*(.10+.25*sin(k*pi/21)),y+.10-.20*sin(k*pi/9),z+.08+.24*cos(k*pi/10)) for k in range(18)]
                elif f=='bison':ps=[(s*.12,y,z+.09),(s*.29,y+.03,z+.14),(s*.46,y+.015,z+.24),(s*.48,y-.05,z+.39)]
                else:
                    ps=[(s*.10,y+.03,z+.12),(s*.25,y+.16,z+.37),(s*.33,y+.21,z+.62),(s*.52,y+.28,z+.84)]
                    for k in (1,2):
                        a=ps[k];tube('Forked antler tine',[a,(a[0]+s*.17,a[1]-.10,a[2]+.17),(a[0]+s*.15,a[1]-.19,a[2]+.29)],[.044,.026,.002],'brass')
                        blade('Tied wrist tag',a,(a[0]+s*.045,a[1]-.02,a[2]-.18),.038,'wax')
                tube('Horn growth rings',ps,[.095*(1-k/(len(ps)-1))+.002 for k in range(len(ps))],'ivory' if f=='bison' else 'brass')
        for s in (-1,1):
            for rear in (False,True):
                joint(('Hind' if rear else 'Fore')+' limb '+str(s)); y0=L*(.57 if rear else -.49);x=s*W*.66
                forward=(.075*s if rear else -.055*s)
                p=[(x,y0,H+.02),(x*1.22,y0+(-.17 if rear else .10)*L,H*.66),(x*1.32,y0+(.20 if rear else .025)*L+forward,H*.38),(x*1.32,y0+forward-.03,H*.11)]
                tube('Stifle, hock and pastern' if rear else 'Shoulder, elbow and cannon',p,[W*(.58 if rear else .46),W*.32,.071 if f!='tortoise' else .093,.036 if f!='bison' else .065],'skin',12)
                foot=(p[-1][0],p[-1][1]-.063,.052)
                oval('Hoof or paw',foot,(.067,.139 if f=='hare' else .096,.058),'iron')
                for digit in (-1,1):claw('Split distal toe',(foot[0]+digit*.022,foot[1]-.03,.06),(foot[0]+digit*.035,foot[1]-.122,.028),.026)
        joint('Spine ornaments')
        if f in ('bison','tortoise'):
            wh=.54 if f=='bison' else .48
            oval('Shrine hump' if f=='bison' else 'Domed carapace',(0,-.12,H+.13),(wh,L*.84,.50 if f=='bison' else .33),'ivory')
            for k in range(7):
                a=(k-3)*.145
                for s in (-1,1):
                    top=(s*.075,a-.12,H+(.61 if f=='bison' else .44)-abs(a)*.30)
                    line('Shell chasing',[top,(s*.25,a-.07,top[2]-.055),(s*.43,a,top[2]-.21)],.016)
                    if f=='bison':blade('Petition ribbon',(s*.32,a-.08,top[2]-.09),(s*.46,a+.01,top[2]-.36),.034,'linen')
                    if f=='tortoise' and k in (2,4):ring('Offering vessel',(s*.20,a,H+.405),.09,.09,'brass',.023,'xy')
        else:
            for k in range(6):
                a=-L*.48+k*L*.16
                for s in (-1,1):
                    line('Raised chased rib',[(s*.025,a,H+W*.95),(s*W*.65,a+.03,H+W*.71),(s*W*.89,a+.11,H+.02)],.018,'brass' if k%3==0 else 'skin')
        if f=='hound':
            for k in range(7):
                a=k*2*pi/7; x=.15*cos(a);yy=-L*.84+.15*sin(a)
                tube('Votive wax stub',[(x,yy,H+.25),(x,yy,H+.39+.04*sin(k))],[.027,.024],'wax')
        joint('Tail')
        for k in range(3 if f=='fox' else 1):
            if f in ('stag','hare','tortoise'):end=(.025,L+.14,H+.18)
            else:end=((k-1)*.35 if f=='fox' else .12,L+(.62 if f=='fox' else .39),H+(.41 if f=='fox' else -.39))
            tube('Brush and wick' if f=='fox' else 'Tail',[(0,L*.72,H+.09),(end[0]*.38,L+.09,H+.11),end],[.085,.145 if f=='fox' else .074,.012],'umber' if f=='fox' else 'linen')
            if f=='fox':blade('Flame at wick',end,(end[0]+.036,end[1],end[2]+.14),.031,'amber')
        return
    winged=f in ('bat','moth','ray','heron','crane')
    if winged:
        avian=f in ('crane','heron')
        H=1.06 if avian else .64
        W=.23 if avian else .15 if f!='ray' else .37
        tube('Sternal keel',[(0,.65,H+.10),(0,.40,H+.065),(0,0,H),(0,-.40,H+.02),(0,-.52,H+.08)],[(.02,.035),(W*.7,W*.65),(W,W*.98),(W*.81,W*.75),(.10,.085)],'linen' if f!='ray' else 'skin',18)
        if avian:
            joint('Neck and beak');p=[(0,-.26,H+.05),(0,-.48,H+.25),(0,-.38,H+.53),(0,-.47,H+.75),(0,-.63,H+.80)]
            tube('Folded cervical S curve',p,[.14,.115,.079,.074,.10],'ivory')
            oval('Bird skull',p[-1],(.113,.17,.103),'ivory')
            tube('Gold probing beak',[(0,-.70,H+.80),(0,-.82,H+.77),(0,-1.24,H+.72)],[.082,.061,.002],'brass')
            for s in (-1,1):
                oval('Black eye',(s*.093,-.69,H+.83),(.025,.032,.027),'eye')
                joint('Leg '+str(s)); ps=[(s*.12,.04,H-.08),(s*.14,.12,H*.62),(s*.16,.04+s*.09,.09)]
                tube('Long tarsus',ps,[.063,.036,.023],'umber')
                for k in (-1,0,1):claw('Splayed digit',ps[-1],(s*.16+k*.13,-.21+s*.09,.023),.026)
                joint('Wing '+str(s))
                for j in range(12):
                    t=j/11
                    blade('Overlapping flight feather',(s*.12,-.27+t*.24,H+.12),(s*(.29+.28*t),.39+.46*t,H-.23+.20*t),.09,'ivory' if j%3 else 'linen')
                if f=='heron':blade('Occipital plume',(s*.043,-.54,H+.86),(s*.088,-.14,H+.96),.026,'brass')
            if f=='crane':
                for k in range(7):blade('Quill tail',((k-3)*.026,.35,H+.09),((k-3)*.11,1.03+.15*cos(k),H+.22),.059,'brass')
        else:
            joint('Head');oval('Head',(0,-.43,H+.07),(.15,.155,.115),'skin')
            for s in (-1,1):
                joint('Head');oval('Eye',(s*.098,-.529,H+.12),(.042,.05,.045),'eye')
                joint('Wing '+str(s));root=(s*.075,-.11,H+.03)
                if f=='bat':
                    wrist=(s*.76,-.62,H+.25)
                    tips=[(s*1.72,-.15,H+.15),(s*1.48,.29,H+.16),(s*1.05,.58,H+.10),(s*.56,.68,H+.05),(s*.15,.48,H+.03)]
                    edge=[root,wrist,tips[0]]
                    for tip,next_tip in zip(tips,tips[1:]):
                        notch=Vector(tip).lerp(Vector(next_tip),.52)
                        notch.y-=.115;notch.z+=.027
                        edge.extend([notch,next_tip])
                    edge.append(root)
                    membrane('Scalloped chiropteran membrane',wrist,edge,'skin',.057)
                    line('Humerus and radius',[root,(s*.39,-.25,H+.13),wrist],.035,'ivory')
                    for tip in tips:
                        middle=Vector(wrist).lerp(Vector(tip),.48)+Vector((0,0,.043))
                        tube('Finger spar',[wrist,middle,tip],[.026,.018,.005],'umber')
                    for tip in tips[1:]:
                        near=Vector(wrist).lerp(Vector(tip),.42)+Vector((0,0,.047))
                        line('Patagial striae',[near,Vector(near).lerp(Vector(tip),.5)+Vector((s*.029,0,.010)),tip],.007,'brass')
                    joint('Head');blade('Serrated ear',(s*.081,-.44,H+.10),(s*.21,-.43,H+.43),.079,'linen')
                elif f=='moth':
                    for hind in (False,True):
                        edge=([(s*.15,.04,H+.02),(s*.91,.02,H+.22),(s*1.14,.45,H+.19),(s*.89,.72,H+.04),(s*.55,.78,H-.02),(s*.17,.43,H-.06)] if hind else [(s*.13,-.22,H+.04),(s*.76,-.55,H+.31),(s*1.44,-.52,H+.49),(s*1.37,-.17,H+.40),(s*1.22,.06,H+.28),(s*.96,.27,H+.17),(s*.39,.26,H+.04)])
                        if s==1 and not hind:edge[3:4]=[(s*1.34,-.28,H+.37),(s*1.17,-.24,H+.30),(s*1.27,-.12,H+.32)]
                        membrane('Woven linen wing',root,edge,'ivory' if not hind else 'linen',.035)
                        for e in edge[1:-1]:line('Radial wing vein',[root,Vector(root).lerp(Vector(e),.45)+Vector((0,0,.035)),e],.011,'brass')
                        for n in range(2,8):
                            t=n*.105;line('Textile weft',[Vector(root).lerp(Vector(e),t)+Vector((0,0,.014)) for e in edge],.004,'skin')
                    tip=(s*.38,-.68,H+.39)
                    joint('Head');line('Antenna',[(s*.075,-.45,H+.13),tip],.012)
                    for n in range(8):
                        origin=Vector((s*.075,-.45,H+.13)).lerp(Vector(tip),n/9);line('Comb filament',[origin,origin+Vector((s*.068,.018,.035))],.007)
                else:
                    edge=[(s*.02,-.65,H+.09),(s*.55,-.40,H+.08),(s*1.25,-.06,H+.16),(s*1.51,.12,H+.24),(s*1.20,.14,H+.11),(s*.67,.34,H-.01),(s*.16,.64,H+.01)]
                    membrane('Pectoral disc',root,edge,'verdigris',.095)
                    for e in edge[1:-1]:line('Cartilage rays',[root,Vector(root).lerp(Vector(e),.55)+Vector((0,0,.076)),e],.015,'skin')
            if f=='ray':
                joint('Whip tail joint');tube('Whip tail',[(0,.36,H),(0,.80,H+.055),(.12,1.43,H+.15),(.32,1.86,H+.30)],[.095,.07,.024,.002],'umber')
            if f=='bat':
                joint('Censer');ring('Censer mouth',(0,-.06,H-.12),.16,.12,'brass',.023,'xy')
                for k in range(10):
                    a=k*pi/5;line('Smoke cage rib',[(.16*cos(a),-.06+.12*sin(a),H-.12),(.14*cos(a),-.06+.12*sin(a),H-.29),(0,-.06,H-.37)],.018)
            if f in ('moth','bat'):
                for s in (-1,1):
                    for j in range(3 if f=='moth' else 1):
                        joint('Clinging foot '+str(s)+' '+str(j));aa=(s*.10,-.16+j*.15,H-.03);bb=(s*.22,aa[1]+.10,H-.16)
                        tube('Clinging foot',[aa,bb,(s*.28,bb[1]-.10,H-.24)],[.025,.018,.005],'iron')
        return
    if f in ('adder','lamprey','centipede'):
        ps=[(.34*sin(k*.31),-.95+k*.127,.31+.055*cos(k*.33)) for k in range(23)]
        radii=[.105+.075*sin(pi*k/22)-.095*(k/22)**3 for k in range(23)]
        tube('Sinuous joined body',ps,radii,'verdigris' if f=='centipede' else 'umber',16)
        for k,(x,y,z) in enumerate(ps[:-1]):
            joint('Torso');rad=radii[k]
            if f=='centipede' or k%2==0:
                tube('Overlapping dorsal scute',[(x,y-.08,z+.015),(x,y,z+.04),(x,y+.075,z+.015)],[(rad*.83,rad*.84),(rad*1.02,rad),(rad*.87,rad*.84)],'brass' if k%4==0 else 'ivory')
            if f=='centipede':
                for s in (-1,1):
                    joint('Thimble leg '+str(k)+' '+str(s))
                    foot=(x+s*(rad+.17),y+.12,.085)
                    tube('Segmented leg',[(x+s*rad*.71,y,z),(x+s*(rad+.08),y-.027,.19),foot],[.032,.025,.012],'umber')
                    oval('Thimble',foot,(.027,.040,.032),'brass')
        joint('Skull');x,y,z=ps[0]
        if f=='lamprey':
            ring('Sucker rim',(x,y-.09,z),.137,.135,'skin',.04)
            oval('Oral funnel',(x,y-.086,z),(.13,.027,.124),'eye')
            for j in range(21):
                a=2*pi*j/21;claw('Conical denticle',(x+.123*cos(a),y-.122,z+.117*sin(a)),(x+.068*cos(a),y-.13,z+.068*sin(a)),.018)
        elif f=='adder':
            tube('Viper skull',[(x,y+.11,z),(x,y-.05,z+.022),(x,y-.27,z-.002)],[(.112,.067),(.18,.095),(.085,.052)],'ivory')
            ring('Chalice lip',(x,y+.18,z+.13),.15,.15,'brass',.034,'xy')
            for s in (-1,1):
                oval('Eye',(x+s*.146,y-.09,z+.06),(.025,.032,.025),'eye')
        else:
            for s in (-1,1):claw('Maxilliped',(x+s*.08,y,z),(x+s*.14,y-.20,z+.04),.065)
        return
    if f=='nautilus':
        oval('Shell chambers',(0,.17,.62),(.31,.54,.55),'ivory')
        for s in (-1,1):
            joint('Torso');pts=[]
            for k in range(100):
                t=k/99;r0=.015+.48*t**1.85;a=t*4.25*pi
                dy=r0*cos(a);dz=r0*sin(a)
                shell_x=.31*max(.001,1-(dy/.54)**2-(dz/.55)**2)**.5
                pts.append((s*(shell_x+.013),.17+dy,.62+dz))
            line('Exposed spiral suture',pts,.023)
            for j in range(5):
                joint('Tentacle '+str(s)+' '+str(j));base=(s*.07,-.28,.43);end=(s*(.18+.19*sin(j)),-.78-.13*cos(j),.26+.08*j)
                tube('Tentacle', [base,(s*(.12+.055*j),-.54,.31),end,(end[0]+s*.05,end[1]+.005,end[2]+.075)],[.073,.047,.022,.004],'skin')
        joint('Torso');oval('Luminous chamber',(0,-.33,.60),(.14,.075,.09),'amber');return
    z=.40
    w={'beetle':.36,'spider':.28,'scorpion':.24}[f]
    oval('Abdomen',(0,.16,z),(w,.50,.27),'umber')
    oval('Cephalothorax',(0,-.29,z+.01),(w*.81,.27,.19),'iron')
    for s in (-1,1):
        if f=='beetle':
            joint('Wingcase '+str(s));oval('Pearl elytron',(s*.165,.13,z+.122),(.174,.45,.182),'ivory')
            for j in range(4):
                x=s*(.06+.06*j)
                line('Engraved wingcase flute',[(x,-.20,z+.21),(x,.12,z+.30-.012*j),(x,.42,z+.20)],.009)
        for j in range(3 if f=='beetle' else 4):
            joint('Walking leg '+str(s)+' '+str(j));yy=-.33+j*.172
            hip=(s*w*.67,yy,z);knee=(s*(w+.20+.08*sin(j)),yy+(.05*j-.18),z+.19 if f=='spider' else z+.045)
            foot=(s*(w+.41+.12*sin(j)),yy+(j-1.5)*.23,.037)
            tube('Coxa, femur and tarsus',[hip,knee,Vector(knee).lerp(Vector(foot),.72),foot],[.070,.050,.025,.008],'ivory' if j%2==0 else 'skin')
        joint('Pedipalp '+str(s))
        if f=='scorpion':
            pp=(s*.38,-.68,z+.13)
            tube('Claw arm',[(s*.13,-.36,z), (s*.34,-.45,z+.05),pp],[.064,.085,.12],'skin')
            for j in (-1,1):claw('Pincer finger',(pp[0]+j*.057,pp[1],pp[2]),(pp[0]+j*.065,pp[1]-.26,pp[2]+.05),.072)
        else:claw('Mandible',(s*.11,-.45,z+.03),(s*.15,-.68,z+.05),.071)
    if f=='spider':
        for k in range(8):
            a=k*2*pi/8;oval('Bead eye',(.16*cos(a),-.51,z+.06+.063*sin(a)),(.028,.021,.027),'amber')
        for j in range(5):
            y=-.10+j*.11;line('Cradle lacing',[(-w*.65,y,z+.18),(0,y+.065,z+.27),(w*.67,y,z+.18)],.014)
    if f=='scorpion':
        joint('Metasoma');ps=[(0,.44,z),(0,.67,z+.05),(0,.83,z+.24),(0,.88,z+.51),(0,.75,z+.73),(0,.50,z+.79),(0,.34,z+.69)]
        tube('Raised segmented metasoma',ps,[.145,.14,.13,.119,.10,.085,.067],'brass')
        for s in (-1,1):claw('Suture needle',(s*.025,.35,z+.69),(s*.083,.18,z+.54),.051)
def cloth(name,levels,lobes,mat,phase,slit=0):
    vs=[];fs=[];n=72
    for j,(z,xr,yr) in enumerate(levels):
        for k in range(n):
            a=2*pi*k/n
            fold=(.043+.038*(1-j/len(levels)))*cos(lobes*a+phase+.24*j)
            hem=(.037*cos(a*lobes+phase)+slit*max(0,-sin(a))**14) if j==0 else 0
            vs.append((xr*(1+fold)*cos(a),yr*(1+fold)*sin(a),z+hem))
            if j:
                u=(k+1)%n;fs.append(((j-1)*n+k,(j-1)*n+u,j*n+u,j*n+k))
    return mesh(name,vs,fs,mat)
def saint(i,r):
    e=r['emblem']
    # Height, shoulder, hem, sleeve, crown and clasp are tailored to the named office.
    shapes={'candles':(2.22,.31,.46,.20,'mitre'),'oar':(2.25,.42,.42,.08,'hood'),'quill':(2.10,.29,.39,.14,'comb'),'veil':(2.19,.32,.50,.25,'veil'),'bell':(2.10,.40,.53,.19,'cage'),'ladle':(1.96,.42,.55,.30,'hood'),'spindle':(2.25,.28,.41,.13,'spires'),'vane':(2.17,.36,.43,.11,'comb'),'lens':(2.05,.31,.40,.17,'cage'),'crook':(2.30,.37,.49,.25,'hood'),'keys':(2.09,.30,.48,.17,'veil'),'shears':(2.15,.33,.42,.13,'mitre'),'scales':(2.03,.37,.55,.28,'spires'),'dial':(2.25,.33,.48,.19,'cage'),'wheel':(2.08,.39,.44,.12,'comb'),'thorn':(2.22,.29,.46,.21,'spires'),'fan':(2.12,.31,.56,.27,'veil')}
    h,w,hem,sleeve,crown=shapes[e]; tor=h-.59
    joint('Vestments');cloth('Gored and weighted habit',[(.065,hem,.30),(.24,hem*.91,.29),(.64,hem*.77,.25),(1.12,.22,.17),(tor-.12,w*.77,.195),(tor+.11,w,.20),(tor+.22,.12,.13)],10+i%7,'linen' if i%3 else 'umber',i,.19 if e in ('oar','shears','quill','wheel') else .03)
    cloth('Unequal shoulder mantle',[(tor-.28-.055*(i%4),w*1.28,.264),(tor-.12,w*1.23,.25),(tor+.12,w*1.09,.22),(tor+.24,.123,.132)],8+i%4,'verdigris' if i in (1,7,8,12) else 'skin',i*.52,.105)
    # Two raised, woven stole panels lie on the actual front of the habit.
    for side in (-1,1):
        verts=[];faces=[];edges=[[],[]]
        for j in range(21):
            t=j/20;z0=.14+(tor-.03)*t
            width=.096-.031*t;center=.115+.052*(1-t)+.020*cos(2*pi*t+i)
            yr=.310-.105*sin(pi*.77*t)+.053*max(0,(t-.79)/.21)
            for q in range(6):
                u=q/5;x=side*(center+(u-.5)*width)
                y=-yr-.023*cos((u-.5)*pi)-.011*sin(3*pi*t+i)
                verts.append((x,y,z0+.02*cos(u*pi)))
                if q in (0,5):edges[int(q==5)].append(verts[-1])
                if j and q:
                    ix=len(verts)-1;faces.append((ix-7,ix-6,ix,ix-1))
        mesh('Brocaded stole',verts,faces,'skin' if i%2 else 'verdigris')
        for edge in edges:line('Stole galloon',edge,.008)
        for j in range(1,20,2):
            a=Vector(verts[j*6+1]);b=Vector(verts[j*6+4]);c=(a+b)/2
            line('Hammered votive lozenge',[a,c+Vector((0,-.009,.041)),b,c+Vector((0,-.009,-.037)),a],.006)
        for j in range(7):
            u=j/6; x=side*(.103+u*.109)
            blade('Frayed stole fringe',(x,-.311,.155),(x+.012*sin(j),-.316,.065-.012*cos(j)),.009,'brass')
    for k in range(11):
        a=(k-5)*.166
        start=(w*.88*sin(a),-.185*cos(a),tor+.12+.035*cos(a))
        end=(w*1.03*sin(a),-.28*cos(a),tor-.13-.09*cos(a))
        blade('Gorget lames',start,end,.050,'brass' if k%3==0 else 'ivory')
    for s in (-1,1):
        for k in range(3):
            joint('Vestments');x=s*(.047+.036*k)
            line('Knotted orphrey braid',[(x*2.1,-.26,.14),(x*1.55,-.24,.66),(x,-.174,1.12),(x*1.15,-.27,tor-.25),(x,-.221,tor+.10)],.010,'brass' if k!=1 else 'ivory')
        joint('Sleeve '+str(s))
        grip=(.43,-.41,tor-.18) if s==1 else (-w*1.13,-.25,tor-.39+.05*(i%4))
        a=(s*w*.78,-.01,tor+.095);bb=(s*w*1.23,-.07,tor-.22)
        tube('Hanging gathered sleeve',[a,bb,((bb[0]+grip[0])/2,-.17,tor-.35),grip],[.155,.148,(sleeve,.15),.046],'linen' if i%3 else 'umber',16)
        for k in range(5):
            t=k/4; strand=(s*.01,0,0)
            end=(bb[0]+s*.067*sin(pi*t),bb[1]-.15+.035*t,bb[2]-.19-.16*sin(pi*t))
            blade('Sleeve split and tassel',(bb[0]+s*.10*t,bb[1]-.08,bb[2]+.04),end,.038,'linen' if k%2 else 'skin')
        for k in range(4):
            offset=(k-1.5)*.021
            line('Finger',[(grip[0]+offset,grip[1],grip[2]),(grip[0]+offset,grip[1]-.057,grip[2]-.003),(grip[0]+offset*.8,grip[1]-.080,grip[2]-.044)],.015,'ivory')
        joint('Shoulder reliquary '+str(s))
        for k in range(5+i%4):
            t=k/(5+i%4); rise=.16+.45*t if i%3==0 else -.30+.33*t
            a=(s*w*.56,.11,tor+.065);b=(s*(w+.17+.39*t),.17+.22*t,tor+rise+.08*sin(i))
            blade('Layered chased shoulder blade',a,b,.080,'ivory' if k%3 else 'brass')
    joint('Head');z=h-.19
    tube('Neck',[(0,0,tor+.15),(0,-.022,z-.08)],[.106,.081],'skin')
    tube('Jaw, cheekbones and forehead',[(0,-.075,z-.15),(0,-.055,z-.10),(0,-.041,z+.018),(0,-.014,z+.124),(0,0,z+.18)],[(.06,.063),(.10,.096),(.129,.126),(.127,.117),(.078,.081)],'ivory',20)
    for s in (-1,1):
        oval('Inset eye',(s*.060,-.15,z+.048),(.041,.014,.019),'eye')
        blade('Brow arch',(s*.014,-.157,z+.077),(s*.111,-.107,z+.081),.025,'skin')
        line('Gold fracture',[(s*.102,-.105,z+.084),(s*.114,-.096,z-.015),(s*.080,-.116,z-.075)],.007)
    tube('Nasal bridge',[(0,-.135,z+.074),(0,-.168,z+.004),(0,-.184,z-.027)],[.024,.023,.032],'skin')
    line('Mouth',[(-.046,-.137,z-.085),(0,-.154,z-.092),(.045,-.14,z-.083)],.009,'umber')
    if crown in ('hood','veil'):
        cloth('Cowl drape',[(z-.26,.213,.148),(z-.10,.186,.139),(z+.12,.165,.120),(z+.21,.075,.070)],13,'linen',i,.24)
        # The open cowl surrounds the face in front.
        for s in (-1,1):blade('Cheek lappet',(s*.125,-.033,z+.14),(s*.181,-.110,z-.32),.056,'linen')
    else:
        for s in (-1,1):
            for k in range(5):
                t=k/4;a=(s*(.042+.018*k),.020,z+.13-.019*k)
                b=(s*(.060+.043*k),.03+.07*t,z+.21+(.30*(1-t) if crown in ('mitre','spires') else .18*t))
                if crown=='cage':
                    line('Pierced crown rib',[a,(s*(.16+.048*t),.02,z+.23),(s*.015,.044,z+.39+.031*t)],.016)
                else: blade('Chased headdress tine',a,b,.042 if crown=='mitre' else .024,'brass' if k%2 else 'ivory')
    joint('Implement');x=.43;y=-.455;zz=tor+.26
    line('Held crozier shaft',[(x+.025,y,.14),(x,y,tor-.22),(x,y,zz+.07)],.023,'iron')
    def pts(positions):return [(x+a,y+b,zz+c) for a,b,c in positions]
    if e in ('wheel','dial','lens','scales','keys','bell','spindle','crook'):
        if e in ('wheel','dial','lens'):
            ring('Instrument rim',(x,y,zz+.18),.24,.24)
            if e=='lens':oval('Polished lens',(x,y,zz+.18),(.224,.030,.223),'verdigris')
            else:
                for k in range(12 if e=='dial' else 8):
                    a=k*2*pi/(12 if e=='dial' else 8)
                    line('Calibrated spoke',pts([(0,0,.18),(.23*cos(a),0,.18+.23*sin(a))]),.012)
        elif e=='scales':
            line('Balance beam',pts([(-.28,0,.20),(0,0,.08),(.28,0,.20)]),.019)
            for s in (-1,1):
                for j in (-1,1):line('Hanging chain',pts([(s*.28,0,.20),(s*.28+j*.09,0,-.025)]),.008)
                oval('Scale pan',(x+s*.28,y,zz-.034),(.105,.078,.026),'brass')
        elif e=='keys':
            line('Keeper bar',pts([(-.17,0,.06),(.18,0,.06)]),.023)
            for k in range(4):
                dx=(k-1.5)*.10;ring('Key bow',(x+dx,y,zz+.005),.042,.057)
                line('Key wards',pts([(dx,0,-.047),(dx,0,-.18-.05*(k%2)),(dx+.039,0,-.18-.05*(k%2))]),.015)
        elif e=='bell':
            tube('Bell waist and flared lip',pts([(0,0,-.06),(0,0,-.025),(0,0,.14),(0,0,.20)]),[.16,.13,.065,.029],'brass',26)
            line('Bell headstock',pts([(0,0,.04),(.17,0,.04),(.17,0,.22),(0,0,.22)]),.015)
        elif e=='crook':
            line('Crook return',pts([(0,0,.04),(0,0,.23),(.055,0,.34),(.16,0,.36),(.23,0,.26),(.19,0,.17)]),.026)
        else:
            tube('Spindle bobbin',pts([(0,0,-.06),(0,0,.01),(0,0,.13),(0,0,.27)]),[.02,.102,.094,.006],'ivory')
            for j in range(7):ring('Wound thread',(x,y,zz+.025+.013*j),.095,.089,'linen',.009,'xy')
    elif e in ('quill','oar','ladle'):
        if e=='ladle':oval('Bronze ladle bowl',(x,y,zz+.14),(.145,.055,.15),'brass')
        else:
            blade('Pen or paddle',pts([(0,0,0)])[0],pts([(.12,0,.45)])[0],.125 if e=='oar' else .087,'ivory' if e=='quill' else 'linen')
            line('Central shaft',pts([(0,-.015,0),(.12,-.015,.45)]),.010)
    else:
        for j in range({'candles':5,'shears':2,'thorn':9,'veil':11,'fan':13,'vane':4}[e]):
            n={'candles':5,'shears':2,'thorn':9,'veil':11,'fan':13,'vane':4}[e];u=j/(n-1)-.5
            a,b=pts([(0,0,.02),(u*.64,.027*sin(j),.26+.14*cos(u*pi))])
            if e=='candles':
                line('Candle branch',[a,(b[0],y,zz+.075)],.016)
                tube('Tallow candle',[(b[0],y,zz+.075),b],[.032,.029],'wax')
                blade('Wick flame',b,(b[0]+.008,y,b[2]+.065),.018,'amber')
            elif e=='veil':blade('Hanging veil strip',a,(b[0],b[1],b[2]-.48),.040,'ivory')
            else:blade('Office carving',a,b,.081 if e=='shears' else .042,'brass' if j%2 else 'ivory')
def light(name,color,power,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);return obj
def build(i,record,is_saint):
    global current_joint
    bpy.ops.wm.read_factory_settings(use_empty=True);current_joint=None
    (saint if is_saint else beast)(i,record)
    # Preserve each named articulation as a real transform node with its pivot at its attachment.
    joints=[o for o in bpy.context.scene.objects if o.type=='EMPTY']
    for control in joints:
        children=list(control.children)
        if not children:
            bpy.data.objects.remove(control,do_unlink=True);continue
        # Bone roots use the first constructed cross-section, before alphabetical sorting.
        pivot=Vector(control['attachment']);del control['attachment']
        control.location=pivot
        for child in children:child.location=-pivot
    if is_saint:
        holder=bpy.data.objects['Sleeve 1'];staff=bpy.data.objects['Implement']
        original=staff.location.copy();staff.parent=holder;staff.location=original-holder.location
    bpy.context.view_layer.update()
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    points=[o.matrix_world@v.co for o in objects for v in o.data.vertices]
    path=out/(record['id']+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_vertex_color='ACTIVE')
    if '--geometry-only' in args:return
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_x=sc.render.resolution_y=512;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Vigil chamber');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.09,.115,.135,1);bg.inputs['Strength'].default_value=.19
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
    spread=max(max(p[k] for p in points)-min(p[k] for p in points) for k in range(3))
    fixtures=[(light('Window', (1,.85,.68),spread**2*119,spread*.72),(-.82,.90,1.20)),(light('Cold edge',(.54,.75,1),spread**2*82,spread*.66),(.86,.50,-.48)),(light('Amber fill',(1,.68,.44),spread**2*23,spread*.88),(.54,-.04,1.05))]
    for view,direction in [('portrait',(.15,-1,.11) if is_saint else (.40,-.98,.83 if record.get("form") in ("ray","moth","bat") else .41)),('study',(-.67 if is_saint else .82,-.84,.79 if record.get('form') in ('ray','moth','bat') else .28)),('side',(1,.10,.16)),('rear',(-.25,1,.25)),('combat',(.91,-.73,.39) if is_saint else (-.73,-.77,.57))]:
        face=Vector(direction).normalized();rot=(-face).to_track_quat('-Z','Y')
        right=rot@Vector((1,0,0));up=rot@Vector((0,1,0))
        bounds=[(min(p.dot(axis) for p in points),max(p.dot(axis) for p in points)) for axis in (right,up,face)]
        mid=sum((axis*((a+b)/2) for axis,(a,b) in zip((right,up,face),bounds)),Vector())
        cam.location=mid+face*spread*3;cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(b-a for a,b in bounds[:2])*1.11
        for lamp,(a,b,c) in fixtures:
            lamp.location=mid+spread*(a*right+b*up+c*face);lamp.rotation_euler=(mid-lamp.location).to_track_quat('-Z','Y').to_euler()
        sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=93
        sc.render.filepath=str(out/(record['id']+'-'+view+'.webp'));bpy.ops.render.render(write_still=True)
    print('Completed',record['id'],hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
for group in ('beasts','saints'):
    for i,record in enumerate(roster[group]):
        if not set(args[1:])-{'--geometry-only'} or record['id'] in args[1:] or record.get('form',record.get('emblem')) in args[1:]:
            build(i,record,group=='saints')
