bone('hover',(158,251,6),(155,199,6))
bone('shell',(152,245,4),(157,125,3),'hover')
bone('singer',(158,245,4),(145,146,0),'hover')
bone('throat',(184,241,-12),(210,260,-10),'shell')
bone('note.ray',(192,247,-17),(276,319,-35),'throat')
centers=[(113,58),(234,62),(219,113),(249,163),(277,247),(192,436),(94,385),(229,350),(32,239),(75,300)]
for i,(x,y) in enumerate(centers):bone(f'arc.{i}',(x,y,7),(x+14,y-7,8),'hover')
b.addbones(bones)
fragment('fossil',glass,'shell')
for i in range(10):fragment(f'note.{i}',paint,f'arc.{i}')
# The shadow within the stone is a separate round head, neck, bent arms and bust.
oval('Occluded face',(146,151,5),(11,17,9),iron,'singer')
tube('Neck and shoulder',[(147,162,5),(152,175,5),(165,192,9),(168,222,14)],[6,7,15,11],iron,'singer')
for i,pts in enumerate([[(152,185,6),(147,204,7),(162,225,5)],[(172,185,6),(180,200,6),(169,215,1)]]):
    tube('Folded singer arm',pts,[4.0,3.5,2.3],slate,'singer')
ring('Fossilized throat',(192,246,-15),(8,10),paint,'throat',2.4,3)
for i in range(19):
    angle=2.05+i*.145;rad=28+26*(.5+.5*math.sin(3*i))
    pts=[(192+math.cos(angle)*t,246+math.sin(angle)*t, -16+1.9*math.sin(t/13+i)) for t in [9,14,21,rad]]
    tube('Fracture radiating from the note',pts,[.78,.7,.45,.16],paint,'shell',6)
for j in range(3):
    pts=[(194,249,-14),(220,269+j*.7,-18),(245,290+j,-24),(277,321+j*1.3,-31),(300,343+j,-39)]
    tube('Focused fossil note',pts,[1.1,.95,.75,.54,.22],paint,'note.ray',8)
tests=[(x,x,'singer' if x!='singer' else 'shell',0) for x in ['shell','singer','throat','note.ray',*[f'arc.{i}' for i in range(10)]]]
def verify():return {'openSpaceAroundFossil':open_rays([(x,y) for x in [47,52,61,68] for y in range(94,142,5)]+[(x,y) for x in [242,249] for y in range(209,260,6)],32)}
