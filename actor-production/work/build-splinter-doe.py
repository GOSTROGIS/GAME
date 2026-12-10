"""Build the hollow Splinter Doe from individually solid, rigidly attached wood shards."""
import bpy,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/splinter_doe'
rgba=bpy.data.images.load(str(d/'recovered-cutout.png'))
W,H=rgba.size;buf=np.empty(W*H*4,dtype=np.float32);rgba.pixels.foreach_get(buf)
pix=buf.reshape(H,W,4)[::-1]
# Pin the projected coordinates to the 630 x 420 concept study.
iw,ih=630,420
px=np.minimum(W-1,(np.arange(iw)*W/iw).astype(int));py=np.minimum(H-1,(np.arange(ih)*H/ih).astype(int))
art=pix[py[:,None],px];rgb=art[:,:,:3];alpha=art[:,:,3]
lum=rgb.max(2);gy,gx=np.gradient(lum)
rng=np.random.default_rng(462)
bpy.ops.wm.read_factory_settings(use_empty=True)
def world(x,y,z):return np.array([(x-310)/380,-z/380,(250-y)/380])
rig=bpy.data.objects.new('Splinter Doe',bpy.data.armatures.new('Suspended wooden anatomy'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
segments=[];names=[]
def joint(name,a,b,parent=None):
    j=rig.data.edit_bones.new(name);j.head=world(*a);j.tail=world(*b)
    if parent:j.parent=rig.data.edit_bones[parent]
    segments.append((name,np.array(a),np.array(b)));names.append(name)
joint('spine',(329,217,0),(208,221,0));joint('shoulders',(208,221,0),(175,204,0),'spine')
joint('neck',(175,204,0),(162,155,0),'shoulders');joint('head',(162,155,0),(119,163,0),'neck')
joint('ear.near',(179,123,5),(207,96,12),'head');joint('ear.far',(149,124,-4),(128,95,-12),'head')
routes={
'fore.far':[(171,230,-15),(167,255,-17),(120,263,-22),(87,316,-23),(72,343,-25)],
'fore.near':[(194,222,16),(198,255,22),(150,286,23),(116,359,21),(106,379,23)],
'hind.near':[(334,218,17),(309,275,20),(351,309,23),(376,362,26),(389,385,25)],
'hind.far':[(349,217,-14),(360,272,-18),(394,289,-22),(428,350,-21),(450,372,-21)]}
for n,path in routes.items():
    parent='shoulders' if n.startswith('fore') else 'spine'
    for a,b,s in zip(path,path[1:],['hip','knee','ankle','hoof']):
        label=n+'.'+s;joint(label,a,b,parent);parent=label
joint('tail.root',(349,189,0),(407,188,2),'spine')
joint('tail.fan',(407,188,2),(449,257,8),'tail.root')
joint('shadow.thread',(449,253,8),(551,215,15),'tail.fan')
joint('shadow.arc',(551,215,15),(608,94,28),'shadow.thread')
bpy.ops.object.mode_set(mode='OBJECT')
seg={n:(a,b) for n,a,b in segments}
def region(x,y):
    if x>479:return 'shadow.arc' if x>=506 else 'shadow.thread'
    if x>411 and y>205 and y<279 or x>365 and y<223:return 'tail.fan' if x>399 else 'tail.root'
    if x<214 and y<180:
        if y<123:return 'ear.near' if x>163 else 'ear.far'
        return 'head'
    if x<207 and y<213:return 'neck'
    if y>249 and (x<202 or x>290):
        chain=[n for n in seg if n.startswith('fore.' if x<202 else 'hind.')]
        def distance(n):
            a,b=seg[n];v=b[:2]-a[:2];delta=np.array([x,y])-a[:2]
            return np.linalg.norm(delta-np.clip(delta@v/(v@v),0,1)*v)
        return min(chain,key=distance)
    return 'shoulders' if x<211 else 'spine'
verts=[];faces=[];colors=[];members={}
def shard(center,u,v,n,length,width,depth,color,bone):
    start=len(verts);ids=[]
    def vertex(offset,shade):
        ids.append(len(verts));verts.append(world(*(center+offset)))
        colors.append([*np.clip(color*shade,0,1),1])
    vertex(-u*length,.68)
    for k,(along,rad) in enumerate([(-.47,.82),(.26,1)]):
        for j in range(3):
            theta=2*math.pi*j/3+.20*k
            vertex(u*length*along+v*width*rad*math.cos(theta)+n*depth*rad*math.sin(theta),.77+.22*math.cos(theta-.2)+.08*k)
    vertex(u*length,.87)
    for j in range(3):
        nxt=(j+1)%3
        faces.extend([(start,start+1+nxt,start+1+j),(start+1+j,start+1+nxt,start+4+nxt,start+4+j),(start+4+j,start+4+nxt,start+7)])
    members.setdefault(bone,[]).extend(ids)
active=alpha>.4
for y in range(4,ih-4,3):
    for x in range(4,iw-4,3):
        xx=x+int(rng.integers(-1,2));yy=y+int(rng.integers(-1,2))
        if not active[yy,xx]:continue
        name=region(xx,yy)
        if name.startswith('shadow'):continue
        a,b=seg[name];vec=b-a;t=np.clip((np.array([xx,yy])-a[:2])@vec[:2]/(vec[:2]@vec[:2]),0,1)
        z=a[2]+vec[2]*t
        # Pair flakes on either side of the empty rib cage and head. The limbs
        # follow separate depth curves even where their silhouettes cross.
        if name in ('spine','shoulders'):
            section=math.sqrt(max(.04,1-((xx-261)/115)**2-((yy-225)/57)**2))
            radius=6+23*section
        elif name in ('head','neck'):radius=7
        elif name.startswith('shadow'):radius=1.4
        else:radius=3.5
        roi=np.s_[yy-2:yy+3,xx-2:xx+3];dx=gx[roi].ravel();dy=gy[roi].ravel()
        angle=.5*math.atan2(2*(dx@dy),(dx@dx)-(dy@dy))+math.pi/2
        if (dx@dx+dy@dy)<1e-7:angle=math.atan2(vec[1],vec[0])
        col=rgb[yy,xx];col=np.maximum(col,[.020,.012,.007])
        for sign in (-1,1):
            zz=z+sign*radius+float(rng.uniform(-1.7,1.7))
            direction=angle+rng.uniform(-.19,.19)
            u=np.array([math.cos(direction),math.sin(direction),rng.uniform(-.38,.38)]);u/=np.linalg.norm(u)
            v=np.cross([0,0,1],u);v/=np.linalg.norm(v);normal=np.cross(u,v)
            shard(np.array([xx,yy,zz]),u,v,normal,rng.uniform(2.9,5.9),rng.uniform(1,2.3),rng.uniform(1.1,2),col*(1.08 if sign>0 else .76),name)
# The detached iron-tree shadow curves in depth; use an unbroken ribbon.
curve=[(451,250,7,0.65),(486,239,11,.8),(519,226,14,.9),(544,217,16,1.1)]
arc=[(503,278,12,.9),(531,269,15,5),(548,258,21,7),(551,239,26,7),(548,222,24,7),(556,210,21,8),(576,197,16,9),(588,186,14,9),(588,168,15,8),(581,145,19,7),(580,128,23,7),(584,113,25,6),(607,94,28,.8)]
for path,bone_name in [(curve,'shadow.thread'),(arc,'shadow.arc')]:
    offset=len(verts)
    for i,(x,y,z,r) in enumerate(path):
        before=path[max(0,i-1)];after=path[min(len(path)-1,i+1)]
        u=np.array([after[0]-before[0],after[1]-before[1]],dtype=float);u/=np.linalg.norm(u)
        for j in range(8):
            a=2*math.pi*j/8
            verts.append(world(x-u[1]*r*math.cos(a),y+u[0]*r*math.cos(a),z+max(.45,r*.24)*math.sin(a)))
            colors.append([.026,.022,.027,1]);members.setdefault(bone_name,[]).append(len(verts)-1)
            if i:faces.append((offset+(i-1)*8+j,offset+(i-1)*8+(j+1)%8,offset+i*8+(j+1)%8,offset+i*8+j))
mesh=bpy.data.meshes.new('Carved wood fragments');mesh.from_pydata(verts,[],faces);mesh.update()
obj=bpy.data.objects.new('Splinter coat and iron-tree shadow',mesh);bpy.context.collection.objects.link(obj)
col=mesh.color_attributes.new(name='Wood tones',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color',np.asarray(colors,dtype=np.float32).ravel())
mat=bpy.data.materials.new('Glasswood');mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF')
attr=mat.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name=col.name;mat.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.47
mesh.materials.append(mat);obj.parent=rig;obj.modifiers.new('Suspended shards','ARMATURE').object=rig
for n,idx in members.items():obj.vertex_groups.new(name=n).add(idx,1,'REPLACE')
dest=d/'splinter-doe-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('spine'))
def pts():
    bpy.context.view_layer.update();m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices])
rest=pts();span=np.ptp(rest[:,0]);edges=np.array([e.vertices[:] for e in obj.data.edges]);initial=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1);valid=initial>span*1e-5
report={}
for n,target in [(n+'.hip',n+'.hoof') for n in routes]+[('neck','head'),('tail.root','tail.fan'),('shadow.arc','shadow.arc')]:
    joint=rig.pose.bones[n];joint.rotation_mode='XYZ';joint.rotation_euler.x=.30;pose=pts()
    vg=obj.vertex_groups[target].index;ids=[v.index for v in obj.data.vertices if any(g.group==vg for g in v.groups)]
    length=np.linalg.norm(pose[edges[:,0]]-pose[edges[:,1]],axis=1)
    travel=float(np.max(np.linalg.norm(pose[ids]-rest[ids],axis=1))/span)
    strain=float(np.quantile(abs(length[valid]/initial[valid]-1),.999))
    assert len(ids)>12 and travel>.01 and strain<.001,(n,len(ids),travel,strain)
    report[n]=dict(vertices=len(ids),peakTravel=travel,edgeError999=strain);joint.rotation_euler.x=0
(d/'splinter-pose-review.json').write_text(json.dumps(report,indent=2))
print(len(verts),'vertices;',len(report),'rigid-fragment pose checks')

