"""Furnace Louse • Heat recoil. Blender 4.3 -- model.glb."""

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
    "Furnace Louse", bpy.data.armatures.new("Kilnforged")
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
rng = random.Random(4010)
rand = rng.uniform
root = V((0, 0.03, 0.623))
head = V((0, -0.706, 0.532))
bones["Root"].head = root
bones["Root"].tail = head
joint("Head", head, head + 0.416 * F - 0.111 * Z, "Root")
legs = {}
fins = {}
for s in sides:
    a = head + s * 0.102 * X + 0.231 * F - 0.076 * Z
    joint(f"Mandible.{s}", a, a + 0.267 * F - 0.156 * Z, "Head")
    a = head + s * 0.124 * X + 0.047 * F + 0.021 * Z
    joint(f"Feeler.{s}", a, a + 0.346 * s * X + 0.331 * F, "Head")
    for j in range(5):
        t = j / 4
        a = V(
            (
                s * (0.349 + 0.074 * sin(t * pi)),
                -0.59 + t * 1.209,
                0.529 + 0.028 * sin(t * pi),
            )
        )
        k = V(
            (
                s * (0.637 + 0.139 * sin(t * pi)),
                -0.763 + 1.487 * t,
                0.457 + 0.019 * cos(j),
            )
        )
        p = V((s * (0.831 + 0.247 * sin(t * pi)), -1.029 + t * 2.009, 0.035))
        legs[s, j] = a, k, p
        joint(f"Link.{s}.{j}", a, k, "Root")
        joint(f"Shin.{s}.{j}", k, p, f"Link.{s}.{j}")
        joint(f"Foot.{s}.{j}", p, p + 0.067 * s * X, f"Shin.{s}.{j}")
    for j in range(10):
        p = V((s * (0.419 + 0.068 * sin(pi * j / 9)), -0.573 + j * 0.131, 0.632))
        fins[s, j] = p
        joint(f"Fin.{s}.{j}", p, p + 0.174 * Z, "Root")
        joint(f"Heat.{s}.{j}", p + 0.066 * Z, p + 0.137 * Z, f"Fin.{s}.{j}")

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
    bs.inputs["Roughness"].default_value = 0.461
    bs.inputs["Metallic"].default_value = 0.623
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
        + 0.188 * h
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


