"""Build Bodil Knell's open bell tower, inverted head, sleeve-covered arms and articulated clapper.
blender -b -P bodil_knell.py -- <output directory> <concept.webp> [rear concept.webp]
"""
import hashlib
import json
import math
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--')+1:]
out, front = map(lambda s: Path(s).resolve(), args[:2])
out.mkdir(parents=True,exist_ok=True)
rear = Path(args[2]).resolve() if len(args)>2 else None
here = Path(__file__).resolve()
studio = here.parents[1]/'render-march-roster.py'
ctx = {'__name__':'studio','__file__':str(studio)}
exec(compile(studio.read_text('utf8').replace("sc.view_settings.view_transform='AgX';","sc.view_settings.exposure=-.80;sc.view_settings.view_transform='AgX';").replace('sc.cycles.samples=5','sc.cycles.samples=14'),str(studio),'exec'),ctx)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(907)
tau=math.tau
sin,cos=math.sin,math.cos
def xyz(u,y,v):
    return Vector(((u-.5)*2,y*2,(1-v)*2))
def material(name,color,metal=0,rough=.65,source=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*color,1);node.inputs['Metallic'].default_value=metal
    node.inputs['Roughness'].default_value=rough
    if source:
        texture=m.node_tree.nodes.new('ShaderNodeTexImage')
        texture.image=bpy.data.images.load(str(source),check_existing=True)
        texture.image.pack()
        m.node_tree.links.new(texture.outputs['Color'],node.inputs['Base Color'])
    return m
paint=material('Original Bodil pigments',(.28,.18,.13),source=front)
back=material('Reverse textile pigments',(.2,.12,.09),source=rear) if rear else paint
brass=material('Tarnished bell bronze',(.29,.17,.054),.82,.38)
brim=material('Polished lip of the bell',(.49,.31,.12),.76,.28)
dark=material('Oxidised chain',(.075,.048,.024),.58)
horn=material('Pitted marrow',(.29,.19,.13))
linen=material('Unbleached drawn thread',(.30,.218,.144))
red=material('Oxblood stitching',(.122,.027,.022))
hair=material('Damp brown hair',(.043,.022,.016),.08,.48)
nail=material('Keratin',(.32,.22,.15))
bones={}
parts=[]
def joint(name,a,b,parent):
    bones[name]=(xyz(*a),xyz(*b),parent)
def mesh(name,vs,fs,key,mats,uvs=None,indices=None):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    for m in mats:me.materials.append(m)
    layers=me.uv_layers.new(name='Model pigment')
    for i,p in enumerate(me.polygons):
        p.use_smooth=True
        if indices:p.material_index=indices[i]
        for li in p.loop_indices:
            j=me.loops[li].vertex_index;x,y,z=vs[j]
            layers.data[li].uv=uvs[j] if uvs else (x*.5+.5,z*.5)
    g=ob.vertex_groups.new(name=key);g.add(list(range(len(vs))),1,'REPLACE');parts.append(ob)
def stalk(name,path,widths,key,mat,steps=12):
    if len(path)>2:
        p=np.asarray(path);r=np.asarray(widths)
        nodes=np.vstack([p[0],p,p[-1]])
        curves=[];radii=[]
        for i in range(len(p)-1):
            a,b,c,d=nodes[i:i+4]
            for t in [0,.25,.5,.75]:
                curves.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
                radii.append(r[i]*(1-t)+r[i+1]*t)
        path=curves+[p[-1]];widths=radii+[r[-1]]
    pts=[xyz(*p) for p in path];vs=[];fs=[]
    for j,(p,r) in enumerate(zip(pts,widths)):
        direction=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        basis=direction.cross(Vector((0,1,0)))
        if basis.length<.01:basis=direction.cross(Vector((1,0,0)))
        basis.normalize();ortho=direction.cross(basis).normalized()
        for k in range(steps):
            a=tau*k/steps
            vs.append(p+(cos(a)*basis+sin(a)*ortho)*float(2*r))
            if j:fs.append(((j-1)*steps+k,(j-1)*steps+(k+1)%steps,j*steps+(k+1)%steps,j*steps+k))
    fs.extend([tuple(reversed(range(steps))),tuple(range(len(vs)-steps,len(vs)))])
    mesh(name,vs,fs,key,[mat])
