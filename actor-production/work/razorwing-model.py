bone('thorax',(177,375,-12),(193,340,-10));bone('head',(162,373,-13),(148,394,-21),'thorax');bone('abdomen',(202,370,0),(283,392,21),'thorax')
def wingz(x,y,sg):return sg*.25*(x-182)+.055*(343-y)+7*np.sin((y-19)/67)+sg*5+3*np.sin(x/25)
def wp(x,y,sg,d=0):return (x,y,wingz(x,y,sg)+d)
for side,sg in [('L',-1),('R',1)]:
 root=(136,354) if sg<0 else (200,353);tip=(150,22) if sg<0 else (228,20);bone('wing.'+side,wp(*root,sg),wp(*tip,sg),'thorax')
legs=[
 [(137,359,-13),(85,380,-8),(58,435,-13),(49,472,-20)],[(139,363,0),(108,373,7),(104,421,2),(118,477,-2)],[(153,379,4),(143,406,11),(133,443,13),(119,479,12)],
 [(214,371,-11),(209,412,-18),(189,454,-22),(194,486,-24)],[(219,373,-17),(239,446,-24),(222,487,-29),(192,563,-32)],[(230,376,-11),(254,426,-16),(296,475,-14),(312,547,-13)]]
# The very far limbs sweep behind the thorax with their own substantial perspective.
legs[2]=[(207,357,11),(255,349,23),(313,373,28),(360,464,25)]
for i,p in enumerate(legs,1):bset('leg.'+str(i),p,'thorax',['coxa','tibia','claw'])
feelers=[[(143,398,-18),(136,445,-24),(106,490,-27),(73,520,-31)],[(149,405,-21),(140,459,-28),(109,516,-32),(79,555,-36)],[(154,408,-20),(147,459,-26),(124,503,-32),(105,537,-34)],[(159,406,-16),(151,466,-25),(141,526,-30),(127,571,-41)]]
for i,p in enumerate(feelers,1):bset('filament.'+str(i),[p[0],p[2],p[3]],'head',['base','tip'])
setup();getform('thorax',['thorax','head','abdomen'])
sail=mat('Translucent cooling wing glass',(1,1,1),.14,.47);t=sail.node_tree;tex=t.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(out/'sail.png'));tex.image.pack();bs=t.nodes.get('Principled BSDF');t.links.new(tex.outputs['Color'],bs.inputs['Base Color']);t.links.new(tex.outputs['Alpha'],bs.inputs['Alpha']);sail.surface_render_method='DITHERED'
for side,sg in [('L',-1),('R',1)]:
 n='wing.'+side;getform('sail.'+side,[n],sail,.32)
 stems=[[(132,356),(107,323),(92,275),(88,230),(93,183),(108,139),(134,83),(150,36)],[(131,352),(157,318),(164,278),(157,230),(153,188),(155,150),(162,121),(181,60)],[(132,349),(117,311),(109,268),(107,215),(110,170),(123,118),(147,62)],[(135,352),(139,310),(135,269),(131,223),(129,192)]] if sg<0 else [[(201,360),(235,342),(269,319),(290,291),(301,247),(293,188),(273,138),(247,91),(222,45)],[(201,353),(191,321),(192,279),(204,218),(213,167),(213,132),(203,87),(188,60)],[(203,348),(224,316),(248,273),(265,221),(273,176),(261,135),(243,98)],[(204,348),(219,305),(232,254),(243,190),(245,135)]]
 for k,p in enumerate(stems):
  pp=[wp(x,y,sg,-1.1) for x,y in p];rod('Glass leading edge' if k<2 else 'Sap vein',pp,[max(.39,(2.0 if k<2 else 1.15)*(1-.55*i/(len(p)-1))) for i in range(len(p))],bronze if k%2==0 else violet,n,8)
 vanes=[((99,246),(78,142)),((93,261),(49,180)),((93,288),(29,229)),((108,321),(36,295)),((125,345),(64,338))] if sg<0 else [((282,259),(308,142)),((294,263),(340,176)),((288,287),(362,229)),((267,320),(352,293)),((232,343),(327,340))]
 for j,(a,b) in enumerate(vanes):
  a=np.array(a);b=np.array(b);v=b-a;perp=np.array([-v[1],v[0]])/np.linalg.norm(v);vs=[];fs=[]
  for f in np.linspace(0,1,17):
   mid=a+f*v+perp*(3.5*np.sin(math.pi*f));width=(.22+(5.5+j*.2)*math.sin(f*math.pi)**.7)
   for u,d in [(-1,0),(0,-2.1),(1,0),(0,1.6)]:x,y=mid+u*width*perp;vs.append(pt(*wp(x,y,sg,d+4*np.sin(f*math.pi))))
  for h in range(16):
   for k in range(4):fs.append((h*4+k,h*4+(k+1)%4,h*4+4+(k+1)%4,h*4+4+k))
  o=obj('Cooling glass spur',vs,fs,paint);uv(o);skin(o,[[(n,1)]]*len(vs))
 tests.append((n,n,'wing.'+('R' if side=='L' else 'L')))
for i,p in enumerate(legs,1):
 pre='leg.'+str(i)
 for j,k in enumerate(['coxa','tibia','claw']):
  n=pre+'.'+k;a,b=p[j:j+2];paintsegment('Segmented ironwood leg',a,b,[4.7,3.2,2.3][j],[3.5,2.4,.30][j],n,4);joint('Obsidian joint',a,[4.3,3.3,2.55][j],n)
  for f in [.30,.61]:
   c=np.array(a)*(1-f)+np.array(b)*f;end=c+[(-1)**i*3,-4,-1];tube('Leg thorn',[c,end],[1.20,.10],obsidian,n,7)
 tests.append((pre+'.tibia',pre+'.claw','wing.L'))
for i,p in enumerate(feelers,1):
 n='filament.'+str(i);arr=spline(p);ts=np.linspace(0,1,len(arr));ww=[[(n+'.base',float(1-np.clip((v-.54)/.17,0,1))),(n+'.tip',float(np.clip((v-.54)/.17,0,1)))] for v in ts];tube('Sap-tipped feeler',arr,1.25+.55*np.sin(ts*math.pi),bronze,ww,9)
 a=np.array(p[-2]);b=np.array(p[-1]);d=(b-a)/np.linalg.norm(b-a);rod('Amber teardrop', [b-d*6,b,b+d*3,b+d*5],[1.45,3.0,2.05,.22],sap,n+'.tip',10)
 tests.append((n+'.base',n+'.tip','abdomen'))
tests.extend([('head','head','abdomen'),('abdomen','abdomen','head')])
def checks():
 gaps=[first(x,y) is None for x,y in [(186,88),(182,137),(182,195),(177,244)]];assert all(gaps),gaps
 return {'overheadWingPair':2,'openWingGapRays':sum(gaps),'independentLegChains':6,'freeSensoryFilaments':4}
