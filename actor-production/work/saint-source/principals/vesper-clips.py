# Timings in frames at 30 fps. The wing sweep reaches its marked impact at frame 30.
scene.render.fps=30
rig['forward']='+Z';rig['impact_seconds']=1.0
animations=rig.animation_data_create();clips={'Idle':84,'Move':32,'Attack':54,'Hit':17}
def pose(n,pitch=0,yaw=0,roll=0):
    b=rig.pose.bones[n];r=b.bone.matrix_local.to_quaternion()
    rot=Quaternion(V((0,0,1)),math.radians(yaw))@Quaternion(V((1,0,0)),math.radians(pitch))@Quaternion(V((0,1,0)),math.radians(roll))
    b.rotation_mode='QUATERNION';b.rotation_quaternion=r.inverted()@rot@r;active.add(n)
def translate(n,x,y,z0):
    b=rig.pose.bones[n];b.location=b.bone.matrix_local.to_quaternion().inverted()@V((x,y,z0));active.add(n)
def eased(t,points):
    for (a,av),(b,bv) in zip(points,points[1:]):
        if a<=t<=b:
            f=(t-a)/(b-a);return av+(bv-av)*f*f*(3-2*f)
    return 0
for clip,length in clips.items():
    action=bpy.data.actions.new(clip);animations.action=action
    for f in range(length+1):
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        active=set();t=f/length;wave=math.sin(t*tau)
        if clip=='Idle':
            pose('neck',1.6*wave,-1.7*wave);pose('head',.5*wave)
            pose('halo',0,0,1.9*wave);translate('root',0,0,.008*(1-math.cos(t*tau)))
            for side,s in [('L',1),('R',-1)]:
                pose('wing.'+side,1.6*wave,s*2.1*wave,s*2.8*wave);pose('wingtip.'+side,0,s*1.5*wave,s*1.8*wave)
                pose('hand.'+side,-2.3*wave,s*.8*wave)
        elif clip=='Move':
            pose('hips',0,4*wave,1.6*wave);pose('chest',2*wave,-3.1*wave);translate('root',.013*wave,0,.024*wave*wave)
            for side,s in [('L',1),('R',-1)]:
                pose('thigh.'+side,-20*s*wave);pose('shin.'+side,13*max(0,s*wave));pose('wing.'+side,2*wave,s*7*wave,s*5*wave);pose('wingtip.'+side,0,s*5*wave,-s*4*wave);pose('arm.'+side,6*s*wave)
        elif clip=='Attack':
            gather=eased(f,[(0,0),(10,.43),(18,1),(23,1),(30,0),(54,0)])
            flare=eased(f,[(0,0),(22,0),(30,1),(34,.91),(42,.37),(54,0)])
            pose('chest',-8*gather+12*flare,-10*gather+8*flare);pose('neck',-5*gather-6*flare);pose('head',3*gather+2*flare,4*gather-5*flare)
            pose('halo',0,0,-10*gather+15*flare);translate('root',0,.046*gather-.105*flare,-.025*gather+.036*flare)
            for side,s in [('L',1),('R',-1)]:
                pose('arm.'+side,-38*gather-15*flare,-s*12*gather+s*23*flare,s*(8*gather-15*flare))
                pose('forearm.'+side,-17*gather+8*flare);pose('hand.'+side,9*gather-13*flare)
                pose('wing.'+side,-12*gather+3*flare,s*(45*gather-28*flare),s*(28*gather-12*flare))
                pose('wingtip.'+side,7*gather-4*flare,s*(19*gather-10*flare),s*(18*gather-8*flare))
        else:
            kick=eased(f,[(0,0),(3,1),(6,.82),(11,-.13),(17,0)])
            pose('chest',-19*kick,7*kick);pose('head',-9*kick);pose('halo',0,0,5*kick)
            translate('root',0,.064*kick,-.02*kick)
            for side,s in [('L',1),('R',-1)]:pose('wing.'+side,-7*kick,s*19*kick,-s*10*kick);pose('arm.'+side,12*kick)
        for n in active:
            b=rig.pose.bones[n]
            b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=n);b.keyframe_insert(data_path='location',frame=f,group=n)
    slot=animations.action_slot;animations.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    track=animations.nla_tracks.new();track.name=clip;strip=track.strips.new(clip,0,action);strip.action_slot=slot;strip.extrapolation='NOTHING';track.mute=True
scene.frame_start=0;scene.frame_end=84;scene.frame_set(0)
