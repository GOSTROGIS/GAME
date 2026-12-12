"""Mesh, material and camera routines adapted from the Order beast studio."""
def point(x,y,d=0):return V(((x-50)*.0375,d*.0375,(100-y)*.0375))

def uvpoint(p):return ((p.x/.0375+50)/100,1-(100-p.z/.0375)/100)

def blend(a,b,t):return a*(1-t)+b*t

def smooth(t):return t*t*(3-2*t)

def lerp_rows(rows,q):
    i=min(len(rows)-2,max(0,int(q)));t=min(1,max(0,q-i));a=np.array(rows[max(0,i-1)]);b=np.array(rows[i]);c=np.array(rows[i+1]);d=np.array(rows[min(len(rows)-1,i+2)])
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)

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
    unwrap=mat in texture_types and n>=12 and max(row[3] for row in rows)>=1.45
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
        face(rings[0][::-1],mat);face(rings[-1],mat)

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

def make_skin():
    data=bpy.data.armatures.new('Anatomical skeleton');arm=bpy.data.objects.new('Afterward skeletal rig',data);bpy.context.collection.objects.link(arm)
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

def light(scene,center,span,direction,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=center+V(direction)*span);obj=bpy.context.object
    obj.data.energy=power*span*span;obj.data.color=color;obj.data.shape='DISK';obj.data.size=size*span
    obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()

def render(folder,ob):
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True;scene.render.resolution_x=scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='WEBP';scene.render.image_settings.quality=94
    pts=np.array(v);center=V((pts.min(0)+pts.max(0))*.5);span=(pts.max(0)-pts.min(0)).max()
    scene.world=bpy.data.worlds.new('Studio ambience');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.31,.34,.36,1);bg.inputs['Strength'].default_value=.35
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    light(scene,center,span,(-1.35,-1.65,1.8),63,(1,.86,.70),1.45);light(scene,center,span,(1.1,-1.2,.76),46,(.72,.83,1),1.26);light(scene,center,span,(.3,1.28,1.4),90,(1,.79,.52),1.05)
    bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
    bpy.ops.mesh.primitive_plane_add(size=10);back=bpy.context.object;bk=bpy.data.materials.new('Charcoal sweep');bk.use_nodes=True;nd=bk.node_tree.nodes;em=nd.new('ShaderNodeEmission');em.inputs[0].default_value=(.021,.028,.029,1);bk.node_tree.links.new(em.outputs[0],nd.get('Material Output').inputs[0]);back.data.materials.append(bk)
    for label,axis in [('front',(.11,-1,.045)),('side',(.98,-.18,.07)),('rear',(-.43,1,.105)),('combat',(-.62,-1,.44))]:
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
"""Bake axial patches around curved anatomy so end-on and grazing views keep pigment."""
def image_pixels(im):
    w,h=im.size;arr=np.empty(w*h*4,np.float32);im.pixels.foreach_get(arr)
    return arr.reshape(h,w,4)
def gather_patch(rows_uv,rows_n,meta):
    # Parameter U runs along the bone and V goes around its circumference.
    uv=np.asarray(rows_uv,dtype=np.float32);norm=np.asarray(rows_n,dtype=np.float32)
    n=uv.shape[1];rows=uv.shape[0]
    uv=np.concatenate([uv,uv[:,:1]],axis=1);norm=np.concatenate([norm,norm[:,:1]],axis=1)
    u0=np.linspace(0,rows-1,patchw);v0=np.linspace(0,n,patchh)
    u,vv=np.meshgrid(u0,v0)
    ii=np.minimum(u.astype(int),rows-2);jj=np.minimum(vv.astype(int),n-1)
    fu=(u-ii)[:,:,None];fv=(vv-jj)[:,:,None]
    def interp(a):return (1-fu)*((1-fv)*a[ii,jj]+fv*a[ii,jj+1])+fu*((1-fv)*a[ii+1,jj]+fv*a[ii+1,jj+1])
    st=interp(uv);ny=interp(norm[:,:,None]);ph,pw=paint_pixels.shape[:2];sh,sw=side_pixels.shape[:2]
    px=st[:,:,0]*(pw-1);py=st[:,:,1]*(ph-1)
    source=paint_pixels[np.clip(py.round().astype(int),0,ph-1),np.clip(px.round().astype(int),0,pw-1),:3]
    tx=((u/(rows-1)*2.14+np.sin(vv/n*2*pi)*.085+meta*.173)%1*(sw-1)).astype(int)
    ty=((vv/n*2.1+np.sin(u/(rows-1)*pi)*.092+meta*.317)%1*(sh-1)).astype(int)
    side=side_pixels[ty,tx,:3]
    bx=(1-st[:,:,0])*rear_pixels.shape[1]
    by=st[:,:,1]*rear_pixels.shape[0]
    reverse=rear_pixels[np.clip(by.round().astype(int),0,rear_pixels.shape[0]-1),np.clip(bx.round().astype(int),0,rear_pixels.shape[1]-1),:3]
    # Preserve front markings on camera-facing surfaces; blend directional rear
    # pigment into the grazing strip instead of smearing a single background pixel.
    w=np.clip((1-np.abs(ny))**.93*.91+np.maximum(0,ny)*.43,0,.95)
    back=np.clip((ny+.05)/.70,0,1)
    front=source*(1-w)+side*w
    return np.asarray(front*(1-back)+(.72*reverse+.28*side)*back,np.float32)
def register_patch(rows_uv,rows_n,face_start,steps,n,mat):
    ix=len(patches);patches.append(gather_patch(rows_uv,rows_n,ix))
    for j in range(steps-1):
        for k in range(n):
            f=face_start+j*n+k
            face_mats[f]='wrap.'+mat
            wrap_uv[f]=(ix,[(j/(steps-1),k/n),(j/(steps-1),(k+1)/n),((j+1)/(steps-1),(k+1)/n),((j+1)/(steps-1),k/n)])
def assemble_patches():
    global wrapped,patchcols,patchrows
    patchcols=math.ceil(math.sqrt(len(patches)*patchh/patchw));patchrows=math.ceil(len(patches)/patchcols)
    w=patchcols*(patchw+4);h=patchrows*(patchh+4)
    img=np.full((h,w,4),.22,np.float32);img[:,:,3]=1
    for i,a in enumerate(patches):
        x=(i%patchcols)*(patchw+4);y=(i//patchcols)*(patchh+4)
        img[y:y+patchh+4,x:x+patchw+4,:3]=np.pad(a,((2,2),(2,2),(0,0)),mode='edge')
    wrapped=bpy.data.images.new('Unwrapped anatomical pigment',w,h,alpha=False)
    wrapped.pixels.foreach_set(img.ravel());wrapped.file_format='JPEG';wrapped.pack()
def patch_uv(ix,uv):
    x=(ix%patchcols)*(patchw+4)+2.5+uv[0]*(patchw-1)
    y=(ix//patchcols)*(patchh+4)+2.5+uv[1]*(patchh-1)
    return x/(patchcols*(patchw+4)),y/(patchrows*(patchh+4))
patchw=224
patchh=112
