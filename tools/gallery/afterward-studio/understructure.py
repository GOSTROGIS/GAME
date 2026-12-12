"""Fit an original March rig to a painted volume, then reimport and exercise the exported skin."""
from pathlib import Path
import bpy,sys,numpy as np,math,json,hashlib,time,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
SCRIPT_SHA=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
w=source_root;args=[];out=stage_root
repo=checkout_root
roster=json.loads((repo/'packages/content/src/march-roster.json').read_text())
records={a['id']:(a,g) for g in ('mutants','people','enemies') for a in roster[g]}
builder=repo/'tools/gallery/render-march-roster.py';src=builder.read_text().replace("('study'","('study'").replace("(-.32,-1,.095) if upright else (.65,-.97,.43)","(-.13,-1,.075) if upright else (.13,-1,.11)")
src=src.replace("sc.view_settings.view_transform='AgX';","sc.view_settings.exposure=-.78;sc.view_settings.view_transform='AgX';")
context={'__name__':'march_studio','__file__':str(builder)};exec(compile(src,str(builder),'exec'),context)
def coords(obj):
    arr=np.empty(len(obj.data.vertices)*3,np.float32);obj.data.vertices.foreach_get('co',arr)
    m=np.array(obj.matrix_world);return arr.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def mesh(name,verts,faces,material,control,uv=None):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(material)
    for p in m.polygons:p.use_smooth=True
    if uv is not None:
        layer=m.uv_layers.new(name='Painted detail')
        for loop in m.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    g=o.vertex_groups.new(name=control);g.add(list(range(len(verts))),1,'REPLACE')
    return o
def simple_material(name,col,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.76;bs.inputs['Metallic'].default_value=metal
    return m
def uv_material(path):
    m=simple_material('Source painting',(.5,.4,.3));bs=m.node_tree.nodes['Principled BSDF']
    im=bpy.data.images.load(str(path));im.pack();tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return m
def setup(slug,draft=False):
    global points,bounds,image_bounds,tree,rig_bones,parts,original,face_material,main,source_meta
    record,group=records[slug];folder=w/('march-source-sculpts' if draft else 'march-source-final')/slug
    if draft:
        # Exact alpha extent used by the atlas baker.
        im=bpy.data.images.load(str(folder/'mask.png'));pix=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(pix);pix=pix.reshape(im.size[1],im.size[0],4)[::-1];rows,cols=np.where(pix[:,:,3]>.5);sz=np.array(im.size)
        source_meta={'bounds':[cols.min(),rows.min(),cols.max(),rows.max()],'size':list(sz),'pose2d':None,'sha256':hashlib.sha256((folder/'painting.jpg').read_bytes()).hexdigest()}
    else:source_meta=json.loads((folder/'source.json').read_text());source_meta['bounds']=json.loads((folder/'surfaced.json').read_text())['bounds']
    image_bounds=np.array(source_meta['bounds'],float)/np.tile(source_meta['size'],2)
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(w/'march-models'/(slug+'.glb')))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    orig_pts=np.concatenate([coords(o) for o in rig.children_recursive if o.type=='MESH'])
    original={b.name:(np.array(rig.matrix_world@b.head_local),np.array(rig.matrix_world@b.tail_local),b.parent.name if b.parent else None) for b in rig.data.bones}
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(folder/('painted.glb' if draft else 'surfaced.glb')))
    main=next(o for o in bpy.context.scene.objects if o.type=='MESH');pv=coords(main)
    H=np.ptp(orig_pts[:,2]);lo=pv.min(0);hi=pv.max(0)
    points=(pv-(lo+hi)/2)*H/(hi[2]-lo[2]);points[:,2]+=H/2
    main.matrix_world.identity();main.data.vertices.foreach_set('co',points.astype(np.float32).ravel());main.data.update()
    bounds=np.array([points.min(0),points.max(0)]);tree=KDTree(len(points))
    for j,p in enumerate(points):tree.insert((p[0],p[2],0),j)
    tree.balance()
    rig_bones={};parts=[]
    face_material=uv_material(folder/'painting.jpg' if draft else w/'march-concepts'/(slug+'.webp'))
    fit_baseline(orig_pts)
    if group in ('people','mutants') and source_meta['pose2d']:fit_person(np.array(source_meta['pose2d'])/source_meta['size'])
    soften_reverse(main,group)
    if group=='people' and source_meta['pose2d'] and not landmark_head(record):portrait_head(record)
    if slug in custom:
        custom[slug]()
        if slug=='mavis_latch':landmark_head(record)
    elif group=='mutants':
        obs(record)
        # Distinct inset facial relief is added after fitting the armature.
    if group=='enemies' and record['form'] in ('boar','hound','wolf','rat','fox','hare','stag','badger','cat','otter','ram'):groom(record)
    if slug=='cinder_snout':cinder_snout()
    if group in ('people','mutants'):
        pass
        if not (w/'march-back-paintings'/(slug+'-rear.webp')).exists():tailor_reverse(record)
        measured_hands(record)
    pass
    rig_bones={name:(Vector(a),Vector(b),parent) for name,(a,b,parent) in rig_bones.items()}
    return record,group,folder
def screen(u,v,depth='mid'):
    uv=(np.array([u,v])-image_bounds[:2])/(image_bounds[2:]-image_bounds[:2]);lo,hi=bounds
    x=lo[0]+uv[0]*(hi[0]-lo[0]);z=hi[2]-uv[1]*(hi[2]-lo[2])
    nearest=tree.find_n((x,z,0),64);ys=points[[p[1] for p in nearest],1]
    y=np.percentile(ys,8 if depth=='front' else 90 if depth=='back' else 50)
    return Vector((x,y,z))
def uv_point(p):
    lo,hi=bounds;v=(hi[2]-p[2])/(hi[2]-lo[2]);u=(p[0]-lo[0])/(hi[0]-lo[0])
    uu,vv=image_bounds[:2]+np.array((u,v))*(image_bounds[2:]-image_bounds[:2]);return uu,1-vv
