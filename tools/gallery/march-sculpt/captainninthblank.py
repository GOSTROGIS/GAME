"""Captain of the Ninth Blank. The erased regiment, Graven March.
Blender 4.3.2 -- captainninthblank.py -- captain_ninth_blank/model.glb
"""

import bpy, sys
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(91139)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Captain of the Ninth Blank", bpy.data.armatures.new("Muster of absences")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.003))
chest = V((0, 0.004, 1.205))
head = V((0, -0.012, 1.865))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.184 * s, 0.005, 1.039))
    k = V((0.211 * s, -0.069 + 0.061 * s, 0.566))
    h = V((0.284 * s, 0.02 + 0.142 * s, 0.117))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + F * 0.16, f"Shin.{s}")
    a = V((0.27 * s, 0, 1.685))
    k = V((0.368 * s, -0.042, 1.343))
    h = V((0.431 * s, -0.278, 1.087))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + F * 0.13, "Root")
anchor = V((0.119, 0.176, 1.508))
joint("Muster", anchor, anchor + 0.48 * Z, "Chest")
for i in range(4):
    c = V((0.388, 0.236, 2.32 - 0.188 * i))
    joint(f"Cloth.{i}", c, c - Z * 0.183, "Muster" if not i else f"Cloth.{i-1}")
for i in range(9):
    q = V((0, 0.034, 1.52))
    joint(f"Writ.{i}", q, q + F * 0.079, "Root")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


iron = mesh.front = surface(
    "Scoured iron", (0.109, 0.102, 0.099), 0.72, 0.45, cloth="iron"
)
dark = surface("Mail in shadow", (0.021, 0.017, 0.016), 0.43, 0.595)
glaze = surface("Night bluing", (0.028, 0.031, 0.042), 0.71, 0.264)
rim = surface("Bright wear", (0.401, 0.355, 0.308), 0.76, 0.306)
russet = surface("Seal bronze", (0.244, 0.107, 0.055), 0.74, 0.423)
gold = surface("Tarnished pearls", (0.51, 0.305, 0.139), 0.66, 0.34)
braid = surface("Parchment", (0.703, 0.564, 0.393), 0.02, 0.732, cloth="linen")
cloth = surface(
    "Undyed funeral linen", (0.414, 0.363, 0.292), 0.01, 0.86, cloth="linen"
)
fray = surface("Thread ends", (0.529, 0.472, 0.367), 0.08, 0.703)
trim = surface("Unpicked scarlet", (0.187, 0.026, 0.017), 0.26, 0.51)
ash = surface("Missing salute", (0.019, 0.006, 0.008), 0.36, 0.43)
edge = surface("Red afterimage", (0.601, 0.065, 0.024), 0.05, 0.51, 0.471)
order = surface("Words of fire", (0.991, 0.536, 0.168), 0.05, 0.281, 1.173)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def band(fn, width, w, m, n=26):
    grid(
        n,
        6,
        lambda t, v: (fn(t) + (v - 0.5) * width(t), w(t) if callable(w) else w, (v, t)),
        m,
    )
    for s in sides:
        line(lambda t: fn(t) + width(t) * s * 0.476, 0.0016, w, fray, n, 4)


def shell(c, rows, w, m, n=20, k=36):
    def at(t, a):
        z, xr, yr, dy = profile(rows, t)
        return c + V((xr * sin(a), dy - yr * cos(a), z))

    grid(n, k, lambda t, v: (at(t, tau * v), w, (v, t)), m)
    return at


# Two independent surfaces, separated by black air at the lower ribs.
torso = group("Chest")
hip = group("Root")


def gorget(t, a):
    z, r, d, b = profile(
        [
            (1.239, 0.084, 0.086, 0.024),
            (1.35, 0.145, 0.123, 0.035),
            (1.532, 0.195, 0.159, 0.074),
            (1.681, 0.235, 0.165, 0.085),
            (1.743, 0.209, 0.124, 0.071),
            (1.808, 0.097, 0.088, 0.008),
        ],
        t,
    )
    facing = max(0, cos(a))
    ridge = 0.011 * abs(sin(6 * a)) * sin(pi * t)
    return V(
        (
            sin(a) * (r + ridge),
            -d * cos(a) - b * facing**8 + 0.018 * sin(pi * t),
            z - 0.05 * sin(a) ** 2 * t**5,
        )
    )


