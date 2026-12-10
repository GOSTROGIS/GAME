"""Build the five individually poseable knucklebone mice from their projected anatomy."""
from pathlib import Path
import math,json
import bpy,numpy as np
w=Path(__file__).resolve().parent;d=w/'actor-drafts/bestiary/finger_mice'
source=w/'GAME'/next(r['concept'] for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/finger_mice')
bpy.ops.wm.read_factory_settings(use_empty=True)
image=bpy.data.images.load(str(source));image.pack()
mat=bpy.data.materials.new('Ossuary bone');mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.60
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Tip-to-root centerlines on the 460px-wide canonical image. The final points trace the tails.
traces={
 'northwest':[(134,22,1),(145,29,9),(165,35,10),(188,47,11),(204,62,10),(219,82,12),(221,99,17),(220,115,15),(224,124,5),(230,136,2.4),(236,149,1.5),(239,164,.3)],
 'northeast':[(394,57,1),(382,54,9),(368,61,10),(351,72,11),(330,81,11),(311,91,11),(299,97,15),(289,111,13),(285,126,7),(278,137,2.3),(260,147,1.7),(247,164,.3)],
 'west':[(47,153,.7),(57,144,6),(69,140,10),(86,137,11),(105,141,10),(122,144,11),(140,148,13),(151,150,12),(162,153,9),(178,156,4),(187,161,.6)],
 'southeast':[(392,265,1),(389,251,10),(378,237,11),(363,223,10),(346,209,12),(331,196,13),(314,189,13),(302,182,10),(292,175,6),(276,172,1.8),(258,171,1.3),(246,173,.3)],
 'south':[(333,287,1),(320,282,9),(307,269,10),(297,255,10),(288,244,11),(279,229,15),(278,220,12),(275,208,5),(262,198,2.4),(251,187,1.6),(246,178,.35)]}
def xyz(v):
    x,y,z=v
    return np.array([(x-230)/300,-z/300,(166-y)/300])
rig=bpy.data.objects.new('Finger-Mice Colony',bpy.data.armatures.new('Five independent knucklebone trails'));bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def add(name,a,b,parent=None):
    bone=rig.data.edit_bones.new(name);bone.head=xyz(a);bone.tail=xyz(b)
    if parent:bone.parent=rig.data.edit_bones[parent]
add('colony',[240,170,-10],[240,150,-10])
mice={}
for mi,(name,rows) in enumerate(traces.items()):
    path=np.array(rows,dtype=float);xy=path[:,:2];r=path[:,2]
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    z=np.array([-8,6,-1,9,-4])[mi]+np.sin(arc/arc[-1]*math.pi*(1.2+.16*mi))*(7+mi)
    path=np.column_stack((xy,z))
    # All five root pivots are separate; west has the open pincers visible in its reference.
    pivot=7 if name!='south' else 6
    if name=='west':pivot=6
    breaks=[pivot,max(3,pivot-2),2,0];links=[]
    add(name+'.body',path[pivot],path[pivot-1], 'colony')
    for i,(a,b) in enumerate(zip(breaks,breaks[1:])):
        link=name+'.digit.'+str(i+1);add(link,path[a],path[b],links[-1] if links else name+'.body');links.append(link)
    add(name+'.tail',path[pivot],path[-1],name+'.body')
    if name=='west':
        add('west.upper.jaw',[153,146,z[pivot]],[184,148,z[pivot]+1],'west.tail')
        add('west.lower.jaw',[153,155,z[pivot]],[179,168,z[pivot]-1],'west.tail')
    mice[name]=(path,r,arc,breaks,links)
bpy.ops.object.mode_set(mode='OBJECT')
for mi,(name,(path,rad,arc,breaks,links)) in enumerate(mice.items()):
    verts=[];faces=[];uv=[];weights=[]
    def sample(t):
        i=min(np.searchsorted(arc,t,side='right')-1,len(path)-2);i=max(0,i)
        f=(t-arc[i])/(arc[i+1]-arc[i])
        a,b=path[i],path[i+1]
        m0=(b-path[max(0,i-1)])*.5;m1=(path[min(i+2,len(path)-1)]-a)*.5
        pt=(2*f**3-3*f*f+1)*a+(f**3-2*f*f+f)*m0+(-2*f**3+3*f*f)*b+(f**3-f*f)*m1
        rr=(1-f)*rad[i]+f*rad[i+1]
        return pt,rr
    # Joint boundaries taper between adjacent links while the bone shafts remain firm.
    anchors=[0,arc[breaks[1]],arc[breaks[0]]]
    active=[links[2],links[1],links[0],name+'.tail']
    boundaries=[arc[breaks[2]],arc[breaks[1]],arc[breaks[0]]]
    def influence(t):
        idx=int(np.searchsorted(boundaries,t))
        for k,cut in enumerate(boundaries):
            if abs(t-cut)<4:
                a=np.clip((t-cut+4)/8,0,1);a=a*a*(3-2*a)
                return [(active[k],1-a),(active[k+1],a)]
        return [(active[idx],1)]
    end=arc[7] if name=='west' else arc[-1]
    segs=max(45,int(end));N=18
    def append(pt,screen,groups):
        verts.append(xyz(pt));uv.append((screen[0]/460,1-screen[1]/307));weights.append(groups)
    for k in range(segs+1):
        t=end*k/segs;center,rr=sample(t);v=sample(min(arc[-1],t+.3))[0]-sample(max(0,t-.3))[0];v/=np.linalg.norm(v)
        side=np.cross([0,0,1],v);side/=np.linalg.norm(side);front=np.cross(v,side)
        # Annular joints catch light around the bone; both sides carry the individual concept markings.
        groove=1-.14*sum(math.exp(-((t-arc[idx])/(1.0+.05*mi))**2) for idx in range(2,breaks[0]+1))
        for j in range(N):
            ang=2*math.pi*j/N
            rib=1+.07*math.cos(3*ang+t*.034)+.035*math.sin(7*ang-t*.08)
            at=center+rr*groove*rib*(side*math.cos(ang)+front*.76*math.sin(ang))
            append(at,center[:2]+side[:2]*rr*.90*math.cos(ang),influence(t))
            if k:faces.append(((k-1)*N+j,(k-1)*N+(j+1)%N,k*N+(j+1)%N,k*N+j))
    faces.extend([tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))])
    if name=='west':
        # The fifth animal has a forked end with open air between the teeth.
        for lab,trace in [('west.upper.jaw',[(148,146,5),(156,143,4),(166,143,3.3),(178,146,2.4),(185,151,.45)]),
                          ('west.lower.jaw',[(148,155,5),(155,161,4.2),(165,165,3.7),(176,168,2.9),(182,165,.5)])]:
            offset=len(verts);sections=24
            for k in range(sections+1):
                scaled=k/sections*(len(trace)-1);i=min(int(scaled),len(trace)-2);mix=scaled-i
                a,b=np.asarray(trace[i]),np.asarray(trace[i+1]);cx,cy,r=(1-mix)*a+mix*b
                direction=b[:2]-a[:2];vec=np.array([-direction[1],direction[0]])/np.linalg.norm(direction)
                for j in range(N):
                    angle=2*math.pi*j/N;xy=np.array([cx,cy])+r*math.cos(angle)*vec
                    append([*xy,path[7,2]+r*.8*math.sin(angle)],np.array([cx,cy])+r*.83*math.cos(angle)*vec,[(lab,1)])
                    if k:faces.append((offset+(k-1)*N+j,offset+(k-1)*N+(j+1)%N,offset+k*N+(j+1)%N,offset+k*N+j))
            faces.append(tuple(range(len(verts)-N,len(verts))))
        active+=['west.upper.jaw','west.lower.jaw']
    me=bpy.data.meshes.new(name+' articulated bone');me.from_pydata(verts,[],faces);me.update()
    layer=me.uv_layers.new(name='Individual markings')
    for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    for poly in me.polygons:poly.use_smooth=True
    ob=bpy.data.objects.new(name+' mouse',me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
    groups={n:ob.vertex_groups.new(name=n) for n in active}
    for i,values in enumerate(weights):
        for lab,val in values:
            if val>0:groups[lab].add([i],float(val),'REPLACE')
    ob.parent=rig;ob.modifiers.new('Colony movement','ARMATURE').object=rig
dest=d/'finger-mice-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def points(n):
    bpy.context.view_layer.update();o=bpy.data.objects[n+' mouse'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
rest={n:points(n) for n in mice}
report={}
for n in mice:
    for part in ['body','digit.1','digit.2','digit.3','tail']:
        label=n+'.'+part;j=rig.pose.bones[label];j.rotation_mode='XYZ';j.rotation_euler.x=.36
        moves={k:float(np.linalg.norm(points(k)-p,axis=1).max()) for k,p in rest.items()}
        assert moves[n]>.007 and max(v for k,v in moves.items() if k!=n)<1e-4,(label,moves)
        report[label]=moves;j.rotation_euler.x=0
west=bpy.data.objects['west mouse']
for jaw,other in [('west.upper.jaw','west.lower.jaw'),('west.lower.jaw','west.upper.jaw')]:
    j=rig.pose.bones[jaw];j.rotation_mode='XYZ';j.rotation_euler.x=.36
    delta=np.linalg.norm(points('west')-rest['west'],axis=1)
    def group(n):
        index=west.vertex_groups[n].index
        return [v.index for v in west.data.vertices if any(g.group==index for g in v.groups)]
    moved=float(delta[group(jaw)].max());held=float(delta[group(other)].max())
    assert moved>.008 and held<.0001,(jaw,moved,held)
    report[jaw]={'jawTravel':moved,'oppositeJawTravel':held};j.rotation_euler.x=0
(d/'colony-pose-review.json').write_text(json.dumps(report,indent=2))
print('All 27 body, knuckle, jaw and tail motions passed colony isolation checks')
