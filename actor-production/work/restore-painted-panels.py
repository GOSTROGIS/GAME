"""Build six hinged landscape windows for Liora and an articulated vellum register for Kessa."""
import json,math,bpy,numpy as np
from pathlib import Path
from mathutils import Vector
def restore(w,slug,m,rig,at,view,u,tube,brass,wood,trim,depth):
    row=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='cast/'+slug)
    source=w/'GAME'/row['concept'] if row['concept'] else w/'actor-drafts/cast'/slug/'concept-candidate.png'
    tex=bpy.data.images.load(str(source),check_existing=True);tex.pack();W,H=tex.size;sc=480/max(W,H);offset=(480-np.array([W,H])*sc)/2
    def mat(name,alpha,rough,metal):
        mat=bpy.data.materials.new(name);mat.use_nodes=True;tree=mat.node_tree;p=tree.nodes.get('Principled BSDF');n=tree.nodes.new('ShaderNodeTexImage');n.image=tex;tree.links.new(n.outputs['Color'],p.inputs['Base Color'])
        p.inputs['Alpha'].default_value=alpha;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
        if alpha<1:mat.surface_render_method='DITHERED'
        return mat
    def panel(name,vs,faces,source_px,material,weights):
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(material)
        uv=me.uv_layers.new(name='Reference painting')
        for poly in me.polygons:
            poly.use_smooth=True
            for i in poly.loop_indices:
                p=(source_px[me.loops[i].vertex_index]-offset)/(sc*np.array([W,H]));uv.data[i].uv=(p[0],1-p[1])
        groups={}
        for i,row in enumerate(weights):
            for name,weight in row.items():
                if name not in groups:groups[name]=o.vertex_groups.new(name=name)
                if weight:groups[name].add([i],float(weight),'REPLACE')
        o.parent=rig;o.modifiers.new('Attached panel','ARMATURE').object=rig
        solid=o.modifiers.new('Panel thickness','SOLIDIFY');solid.thickness=1.1*u
        # Bake thickness with the rig in its rest position; the copied inner loops share skinning.
        bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_move_up(modifier=solid.name);bpy.ops.object.modifier_apply(modifier=solid.name)
    def addbones(entries):
        bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
        for name,a,b,par in entries:
            bone=rig.data.edit_bones.new(name);bone.head=a;bone.tail=b;bone.parent=rig.data.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT')
    if slug.startswith('subcanon'):
        specs=[('upper.R',(190,99),(109,47),13,(180,77),(87,4),19,-15),
               ('mid.R',(185,111),(99,95),13,(177,99),(84,71),19,14),
               ('lower.R',(184,126),(97,165),13,(177,113),(86,160),16,29),
               ('upper.L',(286,96),(369,42),14,(299,78),(394,4),20,16),
               ('mid.L',(291,110),(381,94),13,(303,97),(395,71),18,-9),
               ('lower.L',(292,125),(379,162),14,(304,114),(392,159),19,27)]
        trim(lambda x,y:y<168 and ((x<np.interp(y,[39,76,104,136,169],[184,183,186,181,159])) or (x>np.interp(y,[39,76,104,136,169],[287,281,289,299,308]))))
        glass=mat('Painted landscape glass',.83,.31,.12);z=depth(242,112)+13*u
        def leaf(a,b,width,t,v):
            a=np.array(a);b=np.array(b);direction=b-a;normal=np.array([-direction[1],direction[0]])/np.linalg.norm(direction)
            breadth=math.sin(math.pi*t)**.78
            return a+direction*t+normal*breadth*(v*width+2.8*math.sin(2.8*t))
        for name,a,b,width,c,e,sw,tilt in specs:
            a3=at(*a,z);b3=at(*b,z+tilt*u);addbones([(name,a3,b3,'chest')])
            vs=[];uv=[];faces=[];side=[]
            for i in range(21):
                t=.002+.996*i/20
                for j in range(7):
                    v=j/3-1;screen=leaf(a,b,width,t,v);src=leaf(c,e,sw,t,v)
                    vs.append(at(*screen,z+(tilt*t+3.3*(1-v*v)*math.sin(math.pi*t))*u));uv.append(src)
                    if i and j:
                        q=i*7+j;faces.append((q-8,q-7,q,q-1))
            panel('Landscape window '+name,vs,faces,uv,glass,[{name:1}]*len(vs))
            for edge in (0,6):
                path=[vs[i*7+edge] for i in range(21)];tube('Gilded window edge',path,[.73]*len(path),brass,name)
            side='R' if name.endswith('R') else 'L';rootx=212 if side=='R' else 270
            tube('Gilt shoulder hinge',[at(rootx,110,z-1*u),at((rootx+a[0])/2,113,z+4*u),a3],[1.8,1.6,1.25],brass,'chest')
        return
    # Kessa's original scroll includes a strip of white infill between paper and knee.
    # Retain the hand at the top edge and the flesh of the lower guiding hand.
    import runpy
    z=runpy.run_path(str(w/'recover-kessa-coat.py'))['recover'](m,rig,at,view,u,mat,offset,sc,W,H)
    top_depth=z+1.5*u;lower_depth=z-7*u
    glove=bpy.data.materials.new('Clerk hand');glove.use_nodes=True;bs=glove.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.32,.178,.116,1);bs.inputs['Roughness'].default_value=.67
    for j in range(4):
        y=151+j*2.8
        path=[at(309,y+1,z+6*u),at(314,y,z+3*u),at(315.5,y,z-1.4*u),at(312.5,y+1,z-2.7*u)]
        tube('Fingers around roller',path,[2.2,2.05,1.65,1.05],glove,'hand.L')
    addbones([('scroll.top',at(310,157,z),at(280,207,z),'hand.L'),('scroll.fold',at(280,207,z),at(255,281,z+3*u),'scroll.top')])
    parchment=mat('Vellum register',1,.83,.03);vs=[];uv=[];faces=[];weights=[]
    for i in range(27):
        t=i/26;cx=284-34*t+3.8*math.sin(math.pi*t);cy=150+137*t;paperwidth=29+1.6*math.sin(math.pi*t)
        for j in range(10):
            v=j/4.5-1;x=cx+v*paperwidth;y=cy+v*3
            xx=(307-38*t)+v*(33+1.3*math.sin(math.pi*t));yy=133+157*t+v*3.2
            vs.append(at(x,y,((1-t)*top_depth+t*lower_depth)+(5.4*math.sin(t*math.pi*1.6)+2.3*v*v)*u));uv.append(np.array([xx,yy]))
            a=float(np.clip((t-.32)/.36,0,1));a=a*a*(3-2*a);weights.append({'scroll.top':1-a,'scroll.fold':a})
            if i and j:
                q=i*10+j;faces.append((q-11,q-10,q,q-1))
    panel('Four folios',vs,faces,uv,parchment,weights)
    for i,joint in [(0,'scroll.top'),(26,'scroll.fold')]:
        a=vs[i*10];b=vs[i*10+9];delta=(b-a).normalized();tube('Map roller',[a-delta*5*u,a,b,b+delta*5*u],[1.85,2.2,2.2,1.85],wood,joint)


