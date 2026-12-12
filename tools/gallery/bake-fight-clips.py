"""Bake in-place combat clips with Blender 4.5 LTS.

blender -b --python-exit-code 1 -P tools/gallery/bake-fight-clips.py -- ACTOR SOURCE.glb OUTPUT.glb
ACTOR is bell-warden or knucklelatch. The original source must carry the published rig.
Both exports use +Z forward, +Y up in glTF, with the floor at y=0.
"""
from pathlib import Path
import math
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS = 24
actor, source, output = sys.argv[sys.argv.index('--') + 1:]
if actor not in ('bell-warden', 'knucklelatch'):
    raise ValueError(f'Unknown actor {actor!r}')
source, output = Path(source).resolve(), Path(output).resolve()
if source == output:
    raise ValueError('Use a separate output to preserve the source model.')
hero = actor == 'bell-warden'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene
scene.render.fps = FPS
rig = next(o for o in scene.objects if o.type == 'ARMATURE')
if bpy.data.actions:
    raise ValueError('The input already contains animations.')
forward = Vector((-.12, -1, 0) if hero else (.90, -.45, 0)).normalized()
right = Vector((-forward.y, forward.x, 0))
up = Vector((0, 0, 1))
carrier = bpy.data.objects.new('Arena placement', None)
scene.collection.objects.link(carrier)
for obj in list(scene.objects):
    if obj != carrier and obj.parent is None:
        obj.parent = carrier
carrier.rotation_euler.z = -math.pi / 2 - math.atan2(forward.y, forward.x)
bpy.context.view_layer.update()
pts = [obj.matrix_world @ v.co for obj in scene.objects if obj.type == 'MESH' and obj.visible_get() and not obj.hide_render for v in obj.data.vertices]
carrier.location = (-(min(p.x for p in pts)+max(p.x for p in pts))/2,
                    -(min(p.y for p in pts)+max(p.y for p in pts))/2, -min(p.z for p in pts))
carrier['forward'] = '+Z'
carrier['impact_seconds'] = (13 if hero else 11) / FPS
bones = rig.pose.bones
root = 'pelvis' if hero else 'thorax'
anim = rig.animation_data_create()
clips = {'Idle':48, 'Move':18, 'Attack':24 if hero else 20, 'Hit':11 if hero else 10}
if hero:
    clips['Dodge'] = 6  # matches the quarter-second evade window
phase = {
    ('Attack', True): [(0,0),(4,.35),(8,1),(10,1),(13,-1),(16,-.72),(21,-.11),(24,0)],
    ('Attack', False): [(0,0),(3,.39),(7,1),(8,.90),(11,-1),(13,-.82),(17,-.20),(20,0)],
    ('Hit', True): [(0,0),(2,1),(4,.76),(7,-.12),(11,0)],
    ('Hit', False): [(0,0),(2,1),(4,.81),(7,-.11),(10,0)],
}

def signal(points, frame):
    for (a, va), (b, vb) in zip(points, points[1:]):
        if a <= frame <= b:
            t=(frame-a)/(b-a)
            return va+(vb-va)*t*t*(3-2*t)
    return 0

def tilt(n, pitch=0, yaw=0, roll=0):
    # Pose in the actor's authored front/right axes. Maintain the imported bone roll.
    b = bones[n]
    rest = b.bone.matrix_local.to_quaternion()
    r = (Quaternion(up, math.radians(yaw)) @ Quaternion(right, math.radians(pitch))
         @ Quaternion(forward, math.radians(roll)))
    b.rotation_mode = 'QUATERNION'
    b.rotation_quaternion = rest.inverted() @ r @ rest
    active.add(n)

def shift(n, anterior=0, lateral=0, height=0):
    b = bones[n]
    b.location = b.bone.matrix_local.to_quaternion().inverted() @ (forward*anterior+right*lateral+up*height)
    active.add(n)

