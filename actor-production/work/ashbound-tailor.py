exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'metal and fibers','exec'))
pbr.inputs['Roughness'].default_value=.78;pbr.inputs['Metallic'].default_value=.10
cloth=mat('Smoke weathered reverse linen',(.082,.066,.055),.025,.93);coal=mat('Unlit ash hollow',(.018,.015,.013),.02,.92);clay=mat('Census tablet clay',(.24,.13,.073),.07,.78);stitch=mat('Burned seams',(.095,.077,.058),.06,.80)
ashImg=bpy.data.images.load(str(w/'ashbound-weave.png'));ashImg.pack()
clothShader=cloth.node_tree.nodes.get('Principled BSDF');fiber=cloth.node_tree.nodes.new('ShaderNodeTexImage');fiber.image=ashImg;cloth.node_tree.links.new(fiber.outputs[0],clothShader.inputs['Base Color'])
def garment(rows,key,sector=(-np.pi,np.pi),fold=3.0,number=12,edgewear=0,openBottom=True,face=False,back=cloth):
 # Anatomical rings follow each source silhouette. Negative depth faces the studio.
 rings=np.array(rows,float);N=max(20,round(76*(sector[1]-sector[0])/math.tau));K=(len(rows)-1)*4;vs=[]
 for i in range(K+1):
  t=i/K*(len(rows)-1);idx=min(int(t),len(rows)-2);f=t-idx;cx,y,z,rx,rz=(1-f)*rings[idx]+f*rings[idx+1]
  frac=i/K
  for j in range(N+1):
   a=sector[0]+(sector[1]-sector[0])*j/N;wr=fold*(.64*np.cos(number*a+.38*np.sin(frac*4))+.25*np.cos((number+3)*a-frac*3)+.15*np.sin(4*a+frac*15));x=cx+(rx+wr)*np.sin(a);d=z-(rz+wr)*np.cos(a);yy=y+edgewear*frac**5*(.44*np.sin(3*a)+.28*np.sin(9*a)+.28*np.cos(17*a))
   if face and np.cos(a)>0:
    h=(y-rings[0,1])/(rings[-1,1]-rings[0,1]);u=np.sin(a)
    d-=np.cos(a)**1.7*(9*np.exp(-(u/.16)**2-((h-.54)/.17)**2)+3.2*np.exp(-((abs(u)-.43)/.20)**2-((h-.58)/.13)**2)+2*np.exp(-(u/.35)**2-((h-.75)/.07)**2)-2.7*np.exp(-((abs(u)-.32)/.16)**2-((h-.43)/.06)**2))
   vs.append((x,yy,d))
 ff=[[],[]]
 for i in range(K):
  for j in range(N):
   a=sector[0]+(sector[1]-sector[0])*(j+.5)/N;ix=i*(N+1)+j;ff[int(np.cos(a)<-.03)].append((ix,ix+1,ix+N+2,ix+N+1))
 for faces,mm in zip(ff,(paint,back)):
  if faces:section_geom(vs,faces,key,mm)
 if abs(sector[1]-sector[0]-math.tau)<.02:
  section_geom(vs[:N],[tuple(range(N))],key,back)
  if face:section_geom(vs[-(N+1):-1],[tuple(reversed(range(N)))],key,back)
 if openBottom:
  hem=vs[-(N+1):];inn=[(x*.97+.03*rings[-1,0],y-2.7,d*.94+.06*rings[-1,2]) for x,y,d in hem];section_geom(hem+inn,[(j,j+1,N+j+2,N+j+1) for j in range(N)],key,back)
 return vs
def linkedlimbs(prefix,p,parent):return makechain(prefix,p,parent)
def fleshlimb(p,L,rr,material=paint):
 for i,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);d=b-a;fib('Articulated limb',[a,a+.29*d,a+.73*d,b],[rr[i],rr[i]*1.08,rr[i+1]*1.01,rr[i+1]],L[i],material,16,5,.90,.07);ball(a,(rr[i],rr[i]*1.03,rr[i]*.92),L[i],material)
def hand(q,key,r=1,s=1):
 x,y,z=q;ball(q,(7*r,10*r,5*r),key)
 for j in range(5):
  dx=(j-2)*3*r;p=np.array((x+dx,y+4*r,z));fib('Individual digit',[p,p+[s*1,9*r,-r],p+[s*(1+j*.5)*r,(14-abs(j-2))*r,-3*r],p+[s*(j-.5)*r,(17-1.6*abs(j-2))*r,-r]],[2.1*r,1.8*r,1.25*r,.3*r],key,paint,8,4)
def footwear(q,key,wide=15,long=31,dx=-5):
 q=np.array(q);fib('Boot',[q+[0,-17,8],q+[0,-2,4],q+[dx*.5,5,-long*.43],q+[dx,6,-long*.86],q+[dx,7,-long]],[wide*.80,wide,wide*1.13,wide*.87,wide*.28],key,paint,18,5,.73,.05)
def panel(rows,key,sector=(-math.pi,math.pi),**kwargs):return garment(rows,key,sector,**kwargs)
def tag(x,y,d,width,h,key):
 box((x,y,d),(width*.50,h*.50,3.3),key,paint);ring('Clay lip',(x,y,d-3.2),(1,0,0),(0,1,0),width*.42,h*.44,.6,key,stitch,35)
 for side in (-1,1):ball((x+side*width*.4,y-h*.4,d-3.5),(1.4,1.5,.9),key,iron)
def assay(names,fixed):
 ans={}
 for name in names:
  b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=.42;dd=np.linalg.norm(coords()-rest,axis=1);mv=float(max(dd[gs==name]));st=float(max(dd[gs==fixed]));assert mv>.003 and st<1e-5,(name,mv,st);ans[name]=round(mv,6);b.rotation_euler.x=0
 return ans
def subject(pelvis,neck,tip,arms,legs):
 bone('pelvis',pelvis,neck);bone('spine',np.array(pelvis)+[0,-35,0],neck,'pelvis');bone('head',neck,tip,'spine')
 A=[makechain(f'arm.{i}',p,'spine') for i,p in enumerate(arms)];L=[makechain(f'leg.{i}',p,'pelvis') for i,p in enumerate(legs)];return A,L
def outfitlegs(legs,L,rad=(17,13,9),foot=15):
 for p,bs in zip(legs,L):fleshlimb(p,bs,rad);footwear(p[-1],bs[-1],foot,foot*2)

