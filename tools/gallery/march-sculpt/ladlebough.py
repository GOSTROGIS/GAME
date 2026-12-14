"""Ladle Bough • Balance the batch. Blender 4.3 -- model.glb."""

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
    "Ladle Bough", bpy.data.armatures.new("Cinderward")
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
rng = random.Random(4810)
rand = rng.uniform
root = V((0, 0.116, 0.979))
chest = V((0, -0.276, 1.177))
head = V((0, -0.617, 1.216))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.351 * F - 0.136 * Z, "Chest")
joint("Tail", root + 0.351 * Y, root + 0.823 * Y - 0.317 * Z, "Root")
legs = {}
pods = {}
for s in sides:
    for e in sides:
        a = V((s * (0.281 + 0.027 * e), -e * 0.446, 1.031 + 0.124 * e))
        k = V((s * 0.411, -e * 0.229, 0.639))
        h = V((s * 0.496, -e * 0.681 + s * 0.067, 0.161))
        legs[s, e] = a, k, h
        joint(f"Leg.{s}.{e}", a, k, "Root")
        joint(f"Shin.{s}.{e}", k, h, f"Leg.{s}.{e}")
        joint(f"Foot.{s}.{e}", h, h + 0.159 * F, f"Shin.{s}.{e}")
for i, (x, y, z) in enumerate(
    [
        (0, -1.203, 1.144),
        (0.838, -0.557, 1.466),
        (-0.988, -0.473, 1.329),
        (0.933, 0.108, 1.186),
        (-0.71, 0.184, 1.637),
        (0.796, 0.697, 1.431),
        (-0.921, 0.568, 1.098),
        (0.066, 0.99, 1.164),
    ]
):
    a = V((x * 0.131, y * 0.488, 1.339 - y * 0.133))
    q = V((x, y, z))
    u = V((x, y, 0)).normalized()
    p = q - 0.112 * u
    pods[i] = a, p, q, u
    joint(f"Stem.{i}", a, p, "Head" if not i else "Chest")
    joint(f"Cup.{i}", p, q + 0.116 * u, f"Stem.{i}")
    joint(f"Spill.{i}", q + u * 0.179, q + u * 0.179 - 0.196 * Z, f"Cup.{i}")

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
    m = finish("Orchard wood", (0.119, 0.086, 0.067))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.719
    im = bpy.data.images.new("Strata", width=512, height=1024)
    y, x = np.mgrid[:1024, :512] / 512
    r = np.random.default_rng(4801)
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
    rgba[:, :, :3] = np.clip(h[:, :, None] * (0.896, 0.719, 0.487), 0.059, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wood()
cork = finish("Scab", (0.074, 0.037, 0.018), 0.114, 0.739)
bronze = finish("Dross metal", (0.249, 0.151, 0.067), 0.676, 0.383)
gold = finish("Burnish", (0.517, 0.319, 0.131), 0.72, 0.387)
red = finish("Russet", (0.241, 0.049, 0.021), 0.294, 0.446)
leafmat = finish("Rind", (0.143, 0.107, 0.031), 0.169, 0.684)
green = finish("Sepal", (0.067, 0.076, 0.019), 0.127, 0.661)
petal = finish("Blossom", (0.612, 0.419, 0.316), 0.274, 0.599)
amber = finish("Nectar", (0.913, 0.127, 0.016), 0.217, 0.174, 0.317)
amber.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.641,
    0.133,
    0.019,
    1,
)
C = group("Chest")
H = group("Head")
T = group("Tail")


def leaf(a, d, u, r, w, m):
    n = d.cross(u).normalized()
    v = n.cross(d).normalized()

    def shape(t, x):
        return (
            a
            + t * d
            + r
            * sin(pi * t)
            * (
                (2 * x - 1) * v * (0.931 + 0.132 * sin(61 * t))
                + 0.467 * n * (0.714 - abs(2 * x - 1))
            )
            + r * 0.4 * n * sin(t * 4)
        )

    grid(13, 4, lambda t, x: (shape(t, x), w, (x, t)), m)
    tube(lambda t: shape(t, 0.5), lambda t: 0.083 * r * (1.035 - t), w, bronze, 13, 4)


