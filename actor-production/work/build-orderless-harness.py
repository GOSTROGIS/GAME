"""Build the Orderless Pikeman's hollow harness, ivory stays and separate campaign equipment."""
from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector
w=Path(__file__).resolve().parent
out=w/'polished-renders/orderless_pikeman';out.mkdir(exist_ok=True,parents=True)
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
source=w/'GAME'/next(r['concept'] for r in roster if r['key']=='bestiary/orderless_pikeman')
bpy.ops.wm.read_factory_settings(use_empty=True)
def pos(x,y,d=0):return Vector(((x-255)/330,d/330,(750-y)/330))
def mat(name,color,metal=0,rough=.65):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;return m
paint=mat('Reference-painted blackened plate',(.1,.1,.1),.22,.62)
texture=paint.node_tree.nodes.new('ShaderNodeTexImage');texture.image=bpy.data.images.load(str(source));texture.image.pack()
paint.node_tree.links.new(texture.outputs['Color'],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
iron=mat('Oil-black iron',(.044,.040,.037),.66,.60);edge=mat('Weathered plate edges',(.143,.121,.091),.76,.48)
interior=mat('Dark iron reverse',(.034,.031,.030),.48,.73)
brass=mat('Oxidized bronze rivets',(.132,.084,.041),.67,.50)
leather=mat('Lit harness leather',(.068,.041,.024),0,.76);white=mat('Ivory linen',(.64,.56,.45),0,.91);wood=mat('Blackened ash',(.050,.031,.020),0,.74)
# Mirror a small patch of the original unadorned cuirass to produce repeatable hammered iron
# across the unobserved reverse. The plate ridges and rivets are modeled separately below.
raw=np.empty(len(texture.image.pixels),dtype=np.float32)
texture.image.pixels.foreach_get(raw); iw,ih=texture.image.size; raw=raw.reshape(ih,iw,4)
y0,y1=(int((1-v/760)*ih) for v in (279,235));x0,x1=(int(v/507*iw) for v in (276,296))
sample=raw[y0:y1,x0:x1].copy();sample[:,:,:3]=np.clip(sample[:,:,:3]*.47+.015,0,.25)
tile=np.concatenate((sample,sample[:,::-1]),axis=1);tile=np.concatenate((tile,tile[::-1]),axis=0)
reverse=bpy.data.images.new('Forged iron reverse albedo',width=tile.shape[1],height=tile.shape[0],alpha=False)
reverse.pixels.foreach_set(np.ascontiguousarray(tile).ravel());reverse.pack()
tree=interior.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.image=reverse
uvnode=tree.nodes.new('ShaderNodeTexCoord');mapping=tree.nodes.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(7,8,1)
tree.links.new(uvnode.outputs['UV'],mapping.inputs['Vector']);tree.links.new(mapping.outputs['Vector'],tex.inputs['Vector']);tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
# Shape coordinates are traced in the reference image; only depth is inferred.
rig=bpy.data.objects.new('Orderless Pikeman',bpy.data.armatures.new('Campaign harness joints'));bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
 ob=rig.data.edit_bones.new(name);ob.head=pos(*a);ob.tail=pos(*b)
 if parent:ob.parent=rig.data.edit_bones[parent]
 return name
bone('pelvis',(293,372,0),(291,337,0))
bone('spine',(291,337,0),(290,199,0),'pelvis')
bone('neck',(290,199,0),(292,157,0),'spine')
bone('head',(292,157,0),(290,99,0),'neck')
for side,sh,el,wr,palm,hip,knee,ankle,toe in [
 ('R',(247,196,-3),(210,247,-12),(209,267,-21),(213,291,-24),(259,365,2),(202,500,-2),(149,672,-3),(93,739,-25)),
 ('L',(348,197,0),(367,272,-4),(393,315,-8),(406,351,-10),(319,376,-4),(353,471,-17),(399,646,-4),(380,718,-25))]:
 bone('upper_arm.'+side,sh,el,'spine');bone('forearm.'+side,el,wr,'upper_arm.'+side);bone('hand.'+side,wr,palm,'forearm.'+side)
 bone('thigh.'+side,hip,knee,'pelvis');bone('shin.'+side,knee,ankle,'thigh.'+side);bone('foot.'+side,ankle,toe,'shin.'+side)
bone('banner',(358,184,19),(380,110,25),'spine');bone('banner.cloth',(380,110,25),(422,222,35),'banner')
bpy.ops.object.mode_set(mode='OBJECT')
# Geometry shares named material slots; per-face UVs preserve painted surface markings.
verts=[];faces=[];uvs=[];slot=[];skin=[];smooth=[];materials=[paint,iron,edge,interior,brass,leather,white,wood]
def vertex(x,y,d,joint):
 i=len(verts);verts.append(pos(x,y,d));uvs.append((x/507,1-y/760));skin.append({joint:1.} if isinstance(joint,str) else joint);return i
def face(idx,m,soft=False):faces.append(tuple(idx));slot.append(materials.index(m));smooth.append(soft)
def patch(name,rows,joint,segments=24):
 # Rings run left-to-right across the front then around to a separately shaded reverse.
 rings=[]
 for x,y,width,d,depth in rows:
  ring=[]
  for k in range(segments):
   a=math.tau*k/segments;ring.append(vertex(x+width*math.cos(a),y,d+depth*math.sin(a),joint))
  rings.append(ring)
 for i in range(len(rings)-1):
  for j in range(segments):
   jj=(j+1)%segments;front=math.sin((j+.5)*math.tau/segments)<.32
   face((rings[i][j],rings[i+1][j],rings[i+1][jj],rings[i][jj]),paint if front else interior,True)
 face(tuple(reversed(rings[0])),iron);face(rings[-1],iron)
def pipe(points,rads,joint,m,n=9):
 rings=[]
 for i,(x,y,d) in enumerate(points):
  a=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])
  a.normalize();b=a.cross(Vector((0,0,1)) if abs(a.z)<.92 else Vector((1,0,0))).normalized();c=a.cross(b).normalized();ring=[]
  for j in range(n):
   v=Vector((x,y,d))+rads[i]*(b*math.cos(math.tau*j/n)+c*math.sin(math.tau*j/n))
   ring.append(vertex(*v,joint))
  rings.append(ring)
 for a,b in zip(rings,rings[1:]):
  for j in range(n):face((a[j],a[(j+1)%n],b[(j+1)%n],b[j]),m,True)
 face(tuple(reversed(rings[0])),m);face(rings[-1],m)
