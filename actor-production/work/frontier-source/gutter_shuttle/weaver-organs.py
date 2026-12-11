def arachnid_legs(legs,bones,width):
 for i,(path,chain) in enumerate(zip(legs,bones)):
  widths=np.array([.83,1,.73,.51,.035])*width
  for j,(a,b,k) in enumerate(zip(path,path[1:],chain)):
   a,b=np.array(a),np.array(b);v=b-a
   muscle([a,a+v*.23,a+v*.81,b],[(widths[j]*.8,widths[j]*.8),(widths[j],widths[j]),(widths[j+1]*1.1,widths[j+1]*1.03),(widths[j+1],widths[j+1])],k,hair=27,N=15)
   if j<3:ball(a,(widths[j]*.91,widths[j]*.8,widths[j]*.76),k)
def spiderface(c,r,key):
 x,y,z=c
 for j in range(6):
  xx=x+(j-2.5)*r*.31;yy=y+abs(j-2.5)*1.6;sz=r*(.18 if j in [2,3] else .105);ball((xx,yy,z),(sz,sz,sz*.86),key,blackIron);ball((xx-.25*sz,yy-.32*sz,z-.75*sz),(.23*sz,.19*sz,.13*sz),key,brassPatina)
 for s in (-1,1):
  a=np.array([x+s*r*.57,y+.62*r,z+4]);fib('Hooked chelicera',[a,a+[s*3,10,-6],a+[s*5,21,-9],a+[s*1,31,-13]],[r*.27,r*.23,r*.13,.16],key,paint,12,5)
def hollowrim(c,axis,r,key,mm,thickness):
 u=norm(np.cross(axis,[0,0,1]));v=norm(np.cross(axis,u));ring('Mouth rim',c,u,v,r,r,thickness,key,mm,52)
def waterglass(name,color,alpha):
 m=mat(name,color,.19,.19);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Alpha'].default_value=alpha;return m
