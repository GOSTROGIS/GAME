"""Compass Slug • Lost Bearing. Blender 4.3 -- model.glb."""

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
    "Compass Slug", bpy.data.armatures.new("Salt Waste Frontier")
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
rng = random.Random(4310)
rand = rng.uniform
root = V((0, 0.112, 0.214))
head = V((0, -0.369, 0.307))
tail = V((0, 0.567, 0.19))
bones["Root"].head = root
bones["Root"].tail = head
joint("Head", head, head + 0.227 * F, "Root")
joint("Tail", tail, tail + 0.331 * Y, "Root")
for i in range(6):
    p = V((0, -0.984 + i * 0.391, 0.034))
    joint(f"Wave.{i}", p, p + 0.073 * Y, "Root")
joint("Mantle", root, root + 0.421 * Z, "Root")
stalks = []
for i, (x, y, a, b, h) in enumerate(
    [
        (-0.141, -0.134, 0.277, -0.438, 1.617),
        (0.147, -0.379, -0.693, -0.619, 1.351),
        (-0.114, 0.291, -0.249, 0.684, 1.552),
        (0.141, 0.166, 0.773, 0.49, 1.267),
    ]
):
    p = V((x, y, 0.572))
    q = V((a, b, h))
    m = p.lerp(q, 0.574) + [0.069 * Y, 0.117 * F, 0.223 * Y, 0.389 * X][i]
    stalks.append((p, m, q))
    joint(f"Stalk.{i}", p, m, "Mantle")
    joint(f"Eye.{i}", m, q, f"Stalk.{i}")
    joint(f"Dial.{i}", q, q + 0.091 * F, f"Eye.{i}")
    joint(f"Mark.{i}", q, q + 0.064 * Z, f"Dial.{i}")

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
    bs.inputs["Roughness"].default_value = 0.399
    bs.inputs["Metallic"].default_value = 0.211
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
        + 0.113 * h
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


panel = mesh.front = stone("Brine skin", (0.532, 0.481, 0.44), 7514)
pearl = finish("Pearl scute", (0.396, 0.317, 0.259), 0.349, 0.41)
salt = finish("Salt rime", (0.714, 0.666, 0.593), 0.263, 0.377)
gold = finish("Route brass", (0.439, 0.261, 0.081), 0.738, 0.344)
slate = finish("Blind slate", (0.108, 0.143, 0.149), 0.533, 0.361)
rust = finish("Oxide", (0.097, 0.059, 0.026), 0.704, 0.439)
glint = finish("Glint", (0.814, 0.723, 0.599), 0.318, 0.243)
iron = finish("Chain", (0.212, 0.127, 0.041), 0.742, 0.368)
M = group("Mantle")


def gem(p, n, r, w):
    d = n.normalized()
    v = d.orthogonal().normalized()
    u = v.cross(d)
    start = len(mesh.faces)
    grid(
        3,
        5,
        lambda t, k: (
            p
            + d * r * 1.61 * t
            + 0.69 * r * (1 - t**3) * (u * cos(tau * k) + v * sin(tau * k)),
            w,
            (t, k),
        ),
        salt,
    )
    mesh.flat.update(range(start, len(mesh.faces)))


# A continuous mantle meets the skirt on both flanks and wraps around the tail.
def mantle(t, v, d=0):
    x, y, h = profile(
        [
            (0.021, -1.291, 0.109),
            (0.166, -1.116, 0.229),
            (0.237, -0.929, 0.341),
            (0.301, -0.648, 0.498),
            (0.407, -0.371, 0.638),
            (0.454, -0.086, 0.731),
            (0.467, 0.237, 0.731),
            (0.427, 0.533, 0.663),
            (0.343, 0.779, 0.474),
            (0.229, 0.995, 0.271),
            (0.061, 1.293, 0.118),
            (0.003, 1.343, 0.081),
        ],
        t,
    )
    a = v * tau
    k = 0.892 + 0.062 * sin(7 * a + 17 * t) + 0.043 * cos(20 * a - 7 * t)
    return V(
        (
            (x + d) * sin(a) * k,
            y,
            0.069 + (h + d - 0.069) * (0.515 + 0.485 * cos(a)) * k,
        )
    )