def plate_between(a,b,ra,rb,joint):
 # Tapered hollow greaves follow their own shaft, with open ends and narrow rolled lips.
 ax,ay,az=a;bx,by,bz=b;dx,dy=bx-ax,by-ay;mag=math.hypot(dx,dy);nx,ny=dy/mag,-dx/mag
 rings=[]
 for t in (0,.04,.17,.45,.8,.965,1):
  r=ra*(1-t)+rb*t;r*=1.04 if t in (.04,.965) else 1;ring=[]
  for j in range(20):
   ang=math.tau*j/20
   ring.append(vertex(ax+dx*t+nx*r*math.cos(ang),ay+dy*t+ny*r*math.cos(ang),az+(bz-az)*t+.72*r*math.sin(ang),joint))
  rings.append(ring)
 for k in range(len(rings)-1):
  for j in range(20):
   m=paint if math.sin(math.tau*(j+.5)/20)<.42 else edge if k in (0,5) else interior
   face((rings[k][j],rings[k+1][j],rings[k+1][(j+1)%20],rings[k][(j+1)%20]),m,True)
def ribbon(path,widths,bindings):
 # Four crosswise vertices per station give straps thickness and a shallow crown.
 rings=[]
 for i,(x,y,z) in enumerate(path):
  a=path[max(0,i-1)];b=path[min(i+1,len(path)-1)];dx=b[0]-a[0];dy=b[1]-a[1];length=math.hypot(dx,dy);nx,ny=dy/length,-dx/length
  rings.append([vertex(x+nx*widths[i]*s,y+ny*widths[i]*s,z+off,bindings[i]) for s,off in [(-.5,0),(0,-1.3),(.5,0),(0,1.1)]])
 for a,b in zip(rings,rings[1:]):
  for j in range(4):face((a[j],a[(j+1)%4],b[(j+1)%4],b[j]),white,True)
def strap(path,widths,j1,j2):
 ribbon(path,widths,[{j1:1-i/(len(path)-1),j2:i/(len(path)-1)} if j1!=j2 else j1 for i in range(len(path))])
