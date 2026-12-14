"""Reliquary Millipede • Open procession. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Reliquary Millipede", bpy.data.armatures.new("Hollow Abbey")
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
rng = random.Random(5310)
rand = rng.uniform
# Preserve the 24 near/far socket courses and the asymmetric arch measured
# on the archived b712ca1a skeleton, reorienting the long axis into the yard.
S = [
    (-1.195, 0.791),
    (-1.073, 0.817),
    (-0.945, 0.845),
    (-0.814, 0.856),
    (-0.691, 0.877),
    (-0.577, 0.906),
    (-0.468, 0.953),
    (-0.364, 1.027),
    (-0.259, 1.129),
    (-0.159, 1.204),
    (-0.064, 1.255),
    (0.036, 1.288),
    (0.114, 1.3),
    (0.205, 1.282),
    (0.286, 1.247),
    (0.377, 1.186),
    (0.473, 1.117),
    (0.573, 1.043),
    (0.686, 0.971),
    (0.805, 0.918),
    (0.923, 0.878),
    (1.032, 0.86),
    (1.15, 0.852),
    (1.245, 0.827),
]
stations = [V((0, 1.371 * y, 1.371 * (z - 0.449))) for y, z in S]
root = stations[12]
bones["Root"].head = root
bones["Root"].tail = root + 0.111 * Z
legs = {}


def part(i):
    return "Head" if i == 0 else ("Tail" if i == 23 else f"Arch.{i}")


for j, p in enumerate(stations):
    joint(part(j), p, p + 0.143 * Y, "Root")
    for s in sides:
        a = p + s * 0.142 * X
        k = a + s * 0.126 * X + (j / 23 - 0.5) * 0.149 * Y - 0.147 * Z
        h = V(
            (
                s * 0.298,
                p.y + 0.179 * (j / 23 - 0.5),
                0.041 + 0.343 * exp(-(((j - 12) / 4.31) ** 2)),
            )
        )
        legs[s, j] = a, k, h
        joint(f"Thigh.{s}.{j}", a, k, part(j))
        joint(f"Toe.{s}.{j}", k, h, f"Thigh.{s}.{j}")
        if j in [0, 1, 22, 23]:
            joint(f"Heel.{s}.{j}", h, h + 0.044 * F, f"Toe.{s}.{j}")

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


def shale(name, base):
    m = finish(name, base)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.694
    im = bpy.data.images.new("Granite", width=768, height=512)
    y, x = np.mgrid[:512, :768] / 512
    seed = np.random.default_rng(7144)
    h = seed.normal(size=x.shape) * 0.081
    for i in [2, 4, 8, 16, 32, 64]:
        h += (
            seed.normal(size=(512 // i, 768 // i)).repeat(i, axis=0).repeat(i, axis=1)
            * 0.031
        )
    h += (
        0.334
        + 0.05 * np.sin(37 * y + 4 * np.sin(11 * x + 13 * y) + 7 * x)
        + 0.027 * np.cos(184 * y + 7 * x)
    )
    h -= 0.161 * (
        np.abs(np.sin(17 * x + 31 * y + 2 * np.sin(61 * x + 61 * y) + 0.3 * h)) < 0.053
    )
    rgba = np.ones((512, 768, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * base, 0.067, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


def slab(p, u, v, d, w, m, seed=None):
    a = rand(1, 19) if seed is None else seed

    def stone(t, b):
        h = b * tau + 0.106 * sin(t * 11 + a)
        k = sin(pi * t) ** 0.526 * (
            0.891 + 0.071 * cos(7 * h + a) + 0.062 * sin(4 * h - 5 * t)
        )
        return (
            p
            + k * (u * cos(h) + v * sin(h))
            + d * (-cos(pi * t) + 0.093 * sin(8 * h + a) * k + 0.054 * cos(21 * t)),
            w,
            (b, t),
        )

    grid(9, 17, stone, m, u.cross(v).dot(d) < 0)


def glow(name, col):
    m = finish(name, col, 0.151, 0.33, 1.763)
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


C = group("Chest")
R = group("Root")
H = group("Head")
J = group("Jaw")
N = group("Neck")
panel = mesh.front = shale("Reliquary stone", (1.517, 1.346, 1.041))
dark = finish("Chitin", (0.048, 0.043, 0.031), 0.191, 0.684)
gold = finish("Edge gilt", (0.499, 0.279, 0.063), 0.791, 0.347)
pearl = finish("Native nacre", (0.479, 0.393, 0.239), 0.233, 0.489)
moss = finish("Ligament", (0.091, 0.087, 0.046), 0.251, 0.58)
bone = finish("Ivory point", (0.236, 0.204, 0.152), 0.226, 0.639)


def at(t):
    return path(stations, t)


def w(t):
    i = min(22, int(t * 23))
    return mix(part(i), part(i + 1), t * 23 - i)


tube(at, lambda t: 0.154 + 0.018 * sin(39 * t), w, dark, 109, 21)
# Ten shield courses with overlap flanges, peened margins and relief studs.
for i in range(10):

    def plate(t, v):
        u = (i + t * 1.07 - 0.045) / 10
        center = at(max(0, min(1, u))) + Y * (min(u, 0) + max(0, u - 1)) * 4.6
        a = (v - 0.5) * 3.521
        r = (
            0.227
            + 0.021 * sin(t * pi)
            - 0.022 * (i == 0) * (1 - t)
            - 0.021 * (i == 9) * t
        )
        lip = 0.061 * (i == 0) * (1 - t) ** 2 + 0.061 * (i == 9) * t**2
        return center + r * (X * sin(a) + Z * cos(a)) - lip * Z

    def bind(t):
        return w(max(0, min(1, (i + t) / 10)))

    grid(16, 33, lambda t, v: (plate(t, v), bind(t), (v, t)), panel)
    for j in [0, 1]:
        tube(lambda t: plate(t, j), 0.017, bind, gold, 27)
        tube(lambda v: plate(j, v), 0.011, bind(j), gold, 39)
        tube(
            lambda v: plate(0.061 + 0.878 * j, v),
            0.003,
            bind(0.061 + 0.878 * j),
            pearl,
            33,
            5,
        )
    for j in range(23):
        v = (j + 0.37) / 23
        bead(plate(0.081, v), 0.009, bind(0.081), gold)
    for j in range(6):
        t = 0.167 + 0.131 * j
        for s in sides:
            v = 0.5 + s * (0.017 + j * 0.008)
            arc(
                [plate(t, v), plate(t + 0.066, v + 0.061 * s)],
                0.0027,
                bind(t),
                gold,
                6,
                4,
            )

for s in sides:
    for j in range(24):
        a, k, h = legs[s, j]
        top = group(f"Thigh.{s}.{j}")
        toe = group(f"Toe.{s}.{j}")
        oval(a, 0.081 * X, 0.091 * Y, 0.097 * Z, moss, top, 9, 7)
        arc([a, k], lambda t: 0.069 - 0.027 * sin(t * pi), top, dark, 11, 8)
        oval(k, 0.049 * X, 0.043 * Y, 0.039 * Z, pearl, toe, 11, 7)
        d = (h - k).normalized()
        v = d.cross(X).normalized()
        u = d.cross(v)
        corner = k.lerp(h, 0.536) + 0.047 * s * X
        arc([k, corner, h], lambda t: 0.037 * (1.017 - t**2), toe, bone, 17, 9)
        for t in [0.121, 0.447, 0.61]:
            p = path([k, corner, h], t)
            r = 0.041 * (1.017 - t**2)
            ring(p, r * v, r * u, 0.006, toe, gold, 13, 5)
        for i in range(3):
            x = a.lerp(k, 0.29 * i)
            arc(
                [x, x + 0.016 * s * X - 0.036 * Z, x - 0.089 * Z],
                lambda t: 0.015 * (1 - t),
                top,
                moss,
                6,
                5,
            )
# A grounded heel beneath each end course anchors the rolling wave.
for s in sides:
    for j in [0, 1, 22, 23]:
        p = legs[s, j][2]
        oval(
            p - 0.021 * Z,
            0.021 * X,
            0.033 * Y,
            0.0197 * Z,
            bone,
            group(f"Heel.{s}.{j}"),
            11,
            8,
        )


mesh.finish("Saints march")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    slip = 0.029 * breath + 0.094 * inhale - 0.487 * vent + 0.178 * hit
    key("Root", Q(), slip * Y)
    for i, pad in enumerate(stations):
        hump = sin(pi * i / 23) ** 2
        rise = cue(i * 1.43, 12 + i * 1.43, 16 + i * 1.43, 41 + i * 1.43)
        wave = sin(p * 2 - 0.34 * i)
        off = V(
            (
                0.031 * wave + 0.057 * step * wave + 0.134 * hit * hump,
                0.037 * step * cos(p - i * 0.44)
                - 0.053 * vent * (1 - i / 23)
                + 0.059 * bow,
                0.021 * wave
                + 0.027 * step
                + 0.152 * rise * (0.216 + 0.784 * hump)
                + 0.081 * trace * hump
                - 0.191 * bow * hump,
            )
        )
        turn = Q(
            Y,
            0.037 * cos(p * 2 - 0.371 * i)
            + 0.063 * step
            - 0.117 * rise
            + 0.074 * hit
            + 0.097 * trace,
        )
        key(part(i), turn, off)
        for s in sides:
            a, k, h = legs[s, i]
            phase = 2 * p - 0.667 * i + pi * (s < 0)
            lift = step * max(0, sin(phase)) ** 2
            # The rear-most pair holds until the forward wave has landed.
            lift += rise * (0.216 + 0.784 * hump) * (i not in [0, 23])
            to = (
                h
                + F * (0.073 * step * cos(phase))
                + 0.141 * lift * Z
                + V((off.x * 0.62, off.y * 0.79, hump * (0.081 * trace - 0.167 * bow)))
            )
            origin = pad + turn @ (a - pad) + off

            to.z = (
                max(h.z * 0.539, to.z)
                if i not in [0, 1, 22, 23]
                else 0.041 + 0.131 * lift
            )
            elbow, v, slide = solve(
                a, k, h, origin, to, s * X + 0.361 * (i / 23 - 0.5) * Y
            )
            if i in [0, 1, 22, 23]:
                key(f"Heel.{s}.{i}", v.inverted())
            key(f"Thigh.{s}.{i}", turn.inverted() @ elbow, turn.inverted() @ slide)
            key(f"Toe.{s}.{i}", elbow.inverted() @ v)


bake(rig, tuple(counts.values()), pose)
