"""Yardling • Milestone Sleeper Colony. Blender 4.3 -- model.glb."""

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
    "Yardling", bpy.data.armatures.new("The Long Mile")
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
rng = random.Random(952213)
rand = rng.uniform
root = V((0, 0, 0.613))
head = V((0, -0.713, 0.858))
pin = V((0, -0.24, 0.448))
# Positive extension goes aft and downward towards the sharp end.
axis = (Y - 0.158 * Z).normalized()
button = pin - 0.924 * axis
bones["Root"].head = root
bones["Root"].tail = root + 0.152 * Z
joint("Head", head, head + 0.156 * F, "Root")
joint("Pin", pin, button, "Root")
joint("Boss", button, button - 0.064 * axis, "Pin")
joint("Knot", button + 0.16 * axis, button + 0.16 * axis - 0.244 * Z, "Pin")
legs = {}
for s in sides:
    c = head + 0.174 * s * X + 0.075 * Z + 0.154 * F
    joint(f"Feeler.{s}", c, c + 0.238 * F + 0.128 * Z, "Head")
    joint(
        f"Mandible.{s}",
        head + 0.057 * s * X + 0.166 * F,
        head + 0.073 * s * X + 0.236 * F - 0.113 * Z,
        "Head",
    )
    for i in range(5):
        id = f".{i}.{s}"
        y = 0.261 * (i - 1.83)
        r = 1 - 0.096 * (i - 2) ** 2
        a = V((s * 0.316 * r, y, 0.66 - 0.046 * i))
        k = V((s * 0.504 * r, y + 0.058 * (i - 2), 0.407 - 0.026 * i))
        h = V((s * 0.662 * r, y + 0.177 * (i - 2), 0.034))
        legs[id] = (a, k, h, i, s)
        joint("Leg" + id, a, k, "Root")
        joint("Shin" + id, k, h, "Leg" + id)
