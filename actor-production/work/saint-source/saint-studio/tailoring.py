"""Character-specific secondary forms and construction from the reverse studies."""
from math import pi,sin,cos
from pathlib import Path
# Each tuple gives body depth, head turn, neck length reduction, rear hair fullness, scapular sweep.
fittings={
 'mara_wick':(1.37,-.31,.24,.82,.35),'iolan_reed':(1.53,.20,.25,1.12,.55),
 'ada_quill':(1.42,.38,.25,1.25,.48),'nerin_veil':(1.55,-.34,.36,1.47,.83),
 'elian_toll':(1.55,.17,.32,.87,.62),'mother_tallow':(1.70,-.31,.24,.92,.42),
 'cera_loom':(1.32,.28,.25,1.32,.60),'tomas_vane':(1.53,.12,.19,1.28,.46),
 'iria_lens':(1.37,.35,.21,1.10,.73),'dane_crook':(1.62,-.16,.22,1.13,.56),
 'edda_key':(1.46,.24,.30,.86,.72),'aurel_seam':(1.64,.22,.23,1.21,.51),
 'pella_salt':(1.43,-.26,.25,1.33,.62),'cyr_dial':(1.50,.13,.24,.92,.75),
 'linn_spoke':(1.52,-.22,.29,1.19,.54),'orel_thorn':(1.63,.26,.26,1.38,.71),
 'ansa_fan':(1.39,-.23,.22,1.22,.53)}
body_depth,turn,neck_cut,hair_depth,sweep=fittings[actor]
# Hood and collar encircle the neck and join the lower jaw firmly to the clavicles.
chin_y=hy+hh*.76;collar_y=cy-6
loft('Embroidered standing collar',[(hx,chin_y+2,0,hw*.54,hw*.49),(hx,chin_y+6,0,hw*.63,hw*.58),(cx,collar_y-6,0,hw*.82,hw*.65),(cx,collar_y+4,0,hw*1.36,hw*.79)],'neck',paint,.6,9,L=20,N=56)
# Convex closed occipital lobe and a pinned truss of twisting individual hair locks.
loft('Occiput and dressed hair',[(hx,hy-hh*.92,-1,hw*.34,hw*.25),(hx,hy-hh*.67,-4,hw*.78,hw*.54),(hx,hy-hh*.2,-5,hw*.94,hw*.65),(hx,hy+hh*.34,-7,hw*.73,hw*.68),(hx,hy+hh*.67,-9,hw*.48,hw*.47)],'head',paint,.7,11,domain='hair',L=24,N=48)
for j in range(11):
    a=pi*(j+.25)/11;dx=hw*cos(a);zback=-4-(6+5*hair_depth)*sin(a)
    pipe('Dressed hair · twisted nape',[(hx+dx*.5,hy-hh*.68,-2),(hx+dx*.87,hy-hh*.24,zback+2),(hx+dx*.83,hy+hh*.31,zback),(hx+dx*.49+turn*4,hy+hh*.72,zback-2),(hx+dx*.18,hy+hh*.84,zback+2)],[.63,1.35,1.62,.83,.18],'head',hair,7,15,.72)
# Recessed eyes, orbital rim, upper lid and nose crest painted on discrete patches of the original face.
for sign in [-1,1]:
    ex=hx+hw*(turn*.36+sign*.32);ey=hy-hh*.12+sign*turn*1.3;d=4+hw*.89
    pipe('Upper orbital ridge',[(ex-sign*hw*.22,ey+.18,d-.40),(ex,ey-hh*.061,d+.43),(ex+sign*hw*.21,ey+hh*.011,d-.59)],[.27,.87,.29],'head',paint,7,9,.63,'skin')
    pipe('Lower eyelid',[(ex-sign*hw*.17,ey+hh*.045,d-.47),(ex,ey+hh*.071,d+.02),(ex+sign*hw*.17,ey+hh*.028,d-.62)],[.19,.41,.19],'head',paint,7,8,.55,'skin')
