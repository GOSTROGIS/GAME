arms=[[(95,207,3),(87,218,-2),(82,225,-5),(85,238,-12)],[(147,209,7),(161,225,5),(171,239,-5),(174,254,-14)]]
legs=[[(116,254,3),(102,265,-1),(85,285,-7),(134,308,-7)],[(135,252,7),(145,282,10),(172,317,3),(194,360,-13)]]
skeleton((127,253,4),(125,236,3),(123,196,0),arms,legs,'waterbed')
joint('harpoon',(171,253,-16),(257,283,-17),'palm.R');joint('current',(213,124,18),(244,122,20),'waterbed')
joint('tether.cut',(213,124,16),(219,153,12),'current')
b.addbones(bones);swatch=(118,221,5,8)
organic('Armored hunter torso',[(123,195,2),(125,208,2),(123,224,3),(123,238,4),(126,255,4)],[(7,6),(22,13),(19,14),(15,11),(18,12)],'back')
ell('Swimming pelvis',(129,253,5),(16,12,12),scale,'hips',(133,253,6,5))
organic('Barbed spear-shaped head',[(132,151,3),(128,162,3),(123,175,2),(119,185,0),(111,195,-4)],[(1,2),(9,7),(12,9),(10,8),(1,2)],'skull',(125,170,5,6))
for j,(p,q,wd) in enumerate([((117,180,0),(110,151,4),4),((122,174,2),(129,138,5),8),((130,178,4),(140,149,6),6)]):
    fin('Shell crest along harpooner head',p,q,wd,2.8,'skull')
orbit((118,181,-8),2.3,'skull')
for j in range(9):
    s=-1 if j%2 else 1;branching((123+s*8,157+3.3*j,j*.45),7+j%3,s,'skull')
bodyparts(arms,legs,[[(6,5),(6,5),(4.2,3.8),(3.3,3)],[(9,8),(8,6.6),(5,4.5),(3.8,3.4)]],[[(11,10),(11,9),(9.5,8),(4.5,4.1)],[(11,10),(10,8.5),(8.5,7),(5.3,4.9)]])
membrane('Folded web',(134,305,-7),[(130,351,-14),(137,344,-16),(145,353,-11)],'foot.L')
membrane('Outstretched web',(193,357,-13),[(181,393,-24),(199,403,-33),(212,393,-23),(222,394,-15)],'foot.R')
mantle((126,247,5),16,10,48,'hips',17)
for i,s in enumerate(['L','R']):
    p=np.array(arms[i][0]);sg=1 if i else -1
    for j in range(5):fin('Rasped shoulder shell',p+[0,1.7*j,j],p+[sg*(12+j*1.5),4+3*j,2+j],5.6-.43*j,2.1,'upper.'+s)
    q=np.array(arms[i][-1]);ell('Webbed harpoon grip',q,(5,5.4,4.1),scale,'palm.'+s)
    for j in range(4):
        c=q+[j*1.5-2.5,0,-1.1];tube('Finger around harpoon',[c,c+[0,4,-1.6],c+[.2,4,-4],c+[1,1,-5]],[.95,.98,.8,.58],scale,'palm.'+s,7)
for x,y,rad in [(130,207,3.0),(117,219,2.6),(135,225,2.8)]:
    ell('Bioluminescent spot',(x,y,-10),(rad,rad,rad*.6),aqua,'back')
# Slender iron spear with a forked, open barb.
a=np.array([44,231,-12]);c=np.array([272,289,-19]);axis=unit(c-a)
tube('Weathered driftwood harpoon shaft',[a,a+.13*(c-a),a+.71*(c-a),a+.83*(c-a)],[.85,2.1,2.05,1.55],scale,'harpoon',12)
for t in [.05,.085,.18,.55,.76,.80]:
    p=a+t*(c-a);tube('Cord binding on spear',[p-axis,p+axis],[2.45,2.5],kelp,'harpoon',12)
p=a+.79*(c-a);tube('Long outer barb',[p,p+[16,-2,-.4],c],[1.7,1.45,.18],horn,'harpoon',7)
tube('Barbed return tine',[p+[0,1,0],p+[19,7,.6],c],[1.3,1.35,.20],shell,'harpoon',7)
tube('Backward-facing hook',[p+[17,4,0],p+[11,-5,0],p+[9,-7,0]],[1.0,.72,.16],horn,'harpoon',7)
# Swept, independently aligned flow ribbons maintain transparent gaps at every angle.
mist=b.mat('Translucent tidal spray',(.04,.115,.149),.03,.55)
tex=mist.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(b.out/'undertow-wisps.png'));tex.image.pack()
shader=mist.node_tree.nodes.get('Principled BSDF')
for aa,bb in [('Color','Base Color'),('Alpha','Alpha'),('Color','Emission Color')]:mist.node_tree.links.new(tex.outputs[aa],shader.inputs[bb])
shader.inputs['Emission Strength'].default_value=.46
for j in range(15):
    f=j/14;V=[];F=[];UV=[]
    path=[(125+f*5,111+14*f,19+f*3),(144,100+15*f,15+9*f),(168,121+11*f,11+15*f),(189,125+18*f,9+17*f),(211,109+29*f,15+15*f),(234,89+53*f,14+20*f),(268+15*f,76+103*f,6+28*f)]
    for i,t in enumerate(np.linspace(0,1,44)):
        q=spline(path,t);q[1]+=(1.5+1.9*f)*math.sin(t*13+j*.47);w0=.18+1.5*math.sin(math.pi*t)
        for k in range(3):
            h=k-1;V.append(q+[0,h*w0,.7*h+.55*h*h]);UV.append((t,k/2))
            if i and k:v=i*3+k;F.append((v-4,v-3,v,v-1))
    ob=put('Breaking current spray',V,F,mist,'current');uv=ob.data.uv_layers.new()
    for lp in ob.data.loops:uv.data[lp.index].uv=UV[lp.vertex_index]
end=np.array([213,125,18]);source=np.array([192,269,-16])
path=[source,(220,261,-11),(245,241,-1),(253,214,3),(244,183,9),(226,154,14),end]
ts=np.linspace(0,1,61);pts=[spline(path,t) for t in ts];ob=b.tube('Line from harpoon to the current',pts,[.56]*len(ts),kelp,'harpoon',sides=7)
ob.vertex_groups.clear()
for i,t in enumerate(ts):
    f=t*t*(3-2*t)
    for name,v in [('harpoon',1-f),('tether.cut',f)]:
        if v<=0:continue
        g=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);g.add(list(range(i*7,i*7+7)),v,'REPLACE')
ell('Knotted current anchor',end,(3.5,4,2.1),scale,'tether.cut',(213,125,2,3))
# Fixed, dark contact under the hunter forms the reference for independent current and gait checks.
ell('Contact shadow beneath raised web',(193,398,12),(14,.65,9),web,'waterbed')

# Lay overlapping scales along the two thighs and the crest of the spine.
for i,s in enumerate(['L','R']):
    a=np.array(legs[i][0]);z=np.array(legs[i][1]);sg=1 if i else -1
    for j in range(7):
        c=a+(z-a)*(j/9)+[sg*5,-2,-3]
        fin('Weathered thigh scale',c,c+[sg*(7+j*.4),9+j*.4,1],4.5,2.1,'thigh.'+s,(128,246,6,9))
