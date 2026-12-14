"""Horizon Kneeler • Level devotion. Blender 4.3 -- model.glb."""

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
    "Horizon Kneeler", bpy.data.armatures.new("Salt Waste Frontier")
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
rng = random.Random(5610)
rand = rng.uniform
root = V((0, 0.081, 1.349))
top = V((0, -0.029, 1.719))
bones["Root"].head = root
bones["Root"].tail = top
joint("Chest", root, top, "Root")
joint("Head", top, top + 0.174 * Z, "Chest")
joint("Orbit", top, top + 0.463 * X, "Chest")
arms = {}
for s in sides:
    a = V((s * 0.431, 0.131 * s, 1.654))
    k = V((s * 0.526, 0.241 * s + 0.151, 0.93))
    h = V((s * 0.577, 0.291 * s - 0.117, 0.233))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.177 * F, "Root")
    for i in range(5):
        p = h + s * 0.061 * (i - 2) * X + 0.041 * F - 0.071 * Z
        joint(f"Finger.{s}.{i}", p, p + 0.134 * F - 0.086 * Z, f"Hand.{s}")
for i in range(12):
    a = tau * i / 12
    p = top + 1.119 * (cos(a) * X + sin(a) * Y)
    joint(f"Salt.{i}", p, p - 0.131 * Z, "Orbit")
joint("Level", root - 0.819 * Z + 2.119 * F, root - 0.717 * Z + 2.119 * F, "Root")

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
panel = mesh.front = shale("Ague crust", (1.787, 1.737, 1.717))
light = finish("Salt ridge", (0.491, 0.446, 0.369), 0.161, 0.592)
grey = finish("Chalk", (0.197, 0.167, 0.143), 0.189, 0.669)
dark = finish("Crease", (0.053, 0.041, 0.033), 0.274, 0.631)
rim = finish("Calcium", (0.763, 0.71, 0.629), 0.183, 0.431)
metal = finish("Pilgrim tin", (0.379, 0.347, 0.286), 0.681, 0.419)
sun = glow("Mirage", (0.781, 0.813, 0.889))
D = group("Orbit")


def vein(t, v, r=0):
    x, y, z = profile(
        [
            (0.021, 0.041, 0.596),
            (0.143, 0.166, 0.767),
            (0.226, 0.307, 1.163),
            (0.283, 0.336, 1.438),
            (0.207, 0.241, 1.697),
            (0.137, 0.126, 1.822),
            (0.021, 0.011, 1.883),
        ],
        t,
    )
    a = tau * v + 0.223 * sin(7 * t + 4 * v)
    k = 0.961 + 0.043 * sin(13 * a + 2 * t) + 0.037 * sin(17 * a - 11 * t)
    return V(((x + r) * sin(a) * k, 0.301 - 0.557 * t - (y + r) * cos(a) * k, z))


def w(t):
    return mix("Chest", "Head", ease((t - 0.632) / 0.169))


grid(61, 67, lambda t, v: (vein(t, v), w(t), (v, t)), panel)
for i in range(43):
    v = (i + 0.33) / 43
    tube(
        lambda t: vein(t, v, 0.009),
        lambda t: 0.016 * sin(t * pi),
        w,
        light if i % 3 == 0 else grey,
        47,
        5,
    )
    for j in range(6):
        t = rand(0.091, 0.951)
        p = vein(t, v, 0.016)
        n = (p - vein(t, v)).normalized()
        arc(
            [p, p + 0.022 * n - 0.016 * Z, p + 0.049 * n - 0.066 * Z],
            lambda q: 0.013 * (1.032 - q),
            w(t),
            panel,
            6,
            5,
        )
for s in sides:
    for j in range(9):
        t = j / 9
        p = arms[s][0]
        arc(
            [p, p - 0.154 * s * X - 0.149 * t * Z, vein(0.418 + 0.206 * t, 0.171 * s)],
            lambda v: 0.051 - 0.023 * v,
            C,
            grey if j % 3 == 1 else panel,
            19,
            8,
        )

for s, (a, k, h) in arms.items():
    for n, p, q, r in [(f"Arm.{s}", a, k, 0.136), (f"Forearm.{s}", k, h, 0.112)]:
        b = group(n)
        d = (q - p).normalized()
        u = X.cross(d).normalized()
        v = d.cross(u)

        def limb(t, z):
            angle = z * tau + 0.217 * sin(t * 6)
            radius = (
                0.931
                - 0.414 * t
                + 0.096 * sin(11 * angle + t * 6)
                + 0.086 * cos(13 * angle - 7 * t)
            )
            return p.lerp(q, t) + r * radius * (u * cos(angle) + v * sin(angle))

        grid(31, 41, lambda t, z: (limb(t, z), b, (z, t)), panel)
        oval(p, r * X, r * Y, r * Z, panel, b, 24, 16)
        for i in range(19):
            z = i / 19
            tube(
                lambda t: limb(t, z),
                lambda t: 0.014 * (1 - 0.817 * t),
                b,
                light if i % 3 else grey,
                23,
                6,
            )
            for j in range(8):
                t = rand(0.014, 0.414)
                c = limb(t, z)
                n = (c - p.lerp(q, t)).normalized()
                arc(
                    [c, c + 0.021 * n, c + 0.041 * n - 0.044 * Z],
                    lambda t: 0.011 * (1.017 - t),
                    b,
                    panel,
                    7,
                    5,
                )

    w = group(f"Hand.{s}")
    oval(h - 0.051 * Z, 0.141 * X, 0.086 * Y, 0.107 * Z, panel, w, 17, 13)
    oval(h - 0.181 * Z + 0.089 * F, 0.091 * X, 0.109 * Y, 0.052 * Z, grey, w, 21, 14)
    for i in range(5):
        p = h + s * 0.061 * (i - 2) * X + 0.041 * F - 0.071 * Z
        q = p + 0.103 * F - 0.089 * Z
        f = group(f"Finger.{s}.{i}")
        end = (
            q
            + (0.164 - 0.033 * abs(i - 2)) * F
            + s * (i - 2) * (0.061 if s < 0 else 0.023) * X
            - 0.029 * Z
        )
        arc([h, p, q, end], lambda t: 0.041 - 0.023 * t, f, panel, 23, 8)
        oval(q, 0.036 * X, 0.036 * Y, 0.041 * Z, panel, f)
        arc([end, end + 0.044 * F - 0.016 * Z], lambda t: 0.016 * (1.024 - t), f, metal)

