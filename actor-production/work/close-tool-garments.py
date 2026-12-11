"""Close reconstruction gaps behind the equipment with tailored, UV-painted garment surfaces."""
from pathlib import Path
import math,bpy,numpy as np
from mathutils import Vector
def restore(w,slug,m,rig,at,view,u):
    if slug not in ('pritch_glass','mera_bolt'):return
    c=np.array([tuple(m.matrix_world@v.co) for v in m.data.vertices])
    # The original studio mesh's centered depth is retained in the base GLB placement.
    # Use the forehead's frontmost depth as a stable reference for shoulder and sleeve placement.
    face=[p[1] for p in c if (lambda xy:225<xy[0]<252 and 48<xy[1]<76)(view(p))]
    front=float(np.percentile(face,8))
    def P(x,y,z):return at(x,y,front+z*u)
    def cloth(name,vs,fs,uv,binding):
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        mat=bpy.data.materials.new(name);mat.use_nodes=True;tree=mat.node_tree;b=tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.85
        import json
        row=next(a for a in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if a['key']=='cast/'+slug)
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(w/'GAME'/row['concept']),check_existing=True);tex.image.pack();tree.links.new(tex.outputs['Color'],b.inputs['Base Color']);me.materials.append(mat)
        width,height=tex.image.size;scale=480/max(width,height);left=(480-width*scale)/2;top=(480-height*scale)/2
        layer=me.uv_layers.new(name='Painted cloth')
        for poly in me.polygons:
            poly.use_smooth=True
            for ix in poly.loop_indices:
                x,y=uv[me.loops[ix].vertex_index];layer.data[ix].uv=((x-left)/(width*scale),1-(y-top)/(height*scale))
        groups={}
        for i,weights in enumerate(binding):
            for n,wt in weights.items():
                if wt>.0001:
                    if n not in groups:groups[n]=ob.vertex_groups.new(name=n)
                    groups[n].add([i],float(wt),'REPLACE')
        ob.parent=rig;ob.modifiers.new('Garment follows the body','ARMATURE').object=rig
    if slug=='pritch_glass':
        inv=m.matrix_world.inverted()
        for v in m.data.vertices:
            p=m.matrix_world@v.co;x,y=view(p);z=(p.y-front)/u
            if y<239 and z>66:
                mix=np.clip((239-y)/23,0,1);p.y-=float((z-66)*mix*.96*u);v.co=inv@p
        # Closed cape back with a turned shoulder seam and an overlapping lower hem.
        vs=[];fs=[];uv=[];weights=[];N=40
        for j,(y,rx,rz) in enumerate([(84,22,14),(99,46,29),(110,61,34),(126,62,32),(150,57,29),(177,51,25),(204,46,23),(222,38,21)]):
            for i in range(N):
                a=i*math.tau/N;fold=1+.027*math.sin(7*a+j*.55)
                vs.append(P(253+rx*math.cos(a)*fold,y+1.6*math.sin(4*a),40+rz*math.sin(a)*fold))
                uv.append((218+17*math.sin(a),113+j*10+5*math.cos(a)));t=float(np.clip((202-y)/68,0,1));weights.append({'chest':t,'spine':1-t})
                if j:
                    A=(j-1)*N;B=j*N;k=(i+1)%N;fs.append((A+i,A+k,B+k,B+i))
        cloth('Weathered shoulder cape',vs,fs,uv,weights)
    else:
        # Layer a complete bent sleeve beneath the original glove and in front of the missing shoulder.
        stations=[(206,99,29,13),(193,111,25,17),(178,126,21,15),(162,145,18,14),(157,153,14,13),(169,159,7,12),(183,159,2,10),(193,157,0,8)]
        vs=[];fs=[];uv=[];weights=[];N=22
        centers=[P(x,y,z) for x,y,z,_ in stations]
        for j,(x,y,z,r) in enumerate(stations):
            t=(centers[min(j+1,len(stations)-1)]-centers[max(j-1,0)]).normalized();a=t.cross(Vector((0,1,0))).normalized();b=t.cross(a)
            for i in range(N):
                theta=i*math.tau/N;radius=r*(1+.08*math.cos(3*theta+j)+.049*math.sin(7*theta+j))
                vs.append(centers[j]+(a*math.cos(theta)+b*math.sin(theta))*radius*u)
                uv.append((300+7*math.sin(theta),112+j*9+2*math.cos(theta)))
                mix=float(np.clip((j-2)/3,0,1));grip=float(np.clip((j-5)/2,0,1));weights.append({'upper_arm.R':1-mix,'forearm.R':mix*(1-grip),'hand.R':grip})
                if j:
                    A=(j-1)*N;B=j*N;k=(i+1)%N;fs.append((A+i,A+k,B+k,B+i))
        fs.extend([tuple(reversed(range(N))),tuple((len(stations)-1)*N+i for i in range(N))])
        cloth('Fitted work sleeve',vs,fs,uv,weights)

