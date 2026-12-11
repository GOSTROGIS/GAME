"""Small Blender mesh and reimport checks shared by the mobile Shuttered Ward props."""
from pathlib import Path
from mathutils import Vector
import bpy,numpy as np,math,json
class Ward:
    def __init__(self,w,slug,reference_scale=False):
        self.w=w;self.slug=slug;self.out=w/'polished-renders'/slug;self.out.mkdir(parents=True,exist_ok=True)
        self.d=w/'actor-drafts/bestiary'/slug;bpy.ops.wm.read_factory_settings(use_empty=True)
        self.unit=1/200;self.center=np.array([0,0,1.])
        self.body=None
        if reference_scale:
            bpy.ops.import_scene.gltf(filepath=str(self.d/'textured.glb'));self.body=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
            self.points=self.coords(self.body);self.center=(self.points.min(0)+self.points.max(0))/2;self.unit=max(np.ptp(self.points[:,[0,2]],axis=0))*1.16/480
        self.rig=bpy.data.objects.new(slug,bpy.data.armatures.new('Actuated field specimen'));bpy.context.collection.objects.link(self.rig);self.bones={}
    @staticmethod
    def coords(o):
        p=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',p);m=np.asarray(o.matrix_world);return p.reshape(-1,3)@m[:3,:3].T+m[:3,3]
    def at(self,x,y,z):return Vector(self.center+np.array([x-240,z,240-y])*self.unit)
    def xy(self,p):return np.column_stack((240+(p[:,0]-self.center[0])/self.unit,240-(p[:,2]-self.center[2])/self.unit))
    def depth(self,x,y):
        xy=self.xy(self.points);idx=np.argsort(np.linalg.norm(xy-[x,y],axis=1))[:19];return (np.median(self.points[idx,1])-self.center[1])/self.unit
    def addbones(self,rows):
        bpy.context.view_layer.objects.active=self.rig;bpy.ops.object.mode_set(mode='EDIT')
        for name,a,b,parent in rows:
            ob=self.rig.data.edit_bones.new(name);ob.head=self.at(*a);ob.tail=self.at(*b)
            if parent:ob.parent=self.rig.data.edit_bones[parent]
            self.bones[name]=(np.array(a),np.array(b))
        bpy.ops.object.mode_set(mode='OBJECT')
    def bind(self,o,weights):
        if isinstance(weights,str):weights=[{weights:1}]*len(o.data.vertices)
        gr={}
        for i,row in enumerate(weights):
            for k,v in row.items():
                if v<=1e-7:continue
                if k not in gr:gr[k]=o.vertex_groups.new(name=k)
                gr[k].add([i],float(v),'REPLACE')
        o.parent=self.rig;o.modifiers.new('Specimen skin','ARMATURE').object=self.rig
    @staticmethod
    def mat(name,rgb,metal=0,rough=.65):
        m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
    def mesh(self,name,vs,fs,mat,bind):
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
        for f in me.polygons:f.use_smooth=True
        self.bind(o,bind);return o
    def tube(self,name,pts,radii,mat,bone,closed=False,sides=10):
        pts=[self.at(*p) for p in pts];vs=[];fs=[]
        for i,p in enumerate(pts):
            a=pts[(i-1)%len(pts)] if i or closed else p;b=pts[(i+1)%len(pts)] if i<len(pts)-1 or closed else p
            axis=(b-a).normalized();n=axis.cross(Vector((0,1,0)) if abs(axis.y)<.88 else Vector((1,0,0))).normalized();q=axis.cross(n)
            for j in range(sides):
                t=math.tau*j/sides;vs.append(p+(n*math.cos(t)+q*math.sin(t))*float(radii[i]*self.unit))
        for i in range(len(pts) if closed else len(pts)-1):
            for j in range(sides):
                A=i*sides;B=(i+1)%len(pts)*sides;k=(j+1)%sides;fs.append((A+j,A+k,B+k,B+j))
        if not closed:fs.extend([tuple(reversed(range(sides))),tuple((len(pts)-1)*sides+j for j in range(sides))])
        return self.mesh(name,vs,fs,mat,bone)
    def combine_fittings(self):
        """Batch rigid and weighted fittings sharing one material and the same armature."""
        sets={}
        for ob in bpy.context.scene.objects:
            if ob.type=='MESH' and ob.parent==self.rig and len(ob.data.materials)==1:
                sets.setdefault(ob.data.materials[0],[]).append(ob)
        for material,items in sets.items():
            if len(items)<2:continue
            bpy.ops.object.select_all(action='DESELECT')
            for ob in items:ob.select_set(True)
            bpy.context.view_layer.objects.active=items[0]
            bpy.ops.object.join()
            bpy.context.object.name=material.name+' fittings'
    def export(self,tests,probe=None):
        name=self.slug.replace('_','-')+'-authored.glb';dest=self.out/name;bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups]
        labels=[]
        for ob in objs:
            for v in ob.data.vertices:
                g=max(v.groups,key=lambda x:x.weight);labels.append(ob.vertex_groups[g.group].name if g.weight>.73 else '')
        labels=np.array(labels)
        def positions():
            bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([self.coords(o.evaluated_get(dg)) for o in objs])
        rest=positions();h=np.ptp(rest[:,2]);report={}
        for joint,target,still,axis in tests:
            assert (labels==target).any() and (labels==still).any(),(joint,'missing independently weighted geometry',target,still)
            p=rig.pose.bones[joint];p.rotation_mode='XYZ';p.rotation_euler[axis]=.39
            dist=np.linalg.norm(positions()-rest,axis=1)/h;travel=float(np.quantile(dist[labels==target],.85));drift=float(np.median(dist[labels==still]))
            assert travel>.002 and drift<.002,(joint,travel,drift)
            report[joint]={'travel':travel,'stationaryMedian':drift,'sampledVertices':int((labels==target).sum())};p.rotation_euler[axis]=0
        if probe:report['geometry']=probe()
        (self.out/'ward-pose-review.json').write_text(json.dumps(report,indent=2));print(self.slug,len(tests),'isolated controls')
