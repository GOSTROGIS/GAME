"""Mirror the healthy greave to replace the boot fused to a held prop and treat mask residue on nearby bark/leather."""
import bpy,bmesh,numpy as np
def restore(m,rig,slug,view,at,u):
    neris=slug=='neris_thorn'
    start=327 if neris else 345;split=243 if neris else 237
    def remove(ob,condition):
        bm=bmesh.new();bm.from_mesh(ob.data)
        cut=[v for v in bm.verts if condition(*view(ob.matrix_world@v.co))]
        bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(ob.data);bm.free()
    new=m.copy();new.data=m.data.copy();new.name='Repaired right leather greave';bpy.context.collection.objects.link(new)
    # Keep just the near boot's counterpart below its cuff and discard the adjacent coat tails.
    healthy=281 if neris else 276
    remove(new,lambda x,y:y<start-6 or abs(x-healthy)>(16+np.clip((y-start)/50,0,1)*4))
    remove(m,lambda x,y:y>=start and x<split)
    # The two shins stand at different angles. Map the healthy ankle and knee independently.
    inv=new.matrix_world.inverted()
    for v in new.data.vertices:
        p=new.matrix_world@v.co;x,y=view(p);t=np.clip((y-start)/(440-start),0,1)
        center=(211-8*t if neris else 210-7*t)
        z=p.y-3*u
        v.co=inv@at(center-(x-healthy)*(.96+.06*t),start+(y-start)*(.92 if neris else .90),z)
    bm=bmesh.new();bm.from_mesh(new.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(new.data);bm.free()
    for group in [g for g in new.vertex_groups if g.name.endswith('.L')]:
        if group.name.endswith('.L'):
            left=group.name;right=left[:-2]+'.R';op=new.vertex_groups[right];group.name='temporary.left';op.name=left;group.name=right
    # Use a local leather material on the leftover cutter edge and preserve all other atlas pixels.
    orig=m.data.materials[0];clean=orig.copy();clean.name='Repaired leather hem'
    tex=next((n for n in clean.node_tree.nodes if n.type=='TEX_IMAGE'),None)
    if not tex:return
    img=tex.image.copy();buf=np.empty(len(img.pixels),np.float32);img.pixels.foreach_get(buf);pix=buf.reshape(-1,4)
    low=pix[:,:3].min(1);high=pix[:,:3].max(1);alpha=np.clip((low-.33)/.27,0,1)*np.clip((.26-(high-low))/.15,0,1)
    grain=np.clip(.45+high,.6,1.4);pix[:,:3]=pix[:,:3]*(1-alpha[:,None])+np.array([.063,.043,.029])[None,:]*grain[:,None]*alpha[:,None]
    img.pixels.foreach_set(buf);img.pack();tex.image=img;m.data.materials.append(clean);mid=len(m.data.materials)-1
    for poly in m.data.polygons:
        x,y=view(m.matrix_world@poly.center)
        if y>181 and (x<212 if neris else x<204):poly.material_index=mid

