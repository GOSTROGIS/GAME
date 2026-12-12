# Each disease has an authored silhouette, moving structure and a garment capable of accommodating it.
def gown(rows,count,reach,sway,control='Spine',back=True):
    for j in range(count):
        t=(j+.5)/count;pts=[];widths=[]
        for k,(y,low,high) in enumerate(rows):
            x=low+(high-low)*t+sway*sin((1.3*t+k*.31)*pi)*k/(len(rows)-1)
            pts.append((x,y+.012*sin(j*1.71+k*.54)+(reach*(t-.50)**2 if k==len(rows)-1 else 0)))
            widths.append((high-low)/count*(.40+.19*k))
        strip('Cut garment panel '+str(j),pts,widths,control,back,.008+.002*(j%3),.88)
def seamed_bag(title,x,y,rx,ry,key):
    bubble(title,x,y,rx,ry,rx*.68,key,offset=-.018)
    cord('Puckered cap seam',[(x-rx*.78,y+ry*.33),(x-rx*.42,y+ry*.56),(x+rx*.03,y+ry*.63),(x+rx*.67,y+ry*.46)],[.0028,.0039,.0031,.0024],key,None,off=-.043)
    for j in range(7):
        f=j/6;u=x+rx*(-.64+f*1.23);v=y+ry*(.40+.13*sin(pi*f))
        cord('Suture across the seal',[(u,v-.006),(u+.008,v+.009)],[.0011,.0011],key,suture,off=-.045)
def drop_bell(x,y,r,key,handle=True):
    # Hollow mouth with a curled rim and a separate clapper.
    near=loc(x,y,'front',-.020);N=24;vs=[];uv=[];fs=[]
    for j,(rr,dz) in enumerate([(.18,0),(.27,.20),(.41,.37),(.62,.63),(.88,.89),(1,1),(.83,.94),(.21,.4)]):
        for k in range(N):
            a=tau*k/N;v=near+V((r*rr*cos(a),r*rr*sin(a),-r*dz*1.20))*H;vs.append(v);uv.append(uv_point(v))
    for j in range(7):
        for k in range(N):
            n=j*N+k;f=j*N+(k+1)%N;fs.append((n,f,f+N,n+N))
    parts.append(mesh('Hammered brass bell',vs,fs,bronze,key,uv))
    tube3('Clapper',[near,near+V((0,0,-1.14*r*H)),near+V((0,0,-1.31*r*H))],[.0019,r*.15,r*.22],key,iron)
    if handle:cord('Bell shackle',[(x,y),(x-.002,y-.015),(x+.008,y-.018)],[.002,.002,.0015],key,iron)
def simple_hand(side,xy,direction,size=.82):
    hand('Hand '+str(side),*xy,*direction,'Hand.'+str(side),.072*size,scale=size)
def elevated_face_collar(x,y,key):
    for sign in [-1,1]:
        cord('Ventral cervical tendon',[(x+sign*.049,y+.132),(x+sign*.036,y+.071),(x+sign*.027,y+.036),(x+sign*.026,y)],[.006,.004,.003,.002],key,None)
