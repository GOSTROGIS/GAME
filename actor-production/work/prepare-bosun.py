from pathlib import Path
w=Path(__file__).resolve().parent
s=(w/'build-gutter.py').read_text(encoding='utf-8-sig')
s=s.replace('gutter_double','quarantine_bosun').replace("source=w/'GAME/assets/bestiary/forms/black-sluice/gutter-double-v3.png'","source=out/'suit.png'").replace("return 6*np.sin((y-100)/75)+.09*(x-212)-8*np.exp(-((x-210)/30)**2-((y-518)/38)**2)","return .09*(x-242)+4*np.sin((y-20)/90)+16*np.exp(-((x-275)/29)**2-((y-537)/70)**2)-12*np.exp(-((x-169)/34)**2-((y-604)/70)**2)")
s=s.replace('Wet sluice skin','Encrusted oilskin and mail').replace("'Gutter Double'","'Quarantine Bosun'").replace('Suspended inverted double','Salvage suit and tackle').replace('Articulated wet skin','Diving suit and gauntlets').replace('/427,1-(560-220*co.z)/640','/453,1-(560-220*co.z)/680').replace('Suspension joints','Diving suit joints').replace("mod.ratio=.18","mod.ratio=.215")
a=s.index("bone('hanger'");b=s.index("bpy.ops.object.mode_set(mode='OBJECT')",a)
s=s[:a]+"""segments=[('pelvis',(245,373),(241,321),None),('spine',(241,321),(241,239),'pelvis'),('chest',(241,239),(239,162),'spine'),('helmet',(240,156),(242,64),'chest')]
for side,coords in [('L',[(190,174),(151,213),(112,227),(93,217)]),('R',[(303,164),(349,241),(372,317),(366,344)]),('lower',[(293,350),(325,393),(333,446),(333,473)])]:
 for i,n in enumerate(['upper','forearm','hand']):segments.append((n+'.'+side,coords[i],coords[i+1],('chest' if side!='lower' else 'pelvis') if i==0 else ['upper','forearm'][i-1]+'.'+side))
for side,coords in [('L',[(218,382),(212,463),(173,577),(146,630)]),('R',[(271,375),(277,466),(291,549),(258,593)])]:
 for i,n in enumerate(['thigh','calf','boot']):segments.append((n+'.'+side,coords[i],coords[i+1],'pelvis' if i==0 else ['thigh','calf'][i-1]+'.'+side))
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
centerwheel=pt(246,290,-52);axis=Vector((-.53,-.84,-.11)).normalized()
bone('wheel',centerwheel,centerwheel+axis*.25,'spine')
bone('gaff',pt(102,223,-17),pt(79,152,-14),'hand.L')
bone('hoop',pt(235,381,10),pt(231,477,9),'pelvis')
bone('anchor',pt(224,593,5),pt(224,651,8),'hoop')
"""+s[b:]
s=s[:s.index('def rail')]
(w/'build-bosun.py').write_text(s)
