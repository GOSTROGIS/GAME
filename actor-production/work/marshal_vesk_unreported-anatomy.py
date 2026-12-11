exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(196,131,-1);pelvis=(206,354,1);arms=[[(149,198,0),(131,272,1),(88,349,-21)],[(262,188,5),(295,261,5),(315,327,-16)]];legs=[[(171,349,1),(150,440,2),(143,589,-11)],[(235,343,7),(250,449,5),(273,577,-2)]]
props=[('shield',arms[1][-1],(307,495,-22),'arm.1.1'),('knife',arms[0][-1],(60,275,-24),'arm.0.1'),('standard',(241,160,17),(266,32,21),'breast'),('formation',(212,194,58),(213,119,58),None)]
for i in range(5):props.append((f'rank.{i}',(215,195,58+i),(211,113-i*9,58+i),'formation'))
A,L=puppet_controls(head,pelvis,arms,legs,props);setup();found=puppet_gear(head,arms,legs,A,L,(53,13,392,628),[(168,172),(219,171),(242,192),(233,313),(217,355),(165,364),(181,289)],True)
garment([(199,154,0,16,12),(203,185,1,34,21),(203,245,1,33,22),(203,302,1,28,19),(198,348,1,27,17)],'breast',fold=1.6)
for i in range(11):
 c=np.array((201+15*np.sin(i*.35),189+i*14,-20));ribbon([c+[-11,0,0],c+[-12,11,-2],c+[-13,22,1]],9,'breast',paint);ball(c+[-12,2,-1.3],(2,2,1.4),'breast',wax)
for i,p in enumerate(arms+legs):
 keys=(A+L)[i]
 for j,(a,b) in enumerate(zip(p,p[1:])):
  a,b=np.array(a),np.array(b);v=b-a;wid=9 if i<2 else 13;ribbon([a+v*.1+[0,0,-10],a+v*.45+[0,0,-12],a+v*.83+[0,0,-10]],wid,keys[j],paper);ball(a+.4*v+[0,0,-13],(2.2,2,1.2),keys[j],wax)
crest_and_cape([(211,36,21),(207,506,26)],[(269,32,28),(231,308,27)],[(223,140,21),(251,169,26)],'standard')
kite(arms[1][-1],[(364,316,-24),(366,352,-23),(305,528,-40),(297,355,-33)],'shield')
banded('Dagger grip',(100,398,-18),(71,299,-23),(3.1,3.3),'knife');section_geom([(73,305,-23),(55,291,-23),(52,249,-24),(70,283,-20)],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],'knife',paint)
# Ranks are alternating ghost footfalls. Keep real space between and within every rank.
ghost=mat('Residual formation heelprints',(.075,.079,.072),.09,.88);pb=ghost.node_tree.nodes.get('Principled BSDF');pb.inputs['Alpha'].default_value=.66;ghost.surface_render_method='DITHERED'
for i in range(5):
 rx=106+14*i;ry=72+11*i
 for j in range(54+i*5):
  t=(j/(54+i*5-1))*np.pi*1.91-.24*np.pi;c=np.array((215+rx*np.cos(t),157+ry*np.sin(t)+.13*rx*np.cos(t),47+i*3+11*np.sin(t)));k=f'rank.{i}';dr=norm((-rx*np.sin(t),ry*np.cos(t),11*np.cos(t)));perp=norm(np.cross(dr,[0,0,1]));off=(1 if j%2 else -1)*1.2;cc=c+perp*off;n=6;points=[cc+dr*(np.cos(a)*3.4)+perp*(np.sin(a)*1.65) for a in np.arange(n)*math.tau/n];section_geom(points,[tuple(range(n))],k,ghost)
finish_meshes();tests=[(n,n,'hips') for bs in A+L for n in bs]+[(k,k,'hips') for k in ['knife','shield','helm','standard']+[f'rank.{i}' for i in range(5)]]
def inspect():
 steps=[]
 for i in range(5):
  key=f'rank.{i}';b=rig.pose.bones[key];b.scale=(1.09,1.09,1.09);p=coords();d=np.linalg.norm(p-rest,axis=1);mv=float(max(d[gs==key]));other=float(max(d[gs==f'rank.{(i+1)%5}']));still=float(max(d[gs=='breast']));assert mv>.02 and max(other,still)<1e-5;steps.append(round(mv,4));b.scale=(1,1,1)
 return evidence(dict(originalArmor=found,independentFormationCadence=steps,separateOpenRanks=5,marshalCanTurn=assay(['breast'],'rank.1'),handHeldDagger=assay(['knife'],'hips')))
