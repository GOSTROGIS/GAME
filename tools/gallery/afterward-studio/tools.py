"""Signed-depth surface tools for relief sculpture, folded sheet metal, textile and articulated anatomy."""
from math import sin,cos,pi,tau,exp
from functools import lru_cache
V=Vector
H=float(np.ptp(points[:,2]))
@lru_cache(maxsize=120000)
def surf(u,v,side):
    return screen(u,v,side)
def loc(x,y,side='front',offset=0):
    q=surf(round(x,3),round(y,3),side).copy();q.y+=offset*H;return q
def tube3(name,ps,rs,key,mat=None):
    obj=tubing(name,ps,[r*H for r in rs],mat or face_material,key,10)
    if mat is None:
        layer=obj.data.uv_layers.new(name='Paint on raised anatomy')
        for l in obj.data.loops:layer.data[l.index].uv=uv_point(obj.data.vertices[l.vertex_index].co)
    parts.append(obj);return obj
def cord(name,uv,rs,key,mat=None,side='front',off=-.004):
    return tube3(name,[loc(x,y,side,off) for x,y in uv],rs,key,mat)
def surface(name,fn,key,mat=None,N=32,L=30,thick=0,holes=None):
    vs=[];uvs=[];fs=[];edges={}
    for j in range(L+1):
        for i in range(N+1):
            q=fn(i/N,j/L);vs.append(q);uvs.append(uv_point(q))
    offset=len(vs)
    if thick:vs+=[q+V((0,H*thick,0)) for q in vs];uvs*=2
    for j in range(L):
        for i in range(N):
            if holes and holes((i+.5)/N,(j+.5)/L):continue
            k=j*(N+1)+i;f=(k,k+1,k+N+2,k+N+1);fs.append(f)
            if thick:
                fs.append(tuple(offset+k for k in reversed(f)))
                for a,b in zip(f,f[1:]+f[:1]):
                    if (b,a) in edges:edges.pop((b,a))
                    else:edges[a,b]=True
    if thick:fs.extend((b,a,offset+a,offset+b) for a,b in edges)
    obj=mesh(name,vs,fs,mat or face_material,key,uvs);parts.append(obj);return obj
def bubble(name,x,y,rx,ry,rd,key,mat=None,offset=-.005,at_side='front'):
    c=loc(x,y,at_side,offset)
    def fn(f,t):
        a=f*tau;b=.001+(pi-.002)*t
        q=loc(x+rx*cos(a)*sin(b),y-ry*cos(b),'front')
        q.y=c.y+H*rd*sin(a)*sin(b)
        return q
    return surface(name,fn,key,mat,24,14)
def hand(name,x,y,dx,dy,key,reach=.085,side='front',off=-.017,scale=1,dental=False):
    # Carpal arch, four knuckles, thumbs in opposition and distinct nail plates.
    axis=V((dx,dy));axis.normalize();perp=V((-axis.y,axis.x));center=V((x,y));w=.024*scale
    bubble(name+' · palm heel',x,y,w,reach*.25,.016*scale,key,offset=off)
    for j in range(4):
        a=center+perp*((j-1.5)*w*.47);b=a+axis*(reach*.42)+perp*((j-1.5)*w*.10);e=b+axis*reach*(.42-.055*abs(j-1.5))
        ps=[loc(*a,side,off),loc(*b,side,off-.007),loc(*e,side,off+.002)]
        tube3(name+' · jointed digit',ps,[.0076*scale,.0065*scale,.0038*scale],key)
        bubble(name+' · knuckle',*b,.0066*scale,.0062*scale,.0045*scale,key,offset=off-.008)
        bubble(name+(' · enamel tooth' if dental else ' · opaque nail'),*e,.0045*scale,.0061*scale,.0036*scale,key,ivory if dental else horn,off-.004)
    a=center+perp*w;b=a+axis*reach*.20+perp*w*.48;e=b+axis*reach*.20
    tube3(name+' · opposed thumb',[loc(*a,side,off),loc(*b,side,off-.004),loc(*e,side,off)],[.008*scale,.006*scale,.0035*scale],key)
def strip(name,path,widths,key,rear=False,depth=.006,weather=.5):
    count=len(path)
    def pt(f,t):
        u=min(t,.999999)*(count-1);i=int(u);a,b=path[i:i+2];frac=u-i;xx=a[0]+frac*(b[0]-a[0]);yy=a[1]+frac*(b[1]-a[1]);w0=widths[i]*(1-frac)+widths[i+1]*frac
        x=xx+(f*2-1)*w0;y=yy+weather*.016*sin(18*f+.8)*t**4
        return loc(x,y,'back' if rear else 'front',(1 if rear else -1)*(depth+.006*sin(6*pi*f+t*4)))
    ob=surface(name,pt,key,None,17,25,.004*(1 if not rear else -1),lambda u,t:weather>.5 and t>.72 and any(abs(u-c)<.027 and t>.81+.025*sin(u*10) for c in (.13,.58)))
    if rear:ob['reverseFabric']=True
    return ob
