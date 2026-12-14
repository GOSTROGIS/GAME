"""Notchbill • Third mark. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Notchbill", bpy.data.armatures.new("Hearthmere"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(5710)
rand = rng.uniform
root = V((0, 0.036, 0.877))
chest = V((0, -0.147, 0.971))
neck = V((0, -0.319, 1.114))
head = V((0, -0.483, 1.331))
tail = V((0, 0.406, 0.854))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + 0.169 * F, "Neck")
joint("Jaw", head + 0.093 * F - 0.064 * Z, head + 0.476 * F - 0.391 * Z, "Head")
joint("Tail", tail, tail + 0.571 * Y - 0.287 * Z, "Root")
legs = {}
for s in sides:
    a = root + s * 0.107 * X + 0.037 * s * Y
    h = V((s * 0.137, 0.211 + 0.123 * s, 0.476))
    p = V((s * 0.164, -0.061 + 0.147 * s, 0.076))
    legs[s] = a, h, p
    joint(f"Leg.{s}", a, h, "Root")
    joint(f"Shin.{s}", h, p, f"Leg.{s}")
    joint(f"Foot.{s}", p, p + 0.137 * F, f"Shin.{s}")
    p = chest + 0.176 * s * X + 0.081 * Z
    joint(f"Wing.{s}", p, p + 0.309 * Y, "Chest")
    joint(f"Quill.{s}", p + 0.309 * Y, p + 0.627 * Y - 0.181 * Z, f"Wing.{s}")
for i in range(3):
    p = V((0.037 * (-1) ** i, -0.529 - 0.511 * i, 0.014))
    joint(f"Print.{i}", p, p + 0.139 * F, "Root")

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
panel = mesh.front = shale("Ration brown", (1.341, 0.871, 0.591))
pen = finish("Speckled flank", (0.209, 0.096, 0.037), 0.146, 0.613)
cream = finish("Cream wing", (0.619, 0.449, 0.316), 0.149, 0.609)
inked = finish("Ink bib", (0.039, 0.021, 0.018), 0.181, 0.627)
pupil = finish("Dark eye", (0.007, 0.004, 0.003), 0.413, 0.093)
iris = finish("Iris", (0.263, 0.116, 0.041), 0.381, 0.149)
gold = finish("Worn brass", (0.536, 0.267, 0.077), 0.719, 0.346)
claw = finish("Black talon", (0.019, 0.011, 0.009), 0.249, 0.419)
mark = finish("Mark", (0.013, 0.006, 0.003), 0.447, 0.433)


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
        cream if m == panel else pen,
        n,
        5,
    )
    if r > 0.053:
        for s in [0, 1]:
            tube(lambda t: page(t, s), 0.0019, w, pen, n, 4)


oval(root + 0.067 * Y + 0.063 * Z, 0.256 * X, 0.553 * Y, 0.266 * Z, panel, R, 34, 21)
oval(chest, 0.231 * X, 0.294 * Y, 0.273 * Z, cream, C, 31, 19)
arc(
    [chest, neck, head],
    lambda t: 0.207 - 0.084 * t,
    lambda t: mix("Chest", "Neck", ease((t - 0.241) / 0.356)),
    panel,
    37,
    23,
)
oval(head, 0.163 * X, 0.213 * Y, 0.163 * Z, panel, H, 32, 19)
for s in sides:
    for i in range(14):
        a = (i + 0.39) / 14 * pi
        d = F * cos(a) + Z * sin(a)
        p = head + 0.083 * s * X + 0.132 * d
        feather(
            p,
            0.136 * Y + 0.016 * Z + 0.049 * s * X,
            Z - 0.341 * X * s,
            0.034,
            H,
            pen if i % 2 else inked,
        )
    eye = head + 0.147 * s * X + 0.063 * F + 0.019 * Z
    arc(
        [eye + 0.086 * F - 0.047 * Z, eye, eye + 0.217 * Y + 0.049 * Z],
        lambda t: 0.049 * sin(pi * t),
        H,
        inked,
        19,
    )
    arc(
        [eye + 0.069 * F, eye + 0.046 * Z, eye + 0.201 * Y + 0.084 * Z],
        lambda t: 0.018 * sin(pi * t),
        H,
        cream,
        21,
    )
    arc(
        [eye + 0.049 * F - 0.031 * Z, eye - 0.033 * Z, eye + 0.176 * Y - 0.046 * Z],
        lambda t: 0.009 * sin(pi * t),
        H,
        cream,
        19,
    )
    oval(eye + 0.019 * s * X, 0.023 * X, 0.043 * Y, 0.041 * Z, iris, H)
    oval(eye + 0.033 * s * X, 0.018 * X, 0.031 * Y, 0.033 * Z, pupil, H)
    bead(eye + 0.049 * s * X + 0.011 * F + 0.014 * Z, 0.007, H, cream)
for i in range(16):
    a = i * tau / 16
    for j in range(6):
        t = j / 6
        p = neck - 0.047 * Y + 0.161 * (X * sin(a) + Y * cos(a)) + 0.287 * t * Z
        feather(
            p,
            0.076 * Y - 0.166 * Z + 0.039 * sin(a) * X,
            X * cos(a) - Y * sin(a),
            0.036,
            N,
            inked if i % 3 == 1 else (cream if i % 3 == 0 else pen),
        )
for i in range(12):
    a = (i - 5.5) * 0.103
    p = neck - 0.056 * Z + 0.193 * (X * sin(a) - Y * cos(a))
    feather(p, 0.156 * Y - 0.291 * Z, X, 0.026, C, inked)
for i in range(2):
    p = head + 0.119 * F - (0.041 + i * 0.039) * Z
    t = head + 0.611 * F - 0.454 * Z
    w = H if not i else J
    arc([p, p.lerp(t, 0.534)], lambda x: 0.057 - 0.029 * x, w, pen, 17, 11)
    if i == 0:
        arc(
            [p.lerp(t, 0.421), p.lerp(t, 0.764)],
            lambda x: 0.033 - 0.016 * x,
            w,
            gold,
            12,
            11,
        )
        arc([p.lerp(t, 0.814), t], lambda x: 0.019 * (1.019 - x), w, gold, 13, 11)
    else:
        arc([p.lerp(t, 0.453), t], lambda x: 0.021 * (1.031 - x), w, gold, 21, 9)

for s in sides:
    b = group(f"Wing.{s}")
    u = group(f"Quill.{s}")
    p = chest + s * 0.174 * X + 0.022 * Z
    oval(p + 0.177 * Y, 0.099 * X, 0.317 * Y, 0.193 * Z, panel, b, 26, 17)
    for j in range(7):
        for k in range(10):
            v = (k + 0.34 * (j % 2)) / 10
            t = j / 7
            q = (
                p
                + Y * (0.073 * j - 0.056)
                + s
                * X
                * (0.098 + 0.026 * sin(pi * t) - 0.137 * abs(v - 0.5) - 0.051 * t)
                + Z * ((v - 0.5) * 0.413 - 0.077 * t)
            )
            w = mix(f"Wing.{s}", f"Quill.{s}", ease((t - 0.409) / 0.439))
            d = Y * (0.216 + 0.176 * t) - Z * (0.143 - 0.041 * v) + 0.021 * s * X
            feather(q, d, Z + 0.281 * X * s, 0.044, w, inked if k % 2 else pen)
            feather(
                q + 0.009 * s * X + 0.014 * Z,
                d * 0.71,
                Z,
                0.033,
                w,
                cream if (j + k) % 3 == 0 else panel,
            )
    for i in range(15):
        a = tau * i / 15
        p = tail + 0.069 * Z * cos(a) + 0.137 * X * sin(a)
        feather(
            p,
            0.531 * Y + 0.067 * X * sin(a) - 0.234 * Z,
            X,
            0.049,
            group("Tail"),
            pen if i % 2 else panel,
        )

for s, (a, k, p) in legs.items():
    for n, b, e in [(f"Leg.{s}", a, k), (f"Shin.{s}", k, p)]:
        w = group(n)
        arc([b, e], lambda t: 0.026 - 0.011 * sin(t * pi), w, pen, 19, 11)
        v = (e - b).normalized()
        x = v.cross(F).normalized()
        y = v.cross(x)
        for j in range(11):
            t = 0.197 + j * 0.071
            r = 0.028 - 0.011 * sin(pi * t)
            ring(b.lerp(e, t), r * x, r * y, 0.002, w, inked, 13, 5)
        oval(b, 0.033 * X, 0.032 * Y, 0.041 * Z, pen, w)
    w = group(f"Foot.{s}")
    oval(p - 0.031 * Z, 0.031 * X, 0.039 * Y, 0.045 * Z, pen, w, 15, 12)
    for d in [F, X * 0.573 + 0.719 * F, -0.631 * X + 0.762 * F, -0.661 * F]:
        h = p + 0.131 * d - 0.043 * Z
        q = p + 0.219 * d - 0.047 * Z
        arc(
            [p, p + 0.033 * d - 0.029 * Z, h, q],
            lambda t: 0.021 - 0.011 * t,
            w,
            pen,
            12,
            9,
        )
        oval(h, 0.017 * X, 0.015 * Y, 0.019 * Z, inked, w)
        arc(
            [q, q + 0.039 * d, q + 0.053 * d - 0.027 * Z],
            lambda t: 0.012 * (1 - t * 0.989),
            w,
            claw,
        )


for i in range(3):
    p = V((0.037 * (-1) ** i, -0.529 - 0.511 * i, 0.014))
    w = group(f"Print.{i}")
    for d in [F, X * 0.573 + 0.719 * F, -0.631 * X + 0.762 * F, -0.661 * F]:
        arc([p, p + 0.316 * d], lambda t: 0.013 * (1.016 - t), w, mark)
    if i == 2:
        ring(p, 0.361 * X, 0.361 * Y, 0.009, w, gold)
mesh.finish("A third mark")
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
            0.017 * breath + 0.047 * step * cos(p) + 0.067 * hit - 0.046 * inhale,
            -0.044 * breath + 0.091 * inhale - 0.311 * vent + 0.146 * hit,
            -0.021
            + 0.013 * breath
            + 0.019 * step * sin(p * 2)
            - 0.041 * step
            - 0.113 * inhale
            - 0.148 * vent
            - 0.093 * back
            - 0.236 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Chest",
        Q(
            X,
            0.041 * cos(p)
            + 0.109 * step
            - 0.193 * inhale
            + 0.467 * vent
            - 0.117 * hit
            - 0.189 * trace
            + 0.339 * bow,
        )
        @ Q(Z, 0.089 * breath - 0.167 * inhale + 0.137 * vent + 0.133 * hit),
    )
    key(
        "Neck",
        Q(
            X,
            0.074 * breath
            + 0.081 * step
            - 0.219 * inhale
            + 0.331 * vent
            - 0.107 * hit
            + 0.109 * trace
            + 0.13 * kneel,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.269 * sin(p)
            + 0.136 * step
            - 0.376 * inhale
            - 0.146 * vent
            + 0.229 * hit
            + 0.327 * trace,
        )
        @ Q(
            X,
            0.066 * cos(p)
            + 0.094 * step
            + 0.126 * inhale
            - 0.861 * vent
            - 0.169 * hit
            - 0.221 * listen
            + 0.131 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.026
            + 0.023 * breath
            + 0.057 * step
            + 0.136 * inhale
            + 0.219 * cue(24, 39, 39.2, 49)
            + 0.161 * hit
            + 0.129 * listen,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.171 * cos(p)
            + 0.174 * step
            + 0.127 * inhale
            + 0.183 * vent
            + 0.117 * trace
            + 0.187 * kneel,
        )
        @ Q(Z, 0.189 * breath - 0.123 * step - 0.161 * hit),
    )
    for i in range(3):
        n = f"Print.{i}"
        key(n, Q(), -offset)
        b = rig.pose.bones[n]
        frame = 11 + i * 19
        b.scale = V((1, 1, 1)) * (
            0.0001 + cue(frame - 7, frame, frame + 0.01, frame + 22)
        )
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, h, pad) in legs.items():
        fan = cue(8 + s * 3, 21 + s * 4, 36 + s * 4, 68)
        key(
            f"Wing.{s}",
            Q(
                Z,
                -s
                * (
                    0.069
                    + 0.063 * breath
                    + 0.183 * step
                    + 0.866 * fan
                    + 0.213 * hit
                    + 0.811 * trace
                ),
            )
            @ Q(X, 0.044 * breath + 0.281 * fan + 0.131 * trace),
        )
        key(
            f"Quill.{s}",
            Q(
                Y,
                -s
                * (
                    0.061 * cos(p + s)
                    + 0.111 * step
                    + 0.641 * fan
                    + 0.184 * hit
                    + 0.246 * trace
                ),
            ),
        )
        f = p + pi * (s < 0)
        lift = step * max(0, sin(f)) ** 2
        lift += float(s < 0) * (
            float(name == "Idle") * (0.797 + 0.131 * breath)
            + cue(0, 6, 6.1, 11)
            + cue(17, 24, 24.1, 30)
            + cue(36, 44, 44.1, 49)
            + 0.614 * trace
        )
        to = pad + 0.209 * step * cos(f) * F + 0.29 * lift * Z + 0.246 * lift * F
        u, v, slide = solve(a, h, pad, a + offset, to, Y + s * 0.13 * X)
        key(f"Leg.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted() @ Q(X, 0.441 * lift))


bake(rig, tuple(counts.values()), pose)
