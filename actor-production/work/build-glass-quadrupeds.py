from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1]
s=(w/'build-sluice.py').read_text(encoding='utf-8-sig').split("exec(compile((w/(actor+'-anatomy.py'")[0].replace('"W,H=(400,600) if actor==\'culvert_bishop\' else (600,400)"',"'W,H=640,427'");exec(compile(s,'quadruped kit','exec'))
paint.name='Glasswood iron grain';pbr.inputs['Metallic'].default_value=.57;pbr.inputs['Roughness'].default_value=.44
bark=mat('Ironwood bark',(.067,.054,.043),.45,.65);cut=mat('Obsidian fracture',(.047,.044,.049),.64,.36);gold=mat('Amber vein',(.174,.1,.046),.59,.43)
stag=actor=='cathedral_stag'
if stag:
 legs=[[(239,263,19),(219,317,25),(201,369,25),(188,399,22)],[(282,261,-17),(272,318,-17),(258,376,-17),(247,408,-22)],[(424,260,25),(426,304,24),(409,355,24),(395,391,20)],[(475,261,-15),(509,307,-17),(505,371,-20),(499,401,-24)]]
else:
 legs=[[(217,212,28),(191,259,30),(145,328,31),(124,364,28)],[(370,213,-27),(344,270,-31),(317,340,-31),(304,380,-35)],[(447,228,30),(439,275,32),(416,326,31),(402,349,26)],[(480,224,-15),(535,266,-15),(554,318,-19),(547,360,-23)]]
cx,cy=(327,235) if stag else (358,186)
bone('trunk',(cx,cy+10,2),(cx+12,cy-15,2));bone('chest',(cx-23,cy,2),(cx-66,cy-5,2),'trunk');bone('croup',(cx+32,cy,5),(cx+77,cy+4,6),'trunk')
keys=[makechain('leg.'+str(i),p,'chest' if i<2 else 'croup') for i,p in enumerate(legs)]
for i,p in enumerate(legs):
 tip=np.array(p[-1]);bone('hoof.'+str(i),tip+[3,-8,2],tip+[-5,1,-3],keys[i][-1])
exec(compile((w/(actor+'-assembly.py')).read_text(encoding='utf-8-sig'),'specimen plan','exec'))
def hoof(j):
 n='hoof.'+str(j);x,y,z=legs[j][-1];wide=(6.8 if stag else 15)*(1.05 if j%2 else .87)
 for side in [-1,1]:
  layers=[(-17,.47,6),(-11,.77,5),(-3,.99,0),(3,1.01,-3)]
  vs=[];fs=[];N=8
  for dep,r,ofs in layers:
   for a in np.arange(N)*math.tau/N:
    vs.append((x+ofs+wide*r*np.cos(a),y+dep+1.1*np.sin(a),z+side*(2.65 if stag else 4.5)+wide*.34*np.sin(a)))
  for l in range(3):
   for i in range(N):fs.append((l*N+i,l*N+(i+1)%N,(l+1)*N+(i+1)%N,(l+1)*N+i))
  fs.extend([tuple(reversed(range(N))),tuple(range(3*N,4*N))]);o=polybody('Cleft glasswood hoof',vs,fs,n)
  for p in o.data.polygons:p.use_smooth=False
for j,(p,ns) in enumerate(zip(legs,keys)):
 for k,(a,b,key) in enumerate(zip(p,p[1:],ns)):
  a=np.array(a);b=np.array(b);t=b-a;r=([6.8,4.6,3.8] if stag else [13.6,8.5,7.4])[k]*(1.12 if j%2 else .84)
  reg('Load bearing wooden limb',[a,a*.81+b*.19,a*.35+b*.65,b],[r*.84,r,r*.55,r*.67],key);joint('Knot of moving wood',a,r*.78,key)
  for h in range(4):
   pts=[]
   for f0 in np.linspace(0,1,15):
    theta=h*math.pi*.5+1.7*f0;pts.append(a+f0*t+[r*np.cos(theta)*.78,0,r*np.sin(theta)*.65])
   tube('Angular ironwood tendon',pts,[.49+r*.13*np.sin(f0*np.pi) for f0 in np.linspace(0,1,15)],bark if h%2 else cut,key,7)
  tests.append((key,'hoof.'+str(j),'hoof.'+str((j+1)%4)))
 hoof(j);tests.append(('hoof.'+str(j),'hoof.'+str(j),'hoof.'+str((j+1)%4)))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'independent poses;',proof)