for s in sides:
    for i in range(6):
        fn = lambda t, v: gorget(t, s * (i + 0.018 + 0.964 * v) * pi / 6)
        grid(
            26,
            10,
            lambda t, v: (fn(t, v), torso, ((i + v) * 0.234, t)),
            iron if i % 3 != 2 else glaze,
            s < 0,
        )
        line(lambda t: fn(t, 0), 0.0047, torso, russet, 24)
        line(lambda t: fn(t, 0.968), 0.0021, torso, rim, 24, 4)
        studs(lambda t: fn(0.047 + 0.889 * t, 0.098), torso, 8, 0.005)
    for t in (0.023, 0.935):
        line(lambda v: gorget(t, s * pi * v), 0.009, torso, russet, 30)
    # Crucible rail and detached hip cup leave the hourglass waist open.
    fn = lambda t: V(
        (
            s * (0.142 + 0.087 * cos(pi * t) - 0.06 * sin(pi * t)),
            0.025 + 0.052 * sin(pi * t),
            1.049 + 0.242 * t,
        )
    )
    line(fn, 0.021, lambda t: mix("Root", "Chest", ease(t)), iron)
    line(
        lambda t: fn(t) + 0.021 * F, 0.003, lambda t: mix("Root", "Chest", ease(t)), rim
    )
    a = legs[s][0]
    cap = shell(
        a,
        [
            (-0.078, 0.049, 0.076, 0),
            (-0.021, 0.105, 0.119, 0),
            (0.044, 0.093, 0.113, 0),
            (0.102, 0.031, 0.042, 0),
            (0.11, 0.0001, 0.0001, 0),
        ],
        hip,
        iron,
        13,
        24,
    )
    for v in (0.31, 0.47):
        line(lambda t: cap(v, t * tau), 0.006, hip, russet, 26)
    studs(lambda t: cap(0.39, t * tau), hip, 11, 0.0056)
# Central empty seal on the projecting breastplate.
for i in range(9):
    a = (i - 4) * 0.011
    c = V((a, -0.239 + 0.021 * abs(i - 4) / 4, 1.646 - 0.007 * abs(i - 4)))
    line(lambda t: c + (t - 0.5) * 0.046 * Z, 0.0036, torso, gold, 3, 5)
neck = shell(
    V((0, 0, 1.783)),
    [(0, 0.082, 0.066, 0), (0.063, 0.058, 0.058, 0), (0.12, 0.081, 0.082, 0)],
    torso,
    dark,
    9,
    24,
)
for i in range(6):
    line(
        lambda t: neck(0.06 + 0.147 * i, t * tau),
        0.006,
        torso,
        russet if i == 3 else iron,
        26,
    )

# The face has been struck from its own visor. Nine blank recesses carry the count.
mask = group("Head")
visor = shell(
    head,
    [
        (-0.036, 0.059, 0.061, 0),
        (0.004, 0.082, 0.091, -0.011),
        (0.089, 0.093, 0.103, -0.014),
        (0.16, 0.098, 0.106, 0.001),
        (0.211, 0.095, 0.102, 0.002),
        (0.253, 0.071, 0.084, 0.005),
        (0.275, 0.009, 0.012, 0.008),
        (0.276, 0.0001, 0.0001, 0.008),
    ],
    mask,
    iron,
    32,
    50,
)
for i in range(-4, 5):
    a = i * 0.218
    face = lambda t, v: visor(0.143 + 0.292 * t, a + 0.158 * (v - 0.5)) + 0.004 * V(
        (sin(a), -cos(a), 0)
    )
    grid(12, 5, lambda t, v: (face(t, v), mask, (v, t)), glaze if i % 2 else dark)
    line(lambda t: face(t, 0), 0.0025, mask, russet, 9, 5)
    line(lambda t: face(t, 0.915), 0.001, mask, rim, 9, 4)
    stud(face(0.11, 0.5) + 0.001 * F, 0.0043, mask, gold)
    stud(face(0.861, 0.5) + 0.001 * F, 0.0035, mask, gold)
