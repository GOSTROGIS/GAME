"""Choirmaster Without Lungs • Stolen Breath. Blender 4.3 -- model.glb."""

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
    "Choirmaster Without Lungs", bpy.data.armatures.new("Echo Choir")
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
rng = random.Random(5114)
rand = rng.uniform
root = V((-0.191, 0.071, 1.211))
chest = V((-0.264, 0.027, 1.632))
head = V((-0.111, -0.118, 2.067))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.162 * Z, "Chest")
jaw = V((-0.095, -0.131, 1.871))
joint("Jaw", jaw, jaw + 0.246 * F, "Head")
tail = [
    root,
    V((0.189, 0.102, 1.491)),
    V((0.597, 0.357, 1.451)),
    V((1.007, 0.523, 1.081)),
    V((0.933, 0.261, 0.632)),
    V((0.537, -0.047, 0.333)),
    V((0.193, -0.125, 0.229)),
    V((-0.069, 0.034, 0.266)),
]
parts = ["Tail"] + [f"Pennant.{j}" for j in range(1, len(tail) - 1)]
for i, n in enumerate(parts):
    joint(n, tail[i], tail[i + 1], parts[i - 1] if i else "Root")
a = V((-0.181, -0.14, 1.037))
k = V((0.552, -0.394, 1.544))
h = V((0.414, -0.611, 2.072))
upper, elbow, wrist = a, k, h
joint("Arm.1", a, k, "Root")
joint("Forearm.1", k, h, "Arm.1")
joint("Hand.1", h, h + 0.124 * Z, "Root")
grip = h + V((-0.064, -0.058, 0.051))
direction = V((0.691, -0.173, 0.791)).normalized()
joint("Baton", grip, grip + 0.649 * direction, "Hand.1")
joint("Notes", grip, grip + 0.186 * F, "Hand.1")
singers = []
for i in range(4):
    c = V(
        (
            [-0.729, -0.91, -0.958, -0.764][i],
            [0.537, 0.213, -0.142, -0.366][i],
            2.329 - 0.411 * i,
        )
    )
    singers.append(c)
    joint(f"Choir.{i}", c, c + 0.192 * Z, "Root")
    joint(f"Song.{i}", c, c + 0.133 * F, f"Choir.{i}")
for i in range(4):
    p = V((-0.299 + 0.093 * i, 0.085, 0.925))
    joint(f"Fray.{i}", p, p - 0.224 * Z, "Root")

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


H = group("Head")
C = group("Chest")
W = group("Root")
dark = finish("Hood lining", (0.004, 0.001, 0.006), 0.044, 0.954)
bronze = finish("Verger bronze", (0.302, 0.176, 0.122), 0.83, 0.359)
rim = finish("Singing rim", (0.537, 0.394, 0.283), 0.72, 0.317)
ivory = finish("Marrow chime", (0.482, 0.441, 0.408), 0.051, 0.427)
silver = finish("Clapper", (0.267, 0.243, 0.318), 0.641, 0.324)
light = finish("Violet breath", (0.388, 0.103, 0.753), glow=1.172)
shadow = finish("Black hymn", (0.033, 0.011, 0.049), 0.202, 0.586)
fog = finish("Mist", (0.188, 0.097, 0.273), 0.129, 0.419)
skin = mesh.front = finish("Stolen Breath", (0.091, 0.041, 0.135))
skin.use_nodes = True
tree = skin.node_tree
bs = tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.631
y, x = np.mgrid[0:tau:512j, 0:tau:512j]
f = np.zeros_like(x)
for _ in range(28):
    f += np.sin(round(rand(-6, 6)) * x + round(rand(-8, 8)) * y + rand(-1, 1))
g = np.cos(13 * y + 4 * x + f * 0.411)
noise = np.random.default_rng(73).normal(0.317, 0.039, x.shape)
noise += (
    0.031 * f
    + 0.061 * g
    + 0.211 * np.exp(-np.abs(g) ** 0.647 * 6)
    + 0.107 * np.cos(f) ** 8
)
rgba = np.ones((512, 512, 4), np.float32)
rgba[:, :, :3] = np.clip(noise[:, :, None] * [0.631, 0.437, 0.775], 0.031, 0.902)
im = bpy.data.images.new("Incense eddies", width=512, height=512)
im.pixels.foreach_set(rgba.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], bs.inputs["Base Color"])


