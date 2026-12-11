# Each shoulder, wrist, leading edge and trailing tip was placed on that saint's painting.
def section_point(a,b,c,t):return a*(1-t)**2+b*2*t*(1-t)+c*t*t
for i,side in enumerate(['R','L']):
    sign=i*2-1;base=p3((cx+sign*hw*1.2,cy+12),-10)
    wrist,outer,tip=wings[i]; wrist=p3(wrist,-18-i*3);outer=p3(outer,-25-i*6);tip=p3(tip,-31+i*5)
    elbow=base.lerp(wrist,.48)+V((sign*4,9,-5));k='wing.'+side;kp='pinions.'+side
    pipe('Wing · muscular shoulder and carpus',[base,elbow,wrist],[7.1,5.9,3.9],k,pinion,19,29,1.05,'wings')
    pipe('Wing · leading spar',[wrist,outer,tip],[4.9,2.6,.34],kp,pinion,13,26,1.04,'wings')
    for j in range(6):
        t=(j+.34)/7;start=section_point(base,elbow,wrist,t);finish=start+V((sign*(9+9*t),16+9*sin(t*pi),-3))
        ribbon('Lesser coverts',[start,start.lerp(finish,.52)+V((0,0,1.5)),finish],[1.1,4.2,0.1],k,pinion,1.2,True)
    if i==0 or actor in ('mara_wick','ada_quill','tomas_vane','linn_spoke'):
        # Overlapping convex rachides carry the actual pearl markings on their surfaces.
        inner=base+V((sign*8,29,-3))
        for j in range(16):
            t=j/15
            root=section_point(wrist,wrist.lerp(base,.32)+V((sign*11,5,0)),base,t)
            end=section_point(tip,tip.lerp(inner,.36)+V((sign*16,9,-4)),inner,t)
            bow=section_point(root,outer,end,.47) if j<5 else root.lerp(end,.45)+V((sign*(6+4*t),0,-4))
            width=5.0+3.0*sin(pi*t)
            ribbon('Primary flight', [root,root.lerp(bow,.5),bow,end],[2.3,width,width*.73,.07],kp,pinion,1.72,False)
            pipe('Feather · rachis',[root+V((0,0,1)),bow+V((0,0,1)),end],[.80,.46,.085],kp,bone,6,19)
            for h in [.38,.58,.73]:
                q=section_point(root,bow,end,h)
                pipe('Nacre seam',[q+V((0,0,1.35)),q+V((sign*width*.44,4,.66)),q+V((sign*width*.66,7,.15))],[.20,.15,.045],kp,rim,5,4)
        for j in range(12):
            t=j/11;root=base.lerp(wrist,t);end=root.lerp(tip,.45-.17*(1-t))+V((-sign*j*.28,0,2.0));bow=root.lerp(end,.55)+V((sign*5,-2,2.3))
            ribbon('Median covert · scalloped nacre',[root,bow,end],[1.35,5.2,.1],k,pinion,1.4,True)
    else:
        inner=base+V((sign*9,24,-5));spar=[]
        for j in range(7):
            t=j/6;end=section_point(tip,tip.lerp(inner,.54)+V((sign*11,-10,-8)),inner,t)
            start=wrist.lerp(base,t*.52);bow=start.lerp(end,.48)+V((sign*9,-3,-8*sin(pi*t)))
            spar.append((start,bow,end))
            pipe('Membrane · branching digit',[start,bow,end],[1.55,.93,.14],kp,pinion,9,19,.8,'wings')
        for j in range(6):
            vs=[];uv=[];fs=[];n=12;m=14
            for row in range(m+1):
                t=row/m
                for col in range(n+1):
                    f=col/n;cross=t*(1-.13*sin(pi*f)**.7)
                    a=section_point(*spar[j],cross);b=section_point(*spar[j+1],cross);q=a.lerp(b,f)
                    q.z-=3.1*sin(pi*t)*sin(pi*f);vs.append(q);uv.append(proj(q))
            for row in range(m):
                for col in range(n):
                    if (row in (6,7,8) and col in (5,6) and j%2==0) or (row>=12 and col==3 and j%3==0):continue
                    k0=row*(n+1)+col;fs.append((k0,k0+1,k0+n+2,k0+n+1))
            geom('Punctured membrane · lobe '+str(j),pinion,vs,fs,kp,uv)
    for j in range(9):
        t=j/9;q=section_point(base,elbow,wrist,t)
        orb('Wing · scapular scale',q+V((0,-1,2.9)),(2.0,2.35,1.15),k,pinion)