def lathe(name,rows,key,mat,*,n=48,fold=0,rip=0,phase=0,patch=None,facial=False):
    # Rows are image-registered horizontal sections: centre X, depth, height, half-width, half-depth.
    vs=[];uv=[];fs=[];indices=[]
    for j,(u,y,v,rx,ry) in enumerate(rows):
        for k in range(n):
            a=tau*k/n
            ripple=fold*(sin(9*a+phase+v*2)+.37*sin(15*a-phase-v*4)+.21*sin(23*a+v*5))
            U=u+(rx+ripple)*sin(a);Y=y-(ry+ripple)*cos(a);V=v
            if rip and j==len(rows)-1:V+=rip*(.4*sin(7*a+phase)+.35*cos(17*a)+.25*sin(31*a))
            if facial and cos(a)>0:
                def bump(x,z,sx,sz,amount):return amount*math.exp(-((U-x)/sx)**2-((v-z)/sz)**2)*max(0,cos(a))
                Y-=bump(.517,.174,.011,.022,.014)+bump(.517,.169,.012,.011,.015)
                for x in [.490,.542]:
                    Y+=bump(x,.189,.014,.009,.011)
                    Y-=bump(x,.20,.018,.008,.006)+bump(x,.168,.018,.012,.005)
                Y-=bump(.517,.156,.016,.005,.005)+bump(.517,.15,.018,.004,.004)
            vs.append(xyz(U,Y,V))
            if patch:uv.append((patch[0]+(a/tau)*patch[2],1-(patch[1]+j/max(1,len(rows)-1)*patch[3])))
            elif cos(a)<0 and mat==paint and rear:
                uv.append((1-U,1-V))
            else:uv.append((U,1-V))
            if j:
                fs.append(((j-1)*n+k,(j-1)*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
                indices.append(int(mat==paint and rear is not None and not patch and cos(a+tau/(2*n))<0))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]);indices.extend([0,0])
    mesh(name,vs,fs,key,[mat,back],uv,indices)
