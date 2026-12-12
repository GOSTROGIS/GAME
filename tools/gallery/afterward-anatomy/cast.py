"""All coordinates below are normalized to the actual, individual front painting."""
swatches={'hesta_moor':(.54,.57),'cella_under':(.50,.24),'jeth_bow':(.55,.51),'sera_tillow':(.48,.48),'orven_tack':(.73,.30),'mila_thrum':(.49,.60),'davo_keel':(.53,.64),'fara_winn':(.59,.44),'irin_baleen':(.54,.53)}
def hesta():
    bottom=[(50,33,2,8.8,5.3),(51,42,1,13,7.5),(52,58,1,18.6,9),(53,77,2,23.4,12),(53,87,2,24.8,12.5)]
    garment('shared patched skirt',bottom,fields=16,rag=2.2);patchwork(bottom,15)
    boot('Older left ankle',40,86,1,-.8,.97);boot('Younger right ankle',58,85.5,2,1,1.01)
    a=neck('Greater trunk',[(49,37,1),(47,29,0),(43,21,-1),(39,17,-1)],[6.8,7.7,7.3,5.6])
    body('descending upper back',[(48,32,1,6.7,5.4),(45,24,.6,9.1,6.4),(44,17,0,7.9,6.3),(42,13,-.6,6.6,5.2)],'cloth',a)
    n=neck('Greater neck',[(40.4,20,-1),(36,15,-2.7),(33,10,-3.2)],[4.1,3.1,2.8],a)
    head('Mouthless elder',31.6,7.5,-3.4,4.9,5.85,4.0,n,-.36,-.15,False,True,True)
    b=neck('Lesser trunk',[(53,35,1),(58,30,1.3),(62,25,1.2),(67,22,1)],[5.8,6.2,5.1,3.7])
    body('lesser stitched blouse',[(53.5,34,1.2,5.7,5.05),(60,28,1.2,6.7,4.87),(64.2,24,1.1,4.4,4.1)],'cloth',b)
    n2=neck('Lesser neck',[(65,25,1),(68,21,0),(71.5,16.3,-.65)],[3.8,3.0,2.4],b)
    head('Speaking sister',73,15,-.9,4.1,4.8,3.8,n2,.56,-.15,True,True)
    s=sleeve('Shared sleeve',[(60.5,24,-2),(62,22,-3),(60,27,-4)],[3.4,3.7,2.35],b)
    limb('Single writing arm',[(60,26,-4),(56,34,-5.5),(51,41,-7),(44,48,-9.1),(42,54,-10.2)],[2.1,2.0,1.68,1.4,1.1],parent=s,hand=(-.32,1,1),size=1.18)
    for j in range(4):
        y=16+j*3.3;ribbon('cross body bindings',[(35,y,-2),(42,y+4,-5.6),(49,y+5,-4.8),(55,y+4,-2)],[.5,1.35,.94,.28],'cloth',a,.4)
    tassels([(36,17,-.3),(37,20,-1.4),(38,24,-2.3)],14,.41,6.5,a)
    return ['Two separate articulated spines and independently formed faces lean out of one irregular stitched skirt.','The greater face has a sealed lower jaw while the smaller sister has modeled lips. One long articulated writing hand crosses the waist.','The rear painting supplies the crossed linen bindings and reversed skirt panels.']
def cella():
    arch=[(16,38,3),(22,29,4.4),(29,21,5.8),(36,18,6.4),(44,22,5.8),(51,23,5.5),(59,21,6.2),(65,18,6.8),(73,23,5.8),(80,31,4.3),(84,39,3.1)]
    body('fused scapular arch',[(*p,r,r*.81) for p,r in zip(arch,[5.5,7.2,7.3,5.8,5.8,6.8,6.1,5.9,7.1,7.5,6.0])],'skin',n=32)
    for s in [-1,1]:
        side='Left' if s<0 else 'Right';root=(18,35,4) if s<0 else (82,35,4)
        near=[root,(13,42,-.7),(14,51,-3.3),(17,62,-4.8),(21,73,-6.4)] if s<0 else [root,(88,41,-.7),(84,52,-3.6),(80,64,-4.8),(80,71,-6.1)]
        far=[(root[0]+s,root[1],6),(root[0]+s*5.5,45,11),(root[0]+s*7,60,13),(root[0]+s*7,72,14)]
        l=limb(side+' load bearing forearm',near,[5.3,5.5,4.1,2.9,2.38])
        for j in range(5):
            x,y,d=near[-1];offs=(j-2)*1.45;end=(x+offs*2.0+s*1.2,y+5.3+sin(j*pi/4),d-3.2-1.8*sin(j*pi/4))
            line('widely spread knuckles',[(x+offs*.77,y,d),(x+offs*1.4,y+3.6,d-1.1),end,(end[0]+s*.28,end[1]+.45,end[2]-.31)],[1.04,.83,.59,.29],'skin',l,14)
        limb(side+' rear pillar',far,[4.8,4.4,3.5,2.1])
        for a in range(3):
            ax,ay,az=near[1];ribbon('shoulder bandage',[(ax+s*2,ay-6,az),(ax+s*4.8,ay+1,az+1),(ax+s*4.3,ay+15+a*2,az+2),(ax+s*7,ay+29+a*1.5,az+3)],[1.8,2.5,1.4,.25],'cloth',side+' load bearing forearm.proximal',.65)
        for j in range(5):
            pts=[(root[0],35+j*.29,1),(root[0]-s*7,25+j*.45,1),(root[0]-s*16,15+j*.8,2.3),(root[0]-s*23,22+j*.8,2.6)]
            wire(pts,.21,'scar')
    n=neck('Inverted nape',[(51,22,3.4),(52,25,2),(52,29,-.8),(53.5,30,-3.1)],[3.6,3.4,3.1,3])
    head('Suspended witness',53.8,37.7,-5.1,6.2,8.0,5.7,n,.30,.10,True,True,True)
    for j in range(29):
        t=j/28;side=-1 if j%2 else 1;x=53.7+side*(3.4+2.1*t);dd=-3.7+4.6*(t-.5)
        line('loose grey locks',[(x,31+.7*sin(j),dd),(x+side*1.5,38,dd-.4),(x+side*(2+.6*sin(j)),44,dd-.3),(x+side*(1.2+sin(j)),48+2.7*sin(2*j),dd+.4)],[.28,.43,.21,.027],'hair',n,7)
    return ['The overhead structure is a broad fused scapular bridge with lifted bone peaks and four separate load-bearing forearms.','The older face hangs below a recurved neck; individually modeled eyelids, chin, grey locks and separated fingers are visible under the arch.','The reverse painting informs the depth of the knuckles, paired shoulder blades and hanging rags.']
