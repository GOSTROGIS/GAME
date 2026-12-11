"""Sculpt all three Infirmary saints from their checked-in portrait and ward art.

Blender 4.5 LTS: blender -b --python-exit-code 1 -P tools/gallery/saints/build.py -- vesper_cant
"""
from pathlib import Path
import sys, math, random
import bpy
from mathutils import Vector, Quaternion, Matrix

here=Path(__file__).resolve().parent
repo=here.parents[2]
actor=sys.argv[sys.argv.index('--')+1]
vesper=actor=='vesper_cant'
sile=actor=='sister_sile'
if actor not in ('vesper_cant','sister_sile','orrin_wake'):raise ValueError(actor)
art=repo/'site/infirmary'
out=(repo/'site/fight/assets/vesper-cant.glb') if vesper else art/'saints'/(actor.replace('_','-')+'.glb')
out.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
rng=random.Random({'vesper_cant':71,'sister_sile':41,'orrin_wake':99}[actor])
V=Vector
tau=math.tau
tex=bpy.data.images.load(str(art/(actor+'.webp')))
# PNG is a core glTF texture format and imports directly in Blender and Three.
tex.file_format='PNG';tex.pack()
H=580;W=round(tex.size[0]*580/tex.size[1])
def material(name,col,metal=0,rough=.62,artwork=False,nacre=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    s=m.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*col,1);s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
    if nacre:s.inputs['Coat Weight'].default_value=.28;s.inputs['Coat Roughness'].default_value=.27;s.inputs['Thin Film Thickness'].default_value=310*nacre
    if artwork:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=tex;t.interpolation='Linear';m.node_tree.links.new(t.outputs[0],s.inputs['Base Color'])
    return m
face=material('Portrait-mapped pearlescent complexion',(.68,.54,.40),.04,.39,True,.15)
fabric=material('Undyed linen with painted weave',(.58,.48,.34),0,.91,True)
wing=material('Ivory nacre with original painted grain',(.8,.65,.45),.15,.36,True,.39)
bone=material('Aged ivory filigree',(.57,.385,.239),.15,.48,False,.22)
pearl=material('Milky nacre',(.74,.616,.493),.13,.29,False,.46)
skin=material('Mutated pearl and ochre skin',(.52,.357,.238),.10,.43,False,.20)
gold=material('Antique leaf gold',(.55,.299,.089),.81,.37)
edge=material('Burnished gold edge',(.72,.46,.17),.80,.29)
brass=material('Deep chased brass',(.30,.16,.066),.72,.48)
dark=material('Deep linen folds',(.24,.173,.103),.01,.89)
vellum=material('Worn ivory lining',(.56,.439,.302),0,.85)
silver=material('Hospice basin interior',(.55,.41,.23),.74,.24)
glass=material('Smoked medicinal glass',(.21,.193,.136),.29,.27)
# Actor-local paint patches use coordinates on each source crop displayed at height 580.
clothBox=(39,211,198,367) if vesper else ((218,371,289,536) if sile else (268,226,318,369))
featherBox=(382,34,509,105) if vesper else ((9,202,122,285) if sile else (60,174,110,268))
linen=bpy.data.images.load(str(here/'textures'/(actor+'-linen.jpg')));linen.pack()
fabric.node_tree.nodes.get('Image Texture').image=linen
def uvbox(box,u,v):
    if box==clothBox:return (u*2.16,v*2.84)
    x0,y0,x1,y1=box
    return ((x0+(x1-x0)*u)/W,1-(y0+(y1-y0)*v)/H)
meshes={}
def geometry(mat,pts,faces,key,uvs=None):
    vertices,polys,weights,uv=meshes.setdefault(mat,([],[],[],[]));base=len(vertices)
    vertices.extend([tuple(p) for p in pts]);polys.extend([tuple(base+i for i in f) for f in faces]);weights.extend([key]*len(pts) if isinstance(key,str) else key)
    uv.extend(uvs if uvs is not None else [(0,0)]*len(pts))
def path(points,sub=5):
    points=[V(p) for p in points];out=[]
    for i in range(len(points)-1):
        a,b,c,d=[points[min(len(points)-1,max(0,j))] for j in (i-1,i,i+1,i+2)]
        for j in range(sub):
            t=j/sub;out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out+[points[-1]]
def lerp(values,f):
    t=max(0,min(1,f))*(len(values)-1);i=min(len(values)-2,int(t));return values[i]*(1-t+i)+values[i+1]*(t-i)
