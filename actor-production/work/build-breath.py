from pathlib import Path
import sys
w=Path(__file__).resolve().parent;actor=sys.argv[sys.argv.index('--')+1]
s=(w/'build-glasswood.py').read_text(encoding='utf-8-sig').split("exec(compile((w/('razorwing-model.py'")[0].replace('W,H=(399,600) if moth else (660,440)',"W,H=(433,650) if actor=='ninth_breath_collector' else (600,400)")
exec(compile(s,'sluice kit','exec'))
paint.name='Source blackwater reflection';pbr=paint.node_tree.nodes.get('Principled BSDF');pbr.inputs['Roughness'].default_value=.32;pbr.inputs['Metallic'].default_value=.53
black=mat('Liquid black glass',(.018,.024,.028),.60,.24);silver=mat('Broken surface glint',(.135,.164,.17),.64,.31);steel=mat('Weathered drain iron',(.094,.101,.091),.68,.41);stone=mat('Water-dark limestone',(.093,.088,.066),.18,.72);pale=mat('Pale current',(.134,.25,.285),.56,.29)
def reg(n,p,r,b,m=paint):return rod(n,p,r,m,b,12,.92,m==paint)
def polybody(n,vs,fs,bind,m=paint):
 o=obj(n,[pt(*p) for p in vs],fs,m);skin(o,[[(bind,1)]]*len(vs) if isinstance(bind,str) else bind);uv(o);return o
def sphere(n,c,rr,bind,m=paint,uvcentre=None):
 vs=[];fs=[];N=36;L=20;c=np.array(c);r=np.array(rr)
 for j in range(L+1):
  a=.008+(np.pi-.016)*j/L
  for k in range(N):
   h=math.tau*k/N;vs.append(c+r*np.array([np.sin(a)*np.cos(h),-np.cos(a),np.sin(a)*np.sin(h)]))
 for j in range(L):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(L*N,(L+1)*N))]);o=polybody(n,vs,fs,bind,m)
 if uvcentre:
  cx,cy,rx,ry=uvcentre;layer=o.data.uv_layers.active
  for lp in o.data.loops:
   i=lp.vertex_index;dx,dy,_=(vs[i]-c)/r;layer.data[lp.index].uv=((cx+rx*dx)/W,1-(cy+ry*dy)/H)
 return o
def ovalring(n,c,rx,ry,ztilt,r,b,m):
 x,y,d=c;t=np.linspace(0,math.tau,90);p=[(x+rx*np.cos(a),y+ry*np.sin(a),d+ztilt*np.cos(a)) for a in t];tube(n,p,[r]*len(p),m,b,10)
def makechain(n,p,parent):
 ns=[]
 for j,(a,b) in enumerate(zip(p,p[1:])):
  key=n+'.'+str(j);bone(key,a,b,ns[-1] if ns else parent);ns.append(key)
 return ns
exec(compile((w/'measures-kit.py').read_text(encoding='utf-8-sig'),'hardware','exec'))
exec(compile((w/(actor+'-anatomy.py')).read_text(encoding='utf-8-sig'),'Black Sluice fitting','exec'))
s=(w/'build-charnel.py').read_text(encoding='utf-8-sig');exec(s[s.index('meshes=[o for o'):s.index("if actor.startswith('mother'):")])
proof=inspect();(out/'anatomy-pose-review.json').write_text(json.dumps({'controls':report,'geometry':proof},indent=2));print(len(report),'independent poses;',proof)


