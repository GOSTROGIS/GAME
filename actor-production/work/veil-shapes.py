exec(compile((w/'kiln-metalwork.py').read_text(encoding='utf-8-sig'),'sculpting tools','exec'))
pbr.inputs['Metallic'].default_value=.24;pbr.inputs['Roughness'].default_value=.61
rope=mat('Tarred cord',(.041,.036,.028),.09,.84);shell=mat('Weathered whalebone',(.22,.183,.126),.16,.6);weed=mat('Kelp-black tissue',(.029,.052,.046),.07,.68);reef=mat('Oxide coral',(.21,.064,.039),.14,.71);brine=mat('Dark blue-green current',(.023,.102,.12),.2,.28);glint=embermat('Bioluminescent sea glass',(.085,.46,.53),(.09,.61,.69),1.0)
def glassmat(label,color,alpha):
 m=mat(label,color,.13,.24);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Alpha'].default_value=alpha;m.diffuse_color=(*color,alpha);m.surface_render_method='DITHERED';return m
glass=glassmat('Transparent seawater',(.042,.14,.16),.22)
def limb(p,bs,r,mm=paint):
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a,float),np.array(b,float);v=b-a;fib('Muscle',[a,a+v*.36,a+v*.76,b],[r[j],r[j]*1.12,r[j+1]*1.04,r[j+1]],bs[j],mm,14,4,.84,.09);ball(a,(r[j]*.97,r[j],r[j]*.84),bs[j],mm)
def shoot(p,r,bind,mm=reef,n=4):
 p=np.array(p,float);fib('Branch',p,np.linspace(r,.20,len(p)),bind,mm,9,5,.86,.15)
 for i in range(n):
  f=(i+1)/(n+1);idx=min(len(p)-2,int(f*(len(p)-1)));t=f*(len(p)-1)-idx;v=p[idx+1]-p[idx];q=p[idx]+v*t;side=(-1)**i;length=max(4,np.linalg.norm(p[-1]-p[0])*.22*(1-.43*f))
  fib('Corallite',[q,q+[side*length*.68,-length*.52,(-1)**idx*length*.2],q+[side*length*.68,-length,(-1)**idx*length*.43]],[r*.53,r*.31,.12],bind,mm,7,4)
def webfoot(c,span,length,bind):
 c=np.array(c,float);tips=[c+[span*i*.48,length*(1-abs(i)*.18),-length*(.6+.11*abs(i))] for i in (-2,-1,0,1,2)]
 for a,b in zip(tips,tips[1:]):section_geom([c,a,(a+b)*.5+[0,-length*.14,0],b],[(0,1,2),(0,2,3)],bind,paint)
 for q in tips:fib('Toe',[c,(q+c)*.5+[0,-2,0],q],[max(2,span*.1),max(1,span*.045),.25],bind,paint,8,4)
def independent(names,fixed,angle=.43):
 results={}
 for name in names:
  b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler.x=angle;dd=np.linalg.norm(coords()-rest,axis=1);mv=float(max(dd[gs==name]));st=float(max(dd[gs==fixed]));assert mv>.003 and st<1e-5,(name,mv,st);results[name]=round(mv,5);b.rotation_euler.x=0
 return results
