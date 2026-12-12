"""Rooftile Lurker. Refit the inverted rig and lift two distinct roof scales."""

from pathlib import Path
import bpy, sys, random
from math import sin, cos, pi
from mathutils import Vector as V, Quaternion

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv

src = Path(bpy.data.filepath)
o = bpy.data.objects["geometry_0"]
assert len(o.data.vertices) == 30390
rig = o.find_armature()
brush = portrait(rig)
rng = random.Random(552)
concept = paint("Terracotta", src.parent / "march-concepts/rooftile_lurker.webp")
clay = material("Fired edge", (0.237, 0.065, 0.028))
soot = material("Kiln shadow", (0.043, 0.017, 0.011))
scales = material("Granite scales", (0.123, 0.082, 0.056))
sand = material("Weathered grit", (0.249, 0.158, 0.086))
pitch = material("Black glass", (0.009, 0.004, 0.001))
gold = material("Iris", (0.763, 0.326, 0.028))
ivory = material("Sky", (0.8, 0.718, 0.5))
up = V((0, 0, 1))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def fit(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


fit("Neck", (-0.084, -0.02, 0.291), (-0.192, -0.062, 0.217))
fit("Head", (-0.192, -0.062, 0.217), (-0.328, -0.112, 0.143))
fit("Tail", (0.145, 0.018, 0.323), (0.218, -0.023, 0.43))
fit("Hook", (0.218, -0.023, 0.43), (0.201, -0.049, 0.553), "Tail")
legs = {}
for s in [-1, 1]:
    for fore in (True, False):
        name = ("Fore." if fore else "Hind.") + str(s)
        offset = 0.056 if s > 0 else 0
        if fore:
            chain = [
                (-0.103, -0.034 + s * 0.079, 0.243),
                (0.016 - offset, -0.036 + s * 0.18, 0.213),
                (-0.078 - offset, -0.054 + s * 0.208, 0.041),
                (-0.15 - offset, -0.048 + s * 0.218, 0.01),
            ]
        else:
            chain = [
                (0.138, s * 0.068, 0.268),
                (0.095 + offset, 0.029 + s * 0.158, 0.195),
                (0.25 - offset, 0.055 + s * 0.179, 0.043),
                (0.28 - offset, 0.086 + s * 0.193, 0.012),
            ]
        legs[name] = list(map(V, chain))
        for j, suffix in enumerate(["", ".Lower", ".Foot"]):
            fit(name + suffix, *chain[j : j + 2])
for s in [-1, 1]:
    fit(
        "Alarm." + str(s),
        (-0.082, s * 0.047, 0.424),
        (0.039, s * 0.068, 0.475),
        "Dorsal detail",
    )
bpy.ops.object.mode_set(mode="OBJECT")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


o.vertex_groups.new(name="Hook")
for g in o.vertex_groups:
    g.remove(list(range(len(o.data.vertices))))
for v in o.data.vertices:
    x, y, z = v.co
    # Draw the fused limbs into the belly before building the four crouched legs.
    axis = 0.26 * x - 0.018
    spread = 0.139 - 0.076 * ease((-x - 0.107) / 0.164)
    if x < -0.309 and z < 0.158:
        v.co.z += ease((0.16 - z) / 0.038) * (0.173 - z)
        v.co.x += 0.013
    if z < 0.25 and x > -0.213:
        f = ease((0.25 - z) / 0.11) * ease((x + 0.213) / 0.053)
        v.co.z += f * (0.219 - z) * 0.925
        v.co.y += (axis - y) * 0.61 * f
    if z < 0.42 and abs(v.co.y - axis) > spread:
        d = v.co.y - axis
        v.co.y = axis + (1 if d > 0 else -1) * (spread + 0.22 * (abs(d) - spread))
    if z < 0.341 and x > 0.171:
        v.co.x -= ease((0.341 - z) / 0.125) * max(0, x - 0.171) * 0.56
    head = ease((-x - 0.113) / 0.118)
    tail = ease((x - 0.125) / 0.096) * ease((z - 0.307) / 0.103)
    hook = ease((z - 0.387) / 0.11) * ease((x - 0.093) / 0.042)
    tail = max(tail, hook)
    for name, w in [
        ("Head", head),
        ("Root", 1 - head - tail),
        ("Tail", tail - hook),
        ("Hook", hook),
    ]:
        if w > 0:
            o.vertex_groups[name].add([v.index], w, "REPLACE")


def pebble(p, r, m, n=10):
    def pt(t, v):
        a, b = 2 * pi * t, pi * (v - 0.5)
        return p + V((r[0] * cos(a) * cos(b), r[1] * sin(a) * cos(b), r[2] * sin(b)))

    brush.grid("Scale", pt, n, n // 2, m)


for name, (a, k, h, p) in legs.items():
    s = 1 if k.y > 0 else -1
    fore = name.startswith("Fore")
    for j, (start, end) in enumerate([(a, k), (k, h)]):
        brush.bone = name + (".Lower" if j else "")

        def shaft(t):
            return start.lerp(end, t) + V(
                (0, s * 0.021 * sin(t * pi), 0.009 * sin(t * pi))
            )

        def girth(t):
            return (
                0.024 + 0.007 * sin(t * pi) - 0.011 * t
                if j
                else 0.029 + 0.008 * sin(t * pi)
            ) * (1 if fore else 1.13)

        axis = (end - start).normalized()
        normal = axis.cross(up).normalized()
        across = axis.cross(normal)

        def hide(u, v):
            return shaft(u) + girth(u) * (
                normal * cos(v * 2 * pi) + across * sin(v * 2 * pi)
            )

        limb = brush.grid("Scaled limb", hide, 28, 18, concept)
        uv(
            limb,
            lambda i: (
                0.408 + 0.127 * (i % 29) / 28,
                0.499 - 0.052 * (i // 29) / 18 - 0.048 * (i % 29) / 28,
            ),
        )
        for i in range(46):
            t = rng.random()
            axis = (end - start).normalized()
            u = axis.orthogonal().normalized()
            angle = rng.random() * 2 * pi
            point = shaft(t) + girth(t) * 0.965 * (
                u * cos(angle) + axis.cross(u) * sin(angle)
            )
            pebble(point, (0.005, 0.004, 0.004), rng.choice([sand, soot, scales]), 6)
        pebble(start, (0.033, 0.032, 0.031), scales, 14)
        for angle in range(12):
            b = angle * pi / 6
            pebble(
                start + 0.03 * (cos(b) * normal + sin(b) * across),
                (0.007, 0.008, 0.007),
                sand if angle % 3 else soot,
                8,
            )
    brush.bone = name + ".Foot"
    pebble(h, (0.024, 0.022, 0.016), scales, 14)
    for i in range(-2, 3):
        tip = p + V((0.009 * abs(i), 0.022 * i, 0.002))
        brush.tube(
            "Toe",
            lambda t: h.lerp(tip, t) + V((0, 0, 0.009 * sin(t * pi))),
            lambda t: 0.008 - 0.004 * t + 0.0015 * sin(12 * t),
            scales,
            16,
        )
        brush.tube(
            "Claw",
            lambda t: tip
            + V(((-0.013 if fore else 0.009) * t, 0.005 * i * t, -0.011 * t * t)),
            lambda t: 0.004 * (1 - t),
            soot,
            8,
        )

# Curved overlapping pantiles, each with a return lip, chipped free edge
# and a dark underside visible during the paired warning lift.
for row, x in enumerate([0.061, -0.012, -0.085, -0.158]):
    for col in range(-2, 3):
        if row == 0 and col == 0:
            continue
        alarm = row == 2 and abs(col) == 1
        brush.bone = (
            ("Alarm." + str(col))
            if alarm
            else ("Neck" if row == 3 else "Dorsal detail")
        )
        shift = rng.uniform(-0.012, 0.012)

        def surface(u, v, below=0):
            X = x + shift + 0.139 * u + 0.004 * cos(23 * v) * u**6
            a = (col + v - 0.5) * 0.455
            top = 0.474 - 2.72 * (X - 0.008) ** 2 + u * 0.031
            w = 0.184 - 0.58 * X**2
            crest = (
                0.009 * sin(v * pi)
                + 0.003 * sin(v * 6 * pi)
                + 0.002 * sin(16 * u + col)
            )
            return V(
                (
                    X,
                    0.17 * X - 0.016 + (w + crest) * sin(a),
                    top
                    - (0.181 + u * 0.019) * (1 - cos(a))
                    + crest * cos(a)
                    - 0.012 * below,
                )
            )

        panel = brush.grid("Kiln scale", surface, 20, 14, concept)
        U = 0.41 + 0.028 * col + rng.uniform(-0.026, 0.033)
        Z = 0.634 + 0.014 * row + rng.uniform(-0.031, 0.043)
        uv(panel, lambda i: (U + 0.112 * (i % 21) / 20, Z + 0.057 * (i // 21) / 14))
        brush.grid("Underside", lambda u, v: surface(u, 1 - v, 1), 20, 14, soot)
        for s in [0, 1]:
            brush.grid("Channel", lambda u, v: surface(u, s, v), 20, 3, clay)
            brush.grid("Tile end", lambda u, v: surface(s, u, v), 14, 3, clay)
            brush.tube("Worn ridge", lambda t: surface(t, s), lambda t: 0.003, sand, 20)
        for j in range(10):
            p = surface(rng.uniform(0.43, 0.993), rng.random())
            pebble(p, (0.004, 0.003, 0.002), rng.choice([soot, sand, clay]), 6)

brush.bone = "Head"
for side in [-1, 1]:
    c = V((-0.267, -0.089 + 0.071 * side, 0.216))
    pebble(c, (0.023, 0.015, 0.021), soot, 16)
    pebble(c + V((-0.006, side * 0.011, 0.001)), (0.013, 0.007, 0.012), gold, 16)
    pebble(c + V((-0.009, side * 0.018, 0.001)), (0.003, 0.003, 0.009), pitch)
    pebble(c + V((-0.013, side * 0.02, 0.005)), (0.002, 0.002, 0.002), ivory)
    brush.tube(
        "Brow",
        lambda t: c
        + V((-0.032 + 0.071 * t, side * 0.009, 0.01 + 0.012 * sin(pi * t) + 0.01 * t)),
        lambda t: 0.007 * sin(pi * t),
        scales,
        18,
    )
    brush.tube(
        "Tongue",
        lambda t: V(
            (
                -0.311 - t * 0.074,
                -0.122 - side * 0.017 * t**3,
                0.163 - 0.038 * sin(t * 2.25),
            )
        ),
        lambda t: 0.0048 * (1 - 0.93 * t),
        material("Tongue", (0.231, 0.046, 0.029)),
        18,
    )
# Carry the hooked silhouette into profile with small dorsal spurs.
brush.bone = "Hook"
for i in range(13):
    p = (
        max(
            (
                v.co.copy()
                for v in o.data.vertices
                if abs(v.co.x - (0.148 + 0.011 * i)) < 0.008
            ),
            key=lambda v: v.z,
        )
        - up * 0.005
    )
    brush.tube(
        "Tail ridge",
        lambda t: p + V((0.012 * t, 0, 0.012 * t)),
        lambda t: 0.007 * (1 - t),
        clay,
        7,
    )
finish(o, rig, None)

from stride import record, plant


def key(name, q, shift=V((0, 0, 0))):
    record(rig.pose.bones, frame, name, q, shift)


scene = bpy.context.scene
scene.render.fps = 24
rig.animation_data_create()
forward = V((-1, -0.28, 0)).normalized()
across = forward.cross(up)
for action, count in [
    ("Idle", 72),
    ("Move", 18),
    ("Attack", 38),
    ("Hit", 13),
    ("Victory", 36),
    ("Yield", 30),
]:
    clip = bpy.data.actions.new(action)
    clip.use_fake_user = True
    rig.animation_data.action = clip
    for frame in range(count + 1):
        t = frame / count
        p = t * 2 * pi

        def ramp(a, b):
            return ease((t - a) / (b - a))

        ready = ramp(0.04, 0.31) - ramp(0.43, 0.55) if action == "Attack" else 0
        slide = ramp(0.41, 0.648) - ramp(0.724, 1) if action == "Attack" else 0
        land = ramp(0.55, 0.71) - ramp(0.72, 0.93) if action == "Attack" else 0
        recoil = ramp(0, 0.25) - ramp(0.29, 1) if action == "Hit" else 0
        lift = ramp(0.06, 0.49) - 0.33 * ramp(0.51, 1) if action == "Victory" else 0
        fall = ramp(0.14, 0.8) if action == "Yield" else 0
        walk = action == "Move"
        breathe = sin(p) if action == "Idle" else 0
        sway = sin(p) * walk
        shift = forward * (0.117 * slide - 0.036 * ready - 0.044 * recoil) + up * (
            -0.026
            + 0.007 * breathe
            - 0.042 * ready
            + 0.059 * slide
            - 0.102 * land
            - 0.067 * fall
            + 0.019 * lift
            - 0.014 * sway * sway
        )
        key("Root", Quaternion(), shift)
        # The paired channels rise separately and drop before the skid.
        for s in [-1, 1]:
            lag = 0.049 * (1 + s)
            warn = (
                ramp(0.027 + lag, 0.24 + lag) - ramp(0.397 + lag, 0.54 + lag)
                if action == "Attack"
                else 0
            )
            key(
                "Alarm." + str(s),
                Quaternion(
                    (0, 1, -0.29 * s),
                    -warn * (0.94 + 0.049 * sin(7 * p)) - 0.22 * lift - 0.15 * recoil,
                ),
            )
        key("Neck", Quaternion(up, 0.061 * breathe + 0.062 * sway - 0.123 * recoil))
        key(
            "Head",
            Quaternion(
                across,
                0.073 * breathe
                + 0.26 * ready
                - 0.23 * slide
                + 0.31 * land
                + 0.29 * recoil
                + 0.386 * lift
                - 0.127 * fall,
            ),
        )
        key(
            "Tail",
            Quaternion(
                up, 0.147 * breathe + 0.273 * sway + 0.44 * recoil - 0.41 * slide
            ),
        )
        key(
            "Hook",
            Quaternion(
                across,
                0.113 * sin(2 * p) * (1 - fall)
                + 0.34 * ready
                - 0.51 * land
                + 0.38 * lift
                - 0.48 * fall,
            ),
        )
        for name in legs:
            phase = p + (pi if name in ["Fore.1", "Hind.-1"] else 0)
            height = 0.056 * max(0, sin(phase)) ** 2 * walk
            foot = forward * (-0.063 * cos(phase) * walk + 0.119 * slide) + up * (
                height + 0.066 * slide * (1 - land)
            )
            plant(legs, key, name, foot - shift)
    rig.animation_data.action = None
for b in rig.pose.bones:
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
