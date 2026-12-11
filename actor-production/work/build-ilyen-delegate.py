from pathlib import Path
import hashlib
w=Path(__file__).resolve().parent;exec((w/'charnel-base.py').read_text(encoding='utf-8-sig'));W,H=320,480
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');exec(s[s.index('def pt('):s.index('def getform(')])
exec((w/'grave-grove-kit.py').read_text(encoding='utf-8-sig'))
# A three-quarter portrait fitted in its original pixel space; reference image in work/ilyen-face-study.jpg.
fit=np.load(w/'ilyen-likeness.npz');scale=79/340
def fp(x,y,z):return np.array((106+x*scale,y*(87/374),z*scale-8))
original_bind=skin
cloth=mat('Formal charcoal-wool coat',(.019,.017,.021),.035,.72);sheen=mat('Charcoal lapel facings',(.035,.032,.036),.06,.57);binding=mat('Dark tailored piping',(.045,.040,.043),.12,.53);lining=mat('Clean dark plum lining',(.026,.019,.023),.04,.76);trousers=mat('Black twill trousers',(.022,.020,.024),.02,.79);boots=mat('Waxed calfskin',(.036,.027,.027),.14,.48);sole=mat('Shoe sole',(.019,.016,.017),.04,.76);skin=mat('Warm deep brown skin',(.047,.026,.018),0,.79);lip=mat('Muted warm lips',(.108,.044,.039),.01,.68);brow=mat('Dark eyebrow hairs',(.018,.010,.009),0,.86);hair=mat('Close cropped dark curls',(.010,.0075,.008),0,.85);hair2=mat('Crown curl highlights',(.016,.010,.009),0,.83);sclera=mat('Warm sclera',(.35,.272,.228),.02,.49);iris=mat('Dark umber iris',(.052,.022,.012),.02,.37);pupil=mat('Pupil',(.007,.005,.004),.02,.36);catch=mat('Single eye catchlight',(.58,.52,.43),.08,.32);crease=mat('Warm facial crease',(.045,.022,.018),.02,.77);ribmat=mat('Polished dark ribwood',(.083,.052,.039),.25,.56);score=mat('Worn wood grain in a hand mark',(.244,.167,.091),.19,.56)
wool=bpy.data.images.load(str(w/'ilyen-wool-albedo.png'));wool.pack()
for m in (cloth,sheen):
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Specular IOR Level'].default_value=.17;bs.inputs['Metallic'].default_value=.025;bs.inputs['Roughness'].default_value=.73 if m==cloth else .59
 tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=wool;m.node_tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
for m in (hair,hair2):m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.09
for m in (skin,lip):m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.23
face=skin.copy();face.name='Matte portrait diffuse';t=face.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(w/'ilyen-skin-albedo.png'));t.image.pack();face.node_tree.links.new(t.outputs[0],face.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
boneset=[('pelvis',(151,202,2),(151,171,2),None),('spine',(151,187,2),(151,139,2),'pelvis'),('chest',(151,142,1),(152,85,1),'spine'),('neck',(150,86,0),(150,62,-2),'chest'),('head',(151,63,-3),(148,25,-2),'neck')]
arms=[[(108,97,2),(96,160,2),(88,230,-3),(92,253,-4)],[(186,98,6),(198,156,5),(217,228,0),(218,251,-1)]]
legs=[[(137,206,3),(121,317,4),(113,421,0),(112,454,-8)],[(164,206,8),(169,314,11),(166,410,6),(174,440,-1)]]
for n0,a,b_,par in boneset:bone(n0,a,b_,par)
def makechain(n,ps,parent):
 names=[]
 for i,(a,b_) in enumerate(zip(ps,ps[1:])):
  key=n+'.'+str(i);bone(key,a,b_,names[-1] if names else parent);names.append(key)
 return names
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
vs=[fp(x,y,z) for (x,y),z in zip(fit['xy'],fit['z'])];ob=obj('Ilyen fitted portrait',[pt(*v) for v in vs],fit['tri'][:,::-1].tolist(),face);skinbind=[ [('head',1)] for _ in vs]
# skin() from the base would conflict with the local material name; bind explicitly below.
def bindobj(o,grp):
 o.parent=rig;o.vertex_groups.new(name=grp).add(list(range(len(o.data.vertices))),1,'REPLACE');o.modifiers.new('Mobility','ARMATURE').object=rig
bindobj(ob,'head');lay=ob.data.uv_layers.new(name='Paint')
for l in ob.data.loops:
 x,y=fit['xy'][l.vertex_index];lay.data[l.index].uv=(x/340,1-y/374)
# Close the cranium from its calibrated outer contour, conserving jaw and high cheek silhouette around the side.
rim3=fit['rim'];p0=np.array([fp(x,y,float(fit['depth_map'][int(y),int(x)])) for x,y,_ in rim3]);ctr=p0.mean(axis=0)
rings=[p0]
for h,shrink,shift in [(.14,1.045,(-.9,-.85,3.0)),(.37,1.03,(-3.8,-1.5,7)),(.64,.90,(-6.8,-2.0,12)),(.85,.62,(-8.7,-1.8,17)),(1,.14,(-9.1,-2.1,20))]:
 q=ctr+(p0-ctr)*[shrink,shrink,.66*(1-h)]+np.array(shift);rings.append(q)
N=len(p0);ff=[(j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k) for j in range(len(rings)-1) for k in range(N)];back=obj('Integrated skull',[pt(*v) for v in np.vstack(rings)],ff,face);bindobj(back,'head');lay2=back.data.uv_layers.new(name='Paint')
for l in back.data.loops:
 row,ii=divmod(l.vertex_index,N);x0,y0,z0=rim3[ii];t=min(1.,row*.40);x=(1-t)*x0+t*175;y=(1-t)*y0+t*209;lay2.data[l.index].uv=(x/340,1-y/374)
# Rounded ear in the near profile and a small far ear occupy separate depth stations.
for sx,sy,sz,f in [(122,192,13,1),(268,182,-1,.50)]:
 c=fp(sx,sy,sz);ell(c,(3.5*f,5.6*f,2*f),'head',skin);ell(c+[.0,-.10,-1.14*f],(1.42*f,2.18*f,.72*f),'head',crease)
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
# Eyes, lips and nostrils are part of the fitted face surface, with the exact portrait expression in the matte diffuse texture.
# Add two slim eyelid and mouth reliefs sampled at their actual surface depth; avoid floating eyeballs or lip outlines.
def surfacepoint(x,y,offset=-.30):
 return fp(x,y,float(fit['depth_map'][int(y),int(x)])+offset)
for ps,rad in [([(183,157),(192,153.1),(202,152),(213,154.5),(220,158)],.15),([(249,159),(254,156.1),(261,156),(267,158),(270,160)],.12)]:
 q=[surfacepoint(x,y,-.25) for x,y in ps];rope(q,[rad*.28,rad*.77,rad,rad*.7,rad*.20],'head',crease)
# Sclera, iris and lashes share a gently domed almond patch rather than protruding as separate spheres.
eyeShade=mat('Warm low-contrast sclera',(.172,.113,.090),0,.68);irLight=mat('Natural warm iris',(.082,.038,.023),0,.53)
for x0,x1,y0,y1,cx1,rr1 in [(182,219.7,157.5,159.7,202,5.35),(248,270.6,159.1,161.2,260.3,4.12)]:
 nu=30;nv=8;ps=[];fsby={};rows2=[]
 for v0 in np.linspace(0,1,nv+1):
  for t in np.linspace(0,1,nu+1):
   x=x0+(x1-x0)*t;yy=y0+(y1-y0)*t;h=np.sin(np.pi*t)**.72;yl=yy-3.85*h;yu=yy+3.35*h;sy=yl+(yu-yl)*v0;q=surfacepoint(x,sy,-.52-1.9*h*np.sin(np.pi*v0));ps.append(q);rows2.append((x,sy))
 for j in range(nv):
  for k in range(nu):
   n=j*(nu+1)+k;fac=(n,n+nu+1,n+nu+2,n+1);xy2=np.mean(np.array([rows2[ii] for ii in fac]),axis=0);cy1=y0+(y1-y0)*(cx1-x0)/(x1-x0);rad=np.linalg.norm((xy2-[cx1,cy1])*[1,1.07]);material=eyeShade if rad>rr1 else (pupil if rad<rr1*.51 else (iris if rad>rr1*.85 else irLight));fsby.setdefault(material,[]).append(fac)
 for material,ff in fsby.items():section_geom(ps,ff,'head',material)
 for j0,off0 in ((0,-.03),(nv,.01)):
  edge=[ps[j0*(nu+1)+i]+[0,0,-.065] for i in range(0,nu+1,3)];rope(edge,[.14*(.4+.6*np.sin(np.pi*i/(len(edge)-1))) for i in range(len(edge))],'head',brow if not j0 else skin)
 q=surfacepoint(cx1+1.3,y0+.35,-2.9);ell(q,(.105,.112,.067) ,'head',catch)
# Anatomical back skull below the crop of short hair fills between the near ear, the temple and occiput.
shell('Temple and occiput',[(11.5,145,6,4,5),(16,144,6,13,12),(23,143.8,7,18,15.8),(30,143.6,7,19,17.6),(37,143.9,7,19.2,17.2),(43,144.8,7.3,18.0,16.1),(48,145.5,7.6,16.4,14.7),(53.5,146.8,6.8,14.7,13.2),(58.5,148.3,5.7,12.0,10.6),(63,148.8,4.5,8.4,8.2)],'head',skin)
# Hairline slopes naturally above the near temple and down the nape. Short overlapping coils surround a closed, dark scalp.
rng=np.random.default_rng(114);cx,cy,cd=144,35,3;rx,ry,rz=21.6,27.3,19.7
def phiend(a):
 f=-np.sin(a);return 1.96-.73*max(f,0)+.49*max(-f,0)-.20*np.cos(a)+.045*np.sin(5*a+.6)
def hairp(a,ph,exp=0):
 rear=max(0.,np.sin(a));side=np.cos(a);sine=np.sin(ph);q=np.array((cx+(rx+exp)*sine*side+3.2*np.cos(ph),cy-(ry+exp)*np.cos(ph),cd+(rz+exp)*sine*np.sin(a)))
 # Follow the occiput and nape completely while keeping the front hairline close to the temples.
 q[0]+=rear*sine*2.6;q[2]+=rear*sine*(7.6+2.2*max(0.,-np.cos(ph)));q[1]+=rear*max(0.,-np.cos(ph))*2.5;return q
vv=[];ff=[];N=70;M=24
for j in range(M+1):
 for k in range(N):
  a=math.tau*k/N;vv.append(hairp(a,.003+(phiend(a)-.003)*j/M))
for j in range(M):
 for k in range(N):ff.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
section_geom(vv,ff,'head',hair)
# Asymmetrical close crop follows the lower skull. Scatter short textured locks with an exclusion radius rather than arranging coils in rows.
rng=np.random.default_rng(961);sites=[];candidates=[]
for iteration in range(10000):
 a=rng.uniform(-np.pi,np.pi);limit=phiend(a);ph=np.arccos(rng.uniform(np.cos(limit),.9999));p0=hairp(a,ph)
 if any(np.linalg.norm(p0-other)<1.37 for other in sites[-1100:]):continue
 sites.append(p0);candidates.append((a,ph))
 if len(candidates)>=800:break
for a,ph in candidates:
 q=hairp(a,ph,.02);u=hairp(a+.025,ph)-hairp(a,ph);u/=max(np.linalg.norm(u),.001);v=hairp(a,ph+.025)-hairp(a,ph);v-=np.dot(v,u)*u;v/=max(np.linalg.norm(v),.001);normal=np.cross(u,v);normal*=1 if np.dot(normal,q-[cx,cy,cd])>0 else -1
 turn=rng.uniform(0,math.tau);U=np.cos(turn)*u+np.sin(turn)*v;V=-np.sin(turn)*u+np.cos(turn)*v;rad=rng.uniform(.46,.91);tw=rng.uniform(-.48,.48);ps=[q+rad*(np.cos(t)*U+np.sin(t)*.68*V)+normal*(.10+.61*np.sin(np.pi*k/5)) for k,t in enumerate(np.linspace(tw,tw+math.tau*.72,6))];fib('Individual short curl',ps,[.35,.54,.64,.60,.47,.29],'head',hair2 if rng.random()<.26 else hair,5,1,.86,.12)
# Short interlocking temple coils descend across the near temple and blend into a natural sideburn.
for i in range(135):
 a=rng.uniform(-np.pi,np.pi);ph=phiend(a)+rng.uniform(-.06,.26);p=hairp(a,ph,-.42 if ph>phiend(a) else 0);U=np.array((-np.sin(a),0,np.cos(a)));q=p+[0,.25,0];ps=[q-U*.62+[0,-.33,0],q+[0,-.61,0],q+U*.60+[0,-.10,0],q+U*.38+[0,.64,0]]
 fib('Irregular hairline coil',ps,[.29,.42,.46,.19],'head',hair,5,1)
shell('Graceful neck',[(57,148,-1,7.3,7.2),(64,149,0,8.8,7.5),(75,151,1,8.1,7.6),(87,152,2,12,9)],'neck',skin)

# Coat panels are cut from fitted horizontal sections with a working doorway cut through the front, torso, lining and back.
levels=np.array([(83,151,2,10.5,8.7),(87,150,2,19,10),(91,149,2,38,14.7),(98,149,2,45,17),(109.5,149,2,40,18),(127,150,2,36,18),(139,151,2,32,16.6),(151,151,2,27.2,15.1),(166,151,2,24.2,14.2),(180,151,2,26,15.8),(196,151.5,2.2,31.2,18.3),(209,151.5,2,35,20)])
def profile(yy):return np.array([np.interp(yy,levels[:,0],levels[:,k]) for k in range(1,5)])
def coat_coord(yy,ang):
 xc,zc,rx,rz=profile(yy);return np.array((xc+rx*np.cos(ang),yy,zc+rz*np.sin(ang)))
Ldoor,Rdoor=153.6,166.3;ys=[83,85,87,89,91,94,98,102,105,109.5,113,117,121,124,127,131,135,139,145,151,159,166,173,180,188,193]
def knots(yy):
 xc,zc,rx,rz=profile(yy);pL=np.arccos((Ldoor-xc)/rx);pR=np.arccos((Rdoor-xc)/rx)
 if not np.isfinite(pL+pR):return np.linspace(0,math.tau,81)
 bounds=[0,pR,pL,math.pi,math.tau-pL,math.tau-pR,math.tau];counts=[13,8,19,19,8,13];return np.r_[np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in zip(bounds,bounds[1:],counts)]),math.tau]
