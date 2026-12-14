"""Nerve Gardener • Nerve Graft. Blender 4.3 -- model.glb."""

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
    "Nerve Gardener", bpy.data.armatures.new("Graven March")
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
rng = random.Random(4610)
rand = rng.uniform
root = V((0, 0, 1.12))
chest = V((0, -0.029, 1.239))
head = V((0, -0.151, 1.843))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.216 * Z, "Chest")
joint("Crown", head + 0.163 * Z, head + 0.39 * Z, "Head")
legs = {}
arms = {}
tips = {}
vines = {}
for s in sides:
    hip = V((s * 0.113, 0.041 * s, 1.124))
    knee = V((s * 0.198, -0.219 + 0.052 * s, 0.681))
    ankle = V((s * 0.418, 0.121 * s, 0.126))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle + 0.189 * F, f"Shin.{s}")
    a = V((s * 0.191, -0.103 + 0.079 * s, 1.681 - 0.028 * s))
    k = V((s * 0.329, -0.029 + 0.037 * s, 1.416))
    h = V((s * 0.346, -0.309 + 0.119 * s, 1.221 + 0.054 * s))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.155 * F, "Root")
    for j in range(5):
        p = h + (0.041 * (j - 2)) * s * X + 0.081 * F - 0.064 * Z
        q = (
            p
            + s * (j - 2) * 0.039 * X
            + (0.109 - 0.023 * abs(j - 2)) * F
            - (0.139 - 0.014 * (j - 2) ** 2) * Z
        )
        tips[s, j] = p, q
        joint(f"Twig.{s}.{j}", p, q, f"Hand.{s}")
        joint(f"Wire.{s}.{j}", q, q - 0.331 * Z, f"Twig.{s}.{j}")
    for i in range(3):
        a = V((s * 0.087, 0.046, 1.869 - 0.079 * i))
        mid = V((s * (0.271 + 0.086 * i), 0.599 + 0.147 * i, 1.356 - 0.119 * i))
        z = V((s * (0.133 + 0.047 * i), 0.112, 0.721 - 0.137 * i))
        vines[s, i] = a, mid, z
        joint(f"Loop.{s}.{i}", a, mid, "Chest")
        joint(f"Fall.{s}.{i}", mid, z, f"Loop.{s}.{i}")
    b = V((s * 0.339, -1.983, 0.026))
    joint(f"Graft.{s}", b, b + 0.271 * Z, "Root")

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
    m = finish("Communion bark", (0.119, 0.086, 0.067))
    m.use_nodes = True
    t = m.node_tree
    bs = t.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.719
    im = bpy.data.images.new("Strata", width=512, height=1024)
    y, x = np.mgrid[:1024, :512] / 512
    r = np.random.default_rng(135)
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
    rgba[:, :, :3] = np.clip(h[:, :, None] * (0.941, 0.824, 0.698), 0.059, 1)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    t.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return m


panel = mesh.front = wood()
grain = finish("Grove ash", (0.183, 0.124, 0.069), 0.171, 0.755)
shell = finish("Sapwood", (0.391, 0.298, 0.193), 0.153, 0.664)
iron = finish("Tree wire", (0.317, 0.206, 0.113), 0.619, 0.437)
cork = finish("Pitch", (0.039, 0.026, 0.018), 0.243, 0.589)
sap = finish("Sap", (0.637, 0.376, 0.203), 0.338, 0.397)
black = finish("Beetle", (0.011, 0.007, 0.005), 0.612, 0.317)
moss = finish("Lichen", (0.113, 0.104, 0.043), 0.07, 0.761)
graft = finish("Impulse", (0.934, 0.651, 0.129), 0.2, 0.35, 0.887)
graft.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.619,
    0.351,
    0.079,
    1,
)
C = group("Chest")
H = group("Head")
D = group("Crown")


def leaf(p, d, w, r=0.014):
    a = d.orthogonal().normalized()
    b = a.cross(d).normalized()
    grid(
        7,
        4,
        lambda t, v: (
            p
            + t * d
            + r * sin(pi * t) * (a * (2 * v - 1) + b * 0.514 * abs(2 * v - 1)),
            w,
            (t, v),
        ),
        moss,
    )
    arc([p, p + d], lambda t: 0.0019 * (1 - t * 0.916), w, grain, 3, 4)


