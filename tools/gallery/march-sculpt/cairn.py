"""Cairn Rack. Refit the skeleton and build a load-bearing crown in Blender."""

import bpy, sys, random
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 36299
rig = body.find_armature()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
legs = {
    "Hind.1": [
        (-0.57, -0.36, 1.02),
        (-0.714, -0.52, 0.51),
        (-0.929, -0.565, 0.103),
        (-0.87, -0.58, 0.026),
    ],
    "Hind.-1": [
        (-0.31, -0.25, 0.99),
        (-0.49, -0.46, 0.49),
        (-0.413, -0.39, 0.109),
        (-0.35, -0.38, 0.015),
    ],
    "Fore.1": [
        (0.22, 0.12, 1.09),
        (0.187, 0.14, 0.51),
        (0.152, 0.19, 0.14),
        (0.234, 0.218, 0.068),
    ],
    "Fore.-1": [
        (0.49, 0.35, 1.12),
        (0.48, 0.42, 0.53),
        (0.474, 0.47, 0.129),
        (0.563, 0.504, 0.047),
    ],
}
for name, chain in legs.items():
    for i, suffix in enumerate(["", ".Lower", ".Foot"]):
        b = bones[name + suffix]
        b.use_connect = False
        b.head, b.tail = chain[i : i + 2]
for name, a, b in [
    ("Neck", (0.36, 0.19, 1.24), (0.596, 0.216, 1.9)),
    ("Head", (0.596, 0.216, 1.9), (0.933, 0.119, 2.0)),
    ("Tail", (-0.56, -0.39, 1.22), (-0.81, -0.55, 0.78)),
]:
    bone = bones[name]
    bone.use_connect = False
    bone.head, bone.tail = a, b
bpy.ops.object.mode_set(mode="OBJECT")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


# The recovered head was more than half a metre forward in depth.
# After blending it back to the shoulders, weight the guard hair the same way.
for obj in list(bpy.context.scene.objects):
    if obj.type != "MESH" or obj.find_armature() != rig:
        continue
    groups = obj.vertex_groups
    for group in groups:
        group.remove(list(range(len(obj.data.vertices))))
    for v in obj.data.vertices:
        x, y, z = v.co
        neck = ease((x - 0.192) / 0.266) * ease((z - 1.19) / 0.51)
        v.co.y += ease((x - 0.20) / 0.24) * ease((z - 1.32) / 0.66) * 0.527
        if z < 0.18 and x < -0.65:
            v.co.x += 0.042 * ease((0.18 - z) / 0.14)
        head = ease((z - 1.72) / 0.18)
        weights = {"Neck": neck * (1 - head), "Head": neck * head, "Root": 1 - neck}
        if z < 1.04:
            leg = (
                ("Hind.1" if x < -0.602 else "Hind.-1")
                if x < 0
                else ("Fore.1" if x < 0.333 else "Fore.-1")
            )
            load = ease((1.04 - z) / 0.36)
            shin = ease((0.582 - z) / 0.16)
            foot = ease((0.17 - z) / 0.077)
            tail = ease((-0.54 - x) / 0.23) * ease((z - 0.65) / 0.18)
            weights = {
                leg: load * (1 - shin) * (1 - tail),
                leg + ".Lower": load * shin * (1 - foot),
                leg + ".Foot": foot,
                "Tail": tail,
                "Root": (1 - load) * (1 - tail),
            }
        for name, w in weights.items():
            if w > 0:
                groups[name].add([v.index], w, "REPLACE")
rng = random.Random(512)
brush = portrait(rig)
horn = material("Peat antler", (0.094, 0.061, 0.043))
ridge = material("Worn ridges", (0.201, 0.144, 0.093))
black = material("Wet muzzle", (0.025, 0.017, 0.012))
amber = material("Lantern iris", (0.985, 0.75, 0.376))
moss = material("Ochre moss", (0.183, 0.115, 0.019))
lichen = material("Hanging lichen", (0.057, 0.048, 0.027))
slate = [
    material("Shale", rgb)
    for rgb in [
        (0.132, 0.119, 0.108),
        (0.208, 0.186, 0.167),
        (0.08, 0.074, 0.068),
        (0.178, 0.152, 0.11),
    ]
]


def pebble(pos, size, mat, rough=0):
    angle = rng.random() * 6

    def shape(u, v):
        a, b = 2 * pi * u, pi * (v - 0.5)
        r = 1 + rough * (
            0.092 * sin(3 * a + angle) + 0.061 * cos(5 * a) + 0.042 * cos(11 * b)
        )
        return V(pos) + V(
            (
                size[0] * cos(a) * cos(b) * r,
                size[1] * sin(a) * cos(b) * r,
                size[2] * (sin(b) + rough * 0.19 * cos(a + angle) * cos(b)),
            )
        )

    brush.grid("Split slate", shape, 14, 8, mat)


