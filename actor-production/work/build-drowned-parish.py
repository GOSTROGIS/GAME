"""Build an individually fitted parish skeleton, volume of cloth and its canonical encounter prop."""
import bpy,math,sys,runpy,json
import numpy as np
from pathlib import Path
from mathutils import Vector
w=Path(__file__).resolve().parent
slug=sys.argv[sys.argv.index('--')+1]
f=runpy.run_path(str(w/'parish-anatomy.py'))['forms'][slug]
b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,slug)
hx,hy,rx,ry=f['head'];cx,top,shoulder,bot,waist=f['chest'];special=f['specials']
ropes=[];bones=[]
def bone(n,a,c,parent):bones.append((n,a,c,parent))
bone('pelvis',(cx,bot+6,4),(cx,bot-13,3),None)
bone('ribcage',(cx,bot-9,3),(cx,top,2),'pelvis')
bone('mask',(cx,top,1),(hx,hy-7,-3),'ribcage')
bone('halo',(hx,hy+3,6),(hx,hy-13,6),'mask')
for typ,chains in [('arm',f['arms']),('leg',f['legs'])]:
    for i,path in enumerate(chains):
        for j,(a,c) in enumerate(zip(path,path[1:])):
            bone(f'{typ}.{i}.{j}',a,c,f'{typ}.{i}.{j-1}' if j else 'ribcage' if typ=='arm' else 'pelvis')
for i,off in enumerate([-29,-8,16,42,70]):
    bone('hem.'+str(i),(cx+off*.37,bot-12,8),(cx+off,bot+65,12),'pelvis')
if special=='basin':bone('font',(cx,top+8,3),(cx,top-23,3),'ribcage')
if special=='fish':
    for i in range(7):bone(f'fish.{i}',(cx,top+17+i*3,0),(cx+10,top+18+i*3,-1),'ribcage')
if special=='grave':bone('grave',(154,188,4),(158,239,5),'arm.1.2')
if special=='wake':bone('wake',(100,294,0),(101,256,8),'pelvis')
if special=='reeds':
    bone('knock',(44,69,-14),(26,69,-14),'arm.0.2')
    for i in range(3):bone(f'reed.{i}',(148,130,-11),(160+i*4,182+i*7,-4),'arm.1.2')
if special=='congregation':
    for i in range(3):
        a=[(23,140,-14),(110,147,-15),(83,96,-2)][i]
        bone(f'bell.{i}',a,(a[0],a[1]+18,a[2]),'ribcage' if i==2 else f'arm.{i}.2')
if special=='chapel':
    bone('roof',(cx-8,82,5),(cx+3,40,5),'ribcage')
    bone('floor',(89,244,8),(115,249,3),'pelvis')
for i,path in enumerate(f['arms']):
    palm=np.array(path[-1]);prev=np.array(path[-2]);v=palm-prev;v=v/max(np.linalg.norm(v),.1)
    right=np.array([v[1],-v[0],0]);right/=np.linalg.norm(right)
    for finger in range(5):
        sign=finger-2
        root=palm+sign*1.45*right
        if special=='flames':
            reach=14+(finger%3)*4;mid=root+[sign*2.4,-reach*.5,-1];tip=root+[sign*4,-reach,-1.6]
        else:
            length=10-abs(sign)*1.5;mid=root+v*length*.55+right*sign*1.62;tip=root+v*length+right*sign*2.55+[0,1,-2.5]
        n=f'finger.{i}.{finger}';bone(n,root,tip,f'arm.{i}.2');ropes.append((n,root,mid,tip))
