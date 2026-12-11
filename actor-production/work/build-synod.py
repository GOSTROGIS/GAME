from pathlib import Path
import sys
w=Path(__file__).resolve().parent;exec(compile((w/'charnel-base.py').read_text(encoding='utf-8-sig'),'charnel-base','exec'))
arch=actor.startswith('arch');vael=actor.startswith('canoness')
if arch:
 torso=[(203,379,4),(201,309,1),(202,229,-4),(204,154,-4),(207,103,-6)];arms={'L':[(150,222,-3),(139,288,-5),(120,362,-8),(116,407,-13)],'R':[(284,221,-3),(299,285,-5),(299,358,-8),(288,410,-14)]};legs={'L':[(172,350,2),(170,463,7),(177,579,10),(132,623,-2)],'R':[(243,345,-4),(252,456,-7),(265,580,-8),(273,636,-12)]}
elif vael:
 torso=[(216,363,2),(217,281,0),(216,220,-4),(217,174,-5),(219,119,-6)];arms={'L':[(169,220,-5),(158,279,-10),(142,352,-11),(141,399,-14)],'R':[(265,219,-5),(274,280,-9),(298,356,-12),(303,398,-13)]};legs={'L':[(192,328,3),(198,456,2),(207,581,2),(210,629,-2)],'R':[(249,329,1),(243,453,1),(230,582,1),(235,624,-3)]}
else:
 torso=[(229,355,2),(232,290,2),(227,209,-3),(222,148,0),(223,75,-3)];arms={'L':[(164,173,-2),(148,248,-4),(120,324,-8),(118,384,-10)],'R':[(277,175,-3),(282,248,-5),(314,326,-8),(328,383,-11)]};legs={'L':[(188,328,1),(198,440,4),(204,544,4),(209,619,-4)],'R':[(250,332,5),(236,439,6),(218,533,5),(211,560,0)]}
for i,n in enumerate(['pelvis','spine','chest','helm']):bone(n,torso[i],torso[i+1],None if i==0 else ['pelvis','spine','chest'][i-1])
for side,p in arms.items():
 for i,n in enumerate(['upper','forearm','hand']):bone(n+'.'+side,p[i],p[i+1],'chest' if i==0 else ['upper','forearm'][i-1]+'.'+side)
for side,p in legs.items():
 for i,n in enumerate(['thigh','shin','foot']):bone(n+'.'+side,p[i],p[i+1],'pelvis' if i==0 else ['thigh','shin'][i-1]+'.'+side)
gold=mat('Aged gold moldings',(.258,.168,.070),.72,.46);edge=mat('Ivory and gilt edge',(.401,.319,.203),.62,.40);iv=mat('Porcelain and white gold',(.60,.51,.376),.42,.40);char=mat('Scorched interior alloy',(.033,.028,.030),.48,.59);glass=mat('Confined daylight behind black glass',(.016,.019,.024),.57,.28)
def import_body():
 import_form('plate',['pelvis','spine','chest','helm']);body=bpy.data.objects['plate'];body.data.materials.append(char)
 for f in body.data.polygons:
  x=220+240*f.center.x;y=650-240*f.center.z;mid=-3+.11*(x-218)+5*np.sin((y-120)/65)
  if f.center.y*240>mid+3:f.material_index=1
 for side in arms:
  for form,groups in [('arm.',['upper','forearm','hand']),('leg.',['thigh','shin','foot'])]:
   import_form(form+side,[n+'.'+side for n in groups]);ob=bpy.data.objects[form+side];ob.data.materials.append(char)
   for f in ob.data.polygons:
    if f.normal.y>.65:f.material_index=1
 for n,t,stay in [('helm','helm','hand.L'),('spine','helm','foot.R'),('upper.L','hand.L','hand.R'),('upper.R','hand.R','hand.L'),('forearm.L','hand.L','hand.R'),('forearm.R','hand.R','hand.L'),('thigh.L','foot.L','foot.R'),('thigh.R','foot.R','foot.L'),('shin.L','foot.L','hand.L'),('shin.R','foot.R','hand.R')]:tests.append((n,t,stay))
def ring(n,path,r,m,bind,S=8):
 pts=path+[path[0]];tube(n,pts,[r]*len(pts),m,bind,S)
def arcpanel(n,outline,front,back,m,bind):
 vs=[pt(x,y,front(x,y)) for x,y in outline]+[pt(x,y,back(x,y)) for x,y in outline];N=len(outline);fs=[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)];o=obj(n,vs,fs,m);skin(o,[[(bind,1)]]*len(vs));return o
def studs(n,points,r,m,bind):
 for x,y,d in points:tube(n,[(x,y,d-.8),(x,y,d),(x,y,d+1.25)],[r*.5,r,r*.65],m,bind,8)
exec(compile((w/('orr-model.py' if arch else 'vael-model.py' if vael else 'halix-model.py')).read_text(encoding='utf-8-sig'),'synod-actor','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
clearance=verify_extra()
(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'clearance':clearance},indent=2));print(len(report),'independent joint checks passed',clearance)