def sole(t):
    k = max(0, min(5, t * 6 - 0.5))
    j = min(4, int(k))
    return mix(f"Wave.{j}", f"Wave.{j+1}", k - j)


def ridge(t):
    if t < 0.449:
        return mix("Head", "Mantle", ease((t - 0.184) / 0.265))
    if t > 0.611:
        return mix("Mantle", "Tail", ease((t - 0.611) / 0.287))
    return M


grid(81, 65, lambda t, v: (mantle(t, v), ridge(t), (v, t)), panel)
for s in sides:

    def skirt(t, v):
        a = mantle(t, 0.381 * s)
        p = mantle(t, 0.254 * s)
        return V(
            (
                p.x * (1.216 - 0.311 * v) + 0.009 * s * sin(tau * t * 24) * (1 - v),
                a.y,
                0.003 + 0.087 * v + 0.007 * cos(t * 98) * v,
            )
        )

    grid(99, 14, lambda t, v: (skirt(t, v), sole(t), (t, v)), panel)
    grid(
        76,
        8,
        lambda t, v: (
            skirt(t, 0).lerp(V((0, skirt(t, 0).y, 0.0004)), v),
            sole(t),
            (t, v),
        ),
        pearl,
    )
    for v in [0.157, 0.783, 0.91]:
        tube(lambda t: skirt(t, v), 0.008, sole, gold if v == 0.783 else pearl, 111, 6)
    for j in range(5):
        tube(
            lambda t: mantle(
                t, s * (0.186 + 0.031 * j + 0.019 * sin(t * 11 + j)), 0.021
            ),
            0.009,
            ridge,
            pearl if j % 2 == 0 else panel,
            91,
            7,
            lambda u, v: (u, v),
        )
    for k in range(71):
        t = (k + 0.449) / 71
        p = skirt(t, 0.741)
        bead(p, 0.006, sole(t), gold)
for k in range(26):
    v = -0.233 + k * 0.018
    tube(
        lambda t: mantle(t, v + 0.021 * sin(t * 9 + k * 0.51), 0.006),
        0.003,
        ridge,
        pearl,
        77,
        5,
    )
    for i in range(23):
        t = (i + 0.37 * (k % 2) + 0.061) / 23
        p = mantle(t, v + 0.021 * sin(t * 9 + k * 0.51), 0.011)
        w = ridge(t)
        q = V((sin(v * tau), t - 0.529, cos(v * tau)))
        if (k + i) % 3 == 0:
            gem(p, q, rand(0.014, 0.029), w)
        else:
            oval(p, 0.016 * X, 0.021 * Y, 0.012 * Z, pearl, w, 6, 4)
# Overlap the belly even as the head turns relative to the six sole sections.
for s in sides:

    def welt(t, v):
        a = skirt(t, 0.687)
        b = mantle(t, s * 0.322, 0.011)
        q = a.lerp(b, v) + 0.018 * s * X * sin(pi * v)
        w = tuple((j, h * (1 - v)) for j, h in sole(t)) + tuple(
            (j, h * v) for j, h in ridge(t)
        )
        return q, w, (t, v)

    grid(96, 13, welt, panel, s < 0)
    for v in [0.37, 0.636, 0.891]:
        tube(lambda t: welt(t, v)[0], 0.006, lambda t: welt(t, v)[1], pearl, 96, 6)
    for i in range(51):
        t = 0.163 + 0.012 * i
        p, w, _ = welt(t, 0.743)
        gem(p, X * s - 0.673 * Z, 0.013, w)
