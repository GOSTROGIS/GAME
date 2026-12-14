"""Destination Erased • The Last Pest Cart. Blender 4.3 -- model.glb."""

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
    "Destination Erased",
    bpy.data.armatures.new("Vanished Borough"),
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
root = 0.74 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.177 * Z
joint("Head", root, root + Z * 0.406, "Root")
wheels = {}
bells = {}
roads = {}
for s in sides:
    for i, r in enumerate((0.207, 0.31, 0.37, 0.314, 0.21)):
        c = s * (0.89 if i % 2 == 0 else 0.815) * X + (i - 2) * 0.526 * Y + r * Z
        w = f"Axle.{s}.{i}"
        wheels[w] = (c, r, s)
        joint(w, c, c + 0.083 * Z, "Root")
    for i in range(3):
        c = s * (1.159 - 0.067 * i) * X + (i - 1) * 0.816 * Y + (2.556 - 0.308 * i) * Z
        w = f"Knell.{s}.{i}"
        bells[w] = c
        joint(w, c, c - 0.154 * Z, "Head")
        n = f"Road.{s}.{i}"
        u = 0.261 * s * X + 0.784 * F + Z * (1.054 + 0.301 * i)
        roads[n] = u
        joint(n, u, u + 0.173 * Z, "Head")
for s in sides:
    c = 0.359 * s * X + 0.972 * F + 0.254 * Z
    w = f"Axle.{s}.5"
    wheels[w] = (c, 0.254, s)
    joint(w, c, c + 0.083 * Z, "Root")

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
canvas = mesh.front = finish("Evacuation pall", (0.112, 0.073, 0.049), 0.16, 0.86)
iron = finish("Worn iron", (0.091, 0.077, 0.061), 0.71, 0.42)
brass = finish("Funeral brass", (0.394, 0.228, 0.083), 0.81, 0.35)
rim = finish("Curb wear", (0.558, 0.401, 0.189), 0.69, 0.39)
dark = finish("Ebon oak", (0.034, 0.021, 0.016), 0.21, 0.77)
void = finish("Empty refuge", (0.643, 0.539, 0.346), 0.03, 0.52, 0.39)
streak = finish("Lost mile", (0.101, 0.068, 0.042), 0.53, 0.37, 0.04)


def bar(a, b, r, w, m, k=8):
    arc([a, b], r, w, m, 2, k)


def stud(c, r, w, m=brass):
    oval(c, r * X, r * Y, r * Z, m, w, 7, 4)


# The ten perimeters touch the paving independently.
for w, (c, r, s) in wheels.items():
    bar(c - 0.187 * s * X, c + 0.064 * s * X, 0.04, w, dark)
    bar(c - 0.164 * s * X, c - 0.164 * s * X + (0.746 - r) * Z, 0.043, T, iron)
    for f, rad, d, m in [
        (1 - 0.025 / r, 0.025, 0, iron),
        (0.78, 0.014, 0.021, brass),
        (0.266, 0.019, 0.024, iron),
        (0.17, 0.014, 0.059, rim),
    ]:
        ring(c + s * d * X, r * f * Y, r * f * Z, rad, w, m, 32)
    for i in range(12):
        u = cos(i * pi / 6) * Y + sin(i * pi / 6) * Z
        bar(c, c + 0.924 * r * u, 0.013, w, brass if i % 3 == 0 else iron)
        stud(c + 0.934 * r * u + s * 0.021 * X, 0.011, w, rim)
    oval(c + 0.063 * s * X, 0.039 * X, 0.12 * r * Y, 0.12 * r * Z, brass, w, 10, 6)
for s in sides:
    for z, d in ((0.709, 0.068), (0.801, 0.032)):
        for a, b in [(0.696 * s * X, 1.027 * Y), (0.996 * s * Y, 0.736 * X)]:
            bar(a - b + z * Z, a + b + z * Z, d, T, dark, 4)
            bar(a - b + (z + 0.032) * Z, a + b + (z + 0.032) * Z, 0.014, T, brass)
    for j in range(13):
        stud(0.744 * s * X + (0.146 * j - 0.876) * Y + 0.722 * Z, 0.018, T)
for i in range(10):
    v = (i - 4.5) * 0.131 * X + 0.793 * Z
    bar(v - Y, v + Y, 0.088, T, iron, 4)


# A pointed arcade curves into a ridge. The covering hangs loose between the ribs.
def vault(s, r, t, y):
    if t <= 0.52:
        return s * r * X + y * Y + Z * (0.793 + 2.138 * t)
    q = (t - 0.52) / 0.48
    return r * (s * X * (1 - q * q) + 1.36 * q * Z) + 1.905 * Z + y * Y