# Swept smoke. Tendrils are modelled in depth, including inner folds.
def smoke(line, radii, weights, turns, n=36, m=21, fins=4):
    def radius(t):
        return mesh.smooth(radii, t * (len(radii) - 1))

    def at(t, v):
        p = path(line, t)
        d = (
            path(line, min(1, t + 0.0001)) - path(line, max(0, t - 0.0001))
        ).normalized()
        u = d.cross(Y).normalized()
        b = d.cross(u)
        ang = tau * v + turns * t
        r = radius(t) * (
            0.972
            + 0.078 * sin(23 * t + 7 * ang)
            + 0.064 * sin(7 * t - 12 * ang)
            + 0.191 * cos(3 * ang)
        )
        return p + r * (cos(ang) * u + 0.847 * sin(ang) * b)

    grid(n, m, lambda t, v: (at(t, v), weights(t), (v * 2, t * 2)), skin)
    for i in range(fins):
        v = i / fins

        def flag(t, u):
            e = at(t, v + 0.043 * u)
            return (
                e
                + (e - path(line, t))
                * (
                    -0.114
                    + u * (0.347 + 0.091 * sin(34 * t + i) + 0.26 * sin(9 * t + i))
                )
                + radius(t) * 0.066 * u * Y * sin(49 * t)
            )

        grid(n, 4, lambda t, u: (flag(t, u), weights(t), (u, t)), skin)
        tube(
            lambda t: flag(t, 1),
            lambda t: max(0.00009, radius(t) * 0.014),
            weights,
            fog if i % 2 else shadow,
            n,
            4,
        )
        for j in range(5):
            t = 0.094 + 0.194 * j
            b = flag(t, 1)
            q = b + (b - path(line, t)) * 0.607 + 0.059 * Z
            arc(
                [b, b.lerp(q, 0.394) - 0.017 * Z, q],
                lambda u: 0.004 * max(0.001, 1 - u),
                weights(t),
                shadow,
                6,
                4,
            )
    return at


def shell(c, s, w, scale=1):
    # Each shell covers part of the smoke, bordered in rubbed bronze.
    u = Q(Y, s) @ X
    b = Q(Y, s) @ Z
    for j in range(7):
        d = u * cos(j * tau / 7) + b * sin(j * tau / 7)
        e = Y.cross(d)
        p = c + 0.074 * scale * d
        oval(
            p, 0.063 * scale * d, 0.023 * scale * Y, 0.043 * scale * e, bronze, w, 13, 8
        )
        oval(
            p + 0.013 * scale * F,
            0.059 * scale * d,
            0.019 * scale * Y,
            0.038 * scale * e,
            silver,
            w,
            12,
            7,
        )
        bead(p + 0.035 * scale * F, 0.006 * scale, w, rim)
    oval(
        c + 0.024 * scale * F,
        0.065 * scale * u,
        0.029 * scale * Y,
        0.065 * scale * b,
        silver,
        w,
    )
    ring(
        c + 0.046 * scale * F,
        0.044 * scale * u,
        0.044 * scale * b,
        0.004 * scale,
        w,
        rim,
    )


# Each throat has inner and outer surfaces. The head opens onto an abyss.
def throat(c, n, r, h, w, lower=False):
    n.normalize()
    x = Y.cross(n).normalized() if abs(n.dot(Z)) > 0.95 else Z.cross(n).normalized()
    z = n.cross(x)

    def aperture(t, v):
        a = tau * v
        width = 0.082 + 0.943 * sin(0.5 * pi * t) ** 0.891
        b = r * width * (1 + 0.079 * cos(a * 3 + 4 * t) + 0.044 * sin(9 * a + 8 * t))
        return (
            c
            + (t - 1) * h * n
            + b * (x * cos(a) + z * sin(a) * (0.787 if lower else 1.173))
            - 0.109 * sin(t * pi) * X
            + 0.014 * n * sin(5 * a)
        )

    grid(34, 49, lambda t, v: (aperture(t, v), w, (t, v)), skin)

    def inside(t, v):
        b = aperture(t, v)
        return b.lerp(c - 0.166 * n, 0.219 - 0.149 * t)

    grid(27, 49, lambda t, v: (inside(t, v), w, (t, v)), dark, True)
    oval(c - 0.176 * n, 0.109 * x, 0.052 * n, 0.139 * z, dark, w)
    tube(lambda v: aperture(1, v), 0.026, w, bronze, 63, 9)
    tube(lambda v: inside(1, v), 0.009, w, rim, 59, 6)
    for j in range(23):
        v = j / 23
        a = aperture(1, v)
        d = (aperture(1, v + 0.002) - aperture(1, v - 0.002)).normalized()
        ring(a, d.cross(n).normalized() * 0.0268, n * 0.027, 0.0026, w, rim, 14, 4)
        if j % 3 == 0:
            tube(
                lambda t: aperture(0.111 + 0.861 * t, v + 0.067 * sin(4 * t)),
                0.0029,
                w,
                shadow,
                20,
            )
            bead(a + 0.026 * n, 0.004, w, ivory)
    return aperture