for s in sides:
    brow = lambda t: visor(
        0.462 + 0.112 * sin(pi * 0.875 * t), s * 1.693 * t
    ) + 0.005 * V((s * sin(1.693 * t), -cos(1.693 * t), 0))
    line(brow, 0.009, mask, russet, 24)
    line(lambda t: brow(t) + 0.008 * Z, 0.003, mask, gold, 24)
    line(
        lambda t: visor(0.438 + 0.09 * sin(pi * 0.875 * t), s * 1.49 * t),
        0.008,
        mask,
        dark,
        24,
    )
    studs(lambda t: brow(0.08 + 0.862 * t), mask, 8, 0.0039, rim)
    c = head + X * s * 0.096 + Z * 0.134
    for r, m in [(0.047, russet), (0.038, glaze), (0.028, gold), (0.016, iron)]:
        loop(c, Y * r, Z * r, 0.005, mask, m, 22)
    stud(c, 0.011, mask, gold, 12)
    # Hinged cheek guards trail behind the blind face.
    for i in range(5):
        fn = lambda t: visor(0.397 - i * 0.063, s * (1.19 + t * 1.823))
        line(fn, 0.008, mask, iron, 15)
        line(lambda t: fn(t) - 0.007 * Z, 0.0024, mask, rim, 15)
        stud(fn(0.087), 0.005, mask, russet)
    for i in range(4):
        line(
            lambda t: visor(0.493 + 0.419 * t, s * i * 0.686),
            0.0035,
            mask,
            rim if i == 0 else russet,
            19,
        )
for t in [0.112, 0.502, 0.79]:
    line(lambda u: visor(t, u * tau), 0.0043, mask, russet, 40)
stud(head + V((0, -0.119, 0.137)), 0.011, mask, gold, 12)


# Articulated canons. Raised lips alternate with inset flutes and stitched parchment.
def harness(a, b, w, r, m, stops, lined=True):
    axis = b - a
    d = axis.normalized()
    x = (X - d * X.dot(d)).normalized()
    front = d.cross(x).normalized()

    def at(t, v):
        a = tau * v
        radius = (
            profile([(value,) for value in stops], t)[0] * r * (1 + 0.046 * cos(8 * a))
        )
        return start + t * axis + radius * (cos(a) * front + sin(a) * x)

    start = a
    grid(18, 24, lambda t, v: (at(t, v), w, (2 * v, t)), m, True)
    for i in range(8):
        line(
            lambda t: at(0.048 + 0.908 * t, i / 8),
            0.0023,
            w,
            rim if i % 2 else russet,
            12,
            4,
        )
    for t in [0.071, 0.868]:
        line(lambda u: at(t, u), 0.009, w, russet, 25)
        line(lambda u: at(t + 0.033, u), 0.003, w, gold, 25)
        studs(lambda u: at(t, u), w, 9, 0.006)
    if lined:
        band(
            lambda t: at(t, 0.015) + 0.004 * front,
            lambda t: x * r * (0.61 + 0.082 * sin(pi * t)),
            w,
            braid,
        )
    return at


