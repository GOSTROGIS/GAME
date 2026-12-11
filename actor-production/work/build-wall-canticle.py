"""Shape the two tablets, moving mouth rims and curved echo trails of the Wall Canticle."""
from pathlib import Path
import bpy,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/wall_canticle'
bpy.ops.wm.read_factory_settings(use_empty=True)
rig=bpy.data.objects.new('Wall Canticle',bpy.data.armatures.new('Canticle plates and voices'));bpy.context.collection.objects.link(rig)
V=[];F=[];UV=[];W=[];M=[];materials=[];bones={}
src=next(r['concept'] for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/wall_canticle')
im=bpy.data.images.load(str(w/'GAME'/src));im.pack()
def mat(name,color,rough,metal=0,image=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
    if image:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.links.new(t.outputs['Color'],n.inputs['Base Color'])
    materials.append(m);return len(materials)-1
slate=mat('Slate and weathered mica',(.1,.1,.11),.79,.13,True);rim=mat('Cracked bronze seam',(.18,.098,.052),.59,.48)
inside=mat('Voice cavity',(.016,.009,.015),.71);trail=mat('Trailing violet ash',(.055,.036,.072),.72,.15);shimmer=mat('Worn ash silver',(.18,.135,.15),.6,.22)
def xyz(u,v,h):return Vector(((u-145)/165,h/165,(427-v)/165))
def bone(name,a,b,parent=None):bones[name]=(xyz(*a),xyz(*b),parent);return name
root=bone('canticle',(128,213,0),(128,170,0));upper=bone('upper.tablet',(177,222,0),(125,29,0),root);lower=bone('lower.tablet',(182,232,0),(122,410,0),root)
def vertex(u,v,z,group,tex=None):
    V.append(tuple(xyz(u,v,z)));W.append(group);tx,ty=tex or (u,v);UV.append((tx/297,1-ty/446));return len(V)-1
def face(ids,ma):F.append(ids);M.append(ma)
def surface(x,t,back=False):
    return (14 if back else -12)+(4.3*math.sin(x*.055+t*3)+2.6*math.cos(x*.031-t*7))*(.55 if back else .78)
def tablet(group,outline,rows,upper_piece):
    cols=26;grid=[]
    data=np.array(outline)
    for back in [False,True]:
        plane=[]
        for j in range(rows):
            t=j/(rows-1);y=np.interp(t,data[:,0],data[:,1]);left=np.interp(t,data[:,0],data[:,2]);right=np.interp(t,data[:,0],data[:,3])
            row=[]
            for i in range(cols):
                s=i/(cols-1);u=left+(right-left)*s
                yy=y+(.40*math.sin(j*1.7+i*.71)+.22*math.cos(i*2.0))*math.sin(t*math.pi)
                # The diagonal fracture meets, but the rock does not bridge the gap.
                yy+=(s-.48)*(52*t**6 if upper_piece else 48*(1-t)**6)
                z=surface(u,t,back)+(3 if back else -4)*math.sin(s*math.pi)*math.sin(t*math.pi)
                tex=(70+s*64,44+t*125) if back else (u,yy)
                row.append(vertex(u,yy,z,group,tex))
                if i and j:
                    q=(plane[-1][i-1],plane[-1][i],row[i],row[i-1]);face(q if back else tuple(reversed(q)),slate)
            plane.append(row)
        grid.append(plane)
    edgepts=[(0,i) for i in range(cols)]+[(j,cols-1) for j in range(1,rows)]+[(rows-1,i) for i in range(cols-2,-1,-1)]+[(j,0) for j in range(rows-2,0,-1)]
    for a,b in zip(edgepts,edgepts[1:]+edgepts[:1]):
        j,i=a;k,l=b;face((grid[0][j][i],grid[1][j][i],grid[1][k][l],grid[0][k][l]),slate)
tablet(upper,[(0,24,113,128),(.05,34,87,147),(.13,47,62,152),(.28,67,49,161),(.48,106,47,168),(.7,151,45,182),(.86,179,45,193),(1,204,47,196)],42,True)
tablet(lower,[(0,212,46,195),(.12,246,54,189),(.35,287,54,188),(.59,337,59,178),(.82,384,82,161),(.96,409,107,147),(1,423,123,137)],44,False)
rng=np.random.default_rng(33)
mouths=[(146,47,10,7),(154,76,11,7),(164,106,11,8),(170,137,12,8),(182,169,8,6),(190,193,5,4),(191,217,4,3),(186,254,10,7),(182,286,10,7),(175,322,12,8),(164,359,14,10),(151,395,11,7)]
for i,(x,y,rx,ry) in enumerate(mouths):
    par=upper if i<7 else lower
    b=bone('voice.'+str(i+1),(x-rx,y,-12),(x+rx,y,-12),par)
    # Flattened almond apertures stand proud of the rock; inset socket is capped behind the rims.
    prev=[]
    for scale,depth,ma in [(1.13,-16,slate),(1.02,-19,slate),(.86,-21,rim),(.72,-19,rim),(.68,-15,inside),(.02,-14,inside)]:
        row=[]
        for j in range(36):
            a=j*math.tau/36;c=math.cos(a);s=math.sin(a)
            u=x+scale*rx*c;v=y+scale*ry*s*(.68+.32*abs(s))+.12*(u-x)
            z=depth+.6*math.sin(3*a+i)
            row.append(vertex(u,v,z,b,(u,v)))
        if prev:
            for j in range(36):face((prev[j],prev[(j+1)%36],row[(j+1)%36],row[j]),ma)
        prev=row
    face(tuple(prev),inside)
    if i in [0,1,2,3,7,8,9]:
        length={0:89,1:79,2:108,3:49,7:75,8:51,9:54}[i]
        path=[(x+rx,y-1,0),(x+rx+length*.48,y,2),(x+length*.95,y+17,10),(x+length,y+39,17),(x+length*.79,y+54,20),(x+length*.43,y+61,12)]
        echo=bone('echo.'+str(i+1),(x+rx,y,0),(x+length*.75,y+17,9),b)
        for stripe in range(7):
            phase=rng.uniform(0,6.28);start=len(V);n=64
            for j in range(n):
                t=j/(n-1);at=t*5;k=min(int(at),4);p=at-k;a=np.array(path[max(0,k-1)]);bb=np.array(path[k]);c=np.array(path[k+1]);dd=np.array(path[min(5,k+2)])
                u,v,z=.5*(2*bb+(-a+c)*p+(2*a-5*bb+4*c-dd)*p*p+(-a+3*bb-3*c+dd)*p**3)
                swirl=1.9*math.sin(p*2+k*.4+phase)*math.sin(t*math.pi)
                u+=(stripe-3)*.48+swirl;v+=1.7*math.sin(t*6+phase);z+=2.1*math.cos(phase)+.7*math.sin(j*1.85+phase)
                thick=(.20+.83*math.sin(t*math.pi)**.65)*(.8+.22*math.sin(j*.7+phase))
                for l in range(5):
                    ang=l*math.tau/5;vertex(u,v+thick*math.cos(ang),z+thick*math.sin(ang),echo)
                    if j:
                        a=start+(j-1)*5+l;bb=start+(j-1)*5+(l+1)%5;face((a,bb,bb+5,a+5),shimmer if (stripe==2 and j%19<3) else trail)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,parent) in bones.items():
    part=rig.data.edit_bones.new(n);part.head=a;part.tail=b
    if parent:part.parent=rig.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT');mesh=bpy.data.meshes.new('Split slate tablets');mesh.from_pydata(V,[],F);mesh.update()
ob=bpy.data.objects.new('Wall Canticle body',mesh);bpy.context.collection.objects.link(ob)
for m in materials:mesh.materials.append(m)
for f,ma in zip(mesh.polygons,M):f.material_index=ma;f.use_smooth=True
uv=mesh.uv_layers.new()
for l in mesh.loops:uv.data[l.index].uv=UV[l.vertex_index]
ob.parent=rig
for n in bones:
    ids=[i for i,v in enumerate(W) if v==n]
    if ids:ob.vertex_groups.new(name=n).add(ids,1,'REPLACE')
ob.modifiers.new('Independent tablets and echoes','ARMATURE').object=rig
dest=d/'wall-canticle-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');m=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get(upper))
def pts():
    bpy.context.view_layer.update();o=m.evaluated_get(bpy.context.evaluated_depsgraph_get());return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
rest=pts();h=np.ptp(rest[:,2]);report={}
for n,target,other in [(upper,upper,lower),(lower,lower,upper),('voice.2','voice.2','voice.3'),('echo.8','echo.8','echo.9')]:
    b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler.x=.40
    move=np.linalg.norm(pts()-rest,axis=1)/h
    def ids(n):
        idx=m.vertex_groups[n].index;return [v.index for v in m.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
    result=[float(np.max(move[ids(target)])),float(np.max(move[ids(other)]))];assert result[0]>.005 and result[1]<.0001,(n,result)
    report[n]=result;b.rotation_euler.x=0
(d/'echo-pose-review.json').write_text(json.dumps(report,indent=2));print(report)