def fit_baseline(orig_pts):
    """Match the authored 3D bind pose to the reconstruction's actual projected mass at 32 azimuths."""
    db=bounds;sample=orig_pts[::max(1,len(orig_pts)//6500)]
    def profile(a):
        x,z=a[:,0],a[:,2];z=(z-z.min())/max(np.ptp(z),1e-6)
        res=[]
        for j in range(13):
            h=x[(z>=j/13)&(z<(j+1)/13)]
            res.extend(np.quantile(h,[.04,.50,.96]) if len(h) else (0,0,0))
        return np.array(res)
    ideal=profile(points);best=None
    for j in range(32):
        a=2*math.pi*j/32
        R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
        rotated=sample@R.T;lo=rotated.min(0);hi=rotated.max(0);fac=np.ptp(points,axis=0)/np.maximum(hi-lo,.001)
        trans=db[0]-lo*fac
        q=rotated*fac+trans;loss=np.mean(abs(profile(q)-ideal))+.014*(1-math.cos(a))+.012*abs(math.log(max(.01,fac[0]/fac[1])))
        if best is None or loss<best[0]:best=(loss,R,fac,trans)
    _,R,fac,trans=best
    for key,(a,b,parent) in original.items():rig_bones[key]=(a@R.T*fac+trans,b@R.T*fac+trans,parent)
def specify(name,a,b,parent=None):
    if isinstance(a,tuple):a=screen(*a)
    if isinstance(b,tuple):b=screen(*b)
    if name in rig_bones and parent is None:parent=rig_bones[name][2]
    rig_bones[name]=(Vector(a),Vector(b),parent)
def fit_person(kp):
    def k(i):return screen(*kp[i])
    hip=(k(11)+k(12))*.5;sh=(k(5)+k(6))*.5;head=k(0);uparm=k(5)-k(6)
    specify('Root',hip,hip.lerp(sh,.35),None);specify('Spine',hip,sh,'Root')
    specify('Head',head.lerp(sh,.37),head+(head-sh)*.20,'Spine')
    # Positive x in actor space is screen right, independently of which way the sitter faces.
    sides=sorted([(k(5).x,(5,7,9,11,13,15)),(k(6).x,(6,8,10,12,14,16))])
    for side,(_,idx) in zip((-1,1),sides):
        a,e,h,p,kn,ft=[k(j) for j in idx];s=str(side)
        specify('Arm.'+s,a,e,'Spine');specify('Forearm.'+s,e,h,'Arm.'+s)
        hand=h+(h-e)*.22;specify('Hand.'+s,h,hand,'Forearm.'+s)
        specify('Thigh.'+s,p,kn,'Root');specify('Shin.'+s,kn,ft,'Thigh.'+s)
        specify('Foot.'+s,ft,ft+Vector((.024*side,-.063,-.026)),'Shin.'+s)
    if 'Implement' in rig_bones:
        h=rig_bones['Hand.1'][0];specify('Implement',h,Vector(h)+Vector((.011,-.01,.12)),'Hand.1')
def mavis():
    # Source plate shows the adult face above an open bodice and a second smaller face inside it.
    for s,coords0 in [(-1,((.403,.235),(.304,.389),(.415,.342))), (1,((.700,.236),(.780,.384),(.740,.344)))]:
        a,e,h=coords0;k=str(s);specify('Arm.'+k,a,e,'Spine');specify('Forearm.'+k,e,h,'Arm.'+k);specify('Hand.'+k,h,(h[0]+.015*s,h[1]+.024),'Forearm.'+k)
    specify('Spine',(.545,.662),(.547,.238),'Root');specify('Head',(.552,.173),(.569,.039),'Spine')
    skin=simple_material('Cracked brown lining',(.052,.036,.031));wood=simple_material('End grain',(.132,.079,.048));brass=simple_material('Worn rivet',(.201,.132,.071),.69)
    def region(p):
        u,v0=uv_point(p);v=1-v0
        return .445<u<.729 and .206<v<.492
    flat=points;mask=np.array([region(p) for p in flat])
    bm=bmesh.new();bm.from_mesh(main.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    # Clear only the photographed front, preserving the real rear drapery and shoulder volume.
    front_limit=np.percentile(flat[mask,1],55)
    fs=[f for f in bm.faces if all(mask[v.index] for v in f.verts) and f.calc_center_median().y<front_limit]
    bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    def anchor(u,v,offset=0):
        p=screen(u,v,'front');p.y+=offset;return p
    # Detachable door assemblies, six gapped and bevelled painted wooden laths per side.
    for s in (-1,1):
        hinge=.447 if s==-1 else .732;inner=.558 if s==-1 else .638
        key='Shutter.'+str(s);specify(key,anchor(hinge,.451),anchor(hinge,.228),'Spine')
        for j in range(6):
            v=.220+j*.046;drop=.010+.012*(j/5)
            vv=[];uv=[];faces=[]
            for back in (False,True):
                for edge in (0,1):
                    for h in range(7):
                        t=h/6;u=hinge+(inner-hinge)*t
                        v0=v+.017*math.sin(t*math.pi*.92)+drop*t+edge*.025
                        p=anchor(u,v0,-.016+.005*t+(.033 if back else 0));vv.append(p);uv.append((u,1-v0))
            for h in range(6):
                faces.extend([(h,h+1,8+h,7+h),(14+h,21+h,22+h,15+h),(h,14+h,15+h,h+1),(7+h,8+h,22+h,21+h)])
            faces.extend([(0,7,21,14),(6,20,27,13)])
            piece=mesh('Painted hinged shutter',vv,faces,face_material,key,uv);piece.data.materials.append(wood)
            for idx,poly in enumerate(piece.data.polygons):poly.material_index=int(idx>=24 or idx%4!=0)
            parts.append(piece)
            # Rivet heads are separate rounded pieces anchored on their own moving door.
            for t in (.08,.89):
                u=hinge+(inner-hinge)*t;top=anchor(u,v+.016+drop*t,-.018)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=9,ring_count=6,location=top);obj=bpy.context.object
                obj.name='Door rivet';obj.scale=(.011,.007,.011);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);obj.data.materials.append(brass)
                obj.vertex_groups.new(name=key).add(list(range(len(obj.data.vertices))),1,'REPLACE');parts.append(obj)
    specify('Inner face',anchor(.595,.367,.074),anchor(.595,.286,.074),'Spine')
    vs=[];uv=[];fs=[]
    for j in range(15):
        p=math.pi*j/14
        for i in range(26):
            t=2*math.pi*i/26;u=.597+.033*math.sin(p)*math.cos(t);v=.327-.049*math.cos(p)
            q=anchor(u,v,.063+.034*math.sin(p)*math.sin(t));vs.append(q);uv.append((u,1-v))
            if j:
                k=(i+1)%26;fs.append(((j-1)*26+i,(j-1)*26+k,j*26+k,j*26+i))
    parts.append(mesh('Face behind the slats',vs,fs,face_material,'Inner face',uv))
    vs=[];faces=[]
    for j in range(8):
        for i in range(8):
            u=.447+.282*i/7;v=.212+.273*j/7
            pt=anchor(u,v,.059+.033*math.sin(i*math.pi/7)*math.sin(j*math.pi/7))
            vs.append(pt)
            if j and i:
                n=len(vs)-1;faces.append((n-9,n-8,n,n-1))
    parts.append(mesh('Recessed coat lining',vs,faces,skin,'Spine'))
    # The keys have distinct bows, long shanks and wards. Swinging the ring leaves both doors still.
    ringcenter=anchor(.461,.531,-.013);specify('Keeper keys',anchor(.461,.475),ringcenter,'Spine')
    circle=[ringcenter+Vector((.040*math.cos(t*math.pi/16),-.008*math.sin(t*math.pi/16),.046*math.sin(t*math.pi/16))) for t in range(33)]
    parts.append(tubing('Keeper key ring',circle,[.006]*33,brass,'Keeper keys',7))
    parts.append(tubing('Suspension chain',[anchor(.459,.467,-.003),ringcenter+Vector((0,0,.041))],[.006,.006],brass,'Keeper keys',7))
    for k in range(5):
        st=ringcenter+Vector(((k-2)*.014,-.008,-.035));en=st+Vector(((k-2)*.011,-.004,-.105-.017*(k%3)))
        parts.append(tubing('Warded key',[st,en,en+Vector((.016,0,.003)),en+Vector((.016,0,.024))],[.005,.005,.006,.005],brass,'Keeper keys',7))
    # A crimson shoulder wrap crosses the back diagonally, below the reconstructed hair.
    vs=[];uv=[];fs=[];H=np.ptp(points[:,2])
    for j in range(7):
        t=j/6
        for k in range(35):
            a=math.pi*k/34;u=.58+.232*(.85+.15*t)*math.cos(a)
            v=.190+.033*math.cos(a)+t*(.105+.025*math.cos(a+.5))
            q=screen(u,v,'back');q.y+=.011*H+.008*H*math.sin(t*math.pi*3+a);vs.append(q)
            uv.append((.43+.126*k/34,1-(.142+.041*t+.010*math.sin(a))))
            if j and k:
                n=len(vs)-1;fs.append((n-36,n-35,n,n-1))
    parts.append(mesh('Diagonal crimson shoulder wrap',vs,fs,face_material,'Spine',uv))
def soften_reverse(obj,group):
    # Average duplicate UV-seam positions together; preserve the registered front and silhouette.
    v=coords(obj);lo=v.min(0);hi=v.max(0);sh=np.ptp(v,axis=0);mid=(hi+lo)/2
    unique,inverse=np.unique(np.round(v,5),axis=0,return_inverse=True)
    ed=np.empty(2*len(obj.data.edges),dtype=np.int32);obj.data.edges.foreach_get('vertices',ed);ed=inverse[ed.reshape(-1,2)];edges=np.concatenate([ed,ed[:,::-1]])
    counts=np.bincount(edges[:,0],minlength=len(unique)).clip(1,None)[:,None]
    use=np.clip((unique[:,1]-mid[1]+sh[1]*.12)/(sh[1]*.42),0,1)[:,None]
    cur=unique.copy()
    for _ in range(7 if group in ('people','mutants') else 4):
        avg=np.stack([np.bincount(edges[:,0],weights=cur[edges[:,1],i],minlength=len(unique)) for i in range(3)],1)/counts
        cur+=(avg-cur)*.32*use
    obj.data.vertices.foreach_set('co',cur[inverse].astype(np.float32).ravel());obj.data.update()
def rear_clothing(record,group):
    # Tailored rear drapery follows cross-sections of this individual's scanned shoulders and hips.
    slug=record['id'];f=record.get('form');plate=w/'march-concepts'/(slug+'.webp')
    if not plate.exists():return
    if f in ('insect','arch','bell','wing','sheet','drum','spindle') and group=='mutants':return
    lo,hi=bounds;H=hi[2]-lo[2];z0=lo[2];z1=hi[2]
    cloak=group=='mutants' or any(x in record['look'].lower() for x in ('cloak','cape','poncho','skirt','long coat','shawl','sail coat'))
    lower=.15 if cloak or record['id']=='alma_tern' else .40
    if f in ('tower','carrier','eel','root','filter','purse','moth'):upper=.71
    else:upper=.80 if group=='mutants' else .76
    if f in ('shell','vessel'):lower=.24
    skip_arms=1.03 if group=='mutants' else .98
    knots=np.linspace(lower,upper,18)
    raw=[]
    for t in knots:
        vv=points[abs(points[:,2]-(z0+t*H))<.021*H]
        if len(vv)<8:raw.append((0,0,0,0));continue
        left,right=np.quantile(vv[:,0],[.10,.90]);rear=vv[vv[:,1]>=np.quantile(vv[:,1],.52)]
        # Width from the back of the coat excludes forearms, equipment, and free fingers.
        if len(rear)>6:left,right=np.quantile(rear[:,0],[.057,.943])
        raw.append((left,right,np.quantile(vv[:,1],.92),np.quantile(vv[:,1],.61)))
    raw=np.array(raw)
    for _ in range(3):raw[1:-1]=(raw[:-2]+raw[1:-1]*2+raw[2:])/4
    panels=7 if cloak else 5
    mat=uv_material(plate)
    for k in range(panels):
        vs=[];uv=[];faces=[]
        p0=(k/panels-.5)*2;p1=((k+1)/panels-.5)*2
        for j,t in enumerate(knots):
            left,right,back,flank=raw[j];width=(right-left)*.53*skip_arms;center=(right+left)*.5
            for h in range(7):
                u=h/6;side=p0+(p1-p0)*u
                x=center+width*side;yy=flank+(back-flank)*max(.03,1-side*side)**.58
                relief=(.014+.018*(1-(t-lower)/(upper-lower)))*H*(.39+.61*math.sin(math.pi*(u+.06)))
                zz=z0+t*H
                if j==0:zz+=H*(.015*math.cos(1.9*k)+.012*math.sin(4.1*h+k))
                q=Vector((x,yy+relief,zz));vs.append(q)
                # Sample a narrow, continuous cloth band from the painted model's lower torso.
                pu=.54+.065*side+.041*(u-.5)
                pv=.46+.30*(1-j/(len(knots)-1))+.022*math.cos(1.6*k)
                if slug=='mavis_latch':pu=.47+.085*side+.033*(u-.5);pv=.51+.29*(1-j/(len(knots)-1))
                uv.append((pu,1-pv))
                if j and h:
                    n=len(vs)-1;faces.append((n-8,n-7,n,n-1))
        kname='Rear drape.'+str(k);top=vs[-4];bottom=vs[3];specify(kname,top,bottom,'Spine' if 'Spine' in rig_bones else 'Root')
        parts.append(mesh('Overlapping rear cloth panel',vs,faces,mat,kname,uv))
def tubing(name,ps,rs,mat,bone,n=9):
    ps=list(map(Vector,ps));vertices=[];faces=[];previous=None
    for i,(q,r) in enumerate(zip(ps,rs)):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
        ref=previous if previous is not None else Vector((1,0,0)) if abs(d.x)<.90 else Vector((0,1,0))
        a=(ref-d*d.dot(ref)).normalized();b=d.cross(a);previous=a
        for j in range(n):vertices.append(q+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*r)
        if i:
            for j in range(n):k=(j+1)%n;faces.append(((i-1)*n+j,(i-1)*n+k,i*n+k,i*n+j))
    faces.extend([tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))])
    return mesh(name,vertices,faces,mat,bone)
