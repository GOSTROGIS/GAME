"""Bog-Charm Tender • The reed coven. Blender 4.3 -- model.glb."""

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
    "Bog-Charm Tender", bpy.data.armatures.new("Charm Reversal")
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
rng = random.Random(8491)
rand = rng.uniform
root = V((0, 0.017, 0.887))
bones["Root"].head = root
bones["Root"].tail = root + 0.177 * Z
# A bent yoke. Looking down from above, no two branches lie in the same plane.
axes = {}
for s in sides:
    p = V((s * 0.229, 0.019 + 0.063 * s, 0.907))
    tip = V((-0.637, -0.161, 2.089)) if s < 0 else V((0.714, 0.154, 1.785))
    crown = V((-0.087, -0.174, 1.822)) if s < 0 else V((-0.043, 0.221, 2.236))
    axes[s] = p, tip, crown
    joint(f"Arm.{s}", p, tip, "Root")
    joint(f"Rail.{s}", tip, crown, f"Arm.{s}")

    joint(f"Claw.{s}", p, p - Z * 0.337, "Root")
joint("Chimes", root, root - Z * 0.239, "Root")
head = axes[1][2]
joint("Head", head, head + V((-0.09, -0.138, 0.08)), "Rail.1")
joint(
    "Veil.1",
    head + V((-0.09, -0.138, 0.08)),
    head + V((-0.159, -0.364, -0.157)),
    "Head",
)
joint(
    "Veil.2",
    head + V((-0.159, -0.364, -0.157)),
    head + V((-0.163, -0.496, -0.478)),
    "Veil.1",
)


def spar(s, t):
    p, tip, _ = axes[s]
    return p.lerp(tip, t) + V(
        (s * 0.037 * sin(t * pi), s * 0.167 * sin(t * pi), 0.013 * sin(t * tau))
    )


def rail(s, t):
    _, tip, d = axes[s]
    return tip.lerp(d, t) + V(
        (0.014 * sin(t * pi), s * 0.136 * sin(t * pi), -0.072 * sin(t * pi))
    )


def bar(t):
    return (
        axes[-1][0].lerp(axes[1][0], t)
        - Z * 0.052 * sin(t * pi)
        + Y * 0.112 * sin(t * pi)
    )


drops = []


def hanger(parent, p, delta=V((0, 0, -0.173)), size=1, twist=0):
    n = f"Pendant.{len(drops):02d}"
    b = p + delta
    joint(n, p, b, parent)
    drops.append((n, parent, p, b, size, twist))
    return n, b


for s in sides:
    for j in range(6):
        t = (j + 0.69) / 6.43
        hanger(f"Arm.{s}", spar(s, t), V((s * 0.079, -0.049, -0.175)), 0.872, s * 0.22)
    for j in range(4 if s < 0 else 7):
        t = (j + 0.63) / (4.54 if s < 0 else 7.39)
        hanger(f"Rail.{s}", rail(s, t), V((-0.009, -0.028, -0.183)), 0.968, s * 0.16)
    parent = f"Cord.{s}"
    p = axes[s][2] if s < 0 else rail(s, 0.756)
    joint(parent, p, p - Z * 0.175, f"Rail.{s}")
    for j in range(5 if s < 0 else 6):
        parent, p = hanger(parent, p, V((s * 0.022, -0.017, -0.167)), 0.826, s * 0.119)
    parent = f"Claw.{s}"
    p = axes[s][0]
    for j in range(3):
        parent, p = hanger(parent, p, V((s * 0.034, -0.015, -0.178)), 0.923, s * 0.094)
    joint(f"Tassel.{s}", p, p + V((s * 0.039, 0, -0.173)), parent)