def pipe(points,radii,key,mat,seg=8,sub=4,flat=1):
    ps=path(points,sub);verts=[];faces=[]
    for i,p in enumerate(ps):
        d=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized();u=d.cross(V((0,1,0)) if abs(d.y)<.85 else V((1,0,0))).normalized();v=d.cross(u)
        radius=lerp(radii,i/(len(ps)-1))
        for j in range(seg):
            a=tau*j/seg;verts.append(p+radius*(math.cos(a)*u+math.sin(a)*v*flat))
    for i in range(len(ps)-1):
        for j in range(seg):faces.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    faces.extend([tuple(reversed(range(seg))),tuple(range(len(verts)-seg,len(verts)))]);geometry(mat,verts,faces,key)
def orb(c,r,key,mat,N=13,L=9):
    c=V(c);verts=[];faces=[]
    for i in range(L+1):
        p=math.pi*i/L
        for j in range(N):
            a=tau*j/N;verts.append(c+V((r[0]*math.sin(p)*math.cos(a),r[1]*math.sin(p)*math.sin(a),r[2]*math.cos(p))))
    for i in range(L):
        for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    geometry(mat,verts,faces,key)
def tor(c,u,v,rx,ry,r,key,mat,N=60):
    c,u,v=V(c),V(u),V(v);ps=[c+rx*u*math.cos(tau*j/N)+ry*v*math.sin(tau*j/N) for j in range(N+1)]
    pipe(ps,[r,r],key,mat,7,1)
def cloth(rows,key,mat=fabric,box=None,seg=70,wav=13,amplitude=.037):
    # Rows are horizontal ellipses from top to hem. Gathered linen opens toward the floor.
    verts=[];faces=[];uv=[];box=box or clothBox
    for i,(x,y,z,rx,ry) in enumerate(rows):
        t=i/(len(rows)-1)
        for j in range(seg+1):
            a=tau*j/seg;w=amplitude*(.30+.70*t)*(.64*math.cos(a*wav+.41*t)+.32*math.sin(a*(wav+3)-t))
            zz=z+(.008+.017*t)*math.sin(a*7+.37)*t*t
            verts.append((x+(rx+w)*math.cos(a),y+(ry+w)*math.sin(a),zz))
            uv.append(uvbox(box,.5+.46*math.sin(a*3+.19),t))
    for i in range(len(rows)-1):
        for j in range(seg):a=i*(seg+1)+j;faces.append((a,a+1,a+seg+2,a+seg+1))
    geometry(mat,verts,faces,key,uv)
def strip(ps,widths,key,mat=fabric,box=None,fold=.012):
    curve=path(ps,5);verts=[];faces=[];uv=[];box=box or clothBox
    for i,p in enumerate(curve):
        t=i/(len(curve)-1);w=lerp(widths,t)
        for j in range(9):
            v=j/4-1;verts.append(p+V((v*w,fold*(v*v+.46*math.sin(t*6+v*4)),.008*math.cos(t*5+v*2))));uv.append(uvbox(box,j/8,t))
    for i in range(len(curve)-1):
        for j in range(8):a=i*9+j;faces.append((a,a+1,a+10,a+9))
    geometry(mat,verts,faces,key,uv)
arm=bpy.data.armatures.new('Saint anatomical skeleton');rig=bpy.data.objects.new(actor.replace('_',' ').title(),arm);scene.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
def joint(n,a,b,parent=None):
    j=arm.edit_bones.new(n);j.head=a;j.tail=b
    if parent:j.parent=arm.edit_bones[parent]
z=2.22 if vesper else 1.82
sc=z/2.22
def Z(t):return t*sc
joint('root',(0,0,.03),(0,0,Z(.64)));joint('hips',(0,0,Z(.65)),(0,0,Z(1.08)),'root');joint('chest',(0,0,Z(1.04)),(0,0,Z(1.76)),'hips');joint('neck',(0,0,Z(1.75)),(.014,-.013,Z(1.95)),'chest');joint('head',(.014,-.013,Z(1.95)),(.015,-.018,Z(2.20)),'neck');joint('halo',(0,.10,Z(2.12)),(0,.10,Z(2.47)),'head')
wrists={};elbows={};shoulders={}
for side,s in [('L',1),('R',-1)]:
    shoulder=V((s*.219*sc,0,Z(1.72)))
    elbow=V((s*(.39 if vesper else .30)*sc,-.061*sc,Z(1.40 if vesper else 1.26)))
    wrist=V((s*(.60 if vesper else (.245 if sile else .34))*sc,(-.326 if vesper else -.37)*sc,Z(1.32 if vesper else 1.22)))
    shoulders[side]=shoulder;elbows[side]=elbow;wrists[side]=wrist
    joint('arm.'+side,shoulder,elbow,'chest');joint('forearm.'+side,elbow,wrist,'arm.'+side);joint('hand.'+side,wrist,wrist+V((s*.07,-.09,.01))*sc,'forearm.'+side)
    joint('thigh.'+side,(s*.105*sc,0,Z(.93)),(s*.12*sc,-.015,Z(.48)),'hips');joint('shin.'+side,(s*.12*sc,-.015,Z(.48)),(s*.137*sc,-.02,Z(.08)),'thigh.'+side)
    joint('wing.'+side,(s*.15*sc,.095*sc,Z(1.66)),(s*.62*sc,.21*sc,Z(2.12 if vesper else 1.78)),'chest')
    joint('wingtip.'+side,(s*.62*sc,.21*sc,Z(2.12 if vesper else 1.78)),(s*1.04*sc,.34*sc,Z(2.31 if vesper else 1.38)),'wing.'+side)