for i in range(7):
    c = V((0, -0.588 + 0.207 * i, 0.719 - 0.019 * i))
    joint(f"Shell.{i}", c, c + 0.114 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Limestone",
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/milestone_sleeper_colony/yardling-v1.png",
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


H = group("Head")
B = group("Root")
P = group("Pin")
lime = finish("Quarry crust", (0.327, 0.256, 0.172))
chalk = finish("Shale", (0.474, 0.398, 0.31))
brown = finish("Gravel", (0.132, 0.088, 0.052))
dusk = finish("Rind", (0.063, 0.036, 0.018))
black = finish("Emery", (0.014, 0.007, 0.004), 0.118, 0.243)
eye = finish("Optic", (0.063, 0.022, 0.013), 0.439, 0.146)
brass = finish("Witness brass", (0.453, 0.247, 0.071), 0.703, 0.313)
dark = finish("Oxide", (0.177, 0.081, 0.019), 0.587, 0.434)
cloth = finish("Sash", (0.284, 0.021, 0.013), 0.043, 0.617)
rag = finish("Lac", (0.112, 0.009, 0.006))
lichen = finish("Lichen", (0.288, 0.156, 0.016), 0.032, 0.631)


def uv(x, y):
    return (x / 782, 1 - y / 521)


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


def scale(t):
    return 0.05 + 0.95 * (1 - t) ** 0.762


def sample(x, y, w=27, h=24):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


oval(head, 0.253 * X, 0.242 * Y, 0.206 * Z, panel, H, 32, 21, uv(493, 177))
# A triple lobe over mobile glass-black eyes. The mandibles tuck under it.
for s in sides:
    r = s * X
    p = head + 0.174 * r + 0.179 * F
    n = 0.571 * r + 0.824 * F
    oval(p, 0.072 * X, 0.067 * Y, 0.077 * Z, dusk, H)
    bead(p + 0.028 * n, 0.052, H, eye)
    bead(p + 0.072 * n + 0.008 * Z, 0.018, H, black)
    bead(p + 0.074 * n + 0.024 * Z + 0.01 * r, 0.006, H, chalk)
    arc(
        [
            p + 0.051 * r - 0.017 * F,
            p + 0.056 * Z + 0.034 * F,
            p - 0.047 * r + 0.032 * F + 0.039 * Z,
        ],
        0.016,
        H,
        brown,
    )
    w = group(f"Feeler.{s}")
    c = head + 0.174 * r + 0.075 * Z + 0.154 * F
    feel = [
        c,
        c + 0.083 * r + 0.084 * F + 0.149 * Z,
        c + 0.183 * r + 0.204 * F + (0.204 + 0.051 * s) * Z,
        c + 0.329 * r + 0.316 * F + 0.166 * Z,
        c + 0.416 * r + 0.427 * F + 0.057 * Z,
    ]
    bead(c, 0.029, w, brown)
    for j in range(14):

        def segment(t):
            return path(feel, (j + t) / 14)

        rad = 0.0127 - 0.00059 * j
        tube(
            segment,
            lambda t: rad * (1 + 0.176 * sin(pi * t)),
            w,
            panel,
            5,
            7,
            sample(445, 244),
        )
        bead(segment(0), rad * 1.107, w, dusk)
    w = group(f"Mandible.{s}")
    for j in range(3):
        a = head + 0.166 * F - 0.052 * Z + r * (0.023 + 0.053 * j)
        b = a + (0.073 - 0.012 * j) * F - 0.079 * Z
        c = b - 0.024 * r + 0.034 * F - 0.078 * Z
        bead(a, 0.036, w, dusk)
        arc([a, b, c], lambda t: 0.036 * scale(t), w, brown, 10, 8)
        arc(
            [b, c, c + 0.027 * Y - 0.017 * r - 0.028 * Z],
            lambda t: 0.014 * scale(t),
            w,
            dusk,
            9,
            6,
        )


def mask(t, v):
    a = (v - 0.5) * 2.41

    return (
        head
        + 0.205 * sin(a) * X
        + 0.277 * sin(1.477 * t) * F
        + (0.243 * cos(a) * (1 - t**2) - 0.061 * t + 0.072 * abs(a) * t) * Z,
        H,
        uv(497 + 52 * sin(a), 135 + 75 * t),
    )


grid(18, 26, mask, panel, True)
tube(lambda t: mask(1, t)[0], 0.012, H, lime, 21, 6)
for i in range(44):
    p = mask(rand(0.411, 0.914), rand(0.063, 0.935))[0]
    bead(p, rand(0.004, 0.016), H, rng.choice((brown, chalk, lime)))
for s in sides:
    arc(
        [
            mask(0.946, 0.537)[0],
            head + 0.241 * F + 0.132 * s * X + 0.029 * Z,
            head + 0.147 * F + 0.216 * s * X + 0.084 * Z,
            head + 0.207 * s * X + 0.127 * Z,
        ],
        lambda t: 0.012 + 0.009 * t,
        H,
        brown,
    )

# Seven independent tergites. Each side has its own flared margin, eroded edge and inset fossil.
oval(V((0, 0.047, 0.726)), 0.405 * X, 0.698 * Y, 0.373 * Z, dusk, B, 33, 19)
for i in range(7):
    w = group(f"Shell.{i}")
    y = -0.552 + 0.208 * i
    width = (0.341, 0.453, 0.563, 0.617, 0.561, 0.484, 0.379)[i]
    height = (0.382, 0.522, 0.629, 0.672, 0.636, 0.53, 0.404)[i]
    fall = (0, 0, 0.006, 0.016, 0.024, 0.063, 0.114)[i]

    def shell(t, v):
        a = v * 1.89
        bend = sin(a)
        relief = (
            0.007 * sin(39 * t + 17 * a + i)
            + 0.005 * cos(27 * a - i)
            + 0.004 * sin(79 * v + 15 * t)
        )
        scale0 = 0.959 + 0.101 * sin(t * 2.13) + 0.023 * t
        dx = (width * scale0 + relief) * bend
        dy = (
            y
            + 0.393 * t
            - 0.177
            - 0.047 * bend * bend
            + 0.059 * t * abs(v) ** 4
            + 0.014 * sin(v * 22 + i) * t
        )
        dz = (
            0.706
            - fall
            + height * cos(a) * scale0
            + relief
            - 0.041 * abs(v) ** 4
            - 0.119 * max(0, i - 4) * t * 0.5
            + 0.087 * cos(pi * i / 6) ** 2 * abs(v) ** 3
        )
        return V((dx, dy, dz))

    for s in sides:

        def crust(t, v):
            return (
                shell(t, s * v),
                w,
                uv(366 - 61 * (t - 0.5) - 45 * (i - 2) + 18 * v, 60 + 181 * v + 7 * i),
            )

        grid(19, 29, crust, panel, s < 0)

        def edge(t, v):
            p = shell(1, s * v)
            return (
                p + t * (V((0, p.y, 0.611)) - p) * 0.268 - t * 0.069 * Y,
                w,
                uv(267 + 12 * t, 101 + 142 * v),
            )

        grid(5, 29, edge, panel, s < 0)
        tube(
            lambda u: shell(1, s * u),
            lambda t: 0.009 + 0.003 * cos(78 * t),
            w,
            brown,
            29,
            5,
        )
        tube(lambda u: shell(u, s), 0.017, w, panel, 22, 6, sample(255, 174))
        for j in range(38):
            a = rand(0.219, 0.907)
            t = rand(0.124, 0.994)
            p = shell(t, a * s)
            r = rand(0.006, 0.023)
            oval(
                p,
                0.614 * r * X,
                r * Y,
                0.886 * r * Z,
                rng.choice((brown, lime, chalk, dusk)),
                w,
                6,
                4,
            )
        if i in [2, 3, 5]:
            p = shell(0.644, s * 0.592)

            def spiral(t):
                r = 0.007 + 0.096 * t
                return (
                    shell(
                        0.644 + r * cos(19 * t) / 0.364,
                        s * (0.592 + r * sin(19 * t) / 1.187),
                    )
                    + 0.005 * s * X
                )

            tube(spiral, lambda t: 0.004 + 0.012 * t, w, brown, 65, 5)
            for j in range(23):
                b = j / 23
                p = spiral(b)
                bead(p, 0.005 + 0.012 * b, w, lime)
        if i in [1, 2, 3, 4, 6]:
            u = rand(0.341, 0.702)
            v = rand(0.176, 0.529)
            for j in range(57):
                p = shell(u + rand(-0.143, 0.142), s * (v + rand(-0.051, 0.051)))
                r = rand(0.004, 0.023)
                oval(p, 0.662 * r * X, 1.136 * r * Y, r * Z, lichen, w, 6, 4)
# A fitted pygidium closes the posterior around the tapered shaft.
w = group("Shell.6")
for j in range(3):
    p = V((0, 0.745 + j * 0.057, 0.609 - j * 0.059))
    oval(
        p,
        (0.346 - 0.057 * j) * X,
        0.124 * Y,
        (0.248 - 0.041 * j) * Z,
        panel,
        w,
        26,
        13,
        uv(187, 232),
    )
    for i in range(24):
        a = i * tau / 24
        q = p + V((cos(a) * (0.296 - 0.062 * j), 0.062, sin(a) * (0.215 - 0.049 * j)))
        bead(q, rand(0.011, 0.031), w, rng.choice((lime, brown, dusk)))


def spindle(a, b, r, w, u, v):
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.678 + 0.29 * sin(pi * t) + 0.32 * t**6 + 0.073 * cos(10 * t)),
        w,
        panel,
        13,
        10,
        sample(u, v, 12, 23),
    )
    d = (b - a).normalized()
    e = d.orthogonal().normalized()
    f = d.cross(e)
    ring(a.lerp(b, 0.869), e * r, f * r, 0.009, w, brown, 14, 5)
    bead(a, r * 0.802, w, dusk)