for j in range(4):
    hanger("Chimes", bar((j + 1) / 5), V((0, -0.077, -0.213)), 0.946)

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
wood = mesh.front = finish("Charred willow", (0.081, 0.061, 0.038), 0.127, 0.538)
rush = finish("Winter rush", (0.276, 0.179, 0.076), 0.138, 0.618)
reed = finish("Reed gold", (0.449, 0.292, 0.117), 0.23, 0.593)
stain = finish("Fen stain", (0.076, 0.095, 0.069), 0.183, 0.547)
bark = finish("Bog oak", (0.034, 0.023, 0.017), 0.083, 0.487)
dusk = finish("Dusk blade", (0.138, 0.074, 0.033), 0.137, 0.616)
fibre = finish("Bog fibre", (0.137, 0.11, 0.067), 0.183, 0.622)
glass = finish("Bog glass", (0.012, 0.019, 0.024), 0.456, 0.267)
rim = finish("Burnished rim", (0.172, 0.156, 0.121), 0.636, 0.321)
spark = finish("Mire glint", (0.127, 0.317, 0.309), 0.529, 0.283, 0.157)
eyes = finish("Wick eyes", (0.179, 0.369, 0.212), 0.382, 0.217, 0.838)
knot = finish("Sedge knot", (0.121, 0.087, 0.041), 0.227, 0.473)
brass = finish("Old brass", (0.237, 0.151, 0.061), 0.674, 0.427)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


# Four surface strands share one willow core. Each binding tightens over the branch below.
def cane(fn, r, w, n=57):
    def stria(t, a):
        d = (fn(t + 0.001) - fn(t - 0.001)).normalized()
        basis = X if abs(d.x) < 0.87 else Z
        u = d.cross(basis).normalized()
        return u * cos(a) + d.cross(u) * sin(a)

    tube(fn, lambda t: r * (1 + 0.079 * sin(41 * t)), w, wood, n, 14)
    for i in range(4):
        tube(
            lambda t: fn(t) + stria(t, 10 * t + i * 1.571) * r * 0.837,
            r * 0.269,
            w,
            [dusk, fibre, wood, bark][i],
            n,
            6,
        )
    for t in [0.052, 0.113, 0.287, 0.533, 0.714, 0.89, 0.954]:
        for z in [0, 0.009]:
            tube(
                lambda v: fn(t + z) + stria(t + z, v * tau) * r * 1.074,
                r * 0.153,
                w,
                knot if z else brass,
                17,
            )


def bind(p, d, r, w):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    for j in range(11):
        h = p + d.normalized() * (j - 5) * r * 0.207
        ring(
            h,
            a * r * (1 + 0.083 * cos(j)),
            (b + d.normalized() * 0.31 * sin(j)) * r,
            0.006,
            w,
            brass if j % 5 == 0 else fibre,
            21,
            6,
        )
    for i in range(12):
        off = (a * sin(i * tau / 12) + b * cos(i * tau / 12)) * r
        arc(
            [
                p + off * 0.827,
                p + off * 1.121 + d.normalized() * r,
                p + off * 1.719 + d.normalized() * rand(0.057, 0.102),
            ],
            lambda t: 0.004 * (1 - 0.83 * t),
            w,
            reed if i % 5 == 0 else wood,
            7,
        )


w = group("Root")
cane(bar, 0.042, w, 46)
bind(bar(0.5), Z, 0.033, w)
for s in sides:
    p, tip, crown = axes[s]
    w = group(f"Arm.{s}")
    cane(lambda t: spar(s, t), 0.026, w)
    bind(p, (tip - p), 0.047, w)
    bind(tip, (p - tip), 0.032, w)
    w = group(f"Rail.{s}")
    cane(lambda t: rail(s, t), 0.016, w, 44)
    bind(crown, (tip - crown), 0.028, w)
    if s < 0:
        for j in range(2):
            ring(
                tip + Z * 0.068,
                (0.061 - 0.009 * j) * X,
                (0.067 - 0.009 * j) * Z,
                0.006,
                w,
                brass if j == 0 else wood,
                38,
                7,
            )
        for j in range(15):
            d = X * sin(tau * j / 15) + Z * cos(tau * j / 15)
            bead(tip + Z * 0.068 + d * 0.064, 0.007, w, rim)
    w = group(f"Tassel.{s}")
    q = p + V((s * 0.102, -0.045, -0.534))
    bind(q, -Z, 0.024, w)
    for i in range(12):
        a = i * tau / 12
        dst = q + V((s * 0.042 + 0.037 * sin(a), 0.036 * cos(a), rand(-0.193, -0.151)))
        arc(
            [q, q.lerp(dst, 0.681) + Y * 0.006, dst],
            rand(0.005, 0.009),
            w,
            wood if i % 3 else rush,
            12,
        )
        ring(q.lerp(dst, 0.753), X * 0.009, Y * 0.009, 0.002, w, brass, 9)

