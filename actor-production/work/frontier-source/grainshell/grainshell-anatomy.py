exec((w/'abbey-sculpt.py').read_text())
root([(1.3,8.12,.35),(2.8,8.01,.25),(4.2,7.91,.12),(5.6,7.58,0),(6.7,7.42,-.14)],[(.23,.32),(.75,.62),(.93,.89),(.99,1.01),(.56,.59)])
organ('head',[(5.7,7.68,-.06),(6.41,7.24,-.12),(7.17,7.25,-.2),(7.52,7.52,-.29)],[.42,.53,.49,.24])
for i,(b,e) in enumerate([((6.94,7.05,-.39),(8.11,5.0,-.75)),((7.22,7.24,.18),(9.12,6.15,.47))]):
 a=at(b);v=at(e)-a;organ(f'feeler.{i}',[a,a+v*.44,a+v*.77,e],[.12,.10,.06,.035],'head');disk(f'feeler.{i}',e,(.09,.09,.075),'ink')
reg('shell',(4.02,7.52,0),(3.14,1.6,.13));reg('grain',(3.67,2.73,0),(3.9,3.74,0),'shell')
rings=[(2.48,1.12,.52),(2.7,1.25,.86),(2.99,1.68,1.13),(3.27,2.09,1.21),(3.53,2.49,.99),(3.73,2.82,.57),(3.88,3.07,.16),(3.94,3.38,.20),(4.02,3.80,.65),(4.08,4.5,1.21),(4.22,5.3,1.81),(4.35,6.11,2.12),(4.51,6.75,2.42),(4.61,7.32,2.6)]
for j,(x,y,r) in enumerate(rings):hoop('shell',(x,y,0),[.94,-.32,0],[0,0,1],r,r*.65,.043 if j not in [0,12,13] else .10,'pearl')
for a in np.linspace(0,math.tau,48,endpoint=False):
 for i in range(len(rings)-1):
  def loc(v,th):x,y,r=v;return(x+.94*r*np.cos(th),y-.32*r*np.cos(th),.65*r*np.sin(th))
  poly=[loc(v,t) for v,t in [(rings[i],a),(rings[i+1],a),(rings[i+1],a+math.tau/48),(rings[i],a+math.tau/48)]];worklist.append(('surface','shell',poly,'amberglass'))
for j in range(90):
 a=rng.uniform(0,math.tau);r=rng.uniform(0,1.4);disk('shell',(4.3+r*np.cos(a),6.49+.45*(r/1.4)+rng.uniform(0,.25),.65*r*np.sin(a)),(.075,.063,.055),'brass')
disk('grain',(3.67,2.71,-.20),(.12,.15,.11),'iron')
for j in range(9):
 q=at((1.5+j*.52,8.2-.035*j,-.54));rib('body',[q,q+[.04,.33,-.11],q+[.18,.38,-.09]],[.13,.11,.04])
assay('Single grain falls before foot moves',['grain'],'body');assay('Feeler-guided crawl',['feeler.0','feeler.1'],'shell');tests=run()