def portrait_head(record):
    k=np.array(source_meta['pose2d'])/source_meta['size'];eye=k[[1,2]].mean(0);nose=k[0];ear=k[[3,4]].mean(0);span=max(abs(k[3,0]-k[4,0]),abs(k[1,0]-k[2,0])*2.2)
    if span<.036 or span>.195:return
    cx=.49*eye[0]+.51*ear[0];ey=eye[1]
    width=span*.57;top=ey-span*.71;bottom=ey+span*.98
    if top<0 or bottom>=.72:return
    # Bound the replacement to the head so a prop raised beside it keeps its original geometry.
    bm=bmesh.new();bm.from_mesh(main.data);bm.faces.ensure_lookup_table()
    def cut(q):
        u,v1=uv_point(q);v=1-v1
        if record['id']=='alma_tern':return v<bottom-.09*span and .365<u<.79
        return (top-.10<v<bottom-.09*span) and abs(u-cx)<width*2.00
    fs=[f for f in bm.faces if cut(f.calc_center_median())];bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    peye=screen(cx,ey,'front');pchin=screen(cx,bottom,'front');H=abs(pchin.z-peye.z)
    scale_x=abs(screen(cx+width,ey).x-screen(cx-width,ey).x)*.5
    H=max(H,scale_x*.93);center_y=peye.y+scale_x*.64
    yaw=np.clip((nose[0]-eye[0])/max(.001,width),-.6,.6)
    rows=[(-.97,.25,.38),(-.87,.55,.58),(-.69,.76,.77),(-.47,.89,.89),(-.23,.97,.92),(0,1,.92),(.21,1.02,.96),(.40,1.,.95),(.57,.86,.79),(.69,.60,.59),(.75,.17,.26)]
    vs=[];uv=[];faces=[];N=48
    def bump(x,z,cx,cz,wx,wz):return math.exp(-((x-cx)/wx)**2-((z-cz)/wz)**2)
    for j,(lev,r,depth) in enumerate(rows):
        for n in range(N):
            a=n*2*math.pi/N;xx=math.sin(a)*r;front=math.cos(a)
            zu=lev; uu=cx+xx*width;vv=ey-zu*span
            dy=depth*scale_x*(1.02 if front<0 else .95)
            relief=0
            if front>0:
                relief=.34*bump(xx,zu,.14*yaw,-.22,.18,.26)+.14*bump(xx,zu,.11*yaw,-.34,.28,.13)
                relief+=.09*(bump(xx,zu,-.47,-.31,.30,.26)+bump(xx,zu,.47,-.31,.30,.26))
                relief-=.079*(bump(xx,zu,-.43,-.00,.21,.09)+bump(xx,zu,.43,-.00,.21,.09))
                relief+=.072*bump(xx,zu,0,-.69,.39,.13)
            q=Vector((peye.x+xx*scale_x,center_y-front*dy-scale_x*relief,max(.015,peye.z+lev*H)))
            vs.append(q)
            # Front UVs are individually landmarked. The reverse takes a swatch from the sitter's hair.
            if front<=-.21:uu=cx+width*(.77+.12*math.cos(a));vv=ey-span*(.30+.30*lev)
            uv.append((uu,1-vv))
            if j:
                k2=(n+1)%N;faces.append(((j-1)*N+n,(j-1)*N+k2,j*N+k2,j*N+n))
    faces.extend((tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))))
    skull=mesh('Portrait skull, cheekbones and inset eye sockets',vs,faces,face_material,'Head',uv)
    scalp=simple_material('Dark rear hair',(.050,.032,.022));skull.data.materials.append(scalp)
    for poly in skull.data.polygons:
        col=(poly.index%N);lev=poly.index//N
        if (math.cos(2*math.pi*col/N)<-.20 and lev>=4) or (lev>=8 and math.cos(2*math.pi*col/N)<.61) or poly.index==len(skull.data.polygons)-1:poly.material_index=1
    parts.append(skull)
    necktop=Vector((peye.x,center_y+.01,peye.z-H*.68));neckbase=screen(cx,bottom+span*.43)
    neck=simple_material('Neck in shade',(.201,.112,.071))
    parts.append(tubing('Nape and throat',[neckbase,neckbase.lerp(necktop,.6),necktop],[scale_x*.60,scale_x*.54,scale_x*.62],neck,'Head',16))
    # A fitted scalp with an offset part preserves the rear volume and the silhouette of actual hair.
    color=simple_material('Hair in shade',(.058,.039,.029));rand=np.random.default_rng(int(hashlib.sha256(record['id'].encode()).hexdigest()[:8],16))
    combined=[];faceidx=[]
    for j in range(96):
        ang=j*2*math.pi/96;pers=rand.random()
        start=Vector((peye.x+.19*scale_x*math.sin(ang),center_y-.18*scale_x*math.cos(ang),peye.z+H*(.72+.025*pers)))
        zlev=.27+.20*max(0,math.cos(ang))-.35*max(0,-math.cos(ang))
        tip=Vector((peye.x+scale_x*(.90+.10*pers)*math.sin(ang+.21),center_y-scale_x*.90*math.cos(ang+.21),peye.z+H*zlev))
        mid=start.lerp(tip,.51)+Vector((scale_x*.098*math.sin(ang),-scale_x*.10*math.cos(ang),H*.22))
        side=Vector((math.cos(ang),math.sin(ang),.02))*scale_x*(.055+.018*pers);base=len(combined)
        combined.extend((start,mid-side,mid+side,tip));faceidx.extend(((base,base+1,base+2),(base+1,base+3,base+2)))
    parts.append(mesh('Parted locks across the rear crown',combined,faceidx,color,'Head'))
def groom(record):
    # Real tapered locks follow the surface normal and a rearward growth vector. Each lock inherits its anatomical region.
    rng=np.random.default_rng(int(hashlib.sha256(record['id'].encode()).hexdigest()[:8],16))
    v=coords(main);H=np.ptp(v[:,2]);typ=record['form'];n=1100 if typ in ('boar','wolf','badger') else 620
    normals=np.array([tuple(pt.normal) for pt in main.data.vertices]);eligible=np.flatnonzero((v[:,2]>H*.23)&(normals[:,2]>-.38))
    if not len(eligible):return
    raw=record['id']=='cinder_snout';grouped={};colors=[]
    for k,col in enumerate(((.042,.032,.028),(.085,.059,.042),(.127,.087,.055),(.058,.051,.044))):
        colors.append(simple_material('Weathered fur '+str(k),col))
    headpoint=np.array(rig_bones.get('Head',rig_bones['Root'])[0])
    boneset=[(key,np.array(aa),np.array(bb)) for key,(aa,bb,_) in rig_bones.items() if key!='Root']
    length=.065 if typ in ('boar','wolf','fox') else .037
    for j in rng.choice(eligible,min(n,len(eligible)),replace=False):
        normal=normals[j];pos=v[j];root=Vector(pos+normal*.001)
        k,aa,bb=min(boneset,key=lambda seg:np.linalg.norm(pos-(seg[1]+np.clip((pos-seg[1])@(seg[2]-seg[1])/(np.linalg.norm(seg[2]-seg[1])**2+1e-8),0,1)*(seg[2]-seg[1]))))
        drift=np.array([-.18,.55,-.38]) if raw else np.array([.13,.58,-.39])
        drift+=normal*(.47+.32*rng.random());drift/=np.linalg.norm(drift)+1e-8
        le=H*length*(.65+.98*rng.random());offset=Vector(drift*le)
        mid=root+offset*.49+Vector(normal*le*.13);tip=root+offset
        side=Vector(normal).cross(offset).normalized()*H*(.0026+.0024*rng.random())
        mi=int(rng.choice(4,p=[.41,.31,.16,.12]));verts,faces=grouped.setdefault((k,mi),([],[]));t=len(verts)
        verts.extend((root+side*.39,root-side*.39,mid-side,mid+side,mid+Vector(normal*le*.055),tip));faces.extend(((t,t+1,t+2,t+4),(t,t+4,t+3),(t+4,t+2,t+5),(t+3,t+4,t+5)))
    for (key,mi),(verts,faces) in grouped.items():parts.append(mesh('Clumped guard hair',verts,faces,colors[mi],key))
