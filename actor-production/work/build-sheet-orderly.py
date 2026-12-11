"""Restore Sheet Orderly's crawling hands, bound cuffs and independent ward lanterns."""
from pathlib import Path
import runpy,math,numpy as np,bpy,bmesh
w=Path(__file__).resolve().parent;b=runpy.run_path(str(w/'ward-prop-base.py'))['Ward'](w,'sheet_orderly',True);m=b.body
raw={'near.R':[(102,163),(71,212),(60,274),(53,294)],'far.R':[(170,191),(181,221),(187,248),(190,266)],'near.L':[(274,211),(255,266),(249,322),(245,346)],'far.L':[(380,199),(400,244),(409,287),(422,316)]}
lamps=[(100,196,231),(286,245,279),(385,238,277)]
poses={key:[(x,y,b.depth(x,y)) for x,y in pts] for key,pts in raw.items()}
zbody=b.depth(227,188);bones=[('bed',(223,197,zbody),(225,147,zbody),None)]
for key,path in poses.items():
    for i,n in enumerate(['arm.','fore.','palm.']):bones.append((n+key,path[i],path[i+1],'bed' if i==0 else ['arm.','fore.'][i-1]+key))
for i,(x,y,end) in enumerate(lamps):
    z=b.depth(x,end-1);bones.append((f'light.{i}',(x,y,z),(x,end+5,z),'bed'))
b.addbones(bones)
# Remove the baked lantern bodies and fused fingers while preserving folded linen and sleeves.
def cut(x,y):
    if any(abs(x-lx)<(10.7 if i==0 else 11.8) and ly+2<y<ey+19 for i,(lx,ly,ey) in enumerate(lamps)):return True
    for (wx,wy),width in [((60,274),29),((187,248),38),((249,322),38),((409,287),40)]:
        if abs(x-wx)<width and y>wy:return True
    return False
bm=bmesh.new();bm.from_mesh(m.data);vs=list(bm.verts);xy=b.xy(np.array([tuple(m.matrix_world@v.co) for v in vs]));bmesh.ops.delete(bm,geom=[v for v,p in zip(vs,xy) if cut(*p)],context='VERTS');bm.to_mesh(m.data);bm.free()
bm=bmesh.new();bm.from_mesh(m.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
remaining=set(bm.verts);discard=[]
while remaining:
    block=[remaining.pop()]
    for v in block:
        for e in v.link_edges:
            other=e.other_vert(v)
            if other in remaining:remaining.remove(other);block.append(other)
    if len(block)<85:discard.extend(block)
bmesh.ops.delete(bm,geom=discard,context='VERTS');bm.to_mesh(m.data);bm.free()
P=b.coords(m);xy=b.xy(P);D=np.column_stack([xy,(P[:,1]-b.center[1])/b.unit]);weights=[]
for p in D:
    best=None;least=1e4
    for key,path in poses.items():
        if p[1]<path[0][1]-8:continue
        for i,(a,c) in enumerate(zip(path,path[1:])):
            a=np.array(a);c=np.array(c);v=c-a;fr=float(np.clip(((p-a)*[1,1,.35])@(v*[1,1,.35])/np.dot(v*[1,1,.35],v*[1,1,.35]),0,1))
            dist=float(np.linalg.norm((p-a-fr*v)*[1,1,.30]))
            if dist<least:least=dist;best=(key,i,fr)
    if best is None:weights.append({'bed':1});continue
    key,i,t=best;progress=i+t;active=float(np.clip((p[1]-poses[key][0][1]+3)/21,0,1)*np.clip((28-least)/12,0,1));active=active*active*(3-2*active)
    elbow=float(np.clip((progress-.70)/.62,0,1));wrist=float(np.clip((progress-1.76)/.48,0,1));weights.append({'bed':1-active,'arm.'+key:active*(1-elbow),'fore.'+key:active*elbow*(1-wrist),'palm.'+key:active*elbow*wrist})
b.bind(m,weights)
skin=b.mat('Waxed grey knuckles',(.137,.094,.063),.05,.75);nail=b.mat('Horn nails',(.189,.157,.111),.14,.49);linen=b.mat('Twisted binding flax',(.167,.13,.084),0,.91)
brass=b.mat('Tarnished lamp brass',(.229,.142,.053),.74,.44);iron=b.mat('Sooted lantern cages',(.068,.051,.032),.71,.52)
amber=b.mat('Smoked amber glass',(.24,.13,.037),.32,.30);node=amber.node_tree.nodes.get('Principled BSDF');node.inputs['Emission Color'].default_value=(.19,.067,.013,1);node.inputs['Emission Strength'].default_value=.26
for k,path in poses.items():
    wrist=np.array(path[2]);tip=np.array(path[3]);near=k.startswith('near');base=5.7 if near else 4.4
    palm=wrist+(tip-wrist)*.61;palm[2]-=3;dx=(tip[0]-wrist[0])*.6;bt='palm.'+k
    b.tube('Palm heel and knuckles',[tuple(wrist-[0,4,0]),tuple(wrist),tuple(palm),tuple(palm+[dx*.2,2,-1])],[base*.9,base,base*1.55,base*1.28],skin,bt)
    for j in range(5):
        off=(j-2)*base*.65;start=palm+[off*.80,0,(j%2)*1.0];dist=base*(3.15 if j in (1,2) else 2.5 if j in (0,3) else 1.86)
        end=start+[off*.90+dx*.32,dist*.73,-dist*.81];hinge=(start+end)/2+[0,-1.2,-2.4]
        b.tube('Five splayed walking digits',[tuple(start),tuple(hinge),tuple(end),tuple(end+[off*.18,.8,-1.5])],[base*.42,base*.37,base*.25,base*.12],skin,bt)
        b.tube('Tapered nail',[tuple(end+[0,-.4,0]),tuple(end+[off*.18,.4,-2.2])],[base*.23,.20],nail,bt)
    for j in [0,1]:
        pts=[tuple(wrist+[(base+.9)*math.cos(t),-3-j*2.5,(base*.86+.6)*math.sin(t)]) for t in np.linspace(0,math.tau,28,endpoint=False)]
        b.tube('Bound cuff',pts,[.67]*len(pts),linen,'fore.'+k,True)
for i,(x,y,end) in enumerate(lamps):
    z=b.bones[f'light.{i}'][0][2];c=end-4;role=f'light.{i}';r=5.0 if i==1 else 4.6
    b.tube('Lantern chain',[(x,y,z),(x-.4,y+5,z+.6),(x,c-11,z)],[.52,.5,.52],iron,role)
    b.tube('Vented cap',[(x,c-11,z),(x,c-8,z),(x,c-6,z)],[1.1,r+1,r],brass,role)
    b.tube('Glazed light',[(x,c-6,z),(x,c+6,z)],[r*.79,r*.84],amber,role)
    for a in np.arange(6)*math.tau/6:
        dx=r*math.cos(a);dz=r*math.sin(a);b.tube('Lamp cage bar',[(x+dx,c-6,z+dz),(x+dx,c+6,z+dz)],[.48,.50],iron,role)
    b.tube('Lamp foot',[(x,c+5.8,z),(x,c+8.4,z),(x,c+9.6,z)],[r,r+1,r*.58],brass,role)
tests=[(n+k,'palm.'+k,'palm.'+('near.L' if k.endswith('R') else 'near.R'),0) for k in poses for n in ['arm.','fore.','palm.']]
tests.extend([(f'light.{i}',f'light.{i}','palm.near.L',0) for i in range(3)]);b.export(tests)

