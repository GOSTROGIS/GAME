"""Build Curtain Listener from folded ear-cloth, a hinged external ear, and four open spoked casters."""
from pathlib import Path
import runpy,json,math,bpy,numpy as np
w=Path(__file__).resolve().parent;b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,'curtain_listener')
iron=b.mat('Pitted iron',(.065,.048,.033),.76,.53);bronze=b.mat('Tarnished fittings',(.196,.127,.063),.72,.49);flax=b.mat('Fraying flax',(.17,.123,.074),.02,.90);flesh=b.mat('Dried ear cartilage',(.193,.139,.091),.07,.68)
src=next(r for r in json.loads((w/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/curtain_listener')
image=bpy.data.images.load(str(w/'GAME'/src['concept']));image.pack()
def photo(name):
    mat=b.mat(name,(1,1,1),.04,.8);t=mat.node_tree;n=t.nodes.new('ShaderNodeTexImage');n.image=image;t.links.new(n.outputs['Color'],t.nodes.get('Principled BSDF').inputs['Base Color']);return mat
cloth=photo('Stained listening cloth');skin=photo('Painted ear')
def uvmat(o,table):
    W,H=image.size;scale=480/max(W,H);off=(480-W*scale)/2;uv=o.data.uv_layers.new(name='Master image')
    for poly in o.data.polygons:
        for j in poly.loop_indices:
            x,y=table[o.data.loops[j].vertex_index];uv.data[j].uv=((x-off)/(W*scale),1-y/(H*scale))
def zplane(x):return -5-.26*(x-230)
wheels=[('near.R',137,402,22,-20),('near.L',297,420,29,-48),('far.R',163,385,18,33),('far.L',336,409,22,9)]
bones=[('frame',(235,392,0),(235,110,0),None),('cloth.upper',(240,70,0),(239,185,0),'frame'),('cloth.lower',(239,185,0),(233,308,0),'cloth.upper'),('cloth.hem',(233,308,0),(229,375,0),'cloth.lower'),('side.ear',(314,180,zplane(314)),(344,177,zplane(344)),'frame')]
for n,x,y,r,z in wheels:bones.append(('wheel.'+n,(x,y,z),(x+15,y,z-11),'frame'))
b.addbones(bones)
for x,y,base,z in [(161,70,398,zplane(161)),(316,38,408,zplane(316))]:
    b.tube('Upright',[(x,base,z),(x,y,z)],[2.3,2.9],iron,'frame')
    for delta in [0,12,62,base-y-15]:
        b.tube('Collar',[(x,y+delta-1,z),(x,y+delta+2,z)],[3.7,3.6],bronze,'frame')
    b.tube('Finial',[(x,y+2,z),(x,y-5,z),(x,y-15,z)],[3.5,4.4,.18],iron,'frame')
def top(x):return 76-(x-161)*.20-3.1*np.sin(math.pi*(x-161)/155)
path=[(x,top(x),zplane(x)) for x in np.linspace(161,316,30)]
b.tube('Rail for the listening cloth',path,[2.05]*len(path),iron,'frame')
for x in np.linspace(177,307,9):
    y=top(x);z=zplane(x)
    pts=[(x+.8*math.sin(t),y+3-4.6*math.cos(t),z+3.9*math.sin(t)) for t in np.arange(26)*math.tau/26]
    b.tube('Hanging curtain ring',pts,[.63]*26,bronze,'frame',True)
ears=[(191,101),(226,103),(270,97),(288,85),(175,129),(194,122),(209,132),(246,125),(298,124),(186,156),(226,157),(264,152),(279,184),(209,184),(246,170),(184,201),(235,212),(262,226),(177,237),(207,241),(240,257),(286,233),(191,269),(210,291),(267,283),(295,272),(172,311),(245,311),(205,340),(279,325)]
nu,nv=103,174;U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv))
left=177-31*V**1.36;right=306+24*V**1.70
X=left+(right-left)*U;Y0=top(X)+9+3.8*(1-np.cos(U*16*math.pi))
hem=372+19*np.sin(U*math.pi)+9*np.cos(U*9*math.pi)+4.2*np.sin(U*31*math.pi)
Y=Y0*(1-V)+hem*V;Z=zplane(X)+6.3*np.cos(U*13*math.pi+V*.56)+3.1*np.sin(U*7*math.pi-V*2.6)+1.2*np.cos(U*37*math.pi)*V**2
for x,y in ears:
    a=(X-x)/3.6;q=(Y-y)/6.0;rad=np.sqrt((a-.21*q)**2+q*q)
    Z-=1.7*np.exp(-((rad-.81)/.32)**2)+.75*np.exp(-((a+.24)**2+q*q)/.21)
vs=[];uv=[];weights=[];faces=[];total=nu*nv
for back in (False,True):
    for x,y,z,v,uu in zip(X.flat,Y.flat,Z.flat,V.flat,U.flat):
        vs.append(b.at(x,y,z+(1.1 if back else 0)))
        uv.append((253+.55*(x-233)+2.8*math.sin(9*uu),92+v*90) if back else (x,y))
        hi=float(np.clip((v-.31)/.17,0,1));lo=float(np.clip((v-.69)/.19,0,1))
        weights.append({'cloth.upper':1-hi,'cloth.lower':hi*(1-lo),'cloth.hem':lo})
    offset=total if back else 0
    for j in range(nv-1):
        for i in range(nu-1):
            idx=j*nu+i+offset;quad=(idx,idx+1,idx+nu+1,idx+nu);faces.append(tuple(reversed(quad)) if back else quad)
for row in (0,nv-1):
    for i in range(nu-1):
        a=row*nu+i;faces.append((a,a+1,a+1+total,a+total))
for col in (0,nu-1):
    for j in range(nv-1):
        a=j*nu+col;faces.append((a,a+nu,a+nu+total,a+total))
o=b.mesh('Double-sided pleated curtain',vs,faces,cloth,weights);uvmat(o,uv)
for i in range(26):
    k=int((i+.3)*nu/26);x=float(X[-1,k]);y=float(Y[-1,k]);z=float(Z[-1,k])
    pts=[(x,y,z),(x+.5,y+3,z+.3),(x+math.sin(i)*1.6,y+4+3*(i%4),z+.8)]
    b.tube('Loose hem yarn',pts,[.45,.36,.07],flax,'cloth.hem')
# External ear with recessed concha and curled helix, hinged on a pin outside the upright.
sx,sy=332,183;ez=zplane(sx)-2
b.tube('Listening pivot',[(315,183,ez),(322,183,ez)],[2.3,2.4],bronze,'frame')
vs=[];uv=[];fs=[];N=48
for j in range(11):
    r=j/10
    for i in range(N):
        a=i*math.tau/N;ca,sa=math.cos(a),math.sin(a);x=sx+r*(15*ca+3.7*sa);y=sy+r*(20*sa-3*ca*ca)
        z=ez+3.7*math.exp(-(r/.44)**2)-4.3*math.exp(-((r-.76)/.15)**2)
        vs.append(b.at(x,y,z));uv.append((x,y))
        if j:
            A=(j-1)*N;B=j*N;k=(i+1)%N;fs.append((A+i,A+k,B+k,B+i))
ear=b.mesh('Pivoting cupped ear',vs,fs,skin,'side.ear');uvmat(ear,uv)
pts=[(326,184,ez-.9),(325,177,ez-2),(331,171,ez-2.5),(338,174,ez-2.2),(338,181,ez-1.2),(334,188,ez-1.5),(329,192,ez-1)]
b.tube('Inner ear ridge',pts,[.8,1.1,1.3,1.2,1.1,.8,.45],flesh,'side.ear')
for n,x,y,r,z in wheels:
    name='wheel.'+n
    # The wheel's local Y follows its axle; the circular plane is oblique to the front camera.
    ax=np.array([15.,0.,-11.]);ax/=np.linalg.norm(ax);rh=np.array([-ax[2],0,ax[0]])
    ctr=np.array([x,y,z])
    def rim(a,scale=1):return tuple(ctr+r*scale*(rh*math.cos(a)+np.array([0,1.,0])*math.sin(a)))
    angles=np.linspace(0,math.tau,72,endpoint=False);b.tube('Cast iron rim',[rim(a) for a in angles],[2.35]*72,iron,name,True)
    b.tube('Wheel hub',[tuple(ctr-ax*5),tuple(ctr+ax*5)],[4.1,4.4],bronze,name)
    for j in range(8):b.tube('Wheel spoke',[rim(j*math.tau/8,.13),rim(j*math.tau/8,.91)],[1.5,1.05],iron,name)
    b.tube('Wheel fork',[(x,y-16,z+6),tuple(ctr+ax*7)],[2,2.7],iron,'frame')
b.tube('Front stretcher',[(137,398,-14),(297,416,-40)],[2.8,2.8],iron,'frame')
b.tube('Far stretcher',[(163,382,35),(336,405,14)],[2.5,2.5],iron,'frame')
for a,c in [((137,398,-14),(163,382,35)),((297,416,-40),(336,405,14))]:b.tube('Wheelbase tie',[a,c],[2.6,2.6],iron,'frame')
tests=[('side.ear','side.ear','cloth.hem',0),('cloth.upper','cloth.hem','wheel.near.R',0),('cloth.lower','cloth.hem','wheel.near.R',0),('cloth.hem','cloth.hem','side.ear',0)]
tests.extend([('wheel.'+n,'wheel.'+n,'side.ear',1) for n,_,_,_,_ in wheels]);b.export(tests)

