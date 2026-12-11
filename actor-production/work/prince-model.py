bone('pelvis',(229,376,7),(226,296,1));bone('spine',(226,296,1),(228,197,-3),'pelvis');bone('mantle',(228,197,-3),(225,126,3),'spine');bone('halo',(224,127,20),(225,22,27),'mantle')
for s,arm in [('L',[(163,220,1),(135,294,-2),(127,350,-6),(136,395,-12)]),('R',[(276,240,8),(299,301,6),(323,349,2),(327,392,-5)])]:
 for i,n in enumerate(['upper','forearm','hand']):bone(n+'.'+s,arm[i],arm[i+1],'spine' if i==0 else ['upper','forearm'][i-1]+'.'+s)
for side,xs in [('L',[196,177,145,93]),('R',[258,273,295,348])]:
 pts=[(xs[0],332,4),(xs[1],433,4),(xs[2],536,7),(xs[3],605,20)]
 for i,n in enumerate(['robe','fold','train']):bone(n+'.'+side,pts[i],pts[i+1],'pelvis' if i==0 else ['robe','fold'][i-1]+'.'+side)
for side,x in [('L',185),('R',267)]:bone('ankle.'+side,(x,534,0),(x+(-4 if side=='L' else 12),637,-3),'pelvis')
# The thirteenth collar is the small throat between the outer two middle port collars.
throats=[
 [(209,161,8),(185,151,4),(160,132,1),(150,107,-1),(156,83,-12),(160,72,-24)],
 [(243,159,8),(265,143,11),(278,122,7),(286,96,-2),(289,82,-14),(292,72,-25)],
 [(198,173,8),(171,169,6),(146,157,7),(128,143,-2),(115,129,-16),(107,119,-29)],
 [(257,175,9),(279,164,8),(297,155,4),(312,140,-3),(318,129,-13),(323,121,-29)],
 [(180,189,4),(156,204,3),(136,207,-1),(116,200,-4),(100,184,-13),(93,175,-34)],
 [(266,187,3),(287,202,7),(307,200,6),(321,191,-2),(333,182,-17),(340,174,-31)],
 [(184,205,9),(170,219,8),(149,234,10),(132,242,3),(116,243,-12),(106,242,-30)],
 [(271,214,8),(289,232,10),(310,242,6),(328,242,1),(343,236,-10),(351,233,-32)],
 [(193,179,-1),(197,186,-8),(201,196,-13),(207,203,-19),(214,205,-26),(220,206,-41)],
 [(262,180,0),(266,188,-8),(270,202,-13),(271,211,-17),(277,215,-34),(279,215,-47)],
 [(195,225,0),(198,241,-5),(199,253,-10),(204,259,-18),(214,255,-29),(221,253,-46)],
 [(267,251,1),(265,265,-2),(270,277,-8),(278,279,-15),(286,277,-27),(291,274,-44)],
 [(178,176,13),(170,178,11),(160,182,13),(154,189,7),(146,190,-5),(145,188,-20)]]
for i,p in enumerate(throats,1):
 bone('collar.'+str(i),p[0],p[3],'mantle');bone('mouth.'+str(i),p[3],p[-1],'collar.'+str(i))
setup()
import_form('regalia',['pelvis','spine','mantle','robe.L','fold.L','train.L','robe.R','fold.R','train.R','ankle.L','ankle.R'])
for side in ['L','R']:import_form('arm.'+side,[n+'.'+side for n in ['upper','forearm','hand']])
# The halo is a solid curved extrusion with a visible break at twelve o'clock and no end cap spanning it.
halo=mat('Matte black voting circle',(.016,.017,.021),.32,.65);vs=[];fs=[]
for t in np.linspace(-math.pi/2+.11,1.5*math.pi-.11,120):
 x,y=224+53*math.cos(t),71+53*math.sin(t)
 for rad,d in [(-3.6,18),(3.6,18),(3.6,23),(-3.6,23)]:vs.append(pt(x+rad*math.cos(t),y+rad*math.sin(t),d))
for i in range(119):
 for j in range(4):fs.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
fs.extend([(3,2,1,0),(476,477,478,479)]);o=obj('Single broken voting circle',vs,fs,halo);skin(o,[[('halo',1)]]*len(vs))
for i,original in enumerate(throats,1):
 collar='collar.'+str(i);mouth='mouth.'+str(i);p=np.array(original,dtype=float);small=i==13;radius=(7.5 if small else 10 if i in [9,10] else 12.1)
 # Neck stops at the back of the bell, avoiding closed geometry across the aperture.
 path=spline(p[:-1]);t=np.linspace(0,1,len(path));blend=np.clip((t-.55)/.24,0,1);weights=[[(collar,1-z),(mouth,z)] for z in blend]
 rad=radius*(.78+.27*np.sin(1.3*np.pi*t)**2+.18*np.sin(14*t)**4)
 tube('Jointed neck '+str(i),path,rad,paint,weights,16,.92,True)
 for k in [int(len(path)*f) for f in [.25,.47,.72,.90]]:
  segment=path[k-1:k+2];tube('Collar segment band',segment,[rad[k]*1.02,rad[k]*1.065,rad[k]*1.025],shell,weights[k-1:k+2],16,.94)
 throat=pt(*p[-1]);ax=(throat-pt(*p[-2])).normalized();u=ax.cross(Vector((0,0,1))).normalized();v=ax.cross(u).normalized()
 vs=[];fs=[];slots=[];N=40
 # Large wet rolled lip leads into a narrowing, recessed bore. The rear plug sits deep within the throat.
 profile=[(-17,.64),(-12,.79),(-7,.90),(-3,.98),(0,1.0),(1.15,.93),(.7,.82),(-1.5,.74),(-5,.69),(-10,.55),(-13,.42)]
 for j,(d,r) in enumerate(profile):
  for k in range(N):
   a=k*math.tau/N;wr=1+.035*math.cos(12*a+i)*(.3 if j<5 else 1);vs.append(throat+(ax*d+(u*math.cos(a)+v*math.sin(a))*float(radius*r*wr))/240)
 for j in range(len(profile)-1):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k));slots.append(0 if j<4 else 1 if j<7 else 2 if j<9 else 3)
 fs.append(tuple(range((len(profile)-1)*N,len(profile)*N)));slots.append(3)
 o=obj('Open vocal aperture '+str(i),vs,fs,paint);uv(o)
 for m in [ivory,flesh,crevice]:o.data.materials.append(m)
 for f,slot in zip(o.data.polygons,slots):f.material_index=slot
 skin(o,[[(mouth,1)]]*len(vs))
 for k in range(16):
  a=k*math.tau/16+i*.36;direction=u*math.cos(a)+v*math.sin(a)
  # Small calcified folds alternate bright ridges around the dark bore.
  path=[throat+(direction*float(rr*radius)+ax*float(dd))/240 for dd,rr in [(.8,.93),(1.55,.858),(-.56,.79),(-3,.72)]]
  src=[(220+c.x*240,650-c.z*240,c.y*240) for c in path];tube('Nacre throat ruga',src,[.55,.67,.52,.20],ivory,mouth,6)
 tests.append((mouth,mouth,'halo'))
for n,target,still in [('collar.1','mouth.1','mouth.2'),('collar.2','mouth.2','mouth.1'),('halo','halo','mouth.1'),('upper.L','hand.L','hand.R'),('upper.R','hand.R','hand.L'),('robe.L','train.L','robe.R'),('robe.R','train.R','robe.L'),('ankle.L','ankle.L','ankle.R'),('ankle.R','ankle.R','ankle.L')]:tests.append((n,target,still))
