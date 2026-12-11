bone('mouth.rim',(223,375,2),(222,189,2));bone('crown',(222,170,4),(222,36,1),'mouth.rim')
for side,j in [('L',-1),('R',1)]:
 bone('sheath.'+side,(223+j*65,248,0),(223+j*18,317,-10),'mouth.rim')
 bone('hem.'+side,(222+j*96,387,5),(222+j*107,501,13),'mouth.rim');bone('tip.'+side,(222+j*107,501,13),(222+j*96,601,18),'hem.'+side)
bone('keel',(223,405,8),(221,606,15),'mouth.rim')
hands=[('L.high',[(176,144,3),(195,146,-10),(214,149,-15),(237,148,-13)]),('R.high',[(283,169,5),(265,160,-8),(244,159,-14),(216,163,-16)]),('L.mid',[(143,230,4),(171,222,-7),(195,220,-18),(230,219,-16)]),('R.mid',[(306,237,7),(281,245,-4),(259,248,-15),(224,251,-18)]),('R.low',[(312,295,6),(288,295,-5),(266,289,-17),(226,284,-18)]),('L.low',[(140,287,8),(160,309,-6),(190,323,-18),(235,331,-18)]),('R.base',[(290,345,7),(273,355,-6),(250,366,-16),(219,364,-17)])]
for n,p in hands:
 bone(n+'.palm',p[0],p[2],'sheath.'+n[0]);bone(n+'.clasp',p[2],p[3],n+'.palm')
setup();import_form('hood',['mouth.rim','crown','hem.L','hem.R','tip.L','tip.R','keel'])
# A pair of sheaths encloses one continuous narrow seam. Only the ridge of the contained teeth disturbs the fabric.
fabric=mat('Heavy mourning silk',(.024,.022,.027),.14,.73)
cloth=mat('Layered mourning folds',(1,1,1),.0,.87);nt=cloth.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=native;nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
for side,j in [('L',-1),('R',1)]:
 vs=[];fs=[];ws=[];texcoords=[];M,N=62,23
 for i in range(M):
  t=i/(M-1);y=72+344*t;rad=94*math.sin(math.pi*t)**.71
  for k in range(N):
   f=k/(N-1);gap=.9+2.1*math.sin(math.pi*t)**2
   x=222+j*(gap+(rad-gap)*f)+2.7*np.sin(7*t)*math.sin(math.pi*t)
   d=9-16*np.sin(math.pi*f)**.62+14*(1-f)**7+8*f*f+5*np.cos(math.pi*2*t)
   d+=1.7*np.cos(41*t+4*f)*(math.sin(math.pi*f)**.7)+1.9*math.sin(f*8*math.pi+t*4)*np.sin(math.pi*t)
   vs.append(pt(x,y,d));ws.append([('sheath.'+side,1)])
   # Sample the native mourning strips from the uninterrupted part of each outer fold.
   sx=(167+f*26+3*np.sin(9*t)) if j<0 else (257+f*22+2*np.sin(8*t))
   sy=181+12*(.5-.5*np.cos(t*math.pi*5))+.8*f;texcoords.append((sx/440,1-sy/660))
 for i in range(M-1):
  for k in range(N-1):
   a=i*N+k;fs.append((a,a+1,a+N+1,a+N))
 o=obj('Sheath of the single mouth '+side,vs,fs,cloth);lay=o.data.uv_layers.new(name='Paint')
 for l in o.data.loops:lay.data[l.index].uv=texcoords[l.vertex_index]
 skin(o,ws)
 # Three dimensional seam edge turns away from the viewer into the shrouded mouth.
 path=[]
 for t in np.linspace(.01,.99,65):
  y=72+344*t;x=222+j*(.9+2.1*np.sin(math.pi*t)**2)+2.7*np.sin(7*t)*np.sin(math.pi*t);path.append((x,y,19+7*np.cos(math.tau*t)))
 tube('Black interior seam lip',path,[.65]*len(path),crevice,'sheath.'+side,8)
vs=[pt(214,71,40),pt(234,71,40),pt(234,417,40),pt(214,417,40)];o=obj('Unlit inner seam',vs,[(0,1,2,3)],crevice);skin(o,[[('mouth.rim',1)]]*4)
for name,p in hands:
 sign=1 if name.startswith('L') else -1;pp=spline(p[:3]);ts=np.linspace(0,1,len(pp));r=4.8+3*np.sin(np.pi*ts)
 tube('Palm crossing mourning silk',pp,r,paint,name+'.palm',14,.77,True)
 root=np.array(p[0]);jointbase=np.array(p[1]);ext=root+np.array([-sign*16 if 'high' not in name else -sign*9,-5,3]);rod('Folded wrist root', [ext,root,jointbase], [5.6,5.9,4.8],paint,name+'.palm',12,.85,True)
 a=np.array(p[2]);b=np.array(p[3])
 for k in range(4):
  off=(k-1.5)*6.7;f0=a+[-sign*(8+k),off*1.52,-.5];f1=a+[sign*1.5,off*.99,-1];f2=a*.48+b*.52+[0,off,.4];f2[1]-=3*np.sin(k+1);f3=b+[-sign*abs(k-1.5)*2,off*.72,0];f4=f3+[sign*(2.7+k*.4),-2,2];
  rod('Closed clasp digit '+name,[f0,f1,f2,f3,f4],[4.5,4.7,3.8,2.65,.38],paint,name+'.clasp',12,.80,True)
  joint('Nacre finger knuckle',f2,2.65,name+'.clasp')
 tests.append((name+'.clasp',name+'.clasp','crown'))
for s in ['L','R']:
 tests.extend([('sheath.'+s,s+'.mid.clasp','crown'),('hem.'+s,'tip.'+s,'crown')])
tests.extend([('crown','crown','keel'),('keel','keel','crown')])


# A continuous mantle encloses the rear of the cavity; the narrow seam backing lives inside this volume.
vv=[];ff=[];ww=[];uvs=[];M,N=53,31
for i in range(M):
 t=(i+.025)/(M-1+.05);y=69+350*t;radius=99*np.sin(np.pi*t)**.73
 for k in range(N):
  s=2*k/(N-1)-1;x=222+radius*s;cross=max(0,1-s*s);d=15+36*cross**.6+2.8*np.sin(28*t+s*3)*cross+2*np.cos(22*s+t)*cross
  vv.append(pt(x,y,d));ww.append([('mouth.rim',1)]);uvs.append(((162+12*abs(s)+5*np.sin(6*t))/440,1-(189+13*(.5-.5*np.cos(6*t)))/660))
for i in range(M-1):
 for k in range(N-1):
  a=i*N+k;ff.append((a,a+N,a+N+1,a+1))
o=obj('Continuous dark dorsal mantle',vv,ff,cloth);lay=o.data.uv_layers.new(name='Paint')
for loop in o.data.loops:lay.data[loop.index].uv=uvs[loop.vertex_index]
skin(o,ww)
