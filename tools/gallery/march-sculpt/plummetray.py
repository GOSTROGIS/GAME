"""Plummet Ray • Sounding lead. Blender 4.3 -- model.glb."""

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
    "Plummet Ray", bpy.data.armatures.new("Veil Coast")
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
rng = random.Random(5010)
rand = rng.uniform
root = V((0, 0, 1.121))
head = root + 0.559 * F
chin = head + 0.349 * F - 0.067 * Z
bones["Root"].head = root
bones["Root"].tail = head
joint("Head", head, chin, "Root")
joint("Jaw", chin, chin + 0.199 * F, "Head")
joint("Lead", chin, chin - 0.619 * Z, "Jaw")
for s in sides:
    a = root + 0.359 * s * X
    b = root + 0.974 * s * X
    joint(f"Fin.{s}", a, b, "Root")
    joint(f"Edge.{s}", b, b + 0.519 * s * X + 0.296 * Z, f"Fin.{s}")
    joint(f"Barb.{s}", chin + s * 0.191 * X, chin + s * 0.286 * X - 0.31 * Z, "Jaw")
tail = []
for i in range(10):
    n = "Tail" if not i else f"Joint.{i}"
    p = root + Y * (0.647 + 0.296 * i) + Z * (0.087 + 0.019 * i)
    tail.append(p)
    joint(
        n, p, p + 0.296 * Y, "Root" if not i else ("Tail" if i == 1 else f"Joint.{i-1}")
    )
    if i % 2 == 1:
        joint(f"Ring.{i}", p, p - 0.131 * Z, n)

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


