if actor=='illa_rung':
    # A hollow ladder between face and collar can be seen through from front to back.
    bm=bmesh.new();bm.from_mesh(main.data)
    def inside(p):
        u,v=uv_point(p);y=1-v;return .125<y<.294 and abs(u-.50)<.044+.010*sin(pi*(y-.125)/.169)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if inside(f.calc_center_median())],context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    for s in [-1,1]:
        key='Spinal rail.'+str(s)
        for j in range(8):
            y=.127+j*.0255;x=.50+s*(.045+.022*sin(pi*j/8))
            bubble('Rail · articulating vertebra',x,y,.012,.015,.013,key,offset=-.003)
            tube3('Spinous process',[loc(x,y),loc(x+s*.013,y+.004,'back'),loc(x+s*.027,y-.006,'back',.009)],[.006,.005,.0015],key)
        for k in [0,1]:
            cord('Rail ligament',[(.50+s*.037,.125),(.50+s*(.066+k*.004),.179),(.50+s*.071,.249),(.50+s*.052,.324)],[.0037,.0045,.003,.004],key,None,'back',.009*k)
    for j in range(7):
        key='Finger rung '+str(j);yy=.141+.026*j;w0=.045+.019*sin(j*pi/6)
        for k in range(3):
            x=.5+w0*(-.57+k*.55);bubble('Fused finger knuckle',x,yy,.010,.0068,.008,key,offset=-.012)
        cord('Curled finger tip',[(.50+w0*.56,yy),(.50+w0*.88,yy-.005),(.50+w0,yy+.006)],[.0048,.0054,.0029],key,off=-.014)
    gown([(.32,.34,.64),(.40,.328,.66),(.61,.29,.665),(.905,.244,.71)],10,.021,.012)
    for i in range(4):
        y=.32+i*.017;cord('Shoulder cowl ridge',[(.366,y-.02),(.448,y+.025),(.515,y+.045),(.583,y+.021),(.626,y-.01)],[.006,.009,.011,.009,.005],'Spine',None,'back',.010+i*.002)
    checks=['Head','Spinal rail.-1','Spinal rail.1','Finger rung 2','Finger rung 5','Hand.-1'];notes=['The open spinal ladder has twin articulated rails, separate fused knuckles and visible gaps from both sides.','The hands interlace in front of the bound shoulders; the cowl wraps around the open neck.']
elif actor=='darr_woad':
    for s,(x,y,elx,ely) in zip((-1,1),[(.363,.566,.419,.373),(.725,.564,.660,.374)]):
        key='Sealed purse.'+str(s)
        def sac(f,t):
            a=tau*f;b=pi*.001+pi*.998*t
            r=(.036+.027*t)*sin(b)**.71
            xx=x+r*cos(a)+s*.019*(t-.5);yy=y-.100*cos(b)
            q=loc(xx,yy);c=loc(x,y,'mid');q.y=c.y+H*r*sin(a)*1.20-.016*H
            # Flat discs travel under the stretched sack surface and retain a raised perimeter.
            for j in range(5):
                phase=-pi*.5+.35*(j-2);k=(a-phase+pi)%tau-pi;d=(k/.32)**2+((t-(.48+.105*sin(1.93*j)))/.10)**2
                q.y-=H*(.007*exp(-1.3*d)+.0020*exp(-15*(d-.8)**2))
            return q
        surface('Sealed skin purse · four-sided volume',sac,key,None,55,44)
        for j in range(7):
            t=.38+.071*j;u=.79+.13*sin(j*2.01);r=.017+.002*(j%2)
            ps=[sac(u+r*cos(tau*k/22),t+.046*sin(tau*k/22)) for k in range(23)]
            tube3('Coin impression under palm skin',ps,[.0016]*23,key)
        cord('Long exposed flexor tendon',[(elx,ely),(elx+s*.012,ely+.042),(x-s*.017,y-.103),(x,y-.072)],[.0035,.005,.006,.005],key,off=-.018)
        for j in range(3):
            t=.77+.031*j;line=[sac(.56+.39*k/18,t+.008*sin(k*.43)) for k in range(19)]
            tube3('Closed purse scar',line,[.0012+.0006*sin(k/18*pi) for k in range(19)],key,horn)
    gown([(.160,.426,.602),(.241,.347,.664),(.399,.361,.644),(.612,.347,.657),(.776,.338,.659)],10,.032,.019)
    seamed_bag('Coins · belt purse',.52,.457,.049,.067,'Spine');drop_bell(.545,.464,.020,'Spine')
    checks=['Head','Forearm.-1','Forearm.1','Sealed purse.-1','Sealed purse.1'];notes=['Both wrists taper into sealed pendulous purses. Coin-sized discs push from beneath the skin, with separate purse controls.','A smaller leather change sack rides his belted coat.']
