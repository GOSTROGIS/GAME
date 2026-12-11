from pathlib import Path
w=Path(__file__).resolve().parent
s=(w/'build-gutter.py').read_text(encoding='utf-8-sig')
s=s.replace('gutter_double','upstream_widow').replace("source=w/'GAME/assets/bestiary/forms/black-sluice/gutter-double-v3.png'","source=out/'veil-paint.png'").replace("return 6*np.sin((y-100)/75)+.09*(x-212)-8*np.exp(-((x-210)/30)**2-((y-518)/38)**2)","return .09*(x-201)+8*np.sin((y-70)/85)+15*np.sin((x-155)/22)*np.clip((y-274)/95,0,1)-7*np.exp(-((x-201)/28)**2-((y-111)/32)**2)")
s=s.replace("steel=mat(", """bodymat.surface_render_method='DITHERED';nt.links.new(node.outputs['Alpha'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
steel=mat(""").replace('Gutter Double','Upstream Widow').replace('Suspended inverted double','Trailing veil and mantle')
s=s[:s.index("bone('hanger'")]+"""bone('pelvis',at(198,311),at(194,264))
segments=[('spine',(195,278),(193,206),'pelvis'),('chest',(193,217),(205,170),'spine'),('mask',(201,164),(199,102),'chest'),('veil.inner',(211,104),(275,106),'mask'),('veil.outer',(275,106),(354,79),'veil.inner'),('mouth.loop',(181,132),(85,150),'mask')]
for side,coords in [('L',[(174,199),(150,263),(97,302),(60,321)]),('R',[(225,189),(249,252),(275,298),(296,324)])]:
 for i,s in enumerate(['upper','forearm','fingers']):segments.append((s+'.'+side,coords[i],coords[i+1],('chest' if i==0 else ['upper','forearm'][i-1]+'.'+side)))
for side,coords in [('L',[(172,310),(155,412),(135,539),(146,569)]),('R',[(208,311),(236,414),(305,517),(304,572)]),('train',[(246,316),(306,393),(358,478),(349,536)])]:
 for i,s in enumerate(['mantle','fold','hem']):segments.append((s+'.'+side,coords[i],coords[i+1],('pelvis' if i==0 else ['mantle','fold'][i-1]+'.'+side)))
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
""" +s[s.index("bpy.ops.object.mode_set(mode='OBJECT')"):]
s=s.replace('mod.ratio=.18','mod.ratio=.20').replace('Articulated wet skin','Woven veil and widow').replace('Wet sluice skin','Lacquered funeral silk').replace('Suspension joints','Widow articulation')
a=s.index('scores=np.exp'); b=s.index('def rod(',a)
s=s[:a]+"""dist=np.array(dist).T
for j,(n,*_) in enumerate(segments):
 x,y=xy.T
 # The veil sweeps from the skull, the drips follow the hands while the robe moves from the hips.
 if n.startswith('veil'):dist[:,j]+=np.maximum(0,y-(167+.36*(x-216)))*1.75
 if n.startswith(('upper','forearm','fingers')):dist[:,j]+=np.maximum(0,y-340)*2.4+np.maximum(0,155-y)*2
 if n=='mouth.loop':dist[:,j]+=np.maximum(0,x-174)*1.2+np.maximum(0,y-174)*3
scores=np.exp(-(dist-dist.min(1)[:,None])/6);kept=np.argsort(scores,axis=1)[:,-4:];skin(ob,[[(segments[j][0],r[j]/sum(r[ks])) for j in ks] for r,ks in zip(scores,kept)])
"""+s[b:]
a=s.index('def rail');b=s.index('bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene',a)
s=s[:a]+"""# Each splayed veil strand has a distinct arc in front/back as well as a visible tapered end.
def strand(n,path,r,depth,controls):
 coords=[];weights=[];width=[]
 for i in range(49):
  t=i/48;pos=t*(len(path)-1);k=min(int(pos),len(path)-2);p=np.array(path[k])*(1-pos+k)+np.array(path[k+1])*(pos-k)
  x,y=p;coords.append(pt(x,y,center(x,y)+depth*math.sin(t*math.pi)+2.1*math.sin(t*10)))
  f=t*(len(controls)-1);a=min(int(f),len(controls)-2);weights.append([(controls[a],1-f+a),(controls[a+1],f-a)]);width.append(r*(.24+.76*math.sin(math.pi*(t+.07)/1.15)**.6))
 rod(n,coords,width,thread,weights,8)
ends=[(308,28),(358,25),(377,59),(352,103),(378,123),(366,164),(345,197),(381,209)]
for i,(x,y) in enumerate(ends):
 path=[(208,92+i*4),(229,89+i*5),(258,81+i*8),(288,66+i*12),(x-24,y+17),(x,y)]
 strand('Trailing veil thread',path,.67+i%3*.13,(-1)**i*(6+i*2),['mask','veil.inner','veil.outer'])
for side,x,y in [('L',63,323),('L',80,318),('R',282,326),('R',295,324)]:
 b='fingers.'+side;length=53 if x%2 else 98
 rod1('Wet finger cord',[at(x,y),at(x+.5,y+length-3),at(x,y+length),at(x,y+length+1)],[.53,.46,.95,.16],thread,b)
dest=out/'upstream-widow-authored.glb';bpy.ops.export_scene.gltf(filepath=str(dest),export_animations=False)
"""+s[b:]
a=s.index('for n,target,stay in');b=s.index(' delta=np.linalg',a)
s=s[:a]+"""for n,target,stay in [('veil.inner','veil.outer','mouth.loop'),('veil.outer','veil.outer','mask'),('mouth.loop','mouth.loop','veil.outer'),('mask','mouth.loop','hem.L'),('upper.L','fingers.L','fingers.R'),('upper.R','fingers.R','fingers.L'),('mantle.L','hem.L','hem.R'),('mantle.R','hem.R','hem.L'),('mantle.train','hem.train','mask')]:
 bone=rig.pose.bones[n];bone.rotation_mode='XYZ';bone.rotation_euler.x=.4
"""+s[b:]
s=s.replace('suspension-pose-review','veil-pose-review').replace('Validated 4 independent strings, 4 limb chains and inverted head.','Validated nine isolated mask, veil, mouth, limb and fold controls.')
(w/'build-widow.py').write_text(s,encoding='utf-8')