for s in sides:
    a, k, h = legs[s]
    upper = group(f"Thigh.{s}")
    lower = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    thigh = harness(a, k, upper, 0.076, iron, [0.65, 0.96, 1, 0.83, 0.69, 0.56])
    shin = harness(
        k, h, lower, 0.073, iron, [0.61, 1, 0.96, 0.81, 0.64, 0.54, 0.57], False
    )
    oval(k, 0.08 * X, 0.081 * Y, 0.079 * Z, dark, lower, 16, 10)
    for j in range(3):
        c = k + F * (0.063 + 0.012 * sin(j * pi / 2)) + Z * (j - 1) * 0.033
        oval(
            c,
            X * (0.076 - 0.014 * abs(j - 1)),
            0.032 * Y,
            0.029 * Z,
            iron,
            lower,
            16,
            10,
        )
        for i in sides:
            stud(c + i * 0.051 * X + 0.021 * F, 0.007, lower, gold)
    # Narrow turn shoes and separate overlapping lames over the instep.
    outward = (F + s * X * 0.191).normalized()
    across = Z.cross(outward)
    for j in range(5):
        c = h + outward * (0.029 + 0.046 * j) - Z * (0.016 + 0.014 * j)
        oval(
            c,
            across * (0.073 - 0.009 * j),
            outward * 0.078,
            Z * (0.075 - 0.012 * j),
            iron,
            foot,
            18,
            10,
        )
        line(
            lambda u: c
            + outward * 0.033
            + across * (0.067 - 0.009 * j) * cos(pi * u)
            + Z * (0.07 - 0.011 * j) * sin(pi * u),
            0.0047,
            foot,
            russet,
            15,
        )
    oval(h - 0.068 * Z, X * 0.063, Y * 0.065, Z * 0.047, dark, foot, 16, 9)
    oval(
        h + 0.094 * outward - 0.1 * Z,
        across * 0.072,
        outward * 0.174,
        Z * 0.017,
        dark,
        foot,
        20,
        10,
    )
    loop(
        h + 0.094 * outward - 0.101 * Z,
        across * 0.071,
        outward * 0.174,
        0.003,
        foot,
        russet,
        28,
    )
    # The same strip crosses the empty waist and spirals twice around the boots.
    seq = [
        gorget(0.905, -s * 0.811) + 0.043 * F + 0.029 * Z,
        gorget(0.767, -s * 1.161) + 0.028 * F,
        gorget(0.52, -s * 1.24) + 0.014 * F,
        gorget(0.206, -s * 1.014) + 0.023 * F,
        V((-0.052 * s, -0.14, 1.239)),
        V((0.055 * s, -0.155, 1.144)),
        a + F * 0.137,
        a + 0.052 * F - 0.11 * Z,
    ]
    band(
        lambda t: path(seq, t),
        lambda t: 0.043 * X + 0.019 * Z * s * sin(pi * t),
        lambda t: mix("Chest", f"Thigh.{s}", ease((t - 0.5) * 2)),
        braid,
    )
    band(
        lambda t: shin(0.17 + 0.737 * t, t * s * 1.29) + 0.003 * F,
        lambda t: Z * 0.044,
        lower,
        braid,
    )
    a, k, h = arms[s]
    arm = group(f"Arm.{s}")
    fore = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    # The regiment erased his commanding arm, leaving a charred silhouette.
    if s < 0:
        for a0, b0, w, r in ((a, k, arm, 0.073), (k, h, fore, 0.054)):
            line(
                lambda t: a0.lerp(b0, t),
                lambda t: r * (0.858 + 0.199 * cos(pi * t) + 0.144 * sin(t * tau)),
                w,
                ash,
                18,
                16,
            )
            for j in range(8):
                phase = j * tau / 8
                line(
                    lambda t: a0.lerp(b0, t)
                    + (X * sin(phase + 0.43 * t) + F * cos(phase + 0.43 * t))
                    * r
                    * (0.87 + 0.199 * cos(pi * t) + 0.145 * sin(t * tau)),
                    0.0021,
                    w,
                    edge if j in (2, 6) else trim,
                    16,
                    4,
                )
        stud(k, 0.054, fore, ash, 15)
    else:
        harness(a, k, arm, 0.068, iron, [0.9, 0.79, 0.68, 0.59, 0.57])
        harness(k, h, fore, 0.065, iron, [0.71, 0.913, 0.86, 0.72, 0.58])
        stud(k, 0.068, fore, iron, 16)
    # Layered pauldron, scored from crown to lip.
    cup = shell(
        a,
        [
            (-0.057, 0.127, 0.128, 0),
            (-0.017, 0.137, 0.141, 0),
            (0.043, 0.124, 0.131, 0),
            (0.097, 0.088, 0.101, 0),
            (0.129, 0.025, 0.042, 0),
            (0.134, 0.001, 0.001, 0),
        ],
        arm,
        iron if s > 0 else ash,
        16,
        28,
    )
    for i in range(8):
        line(
            lambda t: cup(0.09 + 0.701 * t, i * pi / 4),
            0.0038,
            arm,
            russet if s > 0 else trim,
            10,
            4,
        )
    line(lambda t: cup(0.058, t * tau), 0.008, arm, russet if s > 0 else trim, 30)
    studs(lambda t: cup(0.097, t * tau), arm, 14, 0.0063, gold if s > 0 else edge)
    palm = h + F * 0.064
    oval(palm, 0.052 * X, 0.085 * Y, 0.038 * Z, ash if s < 0 else glaze, hand, 14, 10)
    for j in range(4):
        c = palm + F * 0.041 + X * (j - 1.5) * 0.025
        extended = s < 0 and j == 3
        for i in range(3):
            nxt = c + (
                0.049 * F + 0.004 * Z
                if extended
                else 0.038 * (F * cos(0.27 + i * 1.016) - Z * sin(0.27 + i * 1.016))
            )
            line(
                lambda t: c.lerp(nxt, t),
                0.0125 - i * 0.0015,
                hand,
                ash if s < 0 else iron,
                5,
            )
            stud(c, 0.0136, hand, edge if extended else (trim if s < 0 else russet))
            c = nxt
        stud(c, 0.009, hand, edge if extended else (trim if s < 0 else glaze))
    arc(
        [
            palm,
            palm - X * s * 0.071 + 0.032 * F,
            palm - X * s * 0.042 + 0.082 * F - 0.044 * Z,
        ],
        0.02,
        hand,
        ash if s < 0 else iron,
    )