def cinder_snout():
    # The original worn tusks curve toward both cheekbones, not upward beneath the chin.
    horn=simple_material('Fire-scorched tusk',(.38,.256,.137));dark=simple_material('Soot-black nostril',(.022,.011,.006))
    for s,mapped in [(-1,[(.659,.590),(.616,.556),(.604,.498),(.619,.451)]),(1,[(.85,.595),(.897,.558),(.914,.509),(.903,.465)])]:
        ps=[screen(x,y,'front') for x,y in mapped]
        for n,q in enumerate(ps):q.y-=.019+.013*math.sin(n*math.pi/3)
        key='Tusk.'+str(s);specify(key,ps[0],ps[-1],'Head')
        parts.append(tubing('Chipped upcurving tusk',ps,[.042,.037,.021,.002],horn,key,13))
    for s,(u,v) in enumerate(((.779,.614),(.843,.606))):
        q=screen(u,v,'front');q.y-=.009
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=q);o=bpy.context.object;o.name='Scorched nostril';o.scale=(.016,.013,.021);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.data.materials.append(dark);o.vertex_groups.new(name='Head').add(list(range(len(o.data.vertices))),1,'REPLACE');parts.append(o)
"""Per-portrait controls and solid replacement anatomy for the nineteen remaining Afterward actors."""
def obs(record):
    slug=record['id'];H=np.ptp(points[:,2]);lt=simple_material('Aged cartilage',(.305,.230,.164));dk=simple_material('Deep tissue fold',(.065,.041,.036))
    def at(uv,off=0,depth='front'):
        q=screen(*uv,depth);q.y+=H*off;return q
    def bone(name,aa,bb,parent='Spine'):
        specify(name,at(aa),at(bb),parent);return name
    def tube(name,key,uvs,rad,mat=None,behind=None,n=10):
        vs=[at(u,(behind or [0]*len(uvs))[j]) for j,u in enumerate(uvs)]
        ob=tubing(name,vs,[H*r for r in rad],mat or lt,key,n)
        if mat is None:
            ob.data.materials.clear();ob.data.materials.append(face_material)
            layer=ob.data.uv_layers.new(name='Pigment')
            for loop in ob.data.loops:layer.data[loop.index].uv=uv_point(ob.data.vertices[loop.vertex_index].co)
        parts.append(ob);return ob
    def web(name,key,rim,root,off=-.007):
        vertices=[];faces=[];uv=[]
        for j in range(10):
            t=j/9
            for k,p in enumerate(rim):
                q=(root[0]*(1-t)+p[0]*t,root[1]*(1-t)+p[1]*t)
                vertices.append(at(q,off-.009*math.sin(t*math.pi)*(.6+.4*math.cos(2.2*k))));uv.append((q[0],1-q[1]))
                if j and k:
                    a=len(vertices)-1;d=len(rim);faces.append((a-d-1,a-d,a,a-1))
        parts.append(mesh(name,vertices,faces,face_material,key,uv))
    def void(center,rx,ry,frontonly=False):
        bm=bmesh.new();bm.from_mesh(main.data);bm.faces.ensure_lookup_table();fs=[]
        mid=(bounds[0][1]+bounds[1][1])/2
        for q in bm.faces:
            p=q.calc_center_median();x,vy=uv_point(p);y=1-vy
            if ((x-center[0])/rx)**2+((y-center[1])/ry)**2<1 and (not frontonly or p.y<mid):fs.append(q)
        bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    def disk(name,key,x,y,r1,r2,depth,mat):
        vs=[at((x,y),depth)];fs=[]
        for j in range(33):
            ang=j*math.pi/16;vs.append(at((x+r1*math.cos(ang),y+r2*math.sin(ang)),depth-.004))
            if j:fs.append((0,j,j+1))
        parts.append(mesh(name,vs,fs,mat,key))
    def limb(side,aa,bb,cc,dd=None):
        key=str(side);specify('Arm.'+key,aa,bb,'Spine');specify('Forearm.'+key,bb,cc,'Arm.'+key);specify('Hand.'+key,cc,dd or (cc[0]+.008*side,cc[1]+.045),'Forearm.'+key)
    def glyph_face(p,radius,key):
        vs=[];uv=[];fs=[];height=radius*1.35
        for j in range(15):
            a=j*math.pi/14
            for k in range(30):
                q=2*math.pi*k/30
                xx=p[0]+radius*math.sin(a)*math.cos(q);yy=p[1]-height*math.cos(a)
                pt=at((xx,yy),-.005+.029*math.sin(a)*math.sin(q));vs.append(pt);uv.append((xx,1-yy))
                if j:
                    h=(k+1)%30;fs.append(((j-1)*30+k,(j-1)*30+h,j*30+h,j*30+k))
        parts.append(mesh('Suspended face volume',vs,fs,face_material,key,uv))
    if slug=='harl_tench':
        neck=bone('Sweeping eel neck',(.444,.383),(.535,.17))
        head=bone('Head',(.525,.174),(.594,.052),neck)
        spine=[(.44,.36),(.449,.271),(.478,.194),(.542,.128),(.584,.094)]
        tube('Elongated cervical tendon',neck,spine,[.019,.024,.019,.014,.008],behind=[.019,.012,.01,.008,.008])
        for s,p in [(-1,(.506,.139)),(1,(.549,.121))]:
            tag=bone('Ear fin.'+str(s),p,(p[0]+s*.07,p[1]+.035),neck)
            web('Blind ear membrane',tag,[p,(p[0]+s*.07,p[1]-.046),(p[0]+s*.102,p[1]-.014),(p[0]+s*.083,p[1]+.070),p],p)
        limb(-1,(.366,.362),(.369,.545),(.450,.643));limb(1,(.534,.37),(.55,.511),(.52,.628))
    elif slug=='dorra_clack':
        specify('Head',(.731,.517),(.742,.365),'Spine')
        for j,(st,el,paw) in enumerate([((.329,.379),(.193,.620),(.088,.841)),((.412,.361),(.37,.623),(.281,.802)),((.509,.366),(.451,.602),(.461,.893)),((.590,.411),(.551,.671),(.613,.819)),((.757,.393),(.80,.592),(.802,.883)),((.828,.349),(.918,.584),(.925,.799))]):
            key=bone('Knuckled limb '+str(j),st,el);low=bone('Wrist '+str(j),el,paw,key)
            tube('Exposed long digital tendon',low,[el,((el[0]+paw[0])*.5,(el[1]+paw[1])*.5),paw],[.008,.009,.003],behind=[-.003,-.004,-.004])
            for n in range(3):
                x=paw[0]+(n-1)*.013;yy=paw[1]+.012;tip=(x+.002*(n-1),yy+.021)
                tube('Blank enamel fingernail',low,[(x,yy),tip],[.005,.002],lt,[-.005,-.005])
    elif slug=='nett_ower':
        specify('Head',(.518,.237),(.524,.132),'Spine')
        for s,xx in [(-1,.322),(1,.677)]:
            key=bone('Elevated shoulder.'+str(s),(xx,.429),(xx,.089))
            for j in range(3):
                yy=.081+j*.061;ww=.071+.009*j
                lid=bone('Closing eyelid.'+str(s)+'.'+str(j),(xx-ww,yy),(xx+ww,yy),key)
                ps=[(xx+ww*math.cos(k*math.pi/12),yy-.026*math.sin(k*math.pi/12)) for k in range(13)]
                tube('Leading eyelid fold',lid,ps,[.006]*13,behind=[-.008]*13)
                web('Translucent hood tissue',lid,ps, (xx,yy+.017))
    elif slug=='ebin_yoke':
        specify('Head',(.687,.16),(.759,.186),'Spine');limb(-1,(.442,.23),(.450,.44),(.472,.557));limb(1,(.663,.238),(.682,.383),(.71,.54))
        key=bone('Scapular cradle',(.487,.301),(.497,.103))
        # Concave bowl with a dark floor, two rigid sides and a scalloped headboard.
        vs=[];fs=[];uv=[]
        for j in range(11):
            t=j/10;u=.377+.296*t;top=.074+.079*math.sin(math.pi*t)
            for k in range(9):
                a=k/8;v=top+.058*math.sin(math.pi*a);q=at((u,v),.001+.052*a);vs.append(q);uv.append((u,1-v))
                if j and k:n=len(vs)-1;fs.append((n-10,n-9,n,n-1))
        parts.append(mesh('Open cradle trough',vs,fs,face_material,key,uv))
        for s in (0,1):
            chain=[(.377+.296*k/12,.074+.079*math.sin(math.pi*k/12)) for k in range(13)]
            tube('Cradle top rail',key,chain,[.009]*13,behind=[.055*s]*13)
    elif slug=='carris_vane':
        specify('Head',(.500,.156),(.519,.065),'Spine')
        for s,(a,e,h,hip) in zip((-1,1),[((.425,.225),(.266,.302),(.123,.352),(.391,.512)),((.599,.229),(.725,.325),(.818,.359),(.604,.526))]):
            limb(s,a,e,h)
            key=bone('Grown elbow membrane.'+str(s),a,h,'Arm.'+str(s))
            web('Tense membrane from elbow to hip',key,[a,e,h,(h[0]*.4+hip[0]*.6,.409),hip,a],a)
            for n in range(3):tube('Membrane vein',key,[e,((e[0]+hip[0])*.5+n*.007,.377+n*.018),hip],[.004,.003,.002],behind=[-.009]*3)
    elif slug=='owey_rasp':
        specify('Head',(.491,.163),(.484,.079),'Spine')
        for j in range(4):
            cx=.507+.014*j;cy=.180+.047*j;rx=.035-.005*j;ry=.024-.003*j
            key=bone('Vertical jaw '+str(j),(cx-rx,cy),(cx,cy+ry),'Head')
            disk('Recess of nested jaw',key,cx,cy,rx,ry,-.013,dk)
            outline=[(cx+rx*math.cos(k*math.pi/12),cy+ry*math.sin(k*math.pi/12)) for k in range(25)]
            tube('Nested soft jaw',key,outline,[.006]*25,behind=[-.017]*25)
    elif slug=='illa_rung':
        specify('Head',(.504,.131),(.505,.049),'Spine')
        for s in (-1,1):
            key=bone('Spinal rail.'+str(s),(.50+s*.069,.322),(.50+s*.042,.119))
            ps=[(.50+s*(.066+.014*math.sin(k*math.pi/8)),.322-.204*k/8) for k in range(9)]
            tube('Paired vertebral rail',key,ps,[.009]*9,behind=[-.006]*9)
        for j in range(7):
            yy=.141+.026*j;ww=.046+.019*math.sin(j*math.pi/6)
            if j<6:void((.50,yy+.012),ww*.60,.008)
            key=bone('Finger rung '+str(j),(.50-ww,yy),(.50+ww,yy),'Spine')
            tube('Articulated finger rung',key,[(.50-ww,yy),(.49,yy+.006),(.514,yy-.002),(.50+ww,yy+.005)],[.008,.006,.008,.005],behind=[-.009]*4)
    elif slug=='darr_woad':
        for s,(el,end) in zip((-1,1),[((.418,.386),(.361,.606)),((.641,.398),(.717,.617))]):
            key=bone('Sealed purse.'+str(s),el,end,'Forearm.'+str(s))
            for k in range(5):
                x=end[0]+.034*math.cos(2.4*k);y=end[1]-.025+.041*math.sin(2.4*k)
                ring=[(x+.011*math.cos(q*math.pi/8),y+.013*math.sin(q*math.pi/8)) for q in range(17)]
                tube('Subcutaneous coin',key,ring,[.0026]*17,behind=[-.002]*17)
    elif slug=='uma_sallow':
        for s,(upper,lower,mid) in zip((-1,1),[((.295,.078),(.176,.869),(.429,.446)),((.695,.185),(.850,.879),(.567,.527))]):
            key=bone('Veil spar.'+str(s),upper,lower)
            tube('Bent supporting spar',key,[upper,((upper[0]+lower[0])*.5,.43),lower],[.008,.007,.005],behind=[.007,.006,.005])
            web('Pressed skin curtain',key,[upper,(upper[0]*.6+.50*.4,.099),mid,(mid[0],.683),lower,upper],((upper[0]+mid[0])*.5,.319),-.005)
    elif slug=='jeth_bow':
        key=bone('Black breathing vessel',(.519,.51),(.600,.278))
        q=(.598,.272);tube('Breathing spout',key,[(.58,.305),q,(.61,.245)],[.017,.015,.010],behind=[.002,-.006,-.009])
        for j in range(7):
            x=.445+.021*j;y=.314+.043*math.sin(j*1.8)
            tube('Porcelain fracture',key,[(x,y),(x+.017,y+.03),(x+.011,y+.059)],[.0016,.0019,.001],lt,[-.004]*3)
    elif slug=='sera_tillow':
        for s,(wrist,fan) in zip((-1,1),[((.278,.765),(.204,.912)),((.610,.755),(.622,.920))]):
            key=bone('Branched root foot.'+str(s),wrist,fan,'Shin.'+str(s))
            for j in range(5):
                tip=(fan[0]+(j-2)*.038,fan[1]+.014*math.cos(j))
                mid=((wrist[0]+tip[0])*.5,wrist[1]+.078)
                digit=bone('Root toe.'+str(s)+'.'+str(j),mid,tip,key)
                tube('Root toe',digit,[wrist,mid,tip],[.012,.008,.002],behind=[.005,-.004,-.004])
    elif slug=='orven_tack':
        specify('Head',(.527,.158),(.527,.079),'Spine')
        for s,(top,lower,edge,center) in zip((-1,1),[((.361,.026),(.298,.483),(.175,.246),(.379,.262)),((.703,.024),(.718,.487),(.847,.275),(.666,.25))]):
            key=bone('Stretched drum.'+str(s),top,lower)
            rim=[top,edge,lower,(.532,.349),(.532,.18),top];web('Rib drum',key,rim,center)
            tube('Taut rib rim',key,rim,[.011]*len(rim),behind=[-.007]*len(rim))
    elif slug=='mila_thrum':
        key=bone('Exposed spindle',(.509,.423),(.524,.223))
        void((.535,.321),.054,.081,True)
        tube('Independent spool core',key,[(.524,.229),(.523,.271),(.518,.361),(.512,.410)],[.019,.030,.028,.016],behind=[.015,.009,.008,.015])
        for j in range(6):
            yy=.271+j*.016;tube('Winding spindle ridge',key,[(.496,yy),(.520,yy+.006),(.549,yy)],[.004]*3,lt,[.001,-.011,.001])
        for side,(h,e) in zip((-1,1),[((.167,.284),(.366,.361)),((.908,.265),(.699,.374))]):
            key=bone('Jaw loom.'+str(side),(.526,.124),h,'Spine')
            for j in range(5):tube('Slack pale fibre',key,[(.525+side*.008*j,.116+.013*j),e,h],[.0018,.0015,.0015],lt,[-.009]*3)
    elif slug=='hesta_moor':
        for s,(base,p) in zip((-1,1),[((.395,.221),(.324,.085)),((.599,.293),(.722,.156))]):
            key=bone('Shared torso.'+str(s),(.49,.475),base)
            name='Head' if s==-1 else 'Smaller head';bone(name,base,p,key)
            glyph_face(p,.037 if s==1 else .043,name)
        limb(-1,(.599,.276),(.508,.418),(.428,.555),(.404,.642))
    elif slug=='bodil_knell':
        void((.504,.487),.099,.239)
        for s,side in zip((-1,1),(.285,.728)):
            key=bone('Shoulder-bone arch.'+str(s),(side,.317),(side,.118))
            tube('Pierced shoulder arch',key,[(side,.308),(side-.018*s,.135),(.50+.102*s,.057),(.50,.064)],[.015,.019,.015,.011],behind=[-.004]*4)
        key=bone('Inverted head',(.503,.106),(.508,.198));glyph_face((.507,.175),.033,key)
        key=bone('Cartilage tongue',(.508,.218),(.513,.429),'Inverted head')
        tube('Dangling hour tongue',key,[(.506,.217),(.509,.304),(.514,.418)],[.004,.006,.010],behind=[-.009]*3)
    elif slug=='davo_keel':
        for s in (-1,1):
            key=bone('Scallop shutter.'+str(s),(.500,.186),(.502+.076*s,.049),'Head')
            for j in range(6):
                t=j/5;u=.50+s*(.016+.077*t);v=.024+.067*t
                tube('Scallop ridge',key,[(.505,.171),(.507+.043*s*t,.115),(u,v)],[.009,.008,.003],behind=[-.007]*3)
    elif slug=='fara_winn':
        for s,(top,tip,low) in zip((-1,1),[((.481,.207),(.176,.40),(.19,.833)),((.597,.209),(.738,.408),(.708,.706))]):
            key=bone('Folded growth wing.'+str(s),top,tip)
            web('Layered sheet wing',key,[top,tip,low,(.42+.11*s,.687),top],((top[0]+tip[0])*.5,.363),-.006)
            for k in range(4):tube('Folded panel ray',key,[top,((top[0]+low[0])*.5+.018*k,.426),(low[0]+.028*k,low[1]-.035*k)],[.004,.004,.002],behind=[-.012]*3)
        for j,end in enumerate(((.862,.092),(.851,.160))):
            key=bone('Sensing filament.'+str(j),(.538,.101),end,'Head')
            tube('Sensory filament',key,[(.529,.096),(.663,.043+.023*j),(.755,.048+.041*j),end],[.003,.002,.002,.001],lt,[-.008]*4)
    elif slug=='irin_baleen':
        key=bone('Baleen filter',(.493,.106),(.626,.285),'Head')
        for j in range(22):
            t=j/21;u=.488+.072*t;v=.099+.003*j;ex=.507+.192*t
            tube('Individual filter tooth',key,[(u,v),((u+ex)*.5,.192),(ex,.255+.035*math.sin(math.pi*t))],[.0037,.0030,.0016],lt,[-.008]*3)
        tube('Trough rim',key,[(.482,.229),(.545,.266),(.631,.282),(.702,.271),(.735,.245)],[.012,.009,.011,.009,.006],behind=[-.012]*5)
    elif slug=='cella_under':
        void((.510,.570),.205,.153)
        specify('Head',(.524,.310),(.532,.410),'Spine')
        glyph_face((.531,.374),.043,'Head')
        for s,(hip,knee,foot) in zip((-1,1),[((.35,.289),(.160,.407),(.234,.736)),((.668,.286),(.844,.390),(.821,.753))]):
            key=bone('Fused knee.'+str(s),hip,knee);low=bone('Knee column.'+str(s),knee,foot,key)
            tube('Tensed tendon',low,[knee,((knee[0]+foot[0])*.5+.020*s,.565),foot],[.014,.010,.006],behind=[-.005]*3)