# A folded reed hood: each blade twists along the spine and narrows independently.
spine = [
    head + 0.103 * X - 0.029 * Z,
    head - 0.079 * X + 0.108 * Z - 0.111 * Y,
    head + V((-0.153, -0.324, 0.019)),
    head + V((-0.186, -0.459, -0.213)),
    head + V((-0.159, -0.554, -0.528)),
]


def hood(t):
    return path(spine, t)


def plume(t):
    if t < 0.51:
        return mix("Head", "Veil.1", ease((t - 0.144) * 3.1))
    return mix("Veil.1", "Veil.2", ease((t - 0.524) * 3.072))


def sweep(t, a, k):
    p = hood(t)
    d = (hood(min(1, t + 0.002)) - hood(max(0, t - 0.002))).normalized()
    u = d.cross(X).normalized()
    v = d.cross(u)
    radius = (0.054 + 0.077 * sin(pi * t) ** 1.421) * min(1, (1.016 - t) * 3.92)
    return p + (u * sin(a) + v * cos(a)) * radius * k


grid(49, 35, lambda t, v: (sweep(t, v * tau, 0.783), plume(t), (t, v)), bark)
for j in range(62):
    a = j * tau / 62
    k = rand(0.817, 1.151)
    b = rand(0.06, 0.47)
    h = rand(0.017, 0.264) if j % 6 == 0 else rand(0.001, 0.048)
    end = rand(0.627, 0.943) if j % 6 == 0 else rand(0.946, 1)
    m = [reed, wood, rush, dusk, stain, rush, wood][j % 7]

    def blade(u, v):
        t = u * end
        a1 = a + b * sin(t * 5.09) + h * 9
        q = sweep(
            t,
            a1 + 0.082 * (2 * v - 1) * (1 - u**6),
            k + 0.094 * sin(pi * v) + 0.049 * cos(23 * t + a),
        )
        return (
            q
            + Z * h * (1 - u) ** 5
            + V((0.018 * sin(a * 3), -0.041, 0.059 * cos(a))) * u**8
        )

    grid(38, 4, lambda t, v: (blade(t, v), plume(t * end), (t, v)), m)
    tube(
        lambda t: blade(t, 0.5),
        lambda t: 0.002 * (1 - 0.84 * t),
        lambda t: plume(t * end),
        fibre if j % 3 else reed,
        32,
        4,
    )
    if j % 3 == 0:
        for i in range(7):
            t = 0.071 + i * 0.129
            q = blade(t, 0.5)
            arc(
                [
                    q,
                    q + V((0.017 * sin(a), -0.022, 0.014)),
                    q + V((0.037 * sin(a), -0.031, rand(0.011, 0.071))),
                ],
                lambda u: 0.004 * (1 - 0.89 * u),
                plume(t * end),
                brass if i % 4 == 0 else bark,
                7,
                4,
            )
for t in [0.139, 0.369, 0.732, 0.789, 0.854]:
    tube(
        lambda v: sweep(t + 0.016 * sin(tau * v), v * tau, 1.069),
        0.005,
        plume(t),
        brass if t > 0.7 else knot,
        38,
        5,
    )
for s in sides:
    q = hood(0.588) + F * 0.112 + X * 0.053 * s
    oval(q, 0.037 * X, 0.029 * Y, 0.033 * Z, glass, plume(0.588), 19, 12)
    ring(q - 0.019 * Y, 0.026 * X, 0.03 * Z, 0.004, plume(0.588), brass, 21)
    oval(q - 0.032 * Y, 0.008 * X, 0.007 * Y, 0.019 * Z, eyes, plume(0.588), 12, 9)