# A short bridge closes each skirt end and follows the upper lip through its turn.
for t in (0, 1):

    def seal(z, x):
        a, w, _ = welt(t, z)
        b = skirt(t, 0.687)
        if z < 0.27:
            a = skirt(t, z / 0.27 * 0.687)
            w = sole(t)
        else:
            a, w, _ = welt(t, (z - 0.27) / 0.73)
        return (
            V(((2 * x - 1) * abs(a.x), a.y + 0.006 * (2 * t - 1) * sin(pi * x), a.z)),
            w,
            (x, z),
        )

    grid(31, 12, seal, panel, t == 1)
    p = mantle(t, 0)
    oval(p - 0.019 * Z, 0.026 * X, 0.012 * Y, 0.034 * Z, pearl, ridge(t))
    for j in range(3):
        tube(
            lambda x: seal(0.199 + 0.311 * j, x)[0],
            0.003,
            seal(0.199 + 0.311 * j, 0.5)[1],
            gold,
            11,
            6,
        )


# Dot, bar, crescent and blank are the artist's cardinal alphabet.
def face(c, u, v, w, f, i, r):
    n = u.cross(v).normalized()
    oval(c, r * u, r * v, 0.029 * n, slate if i != 3 else pearl, w, 24, 13)
    ring(c + 0.016 * n, r * u, r * v, 0.008, w, gold, 33)
    ring(c + 0.022 * n, 0.916 * r * u, 0.916 * r * v, 0.003, w, rust, 33)
    for j in range(16):
        a = tau * j / 16
        h = u * cos(a) + v * sin(a)
        bead(c + 0.022 * n + r * h, 0.004, w, glint if j % 4 == 0 else gold)
        if j % 4 == 0:
            arc(
                [c + 0.012 * n + r * h, c + 0.021 * n + r * 1.176 * h],
                lambda t: 0.011 * (1.03 - t),
                w,
                gold,
                4,
                5,
            )
    p = c + 0.03 * n
    if i == 0:
        oval(p, 0.407 * r * u, 0.407 * r * v, 0.009 * n, gold, f, 17, 9)
    if i == 1:
        arc([p - 0.371 * r * u, p + 0.371 * r * u], 0.011, f, gold, 9, 7)
    if i == 2:
        tube(
            lambda t: p
            + r * 0.412 * (u * cos(1.09 + 4.14 * t) + v * sin(1.09 + 4.14 * t)),
            lambda t: 0.002 + 0.013 * sin(pi * t),
            f,
            gold,
            19,
        )


for s in sides:
    for j in range(4):
        t = 0.126 + j * 0.069
        p = mantle(t, 0.25 * s, 0.018)
        face(p, s * Y, Z, ridge(t), ridge(t), j, 0.061 + 0.006 * j)
for i, (p, m, q) in enumerate(stalks):

    def track(t):
        return path([p, m, q], t)

    def w(t):
        return mix(f"Stalk.{i}", f"Eye.{i}", ease((t - 0.391) / 0.219))

    tube(
        track,
        lambda t: 0.079 - 0.033 * sin(pi * t),
        w,
        panel,
        41,
        14,
        lambda t, v: (t, v),
    )
    for j in range(15):
        t = 0.059 * j + 0.061
        n = (track(t + 0.01) - track(t)).normalized()
        u = n.cross(F).normalized()
        v = n.cross(u)
        r = 0.079 - 0.033 * sin(pi * t)
        ring(
            track(t),
            r * u,
            r * v,
            0.008 if j in [0, 1] else 0.003,
            w(t),
            gold if j < 2 else pearl,
            15,
            5,
        )
        for k in range(5):
            a = tau * (k + j * 0.379) / 5
            h = u * sin(a) + v * cos(a)
            gem(track(t) + r * h, h, 0.014, w(t))
    f = group(f"Dial.{i}")
    oval(q, 0.126 * X, 0.103 * Y, 0.141 * Z, panel, f, 21, 14)
    face(q + 0.091 * F, X, Z, f, group(f"Mark.{i}"), i, 0.109)
    for j in range(9):
        a = 0.284 * j + 0.374
        b = q + 0.117 * X * cos(a) - 0.119 * Z * sin(a)
        arc(
            [b, b - rand(0.026, 0.117) * Z],
            lambda t: 0.003 * (1.063 - t),
            f,
            pearl,
            6,
            4,
        )

