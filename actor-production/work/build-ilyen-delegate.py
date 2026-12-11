from pathlib import Path
import hashlib
w=Path(__file__).resolve().parent;exec((w/'charnel-base.py').read_text(encoding='utf-8-sig'));W,H=320,480
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');exec(s[s.index('def pt('):s.index('def getform(')])
exec((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'))
# A three-quarter portrait fitted in its original pixel space; reference image in work/ilyen-face-study.jpg.
fit=np.load(w/'ilyen-likeness.npz');scale=79/340
def fp(x,y,z):return np.array((106+x*scale,y*(87/374),z*scale-8))
cloth=mat('Formal charcoal-wool coat',(.019,.017,.021),.035,.72);sheen=mat('Charcoal lapel facings',(.035,.032,.036),.06,.57);binding=mat('Dark tailored piping',(.045,.040,.043),.12,.53);lining=mat('Clean dark plum lining',(.026,.019,.023),.04,.76);trousers=mat('Black twill trousers',(.022,.020,.024),.02,.79);boots=mat('Waxed calfskin',(.036,.027,.027),.14,.48);sole=mat('Shoe sole',(.019,.016,.017),.04,.76);skin=mat('Warm deep brown skin',(.104,.052,.034),0,.74);lip=mat('Muted warm lips',(.108,.044,.039),.01,.68);brow=mat('Dark eyebrow hairs',(.018,.010,.009),0,.86);hair=mat('Close cropped dark curls',(.016,.012,.013),.02,.73);hair2=mat('Crown curl highlights',(.025,.019,.020),.03,.65);sclera=mat('Warm sclera',(.35,.272,.228),.02,.49);iris=mat('Dark umber iris',(.052,.022,.012),.02,.37);pupil=mat('Pupil',(.007,.005,.004),.02,.36);catch=mat('Single eye catchlight',(.58,.52,.43),.08,.32);crease=mat('Warm facial crease',(.045,.022,.018),.02,.77);ribmat=mat('Polished dark ribwood',(.083,.052,.039),.25,.56);score=mat('Worn wood grain in a hand mark',(.244,.167,.091),.19,.56)
for m in (skin,lip):m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.23
face=skin.copy();face.name='Matte portrait diffuse';t=face.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(w/'ilyen-skin-albedo.png'));t.image.pack();face.node_tree.links.new(t.outputs[0],face.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
boneset=[('pelvis',(151,202,2),(151,171,2),None),('spine',(151,187,2),(151,139,2),'pelvis'),('chest',(151,142,1),(152,85,1),'spine'),('neck',(150,86,0),(150,62,-2),'chest'),('head',(151,63,-3),(148,25,-2),'neck')]
arms=[[(108,97,2),(96,160,2),(88,230,-3),(92,253,-4)],[(186,98,6),(198,156,5),(217,228,0),(218,251,-1)]]
legs=[[(137,206,3),(121,317,4),(113,421,0),(112,454,-8)],[(164,206,8),(178,314,11),(176,413,6),(182,443,-1)]]
for n0,a,b_,par in boneset:bone(n0,a,b_,par)
Aa=[];Ll=[]
for i,p in enumerate(arms):Aa.append(makechain('arm.'+str(i),p,'chest'))
for i,p in enumerate(legs):Ll.append(makechain('leg.'+str(i),p,'pelvis'))
for key,x,z in [('left',132,-9),('right',172,-8),('back',150,15)]:bone('coat.'+key,(x,185,z),(x,362,z),'pelvis')
bone('rib.door',(153.6,110,-15),(153.6,126,-15),'chest');setup()
def shell(n,rows,bind,m,N=60):
 vv=[];ff=[]
 for yy,xc,zc,rx,rz in rows:
  for k in range(N):
   a=k*math.tau/N;vv.append((xc+rx*np.cos(a),yy,zc+rz*np.sin(a)))
 for j in range(len(rows)-1):
  for k in range(N):ff.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 ff.extend([tuple(reversed(range(N))),tuple(range((len(rows)-1)*N,len(rows)*N))]);section_geom(vv,ff,bind,m)
def ell(c,r,bind,m):
 y=np.array(c);rx,ry,rz=r;rows=[(c[1]-ry*np.cos(t),c[0],c[2],max(.035,rx*np.sin(t)),max(.035,rz*np.sin(t))) for t in np.linspace(.01,np.pi-.01,16)];shell('Ellipsoid',rows,bind,m,28)
def rope(points,r,target,m):fib('Detail',points,r if len(np.shape(r)) else [r]*len(points),target,m,8,4)
# Full facial surface with individually located nose bridge, broad alae, cheek planes, orbits, cupid’s bow and chin.
vs=[fp(x,y,z) for (x,y),z in zip(fit['xy'],fit['z'])];ob=obj('Ilyen fitted portrait',[pt(*v) for v in vs],fit['tri'].tolist(),face);skinbind=[ [('head',1)] for _ in vs]
# skin() from the base would conflict with the local material name; bind explicitly below.
def bindobj(o,grp):
 o.parent=rig;o.vertex_groups.new(name=grp).add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Mobility','ARMATURE').object=rig
bindobj(ob,'head');lay=ob.data.uv_layers.new(name='Portrait')
for l in ob.data.loops:
 x,y=fit['xy'][l.vertex_index];lay.data[l.index].uv=(x/340,1-y/374)
# Close the cranium from its calibrated outer contour, conserving jaw and high cheek silhouette around the side.
rim3=fit['rim'];p0=np.array([fp(*p) for p in rim3]);ctr=p0.mean(axis=0)
rings=[p0]
for h,shrink,shift in [(.14,1.045,(-.9,-.85,3.0)),(.37,1.03,(-3.8,-1.5,7)),(.64,.90,(-6.8,-2.0,12)),(.85,.62,(-8.7,-1.8,17)),(1,.14,(-9.1,-2.1,20))]:
 q=ctr+(p0-ctr)*[shrink,shrink,.66*(1-h)]+np.array(shift);rings.append(q)
N=len(p0);ff=[(j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k) for j in range(len(rings)-1) for k in range(N)];section_geom(np.vstack(rings),ff,'head',skin)
# Rounded ear in the near profile and a small far ear occupy separate depth stations.
for sx,sy,sz,f in [(122,192,13,1),(268,182,-1,.50)]:
 c=fp(sx,sy,sz);ell(c,(3.5*f,5.6*f,2*f),'head',skin);ell(c+[.25,-.1,-1.1*f],(1.8*f,3.1*f,1.2*f),'head',crease)
 pp=[fp(sx+dx*f,sy+dy*f,sz-6*f) for dx,dy in ((2,18),(-5,19),(-12,10),(-12,-5),(-7,-14),(4,-15),(10,-9),(8,-2),(2,-6),(-3,-2),(0,7),(4,11))];rope(pp,[.55*f]*len(pp),'head',skin)
def eyeform(corners,topR,botR,ir,near=True):
 a,b_=np.array(corners[0],float),np.array(corners[1],float);N=21;pts=[];upper=[];lower=[]
 for i in range(N):
  t=i/(N-1);sn=np.sin(t*np.pi);q=(1-t)*a+t*b_;upper.append(q+[0,-topR*sn,-1.8*sn]);lower.append(q+[0,botR*sn,-1.4*sn])
 for u,d in zip(upper,lower):
  pts.extend([fp(*u),fp(*(u*.5+d*.5+[0,0,-2.6])),fp(*d)])
 ff=[(j*3+k,(j+1)*3+k,(j+1)*3+k+1,j*3+k+1) for j in range(N-1) for k in (0,1)];section_geom(pts,ff,'head',sclera)
 rr=4.2 if near else 3.3;cen=fp(*ir);ell(cen,(rr*scale,rr*scale,.165),'head',iris);ell(cen+[0,0,-.091],(rr*scale*.50,rr*scale*.53,.11),'head',pupil);ell(cen+[.16,-.21,-.18],(.090,.10,.055),'head',catch)
 for la,rad,m in [(upper,.39,brow),(lower,.25,skin)]:
  ps=[fp(*v)+[0,0,-.09] for v in la[::2]];rope(ps,[rad*(.3+.7*np.sin(np.pi*j/(len(ps)-1))) for j in range(len(ps))],'head',m)
eyeform([(181,157,-26),(221,159,-30)],4.3,3.8,(202.6,157.1,-33.8));eyeform([(248,159,-27),(271,161.5,-21)],3.5,3,(261,159.9,-30.2),False)
for pts in [[(177,145,-25),(189,135,-31),(201,132,-35),(213,133,-34),(221,139,-30)],[(247,141,-30),(254,138,-30),(263,140,-25),(271,145,-19)]]:
 rope([fp(*p)+[0,0,-.35] for p in pts],[.18+.58*np.sin(np.pi*i/(len(pts)-1)) for i in range(len(pts))],'head',brow)
for p in [(230,196,-45),(258,196,-41)]:ell(fp(*p),(.75,.36,.20),'head',crease)
# Narrow modeled lips follow the face relief. A fine warm mouth line keeps the neutral expression.
for ps,rs in [([(219,231,-30),(227,226.4,-36),(234,225,-39),(239,226,-40),(246,223.8,-40),(253,225,-37),(261,230,-28)],[.20,.40,.60,.55,.53,.39,.15]), ([(220,232,-30),(229,235.5,-36),(240,237.2,-40),(248,236.7,-39),(255,234.9,-35),(260,231,-30)],[.12,.47,.59,.56,.34,.14])]:rope([fp(*p)+[0,0,-.16] for p in ps],rs,'head',lip)
rope([fp(*p)+[0,0,-.22] for p in [(219,231,-31),(228,231,-34),(238,230.3,-38),(247,230,-37),(255,230,-35),(261,230,-30)]],[.09,.12,.14,.14,.11,.07],'head',crease)
# Hairline slopes naturally above the near temple and down the nape. Short overlapping coils surround a closed, dark scalp.
rng=np.random.default_rng(114);cx,cy,cd=143,35,2;rx,ry,rz=22.3,27.8,21.7
def phiend(a):
 f=-np.sin(a);return 1.97-.80*max(f,0)+.48*max(-f,0)-.08*np.cos(a)
def hairp(a,ph,exp=0):
 return np.array((cx+(rx+exp)*np.sin(ph)*np.cos(a)+3.2*np.cos(ph),cy-(ry+exp)*np.cos(ph),cd+(rz+exp)*np.sin(ph)*np.sin(a)))
vv=[];ff=[];N=70;M=24
for j in range(M+1):
 for k in range(N):
  a=math.tau*k/N;vv.append(hairp(a,.003+(phiend(a)-.003)*j/M))
for j in range(M):
 for k in range(N):ff.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
section_geom(vv,ff,'head',hair)
for j in range(15):
 f=(j+.4)/15;count=max(8,round(59*np.sin(f*2.0)))
 for k in range(count):
  a=(k+.48*(j%2)+rng.uniform(-.12,.12))*math.tau/count;phi=phiend(a)*(f+rng.uniform(-.011,.011));c=hairp(a,phi,.1);U=hairp(a+.025,phi)-c;U/=max(np.linalg.norm(U),.001);V=hairp(a,phi+.025)-c;V-=np.dot(V,U)*U;V/=max(np.linalg.norm(V),.001);norm=np.cross(U,V);norm*=1 if np.dot(norm,c-[cx,cy,cd])>0 else -1;r=rng.uniform(.68,1.27);ps=[c+r*(np.cos(t)*U+np.sin(t)*V)+norm*(.28+.57*np.sin(np.pi*h/6)) for h,t in enumerate(np.linspace(.15,math.tau*1.10,7))];rope(ps,[.31,.46,.51,.54,.46,.37,.20],'head',hair2 if rng.random()<.21 else hair)
shell('Graceful neck',[(57,148,-1,7.3,7.2),(64,149,0,8.8,7.5),(75,151,1,8.1,7.6),(87,152,2,12,9)],'neck',skin)