joint('vessel',(0,-.32*sc,Z(1.21)),(.15*sc,-.32*sc,Z(1.21)),'chest')
bpy.ops.object.mode_set(mode='OBJECT')
# Each cross-section follows the actual forehead, cheek, nose, lips and chin boundary of the close-up.
faceData={
 'vesper_cant':((179,47,306,179),[(.065,.57,.64),(.095,.46,.72),(.16,.39,.80),(.24,.355,.85),(.31,.338,.87),(.365,.324,.90),(.405,.318,.92),(.43,.314,.918),(.47,.31,.90),(.505,.305,.904),(.54,.312,.93),(.57,.322,.92),(.60,.34,.935),(.635,.36,.922),(.67,.414,.89),(.70,.48,.83),(.725,.56,.76),(.733,.62,.70)],[(.55,.315,.055,.025,-.010),(.755,.338,.038,.031,-.011),(.70,.32,.030,.088,.020),(.764,.395,.047,.034,.040),(.74,.493,.077,.019,.015),(.75,.537,.077,.018,.015),(.71,.623,.085,.046,.021)]),
 'sister_sile':((206,45,343,198),[(.096,.49,.57),(.14,.441,.665),(.19,.414,.74),(.25,.419,.801),(.30,.446,.839),(.36,.478,.839),(.393,.493,.854),(.432,.488,.927),(.458,.49,.918),(.484,.488,.885),(.51,.478,.879),(.545,.481,.913),(.57,.494,.895),(.591,.50,.924),(.62,.514,.925),(.654,.55,.95),(.696,.606,.934),(.722,.674,.886),(.739,.731,.817)],[(.68,.371,.054,.022,-.010),(.82,.42,.033,.066,.024),(.885,.45,.032,.025,.028),(.825,.566,.060,.018,.012),(.84,.605,.057,.019,.013),(.81,.67,.066,.035,.020)]),
 'orrin_wake':((147,42,249,164),[(.13,.50,.58),(.161,.443,.64),(.22,.41,.721),(.28,.394,.766),(.32,.385,.807),(.37,.390,.838),(.40,.394,.873),(.448,.385,.883),(.47,.376,.859),(.51,.377,.858),(.538,.382,.882),(.569,.386,.878),(.605,.408,.903),(.637,.437,.917),(.663,.49,.884),(.692,.553,.841),(.718,.627,.773),(.723,.676,.722)],[(.566,.33,.064,.023,-.011),(.782,.345,.030,.020,-.008),(.75,.38,.037,.071,.022),(.823,.44,.037,.027,.033),(.774,.527,.062,.018,.015),(.782,.566,.064,.016,.013),(.735,.653,.078,.035,.02)])}
box,rows,lmarks=faceData[actor];xmin=min(a for y,a,b in rows);xmax=max(b for y,a,b in rows);top=rows[0][0];bottom=rows[-1][0];faceHeight=(.278 if vesper else .292)*sc
faceWidth=faceHeight*(xmax-xmin)*(box[2]-box[0])/((bottom-top)*(box[3]-box[1]))
def faceRow(y):
    for (y0,a,b),(y1,c,d) in zip(rows,rows[1:]):
        if y<=y1:
            f=(y-y0)/(y1-y0);return a+f*(c-a),b+f*(d-b)
    return rows[-1][1:]
def facePoint(x,y):
    a,b=faceRow(y);t=min(1,max(0,(x-a)/max(.00001,b-a)))
    zf=(y-top)/(bottom-top)
    vx=(x-(xmin+xmax)*.50)*faceWidth/(xmax-xmin)+.023*sc
    bulge=(.034+.056*max(0,math.sin(math.pi*zf))**.71)*max(0,math.sin(math.pi*t))**.75
    depth=-.038*sc-sc*bulge
    for cx,cy,rx,ry,height in lmarks:
        depth-=sc*.58*height*math.exp(-.5*((x-cx)/rx)**2-.5*((y-cy)/ry)**2)
    return V((vx,depth,Z(2.25)-zf*faceHeight))