def limb(points, radius):
    a, b, c, d = map(V, points)

    def bend(t):
        s = 1 - t
        return a * s**3 + 3 * b * t * s * s + 3 * c * t * t * s + d * t**3

    def radius_at(t):
        return (
            radius
            * (1 - max(t, 0) ** 1.58)
            * (0.99 + 0.064 * sin(t * 39) + 0.04 * cos(t * 67))
        )

    brush.tube("Beam", bend, radius_at, horn, 38)
    for i in range(6):

        def grain(t):
            ang = i * pi / 3 + 0.63 * sin(t * 5)
            axis = (bend(t + 0.001) - bend(t - 0.001)).normalized()
            p = axis.cross(V((1, 0, 0))).normalized()
            return bend(t) + radius_at(t) * 0.9 * (
                cos(ang) * p + sin(ang) * axis.cross(p)
            )

        brush.tube("Fluting", grain, lambda t: radius_at(t) * 0.107, ridge, 23)
    return bend


def stack(p, w, n):
    p = V(p)
    for i in range(n):
        h = w * rng.uniform(0.26, 0.42)
        p.z += h * 0.87
        pebble(p, (w, w * 0.74, h), rng.choice(slate), 1)
        for j in range(3):
            pebble(
                p + V((rng.uniform(-0.55, 0.55) * w, -0.62 * w, 0.46 * h)),
                (w * 0.15, w * 0.12, h * 0.43),
                moss,
                1,
            )
        p += V((w * rng.uniform(-0.14, 0.14), w * rng.uniform(-0.128, 0.128), h * 0.82))
        w *= rng.uniform(0.63, 0.85)


for side in [-1, 1]:

    def pt(x, y, z):
        return V(
            (
                x,
                0.2 + y * side * (0.73 if side > 0 else 1),
                z - (0.156 if side > 0 else 0) * y,
            )
        )

    main = limb(
        [
            pt(0.611, 0.05, 2.057),
            pt(0.34, 0.413, 2.44),
            pt(-0.292, 0.755, 2.028),
            pt(-0.368, 0.87, 2.545),
        ],
        0.061,
    )
    for t, dx, dy, dz in [
        (0.185, 0.11, 0.13, 0.256),
        (0.416, -0.19, -0.09, 0.32),
        (0.69, 0.034, 0.128, 0.196),
    ]:
        a = main(t)
        v = V((dx, side * dy, dz))
        twig = limb([a, a + v * 0.4, a + v * 0.55 + V((-0.08, 0, 0.054)), a + v], 0.034)
        if t > 0.3:
            stack(twig(0.73), 0.065, 3)
    for t in [0.28, 0.535, 0.789]:
        p = main(t)
        stack(p + V((0, 0, 0.017)), 0.106 if t == 0.535 else 0.076, rng.randint(3, 5))
        for i in range(13):
            root = p + V((rng.uniform(-0.033, 0.033), rng.uniform(-0.025, 0.025), 0.01))
            drop = rng.uniform(0.076, 0.31)
            brush.tube(
                "Beard moss",
                lambda u: root
                + V((0.013 * sin(8 * u + i), 0.006 * sin(12 * u), -drop * u)),
                lambda u: 0.006 * (1 - u),
                lichen if i % 4 else moss,
                10,
            )
    for i in range(16):
        p = main(rng.random() * 0.87)
        pebble(p + V((0, -0.024, 0.024)), (0.026, 0.018, 0.017), moss, 1)
brush.bone = "Root"
stack((0.151, 0.229, 1.837), 0.113, 4)
stack((-0.21, -0.15, 1.485), 0.078, 3)
brush.bone = "Head"
pebble((0.936, 0.123, 2.006), (0.041, 0.06, 0.033), black, 0.3)
for s in [-1, 1]:
    eye = V((0.764, 0.19 + s * 0.133, 2.048))
    pebble(eye - V((0.016, s * 0.051, 0.016)), (0.093, 0.073, 0.061), horn, 0.57)
    pebble(eye, (0.042, 0.027, 0.032), black)
    pebble(eye + V((0.014, s * 0.026, 0.003)), (0.02, 0.013, 0.02), amber)
    pebble(eye + V((0.018, s * 0.035, 0.005)), (0.013, 0.006, 0.004), black)
    brush.tube(
        "Brow",
        lambda t: eye + V((0.081 * (t - 0.5), s * 0.023, 0.019 + 0.018 * sin(t * pi))),
        lambda t: 0.013 * sin(t * pi),
        horn,
    )
for i in range(56):
    root = V((rng.uniform(0.71, 0.826), rng.uniform(0.094, 0.239), 1.954))
    fall = rng.uniform(0.094, 0.31)
    brush.tube(
        "Wet chin fringe",
        lambda t: root
        + V((0.012 * sin(t * 7 + i) - 0.025 * t, 0.009 * cos(7 * t + i), -fall * t)),
        lambda t: 0.008 * (1 - t),
        rng.choice([horn, lichen, ridge]),
        12,
    )
finish(body, rig, None)

# In-place combat actions. Positive pitch lowers the muzzle toward +X.
from mathutils import Quaternion
from math import radians, sqrt

scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()
pose = rig.pose.bones


