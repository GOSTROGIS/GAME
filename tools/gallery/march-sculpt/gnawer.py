"""Fit the restored Shutter Gnawer to the floor and rebuild its unseen cheek."""

import bpy, sys, random
from pathlib import Path
from mathutils import Vector as V, Quaternion
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish

o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == 53508
rig = o.find_armature()
fur = bpy.data.objects["Clumped guard hair"]
brush = portrait(rig)
rng = random.Random(113)
legs = {
    "Fore.-1": [
        (0.007, -0.19, 0.29),
        (0.006, -0.257, 0.142),
        (0.101, -0.353, 0.048),
        (0.186, -0.406, 0.011),
    ],
    "Fore.1": [
        (0.213, -0.037, 0.273),
        (0.249, -0.025, 0.131),
        (0.334, -0.097, 0.041),
        (0.432, -0.154, 0.011),
    ],
    "Hind.-1": [
        (-0.234, 0.026, 0.269),
        (-0.333, 0.015, 0.114),
        (-0.289, -0.01, 0.052),
        (-0.176, -0.057, 0.012),
    ],
    "Hind.1": [
        (-0.072, 0.225, 0.277),
        (-0.103, 0.308, 0.129),
        (-0.027, 0.28, 0.039),
        (0.071, 0.222, 0.011),
    ],
}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for name, chain in legs.items():
    for i, suffix in enumerate(["", ".Lower", ".Foot"]):
        b = bones[name + suffix]
        b.use_connect = False
        b.head, b.tail = chain[i : i + 2]
bones["Head"].head = (0.154, -0.18, 0.359)
bones["Head"].tail = (0.394, -0.361, 0.341)
bones["Tail whip"].head = (-0.17, -0.22, 0.037)
bones["Tail whip"].tail = (-0.22, -0.30, 0.012)
bpy.ops.object.mode_set(mode="OBJECT")


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


for obj in [o, fur]:
    groups = obj.vertex_groups
    for v in obj.data.vertices:
        x, y, z = v.co
        names = [groups[g.group].name for g in v.groups if g.weight > 0.1]
        if obj == fur and any(n.startswith("Tail ") for n in names):
            # Curl the last two tail sections across the floor.
            v.co.z = 0.019 + 0.017 * (z + 0.1) + max(0, z - 0.017) * 0.88
            if z < 0.014:
                v.co.y += 0.83 * (z - 0.014)
            continue
        # Narrow the far side beneath the shutter boards.
        v.co.y -= (
            0.123
            * smooth((y + 0.134) / 0.35)
            * smooth((x + 0.224) / 0.466)
            * smooth((z - 0.084) / 0.237)
        )
        u = x * 0.76 - y * 0.65
        head = smooth((u - 0.205) / 0.147) * smooth((z - 0.159) / 0.113)
        if head > 0.001:
            v.co.y -= 0.061 * head * smooth((y + 0.32) / 0.213)
        if z < 0.286:
            name = ("Fore." if u > 0.045 else "Hind.") + (
                "1" if x * 0.65 + y * 0.76 > -0.087 else "-1"
            )
            if obj == o and z < 0.168:
                v.co = v.co.lerp(V(legs[name][1]), 0.96 * smooth((0.168 - z) / 0.155))
                v.co.z += 0.034 * smooth((0.168 - z) / 0.168)
            leg = smooth((0.289 - z) / 0.117)
            lower = smooth((0.182 - z) / 0.102)
            foot = smooth((0.084 - z) / 0.058)
            weights = {
                "Root": 1 - leg,
                name: leg * (1 - lower),
                name + ".Lower": leg * lower * (1 - foot),
                name + ".Foot": leg * foot,
            }
        else:
            weights = {"Root": 1}
        if head > 0.001:
            weights = {key: w * (1 - head) for key, w in weights.items()}
            weights.update({"Head": head})
        if (
            z > 0.342
            and not head
            and not any(n.startswith(("Tail", "Fore.", "Hind.")) for n in names)
        ):
            continue
        for i in [g.group for g in v.groups]:
            groups[i].remove([v.index])
        for key, w in weights.items():
            if w > 0:
                groups[key].add([v.index], w, "REPLACE")

