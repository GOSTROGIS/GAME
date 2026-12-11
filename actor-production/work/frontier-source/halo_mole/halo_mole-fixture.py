c=point(.695,.091,.353);pivot(c)
def haloPoint(a):
 return c+np.array([np.cos(a)*.183*span[0],np.sin(a)*.119*span[1],np.cos(a)*.049*span[2]+np.sin(a)*.056*span[2]])
angles=np.linspace(.55,2*math.pi+.20,143);ps=[haloPoint(a) for a in angles];vv=[];ff=[]
for i,(a,p) in enumerate(zip(angles,ps)):
 tang=norm(haloPoint(a+.005)-haloPoint(a-.005));side=norm(np.cross(tang,[0,0,1]));up=norm(np.cross(side,tang));r=.0105*unit*(1+.082*np.sin(a*11))
 for h,z in [(1,.36),(.81,1),(-.81,1),(-1,.36),(-1,-.36),(-.81,-1),(.81,-1),(1,-.36)]:vv.append(p+side*r*h+up*r*z*.58)
for i in range(len(ps)-1):
 for j in range(8):ff.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
ff.extend([tuple(reversed(range(8))),tuple(range(len(vv)-8,len(vv)))]);rim=piece('Broken gold halo with open center',vv,ff,gold,[[(k,1)]]*len(vv));rim.data.materials.append(bright);rim.data.materials.append(shadow)
for f in rim.data.polygons:f.material_index=1 if f.index%8 in (0,2) else (2 if f.index%8 in (4,5) else 0);f.use_smooth=True
for i,(a,x,y,z) in enumerate([(2.94,.611,.287,.344),(4.97,.733,.283,.241),(1.33,.697,.359,.354)]):
 root=point(x,y,z);end=haloPoint(a);v=end-root;ps=[root,root+.27*v+[.005*unit,0,0],root+.67*v+[.003*unit,.003*unit,0],end];tube('Whisker strut '+str(i+1),ps,[.0034,.0027,.00255,.0030],gold,k,parentBone,10)

