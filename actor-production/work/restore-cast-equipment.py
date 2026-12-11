"""Rebuild Iva's woven staff finial, Pritch's instrument carrier, and Mera's open piston frame."""
import math,numpy as np
def restore(slug,trim,tube,handtool,at,depth,u,wood,iron,brass,leather,m,view):
    if slug=='iva_pell':
        trim(lambda x,y:(x>300 and y<138) or (x>308 and y>169))
        z=depth(315,150);handtool('Staff shaft',[(318,433,0),(317,348,0),(315,254,0),(314,153,0),(312,91,0)],[2.3,2.15,2.1,2.05,1.7],wood,'hand.L',z)
        for j in range(3):
            path=[];ts=np.linspace(0,1,36)
            for t in ts:
                a=t*2.7*math.pi+j*2*math.pi/3
                rad=3.75*(max(0,math.sin(t*math.pi))**.7)
                path.append(at(312+rad*math.cos(a),96-33*t,z+(rad*math.sin(a))*u))
            tube('Woven brass staff crown',path,[.74]*len(path),brass,'hand.L')
        for y in [94,97,100,105,160]:
            handtool('Staff binding',[(312+.02*(y-95),y,0),(312+.02*(y-95),y+1.4,0)],[2.35,2.35],brass,'hand.L',z)
    if slug=='pritch_glass':
        trim(lambda x,y:(x>np.interp(y,[44,81,101,124,149,164,181,213],[279,280,308,323,337,338,327,320]) and y<214) or (x<np.interp(y,[263,277,324,385,420],[175,179,164,145,141]) and y>263))
        z=depth(176,258)
        handtool('Measuring crook',[(175,258,0),(172,275,0),(147,333,0),(122,384,0),(117,397,0),(118,406,0),(121,410,0),(126,410,0),(131,404,0)],[1.45,1.4,1.5,1.65,2.1,2.1,1.9,1.4,.45],iron,'hand.R',z)
        # A chest-slung open cage carries distinct glass lengths with daylight between them.
        z=depth(304,125)+13*u
        for y,rad in [(96,17),(115,17),(179,16),(201,15)]:
            a=np.linspace(0,math.tau,40,endpoint=False);path=[at(340+rad*math.cos(t),y,z+rad*.68*math.sin(t)*u) for t in a]
            tube('Carrier hoop',path,[1.45]*len(path),brass if y in (96,201) else leather,'chest',True)
        for j in range(10):
            a=j*math.tau/10;x=340+16*math.cos(a);dz=11*math.sin(a)
            handtool('Carrier upright',[(x,96,dz),(340+(x-340)*.92,201,dz*.95)],[1.15,1.1],wood,'chest',z)
        heights=[68,60,75,54,71,63,81]
        for j,y in enumerate(heights):
            dx=(j-3)*3.8;dz=((j*7)%11)-5.5;x=340+dx
            handtool('Smoked glass sample tube',[(x,198,dz),(x+dx*.18,117,dz),(x+dx*.37,y,dz)],[1.85,1.65,1.8],iron,'chest',z)
            handtool('Tube lip',[(x+dx*.37,y,dz),(x+dx*.37,y+1.5,dz)],[2.15,2.0],brass,'chest',z)
        handtool('Rolled carrier strap',[(289,92,1),(307,95,6),(324,111,10),(333,119,9)],[2.4,2.3,2.4,2.4],leather,'chest',z)
    if slug=='mera_bolt':
        def framecut(x,y):
            left=151+.10*(y-68);right=204+.12*(y-68)
            return (53<y<182 and left-3<x<right+3 and (y<142 or (x>199 and y<170))) and not (x>202 and y>82 and y<112)
        trim(framecut)
        cheek=[(m.matrix_world@v.co).y for v in m.data.vertices if (lambda q:225<q[0]<252 and 48<q[1]<76)(view(m.matrix_world@v.co))]
        z=float(np.percentile(cheek,8))-3*u
        def p(x,y,f):return (x+.112*(y-64),y,f)
        for x in (155,197):
            for f in (-4,5):
                handtool('Iron piston-frame upright',[p(x,65,f),p(x,173,f)],[2.25,2.25],iron,'hand.R',z)
        for y in (65,72,169,176):
            for f in (-4,5):
                handtool('Piston cage crossbar',[p(152,y,f),p(200,y,f)],[2.55,2.55],iron,'hand.R',z)
            for x in (154,198):
                handtool('Crossbar bolt',[p(x,y,-6),p(x,y,7)],[2.75,2.25],brass,'hand.R',z)
        handtool('Piston rod',[p(176,67,1),p(176,172,1)],[2.05,2.05],brass,'hand.R',z)
        for y in [77,82,111,136,146,163]:
            handtool('Piston collar',[p(176,y,1),p(176,y+4,1)],[4,4],iron,'hand.R',z)
        handtool('Compressing piston',[p(176,84,1),p(176,110,1)],[4.2,4.2],wood,'hand.R',z)
        # A leather gauntlet curls around the near frame rail at the end of the bent work sleeve.
        for j in range(4):
            y=152+j*3.1;x=182+j*.4
            handtool('Gauntlet finger',[(x-7,y+2,2),(x-1,y,0),(x+5,y,-2),(x+7,y+2,-4)],[2.2,2.1,1.85,1.25],leather,'hand.R',z)
        handtool('Gauntlet thumb',[(180,156,2),(182,150,-1),(189,148,-3)],[2.8,2.4,1.6],leather,'hand.R',z)
        # The open-ended wrench and squared toolcase hang together beneath her low left hand.
        ids=[v.index for v in m.data.vertices if (lambda a:(a[1]>246 and a[1]<360 and (a[0]>300 or (a[0]>269 and a[1]<316 and a[0]>np.interp(a[1],[246,312],[299,267])))))(view(m.matrix_world@v.co))]
        for g in m.vertex_groups:g.remove(ids)
        m.vertex_groups['hand.L'].add(ids,1,'REPLACE')
        z=depth(304,243);handtool('Case handle',[(303,242,0),(305,254,1),(314,282,2),(323,300,1)],[1.6,1.6,1.6,1.8],leather,'hand.L',z)