for id, (a, k, h, i, s) in legs.items():
    thigh = group("Leg" + id)
    shin = group("Shin" + id)
    spindle(a, k, 0.069, thigh, 272, 318)
    spindle(k, k.lerp(h, 0.613), 0.053, shin, 303, 348)
    spindle(k.lerp(h, 0.613), h, 0.035, shin, 296, 347)
    n = V((s * 0.087, 0.053 * (i - 2), -0.018))
    oval(h, 0.022 * X, 0.023 * Y, 0.034 * Z, brown, shin, 9, 6)
    # Claw is horizontal at rest. The distal point stays clear during the roll.
    for j in sides:
        arc(
            [h, h + n * 0.53 + 0.004 * Z + 0.019 * j * Y, h + n + 0.029 * j * Y],
            lambda t: 0.013 * scale(t),
            shin,
            dusk,
            7,
            5,
        )
    for j in range(5):
        p = k.lerp(h, 0.261 + 0.099 * j)
        arc(
            [p, p + 0.069 * s * X - 0.05 * Z],
            lambda t: 0.008 * scale(t),
            shin,
            lime,
            4,
            4,
        )

# Both grasping pairs and their terminal claws pivot with the survey pin.
for j in range(2):
    for s in sides:
        r = s * X
        c = pin + (-0.537 + 0.32 * j) * axis
        a = c + 0.158 * r + 0.256 * Z + 0.128 * Y
        k = c + 0.269 * r + 0.132 * Z + 0.022 * Y
        h = c + 0.103 * r + 0.046 * Z
        spindle(a, k, 0.063, P, 446, 239)
        spindle(k, h, 0.051, P, 474, 251)
        for t in sides:
            p = h + 0.021 * t * Y
            q = c + 0.011 * r - 0.094 * Z + 0.024 * t * Y
            arc(
                [p, p + 0.011 * F - 0.065 * Z, p - 0.026 * r - 0.113 * Z, q],
                lambda t: 0.023 * scale(t),
                P,
                brown,
                13,
                7,
            )
            arc(
                [q + 0.031 * r + 0.009 * Z, q, q - 0.017 * r + 0.016 * Z],
                lambda t: 0.008 * scale(t),
                P,
                dusk,
            )