pink = material("Russet skin", (0.209, 0.078, 0.048))
umber = material("Burnt umber", (0.084, 0.038, 0.023))
brown = material("Grizzled guard", (0.138, 0.082, 0.061))
coal = material("Brown black", (0.027, 0.012, 0.01))
ivory = material("Worn horn", (0.418, 0.256, 0.137))
eye = material("Wet pupil", (0.005, 0.002, 0.001))
glint = material("Sky", (0.86, 0.77, 0.66))


def bead(c, r, m):
    def pos(u, v):
        a, b = u * 2 * pi, (v - 0.5) * pi
        return V(c) + V((cos(a) * cos(b) * r[0], sin(a) * cos(b) * r[1], sin(b) * r[2]))

    brush.grid("Organic", pos, 16, 12, m)


def taper(a, b, r, m):
    brush.tube("Bristle", lambda t: a.lerp(b, t), lambda t: r * (1 - 0.98 * t), m, 6)


for name, chain in legs.items():
    a, k, h, toe = map(V, chain)
    brush.bone = name
    brush.tube(
        "Haunch",
        lambda t: a.lerp(k, t),
        lambda t: (0.032 + 0.034 * sin(pi * t)) * (1.15 if "Hind" in name else 0.77),
        umber,
    )
    for j in range(112):
        t = rng.uniform(0.03, 0.82)
        ang = rng.random() * pi * 2
        radius = (0.032 + 0.034 * sin(pi * t)) * (1.15 if "Hind" in name else 0.77)
        p = a.lerp(k, t) + radius * V((cos(ang), sin(ang), 0))
        taper(
            p,
            p + V((-0.021, -0.011, -rng.uniform(0.032, 0.082))),
            0.011,
            rng.choice([coal, umber, brown]),
        )
    brush.bone = name + ".Lower"
    bead(k, (0.037, 0.037, 0.036), umber)
    brush.tube(
        "Hock",
        lambda t: k.lerp(h, t),
        lambda t: 0.032 - 0.014 * t + 0.002 * sin(t * 37),
        pink,
    )
    brush.bone = name + ".Foot"
    bead(h, (0.034, 0.026, 0.019), pink)
    for j in range(-2, 3):
        tip = toe + V((j * 0.009 - 0.009 * abs(j), j * 0.024, 0.002))
        brush.tube(
            "Digit",
            lambda t: h.lerp(tip, t) + V((0, 0, 0.012 * sin(pi * t))),
            lambda t: 0.0095 - 0.005 * t + 0.0012 * sin(11 * t),
            pink,
            16,
        )
        taper(tip, tip + V((0.021, -0.013, -0.011)), 0.005, ivory)

brush.bone = "Head"
for s in [-1, 1]:
    c = V((0.269 + 0.047 * s, -0.219 + 0.089 * s, 0.387))
    bead(c, (0.042, 0.039, 0.039), umber)
    p = c + V((0.019 + 0.014 * s, 0.026 * s - 0.009, 0.012))
    bead(p, (0.019, 0.018, 0.019), eye)
    bead(p + V((0.01, 0.009 * s - 0.003, 0.013)), (0.004, 0.004, 0.004), glint)
    for j in range(86):
        a = rng.uniform(-pi, pi)
        start = c + V((cos(a) * 0.037, sin(a) * 0.033, rng.uniform(-0.061, 0.041)))
        taper(
            start,
            start + V((-0.069, rng.uniform(0.003, 0.05), rng.uniform(-0.04, 0.031))),
            0.005,
            rng.choice([coal, brown, umber]),
        )
    for j in range(12):
        start = V(
            (0.36 + 0.034 * s, -0.33 + 0.034 * s, 0.323 + rng.uniform(-0.022, 0.022))
        )
        brush.tube(
            "Whisker",
            lambda t: start
            + V((0.142 * t, 0.147 * t * s, 0.019 * sin(pi * t) + 0.009 * t * (j - 6))),
            lambda t: 0.0011 * (1 - t),
            ivory,
            13,
        )
finish(o, rig, None)

# Aim down the line between the snout and shoulder girdle in the source pose.
forward = V((0.79, -0.613, 0)).normalized()
right = V((-forward.y, forward.x, 0))
up = V((0, 0, 1))
pose = rig.pose.bones
scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()


