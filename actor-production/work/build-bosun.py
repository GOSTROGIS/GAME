from pathlib import Path
import sys,bpy,bmesh,numpy as np,math,json
from mathutils import Vector
w=Path(__file__).resolve().parent;out=w/'polished-renders/quarantine_bosun';source=out/'suit.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
def center(x,y):return .09*(x-242)+4*np.sin((y-20)/90)+16*np.exp(-((x-275)/29)**2-((y-537)/70)**2)-12*np.exp(-((x-169)/34)**2-((y-604)/70)**2)
def pt(x,y,d):return Vector(((x-212)/220,d/220,(560-y)/220))
def at(x,y):return pt(x,y,center(x,y))
def mat(n,col,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
bodymat=mat('Encrusted oilskin and mail',(.06,.05,.04),.28,.29);tex=bpy.data.images.load(str(source));tex.pack();nt=bodymat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
steel=mat('Oil-black burnished hanger',(.11,.105,.091),.8,.34);thread=mat('Wet suspended filaments',(.052,.046,.041),.62,.29);silver=mat('Polished points of contact',(.17,.14,.10),.78,.3)
rig=bpy.data.objects.new('Quarantine Bosun',bpy.data.armatures.new('Salvage suit and tackle'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(n,h,t,parent=None):
 b=rig.data.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=rig.data.edit_bones[parent]
segments=[('pelvis',(245,373),(241,321),None),('spine',(241,321),(241,239),'pelvis'),('chest',(241,239),(239,162),'spine'),('helmet',(240,156),(242,64),'chest')]
for side,coords in [('L',[(190,174),(151,213),(112,227),(93,217)]),('R',[(303,164),(349,241),(372,317),(366,344)]),('lower',[(293,350),(325,393),(333,446),(333,473)])]:
 for i,n in enumerate(['upper','forearm','hand']):segments.append((n+'.'+side,coords[i],coords[i+1],('chest' if side!='lower' else 'pelvis') if i==0 else ['upper','forearm'][i-1]+'.'+side))
for side,coords in [('L',[(218,382),(212,463),(173,577),(146,630)]),('R',[(271,375),(277,466),(291,549),(258,593)])]:
 for i,n in enumerate(['thigh','calf','boot']):segments.append((n+'.'+side,coords[i],coords[i+1],'pelvis' if i==0 else ['thigh','calf'][i-1]+'.'+side))
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
centerwheel=pt(246,290,-52);axis=Vector((-.53,-.84,-.11)).normalized()
bone('wheel',centerwheel,centerwheel+axis*.25,'spine')
bone('gaff',pt(102,223,-17),pt(79,152,-14),'hand.L')
bone('hoop',pt(235,381,10),pt(231,477,9),'pelvis')
bone('anchor',pt(224,593,5),pt(224,651,8),'hoop')
bpy.ops.object.mode_set(mode='OBJECT')
def skin(ob,weights):
 for i,ws in enumerate(weights):
  for name,val in ws:
   if val<.00001:continue
   gr=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);gr.add([i],float(val),'REPLACE')
 ob.parent=rig;ob.modifiers.new('Diving suit joints','ARMATURE').object=rig
def newmesh(name,vs,faces,material):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],faces);m.materials.append(material);m.update();ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
 for f in m.polygons:f.use_smooth=True
 return ob
data=np.load(out/'body.npz');v=data['v'];ob=newmesh('Diving suit and gauntlets',np.column_stack(((v[:,0]-212)/220,v[:,2]/220,(560-v[:,1])/220)).tolist(),data['t'].tolist(),bodymat)
bm=bmesh.new();bm.from_mesh(ob.data)
if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(ob.data);bm.free();bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Native contour reduction','DECIMATE');mod.ratio=.215;bpy.ops.object.modifier_apply(modifier=mod.name)
uv=ob.data.uv_layers.new(name='Paint')
for loop in ob.data.loops:
 co=ob.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=((212+220*co.x)/453,1-(560-220*co.z)/680)
xy=np.array([[212+220*v.co.x,560-v.co.z*220] for v in ob.data.vertices]);dist=[]
for n,a,b,parent in segments:
 a=np.array(a);d=np.array(b)-a;f=np.clip(((xy-a)@d)/(d@d),0,1);dist.append(np.linalg.norm(xy-a-f[:,None]*d,axis=1))
