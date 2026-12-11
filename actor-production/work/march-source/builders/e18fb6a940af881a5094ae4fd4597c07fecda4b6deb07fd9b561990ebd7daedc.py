"""Fit an original March rig to a painted volume, then reimport and exercise the exported skin."""
from pathlib import Path
import bpy,sys,numpy as np,math,json,hashlib,time,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
w=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:];out=w/'march-painted-candidates';out.mkdir(exist_ok=True)
repo=Path.home()/'.codex/worktrees/actor-catalog/GAME'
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
    if group=='people' and source_meta['pose2d']:portrait_head(record)
    if slug in custom:custom[slug]()
    if group=='enemies' and record['form'] in ('boar','hound','wolf','rat','fox','hare','stag','badger','cat','otter','ram'):groom(record)
    if slug=='cinder_snout':cinder_snout()
    if group in ('people','mutants'):rear_clothing(record,group)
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
        hinge=.447 if s==-1 else .732;inner=.586 if s==-1 else .612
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
custom={'mavis_latch':mavis}
def fit_and_export(record,group,folder):
    global main
    rig_data=bpy.data.armatures.new(record['name']+' articulated skeleton');rig=bpy.data.objects.new(record['name'],rig_data);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for name,(a,b,parent) in rig_bones.items():
        bone=rig_data.edit_bones.new(name);bone.head=a;bone.tail=b if (b-a).length>.003 else a+Vector((.002,0,.05))
        if parent:bone.parent=rig_data.edit_bones[parent]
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
    path=out/(record['id']+'.glb');bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False)
    context.update(out=out,buckets={'art':[packed_points]})
    context['render'](record,group)
    data=context['verify_export'](record,path)
    data.update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),sourcePainting=source_meta['sha256'],sourceMesh=hashlib.sha256((folder/('surfaced.glb' if (folder/'surfaced.glb').exists() else 'painted.glb')).read_bytes()).hexdigest(),builder=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),sourceFitted=True,customMechanics=list(rig_bones)[-2:],views={v:hashlib.sha256((out/(record['id']+'-'+v+'.webp')).read_bytes()).hexdigest() for v in ('study','side','rear','combat')})
    (out/(record['id']+'-verified.json')).write_text(json.dumps(data,indent=2))
    print('Reimported and posed painted source',record['id'],data['sha256'],flush=True)
if __name__=='__main__':
    for slug in [a for a in args if not a.startswith('--')]:
        rec,group,d=setup(slug,'--draft' in args);fit_and_export(rec,group,d)

