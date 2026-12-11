hips=(112,303,8);chest=(111,174,6);head=(114,74,0)
arms=[[(63,94,3),(54,152,7),(31,243,-1),(27,271,-7)],[(171,91,9),(187,145,9),(177,197,-7),(189,224,-15)]]
legs=[[(87,299,4),(70,333,3),(54,399,-2),(27,430,-24)],[(132,299,13),(144,338,15),(155,409,6),(158,444,-18)]]
ksetup(hips,chest,head,arms,legs)
joint('doorframe',(187,226,-17),(237,224,-22),'hand.R')
joint('shield.door',(194,345,-26),(196,181,-26),'doorframe')
for i,y in enumerate([202,287,370]):
    joint(f'latch.{i}',(275,y,-31),(299,y,-31),'doorframe')
joint('firebox',(239,286,-19),(240,235,-18),'doorframe')
b.addbones(bones)
for i,side in enumerate(['L','R']):
    hands(arms[i],side,15 if not i else 15);boots(legs[i],side,24)
furnacebody((111,273,5),(108,312,6),[(0,35,24),(.13,43,31),(.69,37,26),(1,25,19)],root)
spindle('Waist rotor',(108,255,5),(110,284,6),[(0,15,13),(.5,13,12),(1,19,15)],root)
front_kiln('Armored lower furnace',(113,184,4),(111,254,4),38,root,.61)
for j in range(4):
    a=j*math.pi/2;p=np.array([112,149,5])+[31*math.cos(a),0,23*math.sin(a)];q=p+[0,40,0]
    tube('Abdominal load strut',[p,q],[2.6,2.3],black,root)
furnacebody((116,76,3),(110,151,4),[(0,36,23),(.15,55,32),(.5,47,29),(.85,46,29),(1,44,27)],'furnace')
for j in range(16):
    a=j*math.tau/16;p=np.array([114,81,4])+[35*math.cos(a),0,23*math.sin(a)]
    q=np.array([111,135,4])+[49*math.cos(a),0,32*math.sin(a)]
    tube('Shoulder furnace stays',[p,q],[2.3,2.8],plate,'furnace',8)
front_kiln('Royal guard helmet',(112,23,1),(114,79,-3),20,'helmet',.42)
# The slab has an actual stepped, arched frame surrounding three open fields.
def blank(n,cont,z,back,mat,k):
    ob=panel(n,cont,z,back,mat,k)
    for f in ob.data.polygons:f.use_smooth=False
    return ob
def arch(cx,y,w,h):
    return [(cx-w,y+h),(cx-w,y)]+[(cx+w*math.cos(a),y-w*.72*math.sin(a)) for a in np.linspace(math.pi,0,20)]+[(cx+w,y+h)]
def rim(n,points,thick,z,mat,key):
    ring(n,[(x,y,z) for x,y in points],thick,mat,key)
cont=arch(237,183,48,239)
blank('Rear of shallow shield',cont,-16,-6,plate,'doorframe')
rim('Forged exterior roll',cont,3.9,-18,edge,'doorframe')
# Recessed openings, individual bars, and working latches all have depth.
for i,(top,height) in enumerate([(194,43),(277,42),(353,43)]):
    window=arch(239,top,32,height);back=arch(239,top,30,height-1)
    blank('Visible furnace chamber',back,-21,-17,inside,'firebox')
    for j in range(9):
        x=213+j*6;hot=grub('Burning fuel',[np.array([x,top+height-2,-21.4]),np.array([x+1,top+height-7-j%4*2,-21.5]),np.array([x+2,top+height-11-j%3*4,-21.5])],[2.8,2,.42],coal,'firebox')
    rim('Reinforced arched grille',window,3,-28,edge,'shield.door')
    for j in range(7):
        x=214+j*8.3;start=top-21*math.sqrt(max(0,1-((x-239)/32)**2))
        tube('Shield grille bar',[(x,start,-27),(x,top+height,-27)],[1.45,1.65],plate,'shield.door',7)
    tube('Horizontal grille crossbar',[(206,top+16,-27),(272,top+16,-27)],[1.5,1.65],edge,'shield.door',7)
for x in [191,280]:
    blank('Shield leaf side rail',[(x-3,179),(x+3,178),(x+3,418),(x-3,421)],-28,-24,plate,'shield.door')
for y in [247,328,407]:
    blank('Riveted transom',[(192,y-5),(282,y-2),(282,y+5),(192,y+3)],-28,-23,plate,'shield.door')
    for x in range(199,280,10):fastener((x,y,-29),1.3,'shield.door')
for i,y in enumerate([202,287,370]):
    k=f'latch.{i}'
    blank('Sliding furnace latch',[(274,y-4),(302,y-4),(304,y+4),(274,y+5)],-31,-24,plate,k)
    band('Latch knob',(298,y-8,-30),(298,y+7,-30),3,3,k)
    tube('Real door hinge',[(194,y-12,-23),(194,y+12,-23)],[3,3],edge,'doorframe',12)
upper=[(x,y) for x,y in cont if y<202]
for x,y in upper[::2]:fastener((x,y+1,-29),1.5,'shield.door')
# A rolled iron back, handle and forearm brace replace the illustrated grilles on the rear face.
rear=next(o for o in bpy.context.scene.objects if o.name.startswith('Rear of shallow shield'))
rear.data.materials.append(black)
for f in rear.data.polygons:f.material_index=1
for y in [202,314,387]:
    tube('Rear stiffener',[(191,y,-5),(236,y+2,-4),(281,y,-5)],[2.7,3,2.6],edge,'doorframe',9)
for x in [199,270]:
    tube('Forged back strap',[(x,190,-5),(x,399,-5)],[1.7,2.1],edge,'doorframe',8)
tube('Doorframe grip',[(196,213,-7),(189,212,0),(182,220,3),(181,239,3),(190,245,-5)],[2.6,2.6,2.9,2.6,2.4],edge,'doorframe',9)
for i,side in enumerate(['L','R']):
    p=np.array(arms[i][0]);q=np.array(arms[i][1]);v=unit(q-p)
    spindle('Layered royal shoulder plate',p-8*v,p+23*v,[(0,15,13),(.16,19,15),(.47,21,18),(.87,22,18),(1,20,17)],'arm.'+side)
    for a in [-.67,0,.67]:fastener(p+7*v+[a*14,0,-15],1.43,'arm.'+side)
    socket(np.array(legs[i][0])+[0,-2,0],19,'hip.'+side)
spindle('Rotary axle through waist',(111,241,8),(111,284,8),[(0,15,16),(.18,13,15),(.56,14,14),(1,19,15)],root)
for i in [0,1]:
    x=85+i*52
    for y,Y in [(149,188),(247,278)]:
        pts=[(x,y,2),(x+2,((y+Y)/2),3),(x+3,Y,2)]
        tube('Waist suspension chain',pts,[2.1,2.25,2.2],plate,root,8)
