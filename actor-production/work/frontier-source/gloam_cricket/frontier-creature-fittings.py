frost=mat('Glacier-blue mineral',(.19,.39,.48),.32,.21)
brass=mat('Weathered warm brass',(.22,.14,.060),.67,.38)
hide=mat('Oiled leather',(.091,.058,.039),.12,.72)
if slug=='rime_ferret':
    k='meltwater';a=origin(8.74,4.53)
    bead('Clear meltwater drop',a,(.010,.009,.016),k,frost)
    bead('Bright meniscus',a+[0,-.007*size,.006*size],(.005,.003,.003),k,mat('Pale reflection',(.57,.74,.81),.18,.16))
elif slug=='sleet_tusker':
    for k,pts in [('tusk.near',[(7.23,5.33),(6.72,5.52),(6.07,5.12),(5.78,4.65)]),('tusk.far',[(8.8,5.13),(9.23,4.84),(9.48,4.27)])]:
        wire('Meltwater channel inside the tusk',[origin(*v) for v in pts],[.0045]*len(pts),k,frost)
elif slug=='pace_ox':
    for j,(x,y) in enumerate([(7.18,1.6),(8,.99),(8.75,.71),(9.43,.53)]):
        for h in range(j+1):
            xx=x-.13+.08*h;wire('Cut distance notation',[origin(xx,y),origin(xx+.035,y+.19)],[.0022,.0015],'marker.'+str(j+1),brass)
elif slug=='yardling':
    pts=[origin(x,y) for x,y in [(1.2,7.7),(4.6,6.7),(8.5,5.55),(9.45,5.23)]]
    wire('Engraved survey shaft',pts,[.001,.008,.013,.004],'survey.pin',brass)
elif slug=='clasp_burr':
    for j in range(26):
        a=j*math.tau/26;x=7.36+.86*math.cos(a);y=1.96+.76*math.sin(a);q=origin(x,y)
        tip=q+size*np.array([.02*math.cos(a),-.008,.035+.016*math.sin(a)])
        wire('Purple hooked thistle barb',[q,(q+tip)*.5+size*np.array([.002,0,.004]),tip],[.0028,.0018,.0004],'burr',mat('Thistle violet',(.19,.051,.166)) if j==0 else bpy.data.materials.get('Thistle violet'))
elif slug=='pikeflower':
    for k,pts in [('central.pike',[(7.55,2.7),(7.9,2.1),(8.4,1.32)]),('low.petal',[(6.3,3.65),(5.84,4.65),(5.55,5.47)])]:
        wire('Oxidized lance rib',[origin(*v) for v in pts],[.008,.005,.0009],k,brass)
elif slug=='bootlace_leveret':
    for k,pts in [('lace.high',[(3.1,2.25),(4.22,1.5),(5.3,1.23)]),('lace.low',[(4.9,2.30),(6.5,1.81),(7.6,1.80)])]:
        for j in range(2):wire('Raised stitched lace edge',[origin(x,y+.04*j) for x,y in pts],[.0017]*len(pts),k,hide)
elif slug=='satchel_jack':
    for x in [6.12,7.53,8.12]:
        q=origin(x,.83);bead('Crimp on the dispatch tube',q,(.005,.006,.012),'dispatch',brass)
# Reconstruct the self-occluded hind paw from its rig landmarks.
if slug=='rime_ferret':
    coat=mat('Winter undercoat',(.077,.057,.045),0,.92)
    pad=mat('Slate paw pads',(.062,.076,.086),0,.82)
    limb=[(k,a,b) for k,a,b in parts if k.startswith('leg.3.')]
    for j,(k,a,b) in enumerate(limb):
        mid=.45*a+.55*b+size*np.array([-.007,0,0])
        wire('Far hock and instep',[a,mid,b],[(.034,.025,.020)[j],(.030,.023,.019)[j],(.025,.021,.015)[j]],k,coat)
        ob=bpy.data.objects.get('Far hock and instep'+('' if j==0 else '.'+str(j).zfill(3)))
        for face in ob.data.polygons:face.use_smooth=True
        import random
        rng=random.Random(70+j)
        axis=(b-a)/np.linalg.norm(b-a);normal=np.cross(axis,[0,1,0]);normal/=np.linalg.norm(normal);side=np.cross(axis,normal)
        fur_colors=[mat('Guard hairs '+str(j)+' '+str(i),c,0,.94) for i,c in enumerate([(.13,.097,.068),(.084,.068,.055),(.22,.18,.15)])]
        for h in range(30):
            t=rng.uniform(.03,.96);angle=rng.uniform(0,math.tau);out=math.cos(angle)*normal+math.sin(angle)*side
            base=(1-t)*a+t*b+out*size*(.030,.022,.017)[j]
            end=base+.012*size*out+axis*size*rng.uniform(.016,.038)
            wire('Directional guard hair',[base,(base+end)/2+.002*size*out,end],[.004,.003,.0003],k,fur_colors[h%3])
    k,a,b=limb[-1]
    for j in [-1,0,1]:bead('Furred toe and dark claw',b+size*np.array([.010,j*.009,-.004]),(.016,.006,.009),k,pad)