joint('Root',(.5,0,.8),(.5,0,.17),None)
joint('Head',(.516,0,.058),(.516,-.002,.22),'Root')
joint('Clapper',(.518,0,.215),(.522,0,.435),'Head')
for side in [-1,1]:
    x=.5+.188*side;s=str(side)
    joint('Sleeve.'+s,(x,0,.22),(x+.025*side,-.006,.44),'Root')
    joint('Forearm.'+s,(x+.025*side,-.006,.44),(x+.035*side,-.035,.558),'Sleeve.'+s)
    joint('Hand.'+s,(x+.035*side,-.035,.558),(x+.04*side,-.04,.645),'Forearm.'+s)
    joint('Stride.'+s,(x,0,.47),(x,-.01,.82),'Root')
    joint('Foot.'+s,(x,-.01,.82),(x,-.045,.963),'Stride.'+s)
    # Layered free-hanging coats, slit on the side with a contrasting underskirt.
    for label,shift,rowscale,hem,fold in [('undertunic',.008,.91,.882,.0028),('burgundy cope',-.005,1,.815,.005),('cream sleeve',.029,.59,.561,.0039)]:
        base=x+shift*side
        size=[(.21,.039,.036),(.254,.049,.043),(.317,.060,.052),(.43,.072,.057),(.61,.080,.064),(.78,.102,.076)]
        if label=='cream sleeve':size=[(.32,.047,.049),(.368,.059,.050),(.429,.063,.057),(.475,.062,.06),(.524,.065,.06)]
        rows=[(base+(v-.23)*side*.021,-.028 if label=='cream sleeve' else .012,v,a*rowscale,b*rowscale) for v,a,b in size]
        rows.append((rows[-1][0],rows[-1][1],hem,rows[-1][3]*1.04,rows[-1][4]*1.05))
        lathe(label+' '+s,rows,'Sleeve.'+s if label=='cream sleeve' else 'Stride.'+s,paint,n=94,fold=fold,rip=.018,phase=side*2+rowscale)
    # Fingers taper through distinct knuckle bends in front of the cuffs.
    hx=x+.04*side;dep=-.071
    lathe('Dorsum and palm '+s,[(hx,dep,.545,.015,.012),(hx,dep,.57,.021,.014),(hx,dep,.592,.020,.011),(hx,dep,.61,.015,.008)],'Hand.'+s,paint)
    for finger in range(5):
        dx=(finger-2)*.0074;vv=[.622,.636,.643,.639,.626][finger]
        a=(hx+dx,dep,.591 if finger else .578);b=(hx+dx*1.16,dep-.007,.612 if finger else .591)
        c=(hx+dx*1.27,dep-.010,vv-.009);end=(hx+dx*1.32,dep-.006,vv)
        stalk('Digit '+s+' '+str(finger),[a,b,c,end],[.0048,.0041,.0038,.0026],'Hand.'+s,paint)
        stalk('Fingernail',[c,end],[.0027,.0018],'Hand.'+s,nail,8)
    # Free-hanging brocade strips wrap the back and flanks, overlap at the shoulder,
    # and part midway down the leg. Each has its own frayed lower border and stitching.
    for section in range(11):
        angle=tau*section/11+.19*side
        if cos(angle)>.70:continue
        top=.227+.012*rng.random();end=.73+.176*rng.random()
        if section%3==1:top=.354;end-=.085
        half=.28+.22*rng.random();vs=[];uv=[];fs=[]
        shade=section%3
        swatch=[(.258,.581,.031,.185),(.623,.532,.031,.158),(.295,.32,.028,.13)][shade]
        fray=[rng.uniform(-.016,.023) for k in range(17)]
        for j in range(27):
            t=j/26
            for k in range(17):
                s0=k/16;a=angle+(s0-.5)*half*2+.2*sin(2.25*t+section)*t
                radius=.045+.059*t+.006*sin(s0*13+.5*t+section)+.004*cos(11*t+4*s0)
                U=x+radius*sin(a)-side*.017*t;Y=.006-radius*.89*cos(a)
                V=top+(end-top)*t+(.021*sin(s0*3.8+section)+fray[k])*t**4
                vs.append(xyz(U,Y,V));uv.append((swatch[0]+s0*swatch[2],1-(swatch[1]+t*swatch[3])))
                if k and j:fs.append((j*17+k-18,j*17+k-17,j*17+k,j*17+k-1))
        mesh('Overlapping torn vestment '+str(section),vs,fs,'Stride.'+s,[paint],uv)
        for k in [0,16]:
            pts=[vs[j*17+k] for j in range(0,27,2)]
            stalk('Edge cord',[(p.x/2+.5,p.y/2,1-p.z/2) for p in pts],[.00135]*len(pts),'Stride.'+s,linen if shade==1 else red,6)
        for k in range(0,17,2):
            point=vs[26*17+k];u,y,v=point.x/2+.5,point.y/2,1-point.z/2
            stalk('Loose warp end',[(u,y,v),(u+.002,y+.001,v+.008),(u-.001,y+.003,v+.012+rng.random()*.016)],[.0007,.00055,.00022],'Stride.'+s,linen if shade==1 else red,5)
    fx=x-side*.008
    lathe('Worn ankle boot '+s,[(fx,.005,.835,.022,.025),(fx,.009,.874,.024,.027),(fx,.003,.916,.024,.030),(fx,-.024,.944,.031,.052),(fx,-.039,.963,.038,.062),(fx,-.038,.971,.036,.060)],'Foot.'+s,paint)
    for r in range(4):
        v=.912+r*.009
        stalk('Cross laces',[(fx-.014,-.024-r*.006,v),(fx,-.037-r*.007,v+.001),(fx+.012,-.025-r*.006,v+.005)],[.0012]*3,'Foot.'+s,dark,7)
    # Raised shoulder-bone buttresses with true openings between the outer and inner arcs.
    inner=[(x,0,.233),(x-side*.032,-.013,.173),(x-side*.042,-.014,.116),(x-side*.074,-.008,.079),(.508+side*.041,.002,.047),(.514,0,.041)]
    outer=[(x+.019*side,.006,.23),(x+.02*side,-.009,.155),(x+.051*side,-.016,.111),(x-.004*side,-.012,.091),(x-.082*side,.002,.053),(.514+side*.042,.002,.024),(.514,0,.04)]
    for curve,rs in [(inner,[.021,.019,.012,.014,.022,.019]),(outer,[.023,.020,.021,.015,.016,.014,.013])]:
        stalk('Trabecular arch '+s,curve,rs,'Root',paint,24)
        for ridge in range(3):
            stalk('Raised periosteal seam',[(u+side*.003*ridge,y-.009,v+.0025*ridge) for u,y,v in curve],[max(.0015,r*.19) for r in rs],'Root',paint,9)
    for i in range(6):
        u=x+.013*sin(i*1.4);v=.185+i*.006
        stalk('Knot at the shoulder',[(u-.024,-.025,v-.01),(u,-.038,v+.011),(u+.026,-.02,v-.003)],[.002,.0034,.002],'Root',red)
    # A complete bronze shell with everted lip and inset clapper for each suspended bell.
    for b,(offset,v,size) in enumerate([(.012,.338,.018),(-.027,.63,.011),(.018,.68,.015)]):
        bx=x+side*offset;by=-.066 if b==0 else -.047
        key='Bell.'+s+'.'+str(b);joint(key,(bx,by,v-.044),(bx,by,v+.009),'Root' if b==0 else 'Stride.'+s)
        stalk('Suspension cord',[(bx-.001,by+.012,v-.088),(bx+.002,by,v-.05),(bx,by,v-.012)],[.0014,.0016,.0012],key,dark,7)
        lathe('Cast bronze bell',[(bx,by,v-size,.003,.003),(bx,by,v-size*.7,size*.53,size*.53),(bx,by,v,size*.67,size*.67),(bx,by,v+size*.52,size,size),(bx,by,v+size*.62,size*1.05,size*1.05),(bx,by,v+size*.65,size*.89,size*.89),(bx,by,v+.002,size*.55,size*.55)],key,brass,n=32)
        stalk('Bell clapper',[(bx,by,v-.004),(bx,by,v+size*.67),(bx,by,v+size*.8)],[.0017,.003,.001],key,brim,9)