def nerves(p, d, w, r, n, m):
    terms = [
        p,
        p + d * 0.318 + 0.019 * X,
        p + d * 0.572 + 0.028 * Y,
        p + 0.847 * d - 0.023 * X,
        p + d,
    ]
    arc(terms, lambda t: r * (1.023 - 0.969 * t), w, m, 15, 6)
    for i in range(n):
        t = (i + 0.61) / (n + 1)
        a = path(terms, t)
        b = (
            a
            + d * rand(0.136, 0.321)
            + rand(-0.084, 0.088) * X
            + rand(-0.064, 0.062) * Y
        )
        h = (a + b) * 0.5 + rand(-0.021, 0.022) * X
        arc(
            [a, h, b], lambda t: r * 0.414 * (1.014 - t), w, shell if i % 3 else m, 7, 4
        )
        e = h + (b - h) * 0.739 + rand(-0.038, 0.038) * Y
        arc([h, e], lambda t: 0.002 * (1.02 - t), w, iron, 4, 4)


# Layered cap shelves on a carved beak, split cleanly around the eye bores.
def barkmask(t, v):
    a = tau * v
    z, x, y = profile(
        [
            (-0.129, 0.001, 0.001),
            (-0.019, 0.079, 0.073),
            (0.059, 0.117, 0.107),
            (0.151, 0.124, 0.101),
            (0.201, 0.091, 0.071),
            (0.223, 0.001, 0.001),
        ],
        t,
    )
    return (
        head
        + z * Z
        + x * sin(a) * X
        + (
            y * cos(a)
            + 0.026
            + 0.129 * (1 - t) ** 3
            + 0.056 * max(0, cos(a)) ** 19 * sin(t * pi)
        )
        * F
    )


grid(36, 52, lambda t, v: (barkmask(t, v), H, (v, t)), panel)
for j in range(37):
    v = j / 37
    tube(
        lambda t: barkmask(t, v + 0.006 * sin(13 * t + j)),
        lambda t: 0.006 * sin(pi * t),
        H,
        shell if j % 4 == 0 else grain,
        24,
        5,
    )
for s in sides:
    eye = head + 0.078 * s * X + 0.093 * Z + 0.129 * F
    oval(eye, 0.039 * X, 0.02 * F, 0.033 * Z, cork, H)
    oval(eye + 0.016 * F, 0.026 * X, 0.02 * F, 0.026 * Z, black, H)
    bead(eye + 0.036 * F, 0.011, H, graft)
    arc(
        [
            eye + 0.042 * s * X,
            eye + 0.034 * Z + 0.018 * F,
            eye + 0.038 * F - 0.031 * s * X,
        ],
        lambda t: 0.013 * sin(t * pi),
        H,
        shell,
    )
    for i in range(7):
        a = head + s * 0.089 * X + rand(-0.05, 0.097) * Y + 0.032 * Z
        nerves(
            a, -rand(0.151, 0.281) * Z + s * rand(0.039, 0.123) * X, H, 0.007, 4, grain
        )
for i in range(11):
    a = i * 2.417
    p = (
        head
        + 0.163 * Z
        + (0.146 * X * cos(a) + 0.117 * Y * sin(a)) * (0.231 + 0.073 * i)
    )
    q = p + Z * (0.152 - 0.009 * i + 0.029 * sin(i)) + X * 0.043 * cos(a)
    r = 0.053 + 0.022 * cos(2 * i)
    arc([head + 0.158 * Z, p, q], lambda t: 0.018 - 0.007 * t, D, shell, 13, 7)

    def cap(t, v):
        d = X * cos(tau * v) + Y * sin(tau * v)
        return q + r * (
            d * t * (1 + 0.091 * sin(7 * tau * v))
            + Z * (0.548 - 0.544 * t * t + 0.079 * cos(6 * tau * v) * t)
        )

    grid(14, 36, lambda t, v: (cap(t, v), D, (t, v)), panel, True)
    for j in range(18):
        arc(
            [q - 0.016 * Z, cap(0.643, j / 18) - 0.027 * Z, cap(1, j / 18)],
            0.0028,
            D,
            shell,
            6,
            4,
        )
    tube(lambda t: cap(1, t), 0.003, D, sap, 48, 5)