panel = mesh.front = stone("Fire iron", (0.309, 0.251, 0.227), 7514)
ash = finish("Soot", (0.019, 0.014, 0.011), 0.239, 0.57)
gold = finish("Copper rim", (0.211, 0.1, 0.033), 0.781, 0.386)
bone = finish("Pit tooth", (0.517, 0.383, 0.261), 0.121, 0.631)
hot = finish("Ember gap", (0.643, 0.12, 0.007), glow=1.359)
heat = finish("White heat", (0.991, 0.479, 0.039), glow=3.418)
for m, color in [(hot, (0.491, 0.031, 0.005, 1)), (heat, (0.964, 0.343, 0.015, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
rust = finish("Rust welt", (0.114, 0.057, 0.009), 0.513, 0.476)
dark = finish("Carbon", (0.064, 0.047, 0.034), 0.657, 0.437)
W = group("Root")
H = group("Head")


def collar(p, d, r, w):
    u = d.orthogonal().normalized()
    v = d.normalized().cross(u)
    ring(p, r * u, r * v, 0.008, w, dark, 21, 6)
    ring(p - 0.012 * d.normalized(), r * u, r * v, 0.003, w, gold, 21, 5)
    for i in range(8):
        q = p + r * (cos(i * pi / 4) * u + sin(i * pi / 4) * v)
        bead(q, 0.009, w, rust)


def steel(seq, rad, w):
    def fn(t):
        return path(seq, t)

    r = lambda t: mesh.smooth(rad, t * (len(rad) - 1))
    tube(fn, r, w, panel, 23, 13, lambda t, v: (t, v))
    for j in range(5):

        def seam(t):
            d = (fn(min(1, t + 0.001)) - fn(max(0, t - 0.001))).normalized()
            u = d.cross(Y).normalized()
            v = d.cross(u)
            return fn(t) + r(t) * (u * cos(tau * j / 5) + v * sin(tau * j / 5))

        tube(seam, lambda t: r(t) * 0.061, w, rust if j % 2 else dark, 19, 5)


# The back and belly meet along the hot iron welt. Ten overlapping tergites,
# each with its own inner arch and a riveted belly plate.
def hull(t, v, d=0):
    a = tau * v
    x, y, z = profile(
        [
            (0.267, -0.793, 0.193),
            (0.349, -0.683, 0.294),
            (0.429, -0.541, 0.386),
            (0.471, -0.24, 0.441),
            (0.481, 0.119, 0.452),
            (0.451, 0.419, 0.418),
            (0.402, 0.638, 0.353),
            (0.321, 0.804, 0.259),
            (0.098, 0.928, 0.098),
        ],
        t,
    )
    return V(
        ((x + d) * sin(a), y, 0.624 + (z + d) * cos(a) * (1 if cos(a) > 0 else 0.649))
    )


grid(39, 68, lambda t, v: (hull(t, v, -0.012), W, (t, v)), ash)
for j in range(13):
    t0 = j / 13

    def arch(t, v):
        return hull(
            t0 + (t + 0.083 * sin(v * tau)) / 13,
            v,
            0.024 * sin(pi * t) + 0.008 * cos(19 * pi * v),
        )

    grid(
        9,
        44,
        lambda t, v: (arch(t, v * 0.576 - 0.288), W, (t * 0.154 + j * 0.058, v)),
        panel,
    )
    grid(
        8,
        39,
        lambda t, v: (
            arch(t, 0.281 + 0.438 * v),
            W,
            (t * 0.197 + j * 0.041, v * 0.513),
        ),
        dark,
    )
    for t in [0.057, 0.907]:
        tube(lambda v: arch(t, v), 0.008, W, rust if t < 0.5 else dark, 57)
    for i in range(15):
        v = i / 15
        bead(arch(0.173, v), 0.008, W, gold)
    for s in sides:
        p = arch(0.553, s * 0.049)
        ring(p, 0.026 * X, 0.051 * Y, 0.012, W, dark, 24)
        arc([p + 0.054 * Y, p + 0.022 * Z, p - 0.054 * Y], 0.009, W, gold, 13)
for s in sides:
    tube(lambda t: hull(t, s * 0.229, 0.022), 0.016, W, dark, 37, 7)
    for j in range(10):
        p = fins[s, j]
        w = group(f"Fin.{s}.{j}")
        a = p + 0.041 * Y
        oval(a + 0.119 * Z, 0.041 * X, 0.061 * Y, 0.136 * Z, hot, w, 16, 12)
        c = p + 0.041 * s * X
        steel(
            [c - 0.061 * Z, c, c + 0.037 * Z + 0.021 * s * X], [0.031, 0.051, 0.038], w
        )
        oval(c + 0.049 * Z, 0.037 * X, 0.043 * Y, 0.058 * Z, ash, w)
        # Paired roots in the socket beneath each incisor.
        for v in sides:
            arc([c + 0.071 * Z, c + 0.024 * v * Y - 0.029 * Z], 0.011, w, bone)
        d = c + 0.194 * Z + 0.033 * s * X + 0.038 * Y
        arc(
            [c + 0.027 * Z, c + 0.083 * Z + 0.023 * s * X, d],
            lambda u: 0.026 + 0.013 * sin(3 * u),
            w,
            bone,
            18,
            9,
        )
        oval(d, 0.026 * X, 0.031 * Y, 0.014 * Z, bone, w)
        arc([c + 0.093 * Z + 0.061 * s * X, d + 0.027 * s * X], 0.0019, w, rust)
        arc(
            [
                p - 0.048 * Y - 0.024 * Z,
                p - 0.037 * Y + 0.147 * Z,
                p - 0.057 * s * X - 0.044 * Y + 0.241 * Z,
            ],
            0.014,
            w,
            dark,
            19,
        )
        hw = group(f"Heat.{s}.{j}")
        oval(
            c + 0.114 * Z + 0.037 * s * X,
            0.023 * X,
            0.021 * Y,
            0.101 * Z,
            heat,
            hw,
            13,
            9,
        )

# A honeycomb screen behind matching horn covers lets the furnace glare through.
oval(head, 0.274 * X, 0.288 * Y, 0.174 * Z, dark, H, 27, 15)
for j in range(5):
    p = head + 0.054 * j * F + 0.113 * Z
    r = 0.282 - 0.018 * j
    tube(
        lambda t: p
        + r * X * cos(pi * t)
        + 0.081 * sin(t * pi) * Z
        - 0.073 * sin(t * pi) * F,
        0.029,
        H,
        panel,
        27,
        9,
        lambda t, v: (v, t),
    )
for row in range(4):
    for j in range(9 - row):
        p = (
            head
            + 0.039 * (j - 4 + 0.5 * row) * X
            + 0.274 * F
            + (0.091 - 0.033 * row) * Z
        )
        ring(p, 0.019 * X, 0.019 * Z, 0.004, H, rust, 6, 5)
        bead(p + 0.013 * Y, 0.014, H, ash)
for s in sides:
    p = head + s * 0.163 * X + 0.207 * F - 0.026 * Z
    oval(p, 0.047 * X, 0.052 * Y, 0.041 * Z, ash, H, 17, 11)
    for j in range(4):
        bead(p + 0.044 * F + 0.019 * (j - 1.5) * X, 0.006, H, hot)
    a = head + s * 0.102 * X + 0.231 * F - 0.076 * Z
    w = group(f"Mandible.{s}")
    oval(a, 0.077 * X, 0.078 * Y, 0.061 * Z, ash, H)
    collar(a + 0.054 * F, F, 0.046, H)
    steel(
        [
            a,
            a + 0.031 * s * X + 0.127 * F - 0.034 * Z,
            a + 0.261 * F - 0.066 * s * X - 0.147 * Z,
        ],
        [0.057, 0.042, 0.001],
        w,
    )
    for j in range(3):
        v = 0.04 * j + 0.079
        p = a + v * F - 0.016 * Z
        collar(p + 0.016 * s * X - 0.026 * Z, F, 0.046 - 0.005 * j, w)
    a = head + s * 0.124 * X + 0.047 * F + 0.021 * Z
    w = group(f"Feeler.{s}")

    def wire(t):
        return (
            a
            + s * 0.481 * t * X
            + (0.257 * sin(t * pi * 0.5) + 0.118 * t) * F
            + (0.101 * sin(pi * t) - 0.138 * t) * Z
        )

    tube(wire, lambda t: 0.017 - 0.011 * t, w, dark, 31, 8)
    for j in range(14):
        t = 0.073 * j
        d = (wire(t + 0.02) - wire(t)).normalized()
        u = d.cross(Z).normalized()
        ring(
            wire(t),
            (0.017 - 0.011 * t) * u,
            (0.017 - 0.011 * t) * d.cross(u),
            0.0026,
            w,
            rust,
            13,
            5,
        )


for (s, j), (a, k, p) in legs.items():
    # Fixed ball races surround the root of each animated link on the return side.
    oval(a, 0.151 * X, 0.129 * Y, 0.118 * Z, ash, W, 17, 12)
    collar(a + s * 0.091 * X, s * X, 0.112, W)
    collar(a + s * 0.073 * X, s * X, 0.122, W)
    w = group(f"Link.{s}.{j}")
    steel([a, a.lerp(k, 0.51) + 0.043 * Z, k], [0.091, 0.103, 0.067], w)
    for i in range(3):
        t = 0.476 + 0.163 * i
        collar(a.lerp(k, t) + 0.041 * sin(t * pi) * Z, k - a, 0.113 - 0.014 * i, w)
    w = group(f"Shin.{s}.{j}")
    oval(k, 0.082 * X, 0.094 * Y, 0.094 * Z, dark, w)
    collar(k + 0.073 * s * X, s * X, 0.049, w)
    bead(k + 0.084 * s * X, 0.027, w, rust)

    def leg(t):
        return k.lerp(p, t) + 0.046 * sin(pi * t) * s * X

    steel([k, leg(0.45), p], [0.093, 0.067, 0.003], w)
    for t in [0.131, 0.201, 0.511]:
        collar(leg(t), p - k, 0.094 - 0.062 * t, w)
    for i in range(6):
        p0 = leg(0.207 + 0.047 * i) + 0.067 * F
        bead(p0, 0.008, w, gold)
    w = group(f"Foot.{s}.{j}")
    arc(
        [p + 0.043 * Z, p, p + 0.007 * s * X - 0.025 * Z],
        lambda t: 0.016 - 0.009 * t,
        w,
        dark,
        7,
        6,
    )
    oval(
        p + 0.007 * s * X - 0.027 * Z, 0.013 * X, 0.014 * Y, 0.0077 * Z, rust, w, 11, 8
    )

mesh.finish("Heat recoil")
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
    recoil = cue(49, 63, 66, 91)
    offset = V(
        (
            0.026 * breath + 0.037 * step * cos(p) + 0.038 * hit,
            -0.017 * breath
            + 0.086 * inhale
            - 0.287 * vent
            + 0.214 * recoil
            + 0.131 * hit,
            0.024 * cos(p)
            - 0.036 * step
            - 0.081 * inhale
            + 0.029 * vent
            - 0.092 * back
            + 0.057 * trace
            - 0.201 * kneel,
        )
    )
    key("Root", Q(), offset)
    key(
        "Head",
        Q(
            Z,
            0.067 * sin(p)
            - 0.138 * inhale
            + 0.129 * vent
            - 0.194 * hit
            + 0.271 * trace,
        )
        @ Q(
            X,
            -0.064 * breath
            - 0.148 * inhale
            + 0.122 * vent
            - 0.191 * recoil
            - 0.181 * hit
            - 0.219 * trace
            + 0.054 * bow,
        ),
    )
    for s in sides:
        key(
            f"Mandible.{s}",
            Q(
                Z,
                s
                * (
                    0.111
                    + 0.097 * breath
                    + 0.114 * step
                    + 0.641 * inhale
                    - 0.286 * vent
                    + 0.274 * hit
                    + 0.393 * trace
                    + 0.071 * bow
                ),
            )
            @ Q(X, 0.046 * breath - 0.096 * inhale + 0.147 * vent + 0.111 * kneel),
        )
        key(
            f"Feeler.{s}",
            Q(
                Z,
                s
                * (
                    0.133 * sin(3 * p + s)
                    + 0.147 * step
                    + 0.31 * inhale
                    - 0.239 * vent
                    + 0.282 * hit
                    + 0.156 * trace
                    - 0.136 * bow
                ),
            )
            @ Q(
                X,
                0.127 * sin(p + s)
                - 0.151 * step
                + 0.134 * inhale
                - 0.158 * vent
                + 0.138 * hit
                + 0.079 * trace,
            ),
        )
    for (s, i), pos in fins.items():
        f = 13 + 4 * i
        flash = cue(f - 8, f, f + 0.01, 64 + i * 2)
        key(
            f"Fin.{s}.{i}",
            Q(
                Y,
                s
                * (
                    0.066 * cos(4 * p - i * 0.63)
                    + 0.071 * step
                    + 0.149 * flash
                    + 0.117 * hit
                    - 0.097 * trace
                    + 0.118 * bow
                ),
            ),
        )
        n = f"Heat.{s}.{i}"
        key(n)
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.0001 + flash)
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for (s, j), (a, k, pad) in legs.items():
        phase = 2 * p + j * pi * 0.4 + pi * (s < 0)
        lift = max(0, sin(phase)) ** 2
        to = pad + step * (0.146 * cos(phase) * F + 0.119 * lift * Z)
        if j == 0:
            to += trace * (0.167 * F + 0.113 * Z)
        u, v, shift = solve(a, k, pad, a + offset, to, s * 0.797 * X + 0.791 * Z)
        key(f"Link.{s}.{j}", u, shift)
        key(f"Shin.{s}.{j}", u.inverted() @ v)
        key(f"Foot.{s}.{j}", v.inverted())


bake(rig, tuple(counts.values()), pose)