if spec.get('bird'):
    for j,limb in enumerate(spec['legs']):
        k=f'leg.{j+1}.3'
        _,a,b=next(v for v in parts if v[0]==k)
        direction=(b-a)/np.linalg.norm(b-a)
        metal=mat('Horn sheaths '+str(j),(.085,.060,.045),.12,.6)
        for toe in [-1,0,1]:
            tip=b+size*(np.array([direction[0]*.038,toe*.022,-.01]))
            wire('Curved talon',[b,tip+[0,0,.006*size],tip],[.005,.003,.0006],k,metal)
if slug=='rain_gable':
    water=mat('Steel-blue raindrops',(.13,.22,.28),.50,.14)
    for x,y in [(1.25,6.36),(2.66,5.94),(4.02,5.30),(6.5,4.55),(8.8,5.67)]:
        bead('Drop beneath tile',origin(x,y),(.004,.004,.012),'gable',water)
if slug=='ridgecock':
    wire('Weather vane spindle',[origin(7.03,2.6),origin(7.10,.58)],[.0045,.003],'vane',brass)
if spec.get('field'):
    # Add curved keratin tips and small jointed digits where the painted pose hides the far paw.
    keratin=mat('Claws and distal pads',(.059,.044,.037),0,.74)
    for i,limb in enumerate(spec['legs']):
        n=f'leg.{i+1}.3';_,a,b=next(seg for seg in parts if seg[0]==n)
        direction=(b-a)/np.linalg.norm(b-a)
        for j in (-1,0,1):
            end=b+size*np.array([.021*direction[0],.011*j,-.003])
            wire('Distal toe',[b-.011*size*direction,(b+end)/2+[0,0,.003*size],end],[.008,.006,.0014],n,keratin)
if slug in ('graft_fox','writ_stag','pail_newt','counterpoise_frog','tick_wren','recess_hound','plaster_finch','vellum_tortoise','gloam_cricket','halo_mole','marrow_mouse','lintel_sow'):
    # Small fittings follow the illustrated feature's own deformation control.
    designs={
      'graft_fox':('graft',[(5.47,3.4),(5.55,3.83),(5.44,4.34)],(.26,.062,.044)),
      'writ_stag':('ring',[(5.62,4.68),(5.67,5.03),(5.97,5.14),(6.21,4.93)],(.26,.16,.061)),
      'pail_newt':('key',[(5.72,.65),(6.1,.95),(6.3,1.3)],(.20,.15,.085)),
      'counterpoise_frog':('rope',[(4.5,3.18),(4.98,3.45),(5.57,3.87)],(.14,.10,.056)),
      'tick_wren':('key',[(1.59,4.79),(1.56,5.03),(1.72,5.2)],(.25,.15,.061)),
      'recess_hound':('dial',[(4.65,3.48),(4.92,3.19)],(.23,.145,.072)),
      'plaster_finch':('trowel',[(7.76,2.66),(8.53,3.53),(9.35,4.62)],(.33,.29,.24)),
      'vellum_tortoise':('petition',[(5.79,5.12),(6.13,5.48),(6.29,5.82)],(.21,.29,.36)),
      'gloam_cricket':('sunseed',[(4.01,4.93),(4.17,5.03),(4.39,4.97)],(.58,.23,.045)),
      'halo_mole':('halo',[(5.05,1.36),(5.51,.94),(6.52,.62)],(.39,.24,.075)),
      'marrow_mouse':('ivory.key',[(4.67,6.7),(4.91,7.3),(5.3,7.46)],(.41,.33,.21)),
      'lintel_sow':('hinge',[(5.52,3.4),(5.44,3.89),(5.39,4.27)],(.12,.107,.09))}
    name,samples,col=designs[slug]
    wire('Raised detail '+name,[origin(*v) for v in samples],[.005]*len(samples),name,mat('Illustration detail '+name,col,.35,.42))