# Hand-held implements, each with its own volume and point of support.
pk='implement';front=24
def stick(points,r=.9,mat=gold,name='Implement · chased shaft'):
    pipe(name,[p3(p,front) if len(p)==2 else p for p in points],[r,r*.86,r*.71],pk,mat,9,max(9,len(points)*4))
def roundel(x,y,rx,ry,r=.6,depth=front,mat=gold):
    loop('Implement · ferrule',(x,y,depth),rx,ry,pk,mat,r)
def shawl(ps,ws):ribbon('Implement · veiling',[p3(p,front+.5) for p in ps],ws,pk,paint,2.2,True,split=True)
def cup(x,y,rx,h):
    loft('Implement · hollow repoussé bowl',[(x,y+h,front,1.5,1.5),(x,y+h*.85,front,rx*.48,rx*.24),(x,y+h*.48,front,rx*.87,rx*.48),(x,y,front,rx,rx*.62)],pk,gold,.24,16,L=12,N=39)
    for j in range(3):
        a=tau*j/3;stick([(x+rx*cos(a),y,front+rx*.6*sin(a)),(x+rx*.46*cos(a),y+h*.86,front+rx*.27*sin(a))],.43,rim)
def dial(x,y,rr,n):
    for a in [1,.80,.58]:roundel(x,y,rr*a,rr*a,r=.49)
    for j in range(n):
        a=tau*j/n;stick([(x+rr*.58*cos(a),y+rr*.58*sin(a)),(x+rr*cos(a),y+rr*sin(a))],.52)
def plate(x,y,w,h,key=pk):
    vs=[(x-w,y-h,front),(x+w,y-h+2,front-1),(x+w,y+h,front),(x-w,y+h+2,front+1)]
    geom('Implement · document',paint,vs,[(0,1,2,3)],key)
    for i in range(4):stick([vs[i],vs[(i+1)%4]],.45,rim)
if kind=='candle':
    loft('Memorial taper',[(tx,ty,front,1.45,1.45),(tx,ty+9,front,2.4,2.4),(ux,uy,front,2.6,2.6)],pk,paint,.34,7,L=15,N=25)
    cup(ux,uy,4.5,4);stick([(tx,ty),(tx+.7,ty-5)],.57,silk)
    for j in range(8):a=tau*j/8;stick([(tx+2*cos(a),ty+.5,front+2*sin(a)),(tx+2*cos(a),ty+4+j%3,front+2*sin(a))],.4,bone)
elif kind=='oar':
    stick([(ux,uy),(tx,ty+31)],1.3,linen);ribbon('Copper-clad oar blade',[p3((tx-7,ty+69),front),p3((tx-5,ty+35),front),p3((tx,ty),front)],[1.8,7.1,3.4],pk,paint,1.45,True)
elif kind=='book':
    for s in [-1,1]:
        c=V(((tx+ux)*.5,(ty+uy)*.5,front+1));q=c+V((s*10,-4,-3))
        for j in range(4):
            vs=[(c.x,c.y-15,c.z+j*.37),(q.x+s*5,q.y-16,q.z+j*.37),(q.x+s*6,q.y+15,q.z+j*.37),(c.x,c.y+14,c.z+j*.37)]
            geom('Scar register · layered leaves',paint,vs,[(0,1,2,3)],pk)
    q=arms[0][-1];stick([q,q+V((-10,-18,4))],.43);ribbon('Writing quill',[q+V((-5,-10,2)),q+V((-13,-20,3)),q+V((-25,-25,4))],[.3,2.7,.2],pk,pinion,.65)