elif actor=='uma_sallow':
    # Excise only the anterior scan beneath the replacement sail; retain rear train and the covered frame.
    bm=bmesh.new();bm.from_mesh(main.data)
    def opening(p):
        u,v=uv_point(p);y=1-v
        if not (.235<y<.696 and abs(u-.491)<.205):return False
        return p.y<.50*(surf(round(u,2),round(y,2),'front').y+surf(round(u,2),round(y,2),'back').y)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if opening(f.calc_center_median())],context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
    for ob in list(parts):
        if ob.name.startswith('Pressed skin curtain'):parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
    skinveil=uv_material(w/'march-concepts'/(actor+'.webp'));skinveil.name='Semi-translucent stretched skin';bs=skinveil.node_tree.nodes.get('Principled BSDF');bs.inputs['Alpha'].default_value=.76;bs.inputs['Roughness'].default_value=.46
    skinveil.surface_render_method='DITHERED'
    impressions=[(.342,.322,.042,.064,.025),(.633,.323,.024,.042,.035),(.403,.520,.043,.026,.024),(.525,.612,.047,.078,.029)]
    for side,low,high in [(-1,.216,.513),(1,.505,.797)]:
        key='Veil spar.'+str(side)
        def curtain(f,t):
            x=low+(high-low)*f+side*.065*t;xf=(x-.50)*2;y=.086+.21*abs(xf)**.75+(.61+.061*cos(9*f))*t
            p=loc(x,y,'front',-.021)
            p.y-=H*(.009*sin(11*f+t*5)+.007*cos(17*t+8*f))
            for xx,yy,sx,sy,amp in impressions:p.y-=H*amp*exp(-.5*((x-xx)/sx)**2-.5*((y-yy)/sy)**2)
            return p
        surface('Skin veil · tension and raised silhouettes',curtain,key,skinveil,52,63,.003)
        for j in range(9):
            f=(j+.4)/9;ps=[curtain(f+.035*sin(pi*t+f),t) for t in (.025,.22,.47,.65,.91)]
            tube3('Veil · stress fibre',ps,[.0008,.0014,.0011,.0009,.00045],key,horn)
        drop_bell(.227 if side<0 else .704,.269 if side<0 else .362,.016,key)
    for j,(x,y,rx,ry,d) in enumerate(impressions):
        tag='Veiled presence '+str(j);specify(tag,loc(x,y,'front'),loc(x,y+ry,'front'),'Spine')
        bubble('Pressure silhouette · brow or heel',x,y,rx*.81,ry*.67,d*.41,tag,offset=.013)
        if j in (1,2):
            for k in range(4):
                xx=x+.009*(k-1.5)
                cord('Finger pressed inside membrane',[(xx,y),(xx+.005,y-.017),(xx+.008,y-.038+.005*abs(k-1))],[.003,.004,.002],tag,None,off=.008)
    gown([(.120,.333,.66),(.254,.238,.758),(.482,.185,.804),(.692,.134,.836),(.905,.047,.930)],13,.088,.008)
    checks=['Head','Veil spar.-1','Veil spar.1','Veiled presence 1','Veiled presence 3'];notes=['Semi-translucent skin hangs in two physical leaves from a bent frame. Four separate pressure shapes sit behind the sail.','Fine stress fibres converge around the internal hand and face silhouettes. A trailing reverse drape shelters the feet.']
elif actor=='harl_tench':
    neck='Sweeping eel neck'
    path=[(.443,.361),(.445,.283),(.471,.202),(.520,.141),(.574,.108)]
    for j in range(5):
        shift=(j-2)*.005
        cord('Auditory neck · longitudinal tendon',[(x+shift*(1+.2*k),y+.005*cos(j)) for k,(x,y) in enumerate(path)],[.004,.005,.005,.004,.002],neck,None,off=-.009-.002*sin(j))
    if not registered_face():raise RuntimeError('Harl requires his registered portrait landmarks')
    for side,rootx,rooty,tipx,tipy in [(-1,.491,.172,.371,.090),(1,.557,.131,.664,.203)]:
        key='Ear fin.'+str(side)
        def ear(f,t):
            an=(-.94+1.88*f)*pi*.57
            x=rootx+(tipx-rootx)*t*(.48+.52*cos(an));y=rooty+(tipy-rooty)*t+.046*sin(an)*sin(t*pi*.58)
            q=loc(x,y,'front',-.013);q.y-=H*.014*sin(pi*f)*sin(pi*t);return q
        surface('Blind auricle · closed fin sac',ear,key,None,37,29,.009)
        line=[ear(i/24,1) for i in range(25)];tube3('Cartilaginous rim',line,[.0028+.0024*sin(pi*i/24) for i in range(25)],key)
        for j in range(6):
            f=(j+.5)/6
            tube3('Radial tympanic fibre',[ear(f,t) for t in (.12,.40,.65,.91)],[.0012,.0021,.0018,.0007],key)
    for s,xy in [(-1,(.471,.622)),(1,(.515,.631))]:simple_hand(s,xy,(s*-.13,.98),.99)
    gown([(.280,.372,.539),(.358,.299,.594),(.481,.302,.568),(.665,.269,.593),(.875,.253,.601)],9,.025,.015)
    # Visibly tied fishing mesh on the upper back; crossed cords form actual openings.
    for j in range(8):
        f=j/7
        cord('Net · descending warp',[(.318+.202*f,.30),(.310+.229*f,.38),(.291+.244*f,.459),(.295+.205*f,.508)],[.0013,.002,.002,.0011],'Spine',suture,'back',.015)
        cord('Net · transverse twine',[(.32,.302+.16*f),(.372,.318+.18*f),(.436,.324+.18*f),(.521,.313+.18*f)],[.0013,.0018,.0016,.0010],'Spine',suture,'back',.016)
    checks=['Head',neck,'Ear fin.-1','Ear fin.1','Hand.-1','Hand.1'];notes=['The long, forward craning neck has five cervical tendons and two separately weighted blind ear-fin sacs.','His face is reconstructed from 468 points measured on the canonical painting. Curled wet fingers meet over an overlapping coat.','An open knotted net hangs across the upper back.']
