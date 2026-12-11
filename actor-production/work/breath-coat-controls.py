# Calibrated shared construction for coat hems and cuff interiors. Dimensions come from each portrait.
def strip(n,rows,m,group,fold=2):
    points=[];faces=[];weights=[];UV=[]
    for j in range(37):
        t=j/36;cx,y,z,width=spline(rows,t)
        for i in range(14):
            u=i/13;x=cx+(u-.5)*width
            p=[x,y+t**5*(2.0*math.sin(u*15)+1.7*math.sin(u*8.4)),z+fold*math.sin(u*9+t*3)]
            points.append(p);UV.append((x/320,1-p[1]/480));g=group(t) if callable(group) else group;weights.append(g if isinstance(g,dict) else {g:1})
    for j in range(36):
        for i in range(13):
            a=j*14+i;faces.append((a,a+14,a+15,a+1))
    ob=put(n,points,faces,m,weights,UV)
    mod=ob.modifiers.new('Rolled edge thickness','SOLIDIFY');mod.thickness=.004
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_move_to_index(modifier=mod.name,index=0);bpy.ops.object.modifier_apply(modifier=mod.name)
def rosette(n,path,rad,m,k):
    pts=[spline(path,i/36) for i in range(37)];tube(n,pts,[rad]*37,m,k,8)
for tag,arm in arms.items():
    joint('shoulder.'+tag,arm[0],arm[1],'body')
    joint('cuff.'+tag,arm[1],arm[-1],'shoulder.'+tag)
    joint('fringe.'+tag,arm[-1],np.array(arm[-1])+[0,26,1],'cuff.'+tag)
for tag,leg in legs.items():
    p=root
    for part,a,c in zip(['thigh','shin','foot'],leg,leg[1:]):
        n=part+'.'+tag;joint(n,a,c,p);p=n
for name,rows in tails.items():
    p=rows[0][:3];q=rows[-1][:3];joint(name,p,q,root)
