bone('apron',(208,287,5),(206,149,4));bone('collar',(210,139,3),(213,72,-2),'apron')
bone('candle',(200,166,-11),(199,211,-12),'apron');bone('flame',(200,213,-13),(218,237,-13),'candle')
paths=[[(170,137,8),(148,180,7),(135,212,-1),(113,239,-24),(110,253,-48)],[(260,124,6),(283,178,4),(294,209,-4),(281,241,-23),(275,258,-52)]]
arms=[makechain('sleeve.'+str(j),[p[0],p[2],p[3],p[4]],'apron') for j,p in enumerate(paths)]
for j in range(6):
 x=202+(j-2.5)*13;bone('skirt.'+str(j),(x,278,5),(205+(j-2.5)*35,596,5),'apron')
setup()
sec=[(98,213,24,20,9,0),(123,209,52,27,7,0),(147,210,64,32,6,.04),(160,208,62,32,6,.06),(179,206,56,30,4,.1),(214,205,46,28,4,.14),(245,205,40,26,4,.16),(261,203,42,26,4,.17),(285,202,47,29,3,.22),(318,207,60,34,6,.34),(367,210,72,39,8,.48),(429,209,83,46,7,.60),(486,211,91,52,6,.72),(548,215,99,55,6,.85),(592,216,122,61,7,.95),(614,219,147,64,8,1)]
def cut(q,a,j):return 2<=j<=6 and np.cos(a)>.0 and 150<q[0]<245
def clothkey(x,y,z,a):
 return 'apron' if y<285 else 'skirt.'+str(int(np.clip((x-92)/235*6,0,5)))
linenpanel('Suspended hollow apron',sec,84,clothkey,cut)
# The rigidly sewn rectilinear chest opening is independent of the falling skirt.
opening=[(173,162,-24),(236,158,-24),(233,197,-23),(226,244,-21),(221,256,-20),(184,262,-20),(164,257,-20),(169,204,-23)]
inside=[(x+(200-x)*.07,y+(211-y)*.05,23+.04*(x-200)) for x,y,z in opening]
for k,(x,y,d) in enumerate(opening):
 j=(k+1)%len(opening);quad([opening[k],opening[j],inside[j],inside[k]],'apron',grime)
 beam(opening[k],opening[j],1.8,1.7,'apron',seam,N=9)
# Black cloth is sewn to the back face, leaving unoccupied depth behind the candle.
add(inside,[tuple(range(len(inside)))],'apron',pitch)
collar([(214,131,45,29,4,14),(212,116,42,27,2,10),(211,94,43,24,-2,10),(215,90,38,29,-21,19)],'collar',(220,73,9,6))
for j,p in enumerate(paths):loftsleeve('Empty linen sleeve',p,[20,23,29,28,25],arms[j],(140,212,5,8) if j==0 else (286,211,7,9))
# The cut shoulder mantle conceals the sleeve joins and slopes toward the vacant collar.
for side in [-1,1]:
 pts=[];faces=[];R=10;C=12
 for i,t in enumerate(np.linspace(0,1,R)):
  for j,u in enumerate(np.linspace(-1,1,C)):
   x=210+side*(32+43*t)+side*8*u;yy=95+31*t+15*t*t+u*12+2*np.cos(9*u+t);d=1-15*u+13*t*np.cos(u*1.4)-3*np.cos(u*9+t)
   pts.append((x,yy,d))
   if i and j:
    n=i*C+j;faces.append((n-C-1,n-C,n,n-1))
 add(pts,faces,'apron',cloth)
# Weathered crossed shoulder straps and the two long straps framing the candle window.
for p,q,ws in [((187,104,-9),(163,283,-18),[3,6,5,4]),((264,102,-5),(229,285,-21),[6,7,4.6,4.5]),((162,278,-17),(242,282,-18),[4.8,5.3,5.6])]:sewn_strip(p,q,ws,'apron',cloth)
for j,(x0,x1,finish) in enumerate([(159,136,489),(168,151,513),(176,169,504),(186,184,509),(196,199,514),(206,215,501),(216,230,499),(235,242,466)]):
 n='skirt.'+str(int(np.clip((x1-92)/235*6,0,5)));sewn_strip((x0,286,-27),(x1,finish,-48),[4.8,8.6,10,9.5],n,cloth,j*.9)
for j in range(2):
 sewn_strip((165+j*84,281,-27),(145+j*120,474,-45),[2.5,3.2,3.1],'skirt.'+str(1+j*3),cloth)
wax=mat('Soot-soft beeswax',(.32,.175,.072),.05,.51);wax2=mat('Wax drips',(.33,.22,.135),.12,.50);wick=mat('Burnt hanging wick',(.017,.010,.008),.05,.89);hot=mat('Amber flame body',(.9,.36,.056),.06,.35);hb=hot.node_tree.nodes.get('Principled BSDF');hb.inputs['Emission Color'].default_value=(1,.31,.035,1);hb.inputs['Emission Strength'].default_value=2.4
tip=mat('Bright wick tip',(.9,.77,.43),0,.37);hb=tip.node_tree.nodes.get('Principled BSDF');hb.inputs['Emission Color'].default_value=(1,.68,.24,1);hb.inputs['Emission Strength'].default_value=3.2
beam((199,159,-10),(199,170,-10),1.6,1.7,'candle',metal,N=10)
for a,b0,r1,r2 in [((199,168,-10),(200,186,-11),8.8,9.8),((200,186,-11),(200,204,-12),9.8,11.3),((200,204,-12),(200,210,-12),11.3,9.7)]:beam(a,b0,r1,r2,'candle',wax,N=28)
for k in range(12):
 a=k*math.tau/12;r=9;xx=200+r*np.cos(a);d=-12+r*np.sin(a);top=176+7*(1+np.sin(k*1.3));last=206+5*np.cos(k*1.7);beam((xx,top,d),(xx,last,d),1.2,.78,'candle',wax2,N=7);ell((xx,last,d),(.90,1.20,.82),'candle',wax2,N=7,L=4)
beam((200,208,-12),(200,219,-13),1.3,1.0,'flame',wick,N=8)
flame=[(200,215,-15),(200,222,-15.5),(202,228,-15),(206.5,233,-14.8),(213,236,-14.5),(223,239.5,-15)];r=[.7,2.7,3,2.5,1.5,.15]
for i in range(len(flame)-1):beam(flame[i],flame[i+1],r[i],r[i+1],'flame',hot,N=13)
for a,b0,r1,r2 in [((200,217,-16),(201,228,-17),.65,1.2),((201,228,-17),(210,235,-16),1.2,.15)]:beam(a,b0,r1,r2,'flame',tip,N=8)
tests=[('candle','candle','apron'),('flame','flame','apron'),('collar','collar','skirt.0')]+[(n,n,'apron') for keys in arms for n in keys]+[(f'skirt.{i}',f'skirt.{i}','apron') for i in range(6)]
def inspect():
 spots=[(182,187),(184,218),(216,181),(222,205),(183,242),(216,246)]
 hits=[first(x,y)*220/240 for x,y in spots];assert min(hits)>17,hits
 wax_hit=first(199,187)*220/240;assert min(hits)-wax_hit>30
 return {'emptyApronProbeDepth':hits,'candleFrontDepth':wax_hit,'waxToBackClearance':min(hits)-wax_hit,'suspendedSleeves':2}

