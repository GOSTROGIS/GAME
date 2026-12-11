from hashlib import sha256
out.mkdir(exist_ok=True,parents=True)
paint.name='Hand-worked plate and bone pigment';pbr.inputs['Metallic'].default_value=.19;pbr.inputs['Roughness'].default_value=.58
iron=mat('Oxidised measuring iron',(.075,.053,.034),.65,.55);brass=mat('Battered brass edge',(.23,.144,.070),.65,.46);chalk=mat('Chalk guide',(.48,.43,.32),.13,.71);deep=mat('Recessed joint',(.028,.024,.022),.48,.61)
def link(n,a,b,r,bind,m=iron,r2=None,steps=10):
 return tube(n,[a,b],[r,r if r2 is None else r2],m,bind,steps,.92,m==paint)
def line(n,ps,r,b,m=brass):
 return tube(n,ps,[r]*len(ps),m,b,8,.96,m==paint)
def collar(n,a,b,r,bind,m=brass):
 a=np.asarray(a);b=np.asarray(b);v=b-a
 for j,t in enumerate((.075,.89)):
  link(n+str(j),a+v*t,a+v*(t+.035),r,bind,m)
def bandbeam(n,a,b,r,bind):
 link(n,a,b,r,bind,paint,steps=8);collar(n+' mortise',a,b,r*1.19,bind)
def evidence(g):
 (out/'encounter-pose-review.json').write_text(json.dumps(dict(sha256=sha256(dest.read_bytes()).hexdigest(),geometry=g,articulation=report),indent=2));return g