if actor=='nett_ower':
    # Six lids rise in two stacks, each overlapping the next shoulder chamber.
    for side,cx in [(-1,.326),(1,.654)]:
        shoulder='Elevated shoulder.'+str(side)
        for j in range(3):
            key='Closing eyelid.'+str(side)+'.'+str(j);cy=.077+j*.068;rx=.066+j*.012
            def lid(f,t):
                x=cx+(f*2-1)*rx;arch=sin(pi*f)**.66;y=cy-.027*arch+t*(.010+.050*arch)
                q=loc(x,y,'front',-.010);q.y-=H*.013*arch*sin(pi*t);return q
            surface('Veined corneal hood '+str(j),lid,key,None,34,19,.005)
            lip=[lid(k/26,1) for k in range(27)];tube3('Moist lower lid margin',lip,[.0025+.0033*sin(pi*k/26) for k in range(27)],key)
            for n in range(7):
                f=(n+1)/8;line=[lid(f+.022*sin(t*pi+n),t) for t in [.22,.45,.72,.92]]
                tube3('Subcuticular capillary',line,[.0008,.0010,.0008,.0004],key,horn)
        for k in range(4):
            x=cx+(k-1.5)*.034
            strip('Wet watch cloak · narrow shoulder strip',[(x,.225),(x-.012,.344),(x+side*.012,.518),(x+side*.023,.724)],[.016,.020,.022,.013],shoulder,False,.011,.96)
    gown([(.20,.29,.70),(.30,.26,.73),(.47,.24,.75),(.65,.25,.745),(.878,.235,.77)],11,.023,.008)
    lantern='Lamp hoop';specify(lantern,loc(.375,.310),loc(.375,.510),'Hand.-1')
    cx=.375;y=.487
    for i in range(6):
        a=tau*i/6
        cord('Watch lamp · brass cage',[(cx+.028*cos(a),y-.052),(cx+.044*cos(a),y-.018),(cx+.040*cos(a),y+.065),(cx+.025*cos(a),y+.081)],[.0028,.0031,.0027,.0025],lantern,bronze,off=-.030+.020*sin(a))
    cord('Watch lamp bow',[(.352,.447),(.358,.390),(.374,.370),(.397,.397),(.399,.448)],[.0026]*5,lantern,iron,off=-.034)
    checks=['Head','Elevated shoulder.-1','Closing eyelid.-1.1','Closing eyelid.1.2',lantern,'Hand.1']
    notes=['The watch lantern hangs from the left hand on a bowed handle and a six-rail cage.','Each looming shoulder carries three independently skinned nacreous lids with raised rims and capillaries.','Eleven uneven rear coat panels hang beneath their lids.']
elif actor=='ebin_yoke':
    key='Scapular cradle';cx=.515
    # The cot is excavated into the fused blade rather than painted over a flat shoulder.
    for vtx in main.data.vertices:
        uu,vv=uv_point(vtx.co);vv=1-vv;f=(uu-.402)/.229
        if 0<f<1 and .046<vv<.141:
            vtx.co.z-=H*.038*sin(pi*f)**.7
    def cot(f,t):
        x=.368+.305*f;top=.075+.071*sin(pi*f);q=loc(x,top,'mid')
        q.y+=H*((t-.50)*.194+.015*cos(pi*f));q.z-=H*(.068*sin(pi*t)**.81*sin(pi*f)**.65);return q
    surface('Cupped floor of the rocking yoke',cot,key,None,51,28,.010)
    for t in (0,1):
        line=[cot(k/30,t) for k in range(31)]
        tube3('Curved raised bed rail',line,[.009+.009*sin(pi*k/30) for k in range(31)],key)
    for i in range(12):
        u=(i+.4)/12
        tube3('Rib across the empty bed',[cot(u,t)+V((0,0,.003*H)) for t in (0,.25,.5,.75,1)],[.003,.005,.006,.005,.003],key)
    for s in (-1,1):
        x=.52+s*.14
        strip('Cushioned leather suspension',[(x,.17),(x+s*.017,.225),(x+s*.039,.31),(x+s*.038,.432)],[.019,.031,.032,.019],'Spine',False,.011,.42)
        cord('Porter belt keeper',[(x-.015,.34),(x-.014,.361),(x+.021,.362),(x+.018,.340),(x-.015,.34)],[.0026]*5,'Spine',bronze,off=-.011)
    for side,x in [(-1,.465),(1,.722)]:
        simple_hand(side,(x,.563 if side<0 else .546),(-.14,.93),.80)
    key2='Porter staff';specify(key2,loc(.47,.555),loc(.24,.579),'Hand.-1')
    cord('Bent carrying pole',[(.232,.602),(.374,.579),(.488,.558),(.620,.559),(.779,.557)],[.008,.010,.010,.009,.008],key2,None,off=-.023)
    for n in range(10):
        x=.735+.002*n;cord('Pole · hemp binding',[(x,.546),(x+.004,.560),(x,.568)],[.0017]*3,key2,suture,off=-.025)
    gown([(.203,.297,.685),(.345,.286,.665),(.53,.304,.642),(.769,.305,.657)],9,.016,.009)
    checks=['Head','Hand.-1','Hand.1',key,key2];notes=['A ribbed concave cot spans the fused scapulae, with two raised carrying rails.','Ebin leans over his hemp-bound pole with a separate grip and an overlapping work apron.','His folded leather yoke passes under the cot into the back belt.']