patch('Cuirass',[(289,167,15,0,12),(290,180,25,0,16),(292,196,33,0,21),(294,217,43,0,25),(295,240,40,0,24),(293,266,33,0,21),(291,296,25,0,18),(291,326,22,0,15),(292,344,23,0,15)],'spine')
patch('Sallet',[(291,95,4,0,4),(290,100,14,0,12),(290,111,19,0,16),(291,130,21,0,17),(292,153,19,0,14),(291,162,14,0,10)],'head')
patch('Gorget',[(291,153,12,0,10),(292,166,13,0,11),(291,181,14,0,12)],'neck')
patch('Fauld',[(292,342,22,1,14),(293,355,24,1,15),(291,375,32,0,16),(293,390,17,0,11),(294,402,6,2,5)],'pelvis')
patch('Shoulder R',[(252,182,4,-2,2),(249,186,9,-2,6),(245,194,12,-2,10),(240,204,10,-2,8),(238,211,9,-2,6)],'upper_arm.R')
patch('Shoulder L',[(345,175,4,-1,4),(346,181,13,-1,10),(347,192,19,-1,14),(348,210,22,-1,16),(350,221,19,-1,12)],'upper_arm.L')
strap([(278,160,0),(274,171,0),(265,176,1),(249,179,0),(240,187,0),(234,201,0),(233,211,0)],[5,8,9,10,10,8,6],'neck','upper_arm.R')
strap([(306,160,0),(311,173,0),(321,177,1),(336,181,1)],[5,8,10,7],'neck','upper_arm.L')
strap([(236,211,-3),(231,222,-5),(225,230,-8),(213,236,-11),(208,244,-12),(209,254,-16),(212,266,-21)],[7,8,9,9,10,9,6],'upper_arm.R','forearm.R')
strap([(356,217,-2),(363,237,-3),(367,251,-4),(367,267,-5),(371,276,-6),(383,281,-7),(391,282,-8),(393,294,-9),(394,315,-10)],[8,11,11,9,9,9,11,11,8],'upper_arm.L','forearm.L')
plate_between((393,310,-9),(406,347,-10),15,13,'forearm.L')
patch('Gauntlet',[(209,261,7,-21,7),(207,266,13,-23,10),(208,276,17,-24,12),(210,286,16,-24,12),(211,297,8,-23,6)],'hand.R')
# The second wrist trails a loop of linen beside the shield.
ribbon([(407,345,-10),(408,356,-10),(404,372,-10),(401,386,-11),(394,406,-12),(383,433,-13),(372,449,-14),(355,465,-14)], [8,11,12,13,10,8,8,5],['hand.L']*8)
for side,plates,ankle,foot in [
 ('R',[((254,364,1),(238,402,-1),11,10),((230,416,-1),(211,464,-2),13,14),((196,507,-1),(170,583,-1),14,13),((157,622,-2),(143,694,-3),11,15)],(149,686,-3),(95,739,-23)),
 ('L',[((318,376,-4),(341,416,-9),15,14),((353,471,-16),(364,522,-15),14,14),((372,557,-12),(387,607,-9),13,15),((396,650,-6),(399,696,-7),12,13)],(398,683,-7),(382,716,-22))]:
 joints=['thigh.'+side,('thigh.R' if side=='R' else 'shin.L'),'shin.'+side,'shin.'+side]
 first=plates[0][0];strap([(282 if side=='R' else 305,354,1),first],[9,8],'pelvis','thigh.'+side)
 for i,(a,b,ra,rb) in enumerate(plates):
  plate_between(a,b,ra,rb,joints[i])
  if i<len(plates)-1:
   to=plates[i+1][0];x=(b[0]+to[0])/2 + (4 if side=='R' else 5);y=(b[1]+to[1])/2
   strap([b,(x,y,(b[2]+to[2])/2-1),to],[rb*.90,rb*.83,plates[i+1][2]*.78],joints[i],joints[i+1])
 ax,ay,az=ankle;fx,fy,fz=foot
 patch('Sabatons',[(ax,ay,11,az,9),(ax,ay+10,15,az-3,12),((ax+fx)*.5,(ay+fy)*.5,16,az-10,16),(fx+7,fy-4,11,fz,11),(fx,fy,4,fz-3,4)],'foot.'+side)
strap([(155,660,2),(203,668,3),(249,672,3),(296,674,3),(342,671,2),(395,662,0)],[9,10,11,11,10,10],'shin.R','shin.L')
# Triangulated embossed kite shield with dark leather straps on its reverse.
def polygon(points,joint,m):
 from mathutils.geometry import tessellate_polygon
 v=[Vector((x,y,0)) for x,y,d in points];ids=[vertex(*p,joint) for p in points]
 for tri in tessellate_polygon([v]):face([ids[i] for i in tri],m)
