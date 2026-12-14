"""Folio Heron • Unreturned slip. Blender 4.3 -- model.glb."""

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
    "Folio Heron", bpy.data.armatures.new("Hearthmere")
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
rng = random.Random(4710)
rand = rng.uniform
root = V((0, 0.119, 1.101))
chest = V((0, -0.049, 1.283))
neck = V((0, -0.419, 1.523))
throat = V((0, -0.536, 1.861))
head = V((0, -0.394, 2.146))
jaw = head + 0.094 * F - 0.029 * Z
tail = root + 0.307 * Y + 0.104 * Z
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, throat, "Chest")
joint("Throat", throat, head, "Neck")
joint("Head", head, head + 0.187 * F, "Throat")
joint("Jaw", jaw, jaw + 0.473 * F - 0.119 * Z, "Head")
joint("Tail", tail, tail + 0.419 * Y - 0.447 * Z, "Root")
legs = {}
wings = {}
for s in sides:
    a = V((s * 0.113, 0.113, 1.11))
    h = V((s * 0.181, 0.274, 0.637))
    p = V((s * 0.285, -0.117 + s * 0.181, 0.126))
    legs[s] = a, h, p
    joint(f"Leg.{s}", a, h, "Root")
    joint(f"Shin.{s}", h, p, f"Leg.{s}")
    joint(f"Foot.{s}", p, p + 0.197 * F, f"Shin.{s}")
    a = V((s * 0.203, -0.133, 1.392))
    b = V((s * 0.486, 0.213, 1.653))
    c = V((s * 0.762, 0.343, 1.331))
    wings[s] = a, b, c
    joint(f"Wing.{s}", a, b, "Chest")
    joint(f"Quill.{s}", b, c, f"Wing.{s}")
    joint(f"Leaf.{s}", c, c + 0.311 * Y - 0.478 * Z, f"Quill.{s}")
    joint(f"Crest.{s}", head + 0.041 * s * X, head + 0.389 * Y + 0.027 * Z, "Head")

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


