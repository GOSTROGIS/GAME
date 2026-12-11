"""Rebuild the Order beasts from their individual concept paintings.
blender -b -t 2 --python-exit-code 1 -P build.py -- OUTPUT [ID ...]
"""
from pathlib import Path
import bpy,sys,json,math,hashlib,random
from mathutils import Vector
from math import sin,cos,pi
import numpy as np

here=Path(__file__).resolve().parent
repo=here.parents[2]
records=json.loads((repo/'packages/content/src/saint-procession.json').read_text(encoding='utf-8'))
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
V=Vector
TAU=2*pi
def point(x,y,d=0):return V(((x-50)*.0375,d*.0375,(100-y)*.0375))
def uvpoint(p):return ((p.x/.0375+50)/100,1-(100-p.z/.0375)/100)
def blend(a,b,t):return a*(1-t)+b*t
def smooth(t):return t*t*(3-2*t)
def lerp_rows(rows,q):
    i=min(len(rows)-2,max(0,int(q)));t=min(1,max(0,q-i));a=np.array(rows[max(0,i-1)]);b=np.array(rows[i]);c=np.array(rows[i+1]);d=np.array(rows[min(len(rows)-1,i+2)])
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
kind={
    'hide':(.04,.68),'fur':(.04,.76),'horn':(.31,.35),'nacre':(.31,.24),'cloth':(.02,.81),'gold':(.76,.29),'skin':(.035,.43),'eye':(.08,.14),'pupil':(.06,.24),'gleam':(.24,.20),'dark':(.16,.40),'veil':(.13,.47),'wax':(.06,.37),'flame':(.01,.43),'ivory':(.1,.37)}
