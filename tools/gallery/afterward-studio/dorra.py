# The count keeper carries her abdomen above six human carpi and tooth-tipped digits.
# Remove the fused lower scan and rebuild all six contact points with real front-to-back separation.
bm=bmesh.new();bm.from_mesh(main.data)
remove=[p for p in bm.faces if (1-uv_point(p.calc_center_median())[1])>(.675+.113*cos(uv_point(p.calc_center_median())[0]*6.4-3.1)**2+.038*sin(uv_point(p.calc_center_median())[0]*20))]
bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(main.data);bm.free();main.data.update()
for ob in list(parts):
    if ob.name.startswith(('Blank enamel fingernail','Exposed long digital tendon')):
        parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
spec=[((.325,.415),(.192,.610),(.101,.815),(.077,.847),.30),((.429,.363),(.344,.582),(.282,.775),(.266,.811),.72),
      ((.526,.366),(.452,.582),(.464,.859),(.445,.891),.05),((.592,.412),(.555,.638),(.618,.780),(.608,.820),.69),
      ((.764,.390),(.810,.595),(.802,.850),(.812,.885),.04),((.820,.357),(.917,.565),(.919,.777),(.929,.812),.66)]
for j,(st,el,wr,paw,depth) in enumerate(spec):
    upper='Knuckled limb '+str(j);lower='Wrist '+str(j);digits='Counting hand '+str(j)
    sh=loc(*st,'mid');q=loc(*el,'mid');a=loc(*wr,'mid');fp=loc(*paw,'mid')
    center_y=bounds[0,1]+(bounds[1,1]-bounds[0,1])*depth
    q.y=.57*center_y+.43*sh.y;a.y=center_y;fp.y=center_y-.018*H
    specify(upper,sh,q,'Spine');specify(lower,q,a,upper);specify(digits,a,fp,lower)
    tube3('Proximal muscular arm '+str(j),[sh,sh.lerp(q,.37)+V((0,-.012*H,.022*H)),sh.lerp(q,.74),q],[.054,.046,.035,.032],upper)
    tube3('Ulnar shaft and projecting carpus '+str(j),[q,q.lerp(a,.22)+V((.003*H,-.007*H,0)),q.lerp(a,.54),q.lerp(a,.81),a],[.041,.046,.034,.027,.036],lower)
    axis=(fp-a).normalized();right=V((1,0,0));center=a.lerp(fp,.58)
    tube3('Weight-bearing heel of palm',[a,center,fp],[.030,.044,.035],digits)
    for n in range(4):
        xx=(n-1.5)*.021*H;root=fp+right*xx;kn=root+V(((n-1.5)*.007,-.031,-.012))*H;end=kn+V(((n-1.5)*.003,-.029,-.011))*H
        tube3('Weight-bearing phalanges',[root,kn,end],[.0098,.0105,.0068],digits)
        tube3('Opaque arcade of teeth',[end+V((0,-.001*H,.001*H)),end+V((0,-.005,.005))*H,end+V((.002,-.014,.004))*H],[.0062,.0055,.0028],digits,ivory)
        ps=[q.lerp(a,.48)+V((.36*xx,-.015*H,0)),a+V((.55*xx,-.017*H,0)),root+V((0,-.001,.005))*H]
        tube3('Digital extensor thread',ps,[.0018,.0026,.0013],lower)
    tube3('Splayed fifth digit',[a.lerp(fp,.62)+V((.020*H,0,0)),fp+V((.034,-.004,.002))*H,fp+V((.044,-.017,-.005))*H],[.009,.0077,.0037],digits)
# Embroidered saddle webbing follows the rounded back in continuously changing depth, with fraying at every joint.
for j in range(7):
    y=.185+j*.046
    cord('Transverse saddle seam',[(.28,y+.07),(.40,y+.025),(.53,y),(.65,y+.025),(.74,y+.07)],[.003,.0042,.0048,.0041,.0024],'Spine',None,'back',.006)
    for n in range(7):
        x=.34+n*.052
        cord('Coarse saddle stitch',[(x,y+.018),(x+.009,y+.025)],[.0013,.0013],'Spine',suture,'back',.0095)
for j in range(10):
    f=j/9;x=.25+.51*f
    strip('Overlapping saddle tassels',[(x,.31+.07*cos(f*pi)),(x+.004,.43),(x+.02*sin(j),.55+.022*sin(j))],[.027,.035,.052],'Spine',True,.012,.93)
# Her nose, philtrum and hood edge emerge below the sagging checked bundle.
center=(.755,.396)
def faceplate(f,t):
    x=center[0]+(2*f-1)*(.036+.022*sin(pi*t))*(.65+.35*sin(pi*t));y=.31+.147*t
    q=loc(x,y,'front',-.008)
    xn=(f-.5)*2
    for u,v,sx,sy,h in [(.12,.48,.15,.19,.013),(.18,.60,.17,.07,.016),(-.28,.39,.16,.053,-.006),(.46,.37,.15,.052,-.004),(.16,.73,.29,.03,.004),(-.28,.57,.22,.1,.006)]:
        q.y-=H*h*exp(-.5*((xn-u)/sx)**2-.5*((t-v)/sy)**2)
    return q
if not registered_face():surface('Dorra · upturned nose, chin and sockets',faceplate,'Head',None,44,37,.009)
for j in range(23):
    i=j/22;xx=.697+.110*i
    cord('Greasy hair beneath turban',[(xx,.299+.025*sin(pi*i)),(xx-.013,.310+.022*sin(pi*i)),(xx-.016,.339+.028*sin(pi*i))],[.002,.0035,.0011],'Head')
checks=['Head','Counting hand 0','Counting hand 2','Counting hand 5','Knuckled limb 4']
notes=['Six modeled arm, wrist and hand chains have separate ground contacts and tooth-shaped nail beds.','Checked saddle bands wrap her broad back, with short offset flaps and visible saddle stitches.','The upturned face and brow sit under greasy locks and a weighted head wrap.']

# The blanket sits over a curved sacrum, then hangs between the far limbs in an uneven, lined hem.
def rump(f,t):
    e=2*f-1;w0=np.interp(t,[0,.22,.52,.80,1],[.17,.25,.32,.34,.35])
    x=.514+e*w0
    y=.15+(.53+.025*sin(15*f)-.078*e*e)*t+.065*e*e*(1-t)
    q=loc(x,y,'back');aver=np.mean([loc(x+dx,y+dy,'back').y for dx,dy in [(0,0),(.020,0),(-.020,0),(0,.018),(0,-.018)]])
    q.y=aver+H*(.012+.009*sin(5*pi*f+t*2)+.008*sin(12*pi*f-t))
    return q
r=surface('Hanging saddle blanket · rounded rump',rump,'Spine',None,49,39,-.006,lambda f,t:t>.89 and (abs(f-.202)<.018 or abs(f-.66)<.014))
r['reverseFabric']=True
for s in [0,1]:
    line=[rump(s,k/23) for k in range(24)];tube3('Torn bound blanket edge',line,[.0015]*24,'Spine',suture)
for j in range(11):
    u=(j+.29)/11;ps=[rump(u,t)+V((0,.003*H,0)) for t in (.20,.35,.49,.62,.75,.86,.96)]
    tube3('Long running backstitch',ps,[.0014,.0017,.0013,.0012,.0015,.0017,.0012],'Spine',suture)