def portraitUV(x,y):
    return uvbox(box,x,y)
vs=[];uv=[];fs=[];L=66;N=42
for i in range(L+1):
    y=top+(bottom-top)*i/L;a,b=faceRow(y)
    for j in range(N+1):
        x=a+(b-a)*j/N;vs.append(facePoint(x,y));uv.append(portraitUV(x,y))
for i in range(L):
    for j in range(N):
        a=i*(N+1)+j;fs.append((a,a+N+1,a+N+2,a+1))
geometry(face,vs,fs,'head',uv)
# Full rear of the skull meets the two edges of the modeled portrait.
verts=[];faces=[]
for i in range(L+1):
    y=top+(bottom-top)*i/L;left,right=faceRow(y);l,r=facePoint(left,y),facePoint(right,y);c=(l+r)*.5;hw=(r.x-l.x)*.5
    for j in range(30):
        a=math.pi*j/29;verts.append(V((c.x-hw*math.cos(a),l.y+.13*sc*math.sin(a)*max(.07,math.sin(math.pi*i/L))**.43,c.z)))
for i in range(L):
    for j in range(29):
        a=i*30+j;faces.append((a,a+1,a+31,a+30))
geometry(skin,verts,faces,'head')
# Raised gilt fissures follow the porcelain on cheeks and brow, with finer branching cracks.
for ps in ([[(.445,.187),(.418,.251),(.432,.288),(.392,.347),(.402,.410),(.365,.465)],[(.410,.417),(.479,.462),(.462,.524),(.493,.580),(.475,.637)],[(.791,.19),(.757,.251),(.781,.283)],[(.48,.58),(.56,.626),(.555,.648)]] if vesper else [[(.513,.228),(.529,.286),(.508,.322)],[(.57,.449),(.564,.487),(.606,.533),(.598,.578),(.638,.625)],[(.601,.568),(.641,.568),(.676,.597)]]):
    p=[facePoint(x,y)+V((0,-.0012*sc,0)) for x,y in ps];pipe(p,[.0017*sc,.0007*sc],'head',gold,6,3)
neckbottom=V((0,0,Z(1.71)));jaw=V((.037*sc,-.013*sc,Z(2.008)))
pipe([neckbottom,neckbottom+V((0,0,.082*sc)),jaw-V((.015*sc,0,.055*sc)),jaw],[.092*sc,.077*sc,.063*sc,.074*sc],'neck',skin,22,5,.88)
for s in [-1,1]:
    pipe([(s*.065*sc,-.025*sc,Z(1.76)),(s*.051*sc,-.049*sc,Z(1.85)),((.027+s*.045)*sc,-.058*sc,Z(1.992))],[.0031*sc,.0025*sc,.0011*sc],'neck',gold,6)
def boneLace(origin,direction,length,reach,key,phase=0):
    # A pair of perforated ridges with cross-bridges gives negative space through the bone.
    o=V(origin);direction=V(direction).normalized();up=V((0,0,1));side=direction.cross(up).normalized()
    seq=[]
    for i in range(19):
        t=i/18;c=o+direction*(length*t)+up*(reach*math.sin(t*math.pi)-.22*reach*t)+side*(.014*sc*math.sin(4*t+phase));seq.append(c)
    for f in [-1,1]:
        rail=[q+up*(f*.035*sc*(math.sin(i*math.pi/18)**.6)) for i,q in enumerate(seq)];pipe(rail,[.013*sc,.011*sc,.006*sc,.0007*sc],key,bone,8,2)
    for j in range(1,9):
        i=j*2-1;t=i/18;w=.034*sc*math.sin(t*math.pi)**.6
        pipe([seq[i]-up*w,seq[i+1]+side*.006*sc,seq[i+2]+up*w*.8],[.007*sc,.0045*sc,.006*sc],key,bone,7,2)
if vesper:
    for s in (-1,1):
        strip([(s*.046*sc,.041*sc,Z(2.24)),(s*.099*sc,.016*sc,Z(2.16)),(s*.130*sc,.02,Z(1.98)),(s*.176*sc,.050,Z(1.79)),(s*.23*sc,.075,Z(1.70))],[.037*sc,.045*sc,.05*sc,.068*sc,.043*sc],'head',fold=.020*sc)
    c=V((.008*sc,.13*sc,Z(2.17)));rx=.278*sc;rz=.293*sc
    for i in range(3):
        tor(c+V((0,.005*i,0)),(1,0,0),(0,0,1),rx*(1-.17*i),rz*(1-.17*i),.0045*sc,'halo',gold,90)
    for i in range(12):
        a=tau*i/12;ps=[]
        for t in [j/20 for j in range(21)]:
            ang=a+1.17*t;rr=.96*(1-t)+.12*t;ps.append(c+V((rx*rr*math.cos(ang),-.011*sc*math.sin(t*math.pi),rz*rr*math.sin(ang))))
        pipe(ps,[.0049*sc,.0038*sc,.0014*sc],'halo',edge,7,2)
        q=ps[0];pipe([q,q+V((.014*math.cos(a+.3),0,.014*math.sin(a+.3)))*sc,q+V((.029*math.cos(a+.5),0,.029*math.sin(a+.5)))*sc],[.0049*sc,.0036*sc,.0004*sc],'halo',gold,7)