rows=[]
for yy in ys:
 if yy<91:
  # Narrow collar inside custom shoulder line has no opening.
  aa=np.linspace(0,math.tau,81) if yy<87 else knots(91)
 else:aa=knots(yy)
 rows.append([coat_coord(yy,a) for a in aa])
for j,(aa,bb) in enumerate(zip(rows,rows[1:])):
 for k in range(80):
  if 109.5<=ys[j]<127 and (13<=k<21 or 59<=k<67):continue
  group='chest' if ys[j]<145 else ('spine' if ys[j]<177 else 'pelvis')
  section_geom([aa[k],aa[k+1],bb[k+1],bb[k]],[(0,3,2,1)],group,cloth)
def wallpoint(x,y,side=-1):
 xc,zc,rx,rz=profile(y);return np.array((x,y,zc+side*rz*np.sqrt(max(0,1-((x-xc)/rx)**2))))
lf,rf=153.6,166.3;up,low=109.5,127
for (x1,y1),(x2,y2) in [((lf,up),(rf,up)),((rf,up),(rf,low)),((lf,low),(rf,low)),((lf,up),(lf,low))]:
 pa,pb=wallpoint(x1,y1),wallpoint(x2,y2);backa,backb=wallpoint(x1,y1,1),wallpoint(x2,y2,1)
 section_geom([pa,pb,backb,backa],[(0,1,2,3)],'chest',ribmat)
 for sign in (-1,1):
  aa=wallpoint(x1,y1,sign);bb=wallpoint(x2,y2,sign);rope([aa,bb],[.40,.43],'chest',binding)
