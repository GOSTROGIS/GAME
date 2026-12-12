def davo():
    mantle=[(49,36,1,10,6),(48,46,1,13,8),(47,60,1,17.5,10.7),(46,71,1,21,13.4),(46,81,2,26.6,16.2),(47,89.5,2,31.3,19)]
    garment('fused rippling grey foot mantle',mantle,n=92,fields=15,rag=2.35,flare=.14,phase=.4,mat='skin')
    for j in range(3):
        a=[(x,y-j*4.1,d,rx*(1-.033*j),rd*(1-.032*j)) for x,y,d,rx,rd in mantle[2:]]
        garment('concentric mantle lappets',a,n=72,fields=12+j,rag=1.6,flare=.09,phase=j*.8,mat='skin')
    torso=[(49,16,1,4.9,4),(49,22,2,12.8,7.3),(49,27,2,16,8.2),(49.6,34,2,12.2,7.9),(49.3,42,1,11,7.3)]
    garment('salt-encrusted greatcoat',torso,n=58,fields=9,rag=1.0);patchwork(torso,8)
    for j in [-1,1]:
        a=(49+j*5,19,1);b=(49+j*10.4,23.5,-4)
        ribbon('crimson salt shawl',[a,b,(49+j*15,32,-1),(49+j*17.6,45,-.4)],[1.85,3.8,3.4,1.4],'cloth','Body',.7)
    n=neck('Salt shutter neck',[(51,23,1),(51.3,18,0),(52,15.6,-1)],[4.5,3.6,3.2])
    shell=joint('Shutter scallop',(52,16.9,-1),n,(51,4.5,-1))
    oval(51,11.8,-1.3,6.6,7.3,5.6,'shell',shell)
    for s in [-1,1]:
        anchor=(52+s*.5,16.4,-4.9);edge=[anchor,(52+s*4.5,15.2,-5.4),(52+s*8.3,12.8,-4.1),(52+s*10.1,8.9,-1.8),(52+s*9.3,5.4,0),(52+s*6.6,3.45,1.8),(52+s*3.1,2.5,1.9),(52+s*.2,2.0,2.0),(52+s*.6,9.8,-2.9)]
        sheet('hinged shutter',edge,(52+s*4.3,9,-3.85),2.15,shell,'shell',9)
        for j in range(9):
            t=j/8;tip=(52+s*(.42+9.7*sin(t*pi*.55)),2.5+9.1*t*t,1.2-4.9*t)
            line('radiating scallop rib',[anchor,(52+s*(1.2+2.8*t),13.2,-6.2),((tip[0]+52+s*2)*.5,(tip[1]+12)*.5,-5.1),tip],[.61,.52,.42,.12],'shell',shell,12)
    for j,pts,fore,hand in [(-1,[(38,22,2),(33,26,.8),(30,32,0)],[(30,32,0),(27,30,-1),(27,25,-3),(29,22,-3.8)],(.1,-1,1)),(1,[(59,22,1),(65,29,1),(69,38,1)],[(69,38,1),(70,43,0),(70,48,-1)],(-.16,1,-1))]:
        s=sleeve('Saltwork sleeve'+str(j),pts,[5.4,4.5,3.2])
        limb('Salt hand'+str(j),fore,[2.4]+[1.75]*(len(fore)-2)+[.95],parent=s,hand=hand,size=.93)
    stick='Salt hand-1.distal'
    line('salt sickle staff',[(24,88,-3.3),(25,65,-3.2),(27,44,-3.5),(29,22,-4),(29,12,-4),(27,4,-4.1),(24.5,2.5,-4.2),(19,7,-4.3),(17,11.9,-4.4)],[.65,.79,.82,.8,.8,.72,.88,.59,.042],'leather',stick,15)
    wire([(48,36,-6.4),(48,40,-9),(47.7,43,-9.5)],.27,'iron')
    body('amber lantern',[(48,41.5,-9,1.3,1.2),(48,44,-10,2.3,2),(48,49,-10,2.2,2),(48,51,-10,1.45,1.4)],'vessel')
    for j in range(8):
        a=TAU*j/8;wire([(48+1.7*cos(a),43,-10+1.5*sin(a)),(48+2.4*cos(a),46,-10+2.1*sin(a)),(48+1.9*cos(a),50,-10+1.8*sin(a))],.17,'iron')
    return ['The shutters meet where a face should be. Each convex shell half has nine radiating ribs, a deep hinge and scalloped edge.','Three layers of undulating flesh make a single broad foot mantle. Rear layers continue into the model’s back.','The modeled sickle staff, coat and caged waist lantern follow the salt warden’s fieldward silhouette.']
