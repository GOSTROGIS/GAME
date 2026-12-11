exec(compile((w/'march-forge.py').read_text(encoding='utf-8-sig'),'March forge','exec'))
bone('standard',(216,318,0),(216,86,0));arms=[[(125,211,-5),(101,295,-9),(84,375,-17)],[(302,213,8),(323,296,10),(346,376,0)]];legs=[[(154,341,2),(128,449,-6),(93,577,-14)],[(278,344,7),(311,470,9),(347,575,3)]]
A=[];L=[]
for i,s in enumerate((-1,1)):
 k=f'envoy.{i}';bone(k,(216+s*47,338,2),(216+s*45,196,1),'standard');bone(f'mask.{i}',(216+s*50,206,2),(216+s*49,153,2),k);A.append(makechain(f'arm.{i}',arms[i],k));L.append(makechain(f'leg.{i}',legs[i],k))
bone('banner',(217,51,0),(217,142,0),'standard');setup()
original=original_regions((38,12,389,620),[(A[i][0],ellregion(*((128,222,26,27) if i==0 else (302,227,26,26)))) for i in range(2)])
for i,s in enumerate((-1,1)):
 k=f'envoy.{i}';q=np.array((216+s*46,198,1));top=q+[s*13,-47,0];u=norm(np.cross(norm(top-q),[0,0,1]));v=np.cross(norm(top-q),u);N=40
 for j in range(N):
  a=j*math.tau/N;b=(j+1)*math.tau/N;pts=[c+rad*(u*np.cos(t)+v*.83*np.sin(t)) for c,rad in ((q,17),(q+(top-q)*.56,19),(top,23)) for t in (a,b)];section_geom(pts,[(0,1,3,2),(2,3,5,4)],f'mask.{i}',paint)
 ring('Opposing collar',top,u,v,23,19,2.3,f'mask.{i}',edge);cyl('Recessed helmet crown',top-(top-q)*.12,top-(top-q)*.15,20,19,f'mask.{i}',coal);ball(q+[0,4,0],(17,13,16),k,paint)
 cen=216+s*16;sec=(-np.pi,-.06) if i==0 else (.06,np.pi);garment([(cen,191,7,20,20),(cen,207,5,47,28),(cen,231,4,56,33),(cen,287,3,48,32),(cen,328,3,55,32),(cen+s*6,394,4,68,34),(cen+s*18,456,7,78,36),(cen+s*22,514,10,91,38)],k,sec,fold=3.4,edgewear=22)
 # The open coat is coupled to the standard through two knotted stays, one per body.
 q=np.array((cen,249,6));fib('Spine stay',[q,q+[-s*7,14,-1],(216,278,7)],[5,4,3],k,paint,9,4)
 armored(arms[i],A[i],[18,13]);grip(arms[i][-1],A[i][-1]);armored(legs[i],L[i],[23,16]);marcherBoot(legs[i][-1],L[i][-1],s,19)
 for y in (305,386):fib('Coat closure',[(cen+s*40,y,-23),(cen+s*19,y+3,-31),(cen,y+1,-25)],[2.1,2.6,1.3],k,paint,8,4);ball((cen+s*5,y+1,-28),(3,3,2),k,wax)
for a,b,r,rx in [((216,26,0),(216,604,0),3.2,3.6),((216,590,0),(216,610,0),5,2),((183,46,0),(251,55,0),2.1,2.5)]:banded('Truce pole',a,b,(r,rx),'standard',iron)
cyl('Pole finial',(216,33,0),(216,12,0),5,.2,'standard',paint)
for i in range(10):
 x=190+i*5.8;le=141+12*np.sin(i*1.25);plume([(x,53+(i*.45),1),(x+1,82,1),(x+2,110+i*.3,2),(x+5,le,7)], [6.8,7.7,7.1,1.9],'banner')
finish_meshes();tests=[(n,n,'standard') for bs in A+L for n in bs]+[(n,n,'standard') for n in ['envoy.0','envoy.1','banner','mask.0','mask.1']]
def inspect():
 p=rig.pose.bones['envoy.0'];q=rig.pose.bones['envoy.1'];p.location.x=.11;q.location.x=-.11;v=coords();dd=np.linalg.norm(v-rest,axis=1);a=float(max(dd[gs==L[0][-1]]));b=float(max(dd[gs==L[1][-1]]));pole=float(max(dd[gs=='standard']));assert min(a,b)>.10 and pole<1e-5
 return evidence(dict(savedArmor=original,opposedStanceLeft=a,opposedStanceRight=b,fixedPole=pole))

