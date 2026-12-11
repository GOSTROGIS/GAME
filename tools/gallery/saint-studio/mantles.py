"""Overlapping first primaries and shoulder mantles reflect each character's occupation."""
# The leading carpal edge can curve sharply back. A closed vane twists between the carpus and its
# trailing quill, so this region retains volume and pattern when viewed from the flank.
for i,side in enumerate(['R','L']):
    wrist,outer,tip=wings[i];s=2*i-1
    wrist=p3(wrist,-18-i*3);outer=p3(outer,-25-i*6);tip=p3(tip,-31+i*5)
    kp='pinions.'+side;key='wing.'+side
    for j in range(4):
        frac=j/4
        vs=[];uv=[];fs=[];N=10;L=29
        for it in range(L+1):
            t=it/L;leading=curve([wrist,outer,tip],t)
            trailing=section_point(wrist,wrist.lerp(outer,.56)+V((-s*7,1,-1)),tip,t)
            for ix in range(N+1):
                u=ix/N;f=frac+u*.30
                q=leading.lerp(trailing,f)
                q+=V((s*1.80*sin(pi*t)*sin(pi*u),.48*sin(5*t),-3*sin(pi*t)*sin(pi*u)-.5*j))
                q.y+=(j%2)*t*t*2
                vs.append(q);uv.append(proj(q))
        for it in range(L):
            for ix in range(N):
                n=it*(N+1)+ix;fs.append((n,n+1,n+N+2,n+N+1))
        geom('Leading wing · layered hull feathers',pinion,vs,fs,kp,uv)
        ps=vs[::N+1];pipe('Leading wing · overlapping lip',ps,[.28,.57,.12],kp,bone,6,L,.8)
    # Build a proximal fan, then small almond coverts around the fold.
    root=p3((cx+s*hw,cy+13),-11)
    for j in range(8):
        f=(j+.5)/8;a=root.lerp(wrist,f*.83);b=a+V((s*(6+5*f),12+10*(1-f),-2));c=b+V((s*(7+9*f),11+9*f,-3))
        ribbon('Coverts · secondary veil',[a,b,c],[1.5,5.7,.10],key,pinion,2.1)
# Bespoke shoulder mantle width, arc and hem intersection use each garment's painted landmarks.
mantles={
 'mara_wick':(.95,.71,20),'iolan_reed':(1.0,.9,29),'ada_quill':(.78,1.05,22),'nerin_veil':(1.20,.92,25),
 'elian_toll':(1.22,1.21,17),'mother_tallow':(1.37,1.18,24),'cera_loom':(.96,.70,34),'tomas_vane':(.88,1.12,19),
 'iria_lens':(.91,.65,20),'dane_crook':(.80,1.04,37),'edda_key':(1.12,.87,21),'aurel_seam':(1.31,1.15,32),
 'pella_salt':(.77,1.21,28),'cyr_dial':(1.10,1.13,20),'linn_spoke':(1.10,.76,29),'orel_thorn':(.76,1.32,35),'ansa_fan':(.82,.99,37)}
for i,side in enumerate(['R','L']):
    sig=2*i-1;sh,el,wr=arms[i];key='upper.'+side
    size=mantles[actor][i];length=mantles[actor][2];cx0=hx+sig*hw*.46
    for layer in range(2):
        start=V((cx0,hy+hh*.81,2.5));end=sh.lerp(el,.23+layer*.17)
        lower=V(((sh.x+cx)/2+sig*hw*.22,sh.y+length*size+layer*3,hw*.55))
        vs=[];uv=[];fs=[];N=20;L=18
        for it in range(L+1):
            t=it/L
            for ix in range(N+1):
                f=ix/N;p=start.lerp(sh,f).lerp(lower.lerp(end,f),t)
                p.z+=hw*.48*sin(pi*t)*sin(pi*f)+layer*1.2;p.y+=2.1*sin(f*4*pi+t)*t;p.z+=.9*cos(f*6*pi-t)
                vs.append(p);uv.append(proj(p))
        for it in range(L):
            for ix in range(N):
                n=it*(N+1)+ix;fs.append((n,n+1,n+N+2,n+N+1))
        geom('Mantle · shaped shoulder panel',paint,vs,fs,key,uv)
        pipe('Mantle · rolled sewn edge',vs[-N-1:],[.29,.41,.19],key,rim,5,N)