nx=hx+hw*.16
pipe('Nasal bridge, tip and columella',[(nx,hy-hh*.21,hw*.86+3),(nx+.5,hy+hh*.02,hw*.93+4),(nx+.9,hy+hh*.17,hw*.86+7),(nx+.4,hy+hh*.22,hw*.85+4)],[.52,1.27,1.9,.82],'head',paint,11,14,1.0,'skin')
# Feathers originate in raised, smoothly twisting scapulae rather than a planar fan.
for i,side in enumerate(['R','L']):
    sign=2*i-1;k='wing.'+side
    p=p3((cx+sign*hw*.78,cy+14),-9);q=p3((cx+sign*hw*1.50,cy+6),-17);r=p3(wings[i][0],-25)
    pipe('Wing · load-bearing scapula',[p,q,q.lerp(r,.45)+V((sign*4,-2,-6)),r],[hw*.54,hw*.63,hw*.36,hw*.13],k,pinion,20,25,.85,'wings')
    for j in range(13):
        t=j/12;a=q.lerp(r,t);b=a+V((-sign*(8+7*t),10+10*(1-t),-7-sweep*6))
        ribbon('Wing · layered scapular feather',[a,a.lerp(b,.52)+V((sign*3,0,-2)),b],[1.8,3.6,.08],k,pinion,1.7)
if seated:
    # The left knee projects forward. The other leg and pelvis recede underneath the train on the bench.
    loft('Pelvis · seated on the bench',[(wx,wy-5,-1,16,12),(wx,wy+4,-4,26,17),(wx,wy+15,-9,33,22),(wx,wy+26,-10,31,23),(wx,wy+36,-6,22,17)],'hips',paint,1.2,12,L=28,N=64)
    for side,sign,knee_x,knee_y,reach in [('R',-1,87,237,35),('L',1,234,209,49)]:
        a=V((wx+sign*13,wy+16,-4));k=V((knee_x,knee_y,reach));ank=V((knee_x+sign*9,284,reach-6))
        pipe('Seated thigh · draped from ischium to bent knee',[a,a.lerp(k,.29)+V((0,-8,7)),a.lerp(k,.68)+V((0,-9,10)),k],[15,18.2,17,13],'thigh.'+side,paint,30,26,1.05)
        pipe('Bent knee and weighted calf',[k,k.lerp(ank,.18)+V((0,0,3)),k.lerp(ank,.63),ank],[13.3,13,9,6],'shin.'+side,paint,24,23,1.16)
        orb('Padded shoe beneath hem',ank+V((sign*3,4,6)),(9.2,5.3,11),'shin.'+side,paint)
        for j in range(6):
            f=j/5;st=a.lerp(k,.28+.65*f)+V((0,-9,11))
            ribbon('Skirt · cascading seated pleat',[st,st+V((sign*(6+f*3),10,2)),st+V((sign*(9+f*6),25,0)),V((st.x+sign*(12+11*f),285+f*6,max(5,st.z-9)))],[3,6.4,7.6,6.1],'hips',paint,2.3,False)
    ribbon('Seat · rear hanging train',[(wx,wy+6,-20),(wx-3,wy+22,-34),(wx-5,wy+46,-33),(hem-9,283,-34)],[16,28,31,36],'hips',paint,3.3,False,True)
# Rear studies were painted orthographically. Restrict the mapping to anatomical regions so it cannot project
# empty margin, a face or a prop onto the wrong side of the actor as the character turns.
back_ref=here/'references'/(actor+'-rear.webp')
rear_mat=None
if back_ref.is_file():
    rear_image=bpy.data.images.load(str(back_ref));rear_image.file_format='JPEG';rear_image.pack()
    rear_mat=mat('Reverse study · painted vestments',(.55,.40,.24),.06,.71,True)
    rear_mat.node_tree.nodes.get('Image Texture').image=rear_image
def rear_uv(name,q):
    x,y,z=q
    u=.50-x/(scale*300)*.94
    t=max(0,min(1,(z/scale-6)/289))
    v=.02+.96*t
    if any(w in name.lower() for w in ['hair','bust','neck','occiput','collar']):
        u=.50-x/(scale*300)*.42;v=.69+.17*min(1,max(0,(z/scale-(300-cy))/(cy-hy+hh)))
    elif any(w in name.lower() for w in ['wing','flight','feather','membrane','covert','nacre']):
        u=.50-x/(scale*300)*.84;v=.29+.66*t
    else:
        u=.50-x/(scale*300)*.58;v=.06+.72*t
    return min(.97,max(.03,u)),min(.97,max(.03,v))

