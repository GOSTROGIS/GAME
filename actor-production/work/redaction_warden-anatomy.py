exec(compile((w/'ashbound-tailor.py').read_text(encoding='utf-8-sig'),'ash tailor','exec'))
bone('brace',(216,306,0),(216,188,0))
for i,s in enumerate((-1,1)):bone(f'half.{i}',(216+s*32,301,0),(216+s*31,127,0),'brace');bone(f'mask.{i}',(216+s*22,115,0),(216+s*21,31,0),f'half.{i}')
arms=[[(147,165,0),(117,252,0),(67,225,-24)],[(294,164,0),(320,243,-1),(341,329,-13)]];legs=[[(173,341,0),(156,475,0),(145,597,-10)],[(262,344,8),(270,478,5),(288,604,-12)]]
A=[makechain(f'arm.{i}',p,f'half.{i}') for i,p in enumerate(arms)];L=[makechain(f'leg.{i}',p,f'half.{i}') for i,p in enumerate(legs)]
bone('staff',(67,226,-27),(68,590,-27),A[0][-1]);setup()
for i,s in enumerate((-1,1)):
 key=f'half.{i}';sec=(-np.pi,-.055) if i==0 else (.055,np.pi);cen=216+s*18
 garment([(cen,108,2,19,15),(cen,122,2,44,29),(cen,150,1,62,34),(cen,234,0,51,33),(cen,314,2,48,31),(cen,421,4,51,34),(cen,518,8,69,37),(cen,549,9,73,39)],key,sec,fold=2.1,number=11,edgewear=24)
 # Flat dark cut faces make the missing body strip legible at oblique angles.
 pts=[(cen,y,d) for y,half in [(126,22),(168,32),(282,30),(421,30),(509,24)] for d in (-half,half)];section_geom(pts,[(j,j+1,j+3,j+2) for j in (0,2,4,6)],key,coal)
 garment([(cen,25,0,2,4),(cen,36,0,11,14),(cen,57,0,16,23),(cen,87,0,13,20),(cen,108,0,15,17)],f'mask.{i}',sec,fold=.9)
 for j in range(2):
  ps=[(216+s*42,111+24*j,0,13,22),(216+s*55,124+20*j,0,29,30),(216+s*67,149+21*j,0,33,32)];garment(ps,key,fold=1.1,edgewear=6)
 fleshlimb(arms[i],A[i],[19,15,9]);hand(np.array(arms[i][-1])+[0,8,0],A[i][-1],1.32)
outfitlegs(legs,L,[21,16,12],18)
for y in (45,142,198,272,345,420):
 for s in (-1,1):
  x=216+s*22;fib('Redaction bracket',[(x+s*3,y-7,-7),(x,y,-9),(x-s*7,y,-10),(x-s*14,y,-10)],[2.3,2.8,3,1.6],'brace',iron,9,3)
 for d in (10,):cyl('Rear bridge',(194,y,d),(237,y,d),2.1,2.1,'brace',iron)
for j in range(3):q=np.array((267+12*j,268+j*7,-28));banded('Clerical cases',q,q+[7,86,2],(6,8),'half.1')
banded('Full length staff',(67,123,-25),(68,601,-26),(3.6,4.1),'staff',iron);banded('Clerical weight',(67,20,-25),(67,124,-25),(12,14),'staff');cyl('Staff ferrule',(68,592,-26),(68,614,-26),4.7,1.1,'staff',iron)
finish_meshes();tests=[(n,n,'brace') for bs in A+L for n in bs]+[(n,n,'brace') for n in ['half.0','half.1','mask.0','mask.1','staff']]
def inspect():
 xx=[212,216,220];yy=[90,165,229,315,378];openings=[first(x,y) is None for y in yy for x in xx];assert sum(openings)>=13,openings
 mv=assay(['half.0'],'half.1');staff=assay(['staff'],'brace');return evidence(dict(throughRays=sum(openings),totalGapRays=len(openings),bracketSwing=mv,independentStaff=staff,staffSpan=float(np.ptp(rest[gs=='staff'][:,2]))))