mouth = throat(
    head + V((0.054, -0.216, 0.014)), V((0.299, -0.943, 0.391)), 0.131, 0.489, H
)
throat(
    jaw + 0.234 * F - 0.062 * Z,
    V((0.127, -0.667, -0.636)),
    0.181,
    0.317,
    group("Jaw"),
    True,
)
for s in sides:
    arc(
        [
            mouth(0.947, 0.5 if s < 0 else 0),
            jaw + s * 0.141 * X + 0.166 * F,
            head + 0.109 * s * X + 0.078 * Y,
        ],
        0.012,
        H,
        bronze,
        17,
    )

spine = [
    V((-0.243, 0.183, 0.683)),
    root + V((-0.127, 0.021, -0.141)),
    chest + V((-0.021, 0.077, -0.192)),
    chest,
    head + V((-0.059, 0.094, -0.108)),
    head + V((0, 0.089, 0.013)),
]


def scaffold(t):
    return mix("Root", "Chest", ease((t - 0.286) * 3.099))


smoke(spine, [0.027, 0.221, 0.208, 0.179, 0.204, 0.154], scaffold, 3.781, 58, 37, 8)
for i in range(4):
    a = V((-0.474 + 0.153 * i, 0.071, 0.998))
    b = a + V((-0.147 + 0.094 * i, 0.119 - 0.057 * i, -0.456 - 0.087 * cos(4 * i)))
    smoke(
        [a + 0.124 * Z, a, b + 0.083 * Z, b - 0.168 * X],
        [0.071, 0.104, 0.059, 0.001],
        lambda t: group(f"Fray.{i}"),
        2,
        19,
        13,
        2,
    )


def curl(t):
    u = t * (len(tail) - 1)
    i = int(u)
    if i == 0:
        return group("Tail")
    return mix(parts[max(0, i - 1)], parts[min(i, len(parts) - 1)], ease(u - i))


coil = smoke(
    tail,
    [0.188, 0.131, 0.197, 0.186, 0.155, 0.099, 0.032, 0.0006],
    curl,
    5.219,
    71,
    39,
    7,
)
for i in [2, 3, 4]:
    p = tail[i] + 0.142 * F + 0.086 * X
    shell(p, i, group(parts[i - 1]), 1.027)
for j in range(7):
    t = 0.169 + 0.092 * j
    b = coil(t, 0.647)
    arc(
        [b, b + 0.024 * F, b - 0.024 * Z + 0.101 * F],
        lambda u: 0.012 * (1.003 - u),
        curl(t),
        bronze,
    )

# Separate lunar arcs. Their mouths turn within the orbit.
for i, c in enumerate(singers):
    w = group(f"Choir.{i}")
    line = [
        c
        + V(
            (-0.132 * cos(j * pi / 6), 0.041 * sin(j * pi / 3), 0.149 * sin(j * pi / 6))
        )
        for j in range(-4, 5)
    ]
    smoke(
        line,
        [0.001, 0.021, 0.039, 0.059, 0.058, 0.054, 0.037, 0.019, 0.001],
        lambda t: w,
        2.247,
        35,
        17,
        3,
    )
    wc = group(f"Song.{i}")
    p = c - 0.145 * X + 0.059 * F
    shell(p, 0.227 * i, wc, 0.452)
    oval(p + 0.039 * F, 0.026 * X, 0.019 * Y, 0.034 * Z, dark, wc, 17)
    ring(p + 0.049 * F, 0.024 * X, 0.031 * Z, 0.004, wc, rim)
    for s in sides:
        bead(p + 0.059 * F + 0.021 * Z + 0.016 * s * X, 0.007, wc, light)


def weight(t):
    return mix("Arm.1", "Forearm.1", ease((t - 0.397) * 4.719))