custom={'mavis_latch':mavis}
# START FITTED FACE
def landmark_head(record):
    slug=record['id'];folder=w/'march-source-final'/slug
    path=folder/'face-landmarks.json'
    if not path.exists():return False
    lm=np.array(json.loads(path.read_text()))[:468]
    topology=w/'march-reconstruction-tools/canonical_face_model.obj'
    triangles=[tuple(int(q.split('/')[0])-1 for q in s[2:].split()) for s in topology.read_text().splitlines() if s.startswith('f ')]
    ring=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
    lo,hi=bounds;fr=(hi[0]-lo[0])/(image_bounds[2]-image_bounds[0]);fz=(hi[2]-lo[2])/(image_bounds[3]-image_bounds[1])
    mid=lm[[33,263],:2].mean(0);cx=screen(*mid,'front').x
    rw=fr*np.ptp(lm[ring,0])*.5;face_h=fz*(lm[152,1]-lm[10,1]);zy=screen(*mid,'front').z
    ref_y=screen(*mid,'mid').y-rw*.71;cy=ref_y+rw*.78
    ar=np.empty_like(lm);ar[:,0]=cx+(lm[:,0]-mid[0])*fr;ar[:,2]=zy-(lm[:,1]-mid[1])*fz
    ar[:,1]=ref_y+(lm[:,2]-lm[[33,263],2].mean())*fr*.85
    chin=ar[152,2];browtop=ar[10,2];zy=ar[[33,263],2].mean()
    bm=bmesh.new();bm.from_mesh(main.data)
    roof=browtop+.40*face_h;edge=np.mean(ar[[234,454],0]);cutw=rw*(1.60 if slug in ('joss_ell','mavis_latch') else 1.55)
    def cut(p):
        if slug in ('alma_tern','joss_ell','mavis_latch') and p.z>chin+.035*face_h:return True
        return chin+.02*face_h<p.z<roof+rw*.30 and abs(p.x-edge)<cutw
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if cut(f.calc_center_median())],context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    # Actual subject-specific eye sockets, lid margins, lip rings, nasal bridge, cheekbones and mandible.
    parts.append(mesh('Measured portrait facial musculature',ar,triangles,face_material,'Head',[(u,1-v) for u,v,z in lm]))
    for ring_eye in [[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]:
        rimpos=ar[ring_eye];rimuv=lm[ring_eye,:2];center=rimpos.mean(0);center[1]-=rw*.052
        vs=list(rimpos)+[center];uv=[(u,1-v) for u,v in rimuv]+[(rimuv[:,0].mean(),1-rimuv[:,1].mean())];n=len(rimpos)
        parts.append(mesh('Cornea recessed behind lid margins',vs,[(i,(i+1)%n,n) for i in range(n)],face_material,'Head',uv))
    tex=face_material.node_tree.nodes.get('Image Texture').image
    rgba=np.empty(len(tex.pixels),np.float32);tex.pixels.foreach_get(rgba);pix=rgba.reshape(tex.size[1],tex.size[0],4)[::-1]
    def sample(u,v):
        x=min(tex.size[0]-2,max(1,round(u*(tex.size[0]-1))));y=min(tex.size[1]-2,max(1,round(v*(tex.size[1]-1))))
        return np.median(pix[y-1:y+2,x-1:x+2,:3],axis=(0,1))
    flesh=np.median([sample(*lm[n,:2]) for n in (50,101,123,280,330,352)],axis=0)
    skin=simple_material('Unlit temple and neck skin',np.clip(flesh*.49,.019,.23))
    haircols=[sample(lm[10,0]+d*rw/fr,lm[10,1]-.06*face_h/fz) for d in (-.57,-.25,0,.25,.57)]
    haircol=np.clip(np.percentile(haircols,23,axis=0)*.14,.004,.058)
    if slug in ('mavis_latch','alma_tern','joss_ell'):haircol=np.array((.042,.019,.008)) if slug=='mavis_latch' else np.array((.022,.011,.007))
    hair=[simple_material('Lock '+str(i),np.clip(haircol*c,.008,.42)) for i,c in enumerate((.55,.79,1.1,1.48))]
    def ell(name,center,radii,material,N=20,M=14,tilt=0):
        vs=[];fs=[]
        for k in range(M+1):
            lat=-math.pi*.499+k*math.pi*.998/M
            for j in range(N):
                az=j*math.tau/N;x=math.cos(lat)*math.cos(az)*radii[0];y=math.cos(lat)*math.sin(az)*radii[1];z=math.sin(lat)*radii[2]
                vs.append(Vector(center)+Vector((x*math.cos(tilt)-z*math.sin(tilt),y,x*math.sin(tilt)+z*math.cos(tilt))))
                if k:
                    i=k*N+j;nx=k*N+(j+1)%N;fs.append((i-N,nx-N,nx,i))
        fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
        parts.append(mesh(name,vs,fs,material,'Head'))
    # The back is a round occiput joined to this subject's measured facial boundary. Its shape narrows at the jaw.
    vs=[];faces=[];N=len(ring);cz=(browtop+chin)/2
    for k in range(13):
        a=k/12*math.pi*.498
        for j,n in enumerate(ring):
            x,y,z=ar[n];vs.append((edge+(x-edge)*math.cos(a),y*math.cos(a)+(cy+rw*1.0)*math.sin(a)+cy*(1-math.cos(a)-math.sin(a)),cz+(z-cz)*math.cos(a)+rw*.35*math.sin(a)))
            if k:
                i=k*N+j;nx=k*N+(j+1)%N;faces.append((i-N,nx-N,nx,i))
    parts.append(mesh('Occiput, jaw and temples',vs,faces,skin,'Head'))
    for sign,n in ((-1,234),(1,454)):
        x,y,z=ar[n];ell('Auricle with lobe',(x+sign*rw*.02,y+.075*rw,z+.008*face_h),(rw*.083,rw*.21,face_h*.096),skin)
    base=Vector((edge,cy+.18*rw,chin-.42*face_h));parts.append(tubing('Sternomastoid neck and nape',[base,base+Vector((0,0,.14*face_h)),Vector((edge,cy+.13*rw,chin+.26*face_h))],[rw*.62,rw*.49,rw*.66],skin,'Head',24))
    if slug in ('alma_tern','joss_ell','mavis_latch'):
        nape=screen(*mid,'mid'); nape.z=chin-.35*face_h
        parts.append(tubing('Nape blended into collar',[base+Vector((0,0,.29*face_h)),nape,nape-Vector((0,0,.30*face_h))],[rw*.59,rw*.65,rw*.84],skin,'Head',28))
    rng=np.random.default_rng(int(hashlib.sha256(slug.encode()).hexdigest()[:8],16))
    curl=slug in ('alma_tern','joss_ell') or any(s in record.get('look','').lower() for s in ('curl','woolly','coils'))
    hs=np.array((rw*1.08,rw*1.16,face_h*.63));hc=np.array((edge,cy,zy+face_h*.055))
    # Separate overlapping locks follow a rounded skull, with a high brow hairline and a low nape.
    # Bunched whorls have real radial depth, visible from behind and in profile.

    # Closely interwoven tapered strands curl away from their part, exposing the forehead and ears.
    for j in range(230 if curl else 180):
        a=j*2.399963+rng.uniform(-.071,.071);b=(j+.3)/(230 if curl else 180)
        bottom=.86*max(0.,math.cos(a))-.47*max(0.,-math.cos(a))+.025
        lat=bottom+(math.pi/2-bottom)*b
        vs=[];rad=rw*(.040+.045*rng.random());count=12
        for t in np.linspace(0,1,count):
            angle=a+.24*math.sin(t*math.pi*1.8+j*.42)+.21*t
            drop=(.31+.22*(j%5)/5)*t;latitude=lat-drop
            n=np.array((math.sin(angle)*math.cos(latitude),-math.cos(angle)*math.cos(latitude),math.sin(latitude)))
            pos=hc+hs*n*(1.05+.055*math.sin(t*math.pi*2.6+j*.65))
            vs.append(Vector(pos))
        rr=[rad*(.16+.84*math.sin(math.pi*(.04+.89*t))**.62)*(1-.36*t) for t in np.linspace(0,1,count)]
        parts.append(tubing('Loose lock at the crown',vs,rr,hair[j%4],'Head',6))
    if slug in ('joss_ell','mavis_latch','alma_tern'):
        for j in range(65):
            a=j*2.39996
            if math.cos(a)>.64:continue
            length=(1.27 if slug=='mavis_latch' else .84 if slug=='joss_ell' else .59)*face_h*(.67+.33*rng.random());side=math.sin(a)
            pp=[]
            for t in np.linspace(0,1,18):
                theta=a+.11*math.sin((4 if slug=='mavis_latch' else 9)*t+j)
                pp.append(Vector((edge+rw*math.sin(theta)*(1.05+.25*math.sin(t*math.pi)),cy-rw*math.cos(theta)*(1.07+.18*t),zy+.30*face_h-t*length)))
            rad=rw*(.042+.032*rng.random());parts.append(tubing('Loose hair descending behind ear',pp,[rad*(1-.82*t) for t in np.linspace(0,1,len(pp))],hair[j%4],'Head',7))
    if slug=='alma_tern':
        for j in range(20):
            a=j*2.39996;ell('Pinned coil at nape',(edge+rw*(-.20+.36*math.cos(a)),cy+rw*(1.07+.18*math.sin(a)),zy+face_h*(.11+.18*math.sin(a))),(rw*.20,rw*.23,rw*.17),hair[j%4],10,8,a)
    return True

def tailor_reverse(record):
    slug=record['id'];tex=face_material.node_tree.nodes.get('Image Texture').image
    rgba=np.empty(len(tex.pixels),np.float32);tex.pixels.foreach_get(rgba);im=rgba.reshape(tex.size[1],tex.size[0],4)[::-1];h,wid=im.shape[:2]
    source={'alma_tern':[(.53,.31),(.53,.53),(.50,.73)],'joss_ell':[(.48,.32),(.52,.47),(.48,.70)],'mavis_latch':[(.459,.158),(.414,.59),(.52,.78)]}.get(slug,[(.51,.34),(.52,.51),(.53,.68)])
    def textile(i):
        u,v=source[i];patch=im[max(0,int(v*h)-6):min(h,int(v*h)+7),max(0,int(u*wid)-6):min(wid,int(u*wid)+7),:3]
        col=np.clip(np.median(patch.reshape(-1,3),axis=0),.012,.59)
        if slug=='alma_tern' and i==1:col=np.array((.15,.052,.026))
        rng=np.random.default_rng(472+i);s=160;y,x=np.indices((s,s))
        grain=.9+.06*np.sin(x*math.pi*.5)+.045*np.cos(y*math.pi*.50+x*math.pi*.5)+rng.normal(0,.075,(s,s))
        pix=np.ones((s,s,4),np.float32);pix[:,:,:3]=np.clip(col*grain[:,:,None],0,1)
        image=bpy.data.images.new('Weathered weave '+str(i),s,s,alpha=False);image.pixels.foreach_set(pix.ravel());image.pack()
        mat=simple_material('Reverse fabric '+str(i),col);texnode=mat.node_tree.nodes.new('ShaderNodeTexImage');texnode.image=image;mat.node_tree.links.new(texnode.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        return mat
    fabrics=[textile(i) for i in range(3)]
    z0,z1=bounds[:,2];H=z1-z0
    for obj in [main]+[o for o in parts if 'rear cloth' in o.name.lower() or 'shoulder wrap' in o.name.lower()]:
        data=obj.data;uv=data.uv_layers.active
        if not uv:uv=data.uv_layers.new()
        fi=len(data.materials)
        for material in fabrics:data.materials.append(material)
        for face in data.polygons:
            q=face.center;z=(q.z-z0)/H
            if obj==main and (z>.85 or z<.12 or face.normal.y<.13 or q.y<bounds[0,1]+np.ptp(bounds[:,1])*.34):continue
            face.material_index=fi+(0 if z>.59 else 1 if z>.35 else 2)
            for lid in face.loop_indices:
                co=data.vertices[data.loops[lid].vertex_index].co
                uv.data[lid].uv=(co.x*3+co.y*.86,co.z*3)

def match_reverse(record):
    slug=record['id'];path=w/'march-back-paintings'/(slug+'-rear.webp')
    if not path.exists():return
    record['rear_sha']=hashlib.sha256(path.read_bytes()).hexdigest()
    mat=uv_material(path);mat.name='Reverse portrait, independent registration'
    lo,hi=bounds;H=hi[2]-lo[2];subset=[main]+[o for o in parts if any(t in o.name.lower() for t in ('rear cloth','shoulder wrap','temples','nape and throat'))]
    ranges={}
    for obj in subset:
        data=obj.data;uv=data.uv_layers.active or data.uv_layers.new();fi=len(data.materials);data.materials.append(mat)
        for poly in data.polygons:
            c=poly.center;u,v0=uv_point(c);v=1-v0;key=(round(u*54)/54,round(v*54)/54)
            if key not in ranges:ranges[key]=(screen(*key,'front').y,screen(*key,'back').y)
            front,rear=ranges[key]
            yfrac=(c.y-front)/max(.014,rear-front)
            if obj==main and (yfrac<.43 or (poly.normal.y<-.38 and yfrac<.70)):continue
            poly.material_index=fi
            for lid in poly.loop_indices:
                pos=data.vertices[data.loops[lid].vertex_index].co;pu,pv=uv_point(pos)
                uv.data[lid].uv=(1-pu,pv)
    if slug=='alma_tern':
        leather=simple_material('Oiled apron leather',(.072,.033,.016));brass=simple_material('Strap fittings',(.17,.105,.045),.52)
        # The reverse painting supplies the crossing apron braces and their actual stitching.
        for i,(a,b) in enumerate([((.463,.152),(.598,.337)),((.571,.154),(.433,.341))]):
            vs=[];fs=[];uvs=[]
            for j,t in enumerate(np.linspace(0,1,20)):
                for sign in (-1,1):
                    u=a[0]+(b[0]-a[0])*t+.009*sign;v=a[1]+(b[1]-a[1])*t
                    q=screen(1-u,v,'back');q.y+=H*.003;vs.append(q);uvs.append((u,1-v))
                if j:
                    n=len(vs)-1;fs.append((n-3,n-2,n,n-1))
            parts.append(mesh('Crossed apron brace',vs,fs,mat,'Spine',uvs))

def named_tools(record):
    slug=record['id']
    if slug not in ('alma_tern','joss_ell'):return
    H=np.ptp(points[:,2])
    def uvpx(u,v):return screen(u/627,v/627,'front')
    iron=simple_material('Aged black iron',(.041,.031,.025),.57);oak=simple_material('Oak frame sides',(.078,.044,.023))
    if slug=='alma_tern':
        grip=uvpx(209,120);root=uvpx(199,406);root.y=grip.y-H*.028
        def shape(x,y,z=0):
            pt=uvpx(x,y);pt.y=grip.y+(y-120)/286*(root.y-grip.y)+z;return pt
        def cut(u,v):
            x,y=u*627,v*627
            return (y>385 and 98<x<265 and x<266-(y-395)*.073) or (y<394 and 168<x<222 and (y<152 or y>218 or x<202))
        matname='Bread peel';sign='-1';specify(matname,grip,root,'Hand.'+sign)
        blade=[(196,388),(216,394),(248,406),(259,422),(252,462),(240,554),(233,580),(218,593),(142,588),(131,578),(130,555),(142,435),(145,418),(157,404),(182,394)]
        vs=[];uv=[];fs=[];n=len(blade)
        for z in (0,H*.008):
            for x,y in blade:vs.append(shape(x,y,z));uv.append((x/627,1-y/627))
        fs+=[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        obj=mesh('Etched iron oven blade',vs,fs,face_material,matname,uv);obj.data.materials.append(iron)
        for f in obj.data.polygons:f.material_index=int(f.index!=0)
        parts.append(obj)
        parts.append(tubing('Continuous iron handle',[shape(198,409),shape(203,300),shape(210,144),shape(211,80)],[H*.008,H*.0083,H*.008,H*.007],iron,matname,14))
        ring=[shape(212+13*math.cos(a),76+16*math.sin(a)) for a in np.linspace(0,math.tau,36)]
        parts.append(tubing('Open hanging eye',ring,[H*.004]*len(ring),iron,matname,9))
    else:
        grip=uvpx(435,178);matname='Glazier sash';specify(matname,grip,uvpx(424,450),'Hand.1')
        def cut(u,v):
            x,y=u*627,v*627
            return 154<y<480 and 370-(y-153)*.098<x<508 and (y>196 or x<419 or x>449)
        def shape(x,y,z=0):
            pt=uvpx(x,y);pt.y=grip.y+(y-178)/290*H*.035+(x-435)/123*H*.11+z;return pt
        def plank(label,poly):
            vs=[];uv=[];n=len(poly)
            for z in (0,H*.016):
                for x,y in poly:vs.append(shape(x,y,z));uv.append((x/627,1-y/627))
            fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
            o=mesh(label,vs,fs,face_material,matname,uv);o.data.materials.append(oak)
            for f in o.data.polygons:f.material_index=int(f.index!=0)
            parts.append(o)
        for label,quad in [('Left stile',[(381,151),(399,158),(382,464),(359,460)]),('Right stile',[(477,190),(493,196),(478,480),(465,477)]),('Head rail',[(395,158),(479,190),(478,207),(393,178)]),('Lower rail',[(380,435),(465,456),(465,477),(380,460)]),('Mid rail',[(388,278),(476,303),(474,315),(387,291)]),('Mullion',[(433,191),(439,194),(424,445),(417,444)])]:plank(label,quad)
        glass=simple_material('Old window glass',(.20,.28,.28));bs=glass.node_tree.nodes['Principled BSDF'];bs.inputs['Alpha'].default_value=.24;bs.inputs['Roughness'].default_value=.27
        for poly in [[(399,179),(431,190),(427,284),(394,276)],[(440,195),(476,207),(470,297),(435,286)],[(392,294),(426,304),(417,436),(384,430)],[(434,304),(470,316),(465,450),(426,441)]]:
            parts.append(mesh('Individually glazed pane',[shape(x,y,H*.007) for x,y in poly],[(0,1,2,3)],glass,matname))
    bm=bmesh.new();bm.from_mesh(main.data);fs=[]
    for f in bm.faces:
        u,v=uv_point(f.calc_center_median())
        if cut(u,1-v):fs.append(f)
    bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
def measured_hands(record):
    slug=record['id'];p=w/'march-source-final'/slug/'hand-landmarks.json'
    if not p.exists():return
    H=np.ptp(points[:,2]);handdata=json.loads(p.read_text());bm=bmesh.new();bm.from_mesh(main.data)
    if slug=='joss_ell' and '1' not in handdata:
        # Gloved wrist and four knuckles resting over the top of the window, digitized in source pixels.
        raw=[(424,165),(425,169),(426,175),(425,180),(422,182),(434,164),(438,169),(436,177),(433,184),(438,165),(444,171),(442,179),(438,187),(443,166),(448,173),(445,181),(442,187),(446,169),(452,176),(449,181),(446,186)]
        handdata['1']=[[x/627,y/627,-.001*(j%4)] for j,(x,y) in enumerate(raw)]
    for side,row in handdata.items():
        h=np.array(row);pixelspan=np.ptp(h[:,:2],axis=0)
        if max(pixelspan)>.19 or max(pixelspan)<.022:continue
        root=screen(*h[0,:2],'front');factor=np.ptp(bounds[:,0])/(image_bounds[2]-image_bounds[0]);verts=[]
        for u,v,z in h:
            q=screen(u,v,'front');q.y=root.y+z*factor-H*.003;verts.append(q)
        near=Vector(np.mean(verts,axis=0));handlen=(verts[0]-verts[9]).length;sign='Hand.'+side
        if handlen<.013*H:continue
        coords2=h[:,:2];front=root.y+H*.012;fs=[]
        for f in bm.faces:
            pt=f.calc_center_median()
            if pt.y>front:continue
            u,v=uv_point(pt);q=np.array([u,1-v])
            if np.any(np.linalg.norm((coords2-q)/np.maximum(.015,.46*pixelspan),axis=1)<.67):fs.append(f)
        bmesh.ops.delete(bm,geom=fs,context='FACES')
        specify(sign,verts[0],verts[9],'Forearm.'+side)
        col=(.245,.115,.070) if slug not in ('mavis_latch',) else (.20,.115,.078)
        skin=simple_material('Tinted finger skin',col)
        cuffs={'alma_tern':{'-1':(197,176,18),'1':(445,173,21)},'joss_ell':{'-1':(228,304,13),'1':(413,154,13)},'mavis_latch':{'-1':(229,216,11),'1':(492,218,12)}}
        if slug in cuffs:
            sx,sy,sr=cuffs[slug][side];base=screen(sx/627,sy/627,'mid');radius=sr/627*factor
            # Elliptical forearm volume fills the full interval from rolled sleeve to carpal bones.
            middle=base.lerp(verts[0],.45);middle.y+=H*.004;end=verts[0].lerp(verts[9],.18)
            obj=tubing('Anatomical wrist and forearm',[base,middle,verts[0],end],[radius,radius*.81,max(radius*.50,handlen*.30),max(radius*.45,handlen*.30)],skin,'Forearm.'+side,20);parts.append(obj)
            pts=[np.array(v.co) for v in obj.data.vertices];layer=obj.data.uv_layers.new();obj.data.materials.append(face_material)
            for poly in obj.data.polygons:
                if poly.normal.y<-.23:
                    poly.material_index=1
                    for lid in poly.loop_indices:
                        q=pts[obj.data.loops[lid].vertex_index];layer.data[lid].uv=uv_point(q)
        knots=[verts[i] for i in (0,1,5,9,13,17)];top=[q+Vector((0,-handlen*.12,0)) for q in knots];end=[q+Vector((0,handlen*.15,0)) for q in knots];n=len(knots)
        uv=[(h[i,0],1-h[i,1]) for i in (0,1,5,9,13,17)]*2
        fs=[(0,1,2),(0,2,3),(0,3,4),(0,4,5)]+[(6,8,7),(6,9,8),(6,10,9),(6,11,10)]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
        parts.append(mesh('Painted metacarpals and heel of hand',top+end,fs,face_material,sign,uv))
        for k,digit in enumerate(('Thumb','Index','Middle','Ring','Little')):
            chain=verts[1+4*k:5+4*k];name=digit+'.'+side;specify(name,chain[0],chain[-1],sign)
            r=max(handlen*.072,H*.0025)*(1.12 if k==0 else .88 if k==4 else 1)
            parts.append(tubing(digit+' articulated knuckles',chain,[r*1.12,r,r*.91,r*.70],skin,name,10))
    bm.to_mesh(main.data);bm.free();main.data.update()

# END FITTED FACE
def fit_and_export(record,group,folder):
    global main
    rig_data=bpy.data.armatures.new(record['name']+' articulated skeleton');rig=bpy.data.objects.new(record['name'],rig_data);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for name,(a,b,parent) in rig_bones.items():
        bone=rig_data.edit_bones.new(name);bone.head=a;bone.tail=b if (b-a).length>.003 else a+Vector((.002,0,.05))
    for name,(_,_,parent) in rig_bones.items():
        if parent:rig_data.edit_bones[name].parent=rig_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    pv=coords(main);H=np.ptp(pv[:,2]);names=list(rig_bones);dist=[]
    for name,(a,b,parent) in rig_bones.items():
        a=np.array(a);b=np.array(b);line=b-a;length=np.linalg.norm(line);u=np.clip(((pv-a)@line)/(length**2+1e-9),0,1)
        delta=pv-a-u[:,None]*line
        distances=np.sqrt((delta**2).sum(1))
        if name in ('Root','Spine'):distances*=.70
        if name.startswith(('Hand','Implement','Dorsal detail')):distances*=1.15
        if name.startswith('Shutter') and record['id']=='mavis_latch':distances+=H
        dist.append(distances)
    dist=np.stack(dist,axis=1);idx=np.argpartition(dist,3,axis=1)[:,:4] if len(names)>=4 else np.argsort(dist,axis=1)
    smallest=np.take_along_axis(dist,idx,axis=1)
    weights=np.exp(-np.clip((smallest-smallest.min(axis=1)[:,None])/(H*.025),0,40));weights[weights<.025]=0
    weights/=weights.sum(axis=1)[:,None]
    groups=[main.vertex_groups.new(name=n) for n in names]
    for col in range(idx.shape[1]):
        for j in np.where(weights[:,col]>0)[0]:groups[idx[j,col]].add([int(j)],float(weights[j,col]),'REPLACE')
    for obj in [main,*parts]:
        obj.parent=rig;mod=obj.modifiers.new('Painted actor rig','ARMATURE');mod.object=rig
    bpy.context.view_layer.update()
    packed_points=np.concatenate([coords(obj) for obj in [main,*parts]])
    bpy.ops.export_scene.gltf(filepath=str(stage_root / record['id'] / 'model.glb'),export_format='GLB',export_animations=False,export_image_format='JPEG',export_image_quality=93)


