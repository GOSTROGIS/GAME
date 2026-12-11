exec(compile((w/'dunmire-geometry.py').read_text(),'Cinderward workshop','exec'))
bone('body',(119,134,0),(296,113,0));bone('head',(296,109,0),(438,114,-3),'body');tail=[(106,138,1),(56,145,9),(27,134,18),(23,113,26),(37,94,31),(65,80,38),(96,79,44)];T=makechain('tail',tail,'body')
legs=[[(102,145,-16),(88,173,-26),(67,193,-42),(53,226,-53)],[(128,147,22),(137,172,35),(145,194,48),(151,208,54)],[(292,153,-18),(240,183,-36),(232,206,-45),(260,256,-63)],[(352,145,25),(369,174,38),(383,207,50),(410,233,62)]];L=chainlimbs(legs)
for i in range(3):bone(f'seam.{i}',(163+i*34,99,0),(150+i*34,174,-31),'body')
setup();vol('Salamander trunk',[(73,144,7),(113,135,4),(164,129,3),(213,121,2),(260,121,1),(302,126,1),(328,129,0)],[(13,15),(35,32),(48,43),(58,54),(51,53),(34,39),(24,27)],'body');vol('Blunt broad skull',[(290,124,0),(322,120,-1),(361,111,-3),(402,110,-2),(441,118,-1)],[(26,29),(36,36),(33,34),(27,26),(10,16)],'head');continuous_swimmer('Curling brick tail',tail,[25,21,16,11,7,4,.3],T);legsegments(legs,L,[22,18,14,8])
for i,p in enumerate(legs):
 for j in range(5):
  q=at(p[-1]);e=q+[(j-2)*11,6+10*np.sin(np.pi*j/4),-12+3*j];strand('Splayed brick toe',[q,(q+e)*.5+[0,-2,0],e],[6,4.6,.3],L[i][-1])
mortar=mat('Lime mortar flesh',(.47,.34,.22),.05,.78)
for i in range(3):
 x=164+35*i;k=f'seam.{i}'
 for side in [-1,1]:vol('Arched breathing seam',[(x+12,81,0),(x,94,side*30),(x-10,121,side*47),(x-12,153,side*43),(x-1,176,side*19)],[(4,5),(7,6),(8,8),(6,7),(3,4)],k,mortar)
for i in range(9):
 x=93+25*i;y=120-30*np.sin(i*np.pi/8)
 for side in [-1,0,1]:
  c=at((x,y+abs(side)*6-20,side*22));vs=[c+[dx,dy,dz] for dx,dy,dz in [(-10,-4,-10),(10,-6,-9),(14,-5,10),(-12,-3,11),(-11,4,-10),(12,4,-10),(14,4,10),(-11,6,10)]];section_geom(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'body',paint)
for x,y,z in [(375,108,-33),(385,104,28)]:ball((x,y,z),(7,5.5,3),'head',amber);ball((x,y,z-1.9),(1.7,4,1.6),'head',blackIron)
strand('Grouted jaw slit',[(334,136,-23),(377,130,-31),(410,126,-22),(444,120,-9)],[1.3,1.8,1.4,.4],'head',wood)
tests=suite(['head']+T+sum(L,[])+[f'seam.{i}' for i in range(3)])
def inspect():return proof([('threeBreathingMortarSeams',[f'seam.{i}' for i in range(3)],'head'),('centralSeamCollapse',['seam.1'],'seam.0'),('fourCrawlerLegs',[q[1] for q in L],'body')])