arm = smoke(
    [
        upper,
        upper.lerp(elbow, 0.46) + 0.014 * F,
        elbow,
        elbow.lerp(wrist, 0.476) + 0.127 * X,
        wrist,
    ],
    [0.169, 0.173, 0.132, 0.14, 0.044],
    weight,
    3.43,
    59,
    27,
    6,
)
for j in range(7):
    t = 0.132 + j * 0.123
    b = arm(t, 0.483)
    arc(
        [b, b + 0.06 * X, b + 0.122 * X + 0.072 * Z],
        lambda u: 0.016 * (1 - u),
        weight(t),
        fog,
    )
shell(wrist + 0.018 * Y, 0.324, group("Hand.1"), 0.532)
w = group("Hand.1")
oval(wrist - 0.033 * X + 0.031 * Z, 0.057 * X, 0.037 * Y, 0.071 * Z, shadow, w)
for i in range(4):
    p = grip + (0.044 - 0.029 * i) * direction
    line = [
        p + 0.046 * X + 0.036 * Y,
        p + 0.037 * X + 0.006 * F,
        p + 0.013 * X + 0.031 * F,
        p - 0.021 * X + 0.021 * F,
        p - 0.024 * X + 0.006 * Y,
    ]
    for j in range(4):
        u, v = line[j : j + 2]
        tube(
            lambda t: u.lerp(v, t),
            lambda t: 0.012 * (1 - 0.199 * sin(pi * t)),
            w,
            bronze,
            6,
        )
        bead(u, 0.013, w, rim)
    arc(
        [line[-1], line[-1] + 0.008 * Y, line[-1] - 0.017 * X + 0.019 * Y],
        lambda t: 0.009 * (1 - t),
        w,
        ivory,
        7,
    )
arc(
    [
        wrist,
        wrist + 0.041 * Z - 0.061 * X,
        grip - 0.041 * X,
        grip - 0.021 * X + 0.028 * F,
    ],
    0.018,
    w,
    bronze,
)
w = group("Baton")
p = grip - 0.673 * direction
q = grip + 0.733 * direction
tube(lambda t: p.lerp(q, t), lambda t: 0.009 + 0.0065 * abs(t - 0.5), w, rim, 33, 9)
for j in range(7):
    a = q - direction * (0.018 * j)
    ring(a, direction.cross(Y).normalized() * 0.014, Y * 0.014, 0.003, w, bronze)
arc(
    [
        q,
        q + 0.064 * direction,
        q + 0.094 * X + 0.044 * Z,
        q + 0.098 * X + 0.006 * Z,
        q + 0.079 * X,
    ],
    lambda t: 0.012 * (1.071 - 0.69 * t),
    w,
    rim,
    19,
    8,
)
bead(p, 0.016, w, silver)

w = group("Notes")
# Five lines roll forward, then break apart around the stolen breath.
for j in range(5):

    def note(t):
        a = tau * (t + 0.216 * j)
        r = 0.074 + 0.298 * t
        return grip + F * (0.77 + 1.487 * t) + r * (cos(a) * X + sin(a) * Z)

    tube(note, 0.008, w, light, 33, 6)
    for i in range(5):
        c = note((i + 0.59) / 5)
        oval(c, 0.023 * X, 0.019 * Y, 0.016 * Z, rim, w, 11, 7)
        arc([c, c + 0.021 * X + 0.091 * Z, c + 0.04 * X + 0.071 * Z], 0.004, w, rim)
for i in range(3):
    p = grip + F * (1.171 + 0.524 * i)
    ring(p, (0.178 + 0.079 * i) * X, (0.178 + 0.079 * i) * Z, 0.009, w, light, 39, 7)
