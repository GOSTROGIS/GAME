from pathlib import Path
w=Path(__file__).resolve().parent;s=(w/'build-gutter.py').read_text(encoding='utf-8-sig')
s=s.replace('gutter_double','breathless_note').replace("source=w/'GAME/assets/bestiary/forms/black-sluice/gutter-double-v3.png'","source=out/'membrane.png'").replace("return 6*np.sin((y-100)/75)+.09*(x-212)-8*np.exp(-((x-210)/30)**2-((y-518)/38)**2)","return 7*np.sin((y-20)/66)+.25*(x-190)+10*np.sin((x-152)/31)*np.sin((y-20)/75)-12*np.exp(-((x-289)/35)**2-((y-291)/44)**2)+12*np.exp(-((x-232)/35)**2-((y-562)/47)**2)")
s=s.replace('Wet sluice skin','Violet resonance membrane').replace("'Gutter Double'","'Breathless Note'").replace('Suspended inverted double','Aperture and curving resonant lobes').replace('Articulated wet skin','Perforated overtone membrane').replace('Suspension joints','Note articulation').replace("mod.ratio=.18","mod.ratio=.29")
s=s.replace('steel=mat(', """bodymat.surface_render_method='DITHERED';nt.links.new(node.outputs['Alpha'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
steel=mat(""")
a=s.index("bone('hanger'");b=s.index("bpy.ops.object.mode_set(mode='OBJECT')",a)
s=s[:a]+"""segments=[('throat',(166,236),(188,290),None),('crest.L',(162,225),(117,180),'throat'),('crown',(165,140),(159,62),'crest.L'),('crest.R',(183,87),(242,107),'crown'),('crest.tip',(242,107),(251,171),'crest.R'),('lip.L',(168,248),(173,359),'throat'),('lip.R',(175,247),(222,353),'throat'),('wing',(215,265),(290,287),'throat'),('vibrissa',(276,333),(330,345),'wing'),('fold',(178,390),(193,446),'throat'),('fin',(199,446),(307,428),'fold'),('tail',(191,468),(191,529),'fold'),('tail.tip',(191,529),(239,583),'tail')]
for n,a,b,parent in segments:bone(n,at(*a),at(*b),parent)
"""+s[b:];s=s[:s.index('def rail')]
s=s.replace('scores=np.exp',"""# Localize corner controls on either side of the actual central aperture.
for j,(n,*_) in enumerate(segments):
 x,y=xy.T
 if n.startswith('lip'):dist[j]+=np.maximum(0,250-y)*2+np.maximum(0,y-390)*.7
 if n.startswith('crest'):dist[j]+=np.maximum(0,y-230)*1.6
 if n=='wing':dist[j]+=np.maximum(0,252-x)*.85
 if n=='vibrissa':dist[j]+=np.maximum(0,307-x)*.9
scores=np.exp""")
(w/'build-note.py').write_text(s)
