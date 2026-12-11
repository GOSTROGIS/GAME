# A continuous rear coat joins the portrait's two long edges. The split hem follows both legs.
def textile(name,rows,mat,groups,uvs):
    h=len(rows);n=len(rows[0])
    fs=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(h-1) for j in range(n-1)]
    ob=b.mesh(name,[b.at(*v) for row in rows for v in row],fs,mat,groups)
    layer=ob.data.uv_layers.new(name='Calibrated portrait')
    for loop in ob.data.loops:layer.data[loop.index].uv=uvs[loop.vertex_index]
    return ob
for sign,tag in [(-1,'L'),(1,'R')]:
    rows=[];groups=[];uvs=[]
    for k in range(45):
        t=k/44;row=[]
        radius=np.interp(t,[0,.08,.25,.4,1],[25,45,40,41,77])
        ymid=85+t*291
        for j in range(28):
            u=j/27;theta=u*1.63;ang=theta*sign
            slit=max(0,(t-.57)/.43)*7
            x=161+sign*slit+math.sin(ang)*radius
            y=ymid+t**3*(8*math.sin(u*18+sign*1.1)+5*math.sin(u*51)) + (1-t)*5*np.cos(theta)
            z=(34-8*t)*math.cos(theta)+4+.5*t+np.sin(u*29+.6*math.sin(t*4))*(2+5*t)
            row.append((x,y,z))
            f=max(0,min(1,(t-.29)/.18));groups.append({'spine':1-f,'lapel.'+tag:f})
            uvs.append(((129+8*math.cos(u*7)+3*math.sin(t*3))/320,1-(110+t*82)/480))
        rows.append(row)
    textile('Back coat with split walking vent '+tag,rows,paint,groups,uvs)
# Individual locks along the rear hairline have tapered ends and longitudinal pigment.
hairmat=b.mat('Near-black wet hair',(.021,.015,.012),.08,.58)
for i in range(39):
    u=(i+.5)/39;theta=(u-.5)*3.33
    x=158+20*np.sin(theta);z=9+16*np.cos(theta)
    start=(158+15*np.sin(theta),23+5*abs(np.sin(theta)),9+12*np.cos(theta))
    end=(x-4+3*np.sin(i*2.3),77+8*np.cos(i*1.6)+4*np.cos(theta),z+1)
    pts=[start,((start[0]+x)*.5,36,z-1),(x,48,z+1),(x-1,64,z+3),end]
    b.tube('Separate wet hair lock',pts,[1.2,2,2.2,1.6,.25],hairmat,'head',sides=7)
# Overlapping roofing tiles on each raised shoulder and ribbed under-straps.
tile=b.mat('Weathered roofing slate',(.065,.055,.044),.21,.67)
for tag,x0,y0,sgn in [('L',109,80,-1),('R',205,83,1)]:
    for k in range(3):
        cx=x0+sgn*k*1.1;cy=y0+k*4.2
        pts=[(cx+sgn*15,cy+4,-5),(cx-sgn*11,cy-6,-6),(cx-sgn*11,cy-8,12),(cx+sgn*15,cy+3,15)]
        vs=[b.at(x,y+dy,z) for dy in (0,2.4) for x,y,z in pts]
        b.mesh('Roof slate lamination',vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],tile,'shoulder.'+tag)

