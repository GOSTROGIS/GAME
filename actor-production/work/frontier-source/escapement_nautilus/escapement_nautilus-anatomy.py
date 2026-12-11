exec((w/'abbey-sculpt.py').read_text())
root([(4.02,4.56,.27),(4.62,4.13,.25),(5.69,3.86,.12),(6.72,3.96,0)],[(.42,.56),(1.15,1.08),(1.77,1.49),(1.62,1.56)])
organ('hood',[(4.59,4,.07),(3.94,4.13,-.11),(3.47,4.38,-.25)],[.72,.84,.3])
c=at((6.66,3.56,.02));reg('wheel',(6.66,3.56,.02),(8.50,2.11,.09))
for j in range(13):
 a=-math.pi*.87+j*math.pi*1.63/12;k=f'chamber.{j}';q=c+np.array([1.17*np.cos(a),1.17*np.sin(a),-.22]);reg(k,q,q+[1.8*np.cos(a),1.8*np.sin(a),.2],'wheel')
 pts=[q, c+[2.21*np.cos(a),2.21*np.sin(a),-.08],c+[2.87*np.cos(a),2.87*np.sin(a),.08]];rib(k,pts,[.09,.13,.10],'brass')
 rr=2.52;pos=c+[rr*np.cos(a+.05),rr*np.sin(a+.05),.04];disk(k,pos,(.29,.27,.18),'brass' if j==6 else 'pearl');vane(k,q,pos,.24,.11,'water')
# Deep pearl chambers close the spaces between the brass radial ribs.
for j in range(13):
 a0=-math.pi*.87+j*math.pi*1.63/12;a1=a0+math.pi*.115;key=f'chamber.{j}'
 for row in range(4):
  for col in range(5):
   def shellpoint(theta,r,back=False):
    d=.77*np.sin(np.pi*(r-1)/2.04);return c+[r*np.cos(theta),r*np.sin(theta),(.22+d) if back else (-.28-d)]
   r0=1.04+row*.455;r1=r0+.46;t0=a0+(a1-a0)*col/5;t1=t0+(a1-a0)/5
   for side in (False,True):worklist.append(('surface',key,[shellpoint(t,r,side) for t,r in [(t0,r0),(t1,r0),(t1,r1),(t0,r1)]],'paint'))
for j in range(9):
 q=at((3.95-.08*j,4.63+.03*j,-.31+.12*j));t=at((.44+.11*j,4.29+.41*j,-.87+.13*j));mid=(q+t)*.5;rib(f'arm.{j}.1',[q,mid+[0,.35*np.sin(j),-.08],t,t+[-.14,.23,0],t+[-.02,.47,.10]],[.18,.17,.13,.09,.012])
for j in range(5):
 pts=[]
 for t in np.linspace(0,1,80):
  aa=t*math.tau*1.48;rr=.08+t*2.85;pts.append(c+[rr*np.cos(aa),rr*np.sin(aa),-.91+.28*j])
 rib('wheel',pts,[.083 if j in [0,4] else .055]*len(pts),'brass')
for j in range(9):
 a=at((4.07-.12*(j%3),4.4+.13*j,-.58+.14*j));e=at((.54+.22*j,4.3+j*.47,-1.02+.21*j));p=[a,a+[-.94,.29,0],(a+e)*.5+[.2,.45,0],e+[.08,-.55,0],e];k=f'arm.{j}';O=arm(k,p,[.24,.21,.13,.06,.013]);
 for h in range(4):q=(a+e)*.5+[.15+h*.12,.25+h*.06,-.13];disk(O[1],q,(.037,.038,.031),'cream')
reg('pendulum',(6.20,6.32,.12),(6.11,8.12,-.08));rib('pendulum',[(6.2,5.63,.12),(6.21,6.83,.05),(6.12,7.49,-.05)],[.08,.065,.08],'brass');disk('pendulum',(6.1,7.9,-.06),(.39,.59,.35),'brass')
assay('Pendulum drives one full chamber',['pendulum'],'chamber.6');assay('Thirteen radial chambers',[f'chamber.{i}' for i in range(13)],'pendulum');assay('Independent tentacles',[f'arm.{i}.1' for i in range(9)]);tests=run()

