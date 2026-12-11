from pathlib import Path
w=Path(__file__).resolve().parent;p=w/'build-bosun.py';s=p.read_text(encoding='utf-8-sig')
pos=s.index("dest=out/'quarantine-bosun")
extra="""# Stay lines join the lower cross brace to the ring. The ropes and knots orbit with the hoop.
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
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.join()
"""
p.write_text(s[:pos]+extra+s[pos:],encoding='utf-8')