shield=[(448,374,-14),(456,384,-12),(458,414,-13),(453,462,-13),(444,501,-12),(433,536,-10),(418,575,-8),(405,552,-10),(398,521,-12),(399,473,-13),(403,431,-12),(407,402,-14),(430,383,-14)]
centerpt=(429,451,-28)
for i,(a,b) in enumerate(zip(shield,shield[1:]+shield[:1])):
 ids=[vertex(*pt,'hand.L') for pt in (a,b,centerpt)];face(ids,paint)
 pipe([a,b],[1.25,1.25],'hand.L',edge,6)
back=[(x,y,d+4) for x,y,d in shield];polygon(back,'hand.L',interior)
for a in (420,479):pipe([(407,a,-7),(419,a+2,4),(437,a,-8)],[2.5,3,2.5],'hand.L',leather)
# Two back-mounted lances carry a tattered standard with visible holes between the fly strips.
for end,top in [((306,546,18),(338,39,21)),((320,561,24),(402,39,27))]:
 pipe([end,top],[1.8,2.6],'banner',wood)
 x,y,z=top
 for dy in [4,14,26]:pipe([(x,y+dy,z),(x-.2,y+dy+2,z)],[3.8,3.5],'banner',brass)
 pipe([(x,y+2,z),(x+2,y-4,z),(x+4,y-23,z)],[4.3,3.2,.18],'banner',edge,6)
# The near hem hangs on the diagonal, the long far banner splits into individual tongues.
for outline in [
 [(338,49),(347,65),(362,78),(372,78),(389,61),(399,47),(390,94),(374,128),(367,136),(370,119),(356,145),(333,164),(340,147),(326,158),(337,122),(342,89)],
 [(398,58),(403,88),(416,127),(432,144),(448,155),(424,145),(438,162),(446,177),(428,164),(444,194),(424,181),(441,209),(422,192),(435,227),(416,201),(428,248),(410,214),(418,257),(402,221),(406,241),(395,221),(386,184),(386,131)],
 [(416,168),(429,191),(443,227),(430,207),(444,245),(448,274),(437,238),(431,228),(438,270),(450,309),(436,278),(425,248),(420,220)]]:
 polygon([(x,y,26+5*math.sin(y/18+x/11)) for x,y in outline],'banner.cloth',paint)
# A pointed steel pike runs in front of the gauntlet; neck bands and heel ferrule match the long ash haft.
handle=(209,279,-24);point=(65,84,-34);heel=(487,679,-3)
pipe([heel,handle,(103,136,-32)],[2.1,3.1,2.6],'hand.R',wood,12)
for t in [.85,.90,.94,.985]:
 p=Vector(handle).lerp(Vector((102,135,-32)),t);q=p+Vector((1.6,2.2,0));pipe([p,q],[3.9,3.6],'hand.R',brass,10)
pipe([(107,140,-32),(100,131,-32),(94,124,-32),(83,110,-33),point],[3.6,3.4,6,3.3,.12],'hand.R',edge,5)
pipe([(458,637,-5),(461,643,-4),(465,649,-4)],[3.2,4,2.6],'hand.R',brass)
# Continuous hammered plate detail survives at side/rear angles where the reference supplies no painted face.
for y,r in [(113,18),(144,19),(205,38),(239,38),(276,29),(311,24),(337,22)]:
 joint='head' if y<160 else 'spine'
 for xsign in (-1,1):
  x=291+xsign*r*.63;depth=-.74*r*.70
  pipe([(x,y,depth),(x,y,depth-1.6)],[1.2,1.0],joint,brass,6)
# Front and reverse are identifiable armor plates. The raised spine, overlapping
# lames and pin rows break up the silhouette of the dark backplate.
backrings=[(183,22,14),(201,35,21),(222,43,25),(244,39,24),(269,32,21),(296,25,18),(322,22,15),(340,22,15)]
for frac in (-.72,-.38,0,.38,.72):
 path=[(291+frac*r,y,depth*math.sqrt(1-frac*frac)+1) for y,r,depth in backrings]
 pipe(path,[1.2 if frac else 1.9]*len(path),'spine',iron,7)
for y,r,dz in [(217,41,24),(274,30,20),(322,22,15),(338,22,15)]:
 path=[(291+q*r,y+3*(1-q*q),dz*math.sqrt(1-q*q)+1.3) for q in (-.90,-.62,-.33,0,.33,.62,.90)]
 pipe(path,[1.6]*len(path),'spine',edge,8)
 for x,py,z in path[1::2]:
  pipe([(x,py,z),(x,py,z+1.1)],[1.7,1.25],'spine',brass,7)
