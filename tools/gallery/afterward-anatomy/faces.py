"""Portrait-matched cranial profiles. Coordinates locate facial landmarks on the individual front artwork."""
profiles={
'Kettle tender':(41.1,1.55,54.5,13.2,49.7,5.3,4.45,7.4,.36),
'Suspended witness':(45.0,25.0,59.9,42.8,56.2,34.6,32.5,37.65,.28),
'Mouthless elder':(25.7,1.72,37.6,13.2,29.65,7.05,6.0,9.3,-.36),
'Speaking sister':(66.3,9.1,77.9,18.7,75.6,13.9,12.55,16.1,.48),
'Finger shepherd':(59.7,1.3,73.45,13.2,72.0,6.7,5.65,9.05,.64),
'Silent face':(49.8,7.1,58.95,14.2,55.7,10.6,9.6,11.8,.28),
'Thread keeper':(48.8,.4,58.8,8.75,55.7,4.65,3.65,6.15,.28),
'Filament seer':(40.2,4.0,54.9,14.15,54.0,9.1,8.45,10.75,.70),
'Water carrier':(43.3,.9,57.4,10.0,55.6,4.9,3.6,6.30,.48)}
def head(name,x,y,d,rx,ry,rd,parent,turn=.20,gaze=0,mouth=True,hair=True,old=False):
    left,top,right,base,nx,ny,ey,my,cast=profiles[name]
    cx=(left+right)*.5;cy=(top+base)*.5;rx=(right-left)*.5;ry=(base-top)*.5
    w=joint(name,(cx,base-.7,d),parent,(cx,top+1,d))
    rowcount=34;count=54;grids=[]
    def gaussian(x,y,xx,yy,sx,sy):return math.exp(-min(32,((x-xx)/sx)**2+((y-yy)/sy)**2))
    def form(t,theta):
        s=cos(theta);f=max(0,-sin(theta));y=top+t*(base-top)
        fullness=max(.002,sin(pi*t))**.48
        if t>.59:fullness*=1-.24*(t-.59)/.41
        mid=cx+cast*rx*(t-.42)*.72
        x=mid+fullness*rx*s;z=d+sin(theta)*rd*fullness
        # The jaw advances slightly as the old heads tip into the light.
        z-=.22*rd*t
        if f:
            nose=gaussian(x,y,nx,ny,.27*rx,.21*ry)*.30+gaussian(x,y,nx-.13*cast*rx,ny-.23*ry,.20*rx,.43*ry)*.20
            cheek=0;orbital=0;brow=0
            for sign in [-1,1]:
                xx=nx+sign*.46*rx-.07*cast*rx
                cheek+=gaussian(x,y,xx,ny+.16*ry,.31*rx,.28*ry)*.16
                orbital+=gaussian(x,y,xx,ey,.27*rx,.14*ry)*.11
                brow+=gaussian(x,y,xx,ey-.14*ry,.29*rx,.13*ry)*.12
            lips=0 if not mouth else (gaussian(x,y,nx-.04*rx,my+.08*ry,.34*rx,.092*ry)*.14+gaussian(x,y,nx-.06*rx,my-.05*ry,.33*rx,.081*ry)*.10)
            chin=gaussian(x,y,nx-.13*rx,base-.19*ry,.48*rx,.23*ry)*.19
            z-=rd*(nose+cheek+brow-orbital+lips+chin)*f**.75
        return (x,y,z)
    for j in range(rowcount+1):
        t=j/rowcount;ring=[]
        for i in range(count):
            theta=i*TAU/count;x,y,z=form(t,theta);ring.append(vert(point(x,y,z),(x/100,1-y/100),w))
        if j:
            for i in range(count):
                mat='rear.skin' if sin((i+.5)*TAU/count)>.12 else 'skin'
                face((grids[-1][i],grids[-1][(i+1)%count],ring[(i+1)%count],ring[i]),mat)
        grids.append(ring)
    face(grids[0][::-1],'skin');face(grids[-1],'skin')
    if hair:
        for j in range(35):
            angle=pi*(.05+1.04*j/34);strip=[]
            endt=.64+.26*abs(sin(j*1.36))
            for l,t in enumerate([.12,.32,.55,endt]):
                px,py,pd=form(t,angle+.06*sin(j+t*3))
                strip.append((px+.19*cos(angle),py,pd+.19*sin(angle)))
            if j%4==0:strip[-1]=(strip[-1][0]+.18*cos(j),strip[-1][1]+.74,strip[-1][2]+.19*sin(j))
            line('tapered occipital lock',strip,[.13,.22,.16,.022],'hair',w,8)
    return w