def trunk(t, v, r=0):
    y, z, x, h = profile(
        [
            (-0.929, 1.082, 0.028, 0.054),
            (-0.804, 1.159, 0.156, 0.161),
            (-0.563, 1.241, 0.351, 0.256),
            (-0.277, 1.211, 0.386, 0.319),
            (0.093, 1.12, 0.276, 0.219),
            (0.378, 1.039, 0.338, 0.301),
            (0.618, 1.019, 0.257, 0.178),
            (0.743, 0.938, 0.074, 0.107),
        ],
        t,
    )
    a = tau * v + 0.166 * sin(11 * t + 3 * v)
    r += 0.019 * sin(a * 13 + t * 7)
    return V(((x + r) * sin(a), y, z + (h + r) * cos(a)))


def w(t):
    if t < 0.357:
        return mix("Head", "Chest", ease((t - 0.185) / 0.139))
    if t < 0.723:
        return mix("Chest", "Root", ease((t - 0.397) / 0.263))
    return mix("Root", "Tail", ease((t - 0.767) / 0.188))


grid(75, 68, lambda t, v: (trunk(t, v), w(t), (v, t)), panel)
for i in range(47):
    v = i / 47
    tube(
        lambda t: trunk(t, v + 0.021 * sin(12 * t + i), 0.011),
        lambda t: 0.013 + 0.009 * sin(6 * t + i),
        w,
        cork if i % 4 == 0 else panel,
        66,
        7,
        lambda t, v: (v, t),
    )
    for j in range(4):
        t = rand(0.011, 0.989)
        p = trunk(t, v, 0.021)
        arc(
            [p, p + 0.031 * X - 0.061 * Z, p + 0.063 * Y - rand(0.137, 0.341) * Z],
            lambda x: 0.009 * (1.01 - x),
            w(t),
            cork,
            9,
            5,
        )
for i in range(182):
    t = rand(0.172, 0.979)
    v = rand(-0.226, 0.226)
    p = trunk(t, v, 0.023)
    u = trunk(t, v, 0.121) - p
    d = u * rand(0.691, 1.317) + Y * rand(-0.104, 0.193) - Z * rand(0.021, 0.167)
    leaf(
        p,
        d,
        X + 0.541 * Y,
        0.043,
        w(t),
        green if i % 3 == 0 else (red if i % 7 == 0 else leafmat),
    )
for i in range(15):
    t = rand(0.219, 0.918)
    v = rand(-0.213, 0.213)
    p = trunk(t, v, 0.091)
    q = (p - trunk(t, v)).normalized()
    f = w(t)
    arc([trunk(t, v), p], 0.008, f, cork)
    if i % 2:
        oval(p, 0.071 * X, 0.067 * Y, 0.067 * Z, red, f)
        for j in range(6):
            a = j * tau / 6
            bead(p + 0.051 * Z + 0.041 * (X * sin(a) + Y * cos(a)), 0.011, f, bronze)
        arc([p + 0.051 * Z, p + 0.111 * Z - 0.019 * X], 0.011, f, cork)
    else:
        u = q.orthogonal().normalized()
        r = q.cross(u)
        bead(p, 0.031, f, gold)
        for j in range(6):
            a = j * tau / 6
            d = u * sin(a) + r * cos(a)
            leaf(p, 0.076 * d + 0.024 * q, q.cross(d), 0.038, f, petal)
oval(head - 0.051 * Z, 0.196 * X, 0.294 * Y, 0.203 * Z, cork, H, 28, 17)
for s in sides:
    for j in range(9):
        a = head + 0.164 * s * X + 0.231 * F + 0.164 * Z - 0.031 * j * Z
        q = a + 0.094 * s * X - 0.26 * Z - 0.043 * Y
        arc(
            [a - 0.214 * F, a, a + 0.067 * F - 0.089 * Z, q],
            lambda t: 0.028 * (1.031 - t),
            H,
            panel if j % 3 else cork,
            17,
            7,
        )