def register():
    # UV projection uses the closed mesh's depth and normal to move between nine cross-faded
    # painting pairs. The side and rear remain painted when the actor turns in game.
    tex=bpy.data.images.load(str(folder/'fitted-colour.jpg'));tex.pack()
    pigment=simple_material('Front and reverse · fitted pigment',(.30,.20,.15));node=pigment.node_tree.nodes.new('ShaderNodeTexImage');node.image=tex
    bs=pigment.node_tree.nodes.get('Principled BSDF');pigment.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    lo,hi=bounds
    for ob in [main,*parts]:
        data=ob.data
        use_all=ob==main
        if not use_all and not any(n and n==face_material for n in data.materials):continue
        slot=len(data.materials);data.materials.append(pigment);uvs=data.uv_layers.active or data.uv_layers.new()
        worldcoords=[v.co.copy() for v in data.vertices]
        for f in data.polygons:
            if not use_all and data.materials[f.material_index]!=face_material:continue
            p=f.center;u,v=uv_point(p);row=round((1-v)*48)/48;col=round(u*48)/48
            front=surf(col,row,'front').y;rear=surf(col,row,'back').y
            depth=np.clip((p.y-front)/max(rear-front,H*.10),0,1)
            n=f.normal.y;mix=np.clip(.58*depth+.42*(.5+.5*n),0,1)
            if not ob.get('reverseFabric') and (depth<.33 or n<-.47 and depth<.65):continue
            tile=8 if mix>.70 or ob.get('reverseFabric') else int(round(8*mix));f.material_index=slot
            for j in f.loop_indices:
                pu,pv=uv_point(worldcoords[data.loops[j].vertex_index]);pu=np.clip(pu,.002,.998);pv=np.clip(pv,.002,.998)
                uvs.data[j].uv=((tile%3+pu)/3,(2-tile//3+pv)/3)
        for f in data.polygons:f.use_smooth=True
ivory=simple_material('Frail ivory · enamel',(.54,.424,.294));horn=simple_material('Weathered fingernail',(.27,.173,.120));bronze=simple_material('Oxidised brass',(.27,.135,.050),.65);iron=simple_material('Blackened flat iron',(.076,.071,.053),.75);dark=simple_material('Interior · umber',(.051,.024,.022));suture=simple_material('Twisted hemp thread',(.285,.185,.087))

def registered_face():
    fn=folder/'face-points.json'
    if not fn.exists():fn=w/'march-source-final'/actor/'face-landmarks.json'
    if not fn.exists():return False
    lm=np.array(json.loads(fn.read_text()))[:468]
    ring=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
    edges=lm[ring,:2];center=lm[[33,263],:2].mean(0);fw=np.ptp(edges[:,0]);fh=lm[152,1]-lm[10,1]
    base=np.median([loc(*p).y for p in lm[[33,263,5,6,50,280],:2]])-.018*H
    width=(bounds[1,0]-bounds[0,0])/(image_bounds[2]-image_bounds[0])
    verts=[]
    for x,y,z in lm:
        q=loc(x,y);q.y=base+(z-lm[[33,263],2].mean())*width*.94;verts.append(q)
    tris=[tuple(int(k.split('/')[0])-1 for k in line[2:].split()) for line in (w/'march-reconstruction-tools/canonical_face_model.obj').read_text().splitlines() if line.startswith('f ')]
    # Recess the primitive scan only inside the face oval to seat the measured eyelids, nose and mouth.
    for vertex in main.data.vertices:
        uv=uv_point(vertex.co);xx=(uv[0]-center[0])/(fw*.54);zz=(1-uv[1]-lm[6,1])/(abs(fh)*.57)
        if xx*xx+zz*zz<1 and vertex.co.y<base+width*fw*.36:vertex.co.y+=H*.033*(1-xx*xx-zz*zz)
    facial=uv_material(w/'march-concepts'/(actor+'.webp'));facial.name='Dedicated measured facial pigment'
    parts.append(mesh('Portrait · 468 measured facial points',verts,tris,facial,'Head',[(x,1-y) for x,y,z in lm]))
    for idx in [[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246],[263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]:
        vr=[verts[j] for j in idx];ce=sum(vr,V((0,0,0)))/len(vr);ce.y-=H*.0008
        texture=[(lm[j,0],1-lm[j,1]) for j in idx];texture.append(tuple(np.mean(texture,0)))
        parts.append(mesh('Damp inset eye',vr+[ce],[(j,(j+1)%len(vr),len(vr)) for j in range(len(vr))],facial,'Head',texture))
    for j in [33,263]:
        src=lm[j];p=verts[j]
        tube3('Outer lid crease',[p,p+V((-.004,.0004,.001))*H],[.0007,.0004],'Head',horn)
    return True