# Two hanging survey chains follow the return flange over the tail.
for s in sides:
    for j in range(2):

        def drape(t):
            u = 0.311 + 0.219 * (t + j)
            return mantle(u, s * 0.241, 0.114) + Z * (0.019 - 0.149 * sin(pi * t))

        for k in range(21):
            t = k / 21
            p = drape(t)
            u = (drape(t + 0.005) - drape(t - 0.005)).normalized()
            v = u.cross(X).normalized() if k % 2 else X
            ring(
                p,
                0.023 * u,
                0.013 * v,
                0.0037,
                ridge(0.311 + 0.219 * (t + j)),
                iron,
                11,
                5,
            )
        p = drape(0)
        ring(p, 0.026 * Y, 0.033 * Z, 0.006, ridge(0.311 + 0.219 * j), gold, 19)
        arc([p, p - 0.113 * s * X], 0.013, ridge(0.311 + 0.219 * j), rust, 6)


mesh.finish("Four lost directions")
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
    key(
        "Root",
        Q(),
        V(
            (
                0.021 * breath + 0.043 * step + 0.143 * hit,
                -0.031 * cos(p)
                + 0.161 * inhale
                - 0.641 * vent
                + 0.187 * recover
                + 0.314 * hit,
                0,
            )
        ),
    )
    key(
        "Mantle",
        Q(
            Z,
            0.043 * sin(p)
            - 0.074 * inhale
            + 0.064 * vent
            - 0.087 * hit
            + 0.118 * trace,
        ),
        Z
        * (
            0.009 * cos(p)
            + 0.014 * step
            + 0.043 * inhale
            + 0.027 * vent
            - 0.014 * back
            - 0.024 * bow
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.093 * breath
            + 0.041 * step
            - 0.169 * inhale
            + 0.068 * vent
            + 0.074 * hit
            + 0.16 * trace
            - 0.071 * kneel,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.117 * cos(p)
            + 0.129 * step
            - 0.211 * inhale
            + 0.116 * vent
            + 0.118 * hit
            - 0.119 * bow,
        ),
    )
    for j in range(6):
        b = sin(p * 2 - j * 1.259)
        key(f"Wave.{j}", Q(), (0.009 + 0.053 * step + 0.019 * vent) * b * F)
    for i, (a, m, q) in enumerate(stalks):
        s = (-1) ** i
        left = cue(2 + i * 3, 19 + i * 4, 32 + i * 2, 49 + i * 3)
        lean = Q(
            Y,
            s
            * (
                0.146 * sin(p + i)
                + 0.086 * step
                - 0.477 * left
                + 0.214 * vent
                - 0.147 * hit
                + 0.323 * trace
                + 0.271 * bow
            ),
        ) @ Q(
            X,
            0.093 * cos(p + i)
            - 0.191 * step
            + 0.133 * left
            + 0.361 * vent
            - 0.181 * hit
            + 0.101 * trace
            + 0.076 * kneel,
        )
        key(f"Stalk.{i}", lean)
        eye = Q(
            X,
            0.071 * sin(p - i * 0.63)
            - 0.119 * step
            + 0.114 * left
            + 0.197 * vent
            - 0.147 * hit
            - 0.117 * trace
            + 0.127 * bow,
        )
        key(f"Eye.{i}", eye)
        key(
            f"Dial.{i}",
            (lean @ eye).inverted()
            @ Q(
                Z,
                s
                * (
                    0.223 * cos(p - 0.62 * i)
                    + 0.167 * step
                    + 0.114 * vent
                    + 0.391 * left
                    - 0.189 * hit
                    + 0.491 * trace
                ),
            ),
        )
        key(
            f"Mark.{i}",
            Q(
                Y,
                0.081 * cos(p + i)
                + 0.126 * step
                + 0.461 * left
                - 0.111 * vent
                + 0.091 * hit
                - 0.141 * trace
                + 0.074 * bow,
            ),
        )


bake(rig, tuple(counts.values()), pose)
