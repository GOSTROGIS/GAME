exec(compile((w/'dunmire-geometry.py').read_text(),'Dunmire workshop','exec'))
p=[(395,49,-7),(363,58,-4),(324,81,3),(279,113,14),(240,121,17),(196,101,19),(154,80,16),(106,82,9),(71,113,-3),(58,149,-10),(75,171,-18),(119,178,-22),(166,180,-21),(212,175,-12),(255,179,-2),(286,198,8),(286,222,14),(253,237,17),(206,248,19),(160,262,22),(120,280,30),(86,302,39)]
r=[8,16,22,16,13,14,15,17,17,14,12,11,10,9,8,8,7,6,5,4,2,.24]
bone('body',p[1],p[3]);B=makechain('swim',p[3:],'body');bone('throat',p[2],p[0],'body');bubbles=[(460,30,-8,9),(439,42,-6,7),(422,51,-4,4),(403,59,-3,2.5),(351,174,5,7),(335,145,10,7),(218,31,8,7),(133,230,-5,6)]
for i,(x,y,z,s) in enumerate(bubbles):bone(f'bubble.{i}',(x,y,z),(x,y-s*2,z),'body')
setup();bind=['throat','throat','body']+B
continuous_swimmer('Ink-blue ribbon eel',p,r,bind,11)
for j in range(8):
 q=at((372+j*2.4,49-2*np.sin(j),-6));strand('Fine sensory crest',[q,q+[-8,-9,0],q+[-22,-19+j%3*3,1],q+[-38-j*2,-22+j*1.5,4]],[.65,.6,.35,.08],'throat')
for i,(x,y,z,s) in enumerate(bubbles):
 mm=milky('Silver vowel bubble '+str(i),(.35,.45,.5),.32);ball((x,y,z),(s,s,s),f'bubble.{i}',mm);ring('Silver bubble rim',(x,y,z),[1,0,0],[0,1,0],s,s,.4 if s>4 else .22,f'bubble.{i}',edge,26)
for j in range(3):
 for h in range(14):
  t=h/13;ang=t*math.tau+j*.85;c=(234+136*np.cos(ang),75+j*76+22*np.sin(ang),18*np.sin(ang));sz=.75+1.45*(.5+.5*np.cos(ang*3));ball(c,[sz]*3,f'bubble.{4+j}',edge)
ball((380,46,-20),(2.7,2.5,1.8),'throat',blackIron)
tests=suite(B+['throat']+[f'bubble.{i}' for i in range(len(bubbles))])
def inspect():return proof([('bubbleChainInSequence',[f'bubble.{i}' for i in range(8)],'throat'),('serpentineWave',B[::2],'throat'),('throatInflates',['throat'],'body')])

