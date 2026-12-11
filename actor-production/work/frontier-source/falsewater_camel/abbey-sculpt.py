# Landmark coordinates use tenths of the artwork's recorded visible bounding box.
exec(compile((w/'dunmire-geometry.py').read_text(),'organic structures','exec'))
bounds=json.loads((w/(actor+'-concept-box.json')).read_text());left,top,right,bottom=bounds['box'];sw,sh=bounds['image'];X=(right-left)*W/sw/10;Y=(bottom-top)*H/sh/10;S=min(X,Y)
def P(v):return np.array((left*W/sw+v[0]*X,top*H/sh+v[1]*Y,(v[2] if len(v)>2 else 0)*S))
def E(path):return [P(v) for v in path]
worklist=[];joints={};assays=[]
def reg(k,a,b,parent='body'):
 bone(k,P(a),P(b),parent if k!='body' else None);joints[k]=1
def organ(k,path,r,parent='body',m='paint',hair=0):
 reg(k,path[0],path[-1],parent);worklist.append(('organ',k,path,r,m,hair))
def root(path,r,hair=0):organ('body',path,r,None,'paint',hair)
def arm(k,path,r,parent='body',m='paint'):
 nn=makechain(k,E(path),parent);joints.update(dict.fromkeys(nn,1));worklist.append(('chain',nn,path,r,m));return nn
def rib(key,path,r,m='paint'):worklist.append(('strand',key,path,r,m))
def disk(key,c,r,m='paint'):worklist.append(('disk',key,c,r,m))
def vane(key,a,b,width,bow=0,m='paint',deep=.065):worklist.append(('leaf',key,a,b,width,bow,m,deep))
def hoop(key,c,u,v,rx,ry,th,m='paint'):worklist.append(('hoop',key,c,u,v,rx,ry,th,m))
def panel(key,outline,c,d,m='paint'):worklist.append(('contour',key,outline,c,d,m))
def run():
 setup();mats={'paint':paint,'iron':blackIron,'brass':brassPatina,'wood':wood,'glow':hot,'cream':ivory,'ink':blackIron,'blue':milky('Living blue glass',(.19,.35,.42),.55),'mist':milky('Condensed mist',(.34,.47,.45),.26),'paper':chalk,'copper':seam,'pearl':mat('Mother of pearl',(.48,.43,.36),.53,.34),'mirror':mat('Silver reflecting plate',(.60,.64,.65),.92,.17),'water':milky('Mineral water',(.17,.34,.36),.60)}
 mats['shadowInk']=mat('Cast blue-black shadow',(.007,.009,.014),.0,.98)
 mats['amberglass']=milky('Amber hourglass shell',(.42,.33,.18),.40)
 for item in worklist:
  tp,k,*q=item
  if tp=='organ':
   p,r,m,h=q;rr=[(z*S,z*S*.90) if np.isscalar(z) else (z[0]*S,z[1]*S) for z in r];muscle(E(p),rr,k,mats[m],h,N=30)
  elif tp=='chain':
   p,r,m=q
   if m=='paint':continuous_swimmer('Continuous articulated '+k[0],E(p),np.array(r)*S,k)
   else:
    for a,b,n,r1,r2 in zip(E(p),E(p)[1:],k,r,r[1:]):strand('Jointed structure',[a,b],[r1*S,r2*S],n,mats[m])
  elif tp=='strand':
   p,r,m=q;strand('Hand-modeled detail',E(p),np.array(r)*S,k,mats[m])
  elif tp=='disk':
   c,r,m=q;ball(P(c),np.array(r)*S,k,mats[m])
  elif tp=='leaf':
   a,b,wi,bo,m,deep=q;leaf('Curved skin or vane',P(a),P(b),wi*S,k,bo*S,mats[m],deep*S)
  elif tp=='hoop':
   c,u,v,rx,ry,th,m=q;ring('Open rail',P(c),u,v,rx*S,ry*S,th*S,k,mats[m],45)
  elif tp=='surface':
   poly,m=q;section_geom(E(poly),[tuple(range(len(poly)))],k,mats[m])
  elif tp=='contour':
   poly,c,d,m=q;contour('Shaped body plate',E(poly),P(c),d*S,k,mats[m])
 finish_meshes();return [(k,k,'body') for k in joints if k!='body']
def assay(label,keys,stationary='body'):assays.append((label,keys,stationary))
def inspect():return proof(assays)
def legset(paths,rs,parent='body',k='leg'):
 out=[arm(f'{k}.{i}',p,rs,parent) for i,p in enumerate(paths)];assay('Independent '+k+' movement',[n[min(1,len(n)-1)] for n in out]);return out
def ankle(k,p,spread=.5):
 for i in range(3):
  a=at(p);e=a+[(i-1)*spread,.24+.12*(1-abs(i-1)),-.19];rib(k,[a,(a+e)*.5+[0,-.07,0],e],[.12,.08,.012])
def gleam(k,p,r=.12):disk(k,p,(r,r*.94,r*.52),'ink');disk(k,at(p)+[-r*.21,-r*.29,-r*.47],(r*.21,r*.18,r*.14),'pearl')
def antenna(k,path,rad=.08):rib(k,path,np.linspace(rad,.008,len(path)))
def plate(k,coords,c,depth,mat='paint'):panel(k,coords,c,depth,mat)



