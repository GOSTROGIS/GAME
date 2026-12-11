"""Model the four cardinal arms and the revolving signs as independent articulated anatomy."""
import bpy, math, numpy as np, sys, json, runpy, hashlib
from mathutils import Vector
from pathlib import Path
w=Path(__file__).resolve().parent
slug=sys.argv[sys.argv.index('--')+1]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
paint=b.mat('Crusted salt and splintered bark',(.24,.22,.19),.12,.72)
tex=paint.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(w/'GAME'/row['concept']));tex.image.pack()
paint.node_tree.links.new(tex.outputs[0],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
wood=b.mat('Split sign end grain',(.132,.115,.088),.08,.82)
chalk=b.mat('Salt seam',(.26,.25,.22),.17,.59)
bones=[];regions=[];tests=[]
def joint(name,p,q,parent,skin=True):
    bones.append((name,p,q,parent))
    if skin:regions.append((name,np.array(p[:2],float),np.array(q[:2],float)))
    if parent:tests.append((name,name,'hub' if slug=='salt_compass' else 'pelvis',0))
def chain(names,coords,parent):
    for n,p,q in zip(names,coords,coords[1:]):
        joint(n,p,q,parent);parent=n
def uv(ob):
    xy=b.xy(b.coords(ob));layer=ob.data.uv_layers.new(name='Illustrated surface')
    ids=np.empty(len(ob.data.loops),np.int32);ob.data.loops.foreach_get('vertex_index',ids)
    vals=xy/np.array([320.,480.]);vals[:,1]=1-vals[:,1];layer.data.foreach_set('uv',vals[ids].astype('f').ravel())
def raw(name,source,binding=None):
    d=np.load(b.out/(source+'.npz'));v=d['v'];me=bpy.data.meshes.new(name);me.from_pydata([b.at(*p) for p in v],[],d['f'].tolist());me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(paint);bpy.context.view_layer.objects.active=ob
    dec=ob.modifiers.new('Preserve silhouette ridges','DECIMATE'); dec.ratio=.28;bpy.ops.object.modifier_apply(modifier=dec.name)
    uv(ob)
    for face in ob.data.polygons:face.use_smooth=True
    if binding:
        # Violet-black cast veils read distinctly against the pale mineral limbs even in warm light.
        shade=paint.copy();shade.name='Shadow veil '+binding
        nodes=shade.node_tree.nodes;mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.22,.19,.32,1)
        shade.node_tree.links.new(nodes.get('Image Texture').outputs[0],mix.inputs[1])
        shader=nodes.get('Principled BSDF')
        shade.node_tree.links.new(mix.outputs[0],shader.inputs['Base Color'])
        shader.inputs['Specular IOR Level'].default_value=.09
        ob.data.materials[0]=shade;b.bind(ob,binding);return
    xy=b.xy(b.coords(ob));dist=[]
    for name,a,c in regions:
        delta=c-a;line=a+np.clip((xy-a)@delta/(delta@delta),0,1)[:,None]*delta
        dist.append(np.linalg.norm(xy-line,axis=1))
    dist=np.array(dist).T
    if slug=='salt_compass':
        dist[:,0]=np.maximum(0,np.linalg.norm(xy-[159,211],axis=1)-19)
    else:
        # The raised shoulder mantle surrounds the mouth and moves with the chest.
        mantle=(xy[:,1]<220)&(xy[:,1]>70)&(np.abs(xy[:,0]-150)<58)
        dist[mantle,1]*=.30
    pairs=np.argsort(dist,axis=1)[:,:2];closest=np.take_along_axis(dist,pairs,axis=1)
    blend=.5*np.maximum(0,1-(closest[:,1]-closest[:,0])/5)**2
    b.bind(ob,[{regions[i][0]:1-f,regions[j][0]:f} for (i,j),f in zip(pairs,blend)])
def check_clear(x,y):
    return not bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),b.at(x,y,-180),Vector((0,1,0)),distance=2.)[0]
