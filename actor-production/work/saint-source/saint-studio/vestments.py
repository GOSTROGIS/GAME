"""Tailored overmantle, shoulder vanes, rear train and detachable liturgical trim."""
from math import sin,cos,pi
back_paint=bpy.data.images.load(str(rear_path));back_paint.file_format='JPEG';back_paint.pack()
def textile(name,image,metal=.04,rough=.78):
    m=material(name,(.5,.39,.26),metal,rough,True)
    m.node_tree.nodes.get('Image Texture').image=image
    return m
cope=textile('Painted cope · '+actor,tex)
reverse=textile('Rear train · '+actor,back_paint)
# Width, fall, asymmetric cut, front training and original photographic paint coordinates.
coat_data={
 'vesper_cant':(.48,.27,.11,1.88,(.23,.25,.58,.93),(.20,.22,.61,.94)),
 'sister_sile':(.43,.34,-.12,1.82,(.48,.30,.81,.92),(.35,.24,.69,.96)),
 'orrin_wake':(.35,.32,.085,1.80,(.59,.27,.83,.91),(.34,.24,.68,.93))}
width,depth,lean,collar,front_box,rear_box=coat_data[actor]
def uv_rect(box,u,v):return (box[0]+u*(box[2]-box[0]),1-(box[1]+v*(box[3]-box[1])))
def cloth_pt(a,t):
    shoulder=math.exp(-((t-.11)/.095)**2)
    rad=.111+.145*t**.55+.167*shoulder+.22*t*t
    shell=.083+.097*t**.6+.063*shoulder+.21*t**2
    aleft=.5+.5*sin(a)
    if sile:rad*=1.01+.10*t;shell+=.018*shoulder
    if not vesper and not sile:rad*=.88;shell*=.90
    wave=(.012+.027*t)*(.84*sin(14*a+1.4*t)+.37*sin(23*a+2.1*t))+(.012+.017*t)*cos(a*5+5*t+.1)
    return V((sc*((rad+wave)*sin(a)+lean*t*t),sc*(-(shell+wave)*cos(a)+.035+.16*t*t),sc*(collar-(collar-.05)*t+.017*cos(13*a)*t*t+.07*aleft*t*(1-t))))
for back in (False,True):
    vs=[];fs=[];uv=[];keys=[];N=70;L=65
    lo,hi=(pi*.47,pi*1.53) if back else (-pi*.52,pi*.52)
    for i in range(L+1):
        t=i/L
        for j in range(N+1):
            f=j/N;a=lo+(hi-lo)*f
            # Open the front into two distinct lapels below the collar and show the original underdress.
            if not back:a+=(-1 if f<.5 else 1)*(.18+.22*t)*sin(pi*f)
            p=cloth_pt(a,t);vs.append(p);uv.append(uv_rect(rear_box if back else front_box,f,t));keys.append('chest' if t<.41 else 'hips')
    for i in range(L):
        for j in range(N):
            if not back and j==N//2-1:continue
            n=i*(N+1)+j;fs.append((n,n+1,n+N+2,n+N+1))
    geometry(reverse if back else cope,vs,fs,keys,uv)
# Raised couched gold-thread vines, pearl clusters and visibly layered collar points.
for sign in [-1,1]:
    for j in range(3 if vesper else 2):
        a=sign*(.22+.13*j)
        points=[cloth_pt(a+.025*sin(t*14+j),t)+V((0,-.005,0))*sc for t in [.04,.12,.23,.38,.56,.77,.98]]
        pipe(points,[.0029*sc,.0038*sc,.0012*sc],'chest',gold,6,6)
        for i in range(6):
            t=.12+.13*i;p=cloth_pt(a,t)+V((0,-.007,0))*sc
            if j==0:orb(p,(.008*sc,.006*sc,.010*sc),'chest',pearl,9,7)
            q=p+V((sign*.017,-.002,-.024))*sc
            pipe([p,q,q+V((sign*.004,0,-.020))*sc],[.0020*sc,.0034*sc,.0008*sc],'chest',edge,6)
    for i in range(5 if vesper else (4 if sile else 3)):
        a=sign*(.43+i*.225);p=cloth_pt(a,.039);q=cloth_pt(a+sign*.06,.12);tip=cloth_pt(a+sign*.21,.23+i*.009)
        p.y-=.014*sc;q.y-=.019*sc;tip.y-=.018*sc
        strip([p,q,tip],[.012*sc,.036*sc,.002*sc],'chest',cope,box=(int(W*front_box[0]),int(H*front_box[1]),int(W*front_box[2]),int(H*front_box[3])),fold=.009*sc)
        pipe([p,q,tip],[.0022*sc,.0026*sc,.0006*sc],'chest',edge,6)
    # Tailored back seams splay around scapulae and curl around the trailing hem.
    for j in range(3):
        a=pi+sign*(.24+.22*j)
        points=[cloth_pt(a+.08*sin(5*t+j),t)+V((0,.005,0))*sc for t in [.08,.19,.35,.51,.69,.87,.98]]
        pipe(points,[.0032*sc,.0022*sc], 'hips',brass,6,6)
# Specific attendant emblems survive hand poses and highlight their role from the back.
if sile:
    for j in range(12):
        a=tau*j/12;q=bowl(.48,a)
        tor(q,(cos(a),sin(a),0),(0,0,1),.018*sc,.025*sc,.0021*sc,'vessel',edge,19)
elif not vesper:
    c=V((.008*sc,-.389*sc,Z(1.20)))
    for j in range(8):
        a=tau*j/8;p=oval(.72,a)
        orb(p,(.012*sc,.009*sc,.015*sc),'vessel',pearl,11,7)
else:
    for s in [-1,1]:
        key='wingtip.'+('L' if s==1 else 'R')
        for j in range(7):
            t=j/6;p=V((s*(.59+.11*t),.22+.055*t,2.13+.15*t))*sc
            q=p+V((s*.056,.012,.10-.08*t))*sc
            tor(q,(s,0,.36),(0,.45,1),(.037-.013*t)*sc,(.056-.014*t)*sc,.0036*sc,key,bone,28)
exec(compile(studio_hook.with_name('reliquaries.py').read_text(encoding='utf-8-sig'),'Cranial and wing reconstruction','exec'))
exec(compile(studio_hook.with_name('surface.py').read_text(encoding='utf-8-sig'),'Brocade and flesh','exec'))

