"""Tailoring and relief that remain legible when rotating the character."""
def cheststrap(points,width,w='Body',mat='leather'):
    ribbon('wrapped binding',points,[width*.54]+[width]*(len(points)-2)+[width*.5],mat,w,.25)
    for j in range(len(points)-1):
        a,b=points[j:j+2]
        for t in [.3,.65]:
            p=tuple(blend(i,k,t) for i,k in zip(a,b))
            wire([(p[0]-.27,p[1]-.13,p[2]-.12),(p[0]+.24,p[1]+.13,p[2]-.12)],.062,'thread',w)
def hook(x,y,d,w):
    ring('sewn iron eyelet',(x,y,d),.43,.55,0,w,'iron',.10)
def finish_form(k):
    if k=='jeth_bow':
        # Cover the shoulder-to-neck transition with the work scarf. Its tail
        # belongs to the rear shoulder, as in the reverse study.
        garment('creased neck scarf',[(47.5,13.2,-.35,4.25,3.7),(47.1,16.1,-.25,6.3,4.6),(46,19.5,.18,8.2,5.9),(45.9,21.2,.62,8.7,6.1)],'Smoking throat',n=42,fields=7,rag=.71,phase=.45)
        cheststrap([(38,20,2),(40,25,7.2),(50,32,11.2),(59,38,10.8),(64,43,9.2)],1.1)
        cheststrap([(58,20,1),(57.5,25,7.5),(53,29,11.1),(48,34,11.9),(42,40,10.2)],.81)
        for j in range(7):
            x=39.5+j*.45;y=21+j*.4;line('frayed scarf at the girdle',[(x,y,6),(x+1,y+4,8),(x+1.6,y+9,9),(x+1.7,y+13+sin(j),9.5)],[.35,.51,.27,.03],'cloth','Body',8)
    if k=='hesta_moor':
        a='Greater trunk';garment('older sister shoulder shawl',[(43,12.3,-.3,3.0,3.6),(44.9,14.3,-.3,7,5),(44.7,18.2,.3,9.1,6.6),(45.5,21,.5,8.9,6.4)],a,n=44,fields=8,rag=1.03)
        for j in range(3):
            zz=j*.79;cheststrap([(39,17+zz,4),(43,20+zz,7),(49,24+zz,7.2),(53,29+zz,6.5),(56,31+zz,4.8)],.77,a)
        cheststrap([(60,22,3),(58,24,5.8),(52,29,7.4),(47,32,6.4),(42,34,4.5)],.88,'Lesser trunk')
        b='Lesser trunk';garment('smaller sister shoulder cap',[(63,21.4,1.1,3.1,3.5),(62.2,23.4,1.2,5.2,4.6),(61.2,26.2,1.4,5.4,4.4)],b,n=33,fields=6,rag=.66)
    if k=='cella_under':
        for s in [-1,1]:
            w=('Left' if s<0 else 'Right')+' load bearing forearm.proximal'
            x=50+s*34;y=36.8;oval(x,y,3.9,5.45,5.75,5.0,'skin',w)
            for j in range(9):
                t=j/8;p=[(50+s*(27+t*4),27+t*4,1),(50+s*(32+t*2),31+t*5,-1.1),(50+s*(34+t),37+t*1.5,-2),(50+s*(34+t*.7),40+t*2,-2.6)]
                line('scapular tendon',p,[.20,.32,.26,.062],'skin',w,10)
            for j in range(7):
                x=50+s*(18+j*.53);y=19+j*.48
                line('arch dermal pleat',[(x,y,2.2),(x+s*1.5,y-.8,2),(x+s*3.3,y-1.2,2.4),(x+s*4.6,y-.8,2.8)],[.19,.26,.20,.044],'skin',n=8)
        # The inverted nape is seated into the underside of the bridge.
        oval(51.5,26.2,3.0,4.2,4.8,4.1,'skin','Inverted nape')
    if k=='sera_tillow':
        garment('shawl over bent neck',[(60,11,0,2.9,3.9),(58.3,15.9,0,4.5,4.7),(54,20,1,6,6.4),(50,22.3,2,7.9,7.4)],'Stooped neck',n=44,fields=7,rag=1.1)
        cheststrap([(38,23,3),(42,27,7),(49,30,10),(54,32,8.2)],.92)
        for j in range(15):
            x=33+j*1.15;y=24-j*.36;line('shawl nap',[(x,y,3),(x-.6,y+3,4.5),(x-2.2,y+5.6+1.8*sin(j),5.7)],[.18,.27,.02],'hair','Body',7)
    if k=='orven_tack':
        for s in [-1,1]:
            w='Rib drum'+str(s)
            for j in range(5):
                x=51.6+s*(3.4+j*.19);y=17+j*2.1;oval(x,y,-.95,.56,.51,.51,'bone',w)
        for x,y in [(41,45),(44,43)]:
            wire([(46,38,-4),(x,y-1.5,-7)],.14,'iron')
            body('waist bell',[(x,y-1,-7,.39,.39),(x,y,-7,.80,.73),(x,y+.9,-7,1.13,.94)],'vessel')
    if k=='mila_thrum':
        for j in range(4):
            x=46+j*2.8;hook(x,48+(.64*j),-6.1,'Body')
    if k=='davo_keel':
        cheststrap([(39,20,2),(43,25,6.7),(51,30,10),(60,34,6)],1.1)
        cheststrap([(57,20,2),(55,23.7,6.9),(50,29.2,10),(40,35,7)],.78)
        for j in range(12):
            a=j*TAU/12;x=46+25*cos(a);z=2+15*sin(a)
            line('mantle fringe',[(x,79,z),(46+27*cos(a),82,2+16.7*sin(a)),(46+29*cos(a),88+.85*sin(j),2+17.7*sin(a))],[.22,.43,.06],'skin','Body',8)
    if k=='fara_winn':
        for s in [-1,1]:
            x=48+s*4;w='Folded shroud'+str(s);line('shoulder fold',[(x,19,2),(x+s*5,23,3.4),(x+s*9,29,5.2)],[1.4,1.2,.34],'cloth',w,16)
    if k=='irin_baleen':
        cheststrap([(39,18,1),(41,23,7),(50,29,9),(59,35,7.6)],1.1)
        for x in [51,52.5,53.9]:
            wire([(x,35,-11),(x-.3,39,-12),(x-.8,44,-12.5)],.075,'tear')
