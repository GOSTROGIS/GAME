"""Finish distal skinning and restore identifiable equipment on the measured cast rigs."""
from pathlib import Path
import sys,math,bpy,bmesh,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent;slug=sys.argv[-1];d=w/'actor-drafts/cast'/slug;out=w/'polished-renders'/slug;out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/'landmark-traced-distal-torso-inset-spread-0.085-rig.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
pp=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);lo=pp.min(0);hi=pp.max(0);c=(lo+hi)/2;u=max(hi[0]-lo[0],hi[2]-lo[2])*1.16/480
def view(p):return (240+(p[0]-c[0])/u,240-(p[2]-c[2])/u)
def at(x,y,z):return Vector((c[0]+(x-240)*u,z,c[2]+(240-y)*u))
def trim(fn):
    bm=bmesh.new();bm.from_mesh(m.data);cut=[v for v in bm.verts if fn(*view(m.matrix_world@v.co))]
    bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(m.data);bm.free()
def low(x,y,vertices):return np.interp(y,[p[0] for p in vertices],[p[1] for p in vertices])>x
if slug=='torren_vale':
    trim(lambda x,y:(230<y and low(x,y,[(230,185),(291,184),(337,183),(351,199),(379,201),(401,191),(417,181),(436,177)])) or (243<y<326 and x>283))
if slug=='neris_thorn':
    trim(lambda x,y:(x<159 and y<169) or (y>190 and low(x,y,[(190,189),(255,181),(316,184),(337,198),(364,202),(389,199),(410,195),(426,180),(436,174)])))
if slug=='cal_harrow':
    trim(lambda x,y:(y>235 and x<(155 if y<354 else 180) and y<420) or (y>252 and x>np.interp(y,[252,265,296,317,329],[306,295,289,296,334]) and y<330))
def material(name,base,metal,rough):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;s=mat.node_tree.nodes.get('Principled BSDF')
    s.inputs['Base Color'].default_value=(*base,1);s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough;return mat
wood=material('Worn walnut',(.105,.060,.027),.05,.71)
iron=material('Aged iron',(.073,.071,.060),.77,.46)
brass=material('Worn brass',(.24,.151,.069),.74,.43)
leather=material('Russet braided leather',(.153,.096,.049),.09,.77)
def bind(o,bone):
    g=o.vertex_groups.new(name=bone);g.add([v.index for v in o.data.vertices],1,'REPLACE');o.parent=rig;o.modifiers.new('Hand attachment','ARMATURE').object=rig
def tube(label,pts,radii,mat,bone,closed=False,sides=10):
    vs=[];fs=[];L=len(pts)
    for i,p in enumerate(pts):
        a=pts[(i-1)%L] if i or closed else p;b=pts[(i+1)%L] if i<L-1 or closed else p
        t=(b-a).normalized();n=t.cross(Vector((0,1,0)) if abs(t.y)<.85 else Vector((1,0,0))).normalized();q=t.cross(n)
        for j in range(sides):
            theta=j*math.tau/sides;vs.append(p+(n*math.cos(theta)+q*math.sin(theta))*(radii[i]*u))
    for i in range(L if closed else L-1):
        for j in range(sides):
            k=(j+1)%sides;nexti=(i+1)%L;fs.append((i*sides+j,i*sides+k,nexti*sides+k,nexti*sides+j))
    if not closed:fs.extend([tuple(reversed(range(sides))),tuple((L-1)*sides+j for j in range(sides))])
    mesh=bpy.data.meshes.new(label);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(label,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    bind(o,bone)
def depth(x,y):
    ids=np.argsort([(vx-x)**2+(vy-y)**2 for vx,vy in map(view,pp)])[:24];return float(np.median(pp[ids,1]))
def handtool(name,path,widths,mat,bone,z):tube(name,[at(x,y,z+offset*u) for x,y,offset in path],widths,mat,bone)
def bodyhold(g,x,y,r=9):
    # Pin palm and sole surfaces locally, with a continuous falloff into the original skin.
    z=depth(x,y);points=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);center=np.array(at(x,y,z))
    distances=np.linalg.norm((points-center)*np.array([1,.38,1]),axis=1)/u
    nearest=float(distances.min());r=max(r,nearest+6)
    for i in np.flatnonzero(distances<r*1.8):
        t=np.clip((distances[i]-.67*r)/(1.13*r),0,1);blend=1-t*t*(3-2*t);vert=m.data.vertices[int(i)]
        prev={gr.group:gr.weight*(1-blend) for gr in vert.groups};gid=m.vertex_groups[g].index;prev[gid]=prev.get(gid,0)+blend
        for gr in list(vert.groups):m.vertex_groups[gr.group].remove([int(i)])
        weights=sorted(prev.items(),key=lambda pair:-pair[1])[:4];total=sum(v for _,v in weights)
        for group,wt in weights:
            if wt>1e-8:m.vertex_groups[group].add([int(i)],float(wt/total),'REPLACE')
for name in ['hand.R','hand.L','foot.R','foot.L']:
    joint=rig.data.bones[name];p=rig.matrix_world@(joint.head_local*.32+joint.tail_local*.68);x,y=view(p)
    if slug=='neris_thorn':
        known={'hand.R':(155,183),'hand.L':(309,239),'foot.R':(207,414),'foot.L':(281,425)}
        x,y=known[name]
    bodyhold(name,x,y,9 if name.startswith('hand') else 12)