mesh.finish("Rest for one beat")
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
            0.061 * breath
            + 0.079 * step * cos(p)
            - 0.163 * inhale
            + 0.111 * vent
            + 0.096 * hit,
            -0.049 * breath + 0.14 * inhale - 0.311 * vent + 0.194 * hit,
            0.058 * breath
            + 0.161 * step
            + 0.106 * step * cos(2 * p)
            + 0.149 * inhale
            + 0.04 * vent
            + 0.067 * back
            + 0.19 * trace
            + 0.027 * kneel,
        )
    )
    key("Root", Q(), offset)
    turn = Q(
        Z,
        -0.09
        + 0.111 * breath
        + 0.217 * step
        - 0.329 * inhale
        + 0.516 * vent
        - 0.327 * hit
        + 0.369 * trace,
    ) @ Q(
        X,
        0.053 * cos(p)
        + 0.117 * step
        - 0.131 * inhale
        + 0.347 * vent
        - 0.327 * hit
        + 0.208 * back
        - 0.151 * trace
        + 0.643 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.078
            + 0.169 * breath
            + 0.261 * inhale
            - 0.38 * vent
            + 0.216 * hit
            + 0.272 * trace,
        )
        @ Q(
            X,
            -0.043
            + 0.071 * cos(p)
            + 0.076 * inhale
            - 0.137 * vent
            - 0.323 * trace
            + 0.377 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.19
            + 0.106 * breath
            + 0.139 * step
            + 0.078 * inhale
            + 0.366 * vent
            + 0.277 * trace
            - 0.211 * hit,
        ),
    )
    for i, n in enumerate(parts):
        k = i / 7
        key(
            n,
            Q(
                Z,
                0.049 * sin(p - 6 * k)
                + 0.102 * step * sin(p - 4 * k)
                + 0.067 * inhale
                - 0.08 * vent
                - 0.119 * hit
                + 0.071 * trace
                + 0.128 * bow,
            )
            @ Q(
                Y,
                0.021 * cos(p - 8 * k)
                + 0.021 * step
                - 0.047 * inhale
                + 0.011 * vent
                + 0.027 * hit
                - 0.029 * trace
                - 0.019 * bow,
            ),
        )
    for i in range(4):
        key(
            f"Fray.{i}",
            Q(
                X,
                0.128 * sin(p + i)
                + 0.299 * step
                - 0.241 * inhale
                + 0.184 * vent
                - 0.293 * hit
                + 0.223 * trace,
            ),
        )
        v = singers[i] - root
        angle = (
            0.274 * sin(p + i * 0.719)
            - 0.371 * step
            - 0.551 * inhale
            + 0.318 * vent
            - 0.427 * hit
            - 0.56 * trace
            + 0.518 * kneel
        )
        delta = (
            Q(Z, angle) @ v
            - v
            + V(
                (
                    -0.103 * step,
                    0.082 * step,
                    0.058 * sin(p + i) + 0.138 * inhale - 0.044 * vent + 0.117 * trace,
                )
            )
        )
        key(
            f"Choir.{i}",
            Q(Z, angle * 0.453)
            @ Q(
                Y,
                0.171 * sin(2 * p + i)
                + 0.427 * inhale
                - 0.611 * vent
                + 0.961 * trace
                - 0.223 * hit,
            ),
            delta,
        )
        key(
            f"Song.{i}",
            Q(
                X,
                0.117 * sin(p + i)
                + 0.157 * step
                + 0.209 * inhale
                - 0.317 * vent
                - 0.211 * hit
                + 0.173 * trace,
            ),
        )
    disp = V(
        (
            0.046 * breath
            + 0.063 * step
            + 0.046 * inhale
            - 0.464 * vent
            + 0.218 * hit
            - 0.32 * trace
            + 0.113 * bow,
            -0.039 * breath
            - 0.061 * step
            + 0.104 * inhale
            - 0.663 * vent
            + 0.153 * hit
            + 0.147 * trace
            - 0.164 * bow,
            0.061 * breath
            + 0.041 * step
            + 0.112 * inhale
            - 0.47 * vent
            - 0.194 * hit
            + 0.176 * trace
            - 0.833 * bow,
        )
    )
    target = wrist + disp
    top, bottom, slide = solve(
        upper, elbow, wrist, upper, target, X + 0.293 * Y - 0.064 * Z
    )
    key("Arm.1", top, slide)
    key("Forearm.1", top.inverted() @ bottom)
    hand = (
        Q(
            Z,
            0.112 * breath
            + 0.232 * step
            - 0.401 * inhale
            - 0.21 * vent
            + 0.136 * hit
            - 0.469 * trace,
        )
        @ Q(
            Y,
            0.062 * breath
            - 0.534 * inhale
            + 0.197 * vent
            - 0.213 * hit
            + 0.161 * trace,
        )
        @ Q(
            X,
            0.077 * cos(p)
            - 0.038 * step
            - 0.221 * inhale
            + 1.289 * vent
            - 0.145 * hit
            - 0.293 * trace
            + 0.878 * bow,
        )
    )
    key("Hand.1", hand, disp)
    key("Baton", Q())
    key("Notes", hand.inverted())
    b = rig.pose.bones["Notes"]
    b.scale = V((1, 1, 1)) * (0.0001 + cue(39, 49, 49.01, 62))
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
