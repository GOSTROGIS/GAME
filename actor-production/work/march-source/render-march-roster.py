"""Portable Blender: blender -b -P render-march-roster.py -- OUTPUT [actor IDs | --people | --enemies] [--resume]."""
import bpy, json, math, sys, random, hashlib
from math import sin, cos, pi, exp, sqrt
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(exist_ok=True,parents=True)
roster=json.loads((Path(__file__).resolve().parents[2]/'packages/content/src/march-roster.json').read_text())
palette={'ivory':(.48,.38,.25),'skin':(.31,.215,.15),'linen':(.14,.105,.079),'iron':(.048,.055,.053),'brass':(.38,.205,.069),'umber':(.083,.041,.034),'verdigris':(.115,.21,.18),'wax':(.69,.51,.30),'eye':(.007,.009,.008),'amber':(.78,.35,.095)}
palette.update({'wool':(.16,.16,.145),'leather':(.135,.073,.040),'oak':(.245,.141,.071),'flesh':(.36,.218,.147),'hair':(.055,.034,.027),'coat':(.15,.20,.18),'cloth':(.21,.23,.23),'horn':(.295,.231,.148),'hide':(.23,.16,.11),'pale':(.46,.41,.31),'fang':(.64,.56,.40),'rust':(.26,.091,.039),'belly':(.37,.28,.18),'slate':(.09,.10,.115),'feather':(.12,.14,.135),'glass':(.12,.38,.32)})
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
    size=128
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
def attach(name,head,tail,parent='Root'):
    global current_joint
    current_joint=name
    if name not in bones:
        bones[name]=(Vector(head),Vector(tail),None if name=='Root' else parent)
def mesh(name,vs,fs,mat):
    # Skin each primitive to its local anatomical pivot; concatenate before export.
    if mat not in buckets:buckets[mat]=[[],[],{}]
    vertices,faces,weights=buckets[mat];start=len(vertices)
    vertices.extend(tuple(v) for v in vs)
    faces.extend(tuple(start+i for i in face) for face in fs)
    weights.setdefault(current_joint,[]).extend(range(start,len(vertices)))
def make_armature(record):
    arm=bpy.data.armatures.new(record['name']+' skeleton')
    rig=bpy.data.objects.new(record['name'],arm);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(head,tail,parent) in bones.items():
        bone=arm.edit_bones.new(key);bone.head=head;bone.tail=tail
        if parent:bone.parent=arm.edit_bones[parent]
        if (bone.head-bone.tail).length<.001:bone.tail=bone.head+Vector((0,0,.10))
    bpy.ops.object.mode_set(mode='OBJECT')
    for surface,(vertices,faces,weights) in buckets.items():
        me=bpy.data.meshes.new(surface+' geometry');me.from_pydata(vertices,[],faces);me.update()
        obj=bpy.data.objects.new(record['name']+' '+surface,me);bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material(surface));obj.parent=rig
        uv=me.uv_layers.new(name='Grain')
        for p in me.polygons:
            p.use_smooth=True
            wall=max(range(3),key=lambda j:abs(p.normal[j]))
            a,b=((1,2),(0,2),(0,1))[wall]
            for ix in p.loop_indices:
                v=me.vertices[me.loops[ix].vertex_index].co
                uv.data[ix].uv=(v[a]*1.08+.37*v[wall],v[b]*1.08+.19*v[wall])
        for joint,indices in weights.items():obj.vertex_groups.new(name=joint).add(indices,1.,'REPLACE')
        mod=obj.modifiers.new('Actor rig','ARMATURE');mod.object=rig
    return rig
def tube(name,points,radii,mat,n=9):
    pts=list(map(Vector,points));radii=list(radii);vs=[];fs=[]
    if len(pts)>=3 and (human_pass or name in ('Muscle belly','Hock and lower leg','Joined neck','Upper leg','Shoulder and arm','Coxa and femur')):
        # Rounded transitions keep shoulders, knees, wrists and grafts continuous in a pose.
        for at_start in (True,False):
            index=0 if at_start else -1
            radius=radii[index];rx,ry=(radius,radius) if isinstance(radius,(int,float)) else radius
            if min(rx,ry)<.045:continue
            direction=(pts[index]-pts[1 if at_start else -2]).normalized()
            newpt=pts[index]+direction*min(.035,(rx+ry)*.14)
            rad=(rx*.64,ry*.64)
            if at_start:pts.insert(0,newpt);radii.insert(0,rad)
            else:pts.append(newpt);radii.append(rad)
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
def block(name,center,size,mat):
    x,y,z=center;w,d,h=size
    vs=[(x+dx*w/2,y+dy*d/2,z+dz*h/2) for dz in (-1,1) for dy in (-1,1) for dx in (-1,1)]
    mesh(name,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat)
def garment(name,levels,lobes,mat,phase=0,openfront=False):
    vs=[];fs=[];n=36
    for j,(z,rx,ry) in enumerate(levels):
        for k in range(n):
            gap=.14+.20*(1-j/len(levels))
            a=(-pi/2+gap+(2*pi-2*gap)*k/(n-1)) if openfront else 2*pi*k/n
            fold=1+.044*cos(a*lobes+phase+.23*j)+.013*cos(3*a+1.8)
            vs.append((rx*fold*cos(a),ry*fold*sin(a),z+(.020*sin(a*lobes+phase) if j==0 else 0)))
            if j and (k or not openfront):
                h=(k-1)%n;fs.append(((j-1)*n+h,(j-1)*n+k,j*n+k,j*n+h))
    mesh(name,vs,fs,mat)
def dome(name,p,sc,mat,start=0):
    x,y,z=p;w,d,h=sc
    levels=[(x,y,z+h*sin(a*pi/20)) for a in range(start,11)]
    tube(name,levels,[(max(.002,w*cos(a*pi/20)),max(.002,d*cos(a*pi/20))) for a in range(start,11)],mat,22)
def headgear(kind,w,z,shape):
    if kind=='bare':return
    if kind in ('cap','beret','brim','helmet','hood','cloth'):
        brim=.16 if kind=='brim' else .07 if kind in ('beret','helmet') else .018
        if kind!='hood':
            tube('Hemispherical cap',[(0,.008,z+.075),(0,.012,z+.12),(-.026 if kind=='beret' else 0,.033,z+.18),(-.035 if kind=='beret' else 0,.023,z+.22)],[(w+.015,.126),(w+.017+brim/4,.137),(.096,.096),(.041,.038)],'iron' if kind=='helmet' else 'cloth',20)
            if kind in ('cap','brim','helmet','beret'):
                oval('Hat brim',(0,-.043 if kind=='cap' else .010,z+.087),(w+.026+brim,.126+brim,.015),'leather' if kind!='helmet' else 'iron')
        else:
            for k in range(15):
                a=-.53*pi+1.06*pi*k/14
                p=(sin(a)*(w+.01),cos(a)*.103,z+.077)
                blade('Hood falls',p,(sin(a)*(w+.038),cos(a)*.12,z-.20),.055,'cloth')
            dome('Hood crown',(0,.020,z+.072),(w+.035,.139,.12),'cloth')
        if kind=='cloth':
            for j in range(3):
                line('Kerchief seam',[(-w,.014,z+.089+j*.024),(0,-.133,z+.088+j*.022),(w,.005,z+.068+j*.026)],.012,'cloth')
def face(z,w,i,gear):
    y=-.03
    rows=[(-.170,.039,.051,-.012),(-.137,.066,.071,-.022),(-.094,.095,.087,-.015),(-.047,.115,.097,-.004),(.010,.123,.108,0),(.078,.123,.108,.005),(.131,.108,.093,.017),(.167,.073,.058,.024),(.180,.031,.026,.024)]
    fac=w/.123
    tube('Temples, jaw and cranium',[(0,y+dy,z+t) for t,_,_,dy in rows],[(ww*fac,dd) for _,ww,dd,_ in rows],'flesh',22)
    for s in (-1,1):
        oval('Ear',(s*w,y+.001,z-.001),(.015,.031,.038),'flesh')
        oval('Orbital hollow',(s*.054*fac,y-.091,z+.017),(.034,.014,.020),'leather')
        oval('Eye',(s*.054*fac,y-.103,z+.017),(.024,.009,.010),'pale')
        oval('Iris',(s*.053*fac,y-.112,z+.017),(.011,.004,.010),'eye')
        line('Brow',[(s*.024*fac,y-.114,z+.043),(s*.058*fac,y-.110,z+.055),(s*.093*fac,y-.086,z+.044)],.009,'hair')
        blade('Cheek',(s*.094*fac,y-.061,z+.014),(s*.061*fac,y-.089,z-.055),.021,'flesh')
    tube('Bridge and nose',[(0,y-.088,z+.045),(0,y-.105,z+.013),(0,y-.122,z-.019),(0,y-.121,z-.034)],[.014,.018,.022,.015],'flesh',12)
    line('Mouth',[(-.041,y-.101,z-.078),(0,y-.113,z-.080),(.040,y-.101,z-.076)],.006,'umber')
    if i%4==1:
        for k in range(11):
            a=(k-5)/5;blade('Short beard',(.083*a,y-.090+.037*abs(a),z-.073),(.071*a,y-.084,z-.175+.055*abs(a)),.024,'hair')
    # Short irregular strands follow a lifted temple line and curl behind the ear.
    seed=int(hashlib.sha256(actor_record['id'].encode()).hexdigest()[:8],16)
    local=random.Random(seed);cut=seed%7;mutated=actor_record.get('factionId') is not None and 'form' in actor_record
    if 'shaved' in actor_record['look'].lower() or mutated and cut in (0,2,6):cut=6
    if cut!=6:
        dome('Hair cap',(0,y+.027,z+.096),(w*.98,.095,.080),'hair')
        for k in range(35):
            a=k*2*pi/35+.052*local.random();front=max(0,-sin(a))
            t=.056+.026*local.random()
            top=(w*.60*cos(a),y+.021+.059*sin(a),z+.153+local.random()*.018)
            middle=(w*.87*cos(a+.11),y+.020+.079*sin(a+.11),z+.14)
            low=(w*.99*cos(a+.24),y+.024+.089*sin(a+.24),z+.068+.042*front-.073*max(0,sin(a))*(cut%3)-.035*local.random())
            tube('Parted hair', [top,middle,low],[.017,.022 if cut in (0,1) else .017,.006], 'hair',7)
        if cut in (1,4):
            oval('Tied hair',(0,y+.135,z+.026),(.078,.066,.074),'hair')
        if cut==3:
            for side in (-1,1):
                for j in range(8):
                    oval('Plait',(side*(w*.79+.009*sin(j)),y+.064,z+.063-j*.027),(.026-.001*j,.026,.026),'hair')
    if 'eyebrow' in actor_record['look'].lower():
        for side in (-1,1):
            blade('White brow',(.020*side,y-.108,z+.046),(.103*side,y-.081,z+.062),.013,'pale')
    headgear(gear,w,z,i)
