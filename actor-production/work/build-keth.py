from pathlib import Path
import sys
w=Path(__file__).resolve().parent;exec(compile((w/'charnel-base.py').read_text(encoding='utf-8-sig'),'charnel-base','exec'))
def depth(x,y):return 8+14*np.sin((x-63)/76)+.15*(y-147)+9*np.sin((x-43)/48+(y-97)/55)
def pt(x,y,d=0):return Vector(((float(x)-275)/220,float(d)/220,(340-float(y))/220))
def uv(o):
 lay=o.data.uv_layers.new(name='Paint')
 for l in o.data.loops:
  c=o.data.vertices[l.vertex_index].co;lay.data[l.index].uv=((275+220*c.x)/550,1-(340-c.z*220)/367)
def atxy(x,y,d=0):return (x,y,depth(x,y)+d)
def B(n,a,b,parent=None):bone(n,atxy(*a),atxy(*b),parent)
B('keel',(247,195),(280,93));B('ridge',(275,94),(183,55),'keel');B('beak',(106,171),(40,267),'ridge');B('far.arch',(292,81),(390,161),'keel')
rails={'crawl.1':[(150,111),(89,181),(51,244),(26,290)],'crawl.2':[(164,172),(107,217),(98,254),(131,261)],'crawl.3':[(300,222),(296,250),(278,276),(272,308)],'crawl.4':[(398,170),(439,210),(447,262),(479,303)],'tail':[(355,245),(367,289),(404,309),(434,329)]}
for n,p in rails.items():
 for i,q in enumerate(['root','joint','foot']):B(n+'.'+q,p[i],p[i+1],'keel' if i==0 else n+'.'+['root','joint'][i-1])
leaves=[([(155,62),(185,49)],(202,90),'ridge'), ([(335,88),(362,111)],(340,143),'far.arch'), ([(123,221),(150,189)],(180,222),'keel'), ([(362,201),(404,216)],(382,249),'tail.root')]
for i,(hinge,c,parent) in enumerate(leaves,1):
 B('flap.'+str(i),(*hinge[0],-7),(*hinge[1],-7),parent);B('relief.'+str(i),(*c,-15),(c[0]+14,c[1]+8,-16),'flap.'+str(i))
setup();pale=mat('Folded nacre scar tissue',(.229,.168,.136),.16,.61);quill=mat('Black structural quill',(.019,.023,.025),.62,.35);back=mat('Underside of calcified tissue',(.081,.073,.067),.28,.68)
def loadform(n):
 d=np.load(out/(n+'.npz'));v=d['v'];o=obj(n,np.column_stack(((v[:,0]-275)/220,v[:,2]/220,(340-v[:,1])/220)).tolist(),d['t'].tolist(),paint);bm=bmesh.new();bm.from_mesh(o.data)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(o.data);bm.free();bpy.context.view_layer.objects.active=o;dec=o.modifiers.new('Preserve calcified contours','DECIMATE');dec.ratio=.25 if n=='lattice' else .43;bpy.ops.object.modifier_apply(modifier=dec.name);uv(o);return o
o=loadform('lattice');xy=np.array([(275+220*v.co.x,340-220*v.co.z) for v in o.data.vertices]);bones=[n for n in spec if not n.startswith(('flap','relief'))];skin(o,nearest(xy,bones,5))
for i,(hinge,c,parent) in enumerate(leaves,1):
 o=loadform('flap'+str(i));xy=np.array([(275+220*v.co.x,340-220*v.co.z) for v in o.data.vertices]);o.data.materials.append(back)
 for f in o.data.polygons:
  if f.normal.y>.47:f.material_index=1
 h=np.array(hinge[0]);a=np.array(hinge[1])-h;dist=np.abs((xy[:,0]-h[0])*a[1]-(xy[:,1]-h[1])*a[0])/np.linalg.norm(a);mid=(xy-np.array(c))/np.array((27,17));wt=np.clip(np.exp(-np.sum(mid**2,axis=1))**.5*1.16,0,1)*np.clip(dist/7,0,1)
 skin(o,[[('flap.'+str(i),1-f),('relief.'+str(i),f)] for f in wt])
 hp=[atxy(*p,-6.5) for p in hinge];rod('Reversible tissue hinge '+str(i),hp,[2.2,2.15],pale,'flap.'+str(i),12)
 for t in [.15,.49,.84]:
  x,y=np.array(hinge[0])*(1-t)+np.array(hinge[1])*t;joint('Attachment nodule',atxy(x,y,-7),2.8,'flap.'+str(i))
 tests.extend([('flap.'+str(i),'relief.'+str(i),'beak'),('relief.'+str(i),'relief.'+str(i),'beak')])
# Open truss reaches behind the illustrated front. Separate arched supports give the crawler volume in side and combat views.
for n,p in rails.items():
 pts=[atxy(x,y,26+9*math.sin(math.pi*i/(len(p)-1))) for i,(x,y) in enumerate(p)]
 for i in range(3):
  b=n+'.'+['root','joint','foot'][i];a=np.array(pts[i]);c=np.array(pts[i+1]);path=[a,a*.6+c*.4+[0,-3,4],c];rod('Rear crawling arch',path,[3.75-i*.4,3.-i*.45,2.7-i*.55],back,b,10)
  joint('Crawl joint',a,3.85-i*.48,b)
  if i==1:rod('Open scaffold bridge',[a,atxy(*p[i],2)], [2.1,1.75],back,b,8)
 tests.append((n+'.joint',n+'.foot','ridge'))
spines=[((90,137),(73,118)),((113,81),(121,14)),((145,55),(172,19)),((169,47),(225,8)),((206,57),(277,27)),((249,77),(283,39)),((283,67),(297,53)),((309,73),(373,43)),((339,83),(399,72)),((376,115),(407,104)),((414,154),(454,147)),((435,183),(499,207)),((453,239),(529,282)),((464,285),(528,320)),((438,312),(502,350)),((393,302),(443,350)),((364,282),(404,333)),((275,294),(270,318)),((141,254),(160,297)),((117,211),(96,245)),((77,175),(45,151)),((58,204),(28,174)),((46,237),(25,208))]
for i,(a,b) in enumerate(spines):
 g=nearest(np.array([a]),bones,4)[0];bind=max(g,key=lambda q:q[1])[0];p=atxy(*a,1);q=atxy(*b,(-1)**i*(9+i%5*3));mid=np.array(p)*.48+np.array(q)*.52+[0,-3,1]
 rod('Structural tapering quill',[p,mid,q],[2.4,1.15,.09],quill,bind,8)
for n,p in [('beak',[(105,173),(77,206),(49,249),(26,287)]),('far.arch',[(291,73),(327,86),(355,109),(388,147)])]:
 path=[atxy(x,y,-2.5) for x,y in p];rod('Leading archive rib',path,[2.8,3.3,2.45,.38],paint,n,9,1,True)
for n in ['beak','far.arch']:tests.append((n,n,'tail.foot'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
holes=[first(x,y) for x,y in [(142,120),(191,152),(293,103),(245,199),(271,249),(415,202),(184,164),(325,204)]];assert holes.count(None)>=4,holes
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'openScaffoldRays':holes.count(None),'separateHingedMargins':4,'separateReliefs':4},indent=2));print(len(report),'independent poses and',holes.count(None),'open scaffold samples passed')