else:
    for s in (-1,1):
        for j in range(4 if sile else 3):
            boneLace((s*.067*sc,.002*sc,Z(2.04+.049*j)),(-.36+.17*s,.99,-.18+.09*j),(.17+.026*j)*sc,(.078 if sile else .048)*sc,'head',j)
        for j in range(7):
            q=V((s*(.070+.007*math.sin(j))*sc,.024*sc,Z(1.87+.037*j)));tor(q,(0,1,0),(0,0,1),(.018+.007*math.sin(j))*sc,.028*sc,.0032*sc,'head' if j>3 else 'neck',bone,20)
# Layered full-length priestly gowns extrapolate the obscured hems in the ward painting.
for i,(radius,depth,upz) in enumerate([(1.0,1.0,.025),(.90,.93,.145)] if vesper else [(1.0,1.0,.02)]):
    profile=[(1.66,.170,.131),(1.53,.216,.136),(1.24,.169,.130),(.99,.184,.143),(.71,.211,.164),(.41,.249,.185),(.16,.285,.216),(upz,.307,.227)]
    cloth([(0,.025*sc,Z(a),b*sc*radius,c*sc*depth) for a,b,c in profile],'hips',wav=15 if vesper else 12,amplitude=.033*sc)
if vesper:
    cloth([(0,0,Z(a),b*sc,c*sc) for a,b,c in [(1.90,.077,.069),(1.82,.19,.11),(1.74,.25,.137),(1.64,.268,.154),(1.54,.223,.142)]],'chest',wav=8,amplitude=.012*sc)
    for s in [-1,1]:
        ps=[(s*.09*sc,-.066*sc,Z(1.84)),(s*.155*sc,-.124*sc,Z(1.71)),(s*.137*sc,-.163*sc,Z(1.46)),(s*.122*sc,-.151*sc,Z(1.12)),(s*.153*sc,-.19*sc,Z(.76)),(s*.170*sc,-.205*sc,Z(.24)),(s*.181*sc,-.227*sc,Z(.075))]
        strip(ps,[.039*sc,.064*sc,.056*sc,.041*sc,.046*sc,.053*sc,.058*sc],'chest',fold=.017)
        for off in [-.040,.039]:
            pipe([V(p)+V((off*sc,-.009,0)) for p in ps],[.0029*sc,.0032*sc],'chest',gold,6)
        for j in range(7):
            c=V(ps[1]).lerp(V(ps[-1]),j/6);orb(c+V((0,-.023*sc,0)),(.023*sc,.018*sc,.025*sc),'chest',pearl)
            tor(c+V((0,-.006*sc,0)),(1,0,0),(0,0,1),.025*sc,.028*sc,.0028*sc,'chest',gold,22)
else:
    for s in (-1,1):
        orb((s*.146*sc,.013*sc,Z(1.67)),(.120*sc,.098*sc,.128*sc),'chest',skin)
        for j in range(8):
            a=tau*j/8;q=V((s*.14*sc,-.060*sc,Z(1.68)))+V((.067*math.cos(a)*sc,-.012*sc,.080*math.sin(a)*sc));tor(q,(1,0,0),(0,0,1),.013*sc,.019*sc,.0045*sc,'chest',bone,17)
    strip([(.043*sc,-.098*sc,Z(1.73)),(.029*sc,-.137*sc,Z(1.48)),(.042*sc,-.152*sc,Z(1.15)),(.036*sc,-.177*sc,Z(.56)),(.061*sc,-.196*sc,Z(.09))],[.085*sc,.084*sc,.093*sc,.126*sc,.134*sc],'chest',fold=.024*sc)