def trunk(t, v, r=0):
    a = tau * v + 0.637 * sin(4 * t)
    x, y, z = profile(
        [
            (0.086, 0.069, 1.036),
            (0.151, 0.143, 1.186),
            (0.109, 0.081, 1.363),
            (0.197, 0.127, 1.592),
            (0.172, 0.113, 1.696),
            (0.088, 0.074, 1.789),
            (0.073, 0.067, 1.947),
        ],
        t,
    )
    return (x + r) * X * sin(a) + (y + r) * F * cos(a) + z * Z + F * (0.158 * t**2)


def weight(t):
    return mix("Root", "Chest", ease((t - 0.096) / 0.246))


grid(47, 56, lambda t, v: (trunk(t, v), weight(t), (v, t)), panel)
for j in range(37):
    a = j / 37
    line = lambda t: trunk(t, a + 0.021 * sin(j + 6 * t), 0.008)
    tube(
        line,
        lambda t: 0.018 - 0.011 * sin(j + 4 * t) ** 2,
        weight,
        grain if j % 3 else cork,
        39,
        6,
    )
    if j % 2:
        for i in range(7):
            t = rand(0.09, 0.789)
            leaf(
                line(t),
                rand(-0.064, 0.064) * X
                + rand(-0.06, 0.06) * Y
                + rand(0.013, 0.071) * Z,
                weight(t),
            )
for j in range(5):
    u = 0.369 + 0.056 * j
    tube(
        lambda t: trunk(u + 0.214 * t, t, 0.027),
        0.009,
        C,
        shell if j == 2 else iron,
        49,
        7,
    )
for (s, i), (p, m, q) in vines.items():
    terms = [p, p + 0.372 * Y + 0.14 * s * X, m, m - 0.342 * Z - 0.127 * Y, q]

    def w(t):
        return mix(f"Loop.{s}.{i}", f"Fall.{s}.{i}", ease((t - 0.403) / 0.197))

    arc(terms, lambda t: 0.021 * (1 - 0.877 * t), w, panel, 39, 8)
    for j in range(4):
        tube(
            lambda t: path(terms, t)
            + (0.014 - 0.007 * t)
            * (X * sin(t * 41 + j) + Z * cos(39 * t + j) + Y * cos(41 * t + j)),
            lambda t: 0.005 * (1 - 0.941 * t),
            w,
            grain if j % 2 else cork,
            53,
        )
    for j in range(21):
        t = rand(0.03, 0.913)
        leaf(
            path(terms, t),
            s * rand(-0.026, 0.061) * X
            + rand(-0.027, 0.041) * Y
            - rand(0.053, 0.086) * Z,
            w(t),
        )
for i in range(73):
    t = rand(0.131, 0.793)
    v = rand(-0.411, 0.411)
    p = trunk(t, v, 0.017)
    d = trunk(t, v, 0.068) - p
    leaf(p, d - 0.107 * Z + 0.021 * X, weight(t), 0.023)
for i in range(11):
    v = i / 11
    a = trunk(0.427, v, 0.024)
    b = trunk(0.283, v + 0.083, 0.047)
    p = trunk(0.113, v + 0.213, 0.036) - 0.174 * Z
    arc([a, b, p], lambda t: 0.016 * (1.026 - t), weight(0.219), grain, 11, 5)


def limb(a, b, w, r, m):
    d = b - a
    u = d.orthogonal().normalized()
    v = d.normalized().cross(u)
    tube(
        lambda t: a + t * d,
        lambda t: r * (1 - 0.337 * t),
        w,
        m,
        23,
        17,
        lambda t, x: (x, t),
    )
    oval(a, r * X, r * Y, r * Z, m, w)
    for j in range(13):

        def branch(t):
            h = tau * j / 13 + 0.678 * sin(6 * t + j * 0.96)
            return a + t * d + r * (0.981 - 0.347 * t) * (u * cos(h) + v * sin(h))

        tube(
            branch,
            lambda t: 0.199 * r * (1 - 0.871 * t),
            w,
            grain if j % 4 else cork,
            21,
            5,
        )
        if j % 3 == 0:
            for i in range(4):
                t = rand(0.036, 0.946)
                leaf(
                    branch(t),
                    rand(-0.071, 0.073) * X
                    + rand(-0.093, 0.038) * Y
                    + rand(0.009, 0.063) * Z,
                    w,
                )
    for t in [0.073, 0.114, 0.797]:
        h = r * (1.023 - 0.267 * t)
        ring(a + t * d, h * u, h * v, 0.006, w, iron, 19, 5)