elif kind=='mask':
    loft('Breathing mask',[(tx+8,ty-4,front,4,2),(tx+8,ty+8,front,12,5),(ux-8,uy-1,front,8,4),(ux-8,uy+3,front,2,1)],pk,paint,.7,5,N=36,L=19)
    for s in [-1,1]:
        roundel(tx+8+s*5.5,ty+5,3.0,1.35,.54,front+4,silk)
    stick([(tx,ty),(tx-8,ty-13),(tx-27,ty-16),(tx-31,ty-29)],.32,rim)
elif kind=='heartbell':
    loft('Heart bell',[(tx,ty,front,2,2),(tx,ty+4,front,4,3),(ux,uy-5,front,7,5),(ux,uy,front,9,6)],pk,gold,.33,12,N=34,L=17);orb('Clapper',(ux,uy+2,front),(2.4,3,2),pk,silk)
elif kind=='ladle':
    stick([(ux,uy),(tx,ty)],.80);orb('Spoon bowl',(tx,ty,front),(6.5,2.6,3),pk,gold);cup(179,121,18,11)
elif kind=='spindle':
    stick([(tx,ty-14),(ux,uy)],.8);loft('Suture spool',[(tx,ty-3,front,6,6),(tx,ty,front,8,7),(tx,ty+17,front,7,6),(tx,ty+20,front,9,7)],pk,paint,.2,8,L=23,N=31)
    stick([(tx,ty),(148,77,26),(183,64,24),arms[1][-1]],.22,rim)
elif kind=='weathervane':
    stick([(ux,uy),(tx,ty-14)],1.24);stick([(tx+8,ty),(tx-31,ty-7)],.62)
    shawl([(tx,ty-1),(tx-23,ty-5),(tx-45,ty-17),(tx-61,ty-8)],[5,4,4,0])
    plate(201,122,16,26)
elif kind=='lenses':
    for x,y,rad,sx in [(tx,ty+5,10,1),(ux,uy,6.7,0)]:
        roundel(x,y,rad,rad*1.17,.83);orb('Hand-ground glass',(x,y,front),(rad*.90,rad*1.06,.9),pk,glass)
        if sx:stick([(x,y+rad),(x-4,y+61)],.70)
    for j in range(7):
        f=j/7;x=wx-29*f;y=wy+96*f;loop('Overskirt · optical bezel',(x,y,18),4.6+f,6.2+f,'hips',rim,.67)
        orb('Worn convex glass',(x,y,18),(4.2+f,5.8+f,.8),'hips',glass)
elif kind=='crook':
    stick([(ux,uy),(tx+6,ty+24),(tx+4,ty+5),(tx-1,ty-5),(tx-12,ty-6),(tx-19,ty+1),(tx-17,ty+9)],1.4)
elif kind=='keys':
    for j in range(6):
        x=ux+(j-2.5)*2.5;y=uy+(j%3)*3;roundel(x,y,2.25,2.7,.56);stick([(x,y+3),(x-.2,y+12),(x+2,y+12),(x+2,y+9)],.58)
    roundel(tx,ty,6,6,.69);stick([(tx,ty+5),(tx-1,ty+46),(tx+3,ty+46),(tx+3,ty+42)],1.05)
elif kind=='shears':
    for s in [-1,1]:
        roundel(tx+s*3,ty+2,2.8,4.4,.65)
        stick([(tx+s*3,ty+5),(tx-1,ty+12),(ux+s*4,uy)],.78)
    shawl([(231,89),(223,132),(218,182),(221,239)],[1.4,17,27,18])
elif kind=='scale':
    stick([(tx,ty-7),(tx,ty+10)],.75);stick([(tx-27,ty+27),(tx,ty+10),(tx+26,ty+27)],.75)
    for s in [-1,1]:
        xx=tx+s*24; yy=uy+(4 if s<0 else -4)
        for off in [-6,0,6]:stick([(xx,ty+24),(xx+off,yy)],.26,rim)
        cup(xx,yy,7.6,3.1)