# Door is parked inside the near jamb in its resting pose. Real short engraved marks climb both inner jambs and cross the inner lintel.
hinge=wallpoint(lf,up);angle=np.radians(78);end=hinge+[(rf-lf)*np.cos(angle),0,(rf-lf)*np.sin(angle)]
v0=[hinge+[.12,.46,.45],end+[0,.46,.45],end+[0,low-up-.58,.45],hinge+[.12,low-up-.58,.45]];v1=[q+[.32,0,0] for q in v0];section_geom(v0+v1,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(1,5,6,2)],'rib.door',ribmat)
for i in range(21):
 yy=112.0+i*.60;dep=.8+(i%4)*.62
 for x,sg in [(lf,1),(rf,-1)]:
  q=wallpoint(x,yy)+[sg*.13,0,dep];span=.58+.23*((i*5)%5 if i%3 else 3);rope([q,q+[0,-.18,span],q+[0,-.22,span+.31]],[.074,.089,.055],'chest',score)
for j in range(12):
 x=lf+1+j*.84;q=wallpoint(x,up)+[0,.10,.75+(j%3)*.4];rope([q,q+[.20,0,.83+(j%4)*.3]],[.071,.053],'chest',score)
# A continuous back yoke covers the rib passage behind the shirt. The front door opens into a real chest-depth recess.
for j in range(12):
 ya=103+j*2.7;yb=ya+2.7
 for i in range(8):
  xa=149+i*3.1;xb=xa+3.1;vv=[wallpoint(x,y,1)+[0,0,.44] for x,y in [(xa,ya),(xb,ya),(xb,yb),(xa,yb)]];section_geom(vv,[(0,1,2,3)],'chest',cloth)