def turn(name, pitch=0, yaw=0, roll=0):
    b = pose[name]
    r = b.bone.matrix_local.to_quaternion()
    delta = (
        Quaternion((0, 0, 1), radians(yaw))
        @ Quaternion((0, 1, 0), radians(pitch))
        @ Quaternion((1, 0, 0), radians(roll))
    )
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = r.inverted() @ delta @ r
    b.keyframe_insert("rotation_quaternion", frame=frame)


def stride(name, offset, sink):
    # Solve the knee on the intersection circle of the thigh and shank.
    a, k, h, _ = map(V, legs[name])
    u, v = k - a, h - k
    target = h + offset + V((0, 0, sink)) - a
    d = target.length
    axis = target.normalized()
    along = (u.length_squared - v.length_squared + d * d) / (2 * d)
    bend = V((-1 if name.startswith("Hind") else 1, 0, 0))
    normal = (bend - axis * axis.dot(bend)).normalized()
    joint = axis * along + normal * sqrt(max(0, u.length_squared - along * along))
    upper = u.rotation_difference(joint)
    lower = v.rotation_difference(target - joint)
    for suffix, q in [
        ("", upper),
        (".Lower", upper.inverted() @ lower),
        (".Foot", lower.inverted()),
    ]:
        b = pose[name + suffix]
        r = b.bone.matrix_local.to_quaternion()
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = r.inverted() @ q @ r
        b.keyframe_insert("rotation_quaternion", frame=frame)


for action, frames in [
    ("Idle", 72),
    ("Attack", 42),
    ("Hit", 15),
    ("Move", 24),
    ("Victory", 36),
    ("Yield", 30),
]:
    clip = bpy.data.actions.new(action)
    clip.use_fake_user = True
    rig.animation_data.action = clip
    for frame in range(frames + 1):
        t = frame / frames
        phase = t * 2 * pi

        def ramp(a, b):
            return ease((t - a) / (b - a))

        sink = 0
        if action == "Idle":
            turn("Neck", 2 * sin(phase), 2 * sin(phase))
            turn("Head", -2.8 * sin(phase), 4 * sin(phase * 2), 1 - cos(phase))
            turn("Tail", 0, 9 * sin(phase * 2))
        elif action == "Attack":
            # Counterturn before the long beam cuts through. The skull follows
            # through four frames later than the neck.
            ready = ramp(0, 0.4) - ramp(0.42, 0.64)
            strike = ramp(0.4, 0.62) - ramp(0.71, 1)
            sweep = ramp(0.45, 0.71) - ramp(0.72, 1)
            turn("Neck", -9 * ready + 46 * strike, -18 * ready + 39 * strike)
            turn(
                "Head",
                -4 * ready - 19 * sweep,
                -11 * ready + 43 * sweep,
                12 * ready - 44 * sweep,
            )
            turn("Tail", -11 * strike, 29 * ready - 20 * sweep)
            sink = 0.113 * strike
        elif action == "Hit":
            recoil = ramp(0, 0.21) - ramp(0.22, 1)
            lag = ramp(0.08, 0.34) - ramp(0.37, 0.94)
            turn("Neck", -16 * recoil, 13 * recoil)
            turn("Head", 11 * lag, -26 * lag, -15 * lag)
            turn("Tail", 0, -24 * lag)
            sink = 0.052 * lag
        elif action == "Move":
            sink = 0.038 + 0.03 * cos(phase * 2)
            turn("Neck", 4 * sin(phase * 2))
            turn("Head", -3 * sin(phase * 2 - 0.7), 3 * cos(phase))
            turn("Tail", 0, 21 * sin(phase))
        elif action == "Victory":
            lift = ramp(0.23, 0.56) - 0.46 * ramp(0.7, 1)
            shake = sin(phase * 3) * sin(pi * t) ** 2
            turn("Neck", 8 * ramp(0, 0.23) - 22 * lift, 8 * shake)
            turn("Head", -10 * lift, 14 * shake, 8 * shake)
            turn("Tail", 0, 25 * shake)
        else:
            drop = ramp(0.11, 0.77)
            sink = 0.235 * drop
            turn("Neck", 47 * drop - 7 * ramp(0.79, 1), -10 * drop)
            turn("Head", 32 * ramp(0.28, 0.9), -9 * drop, 23 * drop)
            turn("Tail", 14 * drop)
        root = pose["Root"]
        root.location = root.bone.matrix_local.to_quaternion().inverted() @ V(
            (0, 0, -sink)
        )
        root.keyframe_insert("location", frame=frame)
        for name in legs:
            offset = V((0, 0, 0))
            if action == "Move":
                phase_leg = phase + (pi if name in ("Fore.1", "Hind.-1") else 0)
                offset = V(
                    (-0.145 * cos(phase_leg), 0, 0.124 * max(0, sin(phase_leg)) ** 2)
                )
            stride(name, offset, sink)
rig.animation_data.action = None
for b in pose:
    b.matrix_basis.identity()
target = Path(sys.argv[-1])
if target.suffix == ".glb":
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_animation_mode="ACTIONS",
        export_frame_range=False,
        export_force_sampling=True,
        export_negative_frame="SLIDE",
    )