def sleeve(a,b,r0,r1,key,open_end):
    a,b=V(a),V(b);axis=(b-a).normalized();u=axis.cross(V((0,0,1))).normalized();v=axis.cross(u);vs=[];fs=[];uv=[];N=38;L=13
    for i in range(L):
        t=i/(L-1);p=a.lerp(b,t);r=r0*(1-t)+r1*t
        for j in range(N+1):
            angle=tau*j/N;pleat=1+.065*math.cos(7*angle+1.7*t)+.038*math.sin(12*angle-t)
            q=p+r*pleat*(u*math.cos(angle)+v*math.sin(angle));q.z-=(.19 if vesper else .063)*sc*t**2*(.5+.5*math.cos(angle))**1.5
            vs.append(q);uv.append(uvbox(clothBox,.48+.43*math.cos(angle*1.5),t))
    for i in range(L-1):
        for j in range(N):q=i*(N+1)+j;fs.append((q,q+1,q+N+2,q+N+1))
    geometry(fabric,vs,fs,key,uv)
    if open_end:
        ps=vs[-(N+1):];pipe(ps,[.0028*sc,.0028*sc],key,gold,6,1)
for side,s in [('L',1),('R',-1)]:
    shoulder,elbow,wrist=shoulders[side],elbows[side],wrists[side];key='arm.'+side
    pipe([shoulder,shoulder.lerp(elbow,.38),elbow],[.076*sc,.062*sc,.044*sc],key,skin,18)
    pipe([elbow,elbow.lerp(wrist,.44),wrist],[.044*sc,.051*sc,.029*sc],'forearm.'+side,skin,18)
    if vesper:
        sleeve(shoulder,elbow,.102*sc,.112*sc,key,False);sleeve(elbow,wrist.lerp(elbow,.16),.109*sc,.104*sc,'forearm.'+side,True)
        q=elbow.lerp(wrist,.51)
        strip([q,q+V((s*.028,.039,-.19))*sc,q+V((s*.044,.037,-.45))*sc,q+V((s*.023,.075,-.75))*sc],[.066*sc,.081*sc,.068*sc,.031*sc],'forearm.'+side,fold=.023*sc)
    elif not sile:sleeve(elbow,wrist.lerp(elbow,.20),.080*sc,.071*sc,'forearm.'+side,True)
    palm=wrist+V((s*(.057 if vesper else -.037),-.062,.004))*sc
    orb(palm,(.045*sc,.066*sc,.021*sc),'hand.'+side,pearl,16,11)
    for j in range(4):
        x=(j-1.5)*.016;direction=V((s*(.37 if vesper else -.62),-.88,.22 if vesper else .14)).normalized();length=(.101-.013*abs(j-1.5))*sc
        a=palm+V((x,-.035,0))*sc;b=a+direction*length*.47;c=b+direction*length*.36+V((0,0,.007 if vesper else .017))*sc;e=c+direction*length*.20+V((0,0,.011))*sc
        pipe([a,b,c,e],[.010*sc,.0085*sc,.0067*sc,.0034*sc],'hand.'+side,pearl,10)
        if j%2==0:pipe([b,b.lerp(c,.75)],[.0018*sc,.0014*sc],'hand.'+side,gold,5)
    a=palm+V((-s*.024,-.006,0))*sc;pipe([a,a+V((-s*.028,-.022,.004))*sc,a+V((-s*.045,-.044,.015))*sc],[.012*sc,.009*sc,.0045*sc],'hand.'+side,pearl,10)
    pipe([wrist,wrist.lerp(elbow,.044)],[.030*sc,.032*sc],'forearm.'+side,gold,14,2)
    pipe([(s*.105*sc,0,Z(.91)),(s*.12*sc,-.01,Z(.49))],[.064*sc,.044*sc],'thigh.'+side,skin,14,3)
    pipe([(s*.12*sc,-.01,Z(.49)),(s*.137*sc,-.01,Z(.10))],[.045*sc,.031*sc],'shin.'+side,skin,14,3)
    orb((s*.137*sc,-.053*sc,Z(.062)),(.048*sc,.105*sc,.043*sc),'shin.'+side,skin)
def feather(a,b,width,bend,key,phase):
    a,b,bend=V(a),V(b),V(bend);axis=(b-a).normalized();u=V((-axis.z,0,axis.x)).normalized()
    vs=[];fs=[];uv=[];L=20;N=7;center=[]
    for i in range(L):
        t=i/(L-1);p=a.lerp(b,t)+bend*math.sin(t*math.pi);center.append(p)
        w=width*max(.012,math.sin(math.pi*t**.84)**.73)*(1-.18*t)
        for j in range(N):
            s=2*j/(N-1)-1;ripple=1+.036*math.sin(11*t+phase+2*s)+.022*math.sin(47*t+phase)
            v=p+u*s*w*ripple+V((0,(.24*s*s-.058)*w+.012*sc*math.sin(t*5+phase)*s,0));vs.append(v)
            uv.append(uvbox(featherBox,.50+.43*s,.08+.82*t))
    front=list(vs);vs.extend(v+V((0,.005*sc,0)) for v in front);uv.extend(uv[:])
    for i in range(L-1):
        for j in range(N-1):
            n=i*N+j;f=(n,n+1,n+N+1,n+N);fs.append(f);fs.append(tuple(v+L*N for v in reversed(f)))
        for j in [0,N-1]:
            n=i*N+j;fs.append((n,n+N,n+N+L*N,n+L*N))
    geometry(wing,vs,fs,key,uv);pipe([q+V((0,-.009*sc,0)) for q in center],[.0049*sc,.0035*sc,.00052*sc],key,pearl,6,1)
