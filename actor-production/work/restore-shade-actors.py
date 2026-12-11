"""Rebuild Hobb's spoked wheel and forward greave; cut Ilyen's small chest doorway."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector
def restore(slug,m,rig,at,view,u,tube,iron,wood,brass):
    def remove(ob,predicate):
        bm=bmesh.new();bm.from_mesh(ob.data);ids=[v for v in bm.verts if predicate(*view(ob.matrix_world@v.co))]
        bmesh.ops.delete(bm,geom=ids,context='VERTS');bm.to_mesh(ob.data);bm.free()
    def wpos(x,y,depth):return at(x,y,depth)
    if slug=='hobb_marr_shade_driver':
        pts=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices]);near=np.array([p for p in pts if (lambda q:255<q[0]<278 and 181<q[1]<202)(view(p))])
        # The front and far wrists differ in depth across the tilted wheel plane.
        depth=float(np.percentile(near[:,1],12))+5*u
        def plane(x):return depth+(x-267)*math.sqrt(117**2/91**2-1)*u
        # Rebuild the leading boot from the intact trailing boot, retaining its painted leather.
        boot=m.copy();boot.data=m.data.copy();boot.name='Repaired leading boot';bpy.context.collection.objects.link(boot)
        remove(boot,lambda x,y:y<283 or x>np.interp(y,[283,320,368,411,449],[161,144,125,121,121]))
        inv=boot.matrix_world.inverted()
        for v in boot.data.vertices:
            p=boot.matrix_world@v.co;x,y=view(p);t=np.clip((y-283)/142,0,1)
            src=np.interp(y,[283,311,350,382,411,429],[133,124,109,97,87,92])
            dst=228-8*math.sin(t*math.pi)
            v.co=inv@at(dst+x-src,282+(y-283)*1.04,p.y-8*u)
        for group in [g for g in boot.vertex_groups if g.name.endswith('.R')]:
            right=group.name;left=right[:-2]+'.L';other=boot.vertex_groups[left];group.name='swap.R';other.name=right;group.name=left
        remove(m,lambda x,y:(y>283 and x>np.interp(y,[283,340,449],[173,155,134])) or
               (y>200 and x>np.interp(y,[200,212,235,264,284],[230,224,214,211,202])) or
               (183<y<201 and 279<x<337))
        # Cap the exposed section of the coat beside the leading thigh with its own dark lining.
        lining=bpy.data.materials.new('Weathered wool lining');lining.diffuse_color=(.061,.041,.026,1);lining.use_nodes=True;lining.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.061,.041,.026,1)
        vs=[];fs=[]
        for j,(y,rx,rz) in enumerate([(172,45,29),(184,47,33),(199,47,31),(217,43,31),(237,40,30),(259,37,29),(278,34,26),(293,30,23),(303,28,19)]):
            for i in range(28):
                a=i*math.tau/28;shift=(303-y)*.37;rib=1+.067*math.cos(8*a+j*.41);x=207+shift+rx*math.cos(a)*rib;vs.append(at(x,y+(2+j*.37)*math.sin(a*5+j*.23),depth+(112+rz*math.sin(a)*rib)*u))
                if j:
                    k=(i+1)%28;A=(j-1)*28;B=j*28;fs.append((A+i,A+k,B+k,B+i))
        me=bpy.data.meshes.new('Dark wool beneath wheel');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o);me.materials.append(lining)
        g=o.vertex_groups.new(name='pelvis');g.add(list(range(len(vs))),1,'REPLACE');o.parent=rig;o.modifiers.new('Lining skin','ARMATURE').object=rig
        # Sample the actor's own wool coat along its grain, including the backs of the folds.
        from pathlib import Path
        import json
        w=Path(__file__).resolve().parent
        row=next(a for a in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if a['key']=='cast/hobb_marr_shade_driver')
        tree=lining.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(w/'GAME'/row['concept']),check_existing=True);tex.image.pack()
        bs=tree.nodes.get('Principled BSDF');tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.89
        layer=me.uv_layers.new(name='Coat weave');W,H=tex.image.size;sc=480/max(W,H);left=(480-W*sc)/2;top=(480-H*sc)/2
        for poly in me.polygons:
            poly.use_smooth=True
            for li in poly.loop_indices:
                j,i=divmod(me.loops[li].vertex_index,28);ang=i*math.tau/28;px=188-j*3+12*math.sin(ang);py=154+13*j+4*math.cos(ang)
                layer.data[li].uv=((px-left)/(W*sc),1-(py-top)/(H*sc))
        # Axis is perpendicular to the tilted face; joint-local Y is the spin axis for animation.
        cx,cy,rx,ry=313,309,91,117
        hub=at(cx,cy,plane(cx));ax=Vector((-math.sqrt(117**2/91**2-1),1,0)).normalized()
        bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');wheel=rig.data.edit_bones.new('wheel.spin');wheel.head=hub;wheel.tail=hub+ax*25*u
        wheel.parent=rig.data.edit_bones['pelvis'];bpy.ops.object.mode_set(mode='OBJECT')
        def oval(t,r,dy):return at(cx+rx*r*math.cos(t),cy+ry*r*math.sin(t),plane(cx+rx*r*math.cos(t))+dy*u)
        angles=np.linspace(0,math.tau,96,endpoint=False)
        for scale,dy,thick,mat in [(1,-2,4.2,iron),(.96,0,4.9,wood),(.94,3,3.2,wood)]:
            tube('Hooped wagon rim',[oval(a,scale,dy) for a in angles],[thick]*len(angles),mat,'wheel.spin',True)
        for j in range(10):
            a=j*math.tau/10
            tube('Carved oak spoke',[oval(a,.12,-4),oval(a,.25,-2),oval(a,.68,0),oval(a,.96,1)],[4.4,3.8,3.0,3.6],wood,'wheel.spin')
        tube('Iron axle boss',[hub+ax*v*u for v in [-15,-10,-5,0,10,14]],[7,13,14,14,10,7],iron,'wheel.spin',False,24)
        for r in [.115,.145]:
            tube('Hub ring',[oval(a,r,-9) for a in angles],[1.1]*len(angles),brass,'wheel.spin',True)
        return
    # Build a genuine rectangular recess in Ilyen's tailored coat.
    x,y=249,133;near=[(m.matrix_world@v.co).y for v in m.data.vertices if (lambda q:abs(q[0]-x)<10 and abs(q[1]-y)<10)(view(m.matrix_world@v.co))]
    front=np.percentile(near,7);width,height=10.7,13.4
    bpy.ops.mesh.primitive_cube_add(size=1,location=at(x,y,front+4*u));cut=bpy.context.object;cut.name='Recess cutter';cut.dimensions=(width*u,25*u,height*u);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.context.view_layer.objects.active=m;modifier=m.modifiers.new('Small dark doorway','BOOLEAN');modifier.object=cut;modifier.operation='DIFFERENCE';modifier.solver='EXACT'
    # Apply on the rest mesh before the skin modifier so the cut deforms with her chest.
    while m.modifiers.find(modifier.name)>0:bpy.ops.object.modifier_move_up(modifier=modifier.name)
    bpy.ops.object.modifier_apply(modifier=modifier.name);bpy.data.objects.remove(cut,do_unlink=True)
    frame=bpy.data.materials.new('Blackened door jamb');frame.use_nodes=True;b=frame.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.032,.037,.046,1);b.inputs['Metallic'].default_value=.48;b.inputs['Roughness'].default_value=.40
    shadow=bpy.data.materials.new('Lightless doorway');shadow.use_nodes=True;shadow.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.002,.002,.003,1)
    def corner(xi,yi,z):return at(x+width*.5*xi,y+height*.5*yi,front+z*u)
    corners=[(-1,-1),(1,-1),(1,1),(-1,1)];vs=[corner(xi,yi,z) for z in [-1,14] for xi,yi in corners]
    fs=[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7)]
    me=bpy.data.meshes.new('Interior chest recess');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o);me.materials.append(frame);me.materials.append(shadow);me.polygons[-1].material_index=1
    g=o.vertex_groups.new(name='chest');g.add(list(range(len(vs))),1,'REPLACE');o.parent=rig;o.modifiers.new('Chest placement','ARMATURE').object=rig
    for i,(xi,yi) in enumerate(corners):
        xj,yj=corners[(i+1)%4];tube('Recess edge',[corner(xi,yi,-1.5),corner(xj,yj,-1.5)],[.55,.55],frame,'chest')
    orig=m.data.materials[0];skin=orig.copy();skin.name='Obsidian skin and silver fragments';robe=orig.copy();robe.name='Shadow-weave coat'
    for material,mult,rough,metal in [(skin,[.44,.49,.59],.28,.58),(robe,[.27,.29,.36],.70,.16)]:
        tex=next((n for n in material.node_tree.nodes if n.type=='TEX_IMAGE'),None)
        if tex:
            im=tex.image.copy();buf=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(buf);v=buf.reshape(-1,4);value=v[:,:3].max(1);factor=np.clip((value-.2)/.45,0,1) if material==skin else np.zeros_like(value)
            v[:,:3]=v[:,:3]*(np.array(mult)[None,:]*(1-factor[:,None])+factor[:,None]);im.pixels.foreach_set(buf);im.pack();tex.image=im
        bs=material.node_tree.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
        m.data.materials.append(material)
    for poly in m.data.polygons:
        x,y=view(m.matrix_world@poly.center);poly.material_index=1 if y<107 or (244<y<292 and (x<184 or x>284)) else 2

