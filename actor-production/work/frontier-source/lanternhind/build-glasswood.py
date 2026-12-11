from pathlib import Path
import sys
w=Path(__file__).resolve().parent
code=(w/'charnel-base.py').read_text(encoding='utf-8-sig').replace("'cast/'+actor","'bestiary/'+actor")
exec(compile(code,'charnel-base','exec'))
moth=actor=='razorwing_moth';W,H=(399,600) if moth else (660,440)
def pt(x,y,d=0):return Vector(((float(x)-W*.5)/220,float(d)/220,(H*.96-float(y))/220))
def uv(o):
 l=o.data.uv_layers.new(name='Paint')
 for lp in o.data.loops:
  v=o.data.vertices[lp.vertex_index].co;l.data[lp.index].uv=((W*.5+v.x*220)/W,1-(H*.96-v.z*220)/H)
def getform(n,gps,index=None,scale=.25):
 d=np.load(out/(n+'.npz'));v=d['v'];o=obj(n,np.column_stack(((v[:,0]-W*.5)/220,v[:,2]/220,(H*.96-v[:,1])/220)).tolist(),d['t'].tolist(),index or paint);bm=bmesh.new();bm.from_mesh(o.data)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(o.data);bm.free();bpy.context.view_layer.objects.active=o;dec=o.modifiers.new('Preserve edge detail','DECIMATE');dec.ratio=scale;bpy.ops.object.modifier_apply(modifier=dec.name);uv(o)
 xy=np.array([(W*.5+v.co.x*220,H*.96-v.co.z*220) for v in o.data.vertices]);skin(o,nearest(xy,gps,5) if len(gps)>1 else [[(gps[0],1)]]*len(xy));return o
obsidian=mat('Chipped obsidian',(.030,.030,.037),.53,.39);bronze=mat('Ironwood fibers',(.082,.056,.036),.37,.52);violet=mat('Bruised violet glass',(.078,.052,.083),.43,.36);sap=mat('Cooling amber sap',(.242,.129,.045),.48,.36)
def bset(prefix,coords,parent,names):
 for i,n in enumerate(names):bone(prefix+'.'+n,coords[i],coords[i+1],prefix+'.'+names[i-1] if i else parent)
def paintsegment(n,a,b,r1,r2,bind,sharp=0):
 mid=np.array(a)*.45+np.array(b)*.55+np.array([0,-.3*sharp,.4*sharp]);rod(n,[a,mid,b],[r1,r1*.40+r2*.60,r2],paint,bind,12,.85,True)
exec(compile((w/('razorwing-model.py' if moth else 'glasswood-hart-model.py')).read_text(encoding='utf-8-sig'),'glasswood','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")]);clearance=checks();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'clearance':clearance},indent=2));print(len(report),'independent controls verified',clearance)