def key(name, q, shift=V((0, 0, 0))):
    b = pose[name]
    r = b.bone.matrix_local.to_quaternion()
    b.rotation_mode = "QUATERNION"
    b.rotation_quaternion = r.inverted() @ q @ r
    b.location = r.inverted() @ shift
    b.keyframe_insert("rotation_quaternion", frame=frame)
    b.keyframe_insert("location", frame=frame)


def step(name, offset):
    a, k, h, _ = map(V, legs[name])
    arm = k - a
    shin = h - k
    axis = h + offset - a
    unit = axis.normalized()
    normal = arm - arm.dot(unit) * unit
    if normal.length < 0.001:
        normal = unit.orthogonal()
    d = (arm.length_squared - shin.length_squared + axis.length_squared) / (
        2 * axis.length
    )
    elbow = unit * d + normal.normalized() * max(0, arm.length_squared - d * d) ** 0.5
    top = arm.rotation_difference(elbow)
    lower = shin.rotation_difference(axis - elbow)
    key(name, top)
    key(name + ".Lower", top.inverted() @ lower)
    key(name + ".Foot", lower.inverted())


for label, length in [
    ("Idle", 60),
    ("Move", 16),
    ("Attack", 26),
    ("Hit", 12),
    ("Victory", 36),
    ("Yield", 30),
]:
    clip = bpy.data.actions.new(label)
    rig.animation_data.action = clip
    clip.use_fake_user = True
    for frame in range(length + 1):
        t = frame / length
        p = 2 * pi * t

        def ramp(a, b):
            return smooth((t - a) / (b - a))

        moving = label == "Move"
        coil = ramp(0, 0.29) - ramp(0.29, 0.46) if label == "Attack" else 0
        spring = ramp(0.265, 0.52) - ramp(0.57, 0.996) if label == "Attack" else 0
        snap = ramp(0.41, 0.56) - ramp(0.6, 0.84) if label == "Attack" else 0
        hit = ramp(0, 0.25) - ramp(0.26, 1) if label == "Hit" else 0
        drop = ramp(0.13, 0.85) if label == "Yield" else 0
        lift = ramp(0.12, 0.43) - 0.33 * ramp(0.61, 0.94) if label == "Victory" else 0
        sniff = 0.023 * sin(4 * p) * sin(p) ** 2 * (1 - drop)
        sink = 0.046 * coil + 0.024 * hit + 0.091 * drop + 0.013 * sin(p) ** 2 * moving
        travel = 0.149 * spring - 0.055 * coil - 0.052 * hit
        shift = forward * travel - up * sink
        key("Root", Quaternion(), shift)
        key(
            "Head",
            Quaternion(up, 0.11 * sin(p) * (1 - drop) + 0.23 * hit - 0.24 * drop)
            @ Quaternion(
                right,
                sniff
                - 0.29 * spring
                + 0.55 * snap
                - 0.35 * lift
                + 0.31 * drop
                + 0.18 * coil,
            ),
        )
        key("Neck", Quaternion(right, 0.028 * sin(p) + 0.09 * spring - 0.09 * hit))
        for i, name in enumerate(["Tail base", "Tail curl", "Tail whip"]):
            lag = i * 0.68
            sway = (sin(p * 2 - lag) + sin(lag)) * (0.072 + 0.084 * moving) * (1 - drop)
            key(
                name,
                Quaternion(up, sway + 0.16 * coil - 0.21 * spring),
                up * sink * (0.65 if i == 0 else 0.35 if i == 1 else 0),
            )
        for s in [-1, 1]:
            key(
                f"Shingle bank.{s}",
                Quaternion(
                    forward, s * (0.024 * sin(p * 2) + 0.104 * coil + 0.055 * hit)
                ),
            )
        for name in legs:
            fore = name.startswith("Fore")
            phase = p + (pi if name in ["Fore.1", "Hind.-1"] else 0)
            offset = forward * (
                -0.056 * cos(phase) * moving + travel * (1.09 if fore else 0.83)
            )
            offset += up * (
                0.063 * max(0, sin(phase)) ** 2 * moving
                + (0.072 * spring + 0.062 * lift if fore else 0)
            )
            step(name, offset - shift)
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
    )
