"""Clasp Burr • Graven March. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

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
    "Clasp Burr", bpy.data.armatures.new("Buckle spring")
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
rng = random.Random(155051)
rand = rng.uniform
root = 0.827 * Z
bones["Root"].head = root
bones["Root"].tail = root + 0.136 * Z
head = 0.436 * F + 0.843 * Z
bloom = head + 0.231 * F + 0.174 * Z
joint("Head", head, head + 0.329 * F, "Root")
joint("Burr", bloom, bloom + 0.443 * Z, "Head")
mark = V((0, -0.719, 0.033))
joint("Clasp", mark, mark + 0.211 * Z, "Root")
legs = {}
for i in range(6):
    s = (-1) ** i
    t = i // 2 - 1
    a = 0.356 * s * X + 0.46 * t * F + 0.69 * Z
    k = 0.603 * s * X + 0.606 * t * F + 0.493 * Z
    h = 0.759 * s * X + 0.814 * t * F + 0.086 * Z
    legs[i] = a, k, h, s, t
    joint(f"Leg.{i}", a, k, "Root")
    joint(f"Shin.{i}", k, h, f"Leg.{i}")
    joint(f"Foot.{i}", h, h + 0.091 * s * X, f"Shin.{i}")
    joint(f"Latch.{i}", k.lerp(h, 0.236), k.lerp(h, 0.516), f"Shin.{i}")
for s in sides:
    joint(f"Valve.{s}", root + 0.326 * Z, root + 0.776 * Y + 0.326 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Clasp case",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/muster_thistles/clasp-burr-v1.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.512
shader.inputs["Specular IOR Level"].default_value = 0.277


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


B = group("Root")
H = group("Head")
fuzz = finish("Tyrian silk", (0.431, 0.081, 0.246), 0.174, 0.454)
bud = finish("Burr violet", (0.218, 0.041, 0.208), 0.156, 0.429)
tips = finish("Dew tips", (0.694, 0.394, 0.627), 0.156, 0.237)
iron = finish("Iron thorn", (0.212, 0.153, 0.104), 0.671, 0.346)
gold = finish("Verdigris clasp", (0.444, 0.257, 0.083), 0.763, 0.324)
oil = finish("Strap", (0.093, 0.057, 0.039), 0.106, 0.633)
black = finish("Suture", (0.027, 0.011, 0.017), 0.086, 0.637)
ivy = finish("Receptacle", (0.149, 0.126, 0.049), 0.018, 0.637)


def uv(x, y):
    return (x / 480, 1 - y / 720)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


oval(head + 0.172 * F, 0.353 * X, 0.336 * Y, 0.314 * Z, panel, H, 24, 19, uv(211, 388))
for s in sides:
    p = head + 0.166 * s * X + 0.431 * F - 0.086 * Z
    oval(p, 0.061 * X, 0.031 * Y, 0.064 * Z, black, H, 15, 9)
    bead(p + 0.009 * s * X + 0.031 * F, 0.009, H, tips)
    arc(
        [
            p - 0.104 * Z,
            p - 0.18 * Z + 0.063 * F,
            p - 0.242 * Z + 0.031 * F - 0.087 * s * X,
        ],
        lambda t: 0.046 * (1.031 - t),
        H,
        iron,
        13,
        8,
    )
W = group("Burr")
oval(bloom + 0.086 * Z, 0.287 * X, 0.243 * F, 0.319 * Z, panel, W, 22, 14, uv(336, 242))
# Three courses of hooked involucre scales protect the filament roots.
for i in range(3):
    for j in range(15):
        a = tau * (j + 0.471 * i) / 15
        d = X * cos(a) + Y * sin(a)
        v = d.cross(Z)
        p = bloom + (0.234 - 0.022 * i) * d + (-0.193 + 0.123 * i) * Z
        q = p + rand(0.051, 0.177) * d + rand(0.231, 0.361) * Z

        def leaf(t, u):
            y = 2 * u - 1
            return (
                p.lerp(q, t)
                + 0.067 * sin(pi * t) * d
                + 0.069 * (1 - t * t) * y * v
                - 0.014 * y * y * d,
                w,
                uv(294 + 14 * u, 293 - 61 * t),
            )

        w = W
        grid(9, 5, leaf, panel if j % 3 else ivy, True)
        arc(
            [p, p.lerp(q, 0.5) + 0.073 * d, q, q + 0.031 * d + 0.061 * Z],
            lambda t: 0.009 * (1.021 - t),
            w,
            iron,
            11,
            4,
        )
for layer in range(3):
    for j in range(98):
        a = tau * (j + 0.758 * layer) / 98
        d = X * cos(a) + Y * sin(a)
        q = Z.cross(d)
        radius = rand(0.018, 0.094) + 0.066 * layer
        o = bloom + 0.167 * Z + radius * d
        r = rand(0.006, 0.014)
        z = rand(0.517, 0.673) - 0.098 * layer
        c = o + z * Z + rand(0.031, 0.163) * d + rand(-0.076, 0.058) * q
        arc(
            [o, o.lerp(c, 0.43) - 0.056 * d, o.lerp(c, 0.821) + 0.021 * d, c],
            lambda t: r * (1.038 - t),
            W,
            [fuzz, bud, panel][j % 3],
            10,
            4,
            lambda t, v: uv(327 + 14 * v, 138 - 76 * t),
        )
        if j % 6 == 0:
            bead(c, 0.004, W, tips)

oval(root + 0.159 * Y, 0.491 * X, 0.753 * Y, 0.452 * Z, panel, B, 26, 18, uv(161, 385))


def carapace(t, v):
    y = 0.193 + 0.838 * cos(pi * t)
    r = 0.49 * max(0, sin(pi * t)) ** 0.756
    a = 1.816 * v
    return (
        root
        + y * Y
        + (0.013 + r * sin(a)) * s * X
        + (0.129 + r * 1.071 * cos(a) + 0.042 * sin(5 * v)) * Z
    )


for s in sides:
    w = group(f"Valve.{s}")
    grid(
        31,
        28,
        lambda t, v: (carapace(t, v), w, uv(136 + 36 * cos(pi * t), 227 + 61 * v)),
        panel,
        s > 0,
    )
    tube(lambda t: carapace(t, 0), 0.014, w, iron, 43, 6)
    tube(lambda t: carapace(t, 1), 0.026, w, iron, 38, 7)
    for k in [0.288, 0.706]:
        tube(lambda t: carapace(t, k), 0.022, w, oil, 31, 7)
        for i in range(13):
            bead(carapace((i + 0.5) / 13, k), 0.023, w, gold)
        for i in [-1, 1]:
            tube(
                lambda t: carapace(0.379 + 0.113 * t, k + i * 0.053),
                0.012,
                w,
                gold,
                13,
                5,
            )
            tube(
                lambda t: carapace(0.435 + 0.057 * i, k - 0.053 + 0.106 * t),
                0.012,
                w,
                gold,
                12,
                5,
            )
        tube(
            lambda t: carapace(0.383 + 0.104 * t, k) + 0.028 * Z, 0.008, w, gold, 11, 5
        )
tube(lambda t: carapace(t, 0) - 0.013 * X - 0.026 * Z, 0.029, B, black, 51, 7)
for i, (a, k, h, s, t) in legs.items():
    u = group(f"Leg.{i}")
    v = group(f"Shin.{i}")
    g = group(f"Foot.{i}")
    w = group(f"Latch.{i}")
    d = (s * X + 0.674 * t * F).normalized()
    q = Z.cross(d)
    for o, b, j, r in [(a, k, u, 0.069), (k, h, v, 0.056)]:
        f = (b - o).normalized()
        e = f.cross(q)
        arc(
            [o, b],
            lambda x: r * (1.031 - 0.253 * x),
            j,
            panel,
            13,
            10,
            lambda x, y: uv(137 + 24 * y, 397 + 97 * x),
        )
        oval(o, r * 1.14 * X, r * 1.14 * Y, r * 1.26 * Z, iron, j, 12, 8)
        for z in [0.047, 0.921]:
            ring(o.lerp(b, z), q * r, e * r, 0.009, j, gold, 13, 6)
        for z in [0.217, 0.431, 0.658, 0.796]:
            bead(o.lerp(b, z) + e * r * (1 - 0.191 * z), 0.013, j, black)
    x = k.lerp(h, 0.236) + e * 0.069
    for m in sides:
        arc([x + 0.058 * m * q, x + 0.147 * f + 0.058 * m * q], 0.014, w, gold)
        y = x + 0.073 * (1 + m) * f
        arc([y - 0.058 * q, y + 0.058 * q], 0.014, w, gold)
    arc([x, x + 0.066 * f + 0.019 * e, x + 0.163 * f], 0.012, w, iron)
    oval(h - 0.023 * Z, 0.066 * d, 0.041 * q, 0.063 * Z, oil, g, 13, 8)
    for j in sides:
        arc(
            [
                h,
                h + 0.082 * d + 0.028 * j * q - 0.016 * Z,
                h + 0.143 * d + 0.044 * j * q - 0.079 * Z,
            ],
            lambda u: 0.023 * (1.063 - u),
            g,
            iron,
            9,
            7,
        )
for j in range(24):
    a = tau * j / 24
    d = cos(a) * X + sin(a) * F
    p = mark + rand(0.067, 0.179) * d
    arc(
        [p, p + 0.147 * d + 0.085 * Z, p + 0.218 * d + 0.121 * Z],
        lambda t: 0.009 * (1.068 - t),
        group("Clasp"),
        fuzz,
        7,
        4,
    )

mesh.finish("Buckle spring")
counts = dict(Idle=105, Move=41, Attack=82, Hit=25, Victory=96, Yield=77)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    walk = float(name == "Move")
    sniff = beat("Idle", 0.084, 0.293, 0.478, 0.873)
    load = cue(4, 19, 24, 29)
    free = cue(12, 23, 35, 42)
    jump = cue(27, 33, 34, 40)
    move = cue(26, 41, 46, 71)
    snap = cue(32, 42, 45, 62)
    recoil = beat("Hit", 0.027, 0.161, 0.271, 0.612)
    rattle = beat("Hit", 0.202, 0.464, 0.533, 0.938)
    fan = beat("Victory", 0.046, 0.278, 0.728, 0.956)
    shine = beat("Victory", 0.287, 0.412, 0.614, 0.812)
    sink = beat("Yield", 0.058, 0.724)
    fall = beat("Yield", 0.321, 0.964)
    travel = move * 1.209 * F + jump * 0.459 * Z
    shift = travel + V(
        (
            0.013 * sin(p) + 0.036 * walk * cos(p) - 0.079 * recoil,
            0.017 * cos(p) + 0.099 * load + 0.073 * recoil,
            0.019 * sin(2 * p)
            - 0.051 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.113 * load
            - 0.091 * snap
            - 0.059 * recoil
            + 0.057 * fan
            - 0.267 * sink,
        )
    )
    key("Root", Q(), shift)
    key(
        "Head",
        Q(
            Z,
            0.051 * sin(p)
            + 0.216 * sniff
            - 0.187 * load
            + 0.166 * jump
            - 0.248 * recoil
            + 0.319 * fan,
        )
        @ Q(
            X,
            0.036 * cos(p)
            + 0.091 * walk
            - 0.234 * free
            + 0.307 * snap
            - 0.233 * recoil
            + 0.098 * rattle
            - 0.299 * shine
            + 0.391 * fall,
        ),
    )
    key(
        "Burr",
        Q(
            Y,
            0.066 * cos(2 * p)
            + 0.096 * walk * sin(p)
            + 0.236 * sniff
            - 0.249 * jump
            + 0.244 * snap
            - 0.349 * recoil
            + 0.396 * fan
            - 0.346 * fall,
        )
        @ Q(
            X,
            0.081 * sin(p)
            - 0.203 * load
            - 0.264 * jump
            + 0.283 * snap
            - 0.173 * rattle
            + 0.253 * shine
            + 0.263 * fall,
        ),
    )
    for s in sides:
        key(
            f"Valve.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.013 * sin(2 * p)
                    + 0.067 * walk * sin(p + s)
                    + 0.339 * free
                    + 0.094 * recoil
                    + 0.278 * fan
                    + 0.03 * sink
                ),
            ),
        )
    for i, (a, k, h, s, tier) in legs.items():
        phase = p + pi * ((i + i // 2) % 2) + 0.093 * tier
        target = (
            h
            + travel
            + walk * (0.204 * cos(phase) * Y + 0.138 * max(0, sin(phase)) ** 2 * Z)
            + 0.117 * s * X * sink
            + 0.085 * jump * Z
        )
        u, v, slide = solve(
            a, k, h, a + shift, target, s * X + 0.287 * Z + tier * 0.489 * F
        )
        key(f"Leg.{i}", u, slide)
        key(f"Shin.{i}", u.inverted() @ v)
        key(f"Foot.{i}", v.inverted())
        key(
            f"Latch.{i}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.024 * cos(2 * p + i)
                    + 0.084 * walk * sin(phase)
                    + 1.061 * free
                    + 0.391 * recoil
                    + 0.513 * shine
                    + 0.163 * fall
                ),
            ),
        )
    key("Clasp", Q(), travel - shift)
    b = rig.pose.bones["Clasp"]
    b.scale = (0.002 + 0.998 * cue(40, 42, 45, 58),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