# Formal standing collar with small front notch, three fitted waist seams and a subtle fly along her coat.
for side in (-1,1):
 ps=[(153+side*2.3,76,-8),(151+side*7.1,71,-6),(148+side*11.6,63.4,0),(148+side*10.6,67,8),(150+side*.85,69,10)]
 qs=[(151+side*1.5,89,-9),(151+side*9,87,-6),(151+side*12,85,0),(151+side*10,85,8),(151+side*1,85,11)]
 for k in range(4):section_geom([ps[k],ps[k+1],qs[k+1],qs[k]],[(0,1,2,3)],'neck',sheen)
 rope(ps,[.27,.37,.42,.34,.23],'neck',binding)
for xx in [124,151,177]:
 ps=[]
 for yy in [93,102,128,145,164,179,197]:
  xc,zc,rx,rz=profile(yy);x=xc+(xx-150)*(.62+.38*(rx/40));ps.append(wallpoint(x,yy)+[0,0,-.12])
 for i in range(len(ps)-1):rope(ps[i:i+2],[.20,.22],'chest' if i<3 else 'spine',binding)
# Construct free-hanging split skirts, not a closed dress. Dark linings and a split back vent remain visible as the three coat panels turn.
for side in (-1,1):
 key='coat.left' if side==-1 else 'coat.right';N=31;M=25
 for part in ('front','back'):
  pts=[];ff=[];root=key if part=='front' else 'coat.back'
  for j in range(M+1):
   t=j/M;yy=193+242*t;xc=151-2.3*t;rx=30.25+44*t**.88;rz=17.9+15*t
   for k in range(N+1):
    u=k/N;start=(.035+.41*t**.85) if part=='front' else (.02+.14*t*t);a=start+(np.pi/2-start)*u;fold=(.50+.50*t)*(.80+2.90*t)*np.cos(u*math.pi*5.4+.47*t+(1.1 if side>0 else 0))+1.22*t*np.sin(u*math.pi*9+t);xx=xc+side*(rx+fold)*np.sin(a)+(5 if side>0 and part=='front' else -2)*t*(1-u);zz=2+(1 if part=='back' else -1)*(rz+fold*.74)*np.cos(a);y=yy+t**3*(9*np.cos(u*1.5*np.pi)+3*u-7*(1-u));pts.append((xx,y,zz))
  for j in range(M):
   for k in range(N):a=j*(N+1)+k;ff.append((a,a+1,a+N+2,a+N+1))
  section_geom(pts,ff,root,cloth);reverse=[(x-side*.42,y,z+(.65 if part=='front' else -.65)) for x,y,z in pts];section_geom(reverse,[f[::-1] for f in ff],root,lining)
  for kk in (0,N):
   line=[pts[j*(N+1)+kk] for j in range(0,M+1,3)];rope(line,[.33]*len(line),root,binding)
  rope(pts[-N-1:],[.35]*(N+1),root,binding)
