soot=mat('Iron-bound smoked oak',(.046,.033,.022),.32,.67);iron=mat('Dark ferrous hardware',(.052,.043,.035),.68,.5);canvas=mat('Weather-darkened linen',(.11,.091,.07),.08,.79);paper=mat('Pale manifest vellum',(.57,.44,.29),.08,.77);ink=mat('Seal red',(.31,.045,.021),.18,.64)
def wheel(name,c,r,axis,bind,spokes=11):
 axis=np.array(axis,dtype=float);axis/=np.linalg.norm(axis);u=np.array([axis[2],0,-axis[0]]);u=u/np.linalg.norm(u);v=np.cross(axis,u);cc=np.array(c)
 for rad,th,m in [(r,2,iron),(r*.91,2.4,paint)]:
  ps=[cc+rad*(u*np.cos(t)+v*np.sin(t)) for t in np.linspace(0,math.tau,41)];line(name+' felloe',ps,th,bind,m)
 for j in range(spokes):
  ang=j*math.tau/spokes;link(name+' spoke',cc,cc+.90*r*(u*np.cos(ang)+v*np.sin(ang)),1.35,bind,soot)
 link(name+' hub',cc-4*axis,cc+4*axis,3.4,bind,brass)
def timber(n,a,b,th,bind):link(n,a,b,th,bind,soot,steps=6);collar(n+' iron fastening',a,b,th*1.13,bind,iron)
