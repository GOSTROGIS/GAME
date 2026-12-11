"""Drowned Parish grave cutaway and inhabited-volume chapel fittings.
Execute after drowned-parish-props.py and before combining or exporting fittings.
"""
if special in ('grave','chapel'):
    import math
    import numpy as np
    import bpy
    from mathutils import Vector
    def discard_fittings(prefixes):
        for part in list(bpy.context.scene.objects):
            if part.type=='MESH' and part.name.startswith(prefixes):
                bpy.data.objects.remove(part,do_unlink=True)

    def panel(name,points,faces,material,control):
        ob=b.mesh(name,[b.at(*p) for p in points],faces,material,control)
        if material==paint:UV(ob)
        return ob

    def cubic(a,c,d,e,t):
        return (1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t**2*d+t**3*e

    if special=='grave':
        discard_fittings(('Unfilled grave border','Frayed edge reed','Sexton wrist tether'))
        # uv parameters span the rectangular lip. Depth is perpendicular to the mouth.
        corners=np.array([(135.2,196,-3),(176.6,194.3,5),(193,269.4,-2),(148.1,272.2,-10)])
        earth=b.mat('Saturated peat in grave',(.064,.047,.032),.09,.91)
        raw=b.mat('Pale fractured roots',(.100,.075,.044),.17,.74)
        def grave_point(u,v,depth=0):
            P,Q,R,S=corners
            return P*(1-u)*(1-v)+Q*u*(1-v)+R*u*v+S*(1-u)*v+np.array([1.5*depth/16,-3.4*depth/16,depth])
        def face_noise(u,v):
            return .36*math.sin(u*29+v*11)+.27*math.sin(v*39+u*7)+.22*math.sin(v*50-u*44)
        def woven(n,path,rad,m):
            tube(n,path,rad,m,'grave',7)
        # One excavated dark compartment with tapering walls, corner roots, earth at depth.
        rows=[(0,0),(.025,2),(.064,9),(.094,15),(.113,19)]
        for side in range(4):
            def edge_uv(t,s,side=side):return [(t,s),(1-s,t),(1-t,1-s),(s,1-t)][side]
            pts=[];faces=[]
            for level,(inset,depth) in enumerate(rows):
                for k in range(25):
                    t=inset+(1-2*inset)*k/24;u,v=edge_uv(t,inset);pts.append(grave_point(u,v,depth+face_noise(u,v)*(.2+level*.35)))
                if level:
                    for k in range(24):
                        i=(level-1)*25+k;faces.append((i,i+1,i+26,i+25))
            panel('Excavated root wall',pts,faces,earth,'grave')
            for j in range(5):
                path=[]
                for k in range(49):
                    t=k/48;uv=np.array(edge_uv(t,0));uv+=np.array([(j-2)*.011+math.sin(t*31+j)*.013,(j-2)*.009+math.sin(t*37+j*.6)*.009]);path.append(grave_point(*uv,math.cos(t*34+j)*.60+.28*j))
                woven('Braided grave lip',path,[.56+.22*np.sin(k*.22+j)**2 for k in range(49)],raw if j==1 else moss)
            for k in range(9):
                t=(k+.6)/10;u,v=edge_uv(t,0);start=grave_point(u,v,-.3)
                if side in [0,2]:
                    sign=-1 if side==0 else 1;end=start+np.array([3*np.sin(k*2.5),sign*(3+4.5*np.sin(k*4.7)**2),1.6*np.cos(k)])
                else:
                    sign=1 if side==1 else -1;end=start+np.array([sign*(3+4.5*np.sin(k*4.7)**2),4*np.sin(k*2.5),np.sin(k)*2])
                mid=start*.47+end*.53+[1,0,-1];woven('Bifurcated frayed root',[start,mid,end],[.77,.48,.07],raw if k%3==0 else moss)
                woven('Root hair',[mid,mid*.45+end*.55+[.6,-.4,1],end+[1.3,1.4,.9]],[.35,.20,.04],moss)
        pts=[];fs=[]
        for j,v in enumerate(np.linspace(.109,.891,27)):
            for i,u in enumerate(np.linspace(.109,.891,18)):
                depth=19+face_noise(u,v)+2*np.cos(u*math.pi-.7)*np.sin(v*math.pi)
                pts.append(grave_point(u,v,depth))
                if i and j:
                    a=j*18+i;fs.append((a-19,a-18,a,a-1))
        panel('Silt at foot of grave',pts,fs,paint,'grave')
        for k in range(4):
            start=np.array([88+k*1.6,145+k*.5,-10.0]);end=grave_point(.03+.12*k,.013,0);p=cubic(start,start+[15,21,5],end+[-14,-9,6],end,np.linspace(0,1,23)[:,None]);woven('Towed burial cords',p,[.6-.17*np.sin(i*.17) for i in range(23)],moss)
    else:
        discard_fittings(('Vault rib','Weathered chapel roof plane','Splayed stone buttress','Articulated spinal column'))
        # The spine forks around the shelter, leaving the central aisle open from entrance to exit.
        for sign in [-1,1]:
            path=[(cx,top-15,9),(cx+sign*12,top-4,12),(cx+sign*23,top+17,15),(cx+sign*22,bot-18,17),(cx+sign*12,bot-8,13),(cx,bot+4,8)]
            tube('Forked structural spine',path,[1.8,2.2,2.55,2.4,1.9,1.5],shadow,'ribcage',10)
        stone=b.mat('Rain-dark stone voussoirs',(.105,.100,.078),.32,.63)
        jointstone=b.mat('Cold moss in stone joints',(.053,.057,.044),.21,.79)
        rain=b.mat('Rain suspended inside the nave',(.092,.124,.135),.43,.43)
        # Two independent roof slopes wrapped over the front jambs. Both follow the roof control.
        for side in [-1,1]:
            path=np.array([(100.5,40,-7),(110,49,-7),(120.5,66,-7),(126.7,86,-7),(128,113,-7),(127.2,127,-7)]) if side==1 else np.array([(99,39,-7),(90,48,-7),(78.5,60,-7),(68,78,-7),(64,99,-7),(63.5,131,-7)])
            eaves=np.array([(106,45,15),(120,53,17),(133,62,18),(135,79,16),(133,108,14),(132,127,11)]) if side==1 else np.array([(92,39,15),(76,46,19),(50.5,49,20),(47,71,19),(43,99,18),(48,129,11)])
            def surf(t,u,path=path,eaves=eaves):
                k=min(4,int(t*5));f=t*5-k;inner=path[k]*(1-f)+path[k+1]*f;outer=eaves[k]*(1-f)+eaves[k+1]*f;return inner*(1-u)+outer*u+[0,-1.9*math.sin(u*math.pi),0]
            for row in range(18):
                t=row/18;end=(row+1)/18
                bounds=[0,.17,.49,.80,1] if row%2 else [0,.33,.66,1]
                for left,right in zip(bounds,bounds[1:]):
                    u0=left+.008;u1=right-.008;points=[surf(t+.002,u0),surf(t+.002,u1),surf(end-.001,u1),surf(end-.001,u0)]
                    bottom=[p+np.array([0,.56,.27]) for p in points]
                    panel('Individually laid chapel slate',points+bottom,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],paint,'roof')
            for u in [.022,.086,.98]:
                path2=[surf(t,u)+[0,-.2,-.6] for t in np.linspace(0,1,68)]
                tube('Continuous pointed archivolt',path2,[.80 if u<.1 else .68]*68,stone,'roof',8)
            # Pew ends curl into the empty congregation space from both jambs.
            for k in range(6):
                y=63+11*k
                u=np.interp(y,path[:,1],path[:,0]);x=u-side*(7+k*.3)
                curve=[(u,y,0),(u-side*2,y+1,-5),(x,y+2.3,-6),(x-side*1.6,y+.8,-4)]
                tube('Carved inward choir stall',curve,[1.65,1.58,.85,.34],stone,'roof',8)
        for i,path in enumerate(f['legs']):
            key=f'leg.{i}.2';a=np.array(path[-2],float);end=np.array(path[-1],float);delta=end-a
            S=8;levels=[(0,4.1),(.13,4.15),(.22,4.7),(.67,7.2),(.77,9.6),(.88,12.0),(.97,12.5),(1,12.0)]
            def foot(t,r,theta):
                c=a+delta*t;return c+np.array([r*math.cos(theta),r*.22*math.cos(theta)-r*.12*math.sin(theta),r*.8*math.sin(theta)])
            for tier in range(len(levels)-1):
                ta,ra=levels[tier];tb,rb=levels[tier+1]
                for j in range(S):
                    aa=(j+.5)*math.tau/S;bb=aa+math.tau/S
                    q=[foot(ta,ra,aa),foot(ta,ra,bb),foot(tb,rb,bb),foot(tb,rb,aa)]
                    panel('Faceted stone buttress course',q,[(0,1,2,3)],paint,key)
                if tier in [2,4,5,6]:
                    edge=[foot(ta,ra+.12,(j+.5)*math.tau/S) for j in range(S)]
                    loop('Stone water table',edge,.57,stone,key)
            ring=[foot(1,levels[-1][1],(j+.5)*math.tau/S) for j in range(S)]
            panel('Closed sole of planted buttress',ring,[tuple(range(S))],jointstone,key)
            for j in [0,2,4,6]:
                ang=(j+.5)*math.tau/S
                tube('Buttress angle rib',[foot(t,r,ang) for t,r in levels],[.8,.9,.91,1.22,1.2,1.35,1.30,.72],stone,key,8)
        for i in range(22):
            x=85+((i*13)%31);y=70+((i*17)%48);d=2+((i*7)%11)
            tube('Rain falling under the roof',[(x,y,d),(x-.04,y+.8,d),(x-.17,y+2.4+(i%4)*.45,d)],[.055,.16,.045],rain,'roof',5)
        # The reference has a rectangular dark optical shadow, subtly lifted from the floor.
        tile=[(66,246,8),(94,234,20),(126,242,11),(93,252,-2)]
        panel('Dark projected processional bay',tile,[(0,1,2,3)],b.mat('Bay shadow',(.010,.023,.030),.26,.68),'floor')
    base_verify=verify_prop
    def verify_prop():
        report=base_verify()
        def ray(x,y):
            origin=b.at(x,y,-220);hit,p,*_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,Vector((0,1,0)))
            return float((p.y-b.center[1])/b.unit) if hit else None
        if special=='grave':
            recess=[]
            for u,v in [(.30,.45),(.5,.62),(.69,.72),(.52,.35)]:
                p=grave_point(u,v);sample=ray(p[0],p[1]);assert sample is not None
                recess.append(sample-p[2])
            assert min(recess)>14,(slug,recess)
            report.update(interiorGraveDepths=recess,closedExcavatedFloor=True)
        else:
            # Through-rays at the nave's center must clear both roof pitches, coat, rear ribs and spine.
            holes=[(x,y) for x in range(88,118,2) for y in range(70,122,3) if ray(x,y) is None]
            widths=[sum(1 for x,yy in holes if yy==y)*2 for y in range(70,122,3)]
            assert len(holes)>75 and sum(n>=10 for n in widths)>=7,(slug,len(holes),widths)
            center_clear=sum(ray(cx,y) is None for y in range(76,118,2));assert center_clear>=12,(slug,center_clear)
            report.update(openCenterlineSamples=center_clear,shelterThroughRays=len(holes),sampledShelterCrossSections=widths,coursesPerRoofSlope=18,stoneButtresses=2)
        return report