# Sleeves are shaped at the bicep, elbow and wrist and finish at the canonical narrow cuff. Hands have a thumb and four individually modeled fingers.
for i,(ps,bs) in enumerate(zip(arms,Aa)):
 sg=(-1,1)[i]
 for j in range(2):
  a,b=np.array(ps[j]),np.array(ps[j+1]);r0,r1=[(8.7,6.4),(6.5,6.2)][j]
  fib('Tailored sleeve',[a,(a+b)*.50+[sg*.5,0,.45],b],[r0,r0*.98,r1],bs[j],cloth,24,9,.90,.014)
  if j==0:ell(a,(8.9,8.1,7.7),bs[j],cloth)
  else:
   cc=b+(a-b)*.035;fib('Turned cuff',[cc,b+[sg*.4,2,0]],[7.35,7.85],bs[j],sheen,26,3,.84,.009)
   for k in range(3):ell(b+[sg*5.6,-4-k*2.3,-2.4],(.48,.60,.50),bs[j],binding)
 a=np.array(ps[2]);b=np.array(ps[3]);bind=bs[-1];hand=a*.36+b*.64;fib('Natural hand',[a,hand,b],[3.4,5.15,3.8],bind,skin,22,5,.55,.018)
 for k in range(4):
  xx=(k-1.5)*2.03;tiplen=[10.9,14.3,14,11][k];start=b+[xx,0,-.2];p1=start+[sg*.9,3,-.5];p2=start+[sg*1.2,tiplen*.68,-1.8];end=start+[-sg*.60,tiplen,-2.4];rope([start,p1,p2,end],[1.19,1.28,1.04,.69],bind,skin);ell(end,(.69,.80,.65),bind,skin)
 st=hand+[-sg*3.5,0,-1.0];rope([st,st+[-sg*1.5,4,-1.8],st+[-sg*1.6,8,-2.9],st+[-sg*.53,10,-3.4]],[1.55,1.39,1.12,.68],bind,skin)