scores=np.exp(-(np.array(dist).T-np.min(dist,axis=0)[:,None])/6);kept=np.argsort(scores,axis=1)[:,-4:];skin(ob,[[(segments[j][0],r[j]/sum(r[ks])) for j in ks] for r,ks in zip(scores,kept)])
def rod(name,path,rr,material,weight,sides=10):
 vs=[];fs=[]
 for i,c in enumerate(path):
  axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=axis.cross(Vector((0,1,0)) if abs(axis.y)<.95 else Vector((1,0,0))).normalized();v=axis.cross(u)
  for j in range(sides):vs.append(c+float(rr[i])/220*(u*math.cos(math.tau*j/sides)+v*math.sin(math.tau*j/sides)))
 for i in range(len(path)-1):
  for j in range(sides):fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
 fs.extend([tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))]);o=newmesh(name,vs,fs,material);skin(o,[weight[i] for i in range(len(path)) for j in range(sides)])
def rod1(n,path,rr,m,b):rod(n,path,rr,m,[[(b,1)]]*len(path))
brass=mat('Tarnished bronze',(.133,.094,.055),.71,.45);iron=mat('Blued wrought iron',(.055,.060,.066),.69,.45);edge=mat('Worn raised edges',(.191,.170,.126),.78,.38);rope=mat('Tarred hemp',(.061,.044,.029),.18,.78);hide=mat('Oxblood wrappings',(.093,.038,.021),.2,.57)
raw=bpy.data.images.load(str(w/'GAME/assets/bestiary/forms/anchored-quarantine/quarantine-bosun-v1.png'));raw.pack()
paint=mat('Painted rust and salt texture',(1,1,1),.25,.45);tn=paint.node_tree.nodes.new('ShaderNodeTexImage');tn.image=raw;paint.node_tree.links.new(tn.outputs['Color'],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
u=Vector((1,0,0));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u).normalized()
def wheel(x,y,d=0):return centerwheel+(u*x+v*y+axis*d)/220
def ring(n,ctr,a,b,rx,ry,rad,m,bone):
 path=[ctr+(a*float(rx*math.cos(t))+b*float(ry*math.sin(t)))/220 for t in np.linspace(0,math.tau,97)];rod1(n,path,[rad]*len(path),m,bone)
def turn(n,p,ax,profile,m,b):
 rod1(n,[p+ax*(float(t)/220) for t,r in profile],[r for t,r in profile],m,b)
def buttons(n,base,axis,r,m,b):
 turn(n,base,axis,[(-1.0,r),(0,r),(1.25,r*.8),(1.9,r*.45)],m,b)
ring('Cast helm rim',centerwheel,u,v,73,73,5.1,iron,'wheel');ring('Wheel rim fillet',wheel(0,0,3.9),u,v,74.3,74.3,.95,brass,'wheel')
ring('Inside wheel bead',wheel(0,0,4.1),u,v,70.4,70.4,.72,edge,'wheel')
turn('Wheel sleeve into coat',centerwheel,axis,[(-50,10),(-32,12),(-18,14),(-8,17),(-3,18)],iron,'spine')
turn('Projecting bearing housing',centerwheel,axis,[(-9,15),(-5,18),(2,24),(8,24),(11,21),(18,20),(23,21),(29,19),(32,16),(35,16),(37,12),(40,10),(40.3,4)],brass,'wheel')
for t,r in [(2,24.4),(7,24.3),(22,21),(30,18.8),(36,15.8)]:turn('Concentric hub ridge',centerwheel,axis,[(t,r),(t+.86,r)],edge,'wheel')
angles=[8,43,78,112,147,177,208,240,273,306,335]
for i,deg in enumerate(angles):
 t=math.radians(deg);dx,dy=math.cos(t),math.sin(t);radial=(u*dx+v*dy).normalized()
 pts=[wheel(dx*r,dy*r,d) for r,d in [(15,4),(24,3),(36,1),(45,0),(56,-1),(68,0),(73,0)]]
 rod1('Turned wheel spoke',pts,[5.4,5.6,3.25,3.75,2.9,4.1,4.3],iron,'wheel')
 buttons('Rim rivet',wheel(dx*73,dy*73,4.8),axis,1.5,edge,'wheel')
 if deg in [8,43,147,177,208,335]:
  reach={8:137,43:102,147:104,177:145,208:125,335:146}[deg]
  turn('Oak wheel handle',centerwheel,radial,[(71,4.7),(79,5.2),(82,5.0),(86,4.45),(reach-18,4.2),(reach-13,6.25),(reach-4,6.7),(reach,5.2)],brass,'wheel')
  for r in np.arange(reach-18,reach-3,2.1):turn('Wheel handle leather binding',centerwheel,radial,[(r,6.35),(r+.84,6.45)],hide,'wheel')
def spl(points,per=7):
 p=np.asarray(points);out=[]
 for i in range((len(p)-1)*per+1):
  f=i/per;k=min(int(f),len(p)-2);t=f-k;a,b,c,d=[p[min(max(j,0),len(p)-1)] for j in (k-1,k,k+1,k+2)];out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return out
