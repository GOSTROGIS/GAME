"""Fit a skinned, fully closed actor in the coordinates of its individual portrait.
Run through build.py, which supplies the exported output path and reference painting.
"""
import math,random,hashlib
from math import sin,cos,pi,tau,exp
import bpy
from mathutils import Vector
V=Vector
rng=random.Random(int.from_bytes(hashlib.sha256(actor.encode()).digest()[:4],'little'))
scale=.008
def world(p):return ((p[0]-150)*scale,-p[2]*scale,(300-p[1])*scale)
def curve(points,t):
    a=max(0,min(len(points)-1-.000001,t*(len(points)-1)));i=int(a);f=a-i
    p,q,r,s=(V(points[max(0,min(len(points)-1,j))]) for j in (i-1,i,i+1,i+2))
    return (2*q+(-p+r)*f+(2*p-5*q+4*r-s)*f*f+(-p+3*q-3*r+s)*f**3)*.5
def blend(points,t):
    t=min(.999999,max(0,t))*(len(points)-1);i=int(t);return points[i]*(1-t+i)+points[i+1]*(t-i)
def pair(parts):return [tuple(parts[i:i+2]) for i in range(0,len(parts),2)]
def p3(p,d):return V((p[0],p[1],d))
hx,hy,hw,hh=spec['head']; cx,cy,wx,wy,kx,ky=spec['body'];ht0,ht1=spec['hem'];kind=spec['type']
arms=[[p3(p,d) for p,d in zip(pair(a),[1,8,20+i*1.5])] for i,a in enumerate(spec['arms'])]
wings=[pair(w) for w in spec['wings']]
tx,ty,ux,uy=spec['tool'];seated=kind=='mask'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
pic=bpy.data.images.load(str(ref));pic.name=actor+' · individual illustrated surface';pic.file_format='JPEG';pic.pack()
def mat(name,color,metal=0,rough=.62,painted=False):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1);s=m.node_tree.nodes['Principled BSDF']
    s.inputs['Base Color'].default_value=(*color,1);s.inputs['Metallic'].default_value=metal;s.inputs['Roughness'].default_value=rough
    if painted:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=pic;t.interpolation='Linear';m.node_tree.links.new(t.outputs[0],s.inputs['Base Color'])
    return m
paint=mat('Portrait · linen and living skin',(.7,.49,.32),.035,.79,True)
pinion=mat('Portrait · nacre and wing membrane',(.53,.42,.32),.14,.51,True)
hair=mat('Dark umber hair',(.086,.045,.026),.04,.58)
gold=mat('Rubbed gold',(.48,.253,.069),.78,.36)
rim=mat('Pale rubbed edge',(.66,.411,.167),.63,.36)
bone=mat('Ivory and tendon',(.53,.41,.285),.075,.47)
silk=mat('Smoky filigree',(.15,.102,.066),.32,.61)
linen=mat('Linen lining',(.36,.26,.157),.013,.86)
pearl=mat('Opal reliquary',(.53,.473,.395),.19,.27)
glass=mat('Old silvered glass',(.46,.55,.48),.52,.17)
web=mat('Translucent dark wing veins',(.26,.116,.078),.05,.48)
arm=bpy.data.armatures.new(actor+' · anatomical armature');rig=bpy.data.objects.new(actor,arm);scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def joint(name,a,b,parent=None):
    j=arm.edit_bones.new(name);j.head=world(a);j.tail=world(b)
    if parent:j.parent=arm.edit_bones[parent]
joint('root',(wx,294,0),(wx,259,0));joint('hips',(wx,wy+48,0),(wx,wy,0),'root')
joint('chest',(wx,wy,0),(cx,cy,0),'hips');joint('neck',(cx,cy+3,0),(hx,hy+hh*.65,1),'chest');joint('head',(hx,hy+hh*.65,1),(hx,hy-hh,0),'neck')
for i,side in enumerate(['R','L']):
    sh,el,wr=arms[i];joint('upper.'+side,sh,el,'chest');joint('fore.'+side,el,wr,'upper.'+side);joint('hand.'+side,wr,wr+V((0,8,1)),'fore.'+side)
    base=p3((cx+(-1 if i==0 else 1)*15,cy+8),-11);car,mid,tip=wings[i];joint('wing.'+side,base,p3(car,-22),'chest');joint('pinions.'+side,p3(car,-22),p3(tip,-26),'wing.'+side)
    xx=kx+(-1 if i==0 else 1)*12
    joint('thigh.'+side,(wx+(-1 if i==0 else 1)*8,wy+24,0),(xx,207,4),'hips');joint('shin.'+side,(xx,207,4),(xx,281,4),'thigh.'+side)