def body(r,i,style):
    v=r['variant'];rng=random.Random(r['id'])
    height=1.62+.20*rng.random();factor=height/1.76
    shoulder=(.191+.057*rng.random())*factor
    waist=(.131+.044*rng.random())*factor
    if any(k in r['look'] for k in ('broad shoulders','stocky','round woman','stout')):shoulder*=1.16;waist*=1.17
    if any(k in r['look'] for k in ('tall','willowy','wiry')):height*=1.06;waist*=.91
    pelvis=height*.48; sh=height*.792;headz=height-.174
    pose=(v%5)-2
    attach('Root',(0,0,pelvis),(0,0,pelvis+.16))
    garment('Shirt',[(pelvis-.11,waist*1.14,.132),(pelvis+.03,waist,.121),(sh-.207,shoulder*.72,.137),(sh-.063,shoulder*.95,.14),(sh+.018,shoulder,.117),(sh+.069,.078,.074)],8,'cloth',v)
    for s in (-1,1):
        hip=(s*waist*.61,0,pelvis-.048);knee=(s*(waist*.65+.013),-.03+s*.027,pelvis*.50);ankle=(s*waist*.83,.014+s*.055,.116)
        attach('Thigh.'+str(s),hip,knee)
        tube('Sewn trouser upper',[hip,Vector(hip).lerp(Vector(knee),.31)+Vector((s*.012,0,.004)),knee],[waist*.61,waist*.59,waist*.39],'wool',14)
        attach('Shin.'+str(s),knee,ankle,'Thigh.'+str(s))
        tube('Gaiter and calf',[knee,Vector(knee).lerp(Vector(ankle),.28),ankle],[.066,.076,.046],'wool' if v%3==1 else 'leather',13)
        for j in range(2+v%3):
            t=.58+j*.093;a=Vector(knee).lerp(Vector(ankle),t)
            tube('Bound gaiter',[a,a+Vector((0,0,.027))],[.055,.056],'leather',12)
        attach('Foot.'+str(s),ankle,(ankle[0],ankle[1]-.16,.049),'Shin.'+str(s))
        tube('Lasted boot',[(ankle[0],ankle[1]+.044,.074),(ankle[0],ankle[1]-.014,.074),(ankle[0],ankle[1]-.109,.061),(ankle[0]+s*.008,ankle[1]-.166,.045)],[(.053,.057),(.062,.071),(.065,.046),(.038,.028)],'leather',12)
    attach('Spine',(0,0,pelvis),(0,0,sh+.04))
    hem={'apron':pelvis-.25,'cloak':pelvis-.24,'jacket':pelvis+.015,'coat':pelvis-.18,'tunic':pelvis-.095,'vest':pelvis+.025,'dress':height*.24,'wrap':pelvis-.10}[style]
    garment('Fitted outer coat',[(hem,waist*(1.49 if style in ('cloak','dress','coat') else 1.24),.155),(hem+.081,waist*1.19,.143),(pelvis+.13,waist*1.02,.129),(sh-.16,shoulder*.78,.149),(sh-.005,shoulder*.99,.139),(sh+.054,.093,.085)],12 if style=='dress' else 7,'coat',v*.6,style in ('jacket','coat','vest'))
    garment('Waist cinch',[(pelvis+.035,waist*1.10,.140),(pelvis+.08,waist*1.08,.138)],6,'leather')
    block('Buckle',(.031,-.143,pelvis+.059),(.042,.017,.037),'brass')
    if style in ('apron','wrap','dress'):
        p=[(-waist*.67,-.133,sh-.08),(waist*.67,-.133,sh-.08),(waist*.92,-.16,pelvis+.07),(waist*1.3,-.16,hem-.05),(-waist*1.27,-.16,hem-.067),(-waist*.92,-.16,pelvis+.07)]
        mesh('Work apron',p,[(0,1,2,5),(5,2,3,4)],'leather' if style=='apron' else 'cloth')
    if style in ('cloak','wrap'):
        garment('Rain cape',[(sh-.28,shoulder*1.39,.19),(sh-.12,shoulder*1.28,.17),(sh+.026,shoulder,.14),(sh+.084,.086,.085)],9,'cloth',i,True)
    for k in range(4):
        oval('Button',(.024,-.141,sh-.14-k*.057),(.012,.009,.012),'brass')
    if v%3:
        line('Diagonal strap',[(-shoulder*.66,-.112,sh+.019),(0,-.164,sh-.202),(waist*.82,-.105,pelvis+.059)],.022,'leather')
    pouch=(waist*1.10,-.054,pelvis+.017)
    block('Belt pouch',pouch,(.094,.079,.116),'leather')
    attach('Head',(0,0,sh+.053),(0,0,headz+.125),'Spine')
    tube('Neck',[(0,0,sh+.045),(0,-.012,headz-.109)],[.066,.061],'flesh')
    gear=r.get('hat',('bare','cap','hood','brim','cloth','beret','bare','helmet','brim','cap')[(v+i//10)%10])
    face(headz,.107+.021*rng.random(),i,gear)
    hands={}
    for s in (-1,1):
        key=str(s);a=(s*shoulder*.93,-.002,sh+.003)
        elbow=(s*(shoulder+.052+.011*abs(pose)),-.044,sh-.268)
        grip=(s*(shoulder+.046+.015*abs(pose)),-(.189 if s==1 else .089+.022*abs(pose)),sh-(.401 if s==1 else .49)+.013*pose)
        attach('Arm.'+key,a,elbow,'Spine')
        cap=Vector(a)+Vector((-s*.045,.015,.014))
        mid=Vector(a).lerp(Vector(elbow),.43)
        tube('Upper sleeve',[cap,a,mid,elbow],[.070,.094,.083,.057],'coat' if style not in ('vest','apron') else 'cloth',14)
        attach('Forearm.'+key,elbow,grip,'Arm.'+key)
        tube('Fitted forearm',[elbow,Vector(elbow).lerp(Vector(grip),.38),grip],[.065,.069,.043],'cloth' if style not in ('jacket','coat') else 'coat',14)
        a2=Vector(elbow).lerp(Vector(grip),.78)
        tube('Cuff',[a2,Vector(grip).lerp(a2,.22)],[.056,.05],'leather')
        attach('Hand.'+key,grip,(grip[0],grip[1]-.025,grip[2]-.10),'Forearm.'+key)
        oval('Palm',grip,(.045,.035,.047),'flesh')
        for k in range(4):
            x=grip[0]+(k-1.5)*.015
            line('Finger',[(x,grip[1]-.017,grip[2]),(x,grip[1]-.039,grip[2]-.030),(x,grip[1]-.016,grip[2]-.055)],.010,'flesh')
        hands[s]=grip
    # Lapels, shoulder seams and sewn pleats give the different trades tailored clothing.
    attach('Spine',bones['Spine'][0],bones['Spine'][1])
    for s in (-1,1):
        a=(s*.071,-.084,sh+.067);b=(s*.114,-.145,sh-.105);c=(s*.037,-.150,sh-.20)
        mesh('Folded collar',[a,(s*.136,-.084,sh+.043),b,c],[(0,1,2,3)],'cloth')
        line('Shoulder seam',[(s*.084,-.080,sh+.061),(s*shoulder*.66,-.086,sh+.033),(s*shoulder*.96,-.037,sh+.006)],.006,'leather')
        for j in range(3):
            xx=s*(waist*(.48+.20*j));yy=-.151+.015*j
            line('Skirt dart',[(xx*1.27,yy,hem+.020),(xx*1.12,yy-.003,hem+.13),(xx,-.122+.015*j,pelvis+.062)],.004,'cloth')
        if style in ('apron','wrap'):
            line('Apron bib tie',[(s*waist*.58,-.142,sh-.101),(s*.107,-.114,sh+.033),(s*.079,-.064,sh+.062)],.013,'leather')
        if style in ('jacket','coat','vest'):
            x=s*waist*.63
            mesh('Pocket flap',[(x-.043,-.141,pelvis+.17),(x+.044,-.141,pelvis+.17),(x+.040,-.15,pelvis+.144),(x,-.154,pelvis+.126),(x-.041,-.148,pelvis+.143)],[(0,1,2,3,4)],'cloth')
    return hands
def skin_head(center,sz,form,coat):
    x,y,z=center;w,l,h=sz
    tube('Cranium, angular muzzle and jaw hinge',[(x,y+l*.71,z+h*.14),(x,y+l*.24,z+h*.15),(x,y-l*.23,z),(x,y-l*.62,z-h*.12),(x,y-l,z-h*.15)],[(w*.59,h*.56),(w,h),(w*.91,h*.79),(w*.65,h*.55),(w*.39,h*.31)],coat,16)
    for s in (-1,1):
        p=(x+s*w*.79,y-l*.31,z+h*.33)
        oval('Eye socket',p,(w*.20,l*.15,h*.23),'leather')
        oval('Iris',(p[0]+s*w*.075,p[1]-.014,p[2]+.003),(w*.14,l*.108,h*.14),'amber')
        blade('Brow ridge',(x+s*w*.49,y-l*.46,z+h*.61),(x+s*w*.96,y+l*.16,z+h*.51),w*.14,coat)
        if form in ('wolf','dog','boar','rat','cat','bear','fox','goat','stag','hare'):
            earh={'hare':.53,'wolf':.26,'dog':-.09,'rat':.18,'boar':.14,'cat':.21,'bear':.13,'fox':.26,'goat':.18,'stag':.25}[form]
            blade('Cartilage ear',(x+s*w*.58,y+.028,z+h*.62),(x+s*(w*.90+.025),y+.11,z+h*.59+earh),w*.35,'hide')
        if form in ('boar','wolf','cat','bear','dog'):
            for k in range(3):
                a=(x+s*w*(.50+.11*k),y-l*(.74-.13*k),z-h*.28)
                claw('Ivory tooth',a,(a[0]+s*.016,a[1]-.013,a[2]-.055-(.095 if form=='boar' and k==0 else 0)),.028)
    oval('Snout tip',(x,y-l*.96,z-h*.15),(w*.39,l*.14,h*.28),'slate')
def quadruped(record,kind):
    v=record['variant'];i=v/9
    L,W,H={'wolf':(.71,.235,.70),'dog':(.67,.22,.64),'boar':(.75,.375,.66),'rat':(.52,.243,.32),'cat':(.61,.226,.63),'bear':(.84,.43,.85),'fox':(.61,.20,.57),'goat':(.63,.30,.76),'stag':(.72,.27,.90),'hare':(.45,.25,.43),'croc':(.89,.38,.32),'lizard':(.69,.24,.285),'frog':(.43,.33,.305),'mole':(.46,.25,.31),'bull':(.88,.43,.87),'horse':(.87,.33,.94)}[kind]
    L*=.92+.15*i;W*=1.07-.11*i;H*=.96+.10*i
    form=record['form']
    if form=='otter':L*=1.28;W*=.87;H*=.86
    if form in ('hare','toad','badger'):L*=.86
    if form=='hound':W*=.86;H*=1.06
    if form in ('lizard','crocodile'):L*=1.15;W*=.77
    attach('Root',(0,.18*L,H),(0,-.31*L,H+.06))
    parts=[(0,L*.98,H-.029),(0,L*.76,H+.014),(0,L*.47,H+.023),(0,L*.14,H+.012),(0,-L*.18,H+.061),(0,-L*.47,H+.092),(0,-L*.68,H+.095),(0,-L*.82,H+.095)]
    tube('Spine, haunches and brisket',parts,[(.038,.055),(W*.84,W*.79),(W*.98,W),(W*.76,W*.72),(W*.86,W*.99),(W,W*1.14),(W*.86,W*.93),(W*.51,W*.51)],'hide',22)
    neck={'stag':.47,'horse':.40,'goat':.21,'bear':.12,'wolf':.14,'fox':.12,'cat':.10,'bull':.12}.get(kind,.005)
    y=-L*1.01;z=H+W*.38+neck
    attach('Neck',(0,-L*.59,H+.12),(0,y,z))
    tube('Joined neck',[(0,-L*.48,H+.12),(0,-L*.71,H+.15+neck*.37),(0,y,z)],[(W*.74,W*.81),(W*.55,W*.64),(W*.42,W*.49)],'hide',15)
    attach('Head',(0,y+.063,z),(0,y-.22,z),'Neck')
    size=(W*.71,.31 if kind in ('wolf','croc','horse','boar','bull') else .23,W*.56)
    if form=='rat':size=(W*.67,.235,W*.45)
    if form in ('lizard','crocodile'):size=(W*.78,.37 if form=='crocodile' else .22,W*.31)
    if form=='toad':size=(W*.98,.19,W*.48)
    if form=='otter':size=(W*.74,.19,W*.59)
    if form=='badger':size=(W*.74,.24,W*.49)
    skin_head((0,y,z),size,kind,'hide')
    for side in (-1,1):
        h0=(side*size[0]*.65,y+.013,z+size[2]*.71)
        if form=='rat':
            oval('Round rat pinna',(side*size[0]*.95,y+.023,z+size[2]+.053),(.071,.034,.089),'belly')
            block('Brass incisor',(side*.019,y-size[1]*.89,z-size[2]*.44),(.030,.035,.067),'brass' if 'brass' in record['look'] else 'fang')
        if form in ('rat','cat','otter','badger','fox'):
            for k in range(6):
                p0=(side*size[0]*.51,y-size[1]*.65,z-.010+.006*k)
                line('Whisker',[p0,(p0[0]+side*.076,p0[1]-.02,p0[2]+.008),(p0[0]+side*(.13+.019*k),p0[1]-.066+.021*k,p0[2]+.025-.012*k)],.0035,'pale')
        if form in ('hound','wolf','fox'):
            for k in range(9):
                t=k/8;st=(side*(.036+.084*t),y+.027+.094*t,z+size[2]*.82-.11*t)
                blade('Neck ruff',st,(st[0]+side*(.07+.04*t),st[1]+.114,st[2]-.12-.064*t),.044,'belly')
        if form=='toad':
            p0=(side*size[0]*.71,y-.030,z+size[2]*.86)
            oval('Raised frog orbit',p0,(.079,.068,.073),'hide');oval('Bulging iris',(p0[0]+side*.03,p0[1]-.046,p0[2]+.019),(.034,.034,.032),'amber')
        if form=='badger':
            blade('Cheek stripe',(side*.043,y-.19,z+.01),(side*.137,y+.033,z+.11),.042,'pale')
        if form in ('crocodile','lizard'):
            for k in range(5):
                yy=y-size[1]*.29-.04*k;claw('Tooth',(side*size[0]*(.69-.065*k),yy,z-.012),(side*size[0]*(.69-.065*k),yy-.005,z-.041),.014)

    for s in (-1,1):
        if kind in ('stag','bull','goat'):
            a=(s*.13,y+.025,z+.098)
            if record['id']=='rut_antler' and s==-1:continue
            if kind=='stag':
                pts=[a,(s*.23,y+.13,z+.32),(s*.35,y+.20,z+.55),(s*.41,y+.29,z+.73)]
                for j in range(1,3):
                    c=pts[j];tube('Forked tine',[c,(c[0]+s*.10,c[1]-.05,c[2]+.10),(c[0]+s*.14,c[1]-.09,c[2]+.18)],[.046,.025,.003],'horn')
            elif kind=='bull':pts=[a,(s*.29,y+.04,z+.15),(s*.48,y-.009,z+.23),(s*.54,y-.10,z+.34)]
            else:pts=[a,(s*.19,y+.09,z+.24),(s*.21,y+.24,z+.38),(s*.19,y+.38,z+.31)]
            tube('Growth-ringed horn',pts,[.081,.061,.031,.003],'horn')
        for rear in (-1,1):
            upper=('Hind' if rear==1 else 'Fore')+'.'+str(s);yy=L*(.58 if rear==1 else -.48)
            x=s*W*.70
            spread=.21 if kind in ('croc','lizard','frog','mole') else .048
            hip=(x,yy,H+.03);knee=(x+s*spread,yy+(-.20 if rear==1 else .10)*L,H*.63)
            hock=(x+s*spread*1.27,yy+(.20 if rear==1 else .015)*L+s*.035,H*.33)
            paw=(x+s*spread*1.33,yy+(.035 if rear==1 else -.03)*L+s*.046,.071)
            if form in ('toad','hare') and rear==1:
                knee=(x+s*(.14 if form=='toad' else .058),yy-.23,H*.59)
                hock=(x+s*(.23 if form=='toad' else .067),yy+.20,H*.29);paw=(hock[0],yy+.025,.061)
            if form=='toad' and rear==-1:
                knee=(x+s*.23,yy+.10,H*.60);paw=(x+s*.29,yy-.13,.047);hock=Vector(knee).lerp(Vector(paw),.62)
            if form=='otter':paw=(paw[0]+s*.041,paw[1]-.049,.051)
            attach(upper,hip,knee)
            qs=[hip,Vector(hip).lerp(Vector(knee),.37),knee]
            tube('Muscle belly',qs,[(W*.46,W*.51),(W*.50,W*.46),(W*.25,W*.27)],'hide',14)
            attach(upper+'.Lower',knee,hock,upper)
            tube('Hock and lower leg',[knee,Vector(knee).lerp(Vector(hock),.28),hock,paw],[W*.26,W*.28,.053,.039],'hide',12)
            attach(upper+'.Foot',paw,(paw[0],paw[1]-.12,.044),upper+'.Lower')
            oval('Hoof' if kind in ('bull','horse','stag','goat','boar') else 'Pad',(paw[0],paw[1]-.046,.060),(.074 if kind!='bear' else .105,.106,.054),'horn' if kind in ('bull','horse','stag','goat','boar') else 'leather')
            if form in ('otter','toad'):
                pp=(paw[0],paw[1]-.056,paw[2]);membrane('Webbed foot',pp,[pp,(pp[0]-.074,pp[1]-.075,.026),(pp[0]-.035,pp[1]-.10,.027),(pp[0],pp[1]-.129,.026),(pp[0]+.037,pp[1]-.092,.027),(pp[0]+.069,pp[1]-.069,.026),pp],'belly',.006)
            for j in (-1,0,1):claw('Claw or hoof point',(paw[0]+.031*j,paw[1]-.103,.061),(paw[0]+.037*j,paw[1]-.15,.037),.018)
    attach('Tail',(0,L*.71,H+.051),(0,L+.38,H-.11))
    reach={'rat':1.00,'croc':1.09,'lizard':.86,'cat':.73,'bear':.09,'frog':.06,'hare':.10,'mole':.12,'boar':.28}.get(kind,.54)
    thick={'croc':.21,'lizard':.15,'fox':.14,'wolf':.115,'cat':.075,'rat':.061}.get(kind,.084)
    tube('Tail',[(0,L*.70,H+.04),(.023,L,H+.025),(.078,L+reach*.57,H+.018+reach*.113),(.17*reach,L+reach,H+.095-reach*.18)],[thick*.94,thick,thick*(.74 if kind=='fox' else .53),.004],'hide',13)
    attach('Root',(0,0,H),(0,-.1,H))
    if form in ('crocodile','lizard','toad'):
        for j in range(12):
            t=j/11; yy=-L*.56+t*L*1.28
            for side in (-1,1):
                st=(side*W*.42,yy,H+W*(.90-.20*t))
                if form=='toad':oval('Raised wart',st,(.035,.048,.033),'belly')
                elif record['id']=='rooftile_lurker':block('Terracotta tile',(st[0],st[1],st[2]),(.121,.139,.037),'rust')
                else:blade('Dorsal keel',st,(st[0]+side*.042,yy+.071,st[2]+.085),.036,'horn')
    if kind in ('boar','wolf','bull','bear','horse','goat'):
        for k in range(14):
            t=k/13;yy=-L*.69+t*L*.78;zz=H+W*(1.15-.30*t)
            blade('Mane or hackle',(.014*sin(k),yy,zz),(.03*sin(k*3),yy+.106,zz+.085+.059*cos(k)),.044,'hair')
    return (0,-L*.18,H+W*.87),W,L
def bird_or_wing(record,kind):
    i=record['variant'];bat=kind=='bat';insect=kind in ('moth','wasp','fly','dragonfly','locust');perch=not (bat or insect or kind=='ray')
    H=.85 if perch else .52; W=.22 if perch else .13
    attach('Root',(0,.16,H),(0,-.20,H+.03))
    tube('Streamlined thorax',[(0,.52,H+.038),(0,.31,H+.05),(0,0,H),(0,-.19,H+.022),(0,-.33,H+.06)],[(.035,.047),(W*.76,W*.90),(W,W*.97),(W*.90,W*.73),(.074,.076)],'feather' if perch else 'hide',16)
    neck=.37 if kind in ('heron','crane','wader') else .13 if perch else .02
    head=(0,-.45,H+.092+neck)
    attach('Head',(0,-.20,H+.02),head)
    tube('Neck',[(0,-.20,H+.02),(0,-.34,H+.11+neck*.30),head],[.141,.095,.09],'feather' if perch else 'hide')
    oval('Head',head,(.125,.139,.119),'feather' if perch else 'hide')
    for s in (-1,1):
        p=(s*.107,head[1]-.061,head[2]+.032);oval('Compound eye' if insect else 'Eye',p,(.032 if not insect else .059,.044,.042),'eye')
    if perch:
        length=.48 if kind in ('heron','wader','crane') else .25 if kind in ('crow','raven') else .13
        tube('Bill',[(0,head[1]-.075,head[2]),(0,head[1]-.16,head[2]-.012),(0,head[1]-length-.089,head[2]-.041)],[.09,.071,.003],'horn')
    elif bat:
        for s in (-1,1):blade('Large notched ear',(s*.072,-.43,head[2]+.054),(s*.19,-.42,head[2]+.28),.075,'skin')
    elif insect:
        for s in (-1,1):line('Antenna',[(s*.055,-.50,head[2]+.048),(s*.12,-.62,head[2]+.16),(s*.21,-.70,head[2]+.18)],.010,'slate')
    for s in (-1,1):
        a=(s*.102,-.112,H+.055);wrist=(s*.73,-.31,H+.25)
        attach('Wing.'+str(s),a,wrist)
        if perch:
            for j in range(13):
                t=j/12
                st=(s*(.10+.14*t),-.20+.26*t,H+.138-.002*t)
                b=(s*(.28+.47*t),.13+.68*t,H-.17+.08*sin(t*pi))
                blade('Layered flight feather',st,b,.082,'feather' if j%4 else 'belly')
        else:
            reach=1.00+.18*(i%4)/3
            if bat:
                wrist=(s*.65,-.45,H+.23);tips=[(s*1.29,-.05,H+.19),(s*1.02,.36,H+.09),(s*.69,.53,H+.025),(s*.26,.54,H-.018)]
                edge=[a,wrist,tips[0]]
                for p,q in zip(tips,tips[1:]):
                    c=Vector(p).lerp(Vector(q),.50);c.y-=.09;c.z+=.017;edge.extend((c,q))
                edge.append(a);membrane('Scalloped membrane',wrist,edge,'belly',.041)
                line('Humerus and radius',[a,(s*.35,-.21,H+.11),wrist],.031,'horn')
                for t in tips:line('Finger spar',[wrist,Vector(wrist).lerp(Vector(t),.51)+Vector((0,0,.025)),t],.016,'horn')
            elif kind=='ray':
                edge=[(s*.05,-.65,H+.05),(s*.48,-.41,H+.11),(s*1.23,-.06,H+.19),(s*1.41,.10,H+.20),(s*.71,.34,H+.04),(s*.18,.66,H+.01)]
                membrane('Ray disc',a,edge,'hide',.086)
                for t in edge[1:]:line('Fin ray',[a,Vector(a).lerp(Vector(t),.51)+Vector((0,0,.065)),t],.009,'belly')
            else:
                wide=.48 if kind=='moth' else .22 if kind in ('dragonfly','wasp') else .31
                for hind in (0,1):
                    span=reach*(1-.18*hind);offset=.25*hind
                    edge=[a,(s*.50,-.31+offset,H+.13),(s*span,-.44+offset,H+.34),(s*(span+.07),-.20+offset,H+.31),(s*(span*.79),-.16+offset+wide,H+.19),(s*(span*.36),.01+offset+wide,H+.075),(s*.09,.065+offset,H+.045)]
                    membrane('Paired veined wing',a,edge,'pale' if kind in ('moth','fly') else 'glass',.038)
                    for t in edge[1:-1]:line('Radial vein',[a,Vector(a).lerp(Vector(t),.43)+Vector((0,0,.035)),t],.008,'horn')
        for j in range(1 if perch or bat else 3 if insect else 0):
            hip=(s*.11,-.16+j*.14,H-.039);knee=(s*.16,hip[1]+.052,H*.55);foot=(s*.19,hip[1]+s*.035,.064 if perch else H-.24)
            if not perch:knee=(s*.19,hip[1]+.068,H-.10)
            attach('Leg.'+str(s)+'.'+str(j),hip,knee)
            tube('Shank',[hip,knee,foot],[.048 if perch else .026,.031 if perch else .017,.018 if perch else .012],'horn')
            for k in (-1,0,1):claw('Digit',foot,(foot[0]+k*.055,foot[1]-.105,.028 if perch else foot[2]-.02),.015)
    attach('Tail',(0,.24,H+.04),(0,.70,H+.10))
    if perch:
        for k in range(8):blade('Tail plume',((k-3.5)*.019,.22,H+.08),((k-3.5)*.059,.86+.08*cos(k),H+.12),.054,'feather')
    elif kind=='ray':tube('Whip tail',[(0,.32,H),(0,.75,H+.04),(.08,1.22,H+.08),(.20,1.47,H+.14)],[.12,.063,.024,.004],'hide')
    else:tube('Segmented abdomen',[(0,.01,H),(0,.32,H+.015),(0,.56,H+.044),(0,.76,H+.035)],[.133,.124,.084,.005],'hide')
    return (0,-.025,H+.126),W,.58
def arthropod(r,kind):
    v=r['variant'];segmented=kind in ('worm','centipede','snake','eel','leech','larva')
    if segmented:
        count=14 if kind in ('worm','centipede','larva') else 18
        span=1.64+v*.057
        pts=[Vector((.28*sin(5.1*j/(count-1)+.3),-.87+span*j/(count-1),.22+.055*cos(6*j/(count-1)))) for j in range(count)]
        rad=.175 if kind in ('worm','larva') else .115 if kind in ('eel','snake') else .138
        radii=[rad*(.59+.48*sin((j+.5)*pi/count))*(1-.83*(j/(count-1))**4) for j in range(count)]
        attach('Root',pts[1],pts[2])
        for j in range(count-1):
            part='Segment.'+str(j);attach(part,pts[j],pts[j+1],'Root' if j<2 else 'Segment.'+str(j-1))
            mid=pts[j].lerp(pts[j+1],.55)
            tube('Body segment',[pts[j],mid,pts[j+1]],[radii[j]*1.025,radii[j]*1.08,radii[j+1]*1.025],'hide',14)
            if j%2==0 or kind=='centipede':
                for s in (-1,1):blade('Dorsal scale',(mid.x+s*.013,mid.y,mid.z+radii[j]),(mid.x+s*radii[j]*.94,mid.y+.046,mid.z+.015),.051,'belly')
            if kind=='centipede':
                for s in (-1,1):
                    a=tuple(mid+Vector((s*radii[j]*.83,0,0)));c=(a[0]+s*.16,a[1]+.068,.047)
                    attach('Leg.'+str(j)+'.'+str(s),a,c,part)
                    tube('Jointed limb',[a,(a[0]+s*.10,a[1]-.044,a[2]-.04),c],[.029,.021,.008],'horn')
        p=pts[0];attach('Head',p,tuple(p+Vector((0,-.18,0))),'Segment.0')
        if kind in ('snake','eel'):
            skin_head(p,(.157,.17,.09),'lizard','hide')
        else:
            ring('Oral sucker',(p.x,p.y-.04,p.z),.097,.10,'leather',.027)
            oval('Oral hollow',(p.x,p.y-.045,p.z),(.095,.029,.096),'eye')
            for k in range(14):
                a=k*pi/7;claw('Tooth',(p.x+.089*cos(a),p.y-.066,p.z+.087*sin(a)),(p.x+.051*cos(a),p.y-.093,p.z+.05*sin(a)),.014)
        return tuple(pts[count//2]+Vector((0,0,rad))),rad,span/2
    W=.37 if kind in ('crab','beetle') else .28;H=.31 if kind=='crab' else .40
    attach('Root',(0,.085,H),(0,-.25,H))
    oval('Segmented abdomen',(0,.17,H),(W,.43,.235),'hide')
    oval('Cephalothorax',(0,-.21,H+.035),(W*.78,.27,.162),'slate')
    if kind in ('beetle','mantis','crab'):
        for side in (-1,1):
            for j in range(6):
                t=j/5;xx=side*(W*.24+W*.67*t)
                blade('Carapace rim', (xx,-.17,H+.16-.072*t),(xx+side*.09,-.065+.024*j,H+.042),.051,'horn')
    if kind=='mantis':
        tube('Reared prothorax',[(0,-.16,H),(0,-.30,H+.23),(0,-.47,H+.39)],[.095,.075,.076],'hide')
        for side in (-1,1):
            p0=(side*.071,-.47,H+.40);oval('Mantis eye',p0,(.052,.044,.037),'amber')
            attach('Raptorial claw.'+str(side),p0,(side*.24,-.64,H+.29))
            ps=[(side*.049,-.33,H+.25),(side*.24,-.50,H+.39),(side*.30,-.73,H+.24),(side*.16,-.60,H+.19)]
            tube('Folded raptorial forelimb',ps,[.047,.067,.039,.006],'slate')
            for j in range(4):claw('Raptorial spur',Vector(ps[1]).lerp(Vector(ps[2]),j/4),Vector(ps[1]).lerp(Vector(ps[2]),j/4)+Vector((-side*.035,.010,-.041)),.012)
    if kind=='crab':
        for j in range(7):
            x=(j-3)*.095;blade('Carapace spine',(x,.26,H+.16),(x*1.18,.40+.05*abs(j-3),H+.26),.055,'horn')
    for s in (-1,1):
        if kind in ('beetle','isopod'):
            attach('Elytron.'+str(s),(s*.055,-.16,H+.08),(s*.20,.35,H+.13))
            oval('Elytron',(s*.15,.15,H+.106),(.161,.414,.152),'belly')
            for k in range(4):
                x=s*(.065+.047*k)
                line('Carapace ridge',[(x,-.14,H+.212),(x,.10,H+.265-.009*k),(x,.40,H+.199)],.009,'horn')
        legs=3 if kind in ('beetle','roach','ant','mantis') else 5 if kind=='isopod' else 4
        for j in range(legs):
            t=j/max(legs-1,1);yy=-.25+.58*t
            hip=(s*W*.65,yy,H);knee=(s*(W+.18+.05*sin(pi*t)),yy-.13+.22*t,H+.13 if kind=='spider' else H-.012);foot=(s*(W+.35+.09*sin(pi*t)),yy+.31*(t-.5),.038)
            part='Leg.'+str(j)+'.'+str(s);attach(part,hip,knee)
            tube('Coxa and femur',[hip,Vector(hip).lerp(Vector(knee),.28),knee],[.062,.069,.044],'hide')
            attach(part+'.Tarsus',knee,foot,part);tube('Tibia and tarsus',[knee,Vector(knee).lerp(Vector(foot),.756),foot],[.043,.023,.006],'horn')
        aa=(s*.13,-.37,H+.04);end=(s*.26,-.66,H+.07)
        attach('Palp.'+str(s),aa,end)
        if kind in ('crab','scorpion','mantis'):
            end=(s*.46,-.65,H+.16);tube('Chela arm',[aa,(s*.33,-.43,H+.033),end],[.059,.081,.107],'hide')
            for j in (-1,1):claw('Pincer',(end[0]+j*.043,end[1],end[2]),(end[0]+j*.069,end[1]-.21,end[2]+.035),.069)
        else:claw('Mandible',aa,end,.060)
    attach('Head',(0,-.26,H+.04),(0,-.53,H+.04))
    for k in range(8 if kind=='spider' else 2):
        t=k/(7 if kind=='spider' else 1)
        oval('Eye',((t-.5)*.24,-.422,H+.071+.034*sin(t*pi)),(.028,.029,.034),'amber')
    if kind=='scorpion':
        ps=[(0,.41,H),(0,.65,H+.061),(0,.78,H+.31),(.01,.71,H+.55),(.038,.49,H+.66),(.052,.32,H+.53)]
        for j in range(len(ps)-1):
            attach('Tail.'+str(j),ps[j],ps[j+1],'Root' if not j else 'Tail.'+str(j-1))
            tube('Venom-bearing tail',[ps[j],Vector(ps[j]).lerp(Vector(ps[j+1]),.4),ps[j+1]],[.113-.014*j,.118-.014*j,.084-.014*j],'belly')
    return (0,.08,H+.20),W,.58
def stationary(r,kind):
    v=r['variant'];H=.85+.028*v
    attach('Root',(0,0,.08),(0,0,.46))
    if kind in ('plant','fungus','tree','fungal'):
        tube('Fibrous stem',[(0,0,.09),(-.035,.045,.37),(.06,.013,H*.68),(0,-.01,H)],[(.22,.23),(.144,.13),(.119,.11),(.062,.07)],'oak',14)
        for j in range(8):
            a=j*pi/4;start=(.074*cos(a),.06*sin(a),.19)
            end=(.45*cos(a),.45*sin(a),.033)
            tube('Roots',[start,(.23*cos(a),.23*sin(a),.121),end],[.096,.051,.008],'oak')
        for j in range(6):
            a=j*pi/3+.11*v;z=.37+.13*(j%4)
            st=(.04*cos(a),.04*sin(a),z);tip=(.45*cos(a),.41*sin(a),z+.25+.04*(j%2))
            attach('Branch.'+str(j),st,tip);tube('Bough',[st,(.29*cos(a),.24*sin(a),z+.071),tip],[.063,.047,.020],'oak')
            if kind in ('fungus','fungal'):
                dome('Fungal shelf',tip,(.16,.14,.08),'belly')
            else:
                for k in range(4):blade('Blade leaf',tip,(tip[0]+.16*cos(a+k),tip[1]+.13*sin(a+k),tip[2]+.15+.04*k),.052,'hide')
        if kind in ('fungus','fungal'):
            attach('Cap',(0,0,H-.06),(0,0,H+.16));dome('Fruiting cap',(0,0,H-.02),(.34,.29,.20),'hide')
    else:
        for j in range(6):
            a=j*pi/3;st=(.13*cos(a),.13*sin(a),.20);tip=(.36*cos(a),.36*sin(a),.043)
            attach('Anchor.'+str(j),st,tip);tube('Heavy base strut',[st,(.27*cos(a),.27*sin(a),.18),tip],[.095,.078,.036],'slate')
        attach('Core',(0,0,.18),(0,-.02,H))
        tube('Broken core',[(0,0,.15),(0,.014,.35),(.017,0,.61),(0,-.02,H)],[(.25,.24),(.29,.25),(.16,.21),(.091,.095)],'slate',8)
        for j in range(7):
            a=j*pi/3.5;st=(.12*cos(a),.12*sin(a),.49+.067*(j%3));tip=(.44*cos(a),.41*sin(a),H+.17*sin(j))
            attach('Shard.'+str(j),st,tip,'Core');tube('Projecting shard',[st,Vector(st).lerp(Vector(tip),.4),tip],[.079,.097,.004],'glass' if kind=='crystal' else 'iron',5)
    return (0,0,H-.09),.26,.49
def fish(r,kind):
    H=.50;L=.57+.02*r['variant'];W=.17 if kind!='shark' else .23
    attach('Root',(0,.11,H),(0,-.24,H))
    tube('Fish trunk',[(0,L*.93,H),(0,L*.61,H+.012),(0,.01,H+.04),(0,-L*.44,H+.03),(0,-L*.75,H)],[(.055,.062),(W*.67,.146),(W,.25),(W*.92,.22),(.089,.108)],'hide',20)
    attach('Head',(0,-.29,H+.02),(0,-L-.04,H))
    skin_head((0,-L*.77,H+.016),(W*.94,.25,.151),'fish','hide')
    for s in (-1,1):
        a=(s*W*.74,-.15,H);edge=[a,(s*(W+.22),-.17,H-.05),(s*(W+.30),.21,H-.13),(s*(W+.08),.18,H-.05),a]
        attach('Fin.'+str(s),a,edge[2]);membrane('Pectoral fin',a,edge,'belly',.035)
        for p in edge[1:-1]:line('Fin ray',[a,p],.009,'horn')
    attach('Tail',(0,L*.52,H),(0,L+.14,H))
    a=(0,L*.59,H);edge=[a,(0,L+.27,H+.32),(0,L+.22,H+.11),(0,L+.13,H+.012),(0,L+.25,H-.22),a]
    membrane('Forked caudal fin',a,edge,'belly',.006)
    for p in edge[1:-1]:line('Caudal ray',[a,p],.010,'horn')
    attach('Dorsal',(0,0,H+.15),(0,.16,H+.43))
    membrane('Dorsal fin',(0,-.13,H+.18),[(0,-.12,H+.18),(0,.12,H+.45),(0,.32,H+.14)],'belly',.009)
    return (0,-.08,H+.21),W,L
def implement(p,key):
    x,y,z=p;y-=.027
    def at(a=0,b=0,c=0):return (x+a,y+b,z+c)
    def seg(pts,rr,mat='oak'):tube(key,[at(*q) for q in pts],rr,mat,10)
    def wood(top=.48,bottom=-.40):seg([(0,0,bottom),(.013,0,.05),(0,0,top)],[.018,.022,.016])
    if key in ('staff','spear','hook','rake','fork','oar','broom','shovel','pick','hammer','axe','torch','hoe','sickle','scythe','rod','ladle','brush','saw','chisel','knife','shears','quill','cane','net','spade'):
        ht=.54 if key in ('staff','spear','fork','oar','scythe','shovel','spade','net','broom','rod') else .245
        wood(ht,-.65 if ht>.3 else -.14)
        a=at(0,0,ht-.025)
        if key in ('fork','rake','broom','brush'):
            for k in range(7 if key in ('broom','brush') else 4):
                t=k/(6 if key in ('broom','brush') else 3)-.5
                tip=at(.24*t,0,ht+.20-.013*abs(t))
                seg([(0,0,ht-.065),(.20*t,0,ht+.025),(.24*t,0,ht+.19)],[.020,.019,.008],'oak' if key in ('broom','brush') else 'iron')
        elif key in ('shovel','spade','oar','knife','quill','spear','chisel'):
            width={'oar':.097,'shovel':.102,'spade':.102,'quill':.040,'chisel':.035,'knife':.041,'spear':.037}[key]
            blade(key,a,at(.045 if key in ('knife','quill') else 0,0,ht+.22),width,'oak' if key=='oar' else 'feather' if key=='quill' else 'iron')
        elif key in ('pick','axe','hoe','scythe','sickle','hook','cane'):
            if key in ('pick','scythe','sickle','hook','cane'):
                seg([(0,0,ht-.036),(.063,0,ht+.071),(.179,0,ht+.085),(.25,0,ht+.036),(.269,0,ht-.017)],[.024,.041,.033,.021,.006],'oak' if key=='cane' else 'iron')
                if key=='pick':blade('Pick counterpoint',a,at(-.17,0,ht+.041),.027,'iron')
            else:
                seg([(-.044,0,ht),(0,0,ht),(.125,0,ht-.016),(.19,0,ht-.042)],[.033,.045,(.039,.069),(.009,.086)],'iron')
        elif key=='hammer':block('Hammerhead',at(0,0,ht),(.227,.073,.079),'iron')
        elif key=='torch':
            seg([(0,0,ht-.06),(0,0,ht+.06)],[.033,.047],'linen')
            for k in range(4):blade('Tongue of flame',at(.02*cos(k),.015*sin(k),ht+.04),at(.025*sin(k),.01,ht+.16+.035*sin(k)),.025,'amber')
        elif key=='rod':
            line('Suspended line',[a,at(.085,-.018,ht-.15),at(.085,-.024,ht-.47)],.004,'linen')
        elif key=='saw':
            block('Toothed saw blade',at(.10,0,ht+.019),(.255,.018,.082),'iron')
            for k in range(9):blade('Saw tooth',at(.018*k,0,ht-.024),at(.019*k-.014,0,ht-.049),.010,'iron')
        elif key=='shears':
            for s in (-1,1):
                ring('Handle',at(s*.022,0,ht-.08),.029,.045,'iron',.009)
                blade('Scissor blade',a,at(s*.055,0,ht+.14),.022,'iron')
        elif key=='net':
            ring('Landing net',at(0,0,ht+.11),.145,.14,'oak',.013)
            for k in range(-3,4):
                xx=.037*k;yy=sqrt(max(0,.14**2-xx**2));line('Net lace',[at(xx,0,ht+.11-yy),at(xx+.017,.026,ht+.11),at(xx,0,ht+.11+yy)],.004,'linen')
        elif key=='ladle':oval('Bowl',at(.025,-.023,ht+.065),(.088,.057,.071),'iron')
    elif key in ('basket','bucket','pot','lamp','bottle','jar','flask','kettle','bell','bowl','cage','spool','coil','scale'):
        r=.112 if key in ('basket','bucket','cage','pot') else .079
        path=[at(r*cos(j*pi/16),0,-.09+.145*sin(j*pi/16)) for j in range(17)]
        line('Bail handle',path,.012,'leather' if key in ('basket','coil','spool') else 'iron')
        if key=='cage' or key=='lamp':
            for k in range(8):
                a=k*pi/4;line('Side stave',[at(r*.8*cos(a),r*.8*sin(a),-.10),at(r*cos(a),r*sin(a),-.26)],.010,'iron')
            for h in (-.10,-.26):ring('Rim',at(0,0,h),r,r,'iron',.013,'xy')
            if key=='lamp':oval('Lamp wick',at(0,0,-.197),(.034,.034,.041),'amber')
        elif key in ('spool','coil'):
            for k in range(7):ring('Wound rope',at(0,0,-.11-k*.014),r,r,'linen',.012,'xy')
        elif key=='scale':
            line('Balance beam',[at(-.17,0,-.12),at(0,0,-.092),at(.17,0,-.12)],.014,'iron')
            for s in (-1,1):
                for t in (-1,1):line('Pan cords',[at(s*.16,0,-.12),at(s*.16+t*.047,0,-.25)],.005,'linen')
                oval('Pan',at(s*.16,0,-.25),(.059,.048,.016),'iron')
        else:
            seg([(0,0,-.29),(0,0,-.26),(0,0,-.18),(0,0,-.105)],[r*.54,r*.94,r,r*(.47 if key in ('bottle','jar','flask','kettle') else 1)],'glass' if key in ('bottle','flask') else 'oak' if key in ('basket','bucket') else 'iron')
            if key in ('basket','bucket'):
                for k in range(3):ring('Binding hoop',at(0,0,-.143-.046*k),r*.98,r*.98,'leather',.010,'xy')
    elif key in ('book','map','letter','board','box','case','plate','brick','bundle','roll','crate','pack','sieve','shield','wheel','key','tongs','pliers','lens','instrument','horn'):
        if key in ('book','map','letter','board','plate','brick','case','box','crate','pack','bundle'):
            sz={'book':(.16,.043,.216),'map':(.23,.017,.18),'letter':(.14,.014,.12),'board':(.17,.031,.234),'plate':(.19,.014,.18),'brick':(.18,.085,.09),'box':(.18,.15,.125),'crate':(.25,.17,.17),'case':(.13,.079,.225),'pack':(.16,.16,.19),'bundle':(.16,.12,.17)}[key]
            block('Held '+key,at(0,-.014,-.071),sz,'linen' if key in ('map','letter','bundle') else 'leather' if key in ('book','case','pack') else 'oak')
            for j in (-1,1):line('Binding',[at(j*sz[0]*.32,-sz[1]/2-.017,-.071-sz[2]*.48),at(j*sz[0]*.32,-sz[1]/2-.017,-.071+sz[2]*.48)],.006,'linen')
        elif key in ('wheel','sieve','lens'):
            ring('Frame',at(0,0,.093),.13,.13,'oak' if key!='lens' else 'iron',.014)
            if key=='lens':oval('Lens',at(0,0,.093),(.117,.017,.117),'glass')
            elif key=='wheel':
                for k in range(7):line('Spoke',[at(0,0,.093),at(.127*cos(k*2*pi/7),0,.093+.127*sin(k*2*pi/7))],.009,'oak')
            else:
                for k in range(-3,4):
                    h=.032*k;w=sqrt(.121**2-h*h)
                    line('Sieve wire',[at(-w,0,.093+h),at(w,0,.093+h)],.004,'iron')
        elif key in ('key','tongs','pliers'):
            for j in (-1,1):
                line('Hand tool', [at(j*.027,0,-.088),at(0,0,0),at(j*.033,0,.108)],.012,'iron')
            if key=='key':ring('Key bow',at(0,0,.104),.033,.041,'iron',.012)
        else:
            seg([(0,0,-.11),(0,0,.05),(.04,0,.16)],[.035,.040,.073],'horn' if key=='horn' else 'linen')
    else:raise ValueError('No sculpted implement '+key)
def light(name,color,energy,size):
    lamp=bpy.data.lights.new(name,'AREA');lamp.energy=energy;lamp.color=color;lamp.shape='DISK';lamp.size=size
    fixture=bpy.data.objects.new(name,lamp);bpy.context.collection.objects.link(fixture);return fixture
def render(record,group):
    import numpy as np
    points=np.concatenate([np.array(v[0]) for v in buckets.values()])
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.resolution_x=sc.render.resolution_y=480;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Overcast studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.105,.13,.143,1);bg.inputs['Strength'].default_value=.225
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
    span=float(np.ptp(points,axis=0).max())
    lamps=[(light('Window',(1,.89,.76),span**2*123,span*.74),(-.84,.87,1.18)),(light('Rim',(.62,.77,1),span**2*64,span*.58),(.81,.47,-.41)),(light('Bounce',(.86,.68,.52),span**2*27,span*.93),(.58,-.04,1.09))]
    upright=group=='people' or group=='mutants' or record.get('form') in ('humanoid','biped')
    views={'study':(-.32,-1,.095) if upright else (.65,-.97,.43),'side':(1,.04,.10 if upright else .24),'rear':(-.22,1,.16 if upright else .36),'combat':(.76,-.87,.37) if upright else (-.69,-.83,.64)}
    for view,axis in views.items():
        facing=Vector(axis).normalized();q=(-facing).to_track_quat('-Z','Y')
        right=q@Vector((1,0,0));up=q@Vector((0,1,0))
        projected=points@np.array([right,up,facing]).T;lo=projected.min(axis=0);hi=projected.max(axis=0)
        mid=sum((ax*(a+b)*.5 for ax,a,b in zip((right,up,facing),lo,hi)),Vector())
        cam.location=mid+facing*span*3;cam.rotation_euler=q.to_euler();cam.data.ortho_scale=max((hi-lo)[:2])*1.12
        for lamp,(a,b,c) in lamps:
            lamp.location=mid+span*(a*right+b*up+c*facing);lamp.rotation_euler=(mid-lamp.location).to_track_quat('-Z','Y').to_euler()
        sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=91
        sc.render.filepath=str(out/(record['id']+'-'+view+'.webp'));bpy.ops.render.render(write_still=True)
def verify_export(record,path):
    import numpy as np
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(path))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    meshes=[o for o in rig.children_recursive if o.type=='MESH']
    assert len(rig.data.bones)>=2 and all(o.find_armature()==rig for o in meshes),record['id']
    def verts():
        dg=bpy.context.evaluated_depsgraph_get();coords=[]
        for o in meshes:
            obj=o.evaluated_get(dg);arr=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',arr)
            m=np.array(obj.matrix_world);coords.append(arr.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        return np.concatenate(coords)
    baseline=verts();motions={}
    keys=[b.name for b in rig.pose.bones if b.name!='Root']
    priorities=['Hand.1','Head','Wing.-1','Fore.1','Leg.0.1','Fin.1','Branch.0','Shard.0','Segment.3']
    ordered=list(dict.fromkeys([k for k in priorities if k in keys]+keys))
    for key in ordered:
        bone=rig.pose.bones[key];bone.rotation_mode='XYZ';bone.rotation_euler.x=.38;bpy.context.view_layer.update()
        dist=np.linalg.norm(verts()-baseline,axis=1)
        bone.rotation_euler.x=0;bpy.context.view_layer.update()
        moving=int((dist>.0001).sum());fixed=int((dist<.00001).sum())
        if moving>=4 and fixed>=5:
            motions[key]={'movedVertices':moving,'fixedVertices':fixed,'peakTravel':round(float(dist.max()),6)}
        if len(motions)==2:break
    assert motions and np.max(abs(verts()-baseline))<.00001,(record['id'],motions)
    return {'joints':len(rig.data.bones),'vertices':len(baseline),'testedJoints':motions}
def build(record,group,i):
    global bones,buckets,current_joint,rng,human_pass,actor_record
    receipt=out/(record['id']+'-verified.json');path=out/(record['id']+'.glb')
    if '--resume' in args and receipt.exists():
        cached=json.loads(receipt.read_text())
        if cached.get('source')==source_signature and cached.get('record')==hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest() and path.exists() and cached['sha256']==hashlib.sha256(path.read_bytes()).hexdigest() and all((out/(record['id']+'-'+view+'.webp')).exists() for view in ('study','side','rear','combat')):return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bones={};buckets={};current_joint='Root';rng=random.Random(record['id']);human_pass=group in ('people','mutants');actor_record=record
    design(record,group,i)
    make_armature(record)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,export_yup=True)
    render(record,group)
    checks=verify_export(record,path)
    checks.update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source=source_signature,record=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest(),views={v:hashlib.sha256((out/(record['id']+'-'+v+'.webp')).read_bytes()).hexdigest() for v in ('study','side','rear','combat')})
    receipt.write_text(json.dumps(checks,indent=2))
    print('Verified March actor',record['id'],checks['sha256'],flush=True)
def carapace(record,kind):
    v=record['variant']
    if kind in ('snail','slug','turtle'):
        W=.43 if kind=='turtle' else .30
        attach('Root',(0,.11,.29),(0,-.25,.31))
        tube('Foot and body',[(0,.72,.21),(0,.41,.23),(0,0,.23),(0,-.32,.252),(0,-.51,.26)],[(.054,.075),(W*.78,.119),(W,.16),(W*.80,.146),(.125,.097)],'hide',16)
        if kind!='slug':
            if kind=='turtle':
                oval('Low shell',(0,.087,.361),(.476,.61,.284),'horn')
                for j in range(12):
                    a=j*pi/6;line('Carapace seam',[(.20*cos(a),.087+.27*sin(a),.606),(.36*cos(a),.087+.44*sin(a),.515),(.456*cos(a),.087+.56*sin(a),.41)],.011,'belly')
            else:
                oval('Spiral shell',(0,.105,.53),(.318,.45,.46),'horn')
                for s in (-1,1):
                    points=[]
                    for k in range(75):
                        t=k/74;rz=.015+.40*t**1.68;a=t*4*pi;dy=rz*cos(a);dz=rz*sin(a)
                        xx=.318*sqrt(max(.001,1-(dy/.45)**2-(dz/.46)**2))
                        points.append((s*(xx+.008),.105+dy,.53+dz))
                    line('Shell spiral',points,.016,'belly')
        attach('Head',(0,-.32,.265),(0,-.65,.31))
        skin_head((0,-.54,.31),(.14,.20,.088),'lizard','hide')
        for s in (-1,1):
            if kind!='turtle':
                a=(s*.075,-.59,.34);b=(s*.18,-.67,.55)
                attach('Feeler.'+str(s),a,b,'Head');tube('Eyestalk',[a,b],[.023,.015],'hide');oval('Eye',b,(.027,.024,.030),'eye')
            else:
                for j in (-1,1):
                    a=(s*.30,j*.31+.07,.265);b=(s*.48,j*.37+.071,.057)
                    attach('Leg.'+str(j)+'.'+str(s),a,b);tube('Reptile limb',[a,(s*.44,j*.32+.05,.18),b],[.105,.077,.049],'hide')
                    for k in (-1,0,1):claw('Claw',b,(b[0]+k*.036,b[1]-.079,.034),.018)
        return (0,.09,.61 if kind=='turtle' else .43 if kind=='slug' else .91),W,.65
    # Mobile fungal and stone forms have a complete articulated load-bearing body.
    heavy=kind in ('golem','ogre','giant','construct','brute');H=1.30 if heavy else 1.41
    W=.36 if heavy else .255;hip=.73 if heavy else .78
    attach('Root',(0,0,hip),(0,0,H))
    coat='slate' if kind in ('golem','construct') else 'hide'
    tube('Torso',[(0,.015,hip-.075),(0,.02,hip+.08),(0,.008,H-.28),(0,-.025,H-.10),(0,-.049,H+.026)],[(W*.61,.163),(W*.69,.19),(W*.75,.155),(W,.222),(W*.64,.144)],coat,12)
    for j in range(5):
        zz=hip+.09+.076*j
        for s in (-1,1):line('Surface rib',[(s*.024,-.148,zz+.044),(s*W*.46,-.196,zz+.018),(s*W*.72,-.108,zz-.049)],.020,'horn' if kind in ('skeleton','ghoul','wight') else 'belly')
    for s in (-1,1):
        lg='Hind.'+str(s);a=(s*W*.44,0,hip);k=(s*W*.66,-.095,hip*.52);b=(s*W*.77,s*.052,.082)
        attach(lg,a,k);tube('Upper leg',[a,Vector(a).lerp(Vector(k),.32),k],[W*.41,W*.44,.088],coat,12)
        attach(lg+'.Lower',k,b,lg);tube('Shin',[k,Vector(k).lerp(Vector(b),.31),b],[.090,.099,.055],coat)
        oval('Scarred foot',(b[0],b[1]-.058,.073),(.084,.163,.067),'horn')
        for q in (-1,0,1):claw('Toenail',(b[0]+q*.035,b[1]-.15,.063),(b[0]+q*.048,b[1]-.22,.041),.021)
        a=(s*W*.82,-.018,H-.047);k=(s*(W+.144),-.01,H-.28);b=(s*(W+.197),-.17,H-.50)
        attach('Arm.'+str(s),a,k);tube('Shoulder and arm',[a,Vector(a).lerp(Vector(k),.32),k],[.131 if heavy else .087,.121,.069],coat,12)
        attach('Forearm.'+str(s),k,b,'Arm.'+str(s));tube('Long forearm',[k,Vector(k).lerp(Vector(b),.31),b],[.075,.099,.054],coat,12)
        attach('Hand.'+str(s),b,(b[0],b[1]-.10,b[2]-.085),'Forearm.'+str(s))
        oval('Palm',b,(.066,.079,.065),coat)
        for q in range(4):
            x=b[0]+(q-1.5)*.034
            tube('Talon',[(x,b[1]-.03,b[2]),(x+s*.013,b[1]-.06,b[2]-.079),(x+s*.022,b[1]-.13,b[2]-.107)],[.019,.015,.003],'horn')
    a=(0,-.035,H);h=(0,-.16,H+.19)
    attach('Head',a,h)
    tube('Hunched neck',[a,h],[.114,.092],coat)
    skin_head(h,(W*.52,.171,.142),kind,coat)
    if kind in ('skeleton','ghoul','wight'):
        for j in range(5):
            x=(j-2)*.033;claw('Exposed tooth',(x,-.266,H+.11),(x,-.29,H+.066),.014)
    return (0,-.031,H-.02),W,.48
def growths(record,anchor,w,l,key):
    """Secondary structures are fixed in body space and follow their bearing attachment."""
    x,y,z=anchor;v=record['variant'];h=.105+.030*(v%4);n=3+v%5
    attach('Dorsal detail',(x,y,z-.075),(x+.015,y+.055,z+.116))
    if key in ('plates','scales','armour'):
        for j in range(n):
            yy=y+(j-(n-1)/2)*l*.155
            for s in (-1,1):
                blade('Overlapping shield',(x+s*.015,yy,z-.015),(x+s*w*.87,yy+l*.12,z-.12),.083 if w>.24 else .048,'horn')
    elif key in ('crystal','thorn','quill','spike','bone','antler'):
        for j in range(n+2):
            t=j/(n+1);yy=y+(t-.5)*l*.81
            for s in (-1,1):
                st=(x+s*w*.24,yy,z-.029-.027*abs(t-.5));end=(x+s*(w*.69+.039*cos(j)),yy+.083,z+h*(.8+.50*sin(t*pi)))
                tube('Dorsal '+key,[st,Vector(st).lerp(Vector(end),.48),end],[.035 if key in ('quill','thorn') else .064,.024 if key in ('quill','thorn') else .045,.002],'glass' if key=='crystal' else 'horn',5 if key=='crystal' else 8)
    elif key in ('moss','fungus','flower','spore'):
        for j in range(n+4):
            a=j*2.399;st=(x+w*.61*cos(a),y+l*.27*sin(a),z-.034-.036*abs(cos(a)));top=(st[0]+.015*cos(a),st[1]+.016*sin(a),st[2]+h*(.29+.47*(j%3)/2))
            tube('Mycelial stalk',[st,top],[.018,.011],'pale')
            dome('Bracket cap',top,(.041+.015*(j%2),.039,.027),'rust' if j%3 else 'belly')
    elif key in ('fringe','mane','rag','reed','feather'):
        for j in range(n+5):
            t=j/(n+4);yy=y+(t-.5)*l*.74
            for s in (-1,1):
                st=(x+s*w*.38,yy,z-.035);end=(x+s*w*.92,yy+.105,z-.145-.042*cos(j))
                blade('Fringed mantle',st,end,.036 if key=='reed' else .062,'feather' if key=='feather' else 'belly')
    elif key in ('coil','band','chain','rope'):
        for j in range(n):
            yy=y+(j-(n-1)/2)*.087
            line('Binding strap',[(x-w*.70,yy,z-.13),(x-w*.39,yy,z-.03),(x,yy,z+.012),(x+w*.39,yy,z-.03),(x+w*.70,yy,z-.13)],.018,'rust' if key=='chain' else 'leather')
    elif key in ('scar','suture','brand','vein'):
        for s in (-1,1):
            ps=[(x+s*w*(.13+.43*j/6),y-.16+.045*j,z-.017-.083*j/6+.018*sin(j)) for j in range(7)]
            line('Welded seam',ps,.013,'rust')
            for j in (1,3,5):
                p=ps[j];line('Stitch',[(p[0]-.027,p[1]+.013,p[2]),(p[0]+.029,p[1]-.018,p[2])],.009,'horn')
    else:
        for j in range(n):
            t=j/max(1,n-1);st=(x,y+(t-.5)*l*.65,z-.028)
            blade('Low crest',st,(x+.014*cos(j),st[1]+.082,st[2]+h*(.4+.64*sin(pi*t))),.044,'belly')
def moved_face(pos,scale,i,upside=False):
    before={m:len(g[0]) for m,g in buckets.items()}
    face(0,.115,i,'bare')
    for m,(vertices,_,_) in buckets.items():
        for j in range(before.get(m,0),len(vertices)):
            x,y,z=vertices[j]
            vertices[j]=(pos[0]+x*scale,pos[1]+y*scale,pos[2]+z*scale*(-1 if upside else 1))
def mutant(r,i):
    f=r['form']
    # Left and right are separately controllable even when the silhouette is fused.
    stubs={'door':(.83,1.39,.28),'eel':(.80,1.26,.21),'insect':(.53,.81,.24),'tower':(.79,1.65,.45),'carrier':(.73,1.22,.39),'wing':(.88,1.44,.26),'mouth':(.66,1.16,.24),'ladder':(.79,1.27,.21),'purse':(.84,1.38,.21),'sheet':(.77,1.23,.47),'vessel':(.66,1.30,.33),'root':(.68,1.12,.29),'drum':(.79,1.31,.40),'spindle':(.82,1.43,.22),'twin':(.80,1.38,.37),'bell':(.79,1.30,.38),'shell':(.56,1.11,.30),'moth':(.84,1.39,.26),'filter':(.78,1.36,.30),'arch':(.45,.83,.49)}
    hip,sh,w=stubs[f]; attach('Root',(0,0,hip),(0,0,sh))
    # Every coat has open fronts and a hem that reveals the altered anatomy.
    garment('Patched undercoat',[(.18 if f=='twin' else hip-.20,w*.95,.176),(hip-.02,w*.78,.152),(hip+.08,w*.67,.135)],11,'coat',i,True)
    for s in (-1,1):
        a=(s*w*.47,0,hip);k=(s*w*.63,-.065,hip*.58);end=(s*w*.76,.017+s*.06,.092)
        if f=='arch':a=(s*.38,.005,.78);k=(s*.64,-.049,.60);end=(s*.70,.02,.075)
        if f=='insect':a=(s*.17,.08,.59);k=(s*.46,.27,.76);end=(s*.66,.42,.07)
        attach('Thigh.'+str(s),a,k)
        tube('Warped thigh',[a,Vector(a).lerp(Vector(k),.34),k],[w*.39,w*.35,.069],'coat' if f not in ('insect','arch','root') else 'flesh',13)
        attach('Shin.'+str(s),k,end,'Thigh.'+str(s))
        tube('Jointed shin',[k,Vector(k).lerp(Vector(end),.28),end],[.073,.071,.041],'linen' if f not in ('insect','root','arch') else 'flesh')
        if f=='root':
            for j in range(5):
                tip=(end[0]+s*(.11+.033*j),end[1]-.19+.074*j,.021)
                tube('Forked finger root',[end,Vector(end).lerp(Vector(tip),.57)+Vector((0,0,.018)),tip],[.037,.023,.004],'oak')
                claw('Rootlet',Vector(end).lerp(Vector(tip),.6),Vector(tip)+Vector((-.058,.047,0)),.011)
        elif f=='shell':oval('Mantle foot',(end[0],end[1]-.066,.080),(.153,.23,.073),'hide')
        else:oval('Crooked boot',(end[0],end[1]-.063,.07),(.080,.135,.069),'leather')
    attach('Spine',(0,0,hip),(0,-.04,sh))
    open_body=f in ('door','ladder','drum','spindle','bell','arch','twin','tower')
    if not open_body:
        tube('Tapered frame',[(0,.02,hip-.03),(0,.015,hip+.095),(0,-.006,sh-.22),(0,-.043,sh-.046),(0,-.038,sh+.018)],[(w*.58,.14),(w*.62,.153),(w*.71,.140),(w*.91,.166),(w*.51,.115)],'coat' if f not in ('purse','sheet','wing','vessel','shell') else 'flesh',16)
    else:
        for s in (-1,1):
            tube('Paired open frame',[(s*w*.38,.016,hip),(s*w*.59,.043,(hip+sh)/2),(s*w*.77,0,sh)],[(.068,.092),(.059,.071),(.081,.096)],'horn' if f in ('bell','arch','ladder') else 'flesh')
    hands={}
    for s in (-1,1):
        a=(s*w*.82,-.02,sh-.009);k=(s*(w+.098),-.064,sh-.224);b=(s*(w+.112),-.13,sh-.453)
        if f in ('wing','sheet','moth'):k=(s*(w+.249),-.032,sh+.095);b=(s*(w+.33),-.092,sh-.123)
        if f=='arch':a=(s*.46,.037,.86);k=(s*.60,-.22,.58);b=(s*.61,-.38,.057)
        if f=='insect':k=(s*.43,-.24,.87);b=(s*.64,-.42,.079)
        if f=='eel':b=(s*.065,-.20,.77)
        if f=='twin' and s==1:k=(.42,-.05,1.12);b=(.52,-.13,.75)
        tag=str(s);attach('Arm.'+tag,a,k,'Spine')
        tube('Upper arm',[a,Vector(a).lerp(Vector(k),.27),k],[.086,.087,.052],'flesh' if f in ('purse','insect','drum','arch','wing') else 'coat',12)
        attach('Forearm.'+tag,k,b,'Arm.'+tag)
        tube('Forearm',[k,Vector(k).lerp(Vector(b),.36),b],[.054,.061,.033],'flesh',12)
        attach('Hand.'+tag,b,(b[0],b[1]-.05,b[2]-.08),'Forearm.'+tag)
        if f=='purse':
            oval('Sealed purse of skin',(b[0],b[1],b[2]-.04),(.13,.071,.128),'flesh')
            line('Puckered seam',[(b[0]-.083,b[1]-.057,b[2]-.067),(b[0],b[1]-.076,b[2]-.081),(b[0]+.078,b[1]-.058,b[2]-.059)],.013,'rust')
            for j in range(4):ring('Coin impression',(b[0]+.061*cos(j*1.7),b[1]-.059,b[2]-.024+.054*sin(j*1.7)),.027,.027,'belly',.006)
        else:
            oval('Bent palm',b,(.050,.054,.058),'flesh')
            for j in range(4):
                t=(j-1.5)*.021;p=(b[0]+t,b[1]-.019,b[2]-.025);q=(b[0]+t*1.15,b[1]-.077,b[2]-.104)
                tube('Tapered finger',[p,(q[0],p[1]-.025,p[2]-.042),q],[.015,.013,.007],'flesh')
                if f=='insect':oval('Nail tooth',q,(.012,.015,.017),'fang')
        hands[s]=b
    head=(0,-.083,sh+.146)
    if f in ('door','tower','drum','arch'):head=(0,-.093,sh-.145 if f!='arch' else .54)
    if f=='door':head=(0,-.190,sh-.123)
    if f=='tower':head=(0,-.172,sh-.107)
    if f=='wing':head=(.093,-.079,sh+.13)
    if f=='bell':head=(0,-.055,sh+.035)
    if f=='ladder':head=(0,-.074,sh+.49)
    if f=='eel':head=(.20,-.31,sh+.45)
    if f=='twin':head=(-.16,-.068,sh+.166)
    if f=='insect':head=(0,-.270,sh+.039)
    if f=='carrier':head=(0,-.245,sh+.064)
    attach('Head',(head[0],head[1],head[2]-.13),head,'Spine')
    if f not in ('door','tower','drum','arch','bell','ladder','eel'):
        tube('Neck',[(head[0]*.56,-.024,sh-.015),(head[0],head[1],head[2]-.083)],[.084,.065],'flesh')
    moved_face(head,.62 if f in ('door','tower','drum','ladder','arch') else .91,i,f=='bell')
    # Covers and tendons run across the bearing points instead of terminating squarely.
    for side in (-1,1):
        arm='Arm.'+str(side);a,k,_=bones[arm];attach(arm,a,k,'Spine')
        oval('Shoulder cap',a,(.093,.089,.087),'flesh' if f not in ('tower','carrier','ladder','bell') else 'coat')
        arm='Forearm.'+str(side);k,b,_=bones[arm];attach(arm,k,b,'Arm.'+str(side))
        oval('Articulated elbow',k,(.059,.060,.058),'flesh')
        if f not in ('insect','arch'):
            line('Forearm tendon',[k+Vector((side*.039,-.019,0)),k.lerp(b,.38)+Vector((side*.054,-.027,0)),b+Vector((side*.023,-.014,.008))],.007,'belly')
    def ctrl(name,p,q):attach(name,p,q,'Spine')
    def rib(name,ps,rad=.024,mat='horn'):line(name,ps,rad,mat)
    if f=='door':
        for s in (-1,1):
            x=s*.206;ctrl('Shutter.'+str(s),(x,-.091,hip+.044),(x,-.107,sh-.015))
            for k in range(7):
                h=hip+.07+.077*k
                wood=[(s*.203,-.117,h),(s*.181,-.159,h),(s*.109,-.246,h)]
                tube('Half-open hinged shutter',wood,[(.026,.033),(.029,.035),(.019,.029)],'oak',4)
                oval('Hinge',(x,-.14,h),(.023,.04,.028),'iron')
    elif f=='eel':
        ctrl('Crooked neck',(0,-.027,sh-.032),head)
        ps=[(0,-.026,sh-.04),(-.105,-.078,sh+.07),(-.058,-.13,sh+.21),(.095,-.19,sh+.34),head]
        tube('Lengthened neck',ps,[.13,.102,.085,.073,.068],'flesh',14)
        for s in (-1,1):
            p=(.115+s*.055,-.22,sh+.34);ctrl('Auditory fin.'+str(s),p,(p[0]+s*.144,p[1],p[2]+.09))
            membrane('Blind outer ear',p,[p,(p[0]+s*.13,p[1]+.013,p[2]+.17),(p[0]+s*.19,p[1]+.065,p[2]+.138),(p[0]+s*.16,p[1]+.11,p[2]-.03),p],'belly')
    elif f=='insect':
        for s in (-1,1):
            a=(s*.148,.018,.68);k=(s*.47,.045,.90);b=(s*.70,.029,.036);ctrl('Middle knuckle.'+str(s),a,k)
            tube('Middle knuckled limb',[a,k,b],[.066,.049,.013],'flesh');oval('Exposed knuckle',k,(.066,.056,.062),'horn')
    elif f=='tower':
        for s in (-1,1):
            p=(s*.28,.018,sh-.36);q=(s*.29,-.004,sh+.34);ctrl('Raised shoulder.'+str(s),p,q)
            tube('Stacked shoulder column',[p,(s*.32,.015,sh-.04),q],[.15,.149,.079],'flesh')
            for j in range(4):
                z=sh-.10+j*.090;oval('Shoulder eyelid',(s*.31,-.105,z),(.074,.043,.037),'pale')
                rib('Lid seam',[(s*.31-.057,-.144,z),(s*.31,-.150,z-.008),(s*.31+.056,-.143,z)],.005,'umber')
    elif f=='carrier':
        p=(0,.145,sh-.135);ctrl('Scapular cradle',p,(0,.32,sh+.11))
        for j in range(8):
            x=(j-3.5)*.066
            rib('Rocking rib',[(x,.095,sh+.075),(x,.14,sh-.028),(x,.25,sh-.081),(x,.35,sh-.016),(x,.41,sh+.16)],.024)
        for y,z in ((.095,sh+.07),(.41,sh+.16)):rib('Cradle rim',[(-.25,y,z),(.25,y,z)],.026)
    elif f in ('wing','moth','sheet'):
        for s in (-1,1):
            a=(s*.092,.054,sh-.06);tip=(s*(.66 if f!='sheet' else .74),.076,sh+(.235 if f=='moth' else .10));ctrl('Membrane.'+str(s),a,tip)
            edge=[a,(s*w,.048,sh+.125),tip,(tip[0]+s*.047,.18,sh-.16),(s*.54,.22,hip-.06),(s*.30,.19,hip-.22),(s*.11,.069,hip+.016),a]
            membrane('Skin sheet',a,edge,'belly' if f!='moth' else 'pale',.055)
            for j in (2,3,4,5):rib('Web strut',[a,Vector(a).lerp(Vector(edge[j]),.53)+Vector((0,.015,.032)),edge[j]],.013,'flesh')
            if f=='sheet':
                for j in range(3):oval('Body pressing through sheet',(s*(.24+.092*j),.107,sh-.09-.14*j),(.062,.058,.089),'flesh')
            if f=='moth':
                attach('Head',head,(head[0],head[1],head[2]+.09),'Spine')
                rib('Sensory filament',[(s*.049,-.19,head[2]+.014),(s*.089,-.28,head[2]+.19),(s*.21,-.24,head[2]+.33)],.009,'horn')
    elif f=='mouth':
        ctrl('Nested jaws',(0,-.168,sh+.02),(0,-.21,sh-.20))
        for j in range(3):
            y=-.18-.032*j;z=sh+.004-.041*j
            oval('Mouth recess',(0,y+.013,z),(.107-.020*j,.033,.14-.021*j),'eye')
            ring('Parted lips',(0,y-.011,z),.107-.020*j,.141-.021*j,'rust',.016)
            for k in range(8):
                a=k*pi/4;claw('Inner tooth',((.096-.02*j)*cos(a),y-.015,z+(.122-.021*j)*sin(a)),((.077-.02*j)*cos(a),y-.024,z+(.095-.021*j)*sin(a)),.011)
    elif f=='ladder':
        ctrl('Rail neck',(0,.02,hip+.06),head)
        for s in (-1,1):tube('Trembling rail',[(s*.13,.05,hip+.04),(s*.113,.012,sh+.16),(s*.062,-.01,head[2]-.083)],[.047,.035,.031],'horn')
        for k in range(9):
            t=k/9;z=hip+.114+t*(head[2]-hip-.22);ww=.131-.060*t
            rib('Finger rung',[(-ww,.014,z),(-.019,-.024,z-.011),(.029,-.032,z+.013),(ww,.014,z+.015)],.017,'flesh')
    elif f=='vessel':
        p=(.029,-.135,hip+.15);ctrl('Breathing vessel',p,(.12,-.27,sh-.013))
        oval('Distended black vessel',p,(.238,.233,.266),'slate')
        tube('Narrow spout',[(.12,-.212,hip+.22),(.185,-.27,hip+.36),(.13,-.32,hip+.47)],[.083,.057,.035],'slate')
        for k in range(5):
            j=k*.91;rib('Porcelain crack',[(.029+.16*cos(j),-.30,hip+.20+.13*sin(j)),(.029+.12*cos(j+.21),-.341,hip+.18+.11*sin(j+.21)),(.03+.065*cos(j),-.354,hip+.11+.088*sin(j))],.005,'pale')
    elif f=='root':
        ctrl('Waist boots',(0,.078,hip),(0,.18,hip-.14))
        for s in (-1,1):
            rib('Boot cord',[(s*.14,.018,hip+.053),(s*.24,.094,hip-.076)],.013,'leather')
            oval('Empty boot',(s*.25,.111,hip-.123),(.067,.114,.084),'leather')
    elif f=='drum':
        for s in (-1,1):
            a=(s*.17,-.015,sh-.10);ctrl('Rib drum.'+str(s),a,(s*.37,-.096,sh-.04));p=(s*.30,-.083,sh-.099)
            oval('Stretched membrane',p,(.199,.071,.230),'pale');ring('Rib rim',(p[0],p[1]-.010,p[2]),.198,.230,'horn',.031)
    elif f=='spindle':
        ctrl('Spindle',(0,.014,hip+.014),(0,-.02,sh+.015))
        for s in (-1,1):
            ps=[]
            for j in range(21):
                t=j/20;a=t*pi+s*pi/2;ps.append((.117*cos(a),.094*sin(a),hip+.016+(sh-hip)*t))
            rib('Wound flesh rail',ps,.039,'flesh')
            for j in range(5):
                rib('Slack jaw fibre',[(s*.08,-.093,head[2]-.09-.010*j),(s*.20,-.072,sh-.18-.02*j),(s*(w+.095),-.063,sh-.22+.014*j)],.005,'pale')
    elif f=='twin':
        ctrl('Second torso',(.058,0,hip+.014),(.25,-.012,sh-.03))
        tube('Smaller second torso',[(.058,0,hip+.014),(.17,.012,sh-.21),(.24,-.033,sh-.03)],[.097,.102,.061],'flesh')
        moved_face((.241,-.054,sh+.057),.61,i+2)
        ctrl('First torso',(-.09,.01,hip+.017),(-.16,-.017,sh))
        tube('Older torso',[(-.09,.01,hip+.017),(-.16,.026,sh-.20),(-.16,-.04,sh+.035)],[.106,.14,.076],'coat')
    elif f=='bell':
        ctrl('Bone arch',(0,.055,sh-.10),(0,.033,sh+.36))
        rib('Suspension arch',[(-.32,.017,sh-.10),(-.29,.024,sh+.17),(-.17,.010,sh+.31),(0,.012,sh+.37),(.18,.017,sh+.31),(.29,.02,sh+.17),(.32,.02,sh-.10)],.050)
        rib('Occipital suspension',[(0,.01,sh+.33),(0,-.045,head[2]+.09)],.025,'flesh')
        tube('Cartilage clapper',[(0,-.125,head[2]-.035),(0,-.14,head[2]-.14),(.023,-.15,head[2]-.22)],[.024,.035,.017],'belly')
    elif f=='shell':
        ctrl('Scallop face',head,(0,-.208,head[2]+.11))
        for j in range(11):
            t=(j-5)/5;a=(0,-.16,head[2]-.11);b=(t*.19,-.18-.034*(1-abs(t)),head[2]+.14-.093*abs(t))
            blade('Scallop lamella',a,b,.051,'horn')
    elif f=='filter':
        ctrl('Baleen',(0,-.164,head[2]-.083),(0,-.20,sh-.24))
        for j in range(15):
            x=(j-7)*.012;blade('Baleen tine',(x,-.157,head[2]-.069),(x*1.30,-.218,sh-.18-.07*cos(j*.48)),.010,'fang')
        for k in range(7):
            x=(k-3)*.051;rib('Sternal trough',[(x,-.12,sh-.28),(x,-.23,sh-.29),(x,-.28,sh-.215)],.029,'horn')
    elif f=='arch':
        ctrl('Fused arch',(0,0,.76),(0,0,.99))
        rib('Fused broad span',[(-.55,-.033,.64),(-.43,.014,.84),(-.23,.021,.963),(0,.016,.99),(.25,.019,.955),(.44,.018,.84),(.55,-.022,.64)],.078)
        rib('Hanging cord',[(0,.016,.944),(0,-.066,.63)],.041,'flesh')
base_palette=dict(palette)
pigments={'red':(.31,.076,.050),'brick':(.30,.111,.071),'blue':(.066,.135,.223),'indigo':(.072,.077,.192),'violet':(.167,.095,.196),'purple':(.171,.082,.157),'plum':(.20,.083,.141),'green':(.095,.19,.105),'moss':(.12,.161,.082),'olive':(.175,.175,.093),'black':(.046,.043,.045),'white':(.52,.49,.39),'grey':(.208,.211,.205),'gray':(.208,.211,.205),'ochre':(.37,.215,.073),'yellow':(.46,.318,.083),'saffron':(.54,.32,.07),'russet':(.291,.116,.058),'orange':(.47,.186,.061),'teal':(.067,.204,.185),'cobalt':(.053,.119,.266),'sand':(.358,.307,.195),'slate':(.14,.149,.165),'ivory':(.49,.45,.33),'navy':(.046,.074,.126),'burgundy':(.207,.061,.073),'scarlet':(.387,.061,.045),'rust':(.327,.125,.059),'crimson':(.30,.052,.073),'brown':(.184,.116,.077),'cream':(.49,.43,.32)}
def add_palettes(record,group):
    palette.update(base_palette);look=record['look'].lower()
    hits=sorted((look.index(word),word) for word in pigments if word in look)
    rr=random.Random(record['id']);p=rr.random()
    if group=='mutants':
        palette.update(flesh=(.307+.063*p,.22+.021*p,.185+.041*p),coat=(.116+.030*p,.124+.016*p,.117+.021*p),belly=(.362,.30,.245),hair=(.105,.092,.073))
    elif group=='people':
        palette['coat']=pigments[hits[0][1]] if hits else [(.21,.156,.105),(.131,.187,.178),(.205,.176,.121),(.137,.163,.180)][record['variant']%4]
        palette['cloth']=pigments[hits[-1][1]] if len(hits)>1 else tuple(min(.6,x*1.35+.032) for x in palette['coat'])
        palette['flesh']=(.19+.31*p,.099+.25*p,.058+.188*p)
        palette['hair']=(.035+.14*p,.028+.09*p,.022+.056*p)
    else:
        palette['hide']=pigments[hits[0][1]] if hits else (.154+.10*p,.116+.06*p,.091+.044*p)
        palette['belly']=pigments[hits[-1][1]] if len(hits)>1 else tuple(min(.6,x*1.28+.064) for x in palette['hide'])
        palette['feather']=palette['hide']
def design(record,group,i):
    add_palettes(record,group)
    if group=='mutants':mutant(record,i)
    elif group=='people':person_design(record,i)
    else:enemy_design(record,i)
def main():
    global source_signature
    source_signature=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    filters=[a for a in args[1:] if not a.startswith('--')]
    for group in ('mutants','people','enemies'):
        if any('--'+g in args for g in ('mutants','people','enemies')) and '--'+group not in args:continue
        for i,r in enumerate(roster[group]):
            if not filters or r['id'] in filters or r['region'] in filters:build(r,group,i)



# Individual implement assignments follow the ten named offices of each canonical region.
people_tools="""
peel window seedbox brushes paddle lettercase pumpkey scale falcon hod
surveyor chisels spade waterhorn woolcomb hub roots square leads measurefork
eelspit scoop sleepingmat glassrack spool cane cattail peatblade bonecombs sewingframe
faceshield rake mould wiredpot tilepanel oilhorn flasks wedge thermometer pannier
press tray pipes herbknife cramp slates curtain mapcase ropebelt rubbings
ampoules sandals canopy sketchbook condenser chimes forkline scion dial staffs
bowdrill screen trumpet hoops pan rolls pulley sail mirror sieve
keytags mallets flags beads shears atomizer prints plank satchel cablereel
diviner skillet pins chalkboard basket corkcup panes tongs hammer ribbons
last wheel scrubstone bells urn wool rack flutes pincushion roller""".split()
toolspec={
'peel':'oar','window':'frame','seedbox':'box','brushes':'brush','paddle':'oar','lettercase':'case','pumpkey':'fork','scale':'basket','falcon':'glove','hod':'basket',
'surveyor':'staff','chisels':'chisel','spade':'spade','waterhorn':'horn','woolcomb':'comb','hub':'wheel','roots':'basket','square':'square','leads':'coil','measurefork':'fork',
'eelspit':'fork','scoop':'ladle','sleepingmat':'mat','glassrack':'vials','spool':'spool','cane':'cane','cattail':'lamp','peatblade':'knife','bonecombs':'comb','sewingframe':'frame',
'faceshield':'shield','rake':'rake','mould':'box','wiredpot':'pot','tilepanel':'tiles','oilhorn':'horn','flasks':'vials','wedge':'chisel','thermometer':'case','pannier':'pack',
'press':'board','tray':'basket','pipes':'pipes','herbknife':'sickle','cramp':'pliers','slates':'tiles','curtain':'hoop','mapcase':'roll','ropebelt':'coil','rubbings':'roll',
'ampoules':'vials','sandals':'sandals','canopy':'canopy','sketchbook':'book','condenser':'spiral','chimes':'chimes','forkline':'fork','scion':'plant','dial':'dial','staffs':'staff',
'bowdrill':'bow','screen':'frame','trumpet':'horn','hoops':'hoop','pan':'pan','rolls':'roll','pulley':'wheel','sail':'mat','mirror':'lens','sieve':'sieve',
'keytags':'key','mallets':'hammer','flags':'flags','beads':'beads','shears':'shears','atomizer':'flask','prints':'map','plank':'board','satchel':'pack','cablereel':'spool',
'diviner':'diviner','skillet':'pan','pins':'pins','chalkboard':'board','basket':'basket','corkcup':'bowl','panes':'tiles','tongs':'tongs','hammer':'hammer','ribbons':'flags',
'last':'cane','wheel':'wheel','scrubstone':'brick','bells':'bells','urn':'kettle','wool':'bundle','rack':'frame','flutes':'pipes','pincushion':'pins','roller':'roller'}
def occupation(record,tool,p):
    shape=toolspec[tool];x,y,z=p;y-=.027
    def a(dx,dy,dz):return (x+dx,y+dy,z+dz)
    def stroke(q,rad=.012,mat='oak'):line(tool,[a(*v) for v in q],rad,mat)
    def obj(dx,dy,dz,w,d,h,mat):block(tool,a(dx,dy,dz),(w,d,h),mat)
    if shape in ('frame','tiles','flags','mat','screen','square'):
        w=.12 if tool not in ('window','sewingframe','rack') else .18;h=.19 if tool not in ('sleepingmat','plank','sail') else .28
        if shape=='square':
            stroke([(-w,0,h*.55),(-w,0,-h*.55),(w,0,-h*.55)],.017,'brass')
        else:
            stroke([(-w,0,-h*.70),(-w,0,h*.62),(w,0,h*.62),(w,0,-h*.70),(-w,0,-h*.70)],.013,'oak')
            if shape in ('mat','tiles'):
                for j in range(3):
                    for k in range(4):obj((j-1)*w*.62,0,(k-1.5)*h*.30,w*.59,.022,h*.28,'cloth' if shape=='mat' else 'glass' if tool=='tilepanel' else 'slate')
            elif shape=='flags':
                for j in range(4):
                    t=(j-1.5)*.051;blade('Cloth pennant',a(t,0,h*.52),a(t+.027,.02,-h*(.12+.14*(j%2))),.037,'cloth' if j%2 else 'coat')
            else:
                for q in (-1,1):
                    stroke([(q*w,0,0),(0,0,h*.25),(q*w,0,h*.61)],.008,'oak')
                if tool=='window':stroke([(0,.004,-h*.70),(0,.004,h*.62)],.012,'iron')
    elif shape in ('vials','pipes','chimes','pins'):
        n={'vials':4,'pipes':7,'chimes':5,'pins':9}[shape]
        obj(0,0,-.045,.19,.049,.049,'leather')
        for j in range(n):
            xx=(j-(n-1)/2)*(.18/n);hh=.092+.014*(j%4)
            tube('Pipe or vial',[a(xx,0,-.089),a(xx,0,-.043),a(xx,0,hh)],[.012 if shape=='pins' else .021,.011 if shape=='pins' else .021,.005 if shape=='pins' else .014],'glass' if shape=='vials' else 'iron' if shape=='pins' else 'brass',9)
            if shape in ('vials','pins'):oval('Stopper or pin head',a(xx,0,hh),(.012,.012,.014),'oak' if shape=='vials' else 'coat')
    elif shape in ('hoop','spiral','bow','diviner','comb','dial'):
        if shape=='hoop':
            ring('Embroidery frame',a(0,0,.037),.128,.145,'oak',.016)
            if tool=='hoops':ring('Second willow hoop',a(.040,.023,.019),.104,.124,'oak',.013)
            else:membrane('Burnt curtain',a(-.069,0,.132),[a(-.072,0,.11),a(.077,0,.12),a(.11,.013,-.042),a(.020,.02,-.08),a(-.055,0,-.029)],'cloth',.012)
        elif shape=='spiral':
            pts=[a(.055*cos(j*.36),.04*sin(j*.36),-.085+.004*j) for j in range(65)];line('Copper coil',pts,.009,'brass')
        elif shape=='bow':
            stroke([(-.11,0,-.09),(-.016,-.018,.078),(.086,0,.12)],.016)
            stroke([(-.11,0,-.09),(.086,0,.12)],.005,'linen');stroke([(0,-.010,-.15),(0,-.010,.085)],.013)
        elif shape=='diviner':
            for s in (-1,1):stroke([(0,0,-.12),(0,0,.034),(s*.119,0,.171)],.015,'pale')
        elif shape=='dial':
            oval('Stone dial',a(0,0,.048),(.127,.047,.13),'slate')
            blade('Gnomon',a(0,-.031,.04),a(.05,-.115,.132),.018,'horn')
        else:
            obj(0,0,.025,.194,.026,.029,'horn')
            for k in range(10):stroke([((k-4.5)*.018,0,.026),((k-4.5)*.018,0,.116)],.005,'horn')
    elif shape in ('canopy','plant','glove','beads','bells','pan','sandals','roller','shield'):
        if shape=='canopy':
            stroke([(0,0,-.19),(0,0,.62)],.014)
            top=a(0,0,.72);edge=[a(.42*cos(j*pi/8),.38*sin(j*pi/8),.54+.018*cos(2*j)) for j in range(17)]
            membrane('Folding canvas canopy',top,edge,'coat',.038)
            for q in edge[::2]:line('Umbrella rib',[top,q],.009,'oak')
        elif shape=='plant':
            implement(p,'basket')
            tube('Cactus scion',[a(0,0,-.19),a(0,0,-.077),a(.019,0,.025)],[.043,.052,.031],'verdigris',9)
        elif shape=='glove':
            oval('Split gauntlet',p,(.070,.050,.083),'leather')
            for j in range(3):blade('Finger stall',a((j-1)*.034,0,.015),a((j-1)*.041,-.048,.102),.021,'leather')
        elif shape in ('beads','bells'):
            pts=[a((j-4)*.032,.013*sin(j*pi/8),-.035-.05*sin(j*pi/8)) for j in range(9)];line('Suspension cord',pts,.007,'linen')
            for j,t in enumerate(pts):
                if shape=='beads':oval('Singing bead',t,(.017,.018,.019),'brass')
                elif j%2==0:tube('Pack bell',[Vector(t)-Vector((0,0,.053)),t],[.033,.013],'brass')
        elif shape=='pan':
            stroke([(0,0,-.14),(0,0,.091)],.015,'oak');oval('Skillet body',a(0,0,.155),(.105,.035,.104),'iron')
        elif shape=='sandals':
            for s in (-1,1):
                oval('Sandal sole',a(s*.048,0,-.047),(.042,.025,.11),'leather')
                stroke([(s*.048-.032,-.021,-.049),(s*.048+.032,-.021,.002)],.010,'linen')
        elif shape=='shield':
            mesh('Raised face shield',[a(-.091,0,-.01),a(.091,0,-.01),a(.074,.006,.145),a(-.074,.006,.145)],[(0,1,2,3)],'glass')
            stroke([(-.092,0,.13),(.092,0,.13)],.016,'iron')
        elif shape=='roller':
            stroke([(0,0,-.16),(0,0,0),(.11,0,.038),(.11,0,.14)],.013,'iron')
            tube('Stencil roller',[a(-.10,0,.13),a(.10,0,.13)],[.046,.046],'cloth')
    else:
        implement(p,shape)
    if tool in ('seedbox','lettercase','pannier','hod','satchel','rack'):
        for j in range(3):stroke([(-.083,0,-.044*j),(.083,0,-.044*j)],.009,'brass' if tool=='lettercase' else 'leather')
    if tool in ('chisels','staffs','brushes','mallets','rolls'):
        for j in (1,2) if tool not in ('mallets',) else (1,):
            dx=.035*j
            tube('Bundled spare shaft',[a(dx,.015,-.13),a(dx,.015,.17+.11*j)],[.011,.014],'oak')
    if tool in ('peel','paddle'):
        oval('Paddle head',a(0,0,.61),(.126,.025,.142),'iron' if tool=='peel' else 'oak')
def person_design(record,i):
    look=record['look'].lower();r=record.copy()
    default=('tunic','jacket','vest','coat','apron','wrap','vest','jacket','coat','tunic')[r['variant']]
    style=next((style for words,style in [('apron bib','apron'),('cloak cape poncho shawl','cloak'),('skirt','dress'),('coat slicker smock','coat'),('vest waistcoat doublet','vest'),('jacket','jacket'),('wrap','wrap'),('tunic','tunic')] if any(w in look for w in words.split())),default)
    if 'shaved' in look:r['hat']='bare'
    elif 'hood' in look or 'cowl' in look:r['hat']='hood'
    elif 'scarf' in look or 'headwrap' in look or 'head cloth' in look or 'headcloth' in look:r['hat']='cloth'
    elif 'hat' in look:r['hat']='brim'
    elif 'cap' in look:r['hat']='cap'
    else:r['hat']=('bare','bare','beret','cloth','bare','cap','bare')[(i+r['variant'])%7]
    hands=body(r,i,style);tool=people_tools[i]
    attach('Implement',hands[1],Vector(hands[1])+Vector((0,0,.16)),'Hand.1');occupation(r,tool,hands[1])
    if any(word in look for word in ('spectacles','goggles','face wrap','mesh veil','eyebrows','braids','curls','ear trumpet')):
        head=bones['Head'][1];headz=head.z-.125
        attach('Head',bones['Head'][0],head,'Spine')
        if any(w in look for w in ('spectacles','goggles')):
            for s in (-1,1):ring('Spectacle rim',(s*.053,-.15,headz+.020),.040,.029,'iron',.007)
            line('Bridge',[(-.019,-.153,headz+.019),(.019,-.153,headz+.019)],.006,'iron')
        elif 'braids'in look:
            for s in (-1,1):tube('Pale braid',[(s*.095,0,headz+.061),(s*.13,.04,headz-.03),(s*.13,.053,headz-.19)],[.028,.023,.009],'pale')
        elif 'veil'in look or 'wrap'in look:
            mesh('Face cloth',[(-.108,-.112,headz-.005),(.108,-.112,headz-.005),(.080,-.12,headz-.12),(-.079,-.12,headz-.12)],[(0,1,2,3)],'cloth')
    if any(w in look for w in ('pack','harness','pannier','sling','back brace','strapped','cross-body')):
        p=bones['Spine'][0];top=bones['Spine'][1];attach('Pack',(0,.117,top.z-.14),(0,.22,top.z-.31),'Spine')
        center=(0,.172,(p.z+top.z)/2+.036);block('Working pack',center,(.245,.114,.265),'leather')
        for s in (-1,1):line('Harness strap',[(s*.085,.225,center[2]-.09),(s*.109,.18,top.z-.09),(s*.118,-.065,top.z-.018)],.016,'leather')


enemy_keys="""
embernose slats smokegrate crusthorn rooftile forkedtail sparks brasscollar stovechest eyespots
hammerfeet mossclaws stonetines mudribs gravelstinger fencequills nestcrop nailstud mudcurtains roots
strawjaw lanternabdomen bucketshell grassfrill bellthroat reedsail hookbill finfork peatflowers lanternfeelers
lavaplates smokestack hammerantenna ribflutes sting glassefin scooparm bowlback hotmouth ashmask
paperruff airribs pipes waxseals parchment tileflank silverear pagewings railhorns threadbands
crystaltines flaskback arrowcrown mica dustyfrill podtail wickercups gnomon foamruff watersacs
shellspur satinveil woodfin augerteeth paddlejaw kelpmantle pebbleplate inkfins greencone shellteeth
ropetail chainstones wicknose linkclaws sailhood tarthroat webfoot pulley fogthroats ironmandible
barstripes copperfeet brickarch ironjaw greenveil buttoneyes throatvein amberfingers redauger floodchain
singleantler ironhub hookclaws chalkpost spiralhorn ribbons awningwings burr gravelwings rustpaws""".split()
def floating_bell(rec,kind):
    v=rec['variant'];w=.38+.075*(v%3);h=.93 if kind=='jellyfish' else 1.30
    attach('Root',(0,0,h-.13),(0,0,h+.12))
    if kind=='jellyfish':
        dome('Inverted bell',(0,0,h-.082),(w,w*.83,.277),'belly')
        ring('Muscular lip',(0,0,h-.065),w,w*.83,'hide',.025,'xy')
    else:
        # Hollow hood: open front, scarf-like trailing torso and a ragged lower edge.
        vs=[];fs=[]
        for j,(zz,ww,dd) in enumerate([(h-.32,.27,.18),(h-.091,.214,.157),(h+.16,.178,.148),(h+.25,.101,.097),(h+.27,.035,.024)]):
            for k in range(24):
                aa=-pi*.32+1.62*pi*k/23
                vs.append((ww*cos(aa),dd*sin(aa),zz+.024*cos(3*aa)))
                if j and k:ix=len(vs)-1;fs.append((ix-25,ix-24,ix,ix-1))
        mesh('Empty shroud hood',vs,fs,'cloth')
        garment('Flowing shroud',[(.31,.25,.14),(.55,.18,.13),(.81,.21,.13),(h-.20,.29,.17),(h-.11,.12,.088)],12,'coat',v,True)
    for j in range(12 if kind=='jellyfish' else 8):
        aa=2*pi*j/(12 if kind=='jellyfish' else 8);ww=w*.85 if kind=='jellyfish' else .19
        st=(ww*cos(aa),ww*.80*sin(aa),h-.073 if kind=='jellyfish' else .55)
        tip=(st[0]+.12*sin(aa+2),st[1]+.12*cos(aa+1),.10+.087*(j%4))
        mid=Vector(st).lerp(Vector(tip),.45)+Vector((.06*sin(aa),.06*cos(aa),0))
        attach('Tendril.'+str(j),st,mid)
        tube('Tendril or flying rag',[st,mid,Vector(st).lerp(Vector(tip),.74)+Vector((-.06*cos(aa),.04*sin(aa),0)),tip],[.026 if kind=='jellyfish' else (.047,.021),.032,.017,.004],'belly' if j%3 else 'hide',7)
    return (0,0,h+.12 if kind=='jellyfish' else h-.12),w,.49
def enemy_detail(r,i,anchor,w,l):
    key=enemy_keys[i];v=r['variant'];kind=r['form']
    x,y,z=anchor
    def use(name):
        global current_joint
        if name in bones:current_joint=name
        else:current_joint='Root'
    def zone(name='Head'):
        use(name);a,b,_=bones[current_joint];return b.copy()
    # A named feature alters the anatomical area specified in the field description.
    head=zone('Head')
    if kind in ('boar','rat','lizard','hound','hare','badger','stag','wolf','fox','crocodile','toad','otter','ram','cat'):
        head=(bones.get('Head',bones['Root'])[0]+bones.get('Head',bones['Root'])[1])*.5
    def crest(shape):growths(r,anchor,w,l,shape)
    if key in ('slats','rooftile','lavaplates','tileflank','pebbleplate','redauger','crusthorn','burr','fencequills','glassefin','mossclaws','peatflowers','woodfin','paperruff','mudcurtains','kelpmantle','foamruff','roots','mudribs','throatvein','threadbands','barstripes','ribbons','ashmask','sparks','copperfeet','gravelwings','waxseals','awningwings','strawjaw'):
        shape={'slats':'plates','rooftile':'plates','lavaplates':'plates','tileflank':'plates','pebbleplate':'scales','redauger':'plates','crusthorn':'thorn','burr':'spike','fencequills':'quill','glassefin':'crystal','mossclaws':'moss','peatflowers':'flower','woodfin':'bone','paperruff':'rag','mudcurtains':'rag','kelpmantle':'reed','foamruff':'mane','roots':'rope','mudribs':'bone','throatvein':'vein','threadbands':'band','barstripes':'scar','ribbons':'rag','ashmask':'brand','sparks':'scar','copperfeet':'scales','gravelwings':'plates','waxseals':'brand','awningwings':'feather','strawjaw':'reed'}[key];crest(shape)
    elif key in ('ironhub','pulley','flaskback','bowlback','bucketshell','wickercups','stovechest','brickarch','chalkpost','reedssail','reedsail','greencone'):
        use('Root')
        if key in ('ironhub','pulley'):
            ctr=(x,y,z+.045);ring('Exposed hub',ctr,.175,.17,'iron',.032)
            for j in range(8):line('Cast spoke',[ctr,(x+.16*cos(j*pi/4),y,z+.045+.16*sin(j*pi/4))],.010,'iron')
        elif key in ('bucketshell','bowlback','flaskback','greencone'):
            if key=='greencone':
                tube('Ribbed glass cone',[(x,y,.29),(x,y,.51),(x+.08,y+.08,.95)],[(.32,.39),(.27,.30),(.04,.039)],'glass',16)
            else:
                r0=max(.16,w*.79);mat='glass' if key=='flaskback' else 'rust' if key=='bucketshell' else 'pale'
                tube('Dorsal vessel',[(x,y,z-.061),(x,y,z+.035),(x,y,z+.15),(x,y,z+.212)],[r0*.67,r0,r0*.92,r0*.43 if key=='flaskback' else r0*.93],mat,18)
                ring('Vessel lip',(x,y,z+.215),r0*(.43 if key=='flaskback' else .93),r0*(.43 if key=='flaskback' else .93),mat,.017,'xy')
        elif key in ('reedsail','chalkpost'):
            top=(x+.04,y+.08,z+.35)
            if key=='chalkpost':block('Milestone spine',(x,y,z+.12),(.168,.116,.45),'slate')
            else:membrane('Rush sail',(x,y-.21,z),[(x,y-.2,z),top,(x,y+.32,z+.03)],'oak',.008)
            for j in range(6):line('Scribed marks',[(x-.06,y-.068,z+.017+.042*j),(x+.046,y-.068,z+.025+.042*j)],.006,'pale')
        elif key=='brickarch':
            for j in range(9):
                a=j*pi/8;block('Voussoir',(x+.262*cos(a),y-.05,z-.12+.221*sin(a)),(.094,.176,.094),'rust')
        elif key=='stovechest':
            block('Furnace breast',(x,y-.14,z-.13),(.37,.16,.27),'iron')
            for j in range(5):line('Ember slit',[(x-.116+j*.055,y-.227,z-.20),(x-.116+j*.055,y-.227,z-.093)],.010,'amber')
        else:
            for j in range(7):
                xx=(j-3)*.060;line('Wicker rib',[(xx,-.13,z-.30),(xx*.91,-.18,z-.14),(xx*.80,-.11,z+.06)],.018,'oak')
    elif key in ('gnomon','pipes','ribflutes','nailstud','stonetines','crystaltines','arrowcrown','singleantler','spiralhorn','railhorns'):
        use('Head' if key in ('stonetines','crystaltines','arrowcrown','singleantler','spiralhorn','railhorns') else 'Root')
        p=head if current_joint=='Head' else Vector(anchor)
        if key in ('pipes','ribflutes'):
            for j in range(7):
                yy=y+(j-3)*.081;hh=.067+.035*(j%4)
                for s in (-1,1):tube('Graduated hollow flute',[(x+s*w*.33,yy,z-.029),(x+s*w*.60,yy+.013,z+hh)],[.025,.019],'brass' if key=='pipes' else 'pale',10)
        elif key in ('singleantler','stonetines','crystaltines','railhorns','spiralhorn','arrowcrown'):
            for s in ((1,) if key=='singleantler' else (-1,1)):
                if key=='spiralhorn' or key=='railhorns':
                    pts=[(p.x+s*(.11+.108*sin(k*pi/16)),p.y+.12+.133*sin(k*pi/9),p.z+.13+.128*cos(k*pi/9)) for k in range(18)]
                    tube('Scrolled horn',pts,[.052*(1-k/17)+.004 for k in range(18)],'oak' if key=='railhorns' else 'horn')
                else:
                    start=(p.x+s*.08,p.y+.036,p.z+.095);tip=(p.x+s*.36,p.y+.16,p.z+.39)
                    tube('Asymmetric fork', [start,(p.x+s*.19,p.y+.09,p.z+.27),tip],[.057,.041,.007],'glass' if key=='crystaltines' else 'slate')
                    blade('Tine',(p.x+s*.19,p.y+.09,p.z+.27),(p.x+s*.27,p.y-.023,p.z+.43),.026,'horn')
        elif key=='gnomon':tube('Shadow spine',[p,p+Vector((0,.054,.36)),p+Vector((0,.18,.60))],[.089,.042,.005],'horn')
        else:
            for j in range(8):
                aa=j*pi/4;pos=(x+w*.62*cos(aa),y+l*.39*sin(aa),z-.021);oval('Coffin nail',pos,(.032,.032,.038),'pale')
    elif key in ('eyespots','silverear','smokestack','amberfingers','mica','shellteeth','sailhood','dustyfrill','grassfrill','inkfins','finfork','forkedtail','ropetail','wicknose','hookbill','paddlejaw','ironjaw','hookclaws','rustpaws','hammerfeet','webfoot','shellspur','ironmandible','buttoneyes','embernose','augerteeth','hotmouth','buttoneyes','hammerantenna','sting','scooparm','hammerantenna','linkclaws','podtail','gravelstinger'):
        if key in ('eyespots','mica','shellteeth','amberfingers','inkfins','sailhood','dustyfrill','grassfrill','finfork'):
            for s in (-1,1):
                bone='Wing.'+str(s);use(bone if bone in bones else 'Tail' if key=='finfork' else 'Head' if key in ('sailhood','grassfrill','dustyfrill') else 'Segment.6')
                if key in ('eyespots','mica','shellteeth','amberfingers'):
                    a,b,_=bones[current_joint]
                    for k in range(2 if key=='eyespots' else 6):
                        t=(.40+.18*k) if key=='eyespots' else .22+.106*k
                        c=(s*(.12+t),-.22+.09*k,.64+.16*t)
                        if key=='eyespots':
                            oval('Oily eye mark',c,(.064,.075,.015),'slate');oval('Pupil',(c[0],c[1],c[2]+.011),(.033,.037,.008),'eye')
                        elif key=='shellteeth':claw('Shell tooth',c,(c[0]+s*.057,c[1]+.071,c[2]-.025),.025)
                        else:blade('Reflective sliver',c,(c[0]+s*.124,c[1]+.045,c[2]+.023),.021,'amber' if key=='amberfingers' else 'pale')
                else:
                    a,b,_=bones[current_joint];p=a.lerp(b,.52)
                    membrane('Paired fin or frill',p,[p,p+Vector((s*.26,.025,.18)),p+Vector((s*.31,.17,.10)),p+Vector((s*.16,.28,-.022)),p+Vector((.02,.19,-.03)),p],'belly',.031)
        elif key in ('forkedtail','ropetail','gravelstinger','podtail','sting'):
            tail=next((n for n in reversed(bones) if n=='Tail' or n.startswith('Tail.')),'Root');p=zone(tail)
            if key in ('gravelstinger','podtail','sting'):blade('Terminal pod',p,p+Vector((.03,-.17,-.079)),.063 if key=='podtail' else .035,'horn' if key!='sting' else 'slate')
            else:
                for j in range(2 if key=='forkedtail' else 8):
                    tip=p+Vector(((j-(.5 if key=='forkedtail' else 3.5))*.085,.23,.064*cos(j)))
                    blade('Trailing tail fibre',p,tip,.046 if key=='forkedtail' else .009,'feather' if key=='forkedtail' else 'oak')
        elif key in ('hookclaws','rustpaws','hammerfeet','shellspur','webfoot','scooparm','linkclaws'):
            for s in (-1,1):
                keys=['Fore.'+str(s)+'.Foot','Leg.'+str(s)+'.0','Palp.'+str(s),'Hand.'+str(s)]
                nm=next((k for k in keys if k in bones),'Root');p=zone(nm)
                if key in ('hookclaws','rustpaws','shellspur'):
                    for j in range(1 if key=='shellspur' else 3):
                        q=p+Vector(((j-1)*.033,0,0));claw('Curved claw',q,q+Vector((s*.024,-.14,-.01)),.032)
                elif key=='linkclaws':
                    for j in range(3):ring('Pincer link',tuple(p+Vector((s*.018*j,-.047*j,.021*j))),.039,.047,'iron',.010)
                else:oval('Enlarged extremity',p,(.123,.160 if key!='hammerfeet' else .084,.037 if key=='webfoot' else .062),'iron' if key=='scooparm' else 'horn')
        elif key in ('hotmouth','augerteeth'):
            p=zone('Head')
            for j in range(12):
                a=j*pi/6;claw('Spiral tooth',p+Vector((.10*cos(a),0,.10*sin(a))),p+Vector((.052*cos(a+.35),-.044,.052*sin(a+.35))),.016)
        else:
            use('Head');p=head
            for s in (-1,1):
                a=p+Vector((s*.072,-.047,.06))
                if key in ('smokestack','silverear','hammerantenna'):
                    tip=a+Vector((s*.082,.031,.21));tube('Auditory or sensory horn',[a,tip],[.041,.063 if key=='silverear' else .029],'iron')
                    if key=='hammerantenna':block('Hammer cap',tip,(.089,.038,.039),'slate')
                elif key in ('buttoneyes','embernose'):
                    pos=p+Vector((s*.063,-.127 if key=='embernose' else -.059,.002 if key=='embernose' else .054))
                    oval('Nostril or button',pos,(.028,.022,.025),'amber' if key=='embernose' else 'slate')
                elif key in ('wicknose','hookbill','ironjaw','ironmandible','paddlejaw'):
                    tip=a+Vector((s*.035,-.24,-.055))
                    tube('Distinct jaw tip',[a,a.lerp(tip,.65)+Vector((0,0,.034)),tip],[.057,.06 if key=='paddlejaw' else .033,.007],'iron' if key in ('ironjaw','ironmandible') else 'horn')
    else:
        # Independent structures specific to throat, abdomen, spectral body or wings.
        if key in ('lanternabdomen','lanternfeelers','greenveil','satinveil','bellthroat','watersacs','tarthroat','lanternfeelers'):
            use('Head' if key in ('bellthroat','watersacs','tarthroat') else 'Root')
            if key in ('bellthroat','watersacs','tarthroat'):
                p=head
                for s in (-1,1):
                    oval('Throat sac',(p.x+s*.103,p.y-.067,p.z-.078),(.126,.123,.112),'glass' if key=='watersacs' else 'belly')
            elif key=='lanternabdomen':
                oval('Lantern abdomen',(0,.35,.56),(.141,.181,.142),'amber')
            else:
                for j in range(8):
                    a=j*pi/4;st=(w*.75*cos(a),w*.64*sin(a),.85)
                    if key=='lanternfeelers':oval('Hanging light',(st[0]+.053*sin(a),st[1],.25+.064*(j%3)),(.024,.023,.06),'amber')
                    else:line('Fringed veil',[st,(st[0]+.05,st[1],.52),(st[0]+.09*sin(a),st[1]+.043,.20+.08*(j%3))],.011,'pale' if key=='satinveil' else 'verdigris')
        elif key in ('smokegrate','floodchain','airribs','fogthroats','chainstones','brasscollar','nestcrop'):
            use('Root')
            if key in ('smokegrate','chainstones'):
                for j in range(5):block('Grate bar' if key=='smokegrate' else 'Stone block',((j-2)*.077,-.085,.35+.025*cos(j)),(.026 if key=='smokegrate' else .102,.08,.27 if key=='smokegrate' else .107),'iron' if key=='smokegrate' else 'slate')
            elif key=='fogthroats':
                for j in range(3):ring('Throat opening',((j-1)*.088,-.128,1.22-.037*(j%2)),.048,.064,'horn',.013)
            else:
                for j in range(5):
                    yy=y-.065+.019*j;zz=z-.18+.063*j
                    ring('Collar, link or breath rib',(x,yy,zz),w*(.75+.031*j),w*(.70+.045*j),'brass' if key=='brasscollar' else 'leather' if key=='nestcrop' else 'iron' if key=='floodchain' else 'pale',.011,'xy')
        elif key in ('pagewings','parchment'):
            use('Root')
            for s in (-1,1):
                a=(s*.12,-.14,z);membrane('Folded leaf wing',a,[a,(s*.26,-.091,z+.075),(s*.47,.38,z+.039),(s*.25,.49,z-.077),a],'pale',.026)
        else:raise ValueError('Missing bespoke feature '+key)
def enemy_design(record,i):
    kind=record['form']
    typ={'badger':'mole','crocodile':'croc','toad':'frog','otter':'mole','hound':'dog','ram':'goat','tortoise':'turtle','crow':'crow','bird':'crow'}.get(kind,kind)
    if typ in ('wolf','dog','boar','rat','cat','bear','fox','goat','stag','hare','croc','lizard','frog','mole','bull','horse'):a,w,l=quadruped(record,typ)
    elif typ in ('bat','moth','wasp','fly','dragonfly','locust','ray','heron','crane','wader','crow','raven'):a,w,l=bird_or_wing(record,typ)
    elif typ in ('crab','spider','scorpion','beetle','mantis','worm','centipede','snake','eel','leech','larva','isopod'):a,w,l=arthropod(record,typ)
    elif typ in ('wraith','jellyfish'):a,w,l=floating_bell(record,typ)
    elif typ in ('turtle','snail','slug','golem'):a,w,l=carapace(record,typ)
    else:raise ValueError('Unknown form '+typ)
    if typ=='golem':
        global current_joint
        current_joint='Root'
        stack=record['id'] in ('standing_stone_walker','ballast_brawler','milepost_mimic')
        for side in (-1,1):
            key='Arm.'+str(side);current_joint=key;upper=bones[key][0]
            for j in range(3):
                pos=upper+Vector((side*.025*j,.01*j,-.041*j))
                block('Stacked stone armour',pos,(.219-.025*j,.187,.094),'slate' if stack else 'oak' if record['id'] in ('ash_ladle_golem','thirst_wicker') else 'iron')
            current_joint='Hand.'+str(side);hand=bones[current_joint][0]
            block('Block fist',hand,(.164,.16,.125),'slate' if stack else 'iron')
        current_joint='Head' 
        head=bones['Head'][1]
        if stack:
            for j in range(3):
                block('Lean marker stone',head+Vector((.019*j,.036,.031+.084*j)),(.214-.027*j,.165,.101),'slate')
        else:
            for j in range(5):
                xx=(j-2)*.040
                tube('Chimney casing',[(head.x+xx,head.y+.033,head.z+.077),(head.x+xx,head.y+.064,head.z+.19+.037*cos(j))],[.025,.023],'oak' if record['id']=='thirst_wicker' else 'iron')
    enemy_detail(record,i,a,w,l)
if __name__=='__main__':main()