def jeth():
    rows=[(50,46,1,11.5,8.2),(51,54,1,17.5,10.7),(51,65,1,19.5,11.7),(51,79,1,20.8,12.2),(50,85,1,19.8,11.6)]
    garment('soot-stained petticoat',rows,n=70,fields=15,rag=1.75);patchwork(rows,12)
    boot('Stove left',39,82,-.4,-.3,1.3);boot('Stove right',58,81.7,1.7,1.1,1.26)
    body('back behind the kettle',[(49,53,2,11.1,8.1),(48,42,3,15,9),(47,31,2.8,16.4,8.8),(46,21,.7,11.9,6.9),(46,16,0,7.3,5.3)],'cloth')
    n=neck('Smoking throat',[(48,23,-.1),(48,17,-.6),(47,12,-1.75)],[4.6,3.61,3.0]);head('Kettle tender',47.8,7.8,-2.0,5.3,6.0,4.5,n,.42,-.3,True,True,True)
    pot=joint('Breathing cauldron',(49,47,-4),'Body',(54,33,-11))
    body('oblique glazed black kettle',[(53,24,-4,4.1,2.7),(54,26,-6.1,9.5,6.4),(55,31,-7.5,13.3,9.8),(55.9,39,-8.0,14.6,10.5),(55,45,-7,12.5,9.7),(53.8,49.2,-5.8,8.2,6.7)],'vessel',pot,38)
    body('angled breathing spout',[(57,27,-8,2.35,1.95),(58.3,22,-8,1.55,1.51),(60,17,-8.2,1.1,1.1),(61,14.7,-8.3,1.48,1.36)],'vessel',pot)
    ring('spout lip',(61,14.6,-8.3),1.33,.32,1.27,pot,'iron',.23)
    for j in range(5):
        x=45+j*3.3;y=34+(j%2)*3;dd=-16.0-1.55*sin(j*.85)
        wire([(x-1,y+6,dd+.7),(x,y+3.5,dd),(x-.38,y+2.2,dd-.19),(x+1.6,y-.8,dd),(x+2.55,y-1.75,dd+.3)],.079,'ivory',pot)
    for s,pts,rads,fore,hand in [(-1,[(38,20,0),(33,24,-1),(30,31,-3),(29,34,-4)],[5.6,5.5,4.1,3.4],[(29,34,-4),(27,40,-5),(27,47,-5.9),(26,50,-6)],(-.12,1,1)),(1,[(58,22,1),(66,26,0),(71,31,-2),(71,33,-3)],[5.6,5,4,3.2],[(71,33,-3),(71,36,-6),(69,37,-10),(68,37,-11)],(-.5,.83,-1))]:
        w=sleeve('Boiler sleeve'+str(s),pts,rads);limb('Kettle hand'+str(s),fore,[2.9,2.4,1.8,1.2],parent=w,hand=hand,size=1.1)
    wire([(26,50,-6),(24,59,-6.4),(21,74,-6.8),(19.5,88,-7.3)],.46,'leather','Kettle hand-1.distal');pail(19.5,91,-7.3,3.6,'Kettle hand-1.distal')
    for j in range(3):
        x=41+j*3.1;wire([(x,50,-9),(x-1.3,59,-12),(x-.5,62+j,-13)],.14,'iron');oval(x-.5,63.1+j,-13,1.1,1.6,.4,'iron')
    return ['A slanted breathing spout joins the asymmetric glazed vessel instead of sitting on an ordinary torso.','The standing owner raises his chin; one hand rests against the pot and the other takes the long pan handle.','The reverse silhouette carries a full back, wrapped apron, work boots and hanging stove spoons.']
designs={'hesta_moor':hesta,'cella_under':cella,'jeth_bow':jeth}