joint('halo',(hx,hy+4,-12),(hx,hy-22,-12),'head');joint('implement',arms[1 if kind in ['scale','fan','book','clock','oar'] else 0][-1],p3((tx,ty),21),'hand.'+('L' if kind in ['scale','fan','book','clock','oar'] else 'R'))
bpy.ops.object.mode_set(mode='OBJECT')
parts={}
def geom(name,material,vs,fs,joint_name,uv=None):
    if not vs:return
    pts,faces,tex,weights=parts.setdefault((name,material),([],[],[],[]));n=len(pts);pts.extend(world(p) for p in vs)
    faces.extend(tuple(n+i for i in f) for f in fs);tex.extend(uv if uv is not None else [proj(p) for p in vs]);weights.extend([joint_name]*len(vs))
def proj(p):return (max(.004,min(.996,p[0]/300)),max(.004,min(.996,1-p[1]/300)))
def patch(p,t,a,domain):
    if domain=='hair':x,y=hx-hw*.7,hy-hh*.38;sw,sh=hw*.32,hh*.25
    elif domain=='wings':
        cc=wings[0][0];x,y=(cc[0]*.75+cx*.25),(cc[1]*.6+cy*.4);sw,sh=4,9
    elif domain=='skin':x,y=hx,hy+hh*.66;sw,sh=hw*.25,hh*.16
    else:x,y=(wx+kx)/2,wy+(ky-wy)*.41;sw,sh=max(3,(ht1-ht0)*.16),max(5,(ky-wy)*.22)
    return proj((x+sw*sin(a*1.7+t*1.1),y+sh*(2*t-1),0))
def pipe(name,points,widths,key,material,n=9,L=18,flat=1,domain='linen'):
    vs=[];uv=[];fs=[];ps=[curve(points,i/L) for i in range(L+1)]
    for i,q in enumerate(ps):
        t=i/L;d=(ps[min(L,i+1)]-ps[max(0,i-1)]).normalized();ax=d.cross(V((0,0,1)))
        if ax.length<.01:ax=d.cross(V((1,0,0)))
        ax.normalize();ay=d.cross(ax).normalized();r=blend(widths,t)
        for j in range(n+1):
            a=tau*j/n;v=q+ax*(r*cos(a))+ay*(r*flat*sin(a));vs.append(v);uv.append(proj(v) if v[2]>=q[2]-.1 else patch(v,t,a,domain))
    for i in range(L):
        for j in range(n):
            a=i*(n+1)+j;fs.append((a,a+1,a+n+2,a+n+1))
    fs.extend([tuple(range(n-1,-1,-1)),tuple(range(L*(n+1),L*(n+1)+n))]);geom(name,material,vs,fs,key,uv)
def orb(name,c,rad,key,material,n=12,L=8):
    vs=[];fs=[]
    for i in range(L+1):
        b=pi*i/L
        for j in range(n+1):
            a=tau*j/n;vs.append(V(c)+V((rad[0]*cos(a)*sin(b),-rad[1]*cos(b),rad[2]*sin(a)*sin(b))))
    for i in range(L):
        for j in range(n):
            x=i*(n+1)+j;fs.append((x,x+n+1,x+n+2,x+1))
    geom(name,material,vs,fs,key)
def loop(name,c,rx,ry,key,material,r=.45,n=48,ztilt=0):
    ps=[V(c)+V((rx*cos(tau*j/n),ry*sin(tau*j/n),ztilt*sin(tau*j/n))) for j in range(n+1)]
    pipe(name,ps,[r,r],key,material,6,n)
def loft(name,rows,key,material,fold=0,number=12,phase=0,domain='linen',L=30,N=62,facial=False):
    vs=[];uv=[];fs=[]
    for i in range(L+1):
        t=i/L; xx,yy,dd,rw,rd=[blend([row[k] for row in rows],t) for k in range(5)]
        for j in range(N+1):
            a=-pi+tau*j/N;w=fold*(.35+.65*t)*(.70*sin(number*a+.87*t+phase)+.32*sin((number+3)*a-t*.5))
            dx=sin(a)*(rw+w);dep=cos(a)*(rd+w*.8)
            if facial and cos(a)>0:
                # Sculpt bridge, nose tip, paired sockets, cheek and lower lip.
                xnorm=dx/hw
                for x0,t0,ww,hh0,h in [(.20,.47,.115,.16,3.2),(.22,.61,.16,.067,3.7),(.19,.73,.25,.035,1.25),(-.25,.42,.16,.048,-1.35),(.43,.41,.15,.051,-1.0),(-.28,.56,.22,.12,1.65)]:
                    dep+=h*exp(-.5*((xnorm-x0)/ww)**2-.5*((t-t0)/hh0)**2)
            v=V((xx+dx,yy+(w*.41 if t>.72 else 0),dd+dep));vs.append(v)
            uv.append(proj(v) if cos(a)>-.10 else patch(v,t,a,domain))
    for i in range(L):
        for j in range(N):
            a=i*(N+1)+j;fs.append((a,a+N+1,a+N+2,a+1))
    fs.extend([tuple(range(N)),tuple(range(L*(N+1)+N-1,L*(N+1)-1,-1))]);geom(name,material,vs,fs,key,uv)