elif kind=='clock':
    stick([(ux,uy),(tx-3,ty+13)],1.15);dial(tx,ty,20,12)
    stick([(tx-2,ty+6),(tx,ty),(tx+9,ty-11)],.82,silk)
elif kind=='wheel':
    stick([(ux,uy),(tx,ty)],1.20);dial(tx,ty,22,8)
    for j in range(8):
        a=tau*(j+.5)/8;xx=tx+23*cos(a);yy=ty+23*sin(a);plate(xx,yy,2.9,3.7)
    stick([(238,141),(240,153)],.4);loft('Side lantern',[(240,151,front,2,2),(240,154,front,4,4),(240,164,front,3,3),(240,166,front,2,2)],pk,pearl,.2,5,N=12,L=7)
elif kind=='thorn':
    stick([(ux,uy),(tx+1,ty+57),(tx-5,ty+25),(tx,ty)],1.6,linen)
    for j in range(12):
        yy=ty+j*12;sg=(-1)**j;stick([(tx,yy),(tx+sg*7,yy-6),(tx+sg*12,yy-15)],.68)
elif kind=='fan':
    c=p3((tx,ty),front);vs=[];fs=[];n=25
    for j in range(n):
        a=-2.87+j*2.68/(n-1);d=V((cos(a),sin(a),0));edge=c+d*(57+1.8*(j%2))+V((0,0,2.4*(j%2)))
        vs.extend([c+d*5,c+d*22+V((0,0,j%2)),edge])
        if j:fs.extend([(j*3-3,j*3,j*3+1,j*3-2),(j*3-2,j*3+1,j*3+2,j*3-1)])
        stick([c,edge],.37,rim)
    geom('Fan · individually pleated leaves',paint,vs,fs,pk)
# Each mesh has correct UVs and a deforming armature, including individual props.
exec(compile((here/'late_implements.py').read_text(encoding='utf-8-sig'),'Tailored implements','exec'))
exec(compile((here/'mantles.py').read_text(encoding='utf-8-sig'),'Saint mantles','exec'))
exec(compile((here/'tailoring.py').read_text(encoding='utf-8-sig'),'Saint tailoring','exec'))
exec(compile((here/'bindings.py').read_text(encoding='utf-8-sig'),'Handheld articulation','exec'))
for (name,material),(vs,fs,uv,groups) in parts.items():
    shaped=[]
    for (x,y,z),g in zip(vs,groups):
        d=y
        if g in ('hips','chest','neck') or 'thigh.' in g or 'shin.' in g:d*=body_depth
        elif g.startswith(('wing.','pinions.')):
            d=d*(1.0+.72*sweep)+scale*sweep*19*min(1,abs(x)/.7)**1.6
        elif g=='head':
            d*=1.16
            if 'hair' in name.lower() and y>0:d*=hair_depth
        shaped.append((x,d,z))
    vs=shaped
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],fs);data.materials.append(material);data.update()
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.parent=rig;mod=obj.modifiers.new('Deform','ARMATURE');mod.object=rig
    by={}
    for ix,group in enumerate(groups):by.setdefault(group,[]).append(ix)
    for group,indices in by.items():obj.vertex_groups.new(name=group).add(indices,1,'REPLACE')
    lay=data.uv_layers.new(name='Fitted portrait')
    for lp in data.loops:lay.data[lp.index].uv=uv[lp.vertex_index]
    if rear_mat and material in (paint,pinion):
        data.materials.append(rear_mat)
        for f in data.polygons:
            if f.normal.y>.26:
                f.material_index=1
                for lp in f.loop_indices:lay.data[lp].uv=rear_uv(name,vs[data.loops[lp].vertex_index])
    for f in data.polygons:f.use_smooth=True
rig['reference']=ref.name;rig['studio_decision']=spec['decision']
bpy.ops.export_scene.gltf(filepath=str(out),export_animations=False,export_image_format='JPEG',export_image_quality=92,export_extras=True)