# Concave kite, yawed out from the wrist and decorated with nine vacant sockets.
shield = group("Hand.1")
grip = arms[1][2] + F * 0.117
line(lambda t: grip + (t - 0.5) * 0.24 * Z, 0.021, shield, dark)
for s in sides:
    arc(
        [
            grip + s * 0.091 * Z,
            grip + 0.072 * F + s * 0.144 * Z,
            grip + 0.108 * F + s * 0.158 * Z,
        ],
        0.016,
        shield,
        russet,
    )


def board(t, v, side=1):
    w = profile([(0.003,), (0.083,), (0.153,), (0.189,), (0.195,), (0.175,)], t)[0]
    x = v * w
    z = -0.613 + 0.927 * t + 0.055 * (1 - abs(v)) * t**6
    return grip + V(
        (x + -0.041 * z, -0.146 + 0.08 * v * v + 0.017 * abs(v) - 0.014 * side, z)
    )


for s in sides:
    for j in range(5):
        fn = lambda t, v: board(t, (j + v) * s / 5)
        grid(
            28,
            8,
            lambda t, v: (fn(t, v), shield, (v * 0.343 + j * 0.218, t)),
            iron if j != 3 else glaze,
            s < 0,
        )
        line(lambda t: fn(t, 0), 0.0037, shield, russet, 24)
        studs(lambda t: fn(t, 0.056), shield, 7, 0.006)
    grid(24, 12, lambda t, v: (board(t, s * v, -1), shield, (v, t)), dark, s > 0)
    line(lambda t: board(t, s), 0.014, shield, russet, 36)
    line(lambda t: board(t, s * 0.957) + 0.011 * F, 0.0037, shield, rim, 36)
    line(lambda t: board(1, s * t), 0.014, shield, russet, 21)
    line(
        lambda t: board(0.875 - 0.215 * t, s * t) + 0.007 * F, 0.008, shield, russet, 22
    )
    studs(lambda t: board(0.024 + 0.952 * t, s) + 0.011 * F, shield, 13, 0.0071)
for j in range(9):
    c = board(0.337 + j * 0.055, 0) + 0.014 * F
    loop(c, X * 0.017, Z * 0.014, 0.0034, shield, gold, 11, 4)
    oval(c, 0.014 * X, 0.006 * Y, 0.012 * Z, dark, shield, 8, 5)

# Two uprights, offset in plan. The outer banner breaks into seven fluttering tails.
post = group("Muster")
for i in range(2):
    a = anchor + V((0.036 + i * 0.203, 0.017 + i * 0.078, -0.164))
    b = V((0.153 + i * 0.363, 0.186 + i * 0.098, 2.447 - i * 0.062))
    arc([chest + 0.203 * Z, a, a + Z * 0.065], 0.026, torso, iron)
    line(lambda t: a.lerp(b, t), 0.015, post, glaze, 12, 10)
    for t in (0, 0.225, 0.372, 0.711, 0.969):
        c = a.lerp(b, t)
        loop(c, X * 0.022, Y * 0.022, 0.007, post, russet, 16)
        stud(c, 0.022, post, gold, 10)
    oval(b + Z * 0.024, 0.027 * X, 0.027 * Y, 0.061 * Z, iron, post, 10, 5)
    stud(b + Z * 0.074, 0.009, post, gold)


def sail(t, v):
    bite = (
        0.008 * sin(v * 53) + 0.031 * abs(sin(19.91 * v)) + 0.09 * abs(sin(12 * v))
    ) * t**4
    return V(
        (
            0.154 + 0.352 * v + 0.357 * t * t * v + 0.044 * t,
            0.189 + 0.084 * v + 0.053 * sin(v * 14 + t * 4) * (0.62 + t) + 0.222 * t,
            2.424 - 0.063 * v - 0.079 * sin(pi * v) - (0.481 + 0.261 * v) * t + bite,
        )
    )


def clothweight(t):
    p = t * 3.7
    j = min(int(p), 3)
    return mix("Muster" if not j else f"Cloth.{j-1}", f"Cloth.{j}", p - j)