# Inverted chin anchored at the crown of the arch; eye sockets sit below the nose in image space.
lathe('Inverted skull and jaw',[(.513,.002,.059,.020,.023),(.516,.002,.094,.029,.032),(.518,.002,.124,.030,.029),(.519,-.001,.141,.037,.034),(.518,-.002,.157,.044,.039),(.518,.0,.171,.051,.042),(.518,.0,.189,.055,.046),(.518,.001,.207,.054,.047),(.518,.003,.223,.043,.042),(.518,.006,.235,.026,.033),(.518,.006,.24,.008,.017)],'Head',paint,n=96,facial=True)
measured=json.loads(here.with_name('bodil-face.json').read_text('utf8'))
landmarks=np.asarray(measured['landmarks'])
face_positions=[xyz(u,-.056+z*.60,v) for u,v,z in landmarks]
face_uv=[(u,1-v) for u,v,z in landmarks]
mesh('Portrait-specific brow, eyelids, mouth and inverted cheeks',face_positions,measured['triangles'],'Head',[paint],face_uv)
# Blend the measured contour into the back of the skull around the jaw and hairline.
contour=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
flange=[];uv=[];fs=[]
for t in (0,.35,.7,1):
    for idx,lm in enumerate(contour):
        u,v,z=landmarks[lm]
        xx=.517+(u-.517)*(1+t*.24);vv=.175+(v-.175)*(1+t*.16)
        flange.append(xyz(xx,-.056+z*.60+.028*t,vv));uv.append((xx,1-vv))
        if len(flange)>len(contour):
            k=len(flange)-1;n=len(contour);k2=k+1 if idx+1<n else k+1-n
            fs.append((k-n,k2-n,k2,k))
