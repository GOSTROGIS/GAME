from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1];s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig');s=s[:s.index("exec(compile((w/('razorwing-model.py'")].replace("W,H=(399,600) if moth else (660,440)","W,H=(433,650) if actor.startswith('ribcage') else (650,433)");exec(compile(s,'ossuary-base','exec'))
ivory=mat('Worn bone',(.35,.268,.177),.16,.59);green=mat('Mold-green ligament',(.087,.087,.044),.13,.65);tooth=mat('Chipped tooth ivory',(.51,.43,.297),.21,.50);coal=mat('Charcoal feathers',(.017,.020,.023),.14,.55);gilt=mat('Restrained worn gold',(.31,.19,.065),.68,.53)
def bindjoint(n,p,r,b):
 x,y,d=p;rod(n,[(x,y-r*.8,d),(x,y,d),(x+r*.12,y+r*.92,d)],[r*.43,r,r*.54],green,b,13,.90)
def phalanx(n,a,b,r,bind):
 a=np.array(a);b=np.array(b);pp=[a,a*.93+b*.07,a*.79+b*.21,a*.4+b*.6,a*.16+b*.84,a*.07+b*.93,b];rod(n,pp,[r*.63,r,r*.70,r*.52,r*.65,r*.96,r*.68],paint,bind,12,.94,True)
def shaped(n,path,rads,bind,m=paint):
 return rod(n,path,rads,m,bind,12,.90,m==paint)
exec(compile((w/('screecher-model.py' if actor.startswith('ribcage') else 'millipede-model.py')).read_text(encoding='utf-8-sig'),'ossuary-model','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")]);proof=check();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'independent poses',proof)