for side,s in [('L',1),('R',-1)]:
    def v(x,y,z0):return V((s*x*sc,y*sc,Z(z0)))
    if vesper:
        pts=[v(.14,.09,1.67),v(.35,.13,1.78),v(.55,.18,1.94),v(.69,.20,2.12),v(.72,.21,2.33)]
        tips=[(1.34,2.52),(1.49,2.49),(1.59,2.40),(1.61,2.27),(1.56,2.10),(1.49,1.93),(1.41,1.76),(1.34,1.62),(1.24,1.42),(1.16,1.26),(1.05,1.10)]
    elif sile:
        pts=[v(.13,.08,1.64),v(.26,.13,1.77),v(.37,.18,1.82),v(.51,.22,1.73),v(.62,.25,1.57)]
        tips=[(.72,1.69),(.82,1.50),(.88,1.32),(.90,1.15),(.87,.99),(.83,.83),(.78,.70),(.72,.61)]
    else:
        pts=[v(.12,.09,1.7),v(.24,.14,1.79),v(.39,.16,1.85),v(.46,.21,1.70),v(.50,.22,1.57)]
        tips=[(.59,1.64),(.68,1.5),(.71,1.35),(.72,1.18),(.69,1.04),(.66,.91),(.60,.79),(.54,.67)]
    stem='wing.'+side;dist='wingtip.'+side
    pipe(pts,[.027*sc,.032*sc,.026*sc,.021*sc,.012*sc],stem,bone,12)
    for j in range(7):
        t=j/6;origin=pts[0].lerp(pts[-2],t)
        boneLace(origin,(s,.19,.32 if vesper else -.28),(.25 if vesper else .15)*sc,(.082 if vesper else .046)*sc,stem,j*.9)
    n=len(tips)
    for j,(x,z1) in enumerate(tips):
        t=j/(n-1);a=pts[-1].lerp(pts[1],t*.84)+v(.01,.045*t,0);end=v(x,.29+.25*t,z1)
        # A pectoral wing opens into independently rotating distal primaries, with two shorter overlay rows.
        feather(a,end,(.086 if vesper else .067)*sc,v(.10,.06,.19 if vesper else .04),dist,j*.8)
        shortEnd=a.lerp(end,.77)+v(-.01,-.041,.015)
        feather(a+v(-.025,-.055,.034),shortEnd,(.10 if vesper else .066)*sc,v(.05,.018,.10),stem,j*.7+.5)
        feather(a+v(-.066,-.076,.05),a.lerp(end,.47)+v(-.011,-.075,.036),(.076 if vesper else .057)*sc,v(.028,0,.063),stem,j*.7+.75)
    if vesper:
        # The source's upper blade curls sharply back inward above the perforated shoulder.
        for j in range(5):
            p=v(.73+.06*j,.20+.013*j,2.37+.018*j);e=v(.54+.042*j,.11+.016*j,2.09+.035*j)
            feather(p,e,.068*sc,v(-.065,0,.04),dist,.61*j)
if vesper:
    for i,dx in enumerate([-.091,-.032,.037,.087]):
        key='chest';q=V((dx*sc,-.173*sc,Z(1.43-i%2*.095)))
        tor(q,(1,0,0),(0,0,1),.022*sc,.032*sc,.0034*sc,key,edge,26)
        end=q+V((-.009,.002,-.22-i%2*.09))*sc
        pipe([q+V((0,0,-.02))*sc,end],[.0036*sc,.0024*sc],key,gold,7)
        pipe([end,end+V((0,0,-.027))*sc,end+V((.001,0,-.086))*sc,end+V((0,0,-.102))*sc],[.010*sc,.015*sc,.016*sc,.009*sc],key,glass,12)
        pipe([end,end+V((0,0,-.019))*sc],[.014*sc,.014*sc],key,gold,12,2)