if slug=='torren_vale':
    z=depth(171,217)
    handtool('Watch cudgel',[(171,210,0),(172,224,0),(166,351,-1),(164,371,-1),(163,427,-1)],[2.6,2.4,2.7,5.1,5.4],wood,'hand.R',z)
    for y in [230,348,357,370,389,410,423]:
        x=171-(y-217)*.038;rad=3.1 if y<365 else 5.8
        handtool('Blackened ferrule',[(x,y,-1),(x,y+2,-1)],[rad,rad],iron,'hand.R',z)
    z=depth(292,231)
    for k in range(2):
        a=np.linspace(0,math.tau,60,endpoint=False);r=9+4*k;h=27+11*k
        path=[at(294+r*math.sin(t)+2*(1-math.cos(t)),232+h*(1-math.cos(t)),z+(math.sin(t)*3+k*2)*u) for t in a]
        tube('Open leather loop',path,[1.3]*len(path),leather,'hand.L',True)
elif slug=='neris_thorn':
    z=depth(156,183)
    path=[(182,425,0),(179,413,0),(169,319,0),(158,214,0),(154,182,0),(145,110,0),(140,70,0),(137,59,-.5),(132,54,-1),(127,55,-1),(124,60,-1),(123,68,-1)]
    handtool('Hooked walking staff',path,[1.4,2,2.2,2.2,2.2,2.1,1.9,1.7,1.5,1.45,1.1,.6],wood,'hand.R',z)
    for y in [105,108,112,115,119]:
        x=144+(y-105)*.13;handtool('Haft binding',[(x,y,0),(x+.2,y+1,0)],[2.6,2.6],brass,'hand.R',z)
    # The surviving lantern and handle hang beneath the opposite fist.
    g=m.vertex_groups['hand.L']
    ids=[v.index for v in m.data.vertices if (lambda q: 296<q[0]<337 and 246<q[1]<316)(view(m.matrix_world@v.co))]
    for gr in m.vertex_groups:gr.remove(ids)
    g.add(ids,1,'REPLACE')
elif slug=='cal_harrow':
    z=depth(146,220)
    handtool('Ash rake haft',[(146,211,0),(147,230,0),(153,402,0),(153.4,410,0)],[2.3,2.0,1.8,1.7],wood,'hand.R',z)
    handtool('Rake iron crosspiece',[(125,408,-1),(152,410,0),(179,413,1)],[1.5,2,1.3],iron,'hand.R',z)
    for j in range(9):
        x=126+j*6.4;y=408+j*.6;handtool('Tapered tine',[(x,y,-1),(x-.8,y+7,-3),(x-1.4,y+14,-5)],[1.15,.85,.3],iron,'hand.R',z)
    z=depth(305,243);a=np.linspace(0,math.tau,64,endpoint=False)
    def circle(rad,dep):
        return [at(315+rad*.70*math.cos(t)+rad*.27*math.sin(t),286+rad*math.sin(t),z+(dep+rad*.66*math.cos(t))*u) for t in a]
    # Spun shallow pan with concentric rolled rims, a recessed floor and a small thumb loop.
    for rad,dep,thick in [(32,-1,2.1),(30,2,1.4),(26,5,1.0)]:tube('Spun pan rim',circle(rad,dep),[thick]*len(a),iron,'hand.L',True)
    rings=[circle(rad,dep) for rad,dep in [(32,-1),(29,2),(25,6),(19,7),(1,8)]]
    vs=[p for ring in rings for p in ring];fs=[(i*64+j,i*64+(j+1)%64,(i+1)*64+(j+1)%64,(i+1)*64+j) for i in range(4) for j in range(64)]
    mesh=bpy.data.meshes.new('Pan bowl');mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new('Pan bowl',mesh);bpy.context.collection.objects.link(o);mesh.materials.append(iron)
    for p in mesh.polygons:p.use_smooth=True
    bind(o,'hand.L')
    handle=[at(305,242,z),at(302,247,z),at(303,256,z),at(310,257,z),at(311,248,z),at(305,242,z)];tube('Thumb loop',handle,[1]*len(handle),iron,'hand.L')
# Strongly bound distal surfaces should never inherit the opposite leg or wrist.
for vert in m.data.vertices:
    row=[(m.vertex_groups[g.group],g.weight) for g in vert.groups]
    if not row:continue
    strongest,weight=max(row,key=lambda v:v[1]);n=strongest.name
    if weight<.52 or not n.startswith(('foot.','hand.','shin.','forearm.')):continue
    other='.L' if n.endswith('.R') else '.R'
    opposite=[g for g,weight in row if g.name.endswith(other)]
    if not opposite:continue
    kept=[(g,weight) for g,weight in row if not g.name.endswith(other)];total=sum(weight for g,weight in kept)
    for g in opposite:g.remove([vert.index])
    for g,weight in kept:g.add([vert.index],weight/total,'REPLACE')
if slug in ('torren_vale','neris_thorn'):
    import runpy
    runpy.run_path(str(w/'restore-held-side-boot.py'))['restore'](m,rig,slug,view,at,u)
if slug in ('iva_pell','pritch_glass','mera_bolt'):
    import runpy
    runpy.run_path(str(w/'restore-cast-equipment.py'))['restore'](slug,trim,tube,handtool,at,depth,u,wood,iron,brass,leather,m,view)
if slug in ('pritch_glass','mera_bolt'):
    import runpy
    runpy.run_path(str(w/'close-tool-garments.py'))['restore'](w,slug,m,rig,at,view,u)
if slug in ('hobb_marr_shade_driver','ilyen_doorborn_outer_age'):
    import runpy
    runpy.run_path(str(w/'restore-shade-actors.py'))['restore'](slug,m,rig,at,view,u,tube,iron,wood,brass)
if slug in ('subcanon_liora_seventh_apology','kessa_pale_absence_clerk'):
    import runpy
    runpy.run_path(str(w/'restore-painted-panels.py'))['restore'](w,slug,m,rig,at,view,u,tube,brass,wood,trim,depth)
dest=out/(slug.replace('_','-')+'-cast-rig.glb');bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)