mesh('Temple and mandible transition',flange,fs,'Head',[paint],uv)
for i in range(33):
    a=tau*i/33
    if cos(a)>.31:continue
    u=.517+.046*sin(a);y=.012-.036*cos(a)
    pts=[(u+.012*sin(a+j*.56)*sin(j*.35),y+.006*cos(j*.51+a),.15+j*.009) for j in range(10)]
    stalk('Slick hair over occipital bone',pts,[.0031*(1-j*.066) for j in range(10)],'Head',hair,7)
for idx in range(185):
    a=tau*idx/185
    if cos(a)>.56:continue
    x=.518+.052*sin(a);y=.004-.045*cos(a);v=.18+.026*rng.random()
    length=rng.uniform(.036,.119)
    pts=[(x+.005*sin(j*.85+idx)*j/8,y+.005*cos(j*.71+idx),v+length*j/8) for j in range(9)]
    stalk('Falling wet hair',pts,[.0023*(1-.88*j/8) for j in range(9)],'Head',hair,6)
for j in range(16):
    a=tau*j/16
    x=.517+.018*sin(a);y=.003+.015*cos(a)
    stalk('Suspensory ligament',[(x,y,.053),(x+.008*sin(a),y-.003,.078),(x+.010*sin(a),y,.103)],[.0018,.002,.0017],'Head',horn,7)
lathe('Hour tongue',[(.518,-.006,.224,.004,.004),(.517,-.008,.264,.005,.004),(.517,-.007,.323,.006,.006),(.516,-.012,.359,.009,.008),(.516,-.015,.391,.015,.011),(.517,-.016,.416,.024,.013),(.520,-.015,.433,.023,.012),(.522,-.014,.443,.011,.006)],'Clapper',paint,n=40)
rigdata=bpy.data.armatures.new('Knell anatomy');rig=bpy.data.objects.new('Bodil Knell',rigdata);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for key,(a,b,parent) in bones.items():
    bn=rigdata.edit_bones.new(key);bn.head=a;bn.tail=b
    if parent:bn.parent=rigdata.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
points=np.array([tuple(v.co) for obj in parts for v in obj.data.vertices])
bpy.ops.object.select_all(action='DESELECT')
for ob in parts:ob.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.object.join()
body=bpy.context.object;body.name='Bodil Knell · bell keeper'
body.parent=rig;mod=body.modifiers.new('Articulation','ARMATURE');mod.object=rig
model=out/'bodil_knell.glb';bpy.ops.export_scene.gltf(filepath=str(model),export_format='GLB',export_animations=False)
record={'name':'Bodil Knell','id':'bodil_knell'};ctx.update(out=out,buckets={'sculpt':[points]})
ctx['render'](record,'mutants');proof=ctx['verify_export'](record,model)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
proof.update(sha256=sha(model),builder=sha(here),sourcePainting=sha(front),sourceMesh=None,authoredGeometry=True,
    views={v:sha(out/('bodil_knell-'+v+'.webp')) for v in ['study','side','rear','combat']})
(out/'bodil_knell-verified.json').write_text(json.dumps(proof,indent=2))