b.addbones(bones)
paint=b.mat('Painted drowned vestment',(.145,.136,.094),.14,.77)
roster=json.loads((w/'GAME/assets/3d/actors/roster.json').read_text())
ref=w/'GAME'/next(r['concept'] for r in roster if r['key']=='bestiary/'+slug)
img=bpy.data.images.load(str(ref));img.pack()
node=paint.node_tree.nodes.new('ShaderNodeTexImage');node.image=img
paint.node_tree.links.new(node.outputs['Color'],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
bone_mat=b.mat('Waterlogged ivory',(.103,.093,.067),.21,.73)
pewter=b.mat('Tarnished pewter',(.128,.128,.111),.64,.54)
moss=b.mat('Wet green binding',(.062,.066,.042),.18,.78)
brass=b.mat('Parish bronze',(.143,.119,.069),.63,.55)
shadow=b.mat('Deep verdigris',(.043,.048,.035),.31,.73)
water=b.mat('Blackwater with sky reflection',(.061,.113,.159),.55,.25)
foam=b.mat('Cold water glint',(.25,.43,.55),.46,.32)
def UV(o):
    layer=o.data.uv_layers.new(name='Illustration')
    xy=b.xy(b.coords(o))
    for lp in o.data.loops:
        x,y=xy[lp.vertex_index];layer.data[lp.index].uv=(x/210,1-y/315)
def tube(n,pts,r,mat,joint,N=10):
    o=b.tube(n,pts,r,mat,joint,sides=N)
    if mat==paint:UV(o)
    return o
def oval(n,p,rad,material,joint):
    p=np.array(p);r=np.array(rad);N=24;L=14;vs=[];faces=[]
    for j in range(L+1):
        lat=math.pi*(j+.015)/(L+.03)
        for k in range(N):
            t=k*math.tau/N
            vs.append(b.at(*(p+r*np.array([math.sin(lat)*math.cos(t),-math.cos(lat),math.sin(lat)*math.sin(t)]))))
    for j in range(L):
        for k in range(N):faces.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    o=b.mesh(n,vs,faces,material,joint)
    if material==paint:UV(o)
    return o
def loop(n,pts,r,material,joint):
    o=b.tube(n,pts,[r]*len(pts),material,joint,True,8)
    if material==paint:UV(o)
    return o
def circle(n,center,rad,material,joint,width=.6,plane='xy'):
    p=np.array(center)
    pts=[p+([rad[0]*math.cos(a),rad[1]*math.sin(a),1.2*math.cos(a)] if plane=='xy' else [rad[0]*math.cos(a),-.12*rad[1]*math.sin(a),rad[1]*math.sin(a)]) for a in np.arange(64)*math.tau/64]
    return loop(n,pts,width,material,joint)
# Hollow elliptical ribs wrap around a spine; sleeves have their own limbs underneath.
tube('Articulated spinal column',[(hx,hy+ry,4),(cx,top-4,9),(cx,top+20,13),(cx,bot-14,15),(cx,bot+5,7)],[3.0,3.5,4.2,3.4,2],shadow,'ribcage')
oval('Oval faceless mask',(hx,hy,-2),(rx,ry,rx*.81),paint,'mask')
tube('Twisted neck tendons',[(hx,hy+ry*.55,-1),(hx,hy+ry+2,-2),(cx+1,top-5,-1),(cx,top+5,1)],[rx*.52,rx*.57,4.8,6.1],paint,'ribcage',16)
for i in range(3):
    circle('Broken liturgical halo',(hx-.6*i,hy+1,7+i*.75),(rx+6+i*2.5,ry+5+i*2.6),moss if i==1 else brass,'halo',.34+.06*i)
for i in range(24):
    angle=i*math.tau/24
    p=np.array([hx+(rx+8)*math.cos(angle),hy+1+(ry+7)*math.sin(angle),8.4])
    n=np.array([math.cos(angle),math.sin(angle),0]);tan=np.array([-n[1],n[0],0])
    tube('Hammered nimbus leaf',[p-tan*.65,p+n*1.8,p+tan*1.4+n*2.4],[.34,.49,.16],brass,'halo',6)
for i in range(8):
    if special=='chapel' and i in [2,3,4,5]:continue
    t=i/7;y=top+6+(bot-top-12)*t
    wide=(shoulder*.88*(1-t)+waist*.80*t)*(.78+.22*math.sin(math.pi*t));deep=8+7*math.sin((t+.1)*math.pi)
    for side in [-1,1]:
        pts=[]
        for k in range(16):
            a=k/15*math.pi*.92
            pts.append((cx+side*(wide*math.sin(a)+1.5),y-2*math.sin(a)+3*k/15,2+deep*math.cos(a)))
        tube('Curving open parish rib',pts,[.54+1.05*math.sin(math.pi*k/17) for k in range(16)],paint,'ribcage',10)
if special!='chapel':
    for t in np.linspace(.08,.97,13):
        y=top+(bot-top)*t
        oval('Wet vertebral ridge',(cx-.8*math.sin(t*5),y,-4.5),(1.6,2.2,2.1),moss,'ribcage')
if special!='chapel':
    # The ribs end above the hip sockets. A wrapped, unevenly tucked apron connects
    # them and overlaps each upper leg when it takes a step.
    pelvis_y=max([bot+5]+[path[0][1] for path in f['legs']])
    leg_span=max([waist]+[abs(path[0][0]-cx)+2 for path in f['legs']])
    N=56;layers=11;vs=[];faces=[]
    for j in range(layers):
        t=j/(layers-1)
        for k in range(N):
            a=math.tau*k/N
            hem=pelvis_y+10+7*math.sin(a+.4)+4*math.sin(3*a+1)
            y=(bot-9)*(1-t)+hem*t
            drape=(1-t)*(waist*.82)+t*(leg_span+2.3)
            fold=(.75+1.25*t)*math.sin(7*a-2.7*t)
            x=cx+(drape+fold)*math.sin(a)-1.4*t
            depth=3-(8.3+2.7*t+fold*.70)*math.cos(a)
            vs.append(b.at(x,y,depth))
    for j in range(layers-1):
        for k in range(N):
            a=j*N+k;n=j*N+(k+1)%N;faces.append((a,n,n+N,a+N))
    cover=b.mesh('Twisted sash around the hip sockets',vs,faces,paint,'pelvis');UV(cover)
for s,p in enumerate(f['arms']):
    tube('Collar to shoulder',[(cx,top,4),((cx+p[0][0])/2,top-1,2),p[0]],[3.6,3.7,4],paint,'ribcage')
    # The wet shroud folds over the shoulder and down the upper arm, wrapping around its back.
    a=np.array([hx,hy+ry+3,4]);q=np.array(p[0]);end=q*.45+np.array(p[1])*.55
    centers=[a*(1-t)+q*t for t in np.linspace(.05,1,7)]+[q*(1-t)+end*t for t in [.25,.5,.75,1]]
    vs=[];faces=[]
    for j,center in enumerate(centers):
        tangent=np.array(centers[min(j+1,len(centers)-1)])-np.array(centers[max(j-1,0)])
        side=np.array([-tangent[1],tangent[0],0]);side/=max(1,np.linalg.norm(side))
        if side[1]<0:side=-side
        for k in range(9):
            angle=-.75*math.pi+k*1.50*math.pi/8
            drape=(2.5+3.9*math.sin(math.pi*(j+1)/(len(centers)+1)))*(1+.11*math.sin(j*1.3+k))
            point=center+side*math.cos(angle)*drape+[0,0,math.sin(angle)*drape*1.45]
            vs.append(b.at(*point))
    for j in range(len(centers)-1):
        for k in range(8):
            a=j*9+k;faces.append((a,a+1,a+10,a+9))
    mantle=b.mesh('Folded shoulder shroud',vs,faces,paint,f'arm.{s}.0')
    UV(mantle)
for typ,chains in [('arm',f['arms']),('leg',f['legs'])]:
    for i,path in enumerate(chains):
        for j,(a,end) in enumerate(zip(path,path[1:])):
            a=np.array(a);end=np.array(end);vec=end-a;n=f'{typ}.{i}.{j}'
            width=([4.0,3.1,2.6] if typ=='arm' else [5.1,3.55,2.6])[j]
            if special=='chapel' and typ=='leg':width*=2.4 if j==0 else 2.1
            pts=[a+vec*t+[0,0,-math.sin(t*math.pi)*1.2] for t in [0,.09,.29,.63,.83,1]]
            tube('Water-worn limb',pts,[width*r for r in [.70,1,.96,.73,.64,.69]],paint,n,12)
            oval('Knot at joint',a,(width*.70,width*.83,width*.71),moss,n)
            for sign in [-1,1]:
                tube('Visible sinew',[a+vec*t+np.array([sign*width*.46,0,-width*.61]) for t in [.13,.37,.63,.88]],[.37,.49,.33,.19],bone_mat,n,6)
        if typ=='leg' and special!='chapel':
            tip=np.array(path[-1]);width=2.3
            oval('Bare parish foot',tip+[0,-1,-1.3],(width*1.25,2.2,3.7),paint,n)
            for k in range(4):
                root=tip+[(k-1.5)*1.12,.25,-1.6];tube('Bare toe',[root,root+[-.6,1,-2],root+[-1.3,.9,-3.5]],[.70,.67,.31],bone_mat,n,6)
for n,a,c,d in ropes:tube('Tapered finger',[a,c,d],[1.13,.88,.35],bone_mat,n,8)
# Simplify closed folds before weighting, keeping open edges and each actual source silhouette.
data=np.load(b.out/'woven-vestment.npz');p=data['v']
me=bpy.data.meshes.new('Closed folded cloth');me.from_pydata([b.at(*v) for v in p],[],data['t'][:,::-1].tolist());me.update()
ob=bpy.data.objects.new('Torn funeral vestments',me);bpy.context.collection.objects.link(ob);me.materials.append(paint)
bpy.context.view_layer.objects.active=ob
mod=ob.modifiers.new('Preserve tattered rims','DECIMATE');mod.ratio=.23;bpy.ops.object.modifier_apply(modifier=mod.name)
for poly in me.polygons:poly.use_smooth=True
UV(ob);xy=b.xy(b.coords(ob));weights=[]
offsets=np.array([-29,-8,16,42,70])
for x,y in xy:
    influence=np.clip((y-(bot-19))/51,0,1);influence=influence*influence*(3-2*influence)
    distance=((x-cx-offsets)/11)**2
    phi=np.exp(-(distance-distance.min()));phi/=phi.sum()
    labels={'ribcage':1-influence} if influence<.9999 else {}
    for j in np.argsort(phi)[-3:]:labels['hem.'+str(j)]=float(influence*phi[j])
    total=sum(labels.values());weights.append({k:v/total for k,v in labels.items()})
b.bind(ob,weights)
exec(compile((w/'drowned-parish-props.py').read_text(encoding='utf-8-sig'),'parish props','exec'))
exec(compile((w/'parish-architectural-details.py').read_text(encoding='utf-8-sig'),'architectural details','exec'))
b.combine_fittings()
checks=[]
for n,_,_,parent in bones:
    if n in ('pelvis','ribcage') or n.startswith('finger.') and special!='flames':continue
    checks.append((n,n,'ribcage',0))
b.export(checks,verify_prop)