for s, (a, k, b) in legs.items():
    limb(a, k, group(f"Thigh.{s}"), 0.091, panel)
    limb(k, b, group(f"Shin.{s}"), 0.076, panel)
    w = group(f"Foot.{s}")
    oval(b - 0.061 * Z + 0.038 * F, 0.041 * X, 0.086 * Y, 0.065 * Z, cork, w, 20, 18)
    for i in range(20):
        start = b + rand(-0.056, 0.051) * X + 0.068 * Z + rand(-0.043, 0.041) * Y
        q = V(
            (
                b.x + s * rand(-0.062, 0.164),
                b.y + rand(-0.249, 0.041),
                rand(0.013, 0.049),
            )
        )
        mid = (q + start) * 0.5 + 0.047 * F
        arc(
            [start, mid, q],
            lambda t: 0.021 * (1 - 0.887 * t),
            w,
            grain if i % 3 else cork,
            12,
            6,
        )

for s, (a, k, h) in arms.items():
    limb(a, k, group(f"Arm.{s}"), 0.082, panel)
    limb(k, h, group(f"Forearm.{s}"), 0.067, panel)
    w = group(f"Hand.{s}")
    oval(h + 0.041 * F - 0.031 * Z, 0.083 * X, 0.054 * Y, 0.052 * Z, grain, w)
    for i in range(5):
        p, q = tips[s, i]
        arc(
            [h - 0.013 * Z, h.lerp(p, 0.57) + 0.024 * F + 0.029 * Z, p],
            lambda t: 0.026 - 0.009 * sin(t * pi),
            w,
            shell,
        )
        arc([h, h.lerp(p, 0.611) + 0.039 * F + 0.029 * Z, p], 0.005, w, iron)
        bend = p + 0.041 * F - 0.051 * Z
        f = group(f"Twig.{s}.{i}")
        arc([p, bend, q], lambda t: 0.022 - 0.008 * t, f, shell)
        oval(bend, 0.021 * X, 0.023 * Y, 0.021 * Z, shell, f)
        d = (q - p).normalized()
        u = d.orthogonal().normalized()
        ring(bend, 0.022 * u, 0.022 * d.cross(u), 0.004, f, iron)
        nerve = group(f"Wire.{s}.{i}")
        for j in range(2):
            nerves(
                q,
                -Z * (0.416 + 0.103 * sin(i + j * 3)) + 0.061 * (j - 1) * X + 0.119 * F,
                nerve,
                0.009,
                11,
                grain if j else shell,
            )

for s in sides:
    n = f"Graft.{s}"
    w = group(n)
    b = V((s * 0.339, -1.983, 0.026))
    for j in range(7):
        top = (
            b
            - s * (0.33 - 0.017 * j) * X
            + Z * (0.681 + 0.109 * sin(j))
            + 0.061 * Y * cos(j)
        )
        mid = b + 0.313 * Z + 0.046 * j * s * X
        arc(
            [b, mid, top],
            lambda t: 0.023 * (1 - 0.817 * t),
            w,
            graft if j == 4 else grain,
            17,
            8,
        )
        for i in range(8):
            t = i / 8
            p = path([b, mid, top], t)
            arc(
                [p, p + 0.037 * s * X + 0.063 * Z],
                lambda t: 0.009 * (1.026 - t),
                w,
                sap,
                6,
            )