for i in range(7):

    def leaf(t, v):
        u = (i + 0.5 + (v - 0.5) * (1 - 0.307 * t**4)) / 7
        return sail(t, u) + V(
            (
                0.031 * i * t**5 / 7,
                0.044 * cos(i * 4) * t**5,
                -0.093 * sin(i * 11) * t**5,
            )
        )

    grid(
        40,
        11,
        lambda t, v: (leaf(t, v), clothweight(t), (v * 0.248 + i * 0.243, t)),
        cloth,
        True,
    )
    for v in (0, 1):
        line(
            lambda t: leaf(t, v),
            0.0021,
            clothweight,
            trim if i in (0, 6) else fray,
            42,
            4,
        )
    for j in range(5):
        c = leaf(1, j / 5)
        arc(
            [
                c,
                c + 0.03 * X + 0.058 * Y - 0.047 * Z,
                c + 0.06 * X + 0.07 * Y - 0.091 * Z,
            ],
            0.0013,
            clothweight(1),
            fray,
            7,
            4,
        )
line(lambda v: sail(0, v) + 0.009 * Z, 0.007, post, russet, 34)
studs(lambda v: sail(0, v) + 0.012 * Z, post, 14, 0.006)
for s in sides:
    for j in range(15):
        t = 0.02 + j * 0.059
        line(
            lambda u: sail(t + 0.026 * u, 0.5 + s * 0.427) + s * 0.008 * Y,
            0.0025,
            clothweight(t),
            trim,
            4,
            4,
        )


# The continuous tape rolls across the gorget. Gold catches only at its folded lip.
def collar(t):
    return V(
        (
            0.182 * cos(t * pi),
            -0.176 * sin(t * pi) - 0.016,
            1.771 + 0.033 * cos(pi * t) - 0.041 * sin(pi * t),
        )
    )


band(collar, lambda t: Z * 0.039, torso, braid, 32)
line(lambda t: collar(t) + 0.021 * Z, 0.0027, torso, gold, 32, 4)
for s in sides:
    # Merlon-shaped overlays along the shoulder cups.
    a = arms[s][0]
    arm = group(f"Arm.{s}")
    for i in range(6):
        theta = -1.26 + i * 0.49

        def fluting(t):
            return a + V(
                (
                    s * cos(theta) * (0.052 + 0.088 * sin(t * 1.84)),
                    sin(theta) * (0.052 + 0.09 * sin(t * 1.84)),
                    0.117 - 0.168 * t * t,
                )
            )

        line(fluting, 0.005, arm, russet if s > 0 else trim, 16)
        stud(fluting(0.856), 0.0074, arm, gold if s > 0 else edge)
    # Soot, pits and split seams around the raised central breast panels.
    for i in range(38):
        a = rand(0.024, 0.831) * s
        t = rand(0.213, 0.814)
        run = rand(0.013, 0.067)
        line(
            lambda u: gorget(t + u * run, a + 0.05 * u * s) + 0.0014 * F,
            0.00112,
            torso,
            rim if i % 4 == 0 else dark,
            3,
            3,
        )
    for i in range(12):
        t = 0.223 + i * 0.048
        p = gorget(t, s * 0.355)
        oval(p + 0.003 * F, X * 0.006, Y * 0.003, Z * 0.008, russet, torso, 8, 4)
        stud(p + 0.007 * F, 0.0033, torso, gold)
    # Hammered circles with torn-out names on the upper back.
    for j in range(3):
        c = gorget(0.678 - j * 0.123, s * 2.781)
        loop(c + 0.008 * Y, 0.03 * X, 0.025 * Z, 0.0032, torso, russet, 17)
        studs(
            lambda t: c
            + 0.009 * Y
            + 0.028 * X * cos(t * tau)
            + 0.023 * Z * sin(t * tau),
            torso,
            6,
            0.003,
            gold,
        )
    # Chip the bright edge of the mask with fine diagonal scuffs.
    for i in range(13):
        t = rand(0.584, 0.747)
        a = rand(0.054, 1.38) * s
        line(
            lambda u: visor(t - 0.024 * u, a + 0.101 * s * u) + F * 0.001,
            0.00093,
            mask,
            rim if i % 2 else dark,
            5,
            3,
        )

# Clappers below each mast end and narrow lengths of loose binding.
for i in range(2):
    tip = V((0.153 + i * 0.363, 0.186 + i * 0.098, 2.447 - i * 0.062))
    for j in range(4):
        a = tau * j / 4 + 0.177
        d = X * cos(a) + Y * sin(a)
        line(
            lambda t: tip + 0.027 * d * sin(t * pi) + Z * (t * 0.096 - 0.022),
            0.0033,
            post,
            gold,
            9,
            4,
        )
    loop(tip - Z * 0.086, X * 0.024, Y * 0.024, 0.005, post, russet)
    arc(
        [
            tip - Z * 0.077,
            tip - Z * 0.103 + Y * 0.046,
            tip - Z * 0.243 + Y * 0.063 - X * 0.014,
        ],
        0.004,
        post,
        trim,
    )
    stud(tip - Z * 0.243 + Y * 0.063 - X * 0.014, 0.01, post, gold)