# Hinge bands around the back and sides of the helmet.
for y,rx,rz in [(108,17,15),(137,21,17),(155,18,14)]:
 line=[(291+rx*math.cos(a),y+abs(math.cos(a)),rz*math.sin(a)) for a in np.linspace(-.19,math.pi+.19,18)]
 pipe(line,[1.45]*len(line),'head',edge,8)
# The standard's crossbar and lashings connect both poles to the back of the cuirass.
pipe([(287,210,19),(308,208,22),(330,206,22),(354,204,23),(378,201,25)],[3.0,3.0,2.7,2.6,2.4],'spine',leather)
pipe([(299,260,19),(321,240,21),(332,209,22)],[2.4,2.8,2.5],'spine',leather)
for x,y,z in [(328,206,21),(377,202,26)]:
 for dy in (-4,0,4):
  pipe([(x-3,y+dy,z-3),(x+3,y+dy-1,z+2),(x+2,y+dy+1,z+4)],[1.25]*3,'banner',brass)
# Rear grip connects the hanging shield to its gauntlet.
pipe([(406,342,-8),(409,361,-5),(410,385,-4),(416,401,-3),(420,418,-5)],[3.7,3.2,2.9,3,3],'hand.L',leather)
for t in (0,1,2):
 y=392+t*31;plate_between((289+t*1.8,y,4),(296+t*2.2,y+35,5),8-t*.8,6-t*.7,'pelvis')
mesh=bpy.data.meshes.new('Articulated black harness');mesh.from_pydata(verts,[],faces);mesh.update()
for m in materials:mesh.materials.append(m)
obj=bpy.data.objects.new('Harness, campaign pike and standard',mesh);bpy.context.collection.objects.link(obj)
texlayer=mesh.uv_layers.new(name='Reference projection')
for j,poly in enumerate(mesh.polygons):
 poly.material_index=slot[j];poly.use_smooth=smooth[j]
 for loop in poly.loop_indices:texlayer.data[loop].uv=uvs[mesh.loops[loop].vertex_index]
groups={bone.name:obj.vertex_groups.new(name=bone.name) for bone in rig.data.bones}
for i,weights in enumerate(skin):
 for name,g in weights.items():
  if g>0:groups[name].add([i],g,'REPLACE')
obj.parent=rig;obj.modifiers.new('Harness mobility','ARMATURE').object=rig
dest=out/'orderless-pikeman-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(dest));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups.get('pelvis')]
def evaluated():
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 return np.vstack([np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices]) for ob in [m.evaluated_get(dg) for m in meshes]])
labels=[]
for m in meshes:
 for v in m.data.vertices:
  g=max(v.groups,key=lambda g:g.weight);labels.append(m.vertex_groups[g.group].name if g.weight>.99 else '')
labels=np.array(labels);rest=evaluated();height=rest[:,2].max()-rest[:,2].min();report={}
for name,target,stationary in [('upper_arm.R','hand.R','foot.R'),('forearm.R','hand.R','foot.L'),('hand.R','hand.R','hand.L'),('upper_arm.L','hand.L','hand.R'),('hand.L','hand.L','foot.R'),('thigh.R','foot.R','foot.L'),('shin.R','foot.R','hand.R'),('thigh.L','foot.L','foot.R'),('shin.L','foot.L','hand.R'),('banner','banner.cloth','head'),('head','head','hand.R')]:
 joint=rig.pose.bones[name];joint.rotation_mode='XYZ';joint.rotation_euler.x=.39;v=evaluated();move=np.linalg.norm(v-rest,axis=1)/height
 travel=float(np.quantile(move[labels==target],.90));stable=float(np.max(move[labels==stationary]));a=rest[labels==target];b=v[labels==target];a=a-a.mean(0);b=b-b.mean(0);u,_,q=np.linalg.svd(a.T@b);error=float(np.max(np.linalg.norm(a@u@q-b,axis=1))/height)
 assert travel>.005 and stable<.0002 and error<.0003,(name,travel,stable,error)
 report[name]={'travel':travel,'stationaryMax':stable,'rigidError':error};joint.rotation_euler.x=0
(out/'harness-pose-review.json').write_text(json.dumps(report,indent=2));print('11 independent pike, shield, head, standard and leg checks passed',flush=True)