mesh.finish("Nerve graft")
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
            0.013 * breath
            + 0.039 * step * cos(p)
            - 0.053 * inhale
            + 0.052 * vent
            + 0.066 * hit,
            -0.011 * breath
            + 0.114 * inhale
            - 0.187 * vent
            + 0.126 * recover
            + 0.113 * hit,
            -0.021
            - 0.017 * breath
            - 0.049 * step
            - 0.017 * step * cos(2 * p)
            - 0.056 * inhale
            - 0.091 * vent
            - 0.078 * back
            - 0.167 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.217 * step * cos(phase) * F + 0.146 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.142 * s * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    turn = Q(
        Z,
        0.071 * breath
        + 0.099 * step * cos(p)
        - 0.251 * inhale
        + 0.191 * vent
        - 0.274 * hit
        - 0.216 * trace,
    ) @ Q(
        X,
        0.021 * cos(p)
        + 0.064 * step
        - 0.172 * inhale
        + 0.303 * vent
        - 0.219 * hit
        + 0.154 * back
        - 0.127 * trace
        + 0.412 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.064
            + 0.156 * breath
            + 0.161 * inhale
            - 0.211 * vent
            + 0.259 * hit
            - 0.379 * trace,
        )
        @ Q(
            X,
            -0.074
            + 0.063 * cos(p)
            - 0.117 * inhale
            + 0.211 * vent
            - 0.249 * trace
            + 0.274 * bow,
        ),
    )
    key(
        "Crown",
        Q(
            Y,
            0.094 * breath
            + 0.116 * step * cos(p)
            + 0.121 * inhale
            - 0.199 * vent
            + 0.128 * hit
            - 0.11 * trace,
        ),
    )
    for s, (a, k, h) in arms.items():
        for i in range(3):
            key(
                f"Loop.{s}.{i}",
                Q(
                    Y,
                    -s
                    * (
                        0.047
                        + 0.081 * cos(p + i)
                        + 0.143 * step
                        + 0.247 * inhale
                        + 0.321 * vent
                        + 0.142 * hit
                        + 0.35 * trace
                        + 0.124 * bow
                    ),
                )
                @ Q(
                    X,
                    0.061
                    + 0.047 * sin(p + s + i)
                    + 0.144 * step
                    + 0.211 * vent
                    + 0.121 * hit
                    + 0.167 * bow,
                ),
            )
            key(
                f"Fall.{s}.{i}",
                Q(
                    X,
                    0.083 * sin(2 * p + i)
                    + 0.079 * step
                    - 0.173 * inhale
                    + 0.131 * vent
                    + 0.324 * hit
                    + 0.136 * listen
                    - 0.179 * kneel,
                ),
            )
        start = chest + turn @ (a - chest)
        rise = cue(7 + 6 * s, 28 + 6 * s, 34 + 6 * s, 49)
        hand = Q(
            Y,
            -s * (0.114 + 0.041 * breath + 0.341 * rise - 0.182 * vent + 0.164 * trace),
        ) @ Q(
            X,
            -0.082
            + 0.037 * breath
            - 0.139 * step * sin(p)
            - 1.149 * rise
            - 0.636 * vent
            - 0.247 * hit
            - 0.352 * kneel
            - 1.179 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.023 * breath
                    + 0.093 * step
                    + 0.227 * rise
                    - 0.167 * vent
                    + 0.083 * hit
                    - 0.067 * trace
                ),
                -0.023 * breath
                + 0.195 * step * cos(p) * s
                - 0.179 * rise
                - 0.711 * vent
                + 0.117 * hit
                - 0.133 * kneel,
                0.018 * breath
                + 0.076 * step
                + 0.564 * rise
                + 0.063 * vent
                + 0.179 * hit
                - 0.037 * back
                + 0.736 * trace
                - 0.103 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.824 * X + 0.57 * Y - 0.558 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        for j in range(5):
            key(
                f"Twig.{s}.{j}",
                Q(
                    X,
                    0.147 * sin(p + 0.427 * j)
                    + 0.136 * step * cos(p + j)
                    - 0.641 * rise
                    + 0.319 * vent
                    - 0.244 * trace
                    + 0.376 * hit,
                )
                @ Q(Y, -s * (j - 2) * (0.031 + 0.097 * vent - 0.023 * rise)),
            )
            key(
                f"Wire.{s}.{j}",
                Q(
                    X,
                    0.133 * cos(2 * p + 0.469 * j)
                    + 0.162 * step * sin(p + j)
                    + 0.293 * rise
                    - 0.337 * vent
                    + 0.216 * trace
                    - 0.249 * hit,
                )
                @ Q(Y, s * 0.099 * cos(p - j)),
            )
        n = f"Graft.{s}"
        key(n, Q(), -offset)
        b = rig.pose.bones[n]
        b.scale = V((1, 1, 1)) * (0.0001 + cue(25 + s * 6, 49, 49.01, 73 + s * 5))
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