def ribbon(name,ps,widths,key,material,fold=.8,trim=False,back=False,split=False):
    vs=[];uv=[];fs=[];L=25;N=8;edge=[[],[]]
    for i in range(L+1):
        t=i/L;p=curve(ps,t);w=blend(widths,t);d=curve(ps,min(.999,t+.015))-curve(ps,max(0,t-.015));u=V((-d.y,d.x,0))
        if u.length<.001:u=V((1,0,0))
        u.normalize()
        for j in range(N+1):
            f=j/N*2-1;v=p+u*(w*f)+V((0,0,(fold*sin(1.5*pi*f+t*2)+.6*fold*cos(f*pi))*(1-.35*t)));vs.append(v)
            uv.append(patch(v,t,f*pi,'linen') if back else proj(v))
            if j in (0,N):edge[int(j==N)].append(v)
    for i in range(L):
        for j in range(N):
            k=i*(N+1)+j
            if split and j in (1,5) and i in (18,19,20):continue
            fs.append((k,k+1,k+N+2,k+N+1))
    geom(name,material,vs,fs,key,uv)
    if trim:
        for ed in edge:pipe(name+' · bound edge',ed,[.38,.44,.16],key,rim,5,22)
# Body and clothing landmarks follow the painted shoulders, seat, and individual train.
ys=[cy-10,cy+4,cy+19,wy-16,wy,wy+13];rw=[hw*.66,hw*1.62,hw*1.9,hw*1.35,hw*1.26,hw*1.48]
loft('Bodice · raised embroidered silk',[(hx+(wx-hx)*i/5,y,0,rw[i],rw[i]*.62) for i,y in enumerate(ys)],'chest',paint,1.1,11)
hem=(ht0+ht1)/2;wid=(ht1-ht0)/2
skirt=[(wx,wy-3,-1,hw*1.25,10),(wx,wy+20,-1,hw*1.75,13),(wx+(kx-wx)*.6,(wy+ky)*.5,-1,hw*(2.16 if not seated else 2.9),17 if not seated else 32),(kx,ky-20,0,wid*.64,21 if not seated else 36),(hem,ky+11,-2,wid*.83,27),(hem,294,-4,wid,34)]
loft('Full skirt · bias-cut flutes',skirt,'hips',paint,3.3 if not seated else 5,17,rng.random()*3,L=42,N=96)
# The back is tailored separately around the scapulae and down to the train.
for i,side in enumerate(['R','L']):
    sign=2*i-1; sh,el,wr=arms[i];ks='upper.'+side;kf='fore.'+side;kh='hand.'+side
    pipe('Upper sleeve', [sh,p3(((sh.x+el.x)/2,(sh.y+el.y)/2),3),el],[hw*.93,hw*.69,hw*.58],ks,paint,20,19,.90)
    pipe('Sleeve turnback',[el,el.lerp(wr,.30),el.lerp(wr,.68),wr],[hw*.76,hw*.65,hw*.47,hw*.34],kf,paint,20,18,.83)
    cuff=el.lerp(wr,.48);fall=28+(23 if i==0 else 10)+rng.uniform(-6,15)
    ribbon('Hanging lined sleeve',[sh+V((0,0,4)),el+V((0,0,7)),cuff+V((sign*6,fall*.37,2)),el+V((sign*7,fall,0))],[hw*.57,hw*.78,hw*.68,hw*.32],ks,paint,1.45,True,split=True)
    # Palm, knuckles, four articulated-looking tapering digits and folded thumb.
    handdir=(wr-el).normalized()
    if kind in ['fan','lenses','candle','oar','spindle','keys','clock','crook','mask']:
        handdir=V((.08*sign,.90,.26)).normalized()
    end=wr+handdir*hw*.66;orb('Palm',end,(hw*.35,hw*.48,hw*.21),kh,paint)
    for j in range(4):
        offset=(j-1.5)*hw*.143
        a=end+V((offset,1,1.5));b=a+handdir*hw*(.55+.09*sin(j+1));c=b+V((-.95*sign,2,-1.6))
        pipe('Individual fingers',[a,b,c],[hw*.095,hw*.082,hw*.03],kh,paint,8,7,.86,'skin')
    pipe('Opposed thumb',[wr+V((0,0,1)),end+V((-sign*hw*.38,-1,2)),end+V((-sign*hw*.32,hw*.18,4))],[hw*.14,hw*.1,.37],kh,paint,8,8,.9,'skin')
    ribbon('Rear shoulder cope',[(sh.x,sh.y,-7),(sh.x+sign*5,wy-8,-12),(wx+sign*20,wy+52,-18),(hem+sign*wid*.52,290,-26)],[hw*.65,hw*.86,hw*.97,hw*1.1],'chest',paint,2.2,True,True)
    robe_front=[(sh.x,sh.y+1,8),(wx+sign*9,wy,13),(kx+sign*wid*.25,ky-27,19),(hem+sign*wid*.60,290,16)]
    ribbon('Liturgical stole',robe_front,[hw*.55,hw*.4,hw*.6,hw*.86],'chest',paint,1.3,True,split=True)
    for j in range(7):
        q=curve(robe_front,.11+j*.123);orb('Worn seed pearls',q+V((0,0,1.3)),(.62,.8,.5),'chest',pearl,8,5)
    legx=kx+sign*hw*1.20;hip=(wx+sign*8,wy+15,2);knee=(legx+sign*1.6,206,5);ank=(legx,282,4)
    pipe('Leg under open skirt',[hip,knee],[7,5],'thigh.'+side,paint,14,10,.97)
    pipe('Shin',[knee,ank],[5.1,3.4],'shin.'+side,paint,14,10,.96)
    orb('Foot and instep',(legx+sign*1.3,286,9),(4.6,4.8,9.5),'shin.'+side,paint)
