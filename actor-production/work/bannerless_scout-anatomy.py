exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
head=(170,98,0);pelvis=(193,326,2);arms=[[(126,222,3),(111,275,4),(97,355,-10)],[(240,150,3),(277,211,3),(310,311,-11)]];legs=[[(143,369,4),(142,453,1),(128,590,-10)],[(225,322,6),(252,424,8),(278,591,0)]]
A,L=puppet_controls(head,pelvis,arms,legs,[('shield',arms[1][-1],(321,471,-21),'arm.1.1'),('dagger',arms[0][-1],(55,305,-16),'arm.0.1'),('flag',(227,152,19),(250,37,29),'breast'),('ash',(157,320,-4),(144,170,-4),'hips')]);setup()
found=puppet_gear(head,arms,legs,A,L,(53,12,361,629),[(192,150),(213,155),(213,311),(198,327)],False)
# Surviving half of the dispatch coat and the torn empty silhouette of the second soldier.
garment([(191,131,1,9,10),(195,160,1,25,21),(192,198,1,25,21),(190,262,1,20,16),(190,318,2,20,16),(190,356,4,15,13),(200,438,4,6,6),(217,497,7,2,2)],'breast',(.08,math.pi),fold=1.2)
ribbon([(173,115,-2),(189,129,-9),(208,137,-13),(226,146,-9)],6,'breast')
edgepath=[(143,388,-16),(135,365,-14),(133,342,-13),(123,320,-13),(121,285,-13),(116,254,-14),(123,229,-10),(137,211,-8),(132,202,-8),(126,186,-9),(128,170,-9),(136,157,-9),(149,151,-9),(160,154,-9),(164,170,-9),(164,188,-9),(160,201,-9),(175,208,-9),(180,223,-9),(180,282,-9),(177,319,-9),(184,363,-9),(182,397,-9),(157,346,-11),(144,390,-14)]
ashmat=mat('Pale outlining soot',(.12,.125,.106),.08,.79)
fib('Outline left in the ash',edgepath,[.65]*len(edgepath),'ash',ashmat,5,3)
for i in range(125):
 t=rng.uniform(0,len(edgepath)-1.01);h=int(t);q=np.array(edgepath[h])*(1-t+h)+np.array(edgepath[h+1])*(t-h)+rng.normal(0,1.7,3);le=rng.uniform(1,3.8);fib('Drifting ash grain',[q,q+[1,-le,.8]],[.56,.16],'ash',ashmat,5,1)
crest_and_cape([(205,27,22),(192,439,26)],[(257,26,29),(230,326,28)],[(211,135,18),(233,156,29)],'flag')
kite(arms[1][-1],[(358,289,-19),(359,345,-23),(316,518,-38),(302,346,-34)],'shield');hand(np.array(arms[1][-1])+[0,8,-2],A[1][-1],1)
cyl('Dagger haft',(111,438,-13),(80,352,-13),3.3,3.6,'dagger',iron);vs=[(81,357,-13),(67,345,-18),(53,297,-13),(81,337,-10)];section_geom(vs,[(0,1,2),(0,2,3),(1,3,2),(0,3,1)],'dagger',paint)
finish_meshes();tests=[(n,n,'hips') for bs in A+L for n in bs]+[(k,k,'hips') for k in ['shield','dagger','flag','ash','helm']]
def inspect():
 grid=[(x,y) for x in (142,148,154,161) for y in (185,228,248,278,308)];good=sum(first(x,y) is None for x,y in grid);assert good>=15,good
 return evidence(dict(salvagedArmor=found,humanShapedGap=good,gapRays=len(grid),separateShield=assay(['shield'],'flag'),freeFlag=assay(['flag'],'hips')))