elif actor=='carris_vane':
    for side,root,el,handpt,hp in [(-1,(.459,.204),(.275,.287),(.149,.338),(.404,.496)),(1,(.562,.203),(.715,.309),(.800,.353),(.601,.507))]:
        key='Grown elbow membrane.'+str(side)
        def sail(f,t):
            x=(el[0]*(1-f)+handpt[0]*f)*(1-t)+(hp[0]+(root[0]-hp[0])*(1-f)*.54)*t
            y=(el[1]*(1-f)+handpt[1]*f)*(1-t)+(hp[1]+(root[1]-hp[1])*(1-f)*.53)*t
            q=loc(x,y,'front',-.007);q.y-=H*.014*sin(pi*f)*sin(pi*t);return q
        surface('Wing sail · double-skinned patagium',sail,key,None,35,32,.005,lambda f,t:(f-.79)**2/.002+(t-.70)**2/.003<1)
        for i in range(11):
            f=(i+.5)/11;ps=[sail(f+.046*sin(t*pi+f),t) for t in [.06,.26,.53,.78,.97]]
            tube3('Fine radial blood vessel',ps,[.0021,.0018,.0014,.0009,.0005],key,horn)
        simple_hand(side,handpt,(side*.25,.93),.68)
    gown([(.180,.412,.595),(.248,.402,.618),(.431,.40,.61),(.652,.35,.62),(.912,.298,.643)],9,.022,.019)
    for j in range(4):
        y=.115+j*.021
        cord('Bias-bound slipping hood',[(.448,y+.039),(.485,y+.014),(.524,y),(.563,y+.018)],[.002,.004,.005,.002],'Head',None,off=-.006-j*.001)
    checks=['Head','Grown elbow membrane.-1','Grown elbow membrane.1','Hand.-1','Hand.1'];notes=['The folded elbow sails have actual thickness, perforation and branching fine vessels.','The off-center face emerges sideways below a bound hood.','Wind-torn back skirts are fitted around individually posed elbow joints.']
elif actor=='owey_rasp':
    for j in range(4):
        x=.502+j*.012;y=.171+j*.046;rx=.041-.0057*j;ry=.025-.003*j;key='Vertical jaw '+str(j)
        def mouth(f,t):
            a=tau*f;r=.53+.47*t;q=loc(x+rx*r*cos(a),y+ry*r*sin(a),'front',-.016-.012*sin(pi*t));return q
        surface('Fold of split oral chamber',mouth,key,None,43,13,.004)
        deep=loc(x,y,'front',-.012);disk=[deep]+[loc(x+.55*rx*cos(tau*i/32),y+.55*ry*sin(tau*i/32),'front',-.010) for i in range(32)]
        parts.append(mesh('Unlit cavity in vertical mouth',disk,[(0,(i+1)%32+1,i+1) for i in range(32)],dark,key))
        for k in range(7):
            a=.12+(k/6)*pi*.88;q=mouth(a/tau,.18);tube3('Small blunt tooth',[q,q+V((0,-.0008,-.004))*H],[.0016,.0006],key,ivory)
    for side,pt in [(-1,(.252,.389)),(1,(.755,.508))]:simple_hand(side,pt,(side*.15,.87),.85)
    staff='Marshal lantern';specify(staff,loc(.250,.372),loc(.181,.075),'Hand.-1')
    cord('Soot-blackened watch staff',[(.322,.934),(.263,.471),(.225,.258),(.204,.124)],[.009,.011,.009,.007],staff,None,off=-.014)
    for i in range(5):
        a=tau*i/5;cord('Lamp chimney',[(.207+.024*cos(a),.095),(.207+.034*cos(a),.065),(.207+.028*cos(a),.026)],[.002,.003,.002],staff,bronze,off=-.020+.013*sin(a))
    for j in range(4):
        y=.32+j*.026;cord('Layered marshal scarf',[(.299,y-.043),(.358,y),(.47,y+.042),(.60,y+.021),(.643,y-.017)],[.004,.008,.010,.007,.004],'Spine',None,'back',.011+j*.002)
    gown([(.34,.288,.70),(.495,.31,.72),(.715,.274,.76),(.832,.237,.753)],9,.017,.015)
    drop_bell(.473,.644,.034,'Spine')
    checks=['Head','Vertical jaw 0','Vertical jaw 2','Vertical jaw 3',staff,'Hand.1'];notes=['Four independently movable oral folds open into dark recesses beneath his sealed lips.','His left hand grips the brazed lantern staff; the queue bell rides the waist rather than the staff.','A short broad coat and staggered neck wrap give the squat figure weight from the rear.']