# The black face and the inscribed reverse occupy opposite halves of each lenticular pendant.
for i, (n, parent, p, b, k, a) in enumerate(drops):
    w = group(n)
    d = (b - p).normalized()
    c = b - (b - p) * 0.342
    u = X * cos(a) + F * sin(a)
    u = (u - d * u.dot(d)).normalized()
    v = d.cross(u)
    r = 0.035 * k
    height = 0.063 * k
    arc([p, c, b], 0.0038, w, bark, 7, 6)
    for j in range(3):
        q = p + (b - p) * (0.069 + j * 0.097)
        ring(
            q, u * 0.009 if j % 2 == 0 else v * 0.01, d * 0.012, 0.003, w, brass, 11, 4
        )
    bead(c - height * d, 0.008, w, knot)
    oval(c, r * u, 0.017 * v, d * height, glass, w, 18, 12)
    ring(c, u * r, d * height, 0.0031, w, rim, 22, 5)
    oval(
        c - v * 0.009,
        r * 0.941 * u,
        -0.013 * v,
        d * height * 0.954,
        wood if i % 4 else stain,
        w,
        16,
        10,
    )
    ring(c - v * 0.016, u * r * 0.714, d * height * 0.704, 0.002, w, brass, 18, 5)
    arc(
        [
            c - v * 0.019 - d * height * 0.493,
            c - v * 0.025,
            c - v * 0.019 + d * height * 0.423,
        ],
        0.0024,
        w,
        rim,
        5,
        5,
    )
    for s in sides:
        arc(
            [c - v * 0.023, c - v * 0.019 + s * 0.012 * u - 0.017 * d],
            0.0024,
            w,
            rim,
            4,
            5,
        )
    bead(c - v * 0.021, 0.006, w, spark)
    if i % 4 == 1:
        bead(c + v * 0.017, 0.003, w, spark)

mesh.finish("Turn her charms to the path")