def ledger():
    m = finish("Census vellum", (0.446, 0.358, 0.234))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.81
    im = bpy.data.images.new("Ledger wastage", width=512, height=1024)
    y, x = np.mgrid[:1024, :512]
    r = np.random.default_rng(4710)
    h = r.normal(size=x.shape) * 0.056
    for i in (4, 8, 16):
        h += 0.029 * np.repeat(
            np.repeat(r.normal(size=(1024 // i, 512 // i)), i, axis=0), i, axis=1
        )
    h += 0.727 - 0.116 * (y / 1024) - 0.083 * np.sin(43 * x / 512)
    h -= 0.213 * ((y % 43) < 3) + 0.257 * ((x % 129) < 4)
    rgba = np.ones((1024, 512, 4), np.float32)
    rgba[:, :, :3] = np.clip(h[:, :, None] * (0.957, 0.817, 0.679), 0.073, 1)
    for j in range(172):
        a, b = r.integers(43, 999), r.integers(42, 449)
        rgba[a : a + 3, b : b + r.integers(7, 49), :3] *= 0.419
    for j in range(67):
        a, b = r.integers(811, 1023), r.integers(8, 504)
        rgba[a : a + r.integers(4, 26), b : b + r.integers(4, 19), :3] *= (
            0.261,
            0.231,
            0.329,
        )
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = ledger()
inked = finish("Damson ink", (0.035, 0.018, 0.036), 0.363, 0.461)
pen = finish("Quill", (0.139, 0.096, 0.064), 0.213, 0.583)
brass = finish("Bill brass", (0.47, 0.254, 0.116), 0.661, 0.348)
ivory = finish("Bone edge", (0.463, 0.368, 0.271), 0.178, 0.561)
red = finish("Wax seal", (0.191, 0.028, 0.019), 0.401, 0.426)
stamp = finish("Stamp", (0.184, 0.074, 0.063), 0.389, 0.481)
pupil = finish("Glass eye", (0.008, 0.011, 0.006), 0.412, 0.103)
green = finish("Celadon", (0.607, 0.803, 0.32), 0.236, 0.218, 0.492)
green.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.607,
    0.803,
    0.32,
    1,
)
C = group("Chest")
H = group("Head")
N = group("Neck")
T = group("Throat")


def feather(a, d, v, r, w, m=panel, n=13):
    h = v.cross(d).normalized()
    u = d.cross(h).normalized()
    q = rand(-0.321, 0.301)

    def page(t, b):
        width = r * (0.027 + 0.984 * sin(pi * t) ** 0.641)
        x = (b - 0.5) * 2
        return (
            a
            + t * d
            + width
            * (
                x * u
                + h * (0.396 * abs(x) + 0.616 * sin(t * 4) + 0.213 * sin(x * 6 + t * 4))
                + q * u * sin(7 * t)
            )
            + h * 0.004 * cos(t * 52)
        )

    grid(n, 8, lambda t, b: (page(t, b), w, (b, t)), m)
    tube(
        lambda t: page(t, 0.5),
        lambda t: 0.096 * r * (1.046 - t),
        w,
        ivory if m == panel else pen,
        n,
        5,
    )
    if r > 0.053:
        for s in [0, 1]:
            tube(lambda t: page(t, s), 0.0019, w, pen, n, 4)


# Deep barrel, the long S of the neck and the narrow reading eye.
oval(chest, 0.283 * X, 0.569 * Y, 0.318 * Z, pen, C, 39, 26)
for i in range(16):
    a = i * tau / 16
    for j in range(6):
        t = j / 6
        p = (
            chest
            + (0.299 * X * cos(a) + 0.329 * Z * sin(a)) * sin(0.729 + t * 2.09)
            + Y * (t * 0.843 - 0.402)
        )
        feather(
            p,
            0.292 * Y - 0.142 * Z + 0.049 * cos(a) * X,
            X * sin(a) - Z * cos(a),
            0.063,
            C,
            ivory if not i % 3 else panel,
        )
line = [chest, neck, throat, head + 0.097 * Y, head]


def w(t):
    if t < 0.49:
        return mix("Chest", "Neck", ease((t - 0.181) / 0.126))
    return mix("Neck", "Throat", ease((t - 0.49) / 0.126))


arc(line, lambda t: 0.207 - 0.129 * ease((t - 0.139) / 0.473), w, ivory, 63, 21)
for i in range(21):
    a = tau * i / 21
    d = cos(a) * X + sin(a) * Y
    for j in range(6):
        t = 0.231 + j * 0.104
        p = path(line, t) + d * (0.212 - 0.127 * ease((t - 0.14) / 0.473))
        feather(
            p,
            -Z * (0.419 - 0.327 * t) + d * 0.051,
            Y * cos(a) - X * sin(a),
            0.024,
            w(t),
            pen if i % 5 == 0 else ivory,
        )
oval(head, 0.111 * X, 0.173 * Y, 0.093 * Z, ivory, H, 24, 17)
for s in sides:
    eye = head + s * 0.096 * X + 0.061 * F + 0.013 * Z
    oval(eye, 0.019 * X, 0.046 * Y, 0.034 * Z, inked, H)
    oval(eye + s * 0.014 * X, 0.021 * X, 0.024 * Y, 0.024 * Z, green, H)
    bead(eye + s * 0.03 * X, 0.012, H, pupil)
    bead(eye + s * 0.041 * X + 0.003 * Z + 0.003 * F, 0.003, H, ivory)
    arc(
        [eye + 0.063 * F, eye + 0.034 * Z, eye + 0.167 * Y + 0.047 * Z],
        lambda t: 0.003 + 0.013 * sin(t * pi),
        H,
        pen,
    )
    for i in range(13):
        p = head + 0.072 * Z + s * rand(0.002, 0.079) * X + 0.046 * F
        feather(
            p,
            rand(0.323, 0.753) * Y
            + rand(0.044, 0.113) * s * X
            + rand(-0.241, 0.036) * Z,
            X + Z,
            0.019,
            group(f"Crest.{s}"),
            inked if i % 3 == 0 else ivory,
        )
for i in [0, 1]:
    w = H if i == 0 else group("Jaw")
    p = jaw + Z * (0.036 - i * 0.044)
    t = p + F * 0.539 - Z * (0.186 - 0.044 * i)
    arc([p, t], lambda x: 0.0009 + (0.047 - 0.017 * i) * (1 - x), w, brass, 23, 9)
    arc([p + 0.023 * Z, t], lambda x: 0.0006 + 0.013 * (1 - x), w, pen, 21, 5)
    arc([p.lerp(t, 0.637), t], lambda x: 0.016 * (1 - x), w, inked, 19, 8)

# Each page has a curled edge and a folded spine. The longer run hangs
# from the last hinge while the short pages cover the shoulder socket.
for s, (a, b, c) in wings.items():
    U = f"Wing.{s}"
    D = f"Quill.{s}"
    L = f"Leaf.{s}"
    oval(a, 0.143 * X, 0.213 * Y, 0.169 * Z, pen, C, 23, 14)
    arc(
        [a, b, c],
        lambda t: 0.099 - 0.056 * t,
        lambda t: mix(U, D, ease((t - 0.416) / 0.179)),
        pen,
        27,
        12,
    )
    oval(b, 0.079 * X, 0.089 * Y, 0.094 * Z, ivory, group(D))
    for i in range(7):
        t = i / 6
        p = a.lerp(b, t)
        feather(
            p + 0.076 * F,
            0.173 * Y - 0.169 * Z + 0.149 * s * X,
            s * X + Z,
            0.08,
            group(U),
            panel,
        )
        feather(
            p + 0.079 * Y,
            0.326 * Y - 0.199 * Z + 0.083 * s * X,
            X + Z,
            0.089,
            group(U),
            pen if i % 2 else panel,
        )
    for i in range(10):
        t = i / 9
        w = mix(D, L, ease((t - 0.267) / 0.633))
        p = b.lerp(c, t)
        d = V((s * (0.731 - 0.601 * t), 0.431 + 0.138 * t, -0.389 - 0.461 * t))
        u = X * s + Z
        feather(p, d, u, 0.102, w)
        feather(p + 0.061 * F + 0.017 * Z, d * 0.744, u, 0.093, w)
        feather(p + 0.122 * F + 0.031 * Z, d * 0.511, u, 0.071, w)
        feather(
            p + 0.059 * Y - 0.014 * Z, d * 0.691, u, 0.073, w, panel if i % 4 else pen
        )
        feather(p + 0.073 * Y + 0.016 * Z, d * 0.447, u, 0.071, w)
for i in range(23):
    a = tau * i / 23
    p = tail + 0.106 * X * cos(a) + 0.139 * Z * sin(a)
    d = 0.537 * Y + 0.156 * X * cos(a) - rand(0.266, 0.572) * Z
    feather(p, d, X, 0.049, group("Tail"), inked if i % 5 == 1 else panel)
for s, (a, b, c) in wings.items():
    for i in range(12):
        t = i / 11
        q = a.lerp(b, t)
        d = s * 0.116 * X + 0.094 * F - 0.208 * Z
        w = mix("Chest", f"Wing.{s}", ease(t * 5))
        feather(
            q + 0.107 * F + 0.149 * Z,
            d,
            s * X + Z,
            0.059,
            w,
            ivory if i % 3 == 0 else panel,
        )
        feather(q + 0.156 * F + 0.093 * Z, d + 0.041 * Y, s * X + Z, 0.061, w, panel)
        feather(q + 0.101 * s * X + 0.089 * Z, d + 0.111 * Y, Y, 0.071, w, panel)
    for i in range(7):
        a = 1.111 + i * 0.176
        p = chest + 0.263 * X * cos(a) + 0.463 * F + 0.193 * Z * sin(a)
        feather(p, -0.357 * Z + 0.081 * F, X, 0.059, C, ivory)
for i in range(17):
    a = tau * i / 17
    d = cos(a) * X + sin(a) * Y
    for j in range(4):
        t = 0.492 + 0.068 * j
        p = path(line, t) + d * (0.119 - 0.023 * j / 4)
        feather(
            p,
            -Z * rand(0.116, 0.193) + d * 0.026,
            Y * cos(a) - X * sin(a),
            0.022,
            mix("Neck", "Throat", ease((t - 0.49) / 0.126)),
            pen if i % 5 == 0 else ivory,
        )

for s, (a, k, h) in legs.items():
    for n, b, e in [(f"Leg.{s}", a, k), (f"Shin.{s}", k, h)]:
        w = group(n)
        arc([b, e], lambda t: 0.033 - 0.012 * sin(t * pi), w, pen, 17, 12)
        v = (e - b).normalized()
        x = v.cross(F).normalized()
        y = v.cross(x)
        for j in range(6):
            t = 0.293 + j * 0.101
            ring(b.lerp(e, t), 0.023 * x, 0.023 * y, 0.002, w, brass, 13)
        for j in range(3):
            q = cos(j * 2.094) * x + sin(j * 2.094) * y
            tube(
                lambda t: b.lerp(e, t) + (0.033 - 0.011 * sin(t * pi)) * q,
                0.004,
                w,
                ivory,
                17,
                5,
            )
        oval(b, 0.042 * X, 0.045 * Y, 0.051 * Z, pen, w)
    w = group(f"Foot.{s}")
    oval(h - 0.051 * Z, 0.054 * X, 0.071 * Y, 0.075 * Z, pen, w, 17, 12)
    for d in [-0.041, 0.031, 0.046]:
        ring(h + d * Z, 0.041 * X, 0.041 * Y, 0.006, w, brass)
    p = h + 0.041 * F
    oval(p, 0.059 * X, 0.019 * Y, 0.064 * Z, red, w)
    ring(p + 0.017 * F, 0.052 * X, 0.057 * Z, 0.004, w, stamp)
    for v in [-1, 1]:
        arc(
            [
                p + v * 0.019 * X + 0.021 * F + 0.036 * Z,
                p + 0.022 * F,
                p - v * 0.019 * X + 0.021 * F - 0.036 * Z,
            ],
            0.004,
            w,
            stamp,
        )
    for i in range(4):
        d = [F, X * 0.608 + 0.673 * F, -0.659 * X + 0.744 * F, -0.661 * F][i]
        m = h + 0.173 * d - 0.091 * Z
        q = h + 0.231 * d - 0.093 * Z
        arc(
            [h, h + 0.063 * d - 0.071 * Z, m, q],
            lambda t: 0.022 - 0.011 * t,
            w,
            pen,
            12,
            9,
        )
        oval(m, 0.017 * X, 0.015 * Y, 0.019 * Z, inked, w)
        arc(
            [q, q + 0.048 * d, q + 0.071 * d - 0.031 * Z],
            lambda t: 0.014 * (1 - t * 0.989),
            w,
            inked,
        )


mesh.finish("Unreturned slip")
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
            0.018 * breath + 0.043 * step * cos(p) + 0.076 * hit - 0.067 * inhale,
            -0.014 * breath + 0.101 * inhale - 0.241 * vent + 0.191 * hit,
            -0.043
            + 0.028 * breath
            + 0.027 * step * sin(p * 2)
            - 0.039 * step
            - 0.094 * inhale
            - 0.169 * vent
            - 0.072 * back
            - 0.257 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Chest",
        Q(
            X,
            0.046 * cos(p)
            + 0.085 * step
            - 0.173 * inhale
            + 0.559 * vent
            - 0.139 * hit
            - 0.147 * trace
            + 0.396 * bow,
        )
        @ Q(Z, 0.061 * breath - 0.236 * inhale + 0.113 * vent + 0.169 * hit),
    )
    key(
        "Neck",
        Q(
            X,
            0.088 * breath
            + 0.091 * step
            - 0.221 * inhale
            + 0.386 * vent
            - 0.133 * hit
            + 0.084 * trace
            + 0.16 * kneel,
        ),
    )
    key(
        "Throat",
        Q(
            Y,
            0.106 * breath
            - 0.123 * step
            + 0.23 * inhale
            - 0.115 * vent
            + 0.154 * hit
            - 0.057 * trace,
        )
        @ Q(
            X,
            -0.097 * cos(p)
            + 0.127 * step
            + 0.138 * inhale
            + 0.211 * vent
            - 0.114 * hit
            + 0.102 * trace,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.211 * sin(p)
            + 0.064 * step
            - 0.391 * inhale
            - 0.167 * vent
            + 0.211 * hit
            + 0.373 * trace,
        )
        @ Q(
            X,
            0.064 * cos(p)
            + 0.079 * step
            + 0.153 * inhale
            - 1.216 * vent
            - 0.148 * hit
            - 0.251 * listen
            + 0.136 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021
            + 0.019 * breath
            + 0.051 * step
            + 0.131 * inhale
            + 0.207 * cue(23, 39, 39.2, 49)
            + 0.136 * hit
            + 0.19 * listen,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.071 * cos(p)
            + 0.13 * step
            + 0.098 * inhale
            + 0.163 * vent
            + 0.119 * trace
            + 0.159 * kneel,
        )
        @ Q(Z, 0.121 * breath - 0.126 * step - 0.149 * hit),
    )
    for s in sides:
        fan = cue(9 + s * 7, 27 + s * 9, 36 + s * 9, 57 + s * 7)
        reach = cue(16 + 7 * s, 33 + s * 9, 41 + 6 * s, 67)
        key(
            f"Crest.{s}",
            Q(
                X,
                0.119 * cos(p + s)
                + 0.115 * step
                + 0.14 * fan
                + 0.246 * vent
                + 0.189 * hit
                - 0.123 * bow,
            ),
        )
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.096
                    + 0.097 * breath
                    + 0.176 * step * cos(p)
                    + 0.59 * fan
                    + 0.102 * vent
                    + 0.164 * hit
                    + 0.577 * trace
                    + 0.037 * bow
                ),
            )
            @ Q(X, 0.067 * breath - 0.118 * step + 0.148 * fan + 0.179 * trace)
            @ Q(Z, -s * 0.918 * reach),
        )
        key(
            f"Quill.{s}",
            Q(
                Y,
                -s
                * (
                    0.076 * cos(p + s)
                    + 0.123 * step
                    + 0.649 * fan
                    + 0.192 * hit
                    + 0.231 * trace
                ),
            )
            @ Q(X, 0.047 * breath - 0.287 * fan + 0.134 * vent + 0.214 * bow),
        )
        key(
            f"Leaf.{s}",
            Q(
                X,
                0.071 * sin(2 * p + s)
                - 0.21 * step
                - 0.293 * reach
                + 0.141 * hit
                - 0.162 * trace,
            )
            @ Q(Z, -s * 0.594 * reach),
        )
        a, h, pad = legs[s]
        f = p + pi * (s < 0)
        to = pad + 0.231 * step * cos(f) * F + 0.184 * step * max(0, sin(f)) ** 2 * Z
        u, v, shift = solve(a, h, pad, a + offset, to, Y + s * 0.13 * X)
        key(f"Leg.{s}", u, shift)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())


bake(rig, tuple(counts.values()), pose)