def clean_plate():
    # A second cloth/membrane texture only. Under independently modeled hands
    # and utensils we reconstruct the surface from nearby, unobstructed paint.
    changes={
    'orven_tack':[(31,25,12,6,1,-8),(72,27,12,7,2,-10)],
    'sera_tillow':[(39,51,6.5,9,7,2)],
    'jeth_bow':[(49,62,6.8,7,9,.5),(23,49,2.4,4.4,6,1)],
    'irin_baleen':[(40,46,4.7,6.2,9,1)]}
    entries=changes.get(k,[])
    if not entries:return atlas
    px=paint_pixels.copy();h,w,_=px.shape;yy,xx=np.mgrid[0:h,0:w];x=xx*100/w;y=100-yy*100/h
    for cx,cy,rx,ry,ox,oy in entries:
        weight=np.clip((1-((x-cx)/rx)**2-((y-cy)/ry)**2)*3,0,1)[:,:,None]
        source=paint_pixels[np.clip(yy-int(oy*h/100),0,h-1),np.clip(xx+int(ox*w/100),0,w-1)]
        px[:]=px*(1-weight)+source*weight
    im=bpy.data.images.new('Cloth beneath attached anatomy',w,h,alpha=False);im.pixels.foreach_set(px.ravel());im.file_format='JPEG';im.pack()
    return im
