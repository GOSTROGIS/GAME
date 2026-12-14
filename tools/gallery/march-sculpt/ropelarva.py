"""Rope Larva • Climb the Toll. Blender 4.3 -- model.glb."""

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
    "Rope Larva", bpy.data.armatures.new("Bell revenants")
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
rng = random.Random(4210)
rand = rng.uniform
root = V((0, 0, 0.916))
top = root + 0.482 * Z
bones["Root"].head = root
bones["Root"].tail = top
neck = top - 0.099 * Z + 0.091 * F
joint("Head", neck, neck - 0.429 * Z, "Root")
bell = neck - 0.443 * Z
joint("Clapper", bell, bell - 0.158 * Z, "Head")
for s in sides:
    c = neck - 0.208 * Z + 0.041 * s * X
    joint(f"Cage.{s}", c, c + 0.189 * s * X, "Head")
for j in range(7):
    p = top + 0.143 * j * Z
    joint(
        "Tail" if j == 0 else f"Tail.{j}",
        p,
        p + 0.143 * Z,
        "Root" if j == 0 else ("Tail" if j == 1 else f"Tail.{j-1}"),
    )
for j in range(3):
    a = root - (0.427 + 0.081 * j) * Z
    joint(f"Fray.{j}", a, a - 0.081 * Z, "Root" if j == 0 else f"Fray.{j-1}")
for j in range(5):
    p = V((0, -1.886 - 0.081 * j, 0.132 + 0.387 * j))
    joint(f"Toll.{j}", p, p + 0.151 * Z, "Root")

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