# Tapered volumetric head and neck with projection confined to the front of the bust.
pipe('Turned neck',[(cx,cy+5,1),(hx-2,hy+hh+7,2),(hx,hy+hh*.65,3)],[hw*.61,hw*.43,hw*.55],'neck',paint,19,18,.95,'skin')
rows=[]
for t,wr,dr in [(0,.14,.11),(.08,.65,.64),(.21,.92,.86),(.33,1,.94),(.47,.92,.96),(.60,.85,.88),(.75,.72,.72),(.89,.54,.54),(1,.22,.37)]:
    rows.append((hx+hw*(.18*t-.12),hy+hh*(2*t-1),3+1.4*t,wr*hw,dr*hw*.88))
loft('Portrait bust · nose, sockets and jaw',rows,'head',paint,0,0,domain='hair',L=42,N=72,facial=True)
for i in range(23):
    a=(i+.3)*pi/23+pi/2;length=hh*rng.uniform(1.2,2.9);x=hx+hw*sin(a);dp=3+cos(a)*hw*.90
    pipe('Individually braided locks',[(hx+hw*.56*sin(a),hy-hh*.77,dp),(x,hy-hh*.15,dp-1),(x+1.7*sin(i),hy+hh*.76,dp-2),(x+rng.uniform(-4,4),hy+length,dp-3)],[1.1,1.7,1.32,.14],'head',paint if i%3 else hair,7,15,.72,'hair')
for i,s in enumerate([-1,1]):
    x=hx+s*hw*.92
    pipe('Temple thorn',[(x,hy-1,3),(x+s*5,hy-3,-1),(x+s*(8+2*i),hy-9,-5),(x+s*8,hy-15,-8)],[1.8,1.5,.8,.05],'head',bone,9,15)
    for j in range(2+i):
        orb('Temple nacre',(x+s*(j*.8),hy+1.8*j,3),(.75,1,.58),'head',pearl)
# Spun wire rings vary in radius, spoke count and secondary arcs, framed behind the face.
halo=V((hx-1,hy,-14));hr=hw*(1.77 if not seated else 1.52)
loop('Halo · structural ring',halo,hr,hr*1.04,'halo',gold,.52)
loop('Halo · inner beading',halo+V((0,0,.7)),hr*.87,hr*.9,'halo',rim,.24)
spokes=11+sum(ord(c) for c in actor)%9
for i in range(spokes):
    a=tau*i/spokes;d=V((cos(a),sin(a),0))
    pipe('Halo · riveted spokes',[halo+d*hr*.87,halo+d*hr,halo+d*(hr+(3 if i%2 else 6))],[.32,.49,.07],'halo',gold,6,5)
    if i%2==0:orb('Halo · pearl beads',halo+d*hr,(.74,.74,.80),'halo',pearl)
