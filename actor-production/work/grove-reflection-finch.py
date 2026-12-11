# A single crowned glass feather. The same bird is visible from both sides,
# with each painted face following the camber and twist of the vane.
D=np.load(b.out/'feather-outline.npz');ts=D['ts'];ext=D['edges']
p=np.array([37.,292.]);axis=np.array([416.,-233.]);length=np.linalg.norm(axis);axis/=length;cross=np.array([-axis[1],axis[0]])
def geometry(t,s):
    xy=p+axis*t*length+cross*s
    camber=7.8*math.sin(t*math.pi)-.054*s+(.22*t-.09)*s+4.8*math.sin(s/34+t*2.3)
    return (xy[0],xy[1],camber)
spans=[.005,.25,.46,.71,.95]
for i in range(4):bone('shaft.'+str(i),geometry(spans[i],0),geometry(spans[i+1],0),None if i==0 else 'shaft.'+str(i-1))
for i,(t,s) in enumerate([(.43,-24),(.69,-30),(.46,26),(.71,29)]):
    bone('vane.'+str(i),geometry(t,0),geometry(t,s),'shaft.'+str(1 if t<.5 else 2))
b.addbones(bones)
def weights(t,s):
    seg=min(3,max(0,np.searchsorted(spans[1:],t,side='right')))
    result={'shaft.'+str(seg):1.}
    if seg<3 and spans[seg+1]-.047<t:
        a=.5+(t-spans[seg+1])/.094;result={'shaft.'+str(seg):1-a,'shaft.'+str(seg+1):a}
    elif seg>0 and t<spans[seg]+.047:
        a=.5+(t-spans[seg])/.094;result={'shaft.'+str(seg-1):1-a,'shaft.'+str(seg):a}
    lateral=min(1,max(0,(abs(s)-3)/18))*min(1,max(0,(t-.19)/.13))*min(1,max(0,(.99-t)/.15))
    if lateral:
        blend=float(np.clip((t-.50)/.13,0,1))
        result={k:v*(1-lateral) for k,v in result.items()};i=0 if s<0 else 2
        result['vane.'+str(i)]=lateral*(1-blend);result['vane.'+str(i+1)]=lateral*blend
    return result
vs=[];faces=[];mats=[];wg=[];xy=[];K=37
for layer in range(2):
    for j,t in enumerate(ts):
        lo,hi=ext[j]
        for k in range(K):
            portion=k/(K-1);s=lo*(1-portion)+hi*portion
            x,y,d=geometry(t,s);wall=.43+1.45*math.sin(portion*math.pi)+.6*math.exp(-abs(s)/5)
            vs.append(b.at(x,y,d+(-wall if layer==0 else wall)));xy.append((x,y));wg.append(weights(t,s))
    for j in range(len(ts)-1):
        for k in range(K-1):
            a=layer*len(ts)*K+j*K+k;f=(a,a+1,a+K+1,a+K)
            faces.append(f if layer else f[::-1]);mats.append(layer)
offset=len(ts)*K
for j in range(len(ts)-1):
    for k in [0,K-1]:
        a=j*K+k;faces.append((a,a+K,a+K+offset,a+offset));mats.append(2)
for j in [0,len(ts)-1]:
    for k in range(K-1):
        a=j*K+k;faces.append((a,a+1,a+1+offset,a+offset));mats.append(2)
surface=paint.node_tree.nodes.get('Principled BSDF')
surface.inputs['Metallic'].default_value=.27
surface.inputs['Roughness'].default_value=.40
surface.inputs['Specular IOR Level'].default_value=.24
surface.inputs['Coat Weight'].default_value=.16
ob=b.mesh('Two-sided finch reflected on one glass feather',vs,faces,paint,wg)
reverse=paint.copy();reverse.name='Finch reflected on the reverse';ob.data.materials.append(reverse);ob.data.materials.append(gold)
for poly,idx in zip(ob.data.polygons,mats):poly.material_index=idx
uv(ob,xy)
# Model the actual rachis as a taper, and fit individual barbs along both edges.
for j in range(4):
    a=spans[j];end=spans[j+1] if j<3 else .988
    path=[np.array(geometry(t,-1.2))+[0,0,-2.15] for t in np.linspace(a,end,23)]
    rod('Polished glass rachis',path,[max(.35,2.12*(1-t)**.59) for t in np.linspace(a,end,23)],paint,'shaft.'+str(j),12)
for side in [-1,1]:
    for i,t in enumerate(np.linspace(.13,.90,26)):
        lo,hi=np.array([np.interp(t,ts,ext[:,q]) for q in range(2)])
        s=lo if side<0 else hi
        if abs(s)<3:continue
        key=('vane.'+str((2 if side>0 else 0)+(1 if t>.56 else 0))) if t>.24 else 'shaft.0'
        if t<.28:
            pts=[geometry(t,s*.62),geometry(t+.011,s*.87),geometry(t+.022,s+3*side)]
            rod('Unzipped quill barb',pts,[.75,.59,.12],gold,key,6)
    for j in range(1,4):
        aa=max(.255,spans[j]);bb=.983 if j==3 else spans[j+1]
        path=[]
        for t in np.linspace(aa,bb,32):
            s=np.interp(t,ts,ext[:,0 if side<0 else 1])
            path.append(np.array(geometry(t,s))+[0,0,-.24])
        key='vane.'+str((2 if side>0 else 0)+(1 if j>=2 else 0))
        rod('Thin rolled edge of the glass vane',path,[.25+.08*math.sin(i*.8) for i in range(32)],gold,key,7)
tests=[(n,n,'shaft.0',0) for n in ['shaft.1','shaft.2','shaft.3',*[f'vane.{i}' for i in range(4)]]]
def verify():
    sc=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    # Reverse-side UVs must return to the same illustrated eye even though its
    # outward normal is reversed; both intersections are on the feather itself.
    probes=[]
    for z,sgn in [(-160,1),(160,-1)]:
        hit,pos,normal,face,ob,_=sc.ray_cast(dg,b.at(307,94,z),Vector((0,sgn,0)))
        assert hit and 'finch reflected' in ob.name.lower(),(hit,ob)
        mat=ob.data.materials[ob.data.polygons[face].material_index];assert 'Finch' in mat.name or mat.name.startswith('Glasswood illustration')
        probes.append(float(pos.y/b.unit))
    assert abs(probes[1]-probes[0])>1.
    return {'opposedEyeRays':2,'glassThicknessAtEye':round(abs(probes[1]-probes[0]),3)}
