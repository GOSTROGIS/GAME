# The bird's flight feathers, head, breast and feet are composed of individual teeth.
bone('pelvis',(160,279,0),(151,246,0))
bone('breast',(148,269,-1),(141,151,-3),'pelvis')
bone('neck',(143,154,1),(142,101,3),'breast')
bone('head',(140,106,0),(122,61,-5),'neck')
bone('beak',(106,79,-12),(58,121,-11),'head')
bone('bite.upper',(127,210,-29),(129,226,-32),'breast')
bone('bite.lower',(127,239,-26),(127,227,-33),'breast')
bone('tail',(177,257,27),(246,345,39),'pelvis')
wings={'R':[(99,164,8),(67,198,15),(48,239,18),(41,311,20)],
       'L':[(193,158,-8),(224,189,-12),(247,237,-3),(289,328,9)]}
legs={'R':[(137,281,10),(134,324,14),(105,365,5),(94,407,-13)],
      'L':[(178,280,-1),(202,335,-4),(210,383,-9),(214,422,-23)]}
for kind,chains in [('wing',wings),('leg',legs)]:
    for side,path in chains.items():
        for j,(a,c) in enumerate(zip(path,path[1:])):
            bone(f'{kind}.{side}.{j}',a,c,('breast' if kind=='wing' else 'pelvis') if j==0 else f'{kind}.{side}.{j-1}')
b.addbones(bones)
rng=np.random.default_rng(145)
# Profiled understructure provides a dark field behind the gaps between roots.
sections=[(85,137,21,17),(105,141,23,19),(131,139,28,22),(157,138,39,27),(183,139,44,32),(212,142,49,34),(239,146,49,34),(263,155,44,32),(283,161,31,26),(296,167,20,17)]
for j,(y,x,r,d) in enumerate(sections):
    key='neck' if y<141 else 'breast' if y<263 else 'pelvis'
    nxt=sections[min(len(sections)-1,j+1)]
    if j<len(sections)-1:
        tooth('Packed dark tooth roots',(x,y,0),(nxt[1],nxt[0]+3,1),r*.86,d*.80,'knuckle',jointmat,key)
for y in np.arange(93,294,12):
    yy=[v[0] for v in sections]
    cx,rad,dep=[np.interp(y,yy,[v[ix] for v in sections]) for ix in [1,2,3]]
    count=round(2*math.pi*rad/12.7)
    for k in range(count):
        a=k*math.tau/count+.15*math.sin(y*.18)
        # The part of the breast reserved for the interlocking borrowed bite is open.
        if 203<y<243 and np.cos(a)>.37:continue
        x=cx+rad*math.sin(a);z=-dep*math.cos(a)
        key='neck' if y<141 else 'breast' if y<263 else 'pelvis'
        s=rng.uniform(.89,1.09);p=np.array([x,y-3,z]);length=rng.uniform(19,26)
        c=p+[2+math.sin(a)*2,length,-math.cos(a)*2.7];w0=rng.uniform(4.5,6.5)*s
        tooth('Interlocking mantle tooth',p,c,w0,w0*.82,'fang' if y>242 or y<151 else 'incisor',paint if k%4 else enamel,key,-.65)
# Both dental rows can advance into the space of a stolen bite pattern.
for k in range(11):
    t=k/10;x=92+80*t;arc=4*math.sin(t*math.pi);z=-22-13*math.sin(t*math.pi)
    tooth('Upper incisor of borrowed bite',(x,206+arc,z+1),(x+1,223.7+arc,z-1.5),4.45,4.2,'incisor',paint,'bite.upper')
    tooth('Lower incisor of borrowed bite',(x+2,240+arc,z+.9),(x+1.6,226.8+arc,z-2),4.35,4,'incisor',paint,'bite.lower')
# Build broad cranial molars around the skull without masking the curved beak.
tooth('Occipital tooth roots',(132,46,0),(140,111,3),30,21,'molar',jointmat,'head')
for j,(y,cx,rad,depth) in enumerate([(46,139,15,14),(52,136,28,18),(62,132,35,22),(74,130,37,24),(87,132,35,22),(99,137,27,20)]):
    n=max(11,round(2*math.pi*rad/11))
    for i in range(n):
        a=(i+j*.38)*math.tau/n;x=cx+rad*math.sin(a);z=-depth*math.cos(a)
        if (x-144)**2+(y-73)**2<8**2 and z<-10:continue
        p=np.array([x,y-3,z]);c=p+[-1+np.sin(a)*1.1,10+rng.uniform(-1,2),-1.7*math.cos(a)]
        tooth('Skull cap crown',p,c,4.3+rng.uniform(0,1.9),4.4,'molar' if j<3 else 'incisor',paint,'head')