def gaff(x,y):return pt(x,y,-18+.031*(y-222))
staff=[(51,39),(59,72),(68,110),(85,169),(101,220),(124,300),(148,380),(164,440),(179,502)]
pp=[gaff(*q) for q in spl(staff)];rr=[.75+max(0,1-abs(t-.44)/.58)*5.45 for t in np.linspace(0,1,len(pp))];rod1('Gaff stave',pp,rr,iron,'gaff')
shaft=(gaff(102,225)-gaff(89,178)).normalized()
for t in [76,103,168,176,184,194,202,211,236,246,303,309,435,443]:
 x=51+(t-39)*.276;base=gaff(x,t);turn('Gaff stave ferrule',base,shaft,[(-1.3,5.8),(-.5,6.55),(1.1,6.55),(2.1,5.3)],brass,'gaff')
# The broad crescent blade and its tips have a sharpened diamond cross-section, with an etched front.
upper=[(37,133),(28,124),(22,110),(24,94),(30,80),(38,69),(51,61),(64,57),(79,58),(91,66),(101,78),(107,92),(109,108)]
lower=[(37,133),(31,121),(30,110),(33,99),(38,87),(45,78),(56,73),(67,70),(78,71),(87,77),(96,85),(103,96),(109,108)]
A=spl(upper);B=spl(lower);vs=[];fs=[]
for a,b in zip(A,B):
 mid=(a+b)*.5
 for x,y,d in [(*a,0),(*mid,-3),(*b,0),(*mid,3)]:vs.append(gaff(x,y)+Vector((0,d/220,0)))
for i in range(len(A)-1):
 for j in range(4):fs.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
blade=newmesh('Split crescent gaff blade',vs,fs,paint);uv=blade.data.uv_layers.new(name='Gaff concept')
for l in blade.data.loops:
 c=blade.data.vertices[l.vertex_index].co;uv.data[l.index].uv=((212+220*c.x)/453,1-(560-c.z*220)/680)
skin(blade,[[('gaff',1)]]*len(vs))
p=[gaff(*q) for q in spl([(23,173),(23,133),(26,105),(39,74),(61,59),(81,59),(102,75),(125,108)])];rod1('Gaff retaining chain',p,[.7]*len(p),brass,'gaff')
# Two bundled hoop strands, braided wire and a hanging anchor span the full lower width behind the legs.
outline=[(47,372),(43,409),(48,450),(63,492),(87,529),(122,558),(170,583),(219,598),(270,591),(322,573),(366,546),(403,511),(421,469),(433,420),(430,379)]
pc=spl(outline,12);ps=[pt(x,y,13+.065*(x-235)+4*np.cos((y-380)/62)) for x,y in pc]
rod1('Thick hoop core',ps,[4.65]*len(ps),rope,'hoop')
for j in range(3):
 twist=[]
 for i,p in enumerate(ps):
  ax=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized();n=ax.cross(Vector((0,1,0))).normalized();b=ax.cross(n);t=i*.77+j*math.tau/3;twist.append(p+(n*math.cos(t)+b*math.sin(t))*(3.8/220))
 rod1('Twisted hoop strand',twist,[1.55]*len(twist),brass if j==1 else rope,'hoop',)
for i in [0,13,50,93,143,len(ps)-1]:
 d=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized();turn('Hoop shackle',ps[i],d,[(-3.0,7.6),(-1.7,8.0),(1.6,8),(3.0,7.6)],iron,'hoop')
for side,chainpath in [('L',[(205,135),(176,162),(130,205),(97,260),(68,322),(47,374)]),('R',[(278,106),(312,141),(349,190),(378,243),(403,305),(429,378)])]:
 arr=spl(chainpath,11);p=[pt(x,y,18+6*np.sin(i/13)) for i,(x,y) in enumerate(arr)];jaw='chest'
 weight=[]
 for i in range(len(p)):
  t=i/(len(p)-1);weight.append([(jaw,1-t),('hoop',t)])
 rod('Hoop suspension lanyard',p,[1.72]*len(p),rope,weight)
 for i in range(3,len(p)-2,2):
  tangent=(p[i+2]-p[i-2]).normalized();other=tangent.cross(Vector((0,1,0))).normalized() if i%4 else Vector((0,1,0));cx=p[i]
  points=[cx+(tangent*float(4.2*math.cos(t))+other*float(2.5*math.sin(t)))/220 for t in np.linspace(0,math.tau,12)]
  rod('Hoop suspension link',points,[.82]*len(points),iron,[weight[i]]*len(points))