def wood():
    m = finish("Sounding skin", (0.119, 0.086, 0.067))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.719
    im = bpy.data.images.new("Strata", width=512, height=1024)
    y, x = np.mgrid[:1024, :512] / 512
    r = np.random.default_rng(5001)
    h = np.zeros(x.shape)
    for i in [1, 2, 4, 8, 16]:
        h += 0.029 * np.repeat(
            np.repeat(r.normal(size=(1024 // (i * 4), 512 // i)), i * 4, axis=0),
            i,
            axis=1,
        )
    x = (
        x
        + 0.018 * np.sin(y * 15)
        + 0.007 * np.cos(y * 43 + x * 9)
        + 0.011 * np.sin(28 * x + y * 4)
    )
    h += (
        0.284
        + 0.058 * np.sin(61 * x)
        + 0.043 * np.sin(241 * x)
        + 0.023 * np.cos(431 * x + 7 * y)
    )
    rgba = np.ones((1024, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * (0.599, 0.609, 0.628), 0.059, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wood()
pale = finish("Belly", (0.323, 0.263, 0.211), 0.177, 0.573)
flesh = finish("Gill", (0.193, 0.069, 0.048), 0.142, 0.612)
lip = finish("Lip", (0.347, 0.217, 0.171), 0.228, 0.534)
brass = finish("Chain brass", (0.356, 0.211, 0.084), 0.76, 0.381)
lead = finish("Lead", (0.137, 0.117, 0.103), 0.717, 0.437)
black = finish("Eye", (0.016, 0.011, 0.009), 0.432, 0.111)
amber = finish("Amber eye", (0.446, 0.214, 0.029), 0.561, 0.264)
red = finish("Pennant", (0.211, 0.076, 0.054), 0.247, 0.559)
coral = finish("Coral", (0.409, 0.334, 0.243), 0.137, 0.601)
W = group("Root")
H = group("Head")
J = group("Jaw")
L = group("Lead")


# Closed wing sheet with a rounded leading edge and a lifted tip.
def plan(t):
    return profile(
        [
            (-0.996, 1.078, 1.144, 0.173),
            (-0.914, 0.893, 1.117, 0.249),
            (-0.927, 0.653, 1.098, 0.196),
            (-0.913, 0.277, 1.041, 0.116),
            (-0.728, 0.097, 1.071, 0.077),
            (-0.483, 0.226, 1.187, 0.059),
            (-0.299, 0.311, 1.41, 0.036),
            (0.131, 0.177, 1.604, 0.006),
        ],
        t,
    )


def surface(t, v, s, low=False):
    front, rear, z, r = plan(t)
    x = 1.547 * t * s
    k = 1.018 - v * 2
    f = sin(pi * v) ** 0.537
    ridges = (0.014 * sin(43 * v + 9 * t) + 0.013 * cos(27 * t + 4 * v)) * f
    y = front + (rear - front) * v
    return V(
        (x, y, z + r * f * (-1 if low else 1) + ridges + 0.037 * sin(4 * v + 6 * t))
    )


def wings(t, v, s):
    if t < 0.337:
        return mix(
            "Root", "Head", ease((0.363 - t) / 0.141) * ease((0.398 - v) / 0.256)
        )
    if t < 0.624:
        return mix("Root", f"Fin.{s}", ease((t - 0.337) / 0.181))
    return mix(f"Fin.{s}", f"Edge.{s}", ease((t - 0.624) / 0.163))


for s in sides:
    for low in [True, False]:
        grid(
            68,
            61,
            lambda t, v: (surface(t, v, s, low), wings(t, v, s), (t, v)),
            pale if low else panel,
            (s > 0) != low,
        )
    for b in [0, 1]:
        tube(
            lambda t: surface(t, b, s),
            lambda t: 0.021 - 0.013 * t,
            lambda t: wings(t, b, s),
            lip if not b else pale,
            72,
            7,
        )
    for j in range(14):
        v = (j + 0.53) / 14
        tube(lambda t: surface(t, v, s), 0.003, lambda t: wings(t, v, s), lead, 64, 5)
    for j in range(11):
        t = 0.291 + j * 0.059
        v = rand(0.031, 0.211)
        for i in range(4):
            a = t + rand(-0.021, 0.022)
            b = v + rand(-0.027, 0.031)
            p = surface(a, b, s)
            w = wings(a, b, s)
            r = rand(0.011, 0.034)
            ring(p + 0.012 * Z, r * X, r * Y, 0.005, w, coral, 13, 5)
            arc([p, p + 0.013 * Z], r * 0.819, w, pale, 4, 7)
    for i in range(6):
        t = 0.177 + 0.027 * i
        p = surface(t, 0.074, s, True) - 0.017 * Z
        q = surface(t, 0.221, s, True) - 0.045 * Z
        m = (p + q) * 0.5 + 0.027 * s * X - 0.016 * Z
        w = wings(t, 0.091, s)
        arc([p, m, q], lambda u: 0.041 * sin(pi * u), w, flesh, 16, 8)
        for e in sides:
            arc(
                [p, m + e * 0.023 * X, q], lambda u: 0.018 * sin(pi * u), w, pale, 13, 7
            )

# Measured lip ridges surround a dark recess. Thin barbels guard the chain.
p = chin + 0.089 * F + 0.028 * Z
oval(p, 0.29 * X, 0.081 * F, 0.123 * Z, flesh, J, 32, 19)
oval(p + 0.039 * F, 0.221 * X, 0.054 * F, 0.111 * Z, black, J, 27, 18)
for j in range(13):
    t = (j - 6) / 6
    q = p + 0.089 * F + t * 0.215 * X + 0.013 * Z
    arc(
        [q - 0.061 * Z, q + 0.003 * F, q + 0.081 * Z],
        lambda x: 0.012 * sin(pi * x),
        J,
        lip if j % 2 else flesh,
    )
for i in range(3):
    a = 0.266 + 0.017 * i
    b = 0.114 + 0.006 * i
    ring(
        p + (0.077 - 0.016 * i) * F,
        a * X,
        b * Z,
        0.014,
        J,
        lip if i < 2 else pale,
        37,
        8,
    )
for s in sides:
    q = p + s * 0.253 * X + 0.046 * F
    arc(
        [q, q + 0.064 * F - 0.211 * Z, q + 0.121 * F - 0.419 * Z + s * 0.114 * X],
        lambda t: 0.023 * (1.046 - t),
        group(f"Barb.{s}"),
        lip,
        21,
        8,
    )
    q = surface(0.179, 0.083, s)
    w = wings(0.179, 0.083, s)
    oval(q, 0.093 * X, 0.087 * Y, 0.087 * Z, lead, w, 21, 15)
    e = q + 0.049 * s * X + 0.046 * F + 0.027 * Z
    oval(e, 0.056 * X, 0.047 * Y, 0.053 * Z, black, w)
    oval(e + 0.029 * F, 0.038 * X, 0.033 * Y, 0.039 * Z, amber, w)
    oval(e + 0.051 * F, 0.017 * X, 0.019 * Y, 0.036 * Z, black, w)
    bead(e + 0.071 * F + 0.021 * Z, 0.007, w, coral)
for i in range(4):
    q = chin - 0.081 * i * Z + 0.137 * F - 0.096 * Z
    ring(q, 0.037 * (X if i % 2 else Y), 0.059 * Z, 0.011, L, brass, 19, 7)
p = chin - 0.354 * Z + 0.137 * F
for r, z in [(0.047, 0), (0.081, -0.043), (0.084, -0.061)]:
    ring(p + z * Z, r * X, r * Y, 0.011, L, brass, 25)


def weight(t, v):
    z, r = profile(
        [
            (0, 0.037),
            (0.056, 0.069),
            (0.171, 0.124),
            (0.259, 0.151),
            (0.332, 0.121),
            (0.394, 0.043),
            (0.403, 0.002),
        ],
        t,
    )
    return p - z * Z + r * (cos(tau * v) * X + sin(tau * v) * Y)


grid(43, 39, lambda t, v: (weight(t, v), L, (v, t)), lead, True)
for i in range(21):
    t = rand(0.221, 0.889)
    v = rand(0.0, 0.998)
    tube(lambda x: weight(t + 0.041 * x, v + 0.022 * x), 0.0019, L, brass, 7, 4)


def groupname(i):
    return "Tail" if i == 0 else f"Joint.{i}"


def spine(t):
    return tail[0] + t * (tail[-1] - tail[0])


def coat(t):
    a = max(0, t * 9 - 0.519)
    j = min(8, int(a))
    return mix(groupname(j), groupname(j + 1), a - j)


tube(spine, lambda t: 0.126 - 0.101 * t, coat, panel, 89, 16, lambda t, v: (v, t))
for i, p in enumerate(tail):
    n = groupname(i)
    w = group(n)
    r = 0.131 - 0.011 * i
    ring(p, r * X, r * Z, 0.014, w, brass, 21, 7)
    for z in [-0.027, 0.027]:
        ring(p + z * Y, r * X, r * Z, 0.007, w, brass, 21, 6)
    for j in range(3):
        q = p + (0.013 + 0.083 * j) * Y + 0.831 * r * Z
        arc(
            [q, q + 0.041 * Z + 0.021 * Y, q + 0.087 * Y + 0.076 * Z],
            lambda t: 0.029 * (1.013 - t),
            w,
            pale,
            9,
            6,
        )
    if i % 2:
        u = group(f"Ring.{i}")
        q = p - 0.147 * Z
        arc([p, q], 0.016, u, brass)
        ring(q, 0.057 * Y, 0.074 * Z, 0.011, u, brass, 22, 7)
        for j in range(3):
            a = q - 0.071 * Z
            arc(
                [
                    a,
                    a + 0.093 * Y - 0.046 * Z,
                    a + 0.047 * (j - 1) * X + 0.117 * Y - 0.169 * Z,
                ],
                lambda t: 0.009 * (1 - t),
                u,
                red,
            )


def flag(t, v):
    return (
        tail[-1]
        + 0.612 * t * Y
        + 0.064 * sin(7 * t + 3 * v) * X
        + Z * (0.361 * t + 0.163 * (2 * v - 1) * sin(t * pi))
    )


grid(29, 16, lambda t, v: (flag(t, v), group("Joint.9"), (t, v)), red)
for i in range(5):
    tube(lambda t: flag(t, i / 4), 0.004, group("Joint.9"), brass, 27)
oval(tail[0] + 0.051 * Y, 0.189 * X, 0.197 * Y, 0.134 * Z, panel, group("Tail"), 21, 13)


mesh.finish("The sounding lead")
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
    drop = cue(7, 29, 31, 48)
    offset = V(
        (
            0.067 * breath + 0.174 * step * cos(p) + 0.189 * hit - 0.119 * inhale,
            -0.063 * breath + 0.199 * inhale - 0.621 * vent + 0.174 * hit,
            0.048 * cos(p)
            + 0.113 * step
            + 0.073 * step * sin(2 * p)
            + 0.147 * inhale
            + 0.169 * vent
            + 0.107 * hit
            + 0.254 * trace
            - 0.091 * kneel,
        )
    )
    key(
        "Root",
        Q(
            Z,
            0.063 * breath
            + 0.106 * step
            - 0.161 * inhale
            - 0.491 * vent
            + 0.266 * hit
            + 0.307 * trace,
        )
        @ Q(
            X,
            0.024 * cos(p)
            + 0.073 * step
            - 0.109 * inhale
            + 0.047 * vent
            - 0.114 * hit
            + 0.049 * bow,
        ),
        offset,
    )
    key(
        "Head",
        Q(
            Y,
            0.064 * breath
            + 0.101 * step
            - 0.121 * inhale
            + 0.148 * vent
            + 0.112 * hit
            - 0.121 * trace,
        )
        @ Q(
            X,
            0.038 * breath - 0.072 * inhale - 0.112 * vent + 0.131 * hit + 0.048 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.044 * sin(2 * p)
            - 0.147 * inhale
            - 0.062 * vent
            - 0.156 * hit
            - 0.143 * trace,
        ),
    )
    key(
        "Lead",
        Q(
            X,
            0.347
            + 0.267 * sin(2 * p)
            + 0.197 * step
            - 0.281 * drop
            + 0.574 * vent
            + 0.234 * hit
            + 0.114 * trace
            + 0.046 * bow,
        ),
    )
    for s in sides:
        key(
            f"Fin.{s}",
            Q(
                Y,
                -s
                * (
                    0.134 * sin(2 * p)
                    + 0.117 * step
                    - 0.267 * inhale
                    + 0.287 * vent
                    - 0.199 * hit
                    + 0.163 * trace
                    + 0.019 * bow
                ),
            ),
        )
        key(
            f"Edge.{s}",
            Q(
                Y,
                -s
                * (
                    0.194 * sin(2 * p - 0.771)
                    + 0.151 * step
                    - 0.406 * inhale
                    + 0.321 * vent
                    + 0.141 * hit
                    + 0.371 * trace
                    - 0.196 * bow
                ),
            ),
        )
        key(
            f"Barb.{s}",
            Q(
                X,
                0.121 * sin(p + s)
                + 0.176 * step
                + 0.191 * inhale
                - 0.423 * vent
                + 0.176 * hit
                + 0.141 * trace,
            ),
        )
    for i in range(10):
        spark = cue(11 + i * 1.9, 39 + i, 49, 66 + i * 2)
        fold = 0.701 - 0.704 * min(1, i / 4.137)
        key(
            groupname(i),
            Q(
                Z,
                -0.182
                + 0.073 * sin(p - 0.516 * i)
                + 0.119 * step * cos(2 * p - 0.635 * i)
                - 0.111 * inhale
                + 0.047 * hit
                + 0.073 * trace
                - spark * fold,
            )
            @ Q(
                X,
                0.013 * cos(2 * p - 0.371 * i)
                + 0.027 * step
                + 0.069 * inhale
                - 0.009 * vent
                + 0.039 * hit
                + 0.017 * trace,
            ),
        )
        if i % 2:
            key(
                f"Ring.{i}",
                Q(
                    X,
                    0.316 * sin(2 * p - i)
                    + 0.197 * step
                    - 0.174 * inhale
                    + 0.761 * spark
                    + 0.219 * hit
                    - 0.149 * trace,
                ),
            )


bake(rig, tuple(counts.values()), pose)
