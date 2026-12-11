"""Cut and close a real fissure through the Acolyte's illustrated bronze casting."""
from pathlib import Path
import math,runpy
import bpy,bmesh,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,'cracked_acolyte',True)
original=b.body
seam=np.array([(31,240),(53,245),(72,250),(85,255),(98,251),(114,253),(132,258),(148,258),(165,258),(179,256),(193,261),(209,257),(229,257),(242,253),(256,252),(278,248),(299,246),(318,243),(344,241),(369,238),(384,235),(401,236),(416,231),(441,232)])
def split_x(y):
    return np.interp(y,seam[:,0],seam[:,1])
def gap(y):
    return np.interp(y,[31,60,100,132,171,198,244,273,317,348,405,442],[1.7,2.7,3.2,3.8,4.6,3.4,3.1,2.8,2.5,1.9,2,2.2])
coords={
 'R':{'arm':[(206,131),(164,194),(151,243),(153,302)],'leg':[(228,243),(205,322),(192,396),(177,435)]},
 'L':{'arm':[(279,133),(319,191),(337,242),(330,292)],'leg':[(273,243),(276,323),(263,401),(290,436)]},
}
bones=[('balance',(245,242,0),(246,208,0),None)]
bones.extend([('half.R',(230,241,0),(227,127,0),'balance'),('half.L',(273,241,0),(273,126,0),'balance')])
bones.extend([(f'hood.{s}',(x,112,0),(x,42,0),'half.'+s) for s,x in [('R',233),('L',261)]])
segments={}
for s,chains in coords.items():
    for k,points in chains.items():
        depth=[b.depth(x,y) for x,y in points]
        for i,((x,y),(X,Y)) in enumerate(zip(points,points[1:])):
            n=f'{k}.{s}.{i}';p=(x,y,depth[i]);q=(X,Y,depth[i+1])
            bones.append((n,p,q,'half.'+s if i==0 else f'{k}.{s}.{i-1}'));segments[n]=np.array([p,q])
b.addbones(bones)
metal=b.mat('Fracture wall in burnt bronze',(.100,.057,.024),.52,.69)
edge=b.mat('Incandescent rim on the fracture',(.48,.183,.047),.50,.50)
node=edge.node_tree.nodes.get('Principled BSDF');node.inputs['Emission Color'].default_value=(.57,.19,.038,1);node.inputs['Emission Strength'].default_value=.33
for sign,s in [(-1,'R'),(1,'L')]:
    body=original.copy();body.data=original.data.copy();bpy.context.collection.objects.link(body);body.name='Separate '+s+' casting'
    me=body.data;me.materials.append(metal);bm=bmesh.new();bm.from_mesh(me);vs=list(bm.verts)
    world=body.matrix_world.copy();inv=world.inverted();points=np.array([tuple(world@v.co) for v in vs]);xy=b.xy(points)
    # Straighten a curved cut temporarily. UVs and original depth survive the split.
    for v,(x,y),p in zip(vs,xy,points):
        p[0]=b.center[0]+(x-split_x(y)-sign*gap(y))*b.unit
        v.co=inv@Vector(p)
    plane_co=inv@Vector((b.center[0],0,0))
    plane_no=world.to_3x3().transposed()@Vector((1,0,0))
    result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=plane_co,plane_no=plane_no,clear_outer=sign<0,clear_inner=sign>0)
    borders=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    for f in bmesh.ops.holes_fill(bm,edges=borders,sides=0)['faces']:f.material_index=len(me.materials)-1
    for v in bm.verts:
        p=world@v.co;y=240-(p.z-b.center[2])/b.unit;p.x+=(split_x(y)+sign*gap(y)-240)*b.unit;v.co=inv@p
    bm.to_mesh(me);bm.free()
    points=b.coords(body);xy=b.xy(points);D=np.column_stack((xy,(points[:,1]-b.center[1])/b.unit))
    labels=['half.'+s,'hood.'+s]+[n for n in segments if '.'+s+'.' in n]
    axial={labels[0]:np.array([[233 if s=='R' else 272,236,0],[225 if s=='R' else 272,123,0]]),labels[1]:np.array([[234 if s=='R' else 259,101,0],[234 if s=='R' else 251,42,0]])}
    distances=[]
    for n in labels:
        a,c=(axial[n] if n in axial else segments[n]);v=(c-a)*[1,1,.10];delta=(D-a)*[1,1,.10];t=np.clip(delta@v/(v@v),0,1)
        d=np.linalg.norm(delta-t[:,None]*v,axis=1)
        if n.startswith('half.'):d-=7
        if n.startswith('arm.'):d+=np.maximum(0,((D[:,0]-198) if s=='R' else (302-D[:,0])))*np.clip((D[:,1]-165)/38,0,1)
        if n.startswith('leg.'):d+=np.maximum(0,240-D[:,1])*.95
        distances.append(d)
    weights=[]
    for row in np.stack(distances,axis=1):
        ids=np.argsort(row)[:3];v=np.exp(-(row[ids]-row[ids[0]])/3.8);weights.append({labels[i]:p/v.sum() for i,p in zip(ids,v)})
    b.bind(body,weights)
    # Use actual intersections with each side to line the two broken edges.
    samples=[]
    for y in np.arange(36,239,2.3):
        x=split_x(y)+sign*(gap(y)+.75)
        hit,loc,_,_=body.ray_cast(inv@b.at(x,y,-250),inv.to_3x3()@Vector((0,1,0)))
        if hit:
            p=world@loc;samples.append((x,y,(p.y-b.center[1])/b.unit-.5))
    for label,piece in [('hood.'+s,[p for p in samples if p[1]<110]),('half.'+s,[p for p in samples if p[1]>=110])]:
        if len(piece)>1:b.tube('Narrow amber fracture lining',piece,[.53]*len(piece),edge,label,sides=8)
bpy.data.objects.remove(original,do_unlink=True)
def aperture():
    scene=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for y in [60,88,126,158,179,208,232,256,311,400]:
        hit,*_=scene.ray_cast(dg,b.at(split_x(y),y,-200),Vector((0,1,0)))
        assert not hit,y
    return {'rays passing through seam':10}
tests=[(n,n,'half.L' if '.R' in n else 'half.R',0) for n in ['half.R','half.L','hood.R','hood.L',*segments]]
b.combine_fittings()
b.export(tests,aperture)
