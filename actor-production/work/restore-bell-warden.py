"""Restore the Bell Warden's face, blackened harness and leather coat on the existing mobile rig."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;d=w/'actor-drafts/origins/bell_warden'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(w/'bell-warden-rig-draft.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis'))
def positions(o):return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
pts=np.concatenate([positions(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and not o.hide_render])
lo=pts.min(0);span=np.ptp(pts,axis=0)
def project(p):
    return np.column_stack((130+(p[:,0]-lo[0])*218/span[0],447-(p[:,2]-lo[2])*414/span[2]))
def world(x,y,depth):return Vector((lo[0]+(x-130)*span[0]/218,depth,lo[2]+(447-y)*span[2]/414))
# Weld UV boundaries before smoothing; the old rear was visibly faceted and white.
bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=span[2]*1e-6)
for i in range(4):bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.34,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(body.data);bm.free();body.data.update()
for poly in body.data.polygons:poly.use_smooth=True
im=bpy.data.images.load(str(w/'GAME/assets/characters/bell-warden-v2.png'));im.pack()
def material(name,rough,metal):
    mt=bpy.data.materials.new(name);mt.use_nodes=True
    b=mt.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    node=mt.node_tree.nodes.new('ShaderNodeTexImage');node.image=im
    mt.node_tree.links.new(node.outputs['Color'],b.inputs['Base Color']);return mt
mats=[material('Warden leather and linen',.85,.04),material('Aged face and silver hair',.72,.02),material('Blackened steel and bronze',.49,.45)]
body.data.materials.clear()
for mt in mats:body.data.materials.append(mt)
for layer in list(body.data.color_attributes):body.data.color_attributes.remove(layer)
uv=body.data.uv_layers.active or body.data.uv_layers.new()
p=positions(body);scr=project(p)
# Front-view landmarks mapped to the 333x500 concept master.
anchors=np.array([(231,34,164,20),(220,46,149,32),(243,48,181,31),(238,53,176,41),
 (227,54,164,42),(236,61,178,50),(235,68,174,58),(234,77,164,72),(215,69,146,66),
 (191,91,117,86),(268,92,204,89),(175,111,104,107),(280,117,221,111),
 (206,118,136,115),(235,122,159,124),(265,140,203,140),(208,155,142,157),
 (165,165,96,163),(184,166,115,174),(290,170,227,169),(216,191,143,187),
 (149,242,76,241),(164,247,89,250),(289,237,224,228),(302,237,242,232),
 (209,218,134,207),(238,220,161,217),(251,242,176,252),(194,260,121,270),
 (145,289,76,298),(148,329,77,345),(276,276,198,288),(171,391,100,421),
 (217,410,149,443),(237,400,178,435),(274,394,224,419),(302,402,251,432),
 (172,439,98,457),(208,437,133,451),(280,443,213,475),(298,441,232,474),
 (319,375,270,374),(331,422,278,457)],float)
# Thin-plate warp fixes the facial features independently from shoulder and coat alignment.
a=anchors[:,:2]/400;b=anchors[:,2:];n=len(a)
def basis(x):
    r2=np.sum((x[:,None]-a[None,:])**2,axis=2)
    return .5*r2*np.log(np.maximum(r2,1e-20))
poly=np.column_stack([np.ones(n),a]);A=np.block([[basis(a)+np.eye(n)*.00001,poly],[poly.T,np.zeros((3,3))]])
coef=np.linalg.solve(A,np.vstack([b,np.zeros((3,2))]))
x=scr/400;front=(basis(x)@coef[:n]+np.column_stack([np.ones(len(x)),x])@coef[n:])
# Assign hidden surfaces real cloth, armor and hair swatches from the master.
# Each patch wraps around the limb so there is no duplicated face on the reverse.
for poly in body.data.polygons:
    ids=np.array(poly.vertices);sx,sy=scr[ids].mean(0);center=p[ids].mean(0)
    normal=body.matrix_world.to_3x3()@poly.normal;faceFront=normal.y<-.16
    region=1 if sy<78 and 207<sx<254 else 2 if sy<155 or (sx<173 and sy>263) or (sx>300 and sy>253) else 0
    poly.material_index=region
    for li,idx in zip(poly.loop_indices,ids):
        x,y=scr[idx];q=front[idx].copy()
        if not faceFront or (region==1 and p[idx,1]>np.median(p[scr[:,1]<78,1])):
            depth=(p[idx,1]-lo[1])/span[1]
            if region==1:q=(148+2.9*math.sin(depth*4+x*.12),27+np.clip((y-34)/41,0,1)*35)
            elif sy<152:q=(133+(x-175)*.24+depth*3,98+(y-83)*.61)
            elif sy<265 and (sx<184 or sx>273):q=(88+np.clip((x-(148 if sx<184 else 274))/35,0,1)*8,171+np.clip((y-155)/105,0,1)*62)
            elif sy>416:q=(220+(x-220)*.13,443+np.clip((y-416)/30,0,1)*26)
            elif sx<170 and sy>265:q=(69+(x-128)*.45,302+np.clip((y-265)/75,0,1)*39)
            elif sx>300 and sy>253:q=(245+np.clip((y-246)/175,0,1)*36,247+np.clip((y-246)/175,0,1)*199)
            else:q=(118+.18*(x-175)+3*math.sin(depth*4),225+np.clip((y-180)/232,0,1)*195)
        uv.data[li].uv=(np.clip(q[0]/333,0,1),np.clip(1-q[1]/500,0,1))
# Overlay the concept's three worn chest seals as shallow riveted reliefs.
def metal(name,col,rough):
    mt=bpy.data.materials.new(name);mt.use_nodes=True;bs=mt.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=.65;bs.inputs['Roughness'].default_value=rough;return mt
bronze=metal('Antique copper trim',(.19,.117,.067),.50);enamel=metal('Dried oxblood enamel',(.085,.027,.022),.48)
for x,y,r in [(263,107,4.4),(252,116,4.8),(242,135,4.8)]:
    dist=np.linalg.norm(scr-[x,y],axis=1);near=p[np.argpartition(dist,32)[:32],1].min()
    pos=world(x,y,near-.002*span[2]);scale=r*span[2]/414
    for label,rad,ma in [('Seal bezel',1,bronze),('Inset enamel',.78,enamel),('Fastener',.23,bronze)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=8,location=pos)
        ob=bpy.context.object;ob.name=label;ob.scale=(scale*rad,scale*(1.5-rad)*.35,scale*rad);ob.location.y-=scale*(1-rad)*.46
        ob.data.materials.append(ma);bpy.context.view_layer.update()
        mat=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='BONE';ob.parent_bone='chest';ob.matrix_world=mat
# Tailored back panel with a fluted shoulder yoke, folds and a split walking hem.
# Sample rear depths in horizontal bands so the cloth rests against the original armor.
rows=37;columns=22;vs=[];fs=[];coords=[];weights=[]
for half,side in [('R',-1),('L',1)]:
    start=len(vs)
    for j in range(rows):
        t=j/(rows-1);sy=97+t*307
        outer=np.interp(t,[0,.12,.36,.68,1],[42,38,37,48,62]);near=abs(scr[:,1]-sy)<10
        in_body=near & (abs(scr[:,0]-232)<max(12,outer))
        depth=np.quantile(p[in_body,1],.93) if in_body.any() else np.median(p[:,1])
        for i in range(columns):
            u=i/(columns-1);split=max(0,(t-.64)/.36)*5
            x=232+side*(u*outer+(1-u)*split)
            run=sy-11*u*(1-t)**2+9*math.sin(3.1*u+t*.5)*t**4
            fold=(1.5+4*t)*math.cos(u*12.5+1.1*t)
            pt=world(x,run,depth+span[2]*(.009+.01*math.sin(math.pi*t))+(fold-u**3*8)*span[2]/414)
            vs.append(tuple(pt))
            coords.append(((115+u*17+2*math.sin(t*8))/333,1-(211+t*202)/500))
            torso=min(1,max(0,1-t*2.7));leg=min(.52,max(0,(t-.41)*.88))*u
            weights.append({'chest':torso,'pelvis':1-torso-leg,'thigh.'+half:leg})
            if i and j:
                k=start+j*columns+i;fs.append((k-columns-1,k-columns,k,k-1))
data=bpy.data.meshes.new('Vented coat back');data.from_pydata(vs,[],fs);data.update()
coat=bpy.data.objects.new('Split rear mantle',data);bpy.context.collection.objects.link(coat);data.materials.append(mats[0])
uvcoat=data.uv_layers.new(name='Maroon leather')
for l in data.loops:uvcoat.data[l.index].uv=coords[l.vertex_index]
for f in data.polygons:f.use_smooth=True
coat.parent=rig;coat.matrix_parent_inverse=rig.matrix_world.inverted()
groups={n:coat.vertex_groups.new(name=n) for n in ('chest','pelvis','thigh.R','thigh.L')}
for i,ww in enumerate(weights):
    for n,val in ww.items():
        if val>0:groups[n].add([i],val,'REPLACE')
coat.modifiers.new('Vented coat follows stride','ARMATURE').object=rig
dest=d/'bell-warden-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
print('Repainted',len(body.data.polygons),'faces')