if slug=='salt_compass':
    joint('hub',(159,211,0),(160,204,0),None)
    ends={'north':[(157,182,1),(159,117,2),(155,61,3),(166,34,0)],'east':[(184,208,0),(229,208,1),(271,211,-2),(295,212,-4)],'south':[(159,241,0),(157,294,-2),(155,348,-6),(141,375,-9)],'west':[(132,207,1),(84,206,2),(38,206,-1),(16,198,-4)]}
    for side,pts in ends.items():
        chain([side+'.arm',side+'.forearm',side+'.hand'],pts,'hub')
    for i,side in enumerate(('north','west','south')):
        joint('shade.'+side,(159,211,8),ends[side][2],'hub',False)
    b.addbones(bones);raw('Cardinal salt joint and four human arms','anatomy')
    for i,side in enumerate(('north','west','south')):
        raw('Cast shadow of '+side,'shadow'+str(i),'shade.'+side)
    def probe():return {'fourHands':4,'independentlyRotatableShadows':3,'gapsClear':sum(check_clear(x,y) for x,y in [(93,62),(245,141),(250,297),(94,362)])}
else:
    joint('pelvis',(163,236,1),(163,218,2),None)
    joint('mantle',(160,217,1),(152,65,0),'pelvis')
    chain(['neck','head'],[(130,68,0),(102,66,0),(81,28,-6)],'mantle')
    for side,arm,leg in [('L',[(91,174,0),(49,245,-10),(38,332,-29),(42,393,-37)],[(131,232,3),(77,311,36),(115,387,46),(82,445,30)]),('R',[(246,153,4),(287,240,22),(258,349,37),(251,417,42)],[(198,226,5),(183,315,-23),(213,403,-28),(199,458,-47)])]:
        chain([side+'.upperarm',side+'.forearm',side+'.hand'],arm,'mantle')
        chain([side+'.thigh',side+'.shin',side+'.foot'],leg,'pelvis')
    joint('bearings',(149,165,0),(149,140,0),'mantle',False)
    angles=np.linspace(-math.pi*.5,math.pi*1.5,22,endpoint=False)
    def point(t,rx,ry,z):return np.array([149+rx*math.cos(t),165+ry*math.sin(t),z])
    for i,t in enumerate(angles):
        joint('sign.%02d'%i,point(t,52,58,-3),point(t,30,34,-4),'bearings',False)
    b.addbones(bones);raw('Weathered limbs and hollow salt mantle','anatomy')
    path=[point(t,55.5,63,1) for t in np.linspace(0,2*math.pi,96,endpoint=False)]
    ob=b.tube('Rotating salt-lined collar',path,[3.9]*len(path),paint,'bearings',True,12);uv(ob)
    for i,t in enumerate(angles):
        bn='sign.%02d'%i;delta=.109+.009*math.sin(i*2);inner=29+3*math.sin(i*5)
        # Pointed inset sign boards have independent roots and a modeled reverse face.
        pts=[point(t-delta,54,61,0),point(t+delta,54,61,0),point(t+delta*.78,inner+4,inner+9,0),point(t+.016,inner,inner+3,0),point(t-delta*.68,inner+4,inner+9,0)]
        v=[b.at(p[0],p[1],z) for z in (-8,6) for p in pts]
        faces=[(4,3,2,1,0),(5,6,7,8,9)]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)]
        ob=b.mesh('Worn signpost tooth',v,faces,paint,bn);uv(ob)
        for f in ob.data.polygons:f.use_smooth=False
        a=point(t,54,61,-2);c=point(t,58.3,65,3)
        b.tube('Rotating peg',[a,c],[2.8,2.3],wood,bn,sides=7)
    def probe():
        clear=sum(check_clear(149+x,165+y) for x in (-12,0,12) for y in (-12,0,12))
        assert clear==9,clear
        return {'clearMouthRays':clear,'separateRotatingSigns':22}
b.combine_fittings()
b.export(tests,probe)
