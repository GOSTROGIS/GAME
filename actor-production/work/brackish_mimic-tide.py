arms=[[(110,116,5),(95,148,7),(76,181,0),(54,228,-7)],[(195,118,8),(211,150,6),(237,186,-3),(250,232,-8)]]
legs=[[(149,218,5),(142,277,4),(144,320,-4),(186,407,-13)],[(167,220,25),(167,273,32),(165,330,38),(172,390,36)]]
skeleton((157,213,6),(157,172,4),(158,91,2),arms,legs,'true.shadow')
joint('false.shore',(119,398,-7),(157,394,-7),'true.shadow')
joint('skin.tide',(161,169,-16),(148,124,-13),'back');b.addbones(bones)
swatch=(151,161,6,21)
organic('The coast on its back',[(157,88,4),(153,107,4),(157,129,2),(157,159,2),(159,184,4),(162,208,6)],[(13,10),(35,17),(38,23),(30,21),(27,16),(31,18)],'back',(152,152,12,19),flute=.035)
organic('Low waist of the mire skin',[(162,195,6),(161,218,6),(156,235,9)],[(25,13),(34,19),(25,15)],'hips')
organic('Crest seen from behind',[(159,23,2),(163,40,2),(162,63,4),(158,83,5),(159,99,4)],[(1,1),(9,8),(15,12),(19,15),(9,8)],'skull',(157,62,5,13))
# Eyes sit on the far side of the crest; the decoy presents the borrowed coast to the observer.
for j in [-1,1]:
    q=np.array([158+10*j,72,16]);ell('Eye beneath the far brow',q,(3.8,3.3,2.9),eye,'skull')
    for i in range(7):
        p=(160+j*(9+i*.6),41+i*6,rng.uniform(-2,6))
        branching(p,rng.uniform(8,16),j,'skull')
bodyparts(arms,legs,[[(12,10),(11,10),(9,8),(5.8,5.4)],[(12,11),(11,10),(8.5,8),(6.3,5.4)]],[[(16,13),(14,12),(11,10),(8,6)],[(13,12),(11,10),(9,7),(6.5,6)]])
for i,s in enumerate(['L','R']):
    q=np.array(arms[i][-1]);sg=-1 if i==0 else 1
    palm=q+[sg*1.5,14,-1];ell('Amphibian palm',palm,(7.6,13.5,4.6),scale,'palm.'+s)
    tips=[palm+[sg*(j-1.5)*3.7,24+5*math.sin(j),-2-j*.55] for j in range(4)]
    membrane('Web of hanging fingers',palm+[0,4,-1],tips,'palm.'+s)
    q=np.array(arms[i][0]);fin('Pointed shoulder carapace',q+[0,-9,0],q+[sg*16,31,4],12,6,'upper.'+s)
    shell_studs(q+[sg,1,-9],'upper.'+s)
    for j in range(9):
        q=np.array(arms[i][1])+[2*sg,j*2,1];fin('Trailing brine fringe',q,q+[sg*rng.uniform(2,9),rng.uniform(18,38),1],1.7,1,'fore.'+s)
mantle((162,205,8),29,17,97,'hips',26)
membrane('Spread web of the near foot',(187,402,-13),[(182,468,-32),(208,456,-33),(225,467,-24),(237,452,-20),(256,453,-12)],'foot.L')
membrane('Foreshortened far web',(172,388,35),[(134,445,23),(148,439,17),(161,430,16),(172,423,18)],'foot.R')
coast=b.mat('False silver-gray shore',(.10,.132,.135),.30,.54)
deepcoast=b.mat('Reflected wet silt',(.039,.053,.056),.16,.66)
for i in range(3):
    P=np.array([(17,377+i*5,-2),(112,389+i*4,-6),(161,374+i*5,-4)] if i<2 else [(16,392,0),(114,399,-7),(188,423,-12)])
    V=[];F=[]
    for j in range(21):
        t=j/20;q=interp(P,t);delta=(1+2.8*math.sin(math.pi*t))*(1 if i<2 else 1.8)
        V.extend([q+[0,-delta,2],q+[0,delta,-1]])
        if j:F.append((2*j-2,2*j,2*j+1,2*j-1))
    put('Broken reflection along the shore',V,F,deepcoast if i!=1 else coast,'false.shore')
# A moving wet tidemark follows the raised line on the creature's skin.
for j in range(4):
    points=[(145+47*t+.9*math.sin(17*t+j),104+93*t+1.5*j,-11-10*math.sin(t*math.pi)) for t in np.linspace(0,1,30)]
    filament('Traveling tide line',points,.22+.06*j,'skin.tide',coast)
ell('Stationary silt under the cast shadow',(165,442,27),(35,1.1,17),deepcoast,'true.shadow')

# Overlapping shell plates protect the upper arm while leaving the elbow free.
for i,s in enumerate(['L','R']):
    q=np.array(arms[i][0]);sg=1 if i else -1
    for j in range(6):
        fin('Barnacled mantle scale',q+[sg*(2+j),-8+j*2,-3-j],q+[sg*(14+2*j),14+3*j,-5+j],9.0-.55*j,4.5,'upper.'+s,(104,117,8,15))
