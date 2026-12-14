"""Folded Registrar • Charnel Measures. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Folded Registrar",
    bpy.data.armatures.new("Portable geometry"),
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(7721)
rand = rng.uniform
root = V((0, 0, 1.29))
bones["Root"].head = root
bones["Root"].tail = root + 0.177 * Z
panels = {}
for i in range(6):
    s = -1 if i % 2 == 0 else 1
    if i < 2:
        o = root + s * 0.286 * X
        pivot = root
        a, b = 0.273 * X, 0.434 * Z
    elif i < 4:
        pivot = root + s * 0.562 * X
        a, b = 0.531 * X, 0.434 * Z
        o = pivot + a * s
    else:
        pivot = root + s * 0.449 * Z
        a, b = 0.551 * X, 0.482 * Z
        o = pivot + b * s
    panels[i] = o, a, b
    name = "Head" if i == 0 else f"Leaf.{i}"
    joint(name, pivot, pivot + 0.127 * Z, "Root")
    joint(f"Voice.{i}", o - 0.147 * Z, o - 0.239 * Z, name)
    c = root + V((0.43 * (i % 3 - 1), -0.221, 0.41 * (i // 3 - 0.5)))
    joint(f"Rule.{i}", c, c + 0.154 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def weight(w):
    return group(w) if isinstance(w, str) else w


def oval(p, x, y, z, m, w, *args):
    mesh.oval(p, x, y, z, m, weight(w), *args)


def tube(fn, r, w, m, *args):
    mesh.tube(fn, r, weight(w), m, *args)


H = "Head"
T = "Root"
pall = finish("Graven plaster", (0.331, 0.284, 0.209), 0.053, 0.797)
ivory = finish("Parian dust", (0.402, 0.334, 0.224), 0.18, 0.42)
rust = finish("Struck bronze", (0.158, 0.094, 0.035), 0.721, 0.39)
lace = finish("Hinge pin", (0.474, 0.315, 0.126), 0.83, 0.32)
kohl = finish("Bitumen", (0.004, 0.006, 0.008))
peat = mesh.front = finish("Registrar oak", (0.046, 0.038, 0.019), 0.149, 0.62)
bog = finish("Recess", (0.012, 0.024, 0.019), 0.17, 0.41)
cyan = finish("Witness chalk", (0.612, 0.471, 0.228), 0.28, 0.22, 1.35)


# Relief carved on a sinusoidal mask with paired orbital hollows and a hooked bridge.
def mask(x, z, i):
    def g(cx, cz, wx, wz):
        return exp(-(((abs(x) - cx) / wx) ** 2) - ((z - cz) / wz) ** 2)

    v = 0.142 * sqrt(max(0, 1 - x * x - z * z))
    v += 0.026 * g(0.387, 0.216 - 0.102 * abs(x), 0.31, 0.119) - 0.021 * g(
        0.381, 0.029, 0.193, 0.102
    )
    v += 0.047 * g(0, -0.053, 0.188, 0.337) + (0.044 + i * 0.0015) * g(
        0, -0.232, 0.192, 0.129
    )
    v += 0.02 * g(0.164, -0.263, 0.078, 0.082) + 0.026 * g(0.519, -0.207, 0.206, 0.162)
    v -= 0.018 * g(0.316, -0.399, 0.084, 0.162)
    v += (
        0.012 * g(0.1, -0.452, 0.168, 0.047)
        + 0.014 * g(0, -0.543, 0.261, 0.05)
        + 0.032 * g(0, -0.719, 0.279, 0.162)
    )
    return v


for i, (o, a, b) in panels.items():
    w = "Head" if i == 0 else f"Leaf.{i}"
    jaw = f"Voice.{i}"

    def point(x, z, d=0):
        return o + x * a + z * b + d * F

    # Raised double frame and a recessed reverse with straps closing around bosses.
    grid(5, 5, lambda t, v: (point(2 * v - 1, 2 * t - 1), group(w), (t, v)), peat)
    for s in sides:
        for horizontal in (False, True):

            def rail(t, r, d=0):
                h = (2 * t - 1) * r
                return point(h, r * s, d) if horizontal else point(r * s, h, d)

            for r, d, m, k in [
                (1, 0, rust, 0.029),
                (0.884, 0.017, lace, 0.007),
                (0.947, -0.024, rust, 0.017),
                (0.804, -0.023, lace, 0.009),
            ]:
                tube(lambda t: rail(t, r, d), k, w, m, 9, 8)
            for j in range(5):
                p = rail((j + 0.5) / 5, 1)
                D = (a if horizontal else b).normalized()
                tube(
                    lambda t: p + D * 0.091 * (t - 0.5),
                    0.036,
                    w,
                    lace if j % 2 else rust,
                    5,
                    9,
                )
                bead(p + F * 0.034, 0.009, group(w), ivory)
        arc(
            [
                point(-0.93, s * 0.836, -0.024),
                point(0, 0, -0.045),
                point(0.93, -s * 0.836, -0.024),
            ],
            0.016,
            w,
            rust,
        )
        for j in range(7):
            x = (j - 3) / 4
            bead(point(x, s * x * 0.9, -0.058), 0.01, group(w), lace)
        for h in sides:
            p = point(0.916 * s, h * 0.916, 0.027)
            ring(p, X * 0.033, Z * 0.033, 0.007, w, rust)
            bead(p, 0.021, group(w), lace)
    for j in range(3):
        ring(
            o + 0.052 * Y,
            X * (0.061 + j * 0.022),
            Z * (0.061 + j * 0.022),
            0.009,
            w,
            lace if j == 1 else rust,
        )
    glyph = (
        lambda t: o
        + 0.064 * Y
        + V((0.033 * cos(t * tau * (i + 2)), 0, 0.037 * sin(t * tau)))
    )
    tube(glyph, 0.005, w, ivory, 38, 5)

    def face(x, z, r=0):
        return point(
            x * (0.811 if i < 2 else 0.541) * (0.96 + 0.181 * z),
            z * (0.818 if i != 4 else 0.763),
            mask(x, z, i) + r + 0.014,
        )

    def relief(t, v):
        z = 2 * t - 1
        x = (2 * v - 1) * sqrt(max(0, 1 - z * z))
        return face(x, z), mix(w, jaw, ease((-z - 0.442) * 7)), (v, t)

    grid(93, 79, relief, pall)
    for s in sides:
        for k in sides:

            def lid(t):
                x = 0.177 + 0.399 * t
                return face(
                    s * x,
                    0.031 - 0.023 * t + k * (0.022 + i * 0.004) * sin(pi * t),
                    0.003,
                )

            tube(lid, 0.006 if k < 0 else 0.004, w, pall if k < 0 else peat, 19)
        tube(
            lambda t: face(
                s * (0.12 + 0.531 * t),
                0.201 - (0.103 - 0.021 * i) * t + 0.031 * sin(t * pi),
                0.005,
            ),
            lambda t: 0.008 * (1 - 0.8 * t),
            w,
            bog,
            23,
            6,
        )
        oval(
            face(0.148 * s, -0.293, 0.002),
            X * 0.014,
            Y * 0.006,
            Z * 0.007,
            kohl,
            w,
            12,
            7,
        )
        arc(
            [
                face(s * 0.24, -0.302, 0.003),
                face(s * 0.339, -0.405, 0.002),
                face(s * 0.359, -0.566, 0.002),
            ],
            0.0021,
            w,
            pall,
        )
        for j in range(i % 3 + 1):
            tube(
                lambda t: face(
                    s * (0.495 + 0.139 * t + 0.021 * sin(17 * t)),
                    0.614 - 0.023 * j - 0.562 * t,
                    0.002,
                ),
                0.001,
                w,
                peat,
                28,
                4,
            )
    tube(
        lambda t: face(
            0.611 * (t - 0.5), -0.49 + (0.009 * i - 0.018) * cos(t * tau), 0.004
        ),
        lambda t: 0.006 * sin(pi * t),
        w,
        kohl,
        29,
        6,
    )
    tube(
        lambda t: face(0.582 * (t - 0.5), -0.547 + 0.011 * cos(t * tau), 0.005),
        lambda t: 0.005 * sin(pi * t),
        jaw,
        ivory,
        28,
        6,
    )
    for s in sides:
        for j in range(2):
            tube(
                lambda t: face(
                    s * (0.19 + 0.371 * t),
                    -0.027 - 0.039 * sin(pi * t) - 0.025 * j,
                    0.002,
                ),
                lambda t: 0.0022 * sin(pi * t),
                w,
                peat if j == 0 else ivory,
                28,
                5,
            )
        tube(
            lambda t: face(
                s * (0.19 + 0.368 * t), 0.034 + 0.064 * sin(pi * t) - 0.019 * t, 0.004
            ),
            lambda t: 0.009 * sin(pi * t),
            w,
            pall,
            29,
            7,
        )
    for j in range(3):
        tube(
            lambda t: face(
                0.894 * (t - 0.5), 0.329 + 0.043 * j + 0.059 * cos(t * tau), 0.002
            ),
            lambda t: 0.0014 * sin(pi * t),
            w,
            peat,
            24,
            5,
        )

for i in range(6):
    p = root + V((0.43 * (i % 3 - 1), -0.221, 0.41 * (i // 3 - 0.5)))
    w = f"Rule.{i}"
    for s in sides:
        for d, e in ((X, Z), (Z, X)):
            arc(
                [p + s * d * 0.193 - e * 0.193, p + s * d * 0.193 + e * 0.193],
                0.007,
                w,
                cyan,
            )
    if i != 4:
        ring(p, X * 0.076, Z * 0.103, 0.006, w, ivory)
        for s in sides:
            bead(p + X * 0.035 * s + Z * 0.023, 0.014, group(w), cyan)

mesh.finish("Room Fold")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 100, b / 100, c / 100, d / 100)

    drive = cue(24, 51, 51.01, 84)
    spread = cue(4, 21, 25, 49)
    hit = beat("Hit", 0, 0.227, 0.33, 0.83)
    win = beat("Victory", 0.016, 0.441, 0.67, 0.973)
    fall = beat("Yield", 0.051, 0.873)
    step = float(name == "Move")
    key(
        "Root",
        Q(Z, 0.076 * sin(p) + 0.237 * hit - 0.141 * spread + 0.187 * step * sin(p))
        @ Q(X, -0.116 * hit + 0.126 * drive + 0.106 * fall),
        V(
            (
                0.074 * step * cos(p),
                -0.211 * drive + 0.069 * hit,
                0.044 * sin(p)
                + 0.079 * step
                + 0.148 * win
                + 0.114 * spread
                - 0.163 * fall,
            )
        ),
    )
    for i in range(6):
        s = -1 if i % 2 == 0 else 1
        sway = 0.054 * sin(p + i) + 0.038 * step * cos(2 * p + i)
        if i < 2:
            q = Q(Z, -s * (0.112 + sway + 0.135 * hit + 0.116 * drive))
        elif i < 4:
            q = Q(
                Z,
                -s
                * (
                    1.114
                    + sway
                    - 0.468 * spread
                    + 0.294 * drive
                    - 0.353 * win
                    + 0.483 * fall
                    + 0.164 * hit
                ),
            )
        else:
            q = Q(
                X,
                s
                * (
                    0.986
                    + sway
                    - 0.314 * spread
                    + 0.374 * drive
                    - 0.188 * win
                    + 0.558 * fall
                    + 0.19 * hit
                ),
            )
        key("Head" if i == 0 else f"Leaf.{i}", q)
        key(
            f"Voice.{i}",
            Q(
                X,
                0.029
                + 0.025 * sin(p * 3 + i)
                + 0.141 * cue(5 + i * 7, 13 + i * 7, 17 + i * 7, 32 + i * 7)
                + 0.043 * win,
            ),
        )
        n = f"Rule.{i}"
        reveal = cue(19 + 3 * i, 51, 51.01, 76 + i)
        key(n, Q(X, -1.16 * (1 - reveal) + 0.062 * sin(p + i)), F * 1.412 * drive)
        bone = rig.pose.bones[n]
        bone.scale = V((1, 1, 1)) * (0.0001 + reveal)
        bone.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