# A radial occlusal surface occupies the socket where an ordinary bird has an eye.
for j in range(7):
    a=j*math.tau/7;px=144+6*math.cos(a);py=72+6*math.sin(a)
    tooth('Eye rosette cusp',(px,py,-23),(px+.7,py+3.5,-29),3.8,4.2,'molar',enamel,'head')
tooth('Central eye cusp',(144,71,-22),(144.3,73,-31),4.5,4.1,'molar',paint,'head')
beak=[(120,65,-4),(98,69,-6),(80,79,-7),(68,91,-8),(61,105,-10),(57,125,-12)]
for j,(a,c) in enumerate(zip(beak,beak[1:])):
    r=10.2-j*1.83
    for k in [-1,0,1]:
        p=np.array(a)+[0,k*3.9,k*1.4];q=np.array(c)+[-.9,k*2.5,-.8]
        tooth('Curved beak built from incisors',p,q,r*.73,r*.64,'fang' if j>=3 else 'incisor',paint,'beak')
# Coverts fold over long conical flight quills. Each feather is an individual tapered tooth.
flight={
 'R':{
  'joint':[(101,172,7),(76,178,11),(62,206,11)],
  'primary':[((47,197),(27,248),4.0),((54,199),(34,281),5.2),((63,205),(48,308),5.6),((69,209),(64,346),6.8),((77,210),(78,333),6),((82,210),(88,309),5.1),((90,205),(94,286),4.8)],
  'secondary':[((64,176),(34,228),4.8),((69,174),(40,251),5.4),((76,174),(49,263),5.5),((83,174),(60,276),6.0),((89,179),(73,270),5.8),((93,178),(86,250),4.7)],
  'cover':[((69,160),(46,183),5.0),((73,161),(46,199),5.2),((76,160),(51,202),5.3),((80,165),(59,209),5.5),((86,163),(70,207),5.1),((87,170),(80,209),5.3)]
 },
 'L':{
  'joint':[(175,161,-5),(197,149,-10),(218,162,-13)],
  'primary':[((204,183),(233,267),6.2),((209,178),(254,302),7.7),((215,180),(259,312),7.8),((219,175),(280,325),8.0),((225,177),(302,358),9.0),((229,177),(302,326),7.8),((231,176),(294,287),6.9)],
  'secondary':[((198,161),(214,218),6.5),((204,162),(224,242),7.8),((209,162),(236,249),7.2),((217,163),(249,246),7.8),((222,166),(266,246),7.0),((225,167),(277,243),6.7)],
  'cover':[((192,145),(199,177),5.8),((197,143),(207,184),6.7),((202,143),(217,191),6.9),((208,147),(226,195),6.8),((213,149),(241,202),6.6),((219,152),(252,202),5.5)]
 }}
for side,desc in flight.items():
 path=desc['joint'];near=side=='L';s=1 if near else -1
 rod('Shoulder and leading edge',path,[8.8,11.6,6.0],paint,f'wing.{side}.0',16)
 for layer,group,joint,depth in [('primary',2,2,2.8),('secondary',1,1,3.7),('cover',0,0,4.8)]:
  row=desc[layer];n=f'wing.{side}.{joint}'
  for j,(a,q,width) in enumerate(row):
   z=(-7 if near else 12)+group*5+(j%3)*.91
   a=np.array([*a,z]);q=np.array([*q,z+6+group*1.7])
   tooth('Overlapping enamel '+layer,a,q,width,depth,'fang',paint,n,-1.3)
   # Rounded crown at each shoulder; the long central enamel ridge narrows to the point.
   if layer=='cover':
    c=a+.41*(q-a)
    tooth('Polished wing covert crown',a-[0,2,1],c+[0,1,-1],width*.90,depth*.79,'molar',paint,n)
   else:
    pp=[a*.83+q*.17+[0,0,-depth*.82],a*.60+q*.40+[0,0,-depth*.80],a*.25+q*.75+[0,0,-depth*.43],a*.07+q*.93]
    rod('Natural ridge of a quill',pp,[.81,.64,.44,.12],enamel,n,6)
 # A second layer on the back of the wing gives the upper limb volume in combat and reverse views.
 n=f'wing.{side}.1'
 for j,(aa,qq,width) in enumerate(desc['secondary']):
  a=np.array([*aa,12 if near else 29]);q=np.array([*qq,16 if near else 33]);a[:2]+=[-s*3,1];q[:2]+=[-s*5,0]
  tooth('Dorsal wing facing',a,q,width*.97,3.6,'fang',enamel,n,1.1)
