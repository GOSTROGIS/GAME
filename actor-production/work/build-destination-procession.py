from pathlib import Path
import math,bmesh,hashlib
exec((Path(__file__).resolve().parent/'destination-space.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
# Start from the verified production rig and leave every original axle and bell at its original rest transform.
base_hash='9c9d5c292f46a0fffa919e618aad9346b556adda697d29e22547c180825fc845'
assert hashlib.sha256((pre/name).read_bytes()).hexdigest()==base_hash
def material(n,col,metal=.3,rough=.63):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
stone=material('Charred voussoir',(.092,.075,.055),.26,.73);soot=material('Archivolt shadows',(.041,.032,.024));brass=material('Weathered gate brass',(.19,.129,.061),.61,.53);band=material('Tarred wagon sill',(.063,.041,.024),.27,.72);iron=material('Iron-bound processional wheel',(.085,.068,.043),.55,.55);road=material('Blank road beyond the refuge',(.90,.84,.68),.04,.78);bs=road.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.93,.77,1);bs.inputs['Emission Strength'].default_value=2.1
native=bpy.data.images.load(str(w/'GAME/assets/bestiary/forms/last-pest-cart/destination-erased-v1.png'));native.pack();paint=material('Cut stones of the lost gate',(1,1,1),.16,.65);nt=paint.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=native;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
mats=[stone,soot,brass,band,iron,road,paint];verts=[];faces=[];mi=[];weights=[]
def block(ps,fs,bind,mat):
 ix=len(verts);verts.extend(ps);weights.extend([bind]*len(ps));faces.extend(tuple(ix+v for v in f) for f in fs);mi.extend([mats.index(mat)]*len(fs))
def beam(a,b,rad,bind,mat,r2=None,N=9):
 a,b=Vector(a),Vector(b);direction=(b-a).normalized();u=direction.cross(Vector((0,1,0)) if abs(direction.y)<.8 else Vector((0,0,1))).normalized();v=direction.cross(u);r2=rad if r2 is None else r2
 vv=[c+(math.cos(t*math.tau/N)*u+math.sin(t*math.tau/N)*v)*r for c,r in ((a,rad),(b,r2)) for t in range(N)];ff=[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]+[tuple(reversed(range(N))),tuple(range(N,2*N))];block(vv,ff,bind,mat)
def point(x,y,off=0):return pnt(x,y,-.448+sx*.46*(x-270)+off)
# Remove the painted-over arch core and its obstructing inner jamb. Preserve external buttresses and all original hardware.
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();drop=[]
for v in bm.verts:
 xx,yy=screen(body.matrix_world@v.co);half=np.interp(yy,[47,70,100,130,220,241],[10,38,52,58,58,50])
 if 47<yy<241 and abs(xx-270)<half:drop.append(v)
bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(body.data);bm.free();body.data.update()
# Nested pointed arches backed by a lit recessed road. The plane of the new doorway is squarely visible from front and combat cameras.
def outline(half,head,spring=141,bottom=237):
 left=[(-1,1),(-1,.77),(-.95,.61),(-.85,.46),(-.69,.32),(-.48,.19),(-.25,.085),(0,0)]
 xys=[(270-half,bottom),(270-half,spring)]+[(270+half*k,head+(spring-head)*y) for k,y in left[1:]]
 return xys+[(540-x,y) for x,y in reversed(xys[:-1])]
sil=outline(28,102);roadface=[point(x,y,.024) for x,y in sil];block(roadface,[tuple(range(len(sil)))],'chassis',road)
for half,head,width,off,mm in [(29,101,4,-.005,brass),(33,94,4,-.001,stone),(37,87,6,-.004,paint),(44,77,5,.004,soot),(50,65,5,.01,paint),(55,56,4,.014,stone)]:
 aa=outline(half,head);bb=outline(half+width,head-width*1.4)
 for k in range(len(aa)-1):
  p1,p2=aa[k:k+2];p3,p4=bb[k:k+2];quad=[point(*p1,off),point(*p2,off),point(*p4,off),point(*p3,off)];back=[v+Vector((0,.027,0)) for v in quad];block(quad+back,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(0,3,7,4),(1,5,6,2)],'chassis',mm)
  if k%2==0 and k not in (0,len(aa)-2):beam(quad[0],quad[3],sx*.58,'chassis',brass)
 for k in (0,-1):
  xx,yy=aa[k];beam(point(xx,232,off),point(xx,145,off),sx*1.2,'chassis',brass)