fixed={'gold':(.55,.34,.13,1),'dark':(.092,.048,.035,1),'eye':(.23,.13,.052,1),'pupil':(.017,.011,.008,1),'gleam':(.9,.77,.5,1),'flame':(1,.48,.12,1),'ivory':(.72,.62,.44,1)}
def material(key):
    if key.startswith('wrap.'):
        base=key.split('.',1)[1];m=bpy.data.materials.new('Anatomical '+base);m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF');tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=wrapped
        m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value=kind[base][0];bs.inputs['Roughness'].default_value=kind[base][1]
        if base=='nacre':bs.inputs['Coat Weight'].default_value=.40
        return m
    if key in ('guard','brocade'):
        m=bpy.data.materials.new('Combed guard coat' if key=='guard' else 'Reverse-painted fitting')
        m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
        tex=n.new('ShaderNodeTexImage');tex.image=swatch
        uv=n.new('ShaderNodeTexCoord');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=8
        l.new(uv.outputs['UV'],scale.inputs[0]);l.new(scale.outputs[0],tex.inputs['Vector']);l.new(tex.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.68 if key=='guard' else .47
        bs.inputs['Metallic'].default_value=.02 if key=='guard' else .28
        return m
    m=bpy.data.materials.new(key.replace('_',' ').title());m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    bs=n.get('Principled BSDF');bs.inputs['Metallic'].default_value=kind[key][0];bs.inputs['Roughness'].default_value=kind[key][1]
    if key in fixed:bs.inputs['Base Color'].default_value=fixed[key]
    else:
        tex=n.new('ShaderNodeTexImage');tex.image=atlas;l.new(tex.outputs['Color'],bs.inputs['Base Color'])
        norm=n.new('ShaderNodeTexImage');norm.image=normaltex;nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.23 if key in ('hide','fur','cloth') else .12;l.new(norm.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
        if key=='nacre':bs.inputs['Coat Weight'].default_value=.40;bs.inputs['Iridescence Weight' if 'Iridescence Weight' in bs.inputs else 'Thin Film Thickness'].default_value=.12 if 'Iridescence Weight' in bs.inputs else 280
    if key=='flame':bs.inputs['Emission Color'].default_value=(1,.26,.019,1);bs.inputs['Emission Strength'].default_value=1.3
    return m
def joint(name,loc,parent='Body',end=None):
    if name in bones:return name
    bones[name]=(point(*loc),point(*end) if end else point(loc[0],loc[1]-4,loc[2]),parent)
    return name
def vert(p,uv,w):
    v.append(tuple(p));texcoords.append(uv);weights.append(w if isinstance(w,dict) else {w:1});return len(v)-1
def face(indices,mat):faces.append(tuple(indices));face_mats.append(mat)
def tube(name,rows,mat='hide',w='Body',n=16,steps=4,shape=1,flute=0,ends=True):
    """Cross sections through an authored 3D centreline. Rows: image X,Y, depth, screen radius, depth radius."""
    count=(len(rows)-1)*steps+1; rings=[]
    unwrap=mat in ('hide','fur','nacre','skin','horn','cloth','wax') and n>=12 and max(row[3] for row in rows)>=2.3
    face_start=len(faces);rows_uv=[];rows_n=[]
    for j in range(count):
        q=j/steps;data=lerp_rows(rows,q);x,y,d,r,h=data;r=max(.025,r);h=max(.025,h)
        du=lerp_rows(rows,min(len(rows)-1,q+.025))-lerp_rows(rows,max(0,q-.025))
        tan=V((du[0],du[2],-du[1])).normalized()
        if tan.length<.1:tan=V((1,0,0))
        a=V((-tan.z,0,tan.x))
        if a.length<.04:a=V((1,0,0))
        a.normalize();b=tan.cross(a).normalized();c=point(x,y,d);ring=[]
        if callable(w):ww=w(q)
        else:ww=w
        coords=[];radial=[]
        for k in range(n):
            t=TAU*k/n;ca=cos(t);si=sin(t);cr=math.copysign(abs(ca)**shape,ca);sr=math.copysign(abs(si)**shape,si)
            mod=1+flute*cos(5*t+.22*q)
            p=c+(a*(r*cr)+b*(h*sr))*.0375*mod
            uv=uvpoint(c+a*(r*cr*.95*.0375))
            if unwrap:
                coords.append(uv);radial.append((a*cr+b*sr).normalized().y)
            ring.append(vert(p,uv,ww))
        if unwrap:rows_uv.append(coords);rows_n.append(radial)
        rings.append(ring)
        if j:
            last=rings[-2]
            for k in range(n):face((last[k],last[(k+1)%n],ring[(k+1)%n],ring[k]),mat)
    if unwrap:register_patch(rows_uv,rows_n,face_start,count,n,mat)
    if ends:
        face(rings[0][::-1],'brocade' if unwrap else mat);face(rings[-1],'brocade' if unwrap else mat)
def bead(x,y,d,rx,ry,rd,mat,w):
    tube('cabochon',[(x,y-ry,d,.03,.03),(x,y-ry*.66,d,rx*.73,rd*.73),(x,y,d,rx,rd),(x,y+ry*.66,d,rx*.73,rd*.73),(x,y+ry,d,.03,.03)],mat,w,n=12,steps=2)
def wire(pts,rad=.14,mat='gold',w='Body'):
    tube('filament',[(*p,rad*(.65 if j in (0,len(pts)-1) else 1),rad) for j,p in enumerate(pts)],mat,w,n=6,steps=2)
def ribbon(name,pts,widths,mat,w,camber=.55):
    """Thin folded leaf/cloth with a modeled spine, front, back and joined edges."""
    layers=[[],[]];N=(len(pts)-1)*4+1
    rr=[(*p,a) for p,a in zip(pts,widths)]
    for j in range(N):
        q=j/4;x,y,d,r=lerp_rows(rr,q);dx,dy,*_=lerp_rows(rr,min(len(rr)-1,q+.025))-lerp_rows(rr,max(0,q-.025))
        perp=np.array([-dy,dx])/max(.001,math.hypot(dx,dy));r=max(.025,r)
        for layer in range(2):
            row=[]
            for k in range(7):
                t=k/3-1;xx=x+perp[0]*r*t;yy=y+perp[1]*r*t
                dep=d+camber*(abs(t)**1.4-.65)+.11*sin(j*.33+2*t)+(layer-.5)*.24
                row.append(vert(point(xx,yy,dep),(xx/100,1-yy/100),w))
            layers[layer].append(row)
            if j:
                for k in range(6):
                    f=(layers[layer][-2][k],layers[layer][-2][k+1],row[k+1],row[k])
                    face(f if layer else f[::-1],mat)
        if j:
            for k in [0,6]:face([layers[0][-2][k],layers[1][-2][k],layers[1][-1][k],layers[0][-1][k]],mat)
def sail(anchor,edge,mat,w,bulge=1.5,veins=True):
    # A radially pleated membrane with dimensional spars; all edges tied to its root.
    grid=[];m=len(edge);n=10
    for j in range(n+1):
        t=j/n;row=[]
        for k,b in enumerate(edge):
            x,y,d=[a+(u-a)*t for a,u in zip(anchor,b)]
            d+=sin(pi*t)*bulge + sin(pi*t)*.26*cos(k*1.7)
            row.append(vert(point(x,y,d),(x/100,1-y/100),w))
        grid.append(row)
        if j:
            for k in range(m-1):face((grid[j-1][k],grid[j][k],grid[j][k+1],grid[j-1][k+1]),mat)
    if veins:
        for b in edge[::3]:
            mid=tuple((a+c)/2 for a,c in zip(anchor,b))
            wire([anchor,(mid[0],mid[1],mid[2]+bulge-.24),b],.15,'gold',w)
def multiple_weights(head,tail,q,pivot):
    t=smooth(min(1,max(0,(q-pivot+.48)/.96)));return {head:1-t,tail:t}
def limb(name,rows,mat='hide',parent='Body',split=None,foot='hoof'):
    split=split or max(1,len(rows)//2)
    top=joint(name+'.Upper',rows[0][:3],parent,rows[split][:3]);low=joint(name+'.Lower',rows[split][:3],top,rows[-1][:3])
    tube(name,rows,mat,lambda q:multiple_weights(top,low,q,split),n=18,shape=.88,flute=.022)
    x,y,d,r,h=rows[-1]
    if foot=='hoof':
        for s in [-1,1]:tube('split hoof',[(x,y-.8,d+s*.46,max(1,r)*.70,max(.6,h)*.54),(x+.13,y+.22,d+s*.56,max(1,r)*.92,max(.6,h)*.65),(x+.4,y+.70,d+s*.60,max(1,r)*.90,max(.6,h)*.61)],'horn',low,shape=.68)
    if foot=='paw':
        for s in [-1,0,1]:bead(x+s*r*.29,y+.14*abs(s),d+s*.67,max(.42,r*.67),max(.40,r*.56),.59,'fur',low)
    return low
def eye(x,y,d,rx,w,slit=False):
    side=-1 if d<0 else 1
    bead(x,y,d,rx,.65*rx,.41*rx,'eye',w);bead(x,y,d+side*.29*rx,rx*(.18 if slit else .46),rx*.44,.22*rx,'pupil',w)
    bead(x-rx*.15,y-rx*.16,d+side*.48*rx,.105*rx,.105*rx,.09*rx,'gleam',w)
def bell(x,y,d,size,w):
    tube('cast bell',[(x,y-size,d,.1,.1),(x,y-size*.75,d,.32*size,.32*size),(x,y-.1*size,d,.52*size,.52*size),(x,y+.29*size,d,.81*size,.72*size),(x,y+.44*size,d,.77*size,.66*size)],'gold',w,n=18,shape=.86)
    bead(x,y+.42*size,d,.25*size,.35*size,.24*size,'dark',w)
def chain(a,b,sag,w,n=5):
    pts=[]
    for j in range(n+1):
        t=j/n;pts.append((blend(a[0],b[0],t),blend(a[1],b[1],t)+sag*sin(pi*t),blend(a[2],b[2],t)))
    wire(pts,.10,'gold',w)
    for p in pts[1:-1:2]:bead(*p,.19,.22,.19,'gold',w)
def fanfeathers(name,root,tips,mat,w,width=1.6):
    for j,tip in enumerate(tips):
        t=j/max(1,len(tips)-1)
        a=(root[0]+t*2,root[1]+t*1.7,root[2]+t*.25)
        m=(blend(a[0],tip[0],.56),blend(a[1],tip[1],.46),blend(a[2],tip[2],.5)-.29)
        ribbon(name,[a,m,tip],[.13,width*(.85+.2*sin(j*2)),.03],mat,w,.39)
def make_skin():
    data=bpy.data.armatures.new('Anatomical skeleton');arm=bpy.data.objects.new('Saint beast rig',data);bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for k,(head,tail,parent) in bones.items():
        bone=data.edit_bones.new(k);bone.head=head;bone.tail=tail if (tail-head).length>.005 else head+V((0,0,.08))
        if parent:bone.parent=data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh=bpy.data.meshes.new('Sculpted anatomy');mesh.from_pydata(v,[],faces);mesh.update()
    ob=bpy.data.objects.new(record['name'],mesh);bpy.context.collection.objects.link(ob)
    materials={k:material(k) for k in dict.fromkeys(face_mats)}
    for m in materials.values():mesh.materials.append(m)
    uv=mesh.uv_layers.new(name='Painted surface');lookup={k:i for i,k in enumerate(materials)}
    for poly,mat in zip(mesh.polygons,face_mats):
        poly.use_smooth=True;poly.material_index=lookup[mat]
        if poly.index in wrap_uv:
            ix,st=wrap_uv[poly.index]
            for i,coord in zip(poly.loop_indices,st):uv.data[i].uv=patch_uv(ix,coord)
        else:
            for i in poly.loop_indices:uv.data[i].uv=texcoords[mesh.loops[i].vertex_index]
    groups={k:ob.vertex_groups.new(name=k) for k in bones}
    for i,wt in enumerate(weights):
        for k,f in wt.items():
            if f>.00001:groups[k].add([i],f,'REPLACE')
    ob.parent=arm;ob.modifiers.new('Anatomical skin','ARMATURE').object=arm
    return arm,ob
def setup_surf(texpath):
    global atlas,normaltex,swatch
    atlas=bpy.data.images.load(str(texpath));atlas.file_format='JPEG';atlas.pack()
    strip=here/'surface'/(texpath.stem+'.png')
    swatch=bpy.data.images.load(str(strip));swatch.pack()
    width,height=atlas.size;px=np.empty(width*height*4,np.float32);atlas.pixels.foreach_get(px);pix=px.reshape((height,width,4));lum=np.sqrt(np.clip(pix[:,:,:3].mean(axis=2),0,1))
    dy,dx=np.gradient(lum);vec=np.stack((-dx*1.5,-dy*1.5,np.ones_like(dx)),axis=-1);vec/=np.linalg.norm(vec,axis=-1,keepdims=True)
    normaltex=bpy.data.images.new('Engraved grain and tissue relief',width,height,alpha=False);normaltex.colorspace_settings.name='Non-Color'
    buff=np.ones((height,width,4),np.float32);buff[:,:,:3]=vec*.5+.5;normaltex.pixels.foreach_set(buff.ravel());normaltex.file_format='PNG';normaltex.pack()
def light(scene,center,span,direction,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=center+V(direction)*span);obj=bpy.context.object
    obj.data.energy=power*span*span;obj.data.color=color;obj.data.shape='DISK';obj.data.size=size*span
    obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
def render(folder,ob):
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=True;scene.render.resolution_x=scene.render.resolution_y=560;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='WEBP';scene.render.image_settings.quality=94
    pts=np.array(v);center=V((pts.min(0)+pts.max(0))*.5);span=(pts.max(0)-pts.min(0)).max()
    scene.world=bpy.data.worlds.new('Studio ambience');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.31,.34,.36,1);bg.inputs['Strength'].default_value=.35
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    light(scene,center,span,(-1.35,-1.65,1.8),63,(1,.86,.70),1.45);light(scene,center,span,(1.1,-1.2,.76),46,(.72,.83,1),1.26);light(scene,center,span,(.3,1.28,1.4),90,(1,.79,.52),1.05)
    bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
    bpy.ops.mesh.primitive_plane_add(size=10);back=bpy.context.object;bk=bpy.data.materials.new('Charcoal sweep');bk.use_nodes=True;nd=bk.node_tree.nodes;em=nd.new('ShaderNodeEmission');em.inputs[0].default_value=(.021,.028,.029,1);bk.node_tree.links.new(em.outputs[0],nd.get('Material Output').inputs[0]);back.data.materials.append(bk)
    for label,axis in [('front',(.19,-1,.055)),('side',(1,-.06,.12)),('rear',(-.43,1,.105)),('combat',(-.62,-1,.44))]:
        d=V(axis).normalized();quat=(-d).to_track_quat('-Z','Y');right=quat@V((1,0,0));up=quat@V((0,1,0));pr=pts@np.array(right);pu=pts@np.array(up)
        origin=center+right*((pr.max()+pr.min())/2-center.dot(right))+up*((pu.max()+pu.min())/2-center.dot(up))
        cam.location=origin+d*span*3.6;cam.rotation_euler=quat.to_euler();cam.data.ortho_scale=max(pr.max()-pr.min(),pu.max()-pu.min())*1.12
        back.location=origin-d*span*1.55;back.rotation_euler=d.to_track_quat('Z','Y').to_euler();back.scale=(span,span,span)
        scene.render.filepath=str(folder/(label+'.webp'));bpy.ops.render.render(write_still=True)
def validate(file):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(file));arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    def geometry():
        dg=bpy.context.evaluated_depsgraph_get();rows=[]
        for obj in meshes:
            eo=obj.evaluated_get(dg);co=np.empty(len(eo.data.vertices)*3,np.float32);eo.data.vertices.foreach_get('co',co);rows.append(co.reshape((-1,3)))
        return np.concatenate(rows)
    rest=geometry();outcome={}
    for bone in [b for b in arm.pose.bones if b.parent][:2]+[arm.pose.bones[-1]]:
        bone.rotation_mode='XYZ';bone.rotation_euler.y=.34;bone.rotation_euler.x=.23;bpy.context.view_layer.update();movement=np.linalg.norm(geometry()-rest,axis=1)
        assert movement.max()>.001 and (movement<1e-5).any(),bone.name
        outcome[bone.name]={'movedVertices':int((movement>1e-4).sum()),'stationaryVertices':int((movement<1e-5).sum()),'peakTravel':round(float(movement.max()),6)}
        bone.rotation_euler=(0,0,0);bpy.context.view_layer.update()
    error=np.max(np.abs(geometry()-rest));assert error<.0001
    return {'vertices':len(rest),'bones':len(arm.pose.bones),'controls':outcome,'restError':float(error)}
for lib in ['mammals.py','wetlands.py','invertebrates.py','finish.py','wrap.py','skate.py']:
    if (here/lib).exists():exec(compile((here/lib).read_text(encoding='utf-8-sig'),lib,'exec'))
for record in records['beasts']:
    k=record['id']
    if args[1:] and k not in args[1:]:continue
    folder=out/k;folder.mkdir(parents=True,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
    src=repo/'site/infirmary/procession'/(k+'.webp');setup_surf(src)
    rng=random.Random(k);bones={};v=[];texcoords=[];weights=[];faces=[];face_mats=[]
    paint_pixels=image_pixels(atlas);rear_pixels=image_pixels(swatch);patches=[];wrap_uv={}
    joint('Body',(50,54,0),None)
    decisions=design[record['form']]()
    fine_anatomy(record['form'])
    assemble_patches()
    aspect=atlas.size[0]/atlas.size[1]
    if abs(aspect-1)>.07:
        v=[(x*aspect,y,z) for x,y,z in v]
        for b,(bone_head,bone_tail,parent) in bones.items():
            bone_head.x*=aspect;bone_tail.x*=aspect
    decisions.append('Supplementary rear-painting material was sampled for fittings, hairs or surface details on the volumetric mesh.')
    arm,ob=make_skin();modelfile=folder/'model.glb'
    bpy.ops.export_scene.gltf(filepath=str(modelfile),export_format='GLB',export_animations=False,export_materials='EXPORT',export_yup=True)
    render(folder,ob);proof=validate(modelfile)
    result={'id':k,'sha256':sha(modelfile),'referenceSha256':sha(src),'views':{v:sha(folder/(v+'.webp')) for v in ['front','side','rear','combat']},'pose':proof,'visualDecisions':decisions}
    result['reversePainting']=json.loads((here/'surface'/'sources.json').read_text('utf8'))[k]
    (folder/'review.json').write_text(json.dumps(result,indent=2)+'\n','utf8');print('VERIFIED',k,proof['vertices'],proof['bones'],flush=True)