for i in range(3):
    r = 1.116 + 0.008 * i
    tube(
        lambda t: top
        + r * (X * cos(t * tau) + Y * sin(t * tau))
        + Z * (0.011 * i + 0.013 * sin(t * 51 + i)),
        0.009,
        D,
        light if i < 2 else rim,
        186,
        7,
    )
for i in range(12):
    a = tau * i / 12
    p = top + 1.119 * (cos(a) * X + sin(a) * Y)
    w = group(f"Salt.{i}")
    bead(p, 0.021, D, metal)
    for j in range(6):
        q = top + 1.119 * (cos(a + 0.07 * j) * X + sin(a + 0.07 * j) * Y)
        h = rand(0.051, 0.367)
        arc([q, q - h * Z], lambda t: 0.006 * (1 - t), w, panel)
        for k in range(5):
            bead(q - h * 0.146 * k * Z, rand(0.003, 0.012), w, rim)

p = root - 0.819 * Z + 2.119 * F
w = group("Level")
for j in range(3):
    tube(
        lambda t: p + 1.16 * (2 * t - 1) * X + Z * (0.711 * sin(t * pi) + 0.047 * j),
        0.01,
        w,
        sun,
        63,
        8,
    )
mesh.finish("Level devotion")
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
    offset = V(
        (
            0.037 * breath + 0.094 * step * cos(p) + 0.073 * hit - 0.107 * inhale,
            -0.047 * breath + 0.129 * inhale - 0.349 * vent + 0.213 * hit,
            -0.066
            + 0.043 * breath
            - 0.117 * step
            - 0.094 * step * cos(2 * p)
            - 0.137 * inhale
            - 0.251 * vent
            - 0.094 * back
            - 0.441 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        X,
        0.031 * cos(p)
        + 0.136 * step * cos(2 * p)
        - 0.113 * inhale
        + 0.417 * vent
        - 0.149 * hit
        - 0.194 * trace
        + 0.371 * bow,
    ) @ Q(Z, 0.097 * breath - 0.174 * inhale + 0.114 * vent + 0.163 * hit)
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.167 * breath
            + 0.196 * inhale
            - 0.211 * vent
            + 0.107 * hit
            - 0.317 * trace,
        )
        @ Q(
            X,
            -0.043 * cos(p)
            - 0.119 * inhale
            + 0.157 * vent
            - 0.183 * trace
            + 0.313 * bow,
        ),
    )
    key(
        "Orbit",
        turn.inverted()
        @ Q(
            Z,
            0.121 * breath
            + 0.197 * step
            - 0.391 * inhale
            + 0.673 * vent
            + 0.294 * hit
            - 0.641 * trace,
        )
        @ Q(
            X,
            0.043 * breath
            + 0.073 * step
            + 0.341 * vent
            + 0.138 * hit
            - 0.241 * trace
            + 0.171 * bow,
        ),
    )
    for i in range(12):
        key(
            f"Salt.{i}",
            Q(
                X,
                0.141 * cos(2 * p + i)
                + 0.223 * step * cos(p + i)
                - 0.317 * inhale
                + 0.519 * vent
                + 0.316 * hit
                - 0.211 * trace,
            ),
        )
    key("Level", Q(), -offset)
    b = rig.pose.bones["Level"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(9, 49, 49.01, 66))
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        phase = p + pi * (s > 0)
        lift = step * max(0, sin(phase)) ** 2
        to = h + 0.243 * step * cos(phase) * F + 0.181 * lift * Z
        origin = root + turn @ (a - root)
        u, v, shift = solve(a, k, h, origin + offset, to, Y + 0.347 * s * X)
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ shift)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", Q(), to - h - offset)
        for i in range(5):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Z,
                    s
                    * (i - 2)
                    * (
                        0.051 * sin(p + i)
                        + 0.071 * step
                        + 0.116 * inhale
                        - 0.051 * vent
                        + 0.083 * hit
                        - 0.119 * trace
                    ),
                ),
            )


bake(rig, tuple(counts.values()), pose)