# Eight separate bowls. The pouring lip sinks below each rim.
for i, (a, p, q, u) in pods.items():
    d = Z.cross(u)
    h = 0.119 - 0.011 * (i % 4)
    b = 0.126 - 0.014 * (i % 3)
    handle = group(f"Stem.{i}")
    cup = group(f"Cup.{i}")
    drips = group(f"Spill.{i}")
    mid = a.lerp(p, 0.487) + Z * (0.223 + 0.029 * (i % 3))
    arc([a, mid, p], lambda t: 0.034 - 0.013 * sin(t * pi), handle, bronze, 26, 10)
    arc([a + d * 0.023, mid + d * 0.018, p + d * 0.031], 0.003, handle, gold, 19, 5)
    bead(mid, 0.03, handle, gold)
    bead(p, 0.043, cup, bronze)

    def hollow(t, v):
        y = cos(tau * v)
        return (
            q
            + t * (u * (0.151 + 0.03 * y) * y + d * b * sin(tau * v))
            - Z * (h * (1 - t * t) + 0.049 * t * t * max(y, 0) ** 7)
        )

    grid(16, 36, lambda t, v: (hollow(t, v), cup, (t, v)), bronze, True)
    tube(lambda t: hollow(1, t), 0.007, cup, gold, 37, 6)
    for t in [0.627, 0.793]:
        tube(lambda v: hollow(t, v) - 0.003 * Z, 0.003, cup, gold, 36, 5)

    def nectar(t, v):
        a = tau * v
        r = t * 0.843
        return (
            q
            + r * (u * (0.151 + 0.03 * cos(a)) * cos(a) + d * b * sin(a))
            - Z * (0.018 + 0.019 * (max(cos(a), 0) * t) ** 5)
        )

    grid(11, 34, lambda t, v: (nectar(t, v), cup, (t, v)), amber, True)
    arc(
        [q - 0.018 * Z, q + 0.144 * u - 0.036 * Z, q + 0.181 * u - 0.053 * Z],
        0.014,
        cup,
        amber,
    )
    b = q + 0.179 * u
    length = 0.117 + 0.023 * (i % 4)
    arc(
        [b - 0.049 * Z, b - length * Z],
        lambda t: 0.004 + 0.009 * (1 - t) ** 3,
        drips,
        amber,
        13,
        9,
    )
    oval(b - length * Z, 0.014 * X, 0.014 * Y, 0.027 * Z, amber, drips)

for (s, e), (a, k, h) in legs.items():
    for n, p, q in [(f"Leg.{s}.{e}", a, k), (f"Shin.{s}.{e}", k, h)]:
        w = group(n)
        d = (q - p).normalized()
        u = d.cross(X).normalized()
        v = d.cross(u)
        arc([p, q], lambda t: 0.093 - 0.046 * sin(pi * t), w, bronze, 21, 13)
        oval(p, 0.093 * X, 0.089 * Y, 0.104 * Z, bronze, w)
        for j in range(11):

            def strut(t):
                f = tau * j / 11 + 0.312 * sin(t * 6 + 0.37 * j)
                return p.lerp(q, t) + (0.089 - 0.046 * sin(pi * t)) * (
                    u * cos(f) + v * sin(f)
                )

            tube(
                strut,
                lambda t: 0.014 - 0.007 * sin(pi * t),
                w,
                gold if j % 3 == 0 else panel,
                19,
                6,
            )
        for t in [0.066, 0.883, 0.943]:
            r = 0.099 - 0.046 * sin(t * pi)
            ring(p.lerp(q, t), u * r, v * r, 0.008, w, gold, 21)
    w = group(f"Foot.{s}.{e}")
    oval(h - 0.061 * Z, 0.087 * X, 0.094 * Y, 0.1 * Z, bronze, w, 18, 12)
    for j in range(4):
        a = V(((j - 1.5) * 0.591, -0.859, 0)).normalized()
        if j == 3:
            a = 0.788 * Y
        end = h + 0.217 * a - 0.137 * Z
        m = h + 0.122 * a - 0.074 * Z
        arc([h, m, end], lambda t: 0.051 - 0.031 * t, w, bronze, 16, 9)
        oval(m, 0.043 * X, 0.043 * Y, 0.038 * Z, bronze, w)
        arc(
            [end, end + 0.029 * a, end + 0.057 * a - 0.021 * Z],
            lambda t: 0.023 * (1.013 - t),
            w,
            gold,
            9,
            7,
        )


