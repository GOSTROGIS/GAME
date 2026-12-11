"""Rebuild the Towerless Bell as a pierced, illustrated casting above eight walking arms."""
from pathlib import Path
import bpy,json,math,runpy
import numpy as np
work=Path(__file__).resolve().parent
actor=runpy.run_path(str(work/'ward-prop-base.py'))['Ward'](work,'bell_without_tower')
slug='bell_without_tower'
row=next(r for r in json.loads((work/'GAME/assets/3d/actors/roster.json').read_text()) if r['key']=='bestiary/'+slug)
picture=bpy.data.images.load(str(work/'GAME'/row['concept']));picture.pack()
bronze=actor.mat('Engraved dark Abbey bronze',(.136,.101,.055),.52,.60)
gilt=actor.mat('Worn golden edges',(.148,.097,.045),.70,.57)
iron=actor.mat('Charcoal cast interior',(.047,.040,.028),.61,.67)
hide=actor.mat('Old leather at knuckles',(.085,.063,.036),.28,.73)
verd=actor.mat('Verdigris seams',(.079,.094,.064),.51,.66)
paint=actor.mat('Illustrated weathered casting',(.23,.19,.14),.35,.65)
tex=paint.node_tree.nodes.new('ShaderNodeTexImage');tex.image=picture
paint.node_tree.links.new(tex.outputs['Color'],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
arm_mat=actor.mat('Pitted ringer armour',(.13,.11,.07),.48,.63)
atlas=arm_mat.node_tree.nodes.new('ShaderNodeTexImage')
atlas.image=bpy.data.images.load(str(actor.out/'arm-bronze-atlas.png'));atlas.image.pack()
arm_mat.node_tree.links.new(atlas.outputs['Color'],arm_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def textured(ob,uv):
    layer=ob.data.uv_layers.new(name='Cast reference relief')
    for loop in ob.data.loops:
        x,y=uv[loop.vertex_index];layer.data[loop.index].uv=(x/307,1-y/460)
arms={
 'front.R':[(127,263,-35),(101,311,-49),(85,355,-57),(76,393,-65),(67,411,-67)],
 'front.L':[(168,261,-46),(175,310,-53),(181,357,-66),(189,399,-70),(198,419,-72)],
 'mid.R':[(108,265,-12),(62,315,-23),(51,347,-24),(45,378,-28),(39,393,-26)],
 'mid.L':[(182,266,-16),(216,312,-24),(227,349,-28),(235,383,-34),(245,401,-32)],
 'far.R':[(132,263,27),(112,310,34),(109,344,38),(105,365,36),(99,379,30)],
 'far.L':[(197,267,14),(242,316,11),(253,350,12),(261,374,9),(269,388,7)],
 'inner.R':[(147,266,10),(144,303,14),(141,345,8),(141,379,4),(140,397,1)],
 'inner.L':[(164,264,44),(179,299,49),(186,334,47),(192,361,44),(198,378,44)],
}
bones=[('bell',(154,266,0),(154,151,0),None),('finial',(154,150,0),(155,113,0),'bell')]
for key,coords in arms.items():
    for i in range(4):bones.append((f'{key}.{i}',coords[i],coords[i+1],'bell' if i==0 else f'{key}.{i-1}'))
bells=[(175,158,-31,13),(176,177,-34,14),(177,201,-42,17),(179,225,-47,15),(181,249,-52,16),
       (111,244,-22,11),(203,254,-17,12),(137,258,-42,13)]
for i,(x,y,z,size) in enumerate(bells):bones.append((f'ringer.{i}',(x,y,z),(x,y+size,z),'bell'))
actor.addbones(bones)
profile=[(121,3),(129,6),(136,13),(142,20),(149,35),(154,39),(164,41),(188,44),(211,47),(231,51),(246,56),(251,61),(259,65),(263,69)]
def point(y,a,r):
    return (154+r*math.sin(a),y+max(0,(y-225)/38)*3*(1-math.cos(a)), -r*.79*math.cos(a))
def radius(y):return float(np.interp(y,*zip(*profile)))
def gap(angle,y):
    x=154+radius(y)*math.sin(angle)
    if math.cos(angle)<.28:return False
    middle=172+(y-156)*.074+2.4*math.sin(y*.29)+1.25*math.sin(y*.83)
    width=float(np.interp(y,[154,164,180,195,208,226,244,259,265],[0,4,5,7,10,6,3,2.4,3]))
    left=138-(y-179)*.27+2.3*math.sin(y*.23)
    half=float(np.interp(y,[170,189,206,218,235,245],[0,.7,3,6.5,5,0]))
    return (y>155 and abs(x-middle)<width) or abs(x-left)<half
def shell():
    ys=np.unique(np.r_[np.arange(121,264,1.5),[p[0] for p in profile]])
    vs=[];uv=[];faces=[];face_mats=[];cache={};segments=160
    def idx(j,k,inside):
        k%=segments;key=(j,k,inside)
        if key not in cache:
            y=ys[j];a=math.tau*k/segments;px,py,pz=point(y,a,radius(y)-(2.2 if inside else 0))
            cache[key]=len(vs);vs.append(actor.at(px,py,pz));uv.append((px,py))
        return cache[key]
    panels={(j,k) for j in range(len(ys)-1) for k in range(segments) if not gap(math.tau*(k+.5)/segments,(ys[j]+ys[j+1])/2)}
    for j,k in sorted(panels):
        corners=[(j,k),(j,(k+1)%segments),(j+1,(k+1)%segments),(j+1,k)]
        outer=[idx(*p,False) for p in corners];inner=[idx(*p,True) for p in corners]
        faces.extend([outer[::-1],inner]);face_mats.extend([0,1])
        for i,neighbor in enumerate([(j-1,k),(j,(k+1)%segments),(j+1,k),(j,(k-1)%segments)]):
            if neighbor not in panels:
                n=(i+1)%4;faces.append((outer[i],outer[n],inner[n],inner[i]));face_mats.append(2)
    o=actor.mesh('Hollow bell with two torn copper windows',vs,faces,paint,'bell')
    o.data.materials.append(iron);o.data.materials.append(gilt)
    for poly,m in zip(o.data.polygons,face_mats):poly.material_index=m
    textured(o,uv)
shell()
def band(name,y,r,mat,bone='bell'):
    points=[point(y,math.tau*i/100,r) for i in range(100)]
    # Split the bands at the casting fractures too.
    good=[not gap(math.tau*i/100,y) for i in range(100)]
    if all(good):actor.tube(name,points,[.7]*100,mat,bone,True);return
    start=good.index(False);part=[]
    for n in range(1,101):
        i=(start+n)%100
        if good[i]:part.append(points[i])
        elif len(part):
            if len(part)>1:actor.tube(name,part,[.8]*len(part),mat,bone)
            part=[]
for y in [132,142,149,154,158,245,251,257,262]:band('Cast lip and chased trim',y,radius(y)+.5,gilt)
actor.tube('Crown spike',[(155,136,0),(155,126,0),(156,117,0),(157,109,0)],[5,4,2.3,.3],bronze,'finial')
def smallbell(i,x,y,z,s):
    levels=[(0,.8),(.19,.12*s),(.30,.23*s),(.65,.27*s),(.88,.35*s),(1,.43*s),(1.03,.40*s),(.94,.31*s),(.4,.18*s)]
    v=[];f=[];bone=f'ringer.{i}';N=20
    for h,r in levels:
        for k in range(N):
            a=math.tau*k/N;v.append(actor.at(x+r*math.cos(a),y+h*s,z+r*math.sin(a)))
    for j in range(len(levels)-1):
        for k in range(N):f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    actor.mesh('Remembered ringer bell',v,f,gilt,bone)
    actor.tube('Tongue',[(x,y+s*.55,z),(x,y+s,z),(x,y+s*1.1,z)],[.55,1.1,.8],bronze,bone)
for i,info in enumerate(bells):smallbell(i,*info)
def chain_links(name,path):
    points=np.asarray(path,float)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    vertices=[];faces=[]
    for i,offset in enumerate(np.arange(2,lengths[-1]-1,3.4)):
        center=np.array([np.interp(offset,lengths,points[:,k]) for k in range(3)])
        local=min(len(points)-2,np.searchsorted(lengths[1:],offset))
        forward=points[local+1]-points[local];forward/=np.linalg.norm(forward)
        right=np.cross(forward,[0,0,1.]);right/=np.linalg.norm(right)
        alternate=np.cross(forward,right)
        minor=right*.91+alternate*.42 if i%2 else right*.35+alternate*.94
        plane=np.cross(forward,minor);start=len(vertices)
        for j in range(12):
            t=math.tau*j/12
            centerline=center+2.6*math.cos(t)*forward+1.55*math.sin(t)*minor
            radial=math.cos(t)*forward+math.sin(t)*minor
            for k in range(6):
                a=math.tau*k/6
                vertices.append(actor.at(*(centerline+.46*(math.cos(a)*radial+math.sin(a)*plane))))
        for j in range(12):
            for k in range(6):
                a=start+6*j;b=start+6*((j+1)%12)
                faces.append((a+k,a+(k+1)%6,b+(k+1)%6,b+k))
    actor.mesh(name,vertices,faces,gilt,'bell')
for side in [-1,1]:
    chain_links('Crown suspension chain',[(155,124,-2),(155+side*14,133,-15),(155+side*27,139,-19),(155+side*36,153,-18),(155+side*42,166,-9),(155+side*45,193,-8)])
    chain_links('Lower hanging chain',[(155+side*43,185,-7),(155+side*46,207,-8),(155+side*50,230,-10),(155+side*57,250,-11)])
for key,chain in arms.items():
    near=key.startswith('front');far=key.startswith('far') or key=='inner.L';width=1 if near else .67 if far else .82
    for i,(a,b) in enumerate(zip(chain,chain[1:])):
        a=np.array(a,dtype=float);b=np.array(b,dtype=float);bone=f'{key}.{i}';v=b-a
        size=[10,8,6.5,5][i]*width
        ts=[-.03,.06,.15,.26,.54,.81,.88,.94,1.]
        radii=[.72,1.05,1.04,.94,.85,.67,.92,.91,.60]
        sleeve=actor.tube('Tapered ringer vambrace',[a+t*v for t in ts],[r*size for r in radii],arm_mat,bone,sides=14)
        layer=sleeve.data.uv_layers.new(name='Wrapped bronze grain')
        for poly in sleeve.data.polygons:
            indices=list(poly.vertices)
            wrap=any(index%14==13 for index in indices)
            for loop in poly.loop_indices:
                index=sleeve.data.loops[loop].vertex_index
                u=index%14/14
                if wrap and u==0:u=1
                layer.data[loop].uv=(u+i*.21,ts[index//14]*1.15+i*.38)
        direction=v/np.linalg.norm(v);A=np.cross(direction,[0,0,1]);A/=np.linalg.norm(A);B=np.cross(direction,A)
        for t in [.12,.22,.87]:
            cen=a+v*t;r=size*np.interp(t,ts,radii)
            pts=[cen+(A*math.cos(k*math.tau/24)+B*math.sin(k*math.tau/24))*r for k in range(24)]
            actor.tube('Incised bronze binding',pts,[.59*width]*24,gilt,bone,True,6)
        for k in [0,2,4]:
            offset=(A*math.cos(k)+B*math.sin(k))*size
            actor.tube('Raised longitudinal sinew',[a+v*t+offset*r for t,r in [(.21,.96),(.47,.91),(.68,.77),(.83,.70)]],[.48,.8,.65,.3],verd,bone,sides=6)
    palm=np.array(chain[-1],float);wrist=np.array(chain[-2],float);v=palm-wrist;v/=np.linalg.norm(v);normal=np.array([v[1],-v[0],0]);normal/=np.linalg.norm(normal)
    for j in range(5):
        side=(j-2)*2.0*width
        root=palm+normal*side-v*abs(j-2)*2
        tip=root+v*(17-abs(j-2)*2.5)*width+normal*side*1.45+[0,0,-4]
        bend=(root+tip)/2+[0,-1,-2]
        actor.tube('Segmented ringer finger',[root,bend,tip,tip+v*2+[0,0,-1]],[1.66*width,1.5*width,1.09*width,.23],hide,f'{key}.3',sides=8)
tests=[(f'{k}.{i}',f'{k}.{i}','bell',0) for k in arms for i in [0,2,3]]
tests += [(f'ringer.{i}',f'ringer.{i}','bell',0) for i in range(len(bells))]
def check_cracks():
    from mathutils import Vector
    casting=next(o for o in bpy.context.scene.objects if o.name.startswith('Hollow bell with two'))
    checks={}
    for x,y,label,open_front in [(177,207,'right window',True),(125,223,'left window',True),(151,207,'central web',False),(149,223,'lower web',False)]:
        origin=actor.at(x,y,-110)
        hit,point,_,_=casting.ray_cast(origin,Vector((0,1,0)))
        assert hit and ((point.y>actor.center[1])==open_front),(label,hit,point)
        checks[label]=round((point.y-origin.y)/actor.unit,2)
    return checks
actor.combine_fittings()
actor.export(tests,check_cracks)