up = axis.cross(-X)
tube(
    lambda t: button + t * 2.41 * axis,
    lambda t: 0.004 + 0.099 * (1 - t**3.386),
    P,
    panel,
    46,
    26,
    sample(429, 317, 121, 13),
)
tube(
    lambda t: button + (1.994 + t * 0.437) * axis,
    lambda t: 0.052 * scale(t),
    P,
    dark,
    9,
    16,
)
for i in range(13):
    p = button + axis * (0.239 + i * 0.116)
    r = 0.004 + 0.099 * (1 - ((0.239 + i * 0.116) / 2.41) ** 3.386)
    ring(p, r * X, r * up, 0.006, P, dark, 24, 4)
    tube(
        lambda t: p
        + X * 1.021 * r * cos(t * 1.2)
        + up * 1.021 * r * sin(t * 1.2)
        + 0.046 * axis,
        0.005,
        P,
        brass,
        6,
        4,
    )
cap = group("Boss")
oval(button, 0.191 * X, 0.082 * axis, 0.191 * up, brass, cap, 34, 12)
for j in range(3):
    r = (0.183, 0.157, 0.062)[j]
    ring(button - (0.028 + 0.026 * j) * axis, r * X, r * up, 0.009, cap, dark, 38, 6)
for j in range(16):
    a = j * tau / 16
    bead(button - 0.061 * axis + 0.131 * (X * cos(a) + up * sin(a)), 0.009, cap, dark)
bead(button - 0.079 * axis, 0.043, cap, brass)
w = group("Knot")
knot = button + 0.16 * axis
for j in range(6):
    ring(
        knot + axis * 0.013 * (j - 3),
        0.112 * X,
        0.114 * up,
        0.019,
        w,
        cloth if j % 2 else rag,
    )
for s in sides:
    q = knot - 0.094 * up + 0.052 * s * X
    bead(q, 0.056, w, cloth)
    for j in range(4):

        def sash(t, v):
            u = (v - 0.5) * 0.036
            l = 0.263 + 0.067 * s + 0.049 * cos(j * 2.8) + 0.018 * sin(4 * v)
            p = q + V(
                (
                    u + s * (0.025 * j + 0.043 * sin(4 * t) + 0.089 * t),
                    0.097 * t + 0.043 * sin(8 * t + 0.7 * j),
                    -l * t,
                )
            )
            return p, w, uv(641 + 8 * v, 326 + 74 * t)

        grid(18, 4, sash, cloth if j % 3 else rag)
        tube(lambda t: sash(t, 0.198)[0], lambda t: 0.006 * scale(t), w, rag, 15, 5)
mesh.finish("The Long Mile")
counts = dict(Idle=116, Move=48, Attack=114, Hit=28, Victory=118, Yield=88)

# The carapace is not spherical. Measure its rotating support envelope from the actual
# weighted surface at every frame so that the plates can roll over the ground.
import numpy as np

cloud = {b.name: [] for b in rig.data.bones}
for pt, w in zip(mesh.verts, mesh.weights):
    cloud[w[0][0]].append(tuple(pt))
cloud = {k: np.array(v) for k, v in cloud.items() if v}


