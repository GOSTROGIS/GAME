def quill(root,tip,width,bind,curve=0,mm=paint):
 a,b=np.array(root,float),np.array(tip,float);v=b-a;u=norm(np.cross(v,[0,0,1]));verts=[];centers=[]
 for t in np.linspace(0,1,12):
  p=a+t*v+np.sin(np.pi*t)*curve*u;r=width*(np.sin(np.pi*(t*.91+.09))**.66)*(1-.22*t) if t<1 else .18
  centers.append(p);verts.extend([p-r*u+[0,0,2.1*r/width],p+[0,0,-1.3*r/width],p+r*u+[0,0,2.1*r/width]])
 faces=[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(11) for j in range(2)];section_geom(verts,faces,bind,mm);fib('Feather rachis',centers,np.linspace(max(.52,width*.066),.11,len(centers)),bind,mm,5,1)
def birdfeet(c,bind,size=1,seal=False):
 c=np.array(c);step=np.array([size]*3)
 for dx,dy,dz in [(-24,22,-8),(-16,34,-27),(22,32,-29),(38,17,-3),(19,-5,27)]:
  tip=c+step*[dx,dy,dz];v=tip-c;ps=[c,c+v*.48+[0,3,0],c+v*.78+[0,0,-1],tip];fib('Scaly pointed toe',ps,np.array([3.9,2.8,1.7,.3])*size,bind,paint,8,4)
 if seal:
  cyl('Stamp shank',c+[0,-7,0],c+[0,6,0],6,10,bind,blackIron,20);u=[1,0,0];v=[0,1,0];ring('Ink seal face',c+[0,-2,-5],u,v,8,11,1.6,bind,seam)
def eye(c,rad,key,green=False):
 c=np.array(c);mm=mat('Pale celadon iris',(.31,.38,.19),.19,.25) if green else blackIron;ball(c,(rad,rad*.92,rad*.48),key,mm);ball(c+[0,.25,-rad*.39],(.38*rad,.46*rad,.17*rad),key,blackIron);ball(c+[-.28*rad,-.35*rad,-.49*rad],(.17*rad,.17*rad,.14*rad),key,chalk)