for y,cx,r,d in [(93,135,24,18),(102,137,24,19),(111,140,24,19),(121,140,26,21),(132,139,29,22),(143,138,29,23)]:
 key='head' if y<103 else 'neck'
 for j in range(12):
  a=j*math.tau/12+.025*y;pt=np.array([cx+r*np.sin(a),y,-d*np.cos(a)])
  tooth('Overlapping hackle tooth',pt,pt+[2.6*np.sin(a),18.6,-2.1*np.cos(a)],4.8,4.3,'fang',paint,key,-.6)
# Close the undersurface of the beak and cheek at the lifted lower jaw.
for k in range(4):
 z=-9+4*k
 pts=[(124,70,z),(102,76,z),(80,88,z),(64,105,z),(57,124,z)]
 for j,(a,q) in enumerate(zip(pts,pts[1:])):
  tooth('Curving inner beak lamella',a,q,[7.4,6.2,4.8,2.6][j],[2.8,2.6,2,1][j],'fang',paint,'beak')
# Roots of broad overlapping plumes share the shoulder; the flexible distal shafts follow the wrist.
for ob in list(bpy.context.scene.objects):
    if ob.type!='MESH' or not ob.name.startswith(('Overlapping enamel','Natural ridge of','Dorsal wing facing')):continue
    old=next(iter(ob.vertex_groups));side=old.name.split('.')[1]
    coords=b.xy(b.coords(ob));ob.vertex_groups.remove(old)
    groups=[ob.vertex_groups.new(name=f'wing.{side}.{j}') for j in range(3)]
    for v,(x,y) in zip(ob.data.vertices,coords):
        mid=196 if side=='R' else 189;far=239 if side=='R' else 237
        between=float(np.interp(y,[mid-13,mid+11,far-13,far+11],[0,1,1,2]));lo=int(between);f0=between-lo
        groups[lo].add([v.index],1-f0,'REPLACE')
        if f0>.00001:groups[lo+1].add([v.index],f0,'REPLACE')
for side,path in legs.items():
    for j,(a,c) in enumerate(zip(path,path[1:])):
        a=np.array(a);c=np.array(c);v=c-a;bn=f'leg.{side}.{j}'
        for k in range(3):
            center=a+(k/3)*v;end=a+((k+1)/3)*v
            for offset in [-3.8,0,3.8]:
                tooth('Interlocking ankle tooth',center+[offset,0,0],end+[offset*1.4,.8,-.8],4.8,4.0,'knuckle',paint,bn)
    end=np.array(path[-1]);key=f'leg.{side}.2'
    for row in (0,1):
        for j in range(4 if row==0 else 3):
            x=(j-(1.5 if row==0 else 1))*8.7
            a=end+[x,-14+row*1.1+abs(x)*.13,-6+row*9]
            c=end+[x*1.10,12-row*2.6-abs(x)*.12,-13+row*12+abs(x)*.18]
            tooth('Load-bearing molar crown',a,c,7.2 if row==0 else 6.6,7.5,'molar',paint,key,-1.2)
            rod('Occlusal molar fissure',[c+[-2.5,-.8,-1.2],c+[0,-.1,-2.0],c+[2,0,-1.5]],[.35,.49,.24],root,key,6)
    for m in range(3):
        x=end[0]+(m-1)*4.8;z=end[2]+2*m
        tooth('Lower fetlock crown',(x,end[1]-33,z),(x+1.5,end[1]-16,z-1.7),5.6,4.4,'incisor',paint,key)
for i in range(9):
    x=159+i*3;z=19+i*2.5;p=(x,246+i*1.5,z);q=(205+i*8,328+i*3.1,z+13)
    tooth('Tail tooth',p,q,5.4,4,'fang',paint,'tail',1.7)
tests=[(n,n,'pelvis' if n!='pelvis' else 'leg.L.2',0) for n in ['breast','neck','head','beak','bite.upper','bite.lower','tail',*[f'{kind}.{s}.{j}' for kind in ['wing','leg'] for s in ['R','L'] for j in range(3)]]]
def verify():
    return {'clearSpaceBetweenMolarFeet':clear([(x,y) for x in range(118,187,7) for y in range(381,410,5)],56),'independentBreastRows':2}