elif sile:
    c=V((.005*sc,-.409*sc,Z(1.20)));N=58
    def bowl(t,a):
        r=.255*math.sin(t*math.pi*.49)*sc
        return c+V((r*math.cos(a),r*.92*math.sin(a),(.162*t**1.53-.136)*sc))
    for inner in [False,True]:
        vs=[];fs=[]
        for i in range(17):
            for j in range(N):
                p=bowl(.015+.985*i/16,tau*j/N)
                if inner:p=c+(p-c)*.949+V((0,0,.007*sc))
                vs.append(p)
        for i in range(16):
            for j in range(N):n=i*N+j;b=i*N+(j+1)%N;f=(n,b,b+N,n+N);fs.append(f[::-1] if inner else f)
        geometry(silver if inner else brass,vs,fs,'vessel')
    tor(c+V((0,0,.026*sc)),(1,0,0),(0,1,0),.255*sc,.235*sc,.010*sc,'vessel',edge,76)
    for j in range(24):
        a=tau*j/24;q=bowl(.73,a);orb(q,(.0105*sc,.0105*sc,.012*sc),'vessel',pearl if j%3==0 else gold,9,7)
    strip([c+V((-.080,-.113,.018))*sc,c+V((-.074,-.249,.031))*sc,c+V((-.066,-.245,-.084))*sc,c+V((-.059,-.220,-.227))*sc,c+V((-.071,-.184,-.318))*sc],[.047*sc,.055*sc,.050*sc,.048*sc,.041*sc],'vessel')
else:
    c=V((.008*sc,-.389*sc,Z(1.20)));N=66
    def oval(t,a):
        x=math.copysign(abs(math.cos(a))**.70,math.cos(a));y=math.copysign(abs(math.sin(a))**.72,math.sin(a))
        return c+V(((.268+.071*t)*x*sc,(.124+.045*t)*y*sc,(-.104+.198*t+.032*t*x*x)*sc))
    for t in [.02,.20,.62,1]:
        loop=[oval(t,tau*j/N) for j in range(N+1)];pipe(loop,[.0046*sc,.0046*sc],'vessel',gold,8,1)
    for i in range(38):
        a=tau*i/38;pipe([oval(0,a),oval(.45,a+.031),oval(1,a)],[.0046*sc,.0037*sc,.0046*sc],'vessel',gold,7)
        if i%3==0:orb(oval(1,a),(.008*sc,.008*sc,.010*sc),'vessel',edge,9,7)
    vs=[];faces=[];uv=[]
    for i in range(16):
        t=i/15
        for j in range(N+1):
            a=tau*j/N;p=oval(t,a);p=c+(p-c)*(.92+.06*t);p.z+=sc*(.012*math.cos(14*a)*t-.019*(1-t));vs.append(p);uv.append(uvbox(clothBox,.49+.45*math.sin(a*3),t))
    for i in range(15):
        for j in range(N):n=i*(N+1)+j;faces.append((n,n+1,n+N+2,n+N+1))
    geometry(fabric,vs,faces,'vessel',uv)
    geometry(vellum,[c+V((0,0,-.096*sc))]+[oval(.02,tau*j/N) for j in range(N)],[(0,(j+1)%N+1,j+1) for j in range(N)],'vessel')
    for s in [-1,1]:
        q=c+V((s*.29,0,.102))*sc
        rib=[q+V((0,.135*math.cos(a)*sc,.16*math.sin(a)*sc)) for a in [math.pi*i/34 for i in range(35)]]
        pipe(rib,[.006*sc,.006*sc],'vessel',gold,8,1)
    strip([c+V((.08,.04,.023))*sc,c+V((.085,-.155,.107))*sc,c+V((.093,-.175,.036))*sc,c+V((.081,-.171,-.124))*sc,c+V((.072,-.140,-.235))*sc],[.045*sc,.054*sc,.051*sc,.052*sc,.043*sc],'vessel')
exec(compile((here/'clinical-details.py').read_text(encoding='utf-8-sig'),'Clinical details','exec'))
for m,(vs,fs,ws,uvs) in meshes.items():
    mesh=bpy.data.meshes.new(m.name);mesh.from_pydata(vs,[],fs);mesh.materials.append(m);mesh.update()
    obj=bpy.data.objects.new(m.name,mesh);scene.collection.objects.link(obj)
    u=mesh.uv_layers.new(name='Portrait and garment UV')
    for lp in mesh.loops:u.data[lp.index].uv=uvs[lp.vertex_index]
    sets={}
    for i,k in enumerate(ws):sets.setdefault(k,[]).append(i)
    for k,ix in sets.items():obj.vertex_groups.new(name=k).add(ix,1,'REPLACE')
    for f in mesh.polygons:f.use_smooth=True
    obj.parent=rig;obj.modifiers.new('Anatomical deformation','ARMATURE').object=rig
if vesper:exec(compile((here/'vesper-clips.py').read_text(encoding='utf-8-sig'),'Vesper animation','exec'))
bpy.ops.export_scene.gltf(filepath=str(out),export_animations=vesper,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_optimize_animation_size=False,export_extras=True,export_image_format='JPEG',export_image_quality=94)
print('EXPORTED',out)