def warden(clip, frame, t):
    beat=math.sin(2*math.pi*t)
    if clip == 'Idle':
        tilt('chest',2.3*beat,1.1*beat); tilt('head',-1.3*beat,-2.1*beat)
        tilt('forearm.L',-2.5*beat); tilt('hand.L',1.1*beat)
        shift(root,height=.006*(1-math.cos(2*math.pi*t)))
    elif clip == 'Move':
        for side, s in [('L',1),('R',-1)]:
            stride=s*beat
            tilt('thigh.'+side,-25*stride); tilt('shin.'+side,24*max(0,stride))
            tilt('foot.'+side,10*stride-14*max(0,stride))
            tilt('upper_arm.'+side,12*stride); tilt('forearm.'+side,-5*max(0,-stride))
        tilt('pelvis',0,5*beat); tilt('chest',2,-9*beat); tilt('head',-2,3*beat)
        shift(root,lateral=.008*beat,height=.012*beat*beat)
    elif clip == 'Dodge':
        # Compress, drive off the trailing foot, reach, then absorb the landing.
        load = signal([(0,0),(1,.8),(2,1),(4,.32),(5,.62),(6,0)],frame)
        reach = signal([(0,0),(1,.28),(3,1),(4,.82),(6,0)],frame)
        tilt('chest', 17*load+12*reach, -14*reach, 6*load)
        tilt('head', -12*load-8*reach, 10*reach)
        tilt('pelvis', 0, 9*reach)
        tilt('thigh.L', -24*load-29*reach)
        tilt('shin.L', 43*load+13*reach)
        tilt('foot.L', -19*load+10*reach)
        tilt('thigh.R', -18*load+29*reach)
        tilt('shin.R', 34*load+8*reach)
        tilt('foot.R', -16*load-12*reach)
        tilt('upper_arm.L', 34*reach, 0, 10*load)
        tilt('forearm.L', -24*load)
        tilt('upper_arm.R', -39*reach, 0, -12*load)
        tilt('forearm.R', -37*reach)
        # Sole contact offsets measured on the evaluated export at 24 fps.
        floor = (0, .0695, .038, -.031, -.057, .0315, 0)
        shift(root, height=-.068*load+.02*reach+floor[frame])
    elif clip == 'Attack':
        drive=signal(phase[(clip,True)],frame); wind=max(0,drive); strike=max(0,-drive)
        tilt('chest',-7*wind+17*strike,-26*wind+21*strike,-6*wind+4*strike)
        tilt('head',4*wind-10*strike,12*wind-12*strike)
        tilt('upper_arm.L',-112*wind-59*strike,-18*wind+7*strike,17*wind-10*strike)
        tilt('forearm.L',-34*wind-4*strike,0,4*wind)
        tilt('hand.L',-12*wind+6*strike)
        tilt('upper_arm.R',-19*wind-6*strike,0,-10*wind)
        tilt('forearm.R',-20*wind-9*strike)
        tilt('thigh.L',-10*strike); tilt('shin.L',13*strike)
        shift(root,anterior=-.024*wind+.068*strike,height=-.020*strike)
    else:
        p=signal(phase[(clip,True)],frame)
        tilt('chest',-24*p,-12*p);tilt('head',-13*p,5*p)
        tilt('upper_arm.L',12*p,0,12*p);tilt('upper_arm.R',9*p,0,-12*p)
        tilt('thigh.L',-10*p);tilt('shin.L',18*p)
        shift(root,anterior=-.056*p,height=-.023*p)

def crab(clip, frame, t):
    wave=math.sin(2*math.pi*t)
    if clip == 'Idle':
        shift(root,height=.009*(1-math.cos(2*math.pi*t)))
        tilt('eye.0',3*wave,5*wave);tilt('eye.1',-3*wave,-4*wave)
        tilt('upper.beak',0,0,3*wave);tilt('lower.beak',0,0,-2*wave)
    elif clip == 'Move':
        for i in range(6):
            # Tripods alternate. Distal joints counterrotate so the foot clears the floor.
            side=1 if i<3 else -1
            stride=wave*(1 if i in (0,2,4) else -1)
            lift=max(0,stride)
            tilt(f'walk.{i}.0',0,side*15*stride,side*11*lift)
            tilt(f'walk.{i}.1',6*stride,0,-side*17*lift)
            tilt(f'walk.{i}.2',-4*stride,0,side*10*lift)
        shift(root,lateral=.011*wave,height=.013*wave*wave)
        tilt('hinge.arm',3*wave,0,1.5*wave)
    elif clip == 'Attack':
        p=signal(phase[(clip,False)],frame);wind=max(0,p);strike=max(0,-p)
        tilt('thorax',-4*wind+2*strike,-6*wind+9*strike)
        tilt('hinge.arm',-21*wind-3*strike,-21*wind+14*strike,9*wind)
        tilt('hinge.pin',-10*wind-4*strike,4*wind-5*strike)
        tilt('upper.beak',0,-11*wind+8*strike,-14*wind+6*strike)
        tilt('lower.beak',0,9*wind-5*strike,16*wind-5*strike)
        tilt('far.arm',0,9*wind-5*strike);tilt('eye.0',-6*wind+5*strike)
        shift(root,anterior=-.040*wind+.17*strike,height=-.030*strike)
    else:
        p=signal(phase[(clip,False)],frame)
        tilt('thorax',-10*p,-13*p,7*p);tilt('hinge.arm',-19*p,4*p)
        tilt('far.arm',-11*p,-5*p);tilt('eye.0',11*p);tilt('eye.1',13*p)
        for i in range(6):
            tilt(f'walk.{i}.0',-4*p,0,(8 if i<3 else -8)*p)
        shift(root,anterior=-.075*p,height=-.034*p)

for name, frames in clips.items():
    action=bpy.data.actions.new(name)
    anim.action=action
    for frame in range(frames+1):
        for b in bones:b.matrix_basis=Matrix.Identity(4)
        active=set()
        (warden if hero else crab)(name,frame,frame/frames)
        for n in active:
            b=bones[n]
            for path in ('location','rotation_quaternion'):
                b.keyframe_insert(data_path=path,frame=frame,group=n)
    slot=getattr(anim,'action_slot',None)
    anim.action=None
    for b in bones:b.matrix_basis=Matrix.Identity(4)
    track=anim.nla_tracks.new();track.name=name
    strip=track.strips.new(name,0,action)
    if slot is not None:strip.action_slot=slot
    strip.extrapolation='NOTHING'
    track.mute=True

scene.frame_start=0;scene.frame_end=48;scene.frame_set(0)
output.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(output),export_animations=True,
                          export_animation_mode='NLA_TRACKS',export_force_sampling=True,
                          export_frame_step=1,export_optimize_animation_size=False,
                          export_extras=True)
print(actor, 'baked', clips, 'in-place at', FPS, 'fps')