def stone(name, col, seed):
    m = finish(name, col)
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.487
    bs.inputs["Metallic"].default_value = 0.317
    im = bpy.data.images.new(name, width=768, height=512)
    y, x = np.mgrid[:512, :768] / 512
    r = np.random.default_rng(seed)
    h = r.normal(size=x.shape)
    for i in [2, 4, 8, 16, 32]:
        h += 0.773 * np.repeat(
            np.repeat(r.normal(size=(512 // i, 768 // i)), i, axis=0), i, axis=1
        )
    f = (
        0.819
        + 0.103 * h
        + 0.083 * np.sin(13 * x + 71 * y + 11 * np.cos(29 * x - 4 * y))
    )
    rgba = np.ones((512, 768, 4), np.float32)
    rgba[:, :, :3] = np.clip(f[:, :, None] * col, 0.019, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = stone("Bell twill", (0.228, 0.193, 0.158), 7514)
pitch = finish("Pitch", (0.014, 0.012, 0.009), 0.317, 0.407)
flax = finish("Frayed flax", (0.109, 0.083, 0.057), 0.019, 0.702)
salt = finish("Salt vein", (0.286, 0.247, 0.173), 0.147, 0.461)
iron = finish("Old chain", (0.086, 0.057, 0.031), 0.659, 0.423)
silver = finish("Bell pewter", (0.191, 0.154, 0.109), 0.846, 0.291)
gold = finish("Low brass", (0.334, 0.185, 0.071), 0.761, 0.317)
voice = finish("Clapper", (0.831, 0.412, 0.171), glow=1.451)
voice.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.713,
    0.399,
    0.138,
    1,
)
W = group("Root")
H = group("Head")
C = group("Clapper")


def bind(name, n, t):
    u = min(n - 1, max(0, t * n - 0.496))
    j = min(int(u), n - 2)
    return mix(name(j), name(j + 1), u - j)


def cords(fn, r, w, up, turns, n):
    # Use the passage's own tangent to keep each hawser continuous round the back.
    import functools

    @functools.lru_cache(None)
    def basis(t):
        q = (fn(min(1, t + 0.001)) - fn(max(t - 0.001, 0))).normalized()
        u = q.cross(up).normalized()
        return u, q.cross(u)

    tube(fn, lambda t: 0.706 * r(t), w, pitch, n, 8)
    for j in range(4):

        def thread(t, k=0):
            a = tau * (j / 4 + turns * t) + k
            u, v = basis(t)
            return u * sin(a) + v * cos(a)

        def ply(t):
            return fn(t) + 0.532 * r(t) * thread(t)

        tube(ply, lambda t: 0.489 * r(t), w, panel, n, 7, lambda t, v: (t, v))
        for i in [1, -1]:
            tube(
                lambda t: ply(t)
                + 0.473 * r(t) * thread(t, i * 0.629 + 0.11 * sin(151 * t + j)),
                lambda t: 0.061 * r(t),
                w,
                flax if i == 1 else pitch,
                n,
                4,
            )
        for k in range(int(turns * 3)):
            t = rand(0.003, 0.991)
            p = ply(t) + 0.441 * r(t) * thread(t)
            v = 0.014 * thread(t) + 0.013 * thread(t, 1.09)
            arc(
                [p, p + 0.516 * v, p + v + 0.009 * Z],
                lambda f: 0.0013 * (1.05 - f),
                w(t) if callable(w) else w,
                salt,
                5,
                4,
            )


def circle(t):
    a = tau * t
    return root + V(
        ((0.311 + 0.079 * (1 - cos(a))) * sin(a), 0.023 * sin(3 * a), 0.474 * cos(a))
    )


for i in range(3):

    def strand(t):
        a = tau * (t * 3 + i / 3)
        normal = V((sin(tau * t), 0, cos(tau * t)))
        return circle(t) + 0.071 * (normal * cos(a) + Y * sin(a))

    cords(strand, lambda t: 0.071 + 0.01 * cos(7 * t + i), W, Y, 13, 241)


def twist(t):
    return top + V(
        (
            0.103 * sin(17 * t) * (1 - t**3) + 0.037 * t,
            0.066 * cos(17 * t) * (1 - t),
            0.991 * t,
        )
    )


def tw(t):
    return bind(lambda j: "Tail" if not j else f"Tail.{j}", 7, t)


for i in range(2):

    def rise(t):
        a = 14 * t + pi * i
        return twist(t) + (0.061 - 0.057 * t) * (X * cos(a) + Y * sin(a))

    cords(rise, lambda t: 0.074 - 0.064 * t, tw, Y, 9, 153)
for j in range(15):
    p = twist(1)
    arc(
        [
            p,
            p + 0.029 * Z,
            p + V((rand(-0.047, 0.047), rand(-0.034, 0.034), rand(0.063, 0.127))),
        ],
        lambda t: 0.0036 * (1 - 0.67 * t),
        tw(1),
        flax,
        13,
        5,
    )


def end(t):
    return root + V(
        (0.054 * sin(t * 6.21), -0.081 + 0.034 * sin(t * 4.31), -0.411 - 0.23 * t)
    )


cords(
    end,
    lambda t: 0.037 - 0.019 * t,
    lambda t: bind(lambda j: f"Fray.{j}", 3, t),
    Y,
    4,
    77,
)
for j in range(12):
    p = end(1)
    arc(
        [
            p,
            p - 0.023 * Z,
            p + V((rand(-0.029, 0.029), rand(-0.036, 0.036), rand(-0.067, -0.041))),
        ],
        0.0029,
        group("Fray.2"),
        flax,
        11,
        5,
    )

for i in range(15):
    k = i / 14
    p = circle(0.923 + 0.084 * k) + 0.147 * F
    x = X if i % 2 else Y
    ring(p, 0.021 * x, 0.031 * Z, 0.006, W, iron, 16)
for j in range(4):
    ring(
        neck + 0.041 * Z * j, 0.014 * (Y if j % 2 else X), 0.027 * Z, 0.005, W, gold, 16
    )
arc([neck, bell], 0.024, H, silver)
for j in range(3):
    p = neck - (0.046 + 0.159 * j) * Z
    ring(p, 0.03 * X, 0.03 * Y, 0.008, H, gold)
    bead(p, 0.036, H, silver)
for s in sides:
    w = group(f"Cage.{s}")

    def rib(j):
        return (
            neck - (0.094 + 0.151 * j) * Z + (0.159 + 0.031 * sin(j * pi / 2)) * s * X
        )

    for j in range(3):
        p = neck - (0.046 + 0.159 * j) * Z
        q = rib(j)
        arc([p, p.lerp(q, 0.636) + 0.016 * Z + 0.037 * F, q], 0.013, w, silver, 17, 8)
        arc([p, p.lerp(q, 0.636) + 0.016 * Z + 0.038 * Y, q], 0.009, w, iron, 17, 7)
        bead(q, 0.024, w, gold)
        bead(q + 0.019 * F, 0.011, w, silver)
    arc([rib(0), rib(1), rib(2)], 0.011, w, silver, 15, 8)
oval(bell, 0.089 * X, 0.089 * Y, 0.098 * Z, silver, C, 23, 14)
for j in range(3):
    ring(bell + (0.013 * j - 0.013) * Z, 0.089 * X, 0.089 * Y, 0.004, C, gold, 32)
arc([bell - 0.076 * Z, bell - 0.186 * Z], lambda t: 0.009 + 0.014 * t, C, iron, 11, 8)
ring(bell - 0.176 * Z, 0.023 * X, 0.034 * Z, 0.006, C, gold, 21)


# The false ceiling gathers five tightening waves, each with a clapper at the edge.
for j in range(5):
    w = group(f"Toll.{j}")
    p = V((0, -1.886 - 0.081 * j, 0.132 + 0.387 * j))
    for i in range(2):
        r = 0.337 - 0.028 * j - 0.047 * i
        ring(p - 0.039 * i * Z, r * X, r * Y, 0.009, w, voice if not i else gold, 39)
    for i in range(9):
        a = tau * i / 9
        d = (0.336 - 0.028 * j) * (X * cos(a) + Y * sin(a))
        arc([p + d, p + 0.961 * d - 0.061 * Z], 0.003, w, gold)
        bead(p + 0.961 * d - 0.061 * Z, 0.012, w, voice)
mesh.finish("Climb the toll")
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
            0.093 * breath
            + 0.129 * step * cos(p)
            - 0.154 * inhale
            + 0.081 * vent
            + 0.161 * hit,
            -0.061 * breath + 0.083 * inhale - 0.399 * vent + 0.151 * hit,
            0.072 * breath
            + 0.167 * step
            + 0.121 * step * cos(2 * p)
            - 0.086 * inhale
            + 0.592 * vent
            + 0.084 * back
            + 0.227 * trace
            - 0.051 * kneel,
        )
    )
    turn = (
        Q(
            Z,
            0.173 * sin(p)
            - 0.241 * step
            + 0.241 * inhale
            - 0.129 * vent
            + 0.297 * hit
            - 0.329 * trace,
        )
        @ Q(
            X,
            0.067 * cos(p)
            + 0.114 * step
            - 0.173 * inhale
            + 0.343 * vent
            - 0.294 * hit
            + 0.319 * bow,
        )
        @ Q(
            Y,
            0.071 * breath
            + 0.063 * step
            + 0.134 * inhale
            - 0.191 * vent
            + 0.27 * hit
            - 0.167 * trace,
        )
    )
    key("Root", turn, offset)
    key(
        "Head",
        turn.inverted()
        @ Q(
            X,
            0.093 * sin(2 * p)
            + 0.087 * step
            - 0.137 * inhale
            + 0.118 * vent
            + 0.139 * hit
            - 0.11 * trace
            + 0.166 * bow,
        )
        @ Q(
            Y,
            0.071 * cos(p)
            + 0.063 * step
            - 0.093 * inhale
            + 0.086 * vent
            + 0.149 * hit
            - 0.124 * listen,
        ),
    )
    key(
        "Clapper",
        Q(
            X,
            -0.079
            + 0.163 * breath
            + 0.119 * step
            + 0.276 * inhale
            - 0.416 * vent
            + 0.327 * hit
            - 0.131 * back
            + 0.219 * trace,
        ),
    )
    for s in sides:
        key(
            f"Cage.{s}",
            Q(
                Y,
                -s
                * (
                    0.051 * breath
                    + 0.061 * step
                    + 0.084 * inhale
                    + 0.213 * vent
                    + 0.171 * hit
                    - 0.116 * trace
                    + 0.214 * kneel
                ),
            ),
        )
    for i in range(7):
        key(
            "Tail" if i == 0 else f"Tail.{i}",
            Q(
                X,
                0.038 * sin(2 * p - 0.48 * i)
                + 0.059 * step * cos(p - 0.611 * i)
                + 0.058 * inhale
                - 0.116 * vent
                + 0.079 * hit
                - 0.028 * trace
                + 0.166 * bow,
            )
            @ Q(
                Y,
                0.071 * cos(p - i * 0.638)
                + 0.073 * step
                + 0.041 * inhale
                - 0.033 * vent
                + 0.066 * hit
                - 0.073 * listen,
            ),
        )
    for i in range(3):
        key(
            f"Fray.{i}",
            Q(
                Y,
                0.111 * cos(p - i * 0.718)
                + 0.078 * step
                + 0.068 * inhale
                - 0.126 * vent
                + 0.135 * hit
                - 0.139 * trace
                + 0.054 * bow,
            ),
        )
    for i in range(5):
        n = f"Toll.{i}"
        a = rig.pose.bones[n]
        start = 21 + 7 * i
        rise = cue(start - 9, start, start + 0.01, start + 24)
        dest = V((0, -1.886 - 0.081 * i, 0.132 + 0.387 * i))
        shift = turn.inverted() @ (dest - root - offset) - (dest - root)
        key(n, turn.inverted(), shift)
        a.scale = V((1, 1, 1)) * (0.0001 + rise)
        a.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
