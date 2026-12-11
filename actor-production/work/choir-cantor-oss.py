bone('cantor',(156,239,4),(154,151,2))
bone('casting',(154,78,2),(156,238,2),'cantor')
bone('crown',(154,78,2),(155,39,1),'casting')
bone('dais',(155,318,4),(155,300,3),'cantor')
bone('undersong',(154,423,10),(156,385,10),'cantor')
urns=[(88,77,-1,13),(48,105,1,10),(31,163,-6,16),(40,214,-9,16),(64,267,-9,16),
      (227,69,-4,15),(270,105,-7,16),(289,150,-10,17),(283,208,-15,18),(257,255,-17,18),(217,299,-16,13)]
for i,(x,y,z,s) in enumerate(urns):bone(f'urn.{i}',(x-2,y-s,z),(x+2,y+s,z),'cantor')
for i,y in enumerate([148,183,216]):
    bone(f'voice.{i}',(154,y-10,-28),(158,y+12,-25),'casting')
b.addbones(bones)
profile=[(65,22),(72,37),(82,42),(99,46),(125,48),(146,49),(168,52),(186,57),(204,63),(216,69),(226,76),(239,82),(247,85)]
def radius(y):return np.interp(y,*zip(*profile))
def missing(y,k):
    if math.cos(k)<.35:return False
    x=155+radius(y)*math.sin(k)
    center=157+4*math.sin(y*.07)+2.5*math.sin(y*.23)
    width=np.interp(y,[99,113,133,155,179,197,212,229,242,248],[0,5,13,22,28,34,25,24,16,8])
    return abs(x-center)<width
def carved_bell():
    ys=np.unique(np.r_[np.arange(65,248,1.7),[v[0] for v in profile]]);N=132;vs=[];fs=[];mats=[];ids={}
    def ix(j,k,inside):
        key=(j,k%N,inside)
        if key not in ids:
            a=k*math.tau/N;y=ys[j];rad=radius(y)-(2.4 if inside else 0);ids[key]=len(vs)
            vs.append(b.at(155+rad*math.sin(a),y+1.4*math.cos(a),3-rad*.78*math.cos(a)))
        return ids[key]
    cells={(j,k) for j in range(len(ys)-1) for k in range(N) if not missing((ys[j]+ys[j+1])*.5,(k+.5)*math.tau/N)}
    for j,k in sorted(cells):
        corners=[(j,k),(j,(k+1)%N),(j+1,(k+1)%N),(j+1,k)]
        a=[ix(*p,False) for p in corners];c=[ix(*p,True) for p in corners]
        fs.extend([a[::-1],c]);mats.extend([0,1])
        for h,n in enumerate([(j-1,k),(j,(k+1)%N),(j+1,k),(j,(k-1)%N)]):
            if n not in cells:
                t=(h+1)%4;fs.append((a[h],a[t],c[t],c[h]));mats.append(2)
    o=b.mesh('Broken open shell of the Last Bell',vs,fs,paint,'casting');o.data.materials.append(iron);o.data.materials.append(bronze)
    for poly,idx in zip(o.data.polygons,mats):poly.material_index=idx
    uv(o)
carved_bell()
for y in [78,84,96,103,114,207,216,238,245]:
    samples=np.arange(121)*math.tau/120;run=[]
    for a in samples:
        if missing(y,a):
            if len(run)>1:tube('Interrupted incised rim',run,[.69]*len(run),bronze,'casting',7)
            run=[];continue
        r=radius(y)+.48;run.append((155+r*math.sin(a),y+1.4*math.cos(a),3-r*.78*math.cos(a)))
    if len(run)>1:tube('Interrupted incised rim',run,[.69]*len(run),bronze,'casting',7)
ring('Crown eye',(154,54,1),(11,17),paint,'crown',4.2,2)
# Individual open urns are arranged clockwise on the broken procession.
for i,(x,y,z,s) in enumerate(urns):
    bn=f'urn.{i}';N=32;vs=[];fs=[]
    levels=[(-.95,.18),(-.78,.57),(-.36,.83),(.06,.91),(.53,.72),(.79,.55),(.84,.48),(.62,.48),(.13,.44),(-.23,.09)]
    for off,r in levels:
        for k in range(N):
            a=k*math.tau/N
            vs.append(b.at(x+s*r*math.cos(a),y+s*off+s*r*.45*math.sin(a),z+s*r*.84*math.sin(a)-off*s*.48))
    for j in range(len(levels)-1):
        for k in range(N):p=j*N+k;q=j*N+(k+1)%N;fs.append((p,q,q+N,p+N))
    o=b.mesh('Resonant urn with a hollow mouth',vs,fs,paint,bn);uv(o)
    ring('Engraved urn rim',(x,y+.78*s,z-.41*s),(.58*s,.25*s),violet if i in [7,8,9] else bronze,bn,.68,1)
for inds in [[0,1,2,3,4],[5,6,7,8,9,10]]:
    pts=[(155,51,11),*[(urns[i][0],urns[i][1],urns[i][2]+8) for i in inds]]
    for j,(a,c) in enumerate(zip(pts,pts[1:])):
        a=np.array(a);c=np.array(c)
        for strand in range(3):
            centers=[a*(1-t)+c*t+[np.sin(t*math.pi)*2+strand*1.7,np.sin(t*math.pi)*(-2+strand),np.sin(t*math.pi)*3] for t in np.linspace(0,1,9)]
            tube('Frayed procession filament',centers,[.28+.16*math.sin(k*.45) for k in range(9)],violet if j>2 else slate,'cantor',7)
for i,(y,rx,ry) in enumerate([(149,12,12),(183,17,13),(216,14,9)]):
    ring('Mouth inside the broken bell',(157,y,-25),(rx,ry),paint,f'voice.{i}',2.9)
    for k in range(4):
        ang=(k+.4)*math.pi*.5
        p=(157+rx*math.cos(ang),y+ry*math.sin(ang),-25);q=(p[0]+6*math.cos(ang),p[1]+8*math.sin(ang),-15)
        tube('Stretched throat filament',[p,q],[1.6,.79],violet,f'voice.{i}',8)
# A hollow stone dais surrounds a further mouth; its chips have real depth around the rim.
N=96;vs=[];fs=[]
for rad,depth in [(1,0),(1,12),(.48,7),(.48,1),(1,0)]:
    for k in range(N):
        a=k*math.tau/N;radial=rad*(1+.014*math.sin(11*a))
        vs.append(b.at(155+radial*74*math.cos(a),313+radial*31*math.sin(a)+depth,3+radial*46*math.sin(a)))
for j in range(4):
    for k in range(N):i=j*N+k;q=j*N+(k+1)%N;fs.append((i,q,q+N,i+N))
o=b.mesh('Hollow vestry dais',vs,fs,paint,'dais');uv(o)
ring('The lowest voice',(155,317,-5),(22,14),bronze,'dais',2.1,2)
fragment('lower.arc',paint,'undersong')
tests=[(n,n,'undersong' if n!='undersong' else 'dais',0) for n in ['casting','crown','dais','undersong',*[f'urn.{i}' for i in range(len(urns))],*[f'voice.{i}' for i in range(3)]]]
def verify():
    through=open_rays([(x,y) for x in [141,148,155,163,169] for y in [313,316,319,322]],9)
    return {'clearDaisSamples':through,'articulatedUrns':len(urns)}