# Smooth skull sections keep the nose and brow continuous across the turning head.
headrows=[(16,153,163,4,13),(19,145,173,10,17),(24,141,179,14,20),(30,137,181,16,20),(39,135,183,19,19),(46,136,184,19,19),(53,138,183,18,19),(61,140,181,15,17),(66,145,177,13,15),(71,153,173,8,11),(73,158,169,5,8)]
levels=np.array(headrows);ys=np.linspace(16.15,72.85,46);N=84;verts=[];faces=[];UV=[]
for y in ys:
    l,r,front,back=[np.interp(y,levels[:,0],levels[:,i]) for i in range(1,5)]
    for j in range(N):
        a=math.tau*j/N;sn=math.sin(a);cs=math.cos(a);x=(l+r)/2+sn*(r-l)/2
        z=3+(-front*cs if cs>0 else -back*cs)
        if cs>0:
            z-=cs*(5.0*math.exp(-((x-174)/3.7)**2-((y-49)/8)**2)+2.5*math.exp(-((x-161)/7)**2-((y-54)/5)**2)+1.7*math.exp(-((x-170)/7)**2-((y-61)/2.8)**2))
        else:
            z+=1.7*math.sin(a*27+y*.06)*abs(cs)
        verts.append(b.at(x,y+2.7*max(0,(y-54)/19)**1.4,z))
        if cs>-.10:UV.append((x/320,1-y/480))
        else:UV.append(((145+4*math.sin(a*11)+2*math.cos(y*.17))/320,1-(25+(y-16)*.21)/480))
for i in range(len(ys)-1):
    for j in range(N):faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
faces+=[tuple(reversed(range(N))),tuple((len(ys)-1)*N+j for j in range(N))]
portrait=paint.copy();portrait.name='Portrait skin and dark hair'
shader=portrait.node_tree.nodes.get('Principled BSDF');shader.inputs['Metallic'].default_value=0
shader.inputs['Specular IOR Level'].default_value=.17
portrait.node_tree.links.new(portrait.node_tree.nodes.get('Image Texture').outputs[0],shader.inputs['Emission Color'])
shader.inputs['Emission Strength'].default_value=.12
head=b.mesh('Angular cheek, brow and jaw',verts,[tuple(reversed(f)) for f in faces],portrait,'head')
layer=head.data.uv_layers.new(name='Calibrated portrait')
for lp in head.data.loops:layer.data[lp.index].uv=UV[lp.vertex_index]
# Temple strands overlap the hairline on the near side of the face.
for i in range(6):
    x=141+i*1.15;y=27+i*.38
    b.tube('Loose temple lock',[(x+4,y,-8),(x,y+9,-12),(x-1,y+20,-13),(x+.5,y+30+i*.5,-10)],[.48,.88,.65,.10],hairmat,'head',sides=7)
skin=b.mat('Weathered fingers',(.17,.094,.063),.04,.7)
for tag,cx,cy,z,sign in [('L',96,249,-6,-1),('R',231,249,7,1)]:
    for i in range(4):
        x=cx+(i-1.5)*2.5;end=cy+13+3*math.sin((i+.5)*math.pi/4)
        pts=[(x,cy,z),(x+sign*1.6,cy+6,z-1.5),(x+sign*1.3,end-4,z-2.2),(x+sign*.1,end,z-3.0)]
        b.tube('Relaxed finger',pts,[1.65,1.5,1.23,.60],skin,'hand.'+tag,sides=9)
    x=cx-sign*4
    b.tube('Opposed thumb',[(x,cy-3,z-1),(x-sign*2.8,cy+1,z-4),(x-sign*4.5,cy+6,z-5),(x-sign*4.2,cy+9,z-5)],[2,1.7,1.4,.65],skin,'hand.'+tag,sides=9)
for tag,x,y,z,sign in [('L',103,95,-4,-1),('R',211,94,6,1)]:
    b.tube('Diagonal roof brace',[(x+sign*7,y-4,z),(x-sign*4,y+18,z-1)],[1.75,1.5],tile,'shoulder.'+tag,sides=5)

earskin=b.mat('Warm auricle',(.121,.072,.053),0,.79)
earshade=b.mat('Ear concha shadow',(.047,.029,.024),0,.85)
b.tube('Ear concha',[(143.3,46,-10.2),(142.7,51,-10.9),(144.1,55,-10.8)],[1.65,2.3,1.2],earshade,'head',sides=12)
b.tube('Ear helix',[(144.4,46,-11),(142.8,45.7,-11.4),(140.9,47.2,-11.2),(141.3,50.8,-11.7),(143.2,54.6,-11.8),(144.1,54.9,-11.7)],[.6,.8,.8,.74,.73,.48],earskin,'head',sides=10)