def pose(name, t, p, key, beat):
    def ramp(a, b, c=116, d=125):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    walk = float(name == "Move")
    sniff = beat("Idle", 0.134, 0.286, 0.482, 0.801)
    brace = ramp(0, 21, 27, 44)
    curl = ramp(19, 34, 72, 93)
    roll = ramp(27, 77)
    rush = ramp(22, 46, 64, 94)
    pull = ramp(69, 82, 91, 109)
    hit = beat("Hit", 0.021, 0.209, 0.253, 0.615)
    kick = beat("Hit", 0.273, 0.518, 0.593, 0.936)
    boast = beat("Victory", 0.047, 0.367, 0.702, 0.953)
    count = beat("Victory", 0.208, 0.331, 0.467, 0.567) + beat(
        "Victory", 0.483, 0.601, 0.682, 0.776
    )
    bow = beat("Yield", 0.031, 0.611)
    rest = beat("Yield", 0.326, 0.962)
    slide = V(
        (
            0.018 * sin(p)
            + 0.038 * walk * sin(2 * p)
            - 0.17 * brace
            + 0.18 * pull
            + 0.653 * curl * (2 * roll - 1)
            + 0.067 * hit,
            0.012 * cos(p) + 0.11 * brace - 0.936 * rush + 0.109 * hit - 0.023 * kick,
            -0.012
            + 0.011 * sin(p)
            - 0.024 * walk * (1 + sin(2 * p))
            - 0.091 * brace
            - 0.062 * hit
            + 0.076 * boast
            - 0.19 * bow,
        )
    )
    turn = Q(Y, tau * roll)
    poses = {}

    def drive(b, q=Q(), delta=V((0, 0, 0))):
        bone = rig.data.bones[b]
        anchor = bone.head_local
        rot, origin = poses[bone.parent.name]
        poses[b] = rot @ q, origin + rot @ (anchor + delta - q @ anchor)
        key(b, q, delta)

    poses["Root"] = turn, root + slide - turn @ root
    drive(
        "Head",
        Q(
            Z,
            0.081 * sin(p)
            + 0.26 * sniff
            - 0.17 * brace
            + 0.147 * pull
            - 0.22 * hit
            + 0.094 * count,
        )
        @ Q(
            X,
            0.047 * cos(p)
            + 0.124 * walk * sin(3 * p)
            + 0.219 * curl
            + 0.179 * kick
            - 0.29 * boast
            + 0.367 * bow,
        ),
    )
    drive(
        "Pin",
        Q(
            Z,
            0.035 * sin(p) - 0.387 * brace + 0.126 * pull + 0.172 * hit + 0.085 * sniff,
        )
        @ Q(
            X,
            0.041 * cos(p)
            + 0.073 * walk * sin(2 * p)
            + 0.084 * brace
            + 0.142 * curl
            - 0.127 * hit
            - 0.236 * boast
            + 0.149 * count
            - 0.096 * bow,
        ),
    )
    drive("Boss")
    drive(
        "Knot",
        Q(
            Y,
            0.113 * sin(2 * p)
            + 0.27 * walk
            + 0.323 * brace
            + 0.65 * curl
            + 0.21 * hit
            - 0.473 * boast
            + 0.417 * rest,
        )
        @ Q(
            X,
            0.16 * sin(p)
            - 0.411 * walk
            - 0.211 * brace
            - 0.641 * curl
            - 0.19 * hit
            - 0.36 * boast
            - 1.12 * rest,
        ),
    )
    for s in sides:
        drive(
            f"Feeler.{s}",
            Q(
                X,
                0.114 * sin(2 * p + s)
                - 0.27 * sniff
                + 0.346 * curl
                - 0.26 * hit
                - 0.319 * boast
                + 0.311 * bow,
            )
            @ Q(
                Z, s * (0.153 * sin(p + s) + 0.284 * walk + 0.336 * curl + 0.64 * rest)
            ),
        )
        drive(
            f"Mandible.{s}",
            Q(
                Y,
                s
                * (
                    0.196 * sin(4 * p)
                    + 0.221 * sniff
                    + 0.291 * brace
                    - 0.234 * curl
                    + 0.218 * kick
                    + 0.36 * count
                    + 0.117 * rest
                ),
            ),
        )
    for i in range(7):
        drive(
            f"Shell.{i}",
            Q(
                X,
                0.039 * sin(p - 0.74 * i)
                + walk * 0.041 * sin(3 * p - i)
                + (0.022 * (3 - i)) * curl
                + 0.154 * hit
                - 0.107 * kick
                + 0.082 * boast
                - 0.096 * rest,
            ),
            Z * (0.009 * sin(2 * p - i) - 0.064 * curl + 0.026 * count),
        )
    for id, (a, k, h, i, s) in legs.items():
        phase = p + pi * ((i + (s > 0)) % 2)
        lift = max(0, sin(phase)) ** 2
        goal = (
            h
            + walk * (0.173 * cos(phase) * Y + 0.129 * lift * Z)
            + curl * (-0.294 * s * X + 0.318 * Z - 0.106 * (i - 2) * Y)
        )
        uq, lq, disp = solve(a, k, h, a + slide, goal, s * X + 0.114 * (i - 2) * Y)
        drive("Leg" + id, uq, disp)
        drive("Shin" + id, uq.inverted() @ lq)
    if cloud:

        def lowest(n, cloud):
            rot, offset = poses[n]
            x, y, z = rot.to_matrix()[2]
            return (
                cloud[:, 0] * x + cloud[:, 1] * y + cloud[:, 2] * z
            ).min() + offset.z

        slide.z -= min(lowest(n, a) for n, a in cloud.items())
    key("Root", turn, slide)


bake(rig, tuple(counts.values()), pose)