for i,(ps,bs) in enumerate(zip(legs,Ll)):
 sg=(-1,1)[i]
 for j in range(2):
  a,b=np.array(ps[j]),np.array(ps[j+1]);r0,r1=[(11.8,8.2),(8.5,6.4)][j];fib('Fitted trouser leg',[a,(a+b)*.52+[0,0,0],b],[r0,(r0+r1)*.52,r1],bs[j],trousers,24,8,.96,.024)
  for s in range(3):
   c=.76*b+.24*a+[sg*3,-2+s*1.8,-r1*.80];rope([c+[-3,2,1],c,c+[2,-.9,.4]],[.15,.26,.12],bs[j],binding)
 a,b=np.array(ps[2]),np.array(ps[-1]);fib('Boot shaft',[a,b+[0,-10,1],b],[6.7,6.3,5.5],bs[-1],boots,22,8,.92,.016)
 end=b+[sg*9,9,-13];shoe=[b+[0,1,1],b+[sg*2,4,-4],b+[sg*5,7,-10],end];fib('Polished shoe',shoe,[5.7,6.7,5.4,2.6],bs[-1],boots,24,5,.81,.01);fib('Stacked heel',[b+[-sg*1,6,3],b+[-sg*1,11,3]],[5.1,4.6],bs[-1],sole,10,2,.73,.014)