a=pt(222,599,6);ax=Vector((.02,.02,-1)).normalized();turn('Anchor shank',a,ax,[(-.2,4.01),(8,5.6),(13,4.5),(18,3.3),(48,3.1),(57,4.3)],iron,'anchor')
for side in (-1,1):
 p=[pt(222+side*dx,y,6) for dx,y in [(0,655),(5,655),(13,650),(17,642),(19,631)]]
 rod1('Anchor fluke',p,[4.1,4.65,4,3.45,.24],iron,'anchor')
# Stay lines join the lower cross brace to the ring. The ropes and knots orbit with the hoop.
for x,y,xe,ye in [(73,536,170,457),(392,541,294,485),(48,377,131,313),(428,377,379,343)]:
 points=[pt(x+(xe-x)*t,y+(ye-y)*t+3*np.sin(math.pi*t),13-3*t) for t in np.linspace(0,1,21)]
 rod1('Hoop diagonal stay',points,[1.65]*len(points),rope,'hoop')
 outer=[]
 for i,c in enumerate(points):outer.append(c+Vector((math.sin(i*2.5),math.cos(i*2.5),0))*.006)
 rod1('Twist on brace stay',outer,[.74]*len(outer),brass,'hoop')
for x,y,ang in [(48,377,-.35),(74,534,-.68),(391,539,.71),(428,379,.32)]:
 p=pt(x,y,11);a=Vector((math.cos(ang),0,math.sin(ang)));b=Vector((-math.sin(ang),0,math.cos(ang)))
 ring('Spliced lower hoop eye',p,a,b,11,14,.98,brass,'hoop')
for n,pp in [('Blade spine',A),('Blade sharpened lip',B)]:
 rod1(n,[gaff(*q) for q in pp],[.35+.48*np.sin(k*math.pi/(len(pp)-1)) for k in range(len(pp))],edge,'gaff')
# Bake tarnish from the reference on forward-facing ironwork. Triangles whose projected
# position falls over black use their forged base material.
pix=np.empty(len(raw.pixels),dtype=np.float32);raw.pixels.foreach_get(pix);pix=pix.reshape(raw.size[1],raw.size[0],4)
for o in list(bpy.context.scene.objects):
 if o.type!='MESH' or o.name.startswith(('Diving suit','Split crescent')):continue
 if not any(g.name in ('gaff','wheel') for g in o.vertex_groups):continue
 m=o.data;m.materials.append(paint);slot=len(m.materials)-1;uv=m.uv_layers.new(name='Metalwork reference')
 for l in m.loops:
  c=m.vertices[l.vertex_index].co;uv.data[l.index].uv=((212+220*c.x)/453,1-(560-c.z*220)/680)
 for f in m.polygons:
  c=f.center;x=min(raw.size[0]-1,max(0,int((212+c.x*220)*raw.size[0]/453)));y=min(raw.size[1]-1,max(0,int((1-(560-c.z*220)/680)*raw.size[1])))
  if f.normal.y<.26 and np.max(pix[y,x,:3])>.008:f.material_index=slot
# Combine geometry by material on export, retaining individual skin groups and all controls.
bpy.ops.object.select_all(action='DESELECT')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in meshes:
 if o.data.uv_layers:o.data.uv_layers[0].name='Paint'
 o.data.validate(clean_customdata=False);o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join();bpy.context.object.data.validate(clean_customdata=False);bpy.context.object.data.update()
dest=out/'quarantine-bosun-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.visible_get() and o.vertex_groups]
def coords():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();return np.vstack([np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]) for o in (s.evaluated_get(dg) for s in objs)])
gs=[]
for o in objs:
 for v in o.data.vertices:
  top=max(v.groups,key=lambda g:g.weight);gs.append(o.vertex_groups[top.group].name if top.weight>.94 else '')
gs=np.array(gs);rest=coords();h=np.ptp(rest[:,2]);report={}
for n,target,still,ax in [('wheel','wheel','hand.R',1),('hoop','anchor','wheel',0),('gaff','gaff','wheel',0),('anchor','anchor','hoop',0),('hand.L','gaff','hand.R',0),('upper.L','gaff','hand.R',0),('upper.R','hand.R','gaff',0),('upper.lower','hand.lower','wheel',0),('thigh.L','boot.L','boot.R',0),('thigh.R','boot.R','boot.L',0),('helmet','helmet','wheel',0)]:
 b=rig.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler[ax]=.40;d=np.linalg.norm(coords()-rest,axis=1)/h;move=float(np.quantile(d[gs==target],.90));stillness=float(np.quantile(d[gs==still],.95))
 assert move>.003 and stillness<.002,(n,move,stillness);report[n]={'travel':move,'otherP95':stillness,'testedVertices':int((gs==target).sum())};b.rotation_euler[ax]=0
(out/'bosun-pose-review.json').write_text(json.dumps(report,indent=2));print('11 independent wheel, gaff, hoop, anchor, arm, leg and helmet controls passed')