if slug=='writ_stag':
    twig=mat('Dark applewood',(.077,.052,.033),0,.8)
    leaf=mat('Waxed bronze-green leaf',(.107,.119,.049),0,.7)
    fruit=mat('Windfall russet',(.24,.067,.038),0,.55)
    for k,sign in [('bough.leaf',-1),('bough.apple',1)]:
        import random
        rng=random.Random(83+sign)
        base=point((7.1 if sign<0 else 7.65,.7,5.7 if sign<0 else 4),.76)
        distance=.67 if sign<0 else .48
        def branch_point(t):
            return base+size*np.array([sign*distance*t,.042*sign*math.sin(t*2.3),.25*math.sqrt(t)+.035*math.sin(5*t)])
        pts=[branch_point(t) for t in (0,.08,.26,.5,.78,1)]
        wire('Knotted apple bough',pts,[.021,.017,.013,.009,.005,.0008],k,twig)
        for j in range(1,11):
            t=(j+rng.uniform(-.22,.22))/12;v=branch_point(t)
            sweep=rng.uniform(.038,.13);rise=rng.uniform(.04,.14)*(-.68 if j%4==0 else 1)
            tip=v+size*np.array([sign*sweep, rng.uniform(-.075,.078),rise])
            bend=(v+tip)/2+size*np.array([-.015*sign,rng.uniform(-.018,.018),.016])
            wire('Crooked fruiting spur',[v,bend,tip],[.007,.004,.0008],k,twig)
            for idx in range(3):
                start=bend*(1-idx/3)+tip*idx/3
                finish=start+size*np.array([rng.uniform(-.031,.05),rng.uniform(-.027,.034),rng.uniform(-.04,.05)])
                wire('Slender orchard twig',[start,finish],[.003,.0006],k,twig)
                bead('Apple leaf',finish,(rng.uniform(.008,.016),.005,rng.uniform(.006,.012)),k,leaf)
                if sign>0 and (idx+j)%3==0:
                    hanging=finish-[0,0,.014*size]
                    wire('Fruit stalk',[finish,hanging],[.0014,.001],k,twig)
                    bead('Small russet apple',hanging-[0,0,.009*size],(.012,.011,.012),k,fruit)
if slug=='marrow_mouse':
    ivory=mat('Worn ivory rib key',(.42,.33,.21),.08,.42)
    eye=origin(4.85,6.16);plane=np.array([1,0,0]);up=np.array([0,0,1])
    loop=[eye+size*(.024*math.cos(j*math.tau/20)*plane+.037*math.sin(j*math.tau/20)*up) for j in range(21)]
    wire('Open ivory bow',loop,[.005]*len(loop),'ivory.key',ivory)
    shaft=[loop[15],origin(4.95,6.92),origin(5.15,7.57)]
    wire('Rib key shaft',shaft,[.007,.006,.005],'ivory.key',ivory)
    tip=shaft[-1]
    for j in range(2):
        q=tip+size*np.array([-.002,0,j*.013])
        wire('Ivory ward',[q,q+size*np.array([.014,0,.002])],[.005,.004],'ivory.key',ivory)
if slug=='gloam_cricket':
    chitin=mat('Fine bronze chitin',(.13,.094,.059),.22,.53)
    for name,x,y,side in [('feeler.near',7.82,3.65,1),('feeler.far',7.4,3.55,-1)]:
        root=origin(x,y,.001)
        arc=[]
        for j in range(13):
            t=j/12;arc.append(root+size*np.array([side*(.035*t+.14*t*t),.05*t*side,.32*t+.06*math.sin(math.pi*t)]))
        wire('Tapered sensory antenna',arc,[.0045*(1-t/15) for t in range(13)],name,chitin)