def pose(name, t, p, key, beat):
    def call(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    open_row = call(3, 21, 28, 43)
    pull = call(15, 33, 36, 49)
    strike = call(32, 50, 50, 71)
    echo = call(51, 62, 68, 86)
    hit = beat("Hit", 0.012, 0.211, 0.316, 0.927)
    ripple = beat("Hit", 0.191, 0.494, 0.547, 0.964)
    rise = beat("Victory", 0.037, 0.342, 0.71, 0.983)
    display = beat("Victory", 0.273, 0.476, 0.571, 0.846)
    fold = beat("Yield", 0.091, 0.831)
    hush = beat("Yield", 0.406, 0.978)
    breath = sin(p)
    shift = V(
        (
            0.023 * breath
            + 0.137 * step * sin(p)
            - 0.093 * pull
            + 0.051 * strike
            + 0.127 * hit,
            0.024 * cos(p)
            + 0.073 * step * sin(p * 2)
            + 0.143 * pull
            - 0.517 * strike
            + 0.16 * hit,
            0.036 * sin(p)
            + 0.113 * step
            + 0.072 * step * cos(2 * p)
            + 0.152 * pull
            + 0.078 * strike
            + 0.065 * hit
            + 0.192 * rise
            - 0.059 * fold,
        )
    )
    sway = (
        Q(
            Z,
            0.058 * breath
            + 0.166 * step * cos(p)
            - 0.302 * pull
            + 0.079 * strike
            + 0.272 * hit
            + 0.342 * display,
        )
        @ Q(
            X,
            0.024 * cos(p)
            + 0.128 * step
            - 0.184 * pull
            + 0.361 * strike
            - 0.266 * hit
            + 0.184 * rise
            + 0.524 * fold,
        )
        @ Q(Y, 0.031 * breath + 0.057 * step * sin(p) + 0.127 * pull - 0.197 * hit)
    )
    key("Root", sway, shift)
    world = {"Root": sway}

    def spin(n, parent, rot):
        key(n, rot)
        world[n] = world[parent] @ rot

    spin(
        "Chimes",
        "Root",
        Q(
            X,
            0.073 * breath
            + 0.182 * step
            - 0.289 * pull
            + 0.361 * strike
            - 0.347 * hit
            + 0.199 * display
            - 0.226 * hush,
        ),
    )
    for s in sides:
        phase = p + 0.561 * s
        spin(
            f"Arm.{s}",
            "Root",
            Q(
                Y,
                s
                * (
                    0.031 * sin(phase)
                    + 0.064 * step * cos(phase)
                    + 0.141 * open_row
                    - 0.147 * strike
                    + 0.137 * hit
                    + 0.113 * rise
                    - 0.369 * fold
                ),
            )
            @ Q(
                X,
                0.069 * cos(phase)
                + 0.125 * step * sin(phase)
                + 0.118 * open_row
                - 0.203 * pull
                + 0.336 * strike
                + 0.096 * echo
                + 0.191 * hit
                - 0.091 * rise
                + 0.263 * hush,
            ),
        )
        spin(
            f"Rail.{s}",
            f"Arm.{s}",
            Q(
                Z,
                s
                * (
                    0.094 * sin(phase)
                    + 0.184 * step
                    + 0.351 * pull
                    - 0.151 * strike
                    + 0.167 * hit
                    - 0.291 * display
                    + 0.432 * fold
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.042 * sin(phase)
                    + 0.217 * open_row
                    - 0.224 * strike
                    - 0.137 * hit
                    + 0.247 * rise
                    - 0.313 * fold
                ),
            ),
        )
        spin(
            f"Cord.{s}",
            f"Rail.{s}",
            Q(
                Y,
                s
                * (
                    0.087 * sin(phase)
                    + 0.151 * pull
                    - 0.337 * strike
                    - 0.174 * hit
                    + 0.264 * rise
                    + 0.267 * hush
                ),
            ),
        )
        spin(
            f"Claw.{s}",
            "Root",
            Q(
                X,
                0.11 * cos(phase)
                + 0.451 * step * cos(p) * s
                + 0.218 * pull
                - 0.358 * strike
                + 0.194 * hit
                + 0.529 * fold,
            )
            @ Q(Y, -s * (0.088 + 0.041 * breath + 0.23 * strike + 0.176 * rise)),
        )
    spin(
        "Head",
        "Rail.1",
        Q(
            Z,
            -0.037
            + 0.181 * breath
            + 0.227 * open_row
            - 0.218 * strike
            + 0.271 * hit
            - 0.439 * rise,
        )
        @ Q(
            X,
            0.033 * sin(p * 2)
            - 0.218 * pull
            - 0.791 * strike
            + 0.197 * echo
            + 0.219 * hit
            - 0.061 * rise
            - 0.326 * fold,
        ),
    )
    for j in [1, 2]:
        spin(
            f"Veil.{j}",
            "Head" if j == 1 else "Veil.1",
            Q(
                Y,
                0.073 * cos(p - 0.527 * j)
                + 0.151 * step
                + 0.276 * pull
                - 0.118 * strike
                + 0.235 * ripple
                - 0.211 * rise,
            )
            @ Q(
                X,
                0.059 * sin(p - 0.427 * j)
                + 0.114 * pull
                - 0.478 * strike
                + 0.339 * echo
                - 0.245 * hit
                + 0.198 * display
                + 0.178 * hush,
            ),
        )
    # Pendants hang from moving rails. Each counter-rotates its parent's twist
    # before turning its own black glass outwards, one staggered row at a time.
    for i, (n, parent, a, b, k, tilt) in enumerate(drops):
        delay = (i % 7) * 1.69
        reverse = call(13 + delay, 31 + delay, 51 + delay, 78 + delay)
        phase = p + 0.631 * i
        angle = pi * (1 - reverse - 0.7 * hit - 0.894 * rise - 0.927 * fold)
        swing = (
            0.096 * cos(phase)
            + 0.187 * step * sin(phase)
            + 0.098 * open_row
            + 0.221 * pull
            - 0.563 * strike
            + 0.179 * echo
            + 0.297 * ripple
            - 0.154 * rise
        )
        tilt_wave = (
            0.041 * sin(phase)
            + 0.131 * step * cos(phase)
            + 0.228 * hit
            + 0.177 * display
            - 0.183 * hush
        )
        # Follow half the parent's swing through the first link of a row.
        link = world[parent] if not parent.startswith("Pendant") else sway
        relative = (
            link.slerp(Q(), 0.57)
            @ Q(X, swing)
            @ Q(Y, tilt_wave)
            @ Q((b - a).normalized(), angle + 0.083 * sin(phase))
        )
        spin(n, parent, world[parent].inverted() @ relative)
    for s in sides:
        parent = next(
            n
            for n, _, _, b, _, _ in drops
            if (b - (axes[s][0] + V((s * 0.102, -0.045, -0.534)))).length < 0.001
        )
        spin(
            f"Tassel.{s}",
            parent,
            world[parent].inverted()
            @ Q(
                X,
                0.16 * sin(p + s)
                + 0.321 * step * s * cos(p)
                + 0.211 * hit
                + 0.483 * fold
                - 0.111 * strike,
            )
            @ Q(
                Y, -s * (0.061 * breath + 0.226 * step + 0.314 * strike + 0.261 * rise)
            ),
        )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