# Subtle wrinkles across the knees and folds of the black trousers remain visible inside the split skirt.
for i,(ps,bs) in enumerate(zip(legs,Ll)):
 sg=(-1,1)[i];a=np.array(ps[1])
 for k in range(7):
  pt0=a+[sg*(-4+k%2),-6+k*2.8,-5];pt1=pt0+[sg*4.3,-.65,-1.8];pt2=pt0+[sg*8.4,-1.8,.4];rope([pt0,pt1,pt2],[.10,.21,.09],bs[1],binding)
# Skin the batched geometry; source portraits and all mesh material choices remain editable.
skin_tone=skin;skin=original_bind;finish_meshes()
# Use the coat's own reverse wool swatches on rear-facing material, with no painted front opening mirrored onto its back.
for o in bpy.context.scene.objects:
 if o.type!='MESH' or not o.data.materials or o.data.materials[0] not in (cloth,sheen):continue
 l=o.data.uv_layers.active
 if not l:continue
 for f in o.data.polygons:
  if f.center.y<.014:continue
  for li in f.loop_indices:
   v=o.data.vertices[o.data.loops[li].vertex_index].co;x=v.x*220+W/2;yy=H*.96-v.z*220;xx=115+8*np.sin(x*.072)+(x-145)*.085;ty=205+(yy-70)*.48;l.data[li].uv=(xx/W,1-ty/H)
# Stitch adjoining pattern sections so interpolation produces continuous tailoring and a continuous cranial surface.
for ob in bpy.context.scene.objects:
 if ob.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.000001);bm.to_mesh(ob.data);bm.free();ob.data.update()
 for f in ob.data.polygons:f.use_smooth=True
tests=[('head','head','pelvis'),('rib.door','rib.door','chest')]+[(n,n,'pelvis') for chain in Aa+Ll for n in chain]+[(k,k,'pelvis') for k in ('coat.left','coat.right','coat.back')]
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
from mathutils import Quaternion
b=rig.pose.bones['rib.door'];axis=b.bone.matrix_local.to_3x3().inverted()@Vector((0,0,1));b.rotation_mode='QUATERNION'
rays=[first(x,y) for x in (159,161.4,164) for y in (113,116,119,123.5)];depths=[q for q in rays if q is not None];assert len(depths)>=9,rays
b.rotation_quaternion=Quaternion(axis,math.radians(-74));closed=[]
posed=coords();dg=bpy.context.evaluated_depsgraph_get();closed=[first(x,y) for x in (159,161.4,164) for y in (113,116,119,123.5)];assert all(c is not None and o is not None and o-c>13 for o,c in zip(rays,closed)),(rays,closed)
move=float(np.max(np.linalg.norm(posed[gs=='rib.door']-rest[gs=='rib.door'],axis=1)));static=float(np.max(np.linalg.norm(posed[gs=='chest']-rest[gs=='chest'],axis=1)));assert move>.025 and static<1e-5
data=dict(doorOpenRaysReachingBackYoke=len(depths),openDepthVsClosedMin=min(o-c for o,c in zip(rays,closed)),doorClosedRays=12-closed.count(None),jambDrift=static,doorTravel=move,innerLintelAndJambScratches=54,sourceAlignedFacialLandmarks=len(fit['xy']));sha=hashlib.sha256(dest.read_bytes()).hexdigest()
for nm in ('anatomy-pose-review.json','encounter-pose-review.json'):(out/nm).write_text(json.dumps(dict(sha256=sha,controls=report,geometry=data),indent=2))
print(sha,len(tests),'pose tests',data)






