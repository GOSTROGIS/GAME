bone('neck',(252,241,-2),(174,203,-3),'chest');bone('skull',(174,204,-3),(129,255,-10),'neck')
bone('vault.near',(150,195,-7),(283,69,-13),'skull');bone('vault.far',(151,192,13),(268,75,18),'skull')
panes=[(239,157,10.5,25.5,'honey'),(274,155,13,25.7,'dark'),(308,157,14.5,27,'empty'),(345,156,11.6,24.8,'pearl'),(381,157,12.0,25.6,'rose'),(416,156,11.7,24.5,'violet')]
for i,(x,y,rx,ry,typ) in enumerate(panes):bone('pane.'+str(i),(x,y-29,0),(x,y+17,0),'vault.near')
setup();getform('forebody',['skull','neck','chest'],scale=.37);getform('croup',['croup'],scale=.37);getform('vault_tines',['vault.near','vault.far','skull'],scale=.28)
# The high rim is supported by two separate branching arches that stand apart in depth.
for j,(z,k) in enumerate([(-15,'vault.near'),(17,'vault.far')]):
 p=[(132,237,z),(142,180,z+4),(169,129,z+7),(218,84,z+3),(271,51,z-1),(308,48,z),(357,66,z+3),(405,79,z),(452,102,z-1),(488,149,z+3),(487,199,z)]
 reg('Branch forming high vault',p,[3,4.3,6.2,5,4.6,3.8,3.5,3.6,3.2,3.2,2.3],k)
 for l in range(5):
  x=212+53*l;y=[88,61,56,71,86][l];pp=[(x-16,y+15,z),(x,y,z),(x+12,y-12,z+8),(x+16,y-19,z+11)]
  reg('Splintered vault spur',pp,[2.8,2.5,1.7,.22],k,bark)
for j,(x,y,rx,ry,typ) in enumerate(panes):
 key='pane.'+str(j);base=-4+1.8*np.cos(j);anchor=65+8*max(j-2,0);line=[(x,anchor,-12),(x-1,y-ry-7,-8),(x,y-ry,base)];reg('Nave organ ligament',line,[.8,.8,1.1],key,bark)
 ovalring('Window organ frame',(x,y,base),rx+1,ry+1,.9,1.15,key,bark)
 if typ!='empty':
  colors={'honey':(.28,.147,.035),'dark':(.021,.019,.029),'pearl':(.36,.337,.298),'rose':(.26,.091,.145),'violet':(.105,.078,.176)}
  glass=mat('Leadlight '+typ,colors[typ],.38,.29);glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.27
  sphere('Living glass pane',(x,y,base),(rx,ry,2.5),key,glass)
  for sign in [-1,1]:
   for offset in [-10,0,10]:
    pts=[]
    for v in np.linspace(-.87,.87,37):
     u=sign*.38*v+offset/rx*.55
     if u*u+v*v<.89:pts.append((x+u*rx,y+v*ry,base-2.5*np.sqrt(max(0,1-v*v-u*u))-.19))
    if len(pts)>2:tube('Fine leaded crossing',pts,[.32]*len(pts),cut,key,6)
  if typ=='dark':
   reg('Crack through darkest pane',[(x-5,y-17,base-2),(x-2,y-9,base-2.5),(x-4,y-4,base-2.8),(x+3,y+3,base-2.8),(x+1,y+11,base-2.5),(x+7,y+16,base-2)],[.53,.63,.54,.60,.46,.3],key,silver)
 tests.append((key,key,'hoof.2'))
# Skeletal rib vault continuation across both torso walls.
for sign in [-1,1]:
 d=sign*18
 reg('Tapering lumbar beam',[(235,227,d),(278,223,d),(326,218,d),(377,220,d),(436,216,d),(465,226,d)],[3,4.5,3.5,3.1,4.5,3.2],'trunk')
 for j in range(7):
  x=269+j*22;y=220+3*np.sin(j)
  p=[(x,y,d),(x+8,y+4,d+sign*3),(x+14,y+12,d+sign*5),(x+22,y+11,d+sign*4),(x+29,y+3,d)]
  reg('Arched ironwood rib',p,[1.9,2.4,2.7,2.1,1.3],'trunk',bark)
tests+= [('skull','skull','hoof.2'),('vault.near','pane.1','hoof.3')]
def inspect():
 empty=[first(x,y) for x,y in [(308,147),(308,155),(309,166),(302,156),(315,155)]];lit=[first(x,y) for x,y,*_ in panes if x!=308];assert empty.count(None)==5 and all(v is not None for v in lit)
 return {'openSafePaneSamples':5,'remainingColoredPanes':len(lit),'darkCrackedPane':'pane.1','fourCleftHooves':4}