for s in sides:

    def cloth(t, v):
        d = (
            0.567
            + 0.013 * sin(71 * t + v * 4)
            + 0.015 * cos(31 * v)
            + 0.006 * cos(t * 107 - v * 19)
        )
        pt = vault(s, d, t, -0.642 + 1.558 * v)
        pt.z -= 0.058 * abs(sin(v * pi * 4)) + 0.068 * (1 - t) * abs(sin(v * 37))
        return pt, group(H), (t, v)

    grid(62, 48, cloth, canvas, s < 0)
    for i in range(5):
        y = -0.647 + 0.387 * i
        tube(lambda t: vault(s, 0.596, t, y), 0.027, H, iron, 30)
        tube(lambda t: vault(s, 0.622, t, y), 0.009, H, brass, 30)
        if i > 0:
            for z in (1.12, 1.72):
                arc(
                    [
                        s * 0.616 * X
                        + (y - 0.386 * j / 8) * Y
                        + (z - 0.176 * sin(pi * j / 8)) * Z
                        for j in range(9)
                    ],
                    0.011,
                    H,
                    brass,
                )
    for back in (False, True):
        y = 0.914 if back else -0.741
        for r, j, m in [
            (0.406, 0.033, brass),
            (0.461, 0.049, iron),
            (0.51, 0.014, rim),
            (0.579, 0.083, iron),
            (0.661, 0.017, brass),
            (0.691, 0.027, dark),
        ]:
            tube(lambda t: vault(s, r, t, y), j, H, m, 38, 10)
        for j in range(22):
            o = vault(s, 0.58, j / 22, y) + (0.08 if back else -0.08) * Y
            stud(o, 0.018, H, rim)
            if j % 3 == 1:
                bar(
                    vault(s, 0.403, j / 22, o.y),
                    vault(s, 0.693, j / 22, o.y),
                    0.011,
                    H,
                    brass,
                )
        grid(
            36,
            5,
            lambda t, v: (
                vault(s, 0.395, t, y)
                - s * 0.395 * v * X * (1 - max(0, (t - 0.52) / 0.48) ** 2),
                group(H),
                (t, v),
            ),
            dark if back else void,
            back == (s > 0),
        )
        o = 0.681 * s * X + y * Y
        bar(o + 0.774 * Z, o + 2.693 * Z, 0.061, H, iron)
        for z in (0.88, 1.038, 1.884, 2.037, 2.479, 2.651):
            ring(o + z * Z, 0.066 * X, 0.066 * Y, 0.013, H, brass, 14)
        oval(o + 2.69 * Z, 0.052 * X, 0.052 * Y, 0.174 * Z, brass, H, 10, 8)
        arc(
            [
                o + 0.828 * Z,
                o + 0.257 * s * X + 0.738 * Z,
                o + 0.081 * s * X + 1.435 * Z,
                o + 1.682 * Z,
            ],
            0.031,
            H,
            iron,
        )
# Sealed exit, bearing the compass rose of the lost borough.
o = 0.942 * Y + 1.703 * Z
for s in sides:
    bar(o - 0.777 * Z + s * 0.013 * X, o + 0.659 * Z + s * 0.013 * X, 0.012, H, brass)
    for z in (-0.64, 0.343):
        bar(o + z * Z + s * 0.041 * X, o + z * Z + s * 0.419 * X, 0.038, H, iron, 4)
        for j in range(4):
            stud(o + z * Z + s * (0.09 + j * 0.083) * X + 0.034 * Y, 0.014, H, rim)
for r in (0.212, 0.265):
    ring(o, r * X, r * Z, 0.014, H, brass)
for j in range(16):
    u = cos(pi * j / 8) * X + sin(pi * j / 8) * Z
    bar(o + 0.021 * Y, o + u * (0.19 if j % 2 else 0.286), 0.012, H, rim)
stud(o + 0.049 * Y, 0.063, H)
ring(o - 0.073 * Z + 0.11 * Y, 0.079 * X, 0.086 * Z, 0.011, H, brass)
for s in sides:
    for i in range(3):
        o = V((s * (0.224 + i * 0.201), -1.063, 0.691))
        arc(
            [o, o + 0.061 * Y - 0.194 * Z, o + 0.169 * s * X + 0.067 * Y - 0.276 * Z],
            0.021,
            T,
            brass,
        )
        ring(o - 0.09 * Z, X * 0.048, Z * 0.076, 0.011, T, iron)
    for j in range(4):
        o = vault(s, 0.394, 0.59 + j * 0.105, -0.781)
        oval(o, 0.034 * X, 0.041 * Y, 0.053 * Z, brass, H)
        stud(o - 0.038 * Y, 0.016, H, rim)