# Nine bright, empty lines of an erased order, stowed within the cuirass.
for i in range(9):
    w = group(f"Writ.{i}")
    q = V((0, 0.034, 1.52))
    loop(q, 0.028 * X, 0.065 * Z, 0.0044, w, order, 18, 6)
    for sign in sides:
        arc(
            [
                q + sign * Z * 0.084,
                q + X * 0.023 + sign * Z * 0.029,
                q - X * 0.023 - sign * Z * 0.029,
                q - sign * Z * 0.084,
            ],
            0.0038,
            w,
            edge,
            13,
            5,
        )
        arc(
            [
                q + sign * X * 0.016 + Z * 0.056,
                q + sign * X * 0.027 + Z * 0.069,
                q + sign * X * 0.031 + Z * 0.088,
            ],
            0.0029,
            w,
            order,
            6,
            4,
        )
    line(lambda t: q + Z * (t - 0.5) * 0.184, 0.0034, w, order, 4, 4)
    stud(q, 0.008, w, order)
mesh.finish("Muster without names")


def pose(name, t, p, key, beat):
    def call(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    wind = call(3, 23, 27, 45)
    point = call(25, 44, 49, 68)
    lag = call(49, 61, 67, 89)
    blow = beat("Hit", 0.012, 0.217, 0.243, 0.676)
    right = beat("Hit", 0.224, 0.562, 0.604, 0.988)
    count = beat("Victory", 0.043, 0.239, 0.591, 0.887)
    salute = beat("Victory", 0.257, 0.495, 0.67, 0.967)
    fall = beat("Yield", 0.077, 0.638)
    fold = beat("Yield", 0.451, 0.992)
    breath = sin(p)
    offset = V(
        (
            0.009 * breath
            + 0.047 * step * cos(p)
            + 0.062 * wind
            - 0.096 * point
            + 0.121 * blow
            + 0.052 * fall,
            -0.006 * breath
            + 0.071 * wind
            - 0.147 * point
            + 0.093 * blow
            - 0.041 * right
            + 0.024 * count
            + 0.051 * fall,
            -0.029
            - 0.011 * breath
            - 0.051 * wind
            - 0.094 * point
            - 0.073 * blow
            - 0.031 * right
            - 0.362 * fall
            - 0.067 * fold
            - 0.047 * step
            - 0.021 * step * cos(2 * p),
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + step * (0.192 * F * cos(phase) + 0.098 * Z * max(0, sin(phase)) ** 2)
        top, lower, slide = solve(
            a, k, h, a + offset, goal, F + X * s * (0.215 + 0.211 * fall)
        )
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    turn = (
        Q(
            Z,
            0.048 * breath
            + 0.146 * step * sin(p)
            - 0.478 * wind
            + 0.632 * point
            - 0.195 * lag
            - 0.329 * blow
            + 0.119 * right
            - 0.281 * count
            + 0.139 * salute
            + 0.146 * fold,
        )
        @ Q(
            X,
            0.02 * cos(p)
            - 0.131 * wind
            + 0.235 * point
            - 0.33 * blow
            + 0.235 * right
            + 0.112 * step
            - 0.068 * count
            + 0.39 * fold,
        )
        @ Q(Y, 0.016 * sin(p) + 0.192 * blow - 0.231 * fold)
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.117
            - 0.079 * breath
            + 0.381 * wind
            - 0.501 * point
            + 0.197 * lag
            - 0.327 * blow
            + 0.576 * count
            - 0.409 * salute,
        )
        @ Q(
            X,
            -0.063
            + 0.057 * sin(2 * p)
            + 0.221 * wind
            - 0.206 * point
            + 0.182 * lag
            + 0.261 * right
            - 0.189 * count
            + 0.382 * fold,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            # A crisp preparatory salute opens into the long command.
            target = V(
                (
                    -0.861
                    + 0.031 * breath
                    + 0.453 * wind
                    + 0.856 * point
                    + 0.428 * step
                    + 0.533 * count
                    + 0.216 * salute
                    + 0.512 * fold,
                    -0.218
                    - 0.036 * breath
                    + 0.122 * step * cos(p)
                    - 0.23 * wind
                    - 0.559 * point
                    + 0.092 * blow
                    + 0.125 * count
                    - 0.137 * salute
                    + 0.018 * fold,
                    1.954
                    + 0.039 * cos(p)
                    - 0.498 * step
                    - 0.437 * wind
                    - 0.527 * point
                    - 0.241 * lag
                    + 0.172 * blow
                    - 0.693 * count
                    + 0.717 * salute
                    - 0.738 * fall
                    - 0.231 * fold,
                )
            )
            facing = Q(
                Z,
                -1.298
                + 0.074 * breath
                + 0.913 * step
                + 1.156 * wind
                + 1.331 * point
                + 0.998 * count
                + 0.335 * blow
                + 0.636 * fold,
            ) @ Q(
                X,
                -0.374
                + 0.052 * cos(p)
                + 0.622 * step
                - 0.773 * wind
                + 0.709 * point
                + 0.914 * lag
                + 0.636 * count
                - 1.319 * salute
                + 1.549 * fold,
            )
        else:
            target = V(
                (
                    0.515
                    + 0.026 * breath
                    - 0.234 * wind
                    + 0.148 * point
                    - 0.436 * blow
                    + 0.134 * right
                    + 0.127 * salute
                    + 0.032 * fall,
                    -0.265
                    - 0.103 * step * cos(p)
                    - 0.242 * wind
                    + 0.187 * point
                    - 0.335 * blow
                    + 0.081 * right
                    - 0.131 * count
                    - 0.21 * fall,
                    1.214
                    + 0.036 * breath
                    + 0.267 * wind
                    - 0.089 * point
                    + 0.296 * blow
                    - 0.119 * right
                    + 0.217 * count
                    - 0.061 * salute
                    - 0.019 * fall,
                )
            )
            facing = (
                Q(
                    Z,
                    0.571
                    + 0.081 * breath
                    - 0.509 * wind
                    + 0.812 * point
                    - 0.882 * blow
                    - 0.14 * count
                    + 0.424 * fall,
                )
                @ Q(
                    Y,
                    -0.229
                    + 0.047 * cos(p)
                    + 0.409 * wind
                    - 0.236 * point
                    + 0.521 * blow
                    + 0.107 * count
                    + 0.503 * fold,
                )
                @ Q(
                    X,
                    0.043
                    + 0.177 * step * cos(p)
                    - 0.116 * wind
                    + 0.197 * point
                    + 0.124 * right
                    - 0.179 * salute
                    - 0.114 * fold,
                )
            )
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (k - h).length + 0.002
        )
        top, lower, slide = solve(a, k, h, start, target, X * s * 0.53 + 0.31 * Y - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ lower)
        key(f"Hand.{s}", facing, target - h)
    key(
        "Muster",
        Q(
            X,
            -0.057
            + 0.039 * breath
            - 0.108 * step
            + 0.193 * wind
            - 0.274 * point
            + 0.121 * lag
            + 0.282 * blow
            - 0.229 * right
            - 0.178 * salute
            - 0.502 * fold,
        )
        @ Q(
            Y,
            0.044
            + 0.037 * cos(p)
            + 0.153 * wind
            - 0.177 * point
            + 0.114 * blow
            + 0.176 * count
            + 0.393 * fall,
        ),
    )
    for i in range(4):
        wave = sin(2 * p - 0.822 * i)
        key(
            f"Cloth.{i}",
            Q(
                X,
                0.05
                + 0.129 * wave
                + 0.127 * step
                + 0.102 * wind
                + 0.287 * point
                - 0.24 * lag
                - 0.104 * blow
                + 0.25 * salute
                + 0.079 * fold,
            )
            @ Q(
                Z,
                0.021
                + 0.081 * sin(p - 0.861 * i)
                + 0.129 * wind
                - 0.166 * point
                + 0.118 * blow
                + 0.066 * count
                + 0.153 * fold,
            ),
        )
    for i in range(9):
        # The herald's line is swept across the lane, then swallowed back into the body.
        s = (i - 4) / 4
        flash = call(30 + abs(i - 4), 48, 48, 67 + abs(i - 4))
        c = V((0, 0.034, 1.52))
        source = chest + turn @ (c - chest)
        goal = V(
            (
                s * 0.417,
                -1.932 + 0.171 * s * s,
                1.017 + 0.166 * s * s + 0.047 * cos(i * pi / 2),
            )
        )
        angle = 0.313 * flash * s + tau * flash
        key(
            f"Writ.{i}",
            Q(Y, angle),
            source.lerp(goal - offset, flash) - c + Z * 0.237 * sin(flash * pi),
        )


bake(rig, (112, 48, 94, 28, 104, 86), pose)
