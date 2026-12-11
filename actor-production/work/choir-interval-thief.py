# Two hinged mouths hover at a fixed interval. The outer crescents move separately.
bone('interval',(239,169,0),(239,130,0))
arcs=[(25,93),(179,49),(310,81),(444,126),(452,216),(299,257),(191,255),(56,257)]
for i,(x,y) in enumerate(arcs):bone(f'rest.{i}',(x,y,5),(x+12,y+9,5),'interval')
for side,hinge,mid,off in [('left',178,113,0),('right',300,368,253)]:
    for part,y in [('upper',119),('lower',212),('voice',183)]:
        bone(part+'.'+side,(hinge,165,-6),(mid,y,-14),'interval')
    bone('seal.'+side,(hinge,165,-6),(207 if side=='left' else 270,165,-4),'interval')
b.addbones(bones)
for i in range(8):fragment(f'rest.{i}',paint,f'rest.{i}')
for side,hinge,mid,stamp in [('left',178,113,210),('right',300,368,273)]:
    for part in ['upper','lower']:fragment(part+'.'+side,paint,part+'.'+side)
    ring('Inner voice aperture',(mid,183,3),(18.5,16.4),paint,'voice.'+side,4.7,2.5)
    s=1 if side=='left' else -1
    tube('Palatal ridge',[(hinge,164,-5),(hinge+13*s,164,-3),(stamp,164,-2)],[3.8,4.8,5.5],paint,'seal.'+side)
    oval('Stone interval marker',(stamp,164,-2),(8.8,19.7,8.0),paint,'seal.'+side)
    for j in range(4):
        p=(stamp-s*4.8,152+j*6,-6.5)
        tube('Incised wedge',[p,(p[0]+s*4,p[1]+1,-9.0),(p[0]+s*7,p[1]+5,-7.9)],[.47,.6,.25],bronze,'seal.'+side,6)
    # The mouth turns inward in depth at both corners.
    outer=39 if side=='left' else 428
    for upper in [True,False]:
        part=('upper' if upper else 'lower')+'.'+side
        tube('Mouth commissure',[(outer,169,-7),(outer+s*1.3,169,1),(outer+s*6,169,6)],[2,2.4,1],paint,part)
    still='lower.'+('right' if side=='left' else 'left')
    tests.extend([(n+'.'+side,n+'.'+side,still,0) for n in ['upper','lower','voice','seal']])
tests.extend([(f'rest.{i}',f'rest.{i}','lower.left',0) for i in range(8)])
def verify():
    return {'openIntervalSamples':open_rays([(x,y) for x in range(226,258,5) for y in range(143,190,5)],66),
            'openMouthSamples':open_rays([(x,y) for x in [109,112,115,365,369,372] for y in [178,182,186]],18)}