bar(
    -0.746 * X + 0.953 * F + 0.254 * Z,
    0.746 * X + 0.953 * F + 0.254 * Z,
    0.047,
    T,
    iron,
)
for i in range(19):
    v = (i - 9) * 0.078 * X + 1.047 * F + 0.736 * Z
    stud(v, 0.022, T, rim)

for w, c in bells.items():
    s = 1 if c.x > 0 else -1
    o = 0.606 * s * X + c.y * Y + c.z * Z
    bar(o - 0.109 * Z, c, 0.031, H, brass)
    arc([o - 0.431 * Z, c - 0.081 * s * X - 0.019 * Z, c], 0.019, H, iron)
    bar(o - 0.566 * Z, o + 0.129 * Z, 0.042, H, iron)
    for j in range(6):
        stud(o + (0.134 + 0.067 * j) * s * X + (-0.083 + 0.013 * j) * Z, 0.036, H, iron)
    ring(c - 0.062 * Z, X * 0.041, Z * 0.054, 0.012, w, rim)

    def bell(t, v):
        r = 0.022 + 0.061 * (1 - exp(-8 * t)) + 0.052 * t**6
        return (
            c - (0.117 + 0.19 * t) * Z + r * (X * cos(tau * v) + Y * sin(tau * v)),
            group(w),
            (t, v),
        )

    grid(14, 22, bell, brass)
    for z, r in ((0.157, 0.073), (0.243, 0.089), (0.298, 0.127)):
        ring(c - z * Z, r * X, r * Y, 0.009, w, rim)
    bar(c - 0.152 * Z, c - 0.332 * Z, 0.013, w, iron)
    stud(c - 0.341 * Z, 0.032, w, brass)
for w, u in roads.items():
    s = 1 if u.x > 0 else -1

    def line(t):
        return (
            u
            + F * (0.411 * t)
            - Z * (0.063 * t + 0.057 * sin(pi * t))
            + s * X * (0.08 * sin(4 * t))
        )

    grid(
        24,
        4,
        lambda t, v: (
            line(t) + (0.053 - 0.029 * t) * (v * 2 - 1) * X,
            group(w),
            (t, v),
        ),
        streak,
    )
    for k in sides:
        tube(lambda t: line(t) + k * (0.053 - 0.029 * t) * X, 0.008, w, iron, 22, 5)
    for j in range(7):
        bar(line(j / 7) - X * 0.016, line(j / 7) + X * 0.016, 0.007, w, dark)

mesh.finish("Road Without End")
counts = dict(Idle=114, Move=46, Attack=100, Hit=30, Victory=116, Yield=84)


def pose(name, t, p, key, beat):
    charge = beat("Attack", 0.04, 0.31, 0.313, 0.5)
    pull = beat("Attack", 0.28, 0.54, 0.541, 0.91)
    hit = beat("Hit", 0, 0.21, 0.32, 0.82)
    hail = beat("Victory", 0.09, 0.46, 0.63, 0.91)
    fall = beat("Yield", 0.06, 0.934)
    pace = float(name == "Move")
    recoil = 0.169 * charge - 0.311 * pull + 0.139 * hit + 0.093 * fall + 0.014 * sin(p)
    key("Root", Q(Z, 0.017 * sin(p) + 0.073 * hit + 0.036 * pace * sin(p)), Y * recoil)
    key(
        "Head",
        Q(Y, 0.031 * cos(p) + 0.061 * charge + 0.107 * hit + 0.391 * fall)
        @ Q(X, 0.026 * sin(p) - 0.169 * charge + 0.143 * pull - 0.148 * hail),
        Z * (0.023 * sin(p) + 0.058 * hail - 0.227 * fall),
    )
    for i, (n, (c, r, s)) in enumerate(wheels.items()):
        key(n, Q(X, (round(0.584 / r) * p * pace + recoil / r)))
    for i, n in enumerate(bells):
        key(
            n,
            Q(Y, (0.147 + 0.186 * pace + 0.821 * hail + 0.209 * hit) * sin(3 * p + i))
            @ Q(
                X, 0.167 * sin(2 * p - i) + 0.92 * charge - 0.964 * pull + 0.429 * fall
            ),
        )
    for i, n in enumerate(roads):
        key(
            n,
            Q(Z, 0.16 * sin(p + i) - 0.08 * pull)
            @ Q(
                X, 0.113 * sin(2 * p + i) - 0.547 * charge + 0.121 * pull + 0.246 * fall
            ),
        )
        b = rig.pose.bones[n]
        b.scale = V(
            (1, 1, 1.03 + 0.112 * cos(p + i) * (1 - pull) + 3.35 * pull + 0.463 * hail)
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
