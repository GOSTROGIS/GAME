"""Recover Kessa's occluded coat from its undamaged side beneath the independently carried register."""
from pathlib import Path
import math,bmesh,bpy,numpy as np
from mathutils import Vector
def recover(m,rig,at,view,u,mat,offset,sc,W,H):
    def mid(y):return np.interp(y,[89,126,180,228,303,365],[224,223,219,215,216,219])
    def omit(ob,fn):
        bm=bmesh.new();bm.from_mesh(ob.data);cut=[v for v in bm.verts if fn(*view(ob.matrix_world@v.co))]
        bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(ob.data);bm.free()
    dup=m.copy();dup.data=m.data.copy();dup.name='Recovered far coat and trousers';bpy.context.collection.objects.link(dup)
    omit(dup,lambda x,y:y<91 or y>357 or x>mid(y)+1.4 or (115<y<196 and x<np.interp(y,[115,148,174,196],[184,182,182,200])))
    omit(m,lambda x,y:91<y<357 and x>mid(y)-.2 and not (204<y<244 and x<np.interp(y,[204,219,244],[219,242,244])))
    inv=dup.matrix_world.inverted()
    for v in dup.data.vertices:
        p=dup.matrix_world@v.co;x,y=view(p);leg=np.clip((y-278)/58,0,1)
        seam=np.clip((mid(y)-x)/16,0,1);newx=2*mid(y)-x+leg*3-3*(1-seam)
        v.co=inv@at(newx,y,p.y+(4+4*leg)*u*seam)
    bm=bmesh.new();bm.from_mesh(dup.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(dup.data);bm.free()
    for g in [g for g in dup.vertex_groups if g.name.endswith('.R')]:
        name=g.name;op=dup.vertex_groups[name[:-2]+'.L'];g.name='swap';op.name=name;g.name=name[:-2]+'.L'
    # An actual elbow, sleeve and grasp bridge the shoulder to the paper rather than baking an arm onto it.
    pts=[(m.matrix_world@v.co) for v in m.data.vertices];face=[p.y for p in pts if (lambda a:204<a[0]<242 and 47<a[1]<77)(view(p))]
    z=float(np.percentile(face,12))
    profile=[(248,101,25,12),(256,108,25,14),(267,120,27,12),(279,141,28,11),(282,154,25,10),(288,163,20,10),(297,162,14,9),(306,156,9,7),(313,154,6,6)]
    vs=[];fs=[];uv=[];weight=[];N=18;centers=[at(x,y,z+zz*u) for x,y,zz,r in profile]
    for i,(x,y,zz,r) in enumerate(profile):
        tangent=(centers[min(i+1,len(profile)-1)]-centers[max(0,i-1)]).normalized();a=tangent.cross(Vector((0,1,0))).normalized();b=tangent.cross(a)
        for j in range(N):
            t=j*math.tau/N;vs.append(centers[i]+(a*math.cos(t)+b*math.sin(t))*r*(1+.063*math.sin(i+t*3))*u)
            uv.append((183+7*math.cos(t),104+10*i+3*math.sin(t)))
            mix=float(np.clip((i-3)/3,0,1));hand=float(np.clip((i-6)/2,0,1));weight.append({'upper_arm.L':1-mix,'forearm.L':mix*(1-hand),'hand.L':hand})
            if i:
                prev=(i-1)*N;cur=i*N;k=(j+1)%N;fs.append((prev+j,prev+k,cur+k,cur+j))
    fs+=[tuple(reversed(range(N))),tuple((len(profile)-1)*N+j for j in range(N))]
    me=bpy.data.meshes.new('Bent sleeve');me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new('Raised register sleeve',me);bpy.context.collection.objects.link(o);me.materials.append(mat('Clerk coat sleeve',1,.84,.02))
    layer=me.uv_layers.new(name='Sleeve cloth')
    for poly in me.polygons:
        poly.use_smooth=True
        for l in poly.loop_indices:
            x,y=uv[me.loops[l].vertex_index];layer.data[l].uv=((x-offset[0])/(sc*W),1-(y-offset[1])/(sc*H))
    groups={n:o.vertex_groups.new(name=n) for n in weight[0]}
    for i,row in enumerate(weight):
        for n,wt in row.items():
            if wt:groups[n].add([i],wt,'REPLACE')
    o.parent=rig;o.modifiers.new('Sleeve bend','ARMATURE').object=rig
    # Fill the small center seam beneath the overlapping lapels with a painted waistcoat.
    middle=[];quads=[];pixels=[];N=28
    for i,(y,rx,front_depth,depth_radius) in enumerate([(90,13,32,12),(104,23,33,18),(127,30,35,22),(151,32,36,22),(183,29,37,20),(211,26,38,19),(237,25,40,17)]):
        for j in range(N):
            ang=j*math.tau/N;x=mid(y)+rx*math.cos(ang)
            middle.append(at(x,y,z+(front_depth+depth_radius*math.sin(ang))*u))
            pixels.append((216+10*math.cos(ang),93+i*17+2*math.sin(ang)))
            if i:
                A=(i-1)*N;B=i*N;k=(j+1)%N;quads.append((A+j,A+k,B+k,B+j))
    me=bpy.data.meshes.new('Inner waistcoat');me.from_pydata(middle,[],quads);me.update();under=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(under);me.materials.append(mat('Clerk waistcoat',1,.83,.03))
    uv=me.uv_layers.new(name='Woven waistcoat')
    for poly in me.polygons:
        poly.use_smooth=True
        for li in poly.loop_indices:
            x,y=pixels[me.loops[li].vertex_index];uv.data[li].uv=((x-offset[0])/(sc*W),1-(y-offset[1])/(sc*H))
    a=under.vertex_groups.new(name='chest');b=under.vertex_groups.new(name='spine')
    for i in range(len(middle)):
        mix=float(np.clip((i//N-2)/4,0,1));a.add([i],1-mix,'REPLACE');b.add([i],mix,'REPLACE')
    under.parent=rig;under.modifiers.new('Waistcoat skin','ARMATURE').object=rig
    return z