def fara():
    garment('inner sheet dress',[(49,22,1,6.4,4.2),(50,33,1,9.0,5.6),(51,46,1,9.7,6.6),(52,63,1,13.5,7.9),(52,82,1,16,9.5),(51,89,1,16,9.5)],fields=14,rag=2.5)
    for j,x in enumerate([44,52]):boot('Pilgrim ankle'+str(j),x,82,1+j*2,.1,1.18)
    n=neck('Filament throat',[(48,25,1),(48,18,-.5),(48,13,-1.6)],[3.88,3.15,2.44])
    h=head('Filament seer',49,8.8,-1.9,4.4,5,4.1,n,.64)
    for j in [0,1]:
        thead=(51.1+j*.9,8.5+j*.65,-4+j)
        w=joint('Sensing filament'+str(j),thead,h,(68,6+j*1.6,-6+j*2))
        p=[thead,(57,4.8+j*3,-5+j*2),(64,2.2+j*5.1,-6+j*2),(69,3.7+j*2.9,-6.3+j*2),(76-j*3,3.3+j*4.6,-5.8+j*2),(82-j*7,4.2+j*5.2,-4.4+j*2),(84-j*9,6.3+j*5.8,-3.8+j*2)]
        line('tapered tactile filament',p,[.37,.32,.28,.23,.19,.15,.11],'skin',w,12)
        tip=p[-1];oval(*tip,.26,.34,.25,'wick',w)
    for s in [-1,1]:
        shoulder=(47+s*2,20,1.7+s*.9);wing=joint('Folded shroud'+str(s),shoulder,'Body',(48+s*18,52,2+s*1.5))
        hull=([(46,19,2),(38,23,3),(28,31,5),(16,44,8),(13,63,9),(14,78,8),(19,88,6),(29,90,4),(37,83,-1),(44,65,-3),(48,43,-2),(49,27,-1)] if s<0 else [(51,20,2),(60,24,4),(68,31,5),(74,43,9),(75,57,10),(73,72,8),(68,83,6),(66,88,5),(59,79,0),(54,59,-2),(50,39,-1)])
        sheet('deep folded blanket wing',hull,(30 if s<0 else 64,48,2.1),4.0,wing,'cloth',10)
        for j in range(4):
            v=j/3;ex=(16+12*v if s<0 else 72-6*v);ey=72+13*v;dd=-.5+v
            edges=[shoulder,(shoulder[0]+s*5,25,-2),(shoulder[0]+s*12,32,-4),(ex+s*2,48+4*v,dd-2),(ex+s*2.4,61+5*v,dd-.7),(ex,ey,dd),(ex-s*4,ey-3,dd),(ex-s*5.6,ey-14,-.9),(shoulder[0]+s*4,37,-2)]
            middle=((shoulder[0]+ex)*.5,44+1.3*j,-3.6-j*.2);sheet('overlapping veined wing lobe',edges,middle,.5,wing,'cloth',5)
            wire([shoulder,(middle[0],middle[1],middle[2]-.68),(ex,ey,dd)],.16,'scar',wing)
    return ['Two long, independently poseable sensing filaments emerge from the eyeless face and follow the curved lines in the concept.','Folded shoulder wings form continuous deep envelopes around her body. Four superposed, veined lobes change their outline from the side and rear.','A separate underdress and visible feet remain within the wings.']
def irin():
    cloak=[(50,26,2,9.4,6.0),(49.7,34,1.8,11.4,6.6),(49,48,2,11.2,7.4),(49,62,1,14.3,8.5),(50,76,1,16.9,10.0),(51,85,1,17,10.4)]
    garment('stained water-carrier coat',cloak,fields=15,rag=1.9);patchwork(cloak,12)
    boot('Silt left',41,83,0,-.3,1.29);boot('Silt right',55,82,2,1.42,1.26)
    n=neck('Filter nape',[(49,26,1),(48,21,1),(47,14,-.5),(48,9,-1.5)],[5.15,4.6,3.9,3.35])
    h=head('Water carrier',50,5.3,-2.4,5.3,5.3,4.2,n,.35,-.17,False,True,True)
    bowl=joint('Chest trough',(51,32,-1),'Body',(60,26,-8))
    body('deep chest basin',[(51,22,-1,6.5,4),(54,24,-3,11.8,6.2),(57,27,-4.9,13.2,8.2),(57,31,-4,12.5,7.6),(55,35,-3,10.1,6.8),(52,38,-.6,6,4.8)],'leather',bowl,36)
    rim=[]
    for j in range(63):
        a=TAU*j/62;rim.append((57+13*cos(a),26+3.0*sin(a)+1.4*cos(a),-5+8.6*sin(a)))
    wire(rim,.56,'bone',bowl)
    for j in range(24):
        t=j/23;u=2*t-1;x=51.4+4.5*u;y=7.6+.7*cos(u*pi);z=-2.45-3.7*math.sqrt(max(0,1-u*u))
        endx=57+12.4*u;endy=27.0+2.25*sqrtpos(1-u*u)+1.15*u;endd=-5-8.3*sqrtpos(1-u*u)
        pp=[(x,y,z),(x+1.3,12.1+.5*u,z-.45),(x+(endx-x)*.43,19.1+.77*u,(z+endd)*.49),(x+(endx-x)*.80,24.4+1.31*u,endd+.39),(endx,endy,endd)]
        line('ivory baleen reed',pp,[.26,.26,.22,.17,.093],'ivory',h,9)
    for s in [-1,1]:
        x=48+s*12
        pp=[(x,22,1),(x+s*4,30,1),(x+s*6,38,0),(x+s*7,40,-1)]
        ww=sleeve('Carrier sleeve'+str(s),pp,[4.5,4.0,3.0,2.65])
        end=(24.4,51,-4) if s<0 else (75.2,50.9,-3.3)
        a=limb('Bucket wrist'+str(s),[pp[-1],(pp[-1][0]+s*2.2,45,-2.1),end],[2.44,1.85,1.05],parent=ww,hand=(s*.12,1,1),size=.96)
        pail(end[0],62,end[2],5.1,a)
        for j in range(5):
            x=end[0]-2+j*.98
            wire([(x,68.6,end[2]-.3),(x-.1,70.5+j*.45,end[2]-.4)],.078,'tear',a)
    pail(39.9,43,-8.2,4.24,'Body')
    return ['Twenty-four separate ivory filtering reeds arch from the lower face towards the rim of a projecting chest trough.','The oval rim curves back into the sternum; the suspended comb and chest basin have different controls.','Both hands close around field pails. A smaller can, stitched water-carrier coat and leather boots complete the rear silhouette.']
def sqrtpos(v):return math.sqrt(max(0,v))
designs.update(davo_keel=davo,fara_winn=fara,irin_baleen=irin)