# Side returns extend from the projecting entrance back into surviving shell rather than leaving a detached façade.
for sg in (-1,1):
 for j,(h,y) in enumerate([(55,235),(55,150),(48,100),(37,78),(20,62),(0,53)]):
  if j:
   q1=point(270+sg*lh,ly,.025);q2=point(270+sg*h,y,.025);r1=pnt(270+sg*(lh+4),ly,-.12 if sg>0 else -.016);r2=pnt(270+sg*(h+4),y,-.12 if sg>0 else -.016);block([q1,q2,r2,r1],[(0,1,2,3)],'chassis',paint)
  lh,ly=h,y
 for yy in (151,179,209,235):
  beam(point(270+sg*30,yy,-.011),point(270+sg*58,yy,-.011),sx*2,'chassis',stone)
for i in range(5):
 x=231+i*17;beam(point(x,241,.02),pnt(x-(3-i)*14,249,-.68),sx*1.9,'chassis',stone)
# The road turns up into the refuge in five staggered, tapering ribbons. Each has its own edge and weathered underside.
for k in range(5):
 left=k%2==0;sg=-1 if left else 1;outer=270+sg*(61+19*(k//2));tipx=270+sg*(6+k*.9);tipy=184+k*8
 path=[];width=[];pieces=15
 for m0 in range(pieces):
  t=m0/(pieces-1);xx=tipx+(outer-tipx)*(1-t)**1.6;yy=tipy+(246-tipy)*(1-t**2.25)
  base=point(xx,yy,-.019-.124*(1-t)**1.8);path.append(base);width.append(sx*(.1+3.9*(1-t)**.7))
 for j in range(pieces-1):
  v1,v2=path[j],path[j+1];wa=Vector((0,.6,.8))*width[j];wb=Vector((0,.6,.8))*width[j+1]
  block([v1-wa,v2-wb,v2+wb,v1+wa],[(0,1,2,3)],'chassis',paint if k%2==0 else stone)
  beam(v1+wa,v2+wb,width[j]*.18,'chassis',brass,width[j+1]*.18,N=6)
# Travertine threshold and the rear archivolt close the sill and reveal the depth of the opening from both directions.
for xx in range(225,315,10):
 a=point(xx,238,-.032);b=point(xx+10,238,-.032);c=point(xx+10,238,.077);dd=point(xx,238,.077);v=Vector((0,0,-.015));block([a,b,c,dd,a+v,b+v,c+v,dd+v],[(0,1,2,3),(0,4,5,1),(3,2,6,7)],'chassis',stone)
for half,head in ((30,101),(39,85),(50,67)):
 pp=[point(x,y,.061) for x,y in outline(half,head)]
 for a,b in zip(pp,pp[1:]):beam(a,b,sx*(2 if half!=39 else 2.8),'chassis',brass if half==39 else stone)
for sg in (-1,1):
 for j in range(1,10):
  t=j/10;dep=-.448+( .34 if sg==1 else .43)*t
  a=pnt(270+sg*54,149,dep);b=pnt(270+sg*47,94,dep);c=pnt(270+sg*22,64,dep);d=pnt(270,53,dep);beam(a,b,sx*1.4,'chassis',stone);beam(b,c,sx*1.4,'chassis',stone);beam(c,d,sx*1.4,'chassis',stone)
# A closely staggered file of iron-bound road wheels runs along both faces of the empty wagon deck.
new=[]
for rank,(dz,bias) in enumerate(((-.181,1),(.095,-1))):
 for j,(x,y,r) in enumerate([(113,316,17),(143,332,24),(173,313,19),(201,328,24),(234,319,20),(261,330,23),(288,322,21),(316,332,24),(345,313,22),(371,324,23),(402,315,21),(428,324,22),(456,309,21),(483,323,20)]):
  x=x+rank*4;y=y-rank*9+(j%3)*2;center=pnt(x,y,dz+.029*math.sin(j*.8));radius=r*sx;ax=Vector((.28+.12*np.sin(j*.6),-.92,.02)).normalized();key=f'procession.{rank+1}.{j+1:02d}';new.append((key,center,radius,ax))
bpy.context.view_layer.objects.active=rig;bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for key,c,r,ax in new:
 k=rig.data.edit_bones.new(key);k.head=rig.matrix_world.inverted()@c;k.tail=rig.matrix_world.inverted()@(c+ax*r);k.parent=rig.data.edit_bones['chassis']
bpy.ops.object.mode_set(mode='OBJECT')
for j,(key,c,r,ax) in enumerate(new):
 u=ax.cross(Vector((0,0,1))).normalized();v=ax.cross(u).normalized();N=32;ray=lambda t:u*math.cos(t)+v*math.sin(t)
 for rr,wide,depth,mat in [(1,.105,.16,iron),(.89,.09,.125,band)]:
  vs=[c+r*(ray(i*math.tau/N)*rad+ax*d) for rad,d in ((rr,-depth),(rr,depth),(rr-wide,depth),(rr-wide,-depth)) for i in range(N)];ff=[(k*N+i,k*N+(i+1)%N,((k+1)%4)*N+(i+1)%N,((k+1)%4)*N+i) for k in range(4) for i in range(N)];block(vs,ff,key,mat)
 for k in range(10):
  s=ray(k*math.tau/10+j*.13);beam(c+s*r*.09,c+s*r*.88,r*.055,key,band,r*.036,6)
  if k%2==0:beam(c+s*r*.94+ax*r*.15,c+s*r*.94+ax*r*.2,r*.03,key,brass,N=6)
 beam(c-ax*r*.20,c+ax*r*.23,r*.18,key,brass,r*.14);mount=pnt(50+(c.x-pa.x)/sx,272,c.y+.022);beam(c+ax*r*.20,mount,r*.11,'chassis',iron)
# Two substantial longitudinal deck rails and vertical carriage skirting tie the denser file into the surviving wagon.
for d in (-.15,.13):
 for h in (262,277):
  for i,(a,b) in enumerate(zip([106,169,233,296,362,428],[169,233,296,362,428,487])):
   beam(pnt(a,h,d),pnt(b,h+.8,d),sx*4.0,'chassis',band,N=6)
 for i,x in enumerate(np.arange(116,484,14)):
  a=pnt(x,261,d);b=pnt(x+(i%3-1)*2,279+np.sin(i)*3,d);beam(a,b,sx*2.6,'chassis',iron,N=6)
m=bpy.data.meshes.new('Processional arch and wagon train');m.from_pydata(verts,[],faces);m.update();ob=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(ob)
for mm in mats:m.materials.append(mm)
for f,i in zip(m.polygons,mi):f.material_index=i
lay=m.uv_layers.new(name='Canon');ww={}
for lp in m.loops:
 x,y=screen(m.vertices[lp.vertex_index].co);lay.data[lp.index].uv=(x/600,1-y/400)
for idx,ww_ in enumerate(weights):ww.setdefault(ww_,[]).append(idx)
for k,idx in ww.items():ob.vertex_groups.new(name=k).add(idx,1,'REPLACE')
ob.parent=rig;ob.matrix_parent_inverse=rig.matrix_world.inverted();ob.modifiers.new('Processional motion','ARMATURE').object=rig
bpy.ops.export_scene.gltf(filepath=str(out/name),export_animations=False)