mesh.finish("Balance the batch")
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
            0.028 * breath + 0.042 * step * cos(p) + 0.061 * hit - 0.041 * inhale,
            -0.017 * breath
            + 0.129 * inhale
            - 0.361 * vent
            - 0.167 * cue(41, 49, 49.01, 59)
            + 0.113 * hit,
            -0.029
            + 0.018 * breath
            + 0.037 * step * sin(p * 2)
            - 0.041 * step
            - 0.117 * inhale
            - 0.063 * vent
            - 0.137 * back
            - 0.317 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        X,
        0.037 * cos(p)
        + 0.058 * step
        - 0.113 * inhale
        + 0.061 * vent
        - 0.139 * hit
        - 0.104 * trace
        + 0.097 * bow,
    ) @ Q(Z, 0.038 * breath - 0.139 * inhale + 0.034 * vent + 0.124 * hit)
    dip = Q(
        Y,
        0.101 * breath
        + 0.097 * step
        - 0.127 * inhale
        + 0.113 * vent
        - 0.146 * hit
        + 0.117 * trace
        + 0.161 * kneel,
    )
    key("Chest", turn)
    key("Head", dip)
    key(
        "Tail",
        Q(
            X,
            0.083 * cos(p)
            + 0.118 * step
            + 0.109 * inhale
            + 0.117 * vent
            + 0.091 * trace
            + 0.177 * kneel,
        )
        @ Q(Z, 0.151 * breath - 0.131 * step - 0.139 * hit),
    )
    for (s, e), (a, k, h) in legs.items():
        f = p + pi * (s * e < 0)
        to = h + 0.196 * step * cos(f) * F + 0.186 * step * max(0, sin(f)) ** 2 * Z
        u, v, shift = solve(a, k, h, a + offset, to, s * 0.183 * X - e * F)
        key(f"Leg.{s}.{e}", u, shift)
        key(f"Shin.{s}.{e}", u.inverted() @ v)
        key(f"Foot.{s}.{e}", v.inverted())
    for i, (a, h, q, u) in pods.items():
        frame = 49 - i * 5
        pour = cue(frame - 11, frame, frame + 0.01, frame + 16)
        axis = Z.cross(u)
        swing = Q(
            axis,
            0.071 * sin(2 * p + 0.837 * i)
            + 0.061 * step
            - 0.217 * inhale
            + 0.063 * pour
            + 0.153 * hit
            - 0.144 * trace
            + 0.093 * bow,
        )
        bowl = Q(
            axis,
            0.126 * sin(2 * p + 0.716 * i)
            + 0.13 * step
            - 0.192 * inhale
            + 0.416 * pour
            + 0.241 * hit
            - 0.286 * listen
            + 0.111 * bow,
        )
        key(f"Stem.{i}", swing)
        key(f"Cup.{i}", bowl)
        parent = turn @ dip if not i else turn
        n = f"Spill.{i}"
        upright = (parent @ swing @ bowl).inverted()
        length = 0.117 + 0.023 * (i % 4)
        key(n, upright, 0.049 * ((1 + 0.731 * pour) * (upright @ Z) - Z))
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * ((1 + 0.731 * pour))
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
