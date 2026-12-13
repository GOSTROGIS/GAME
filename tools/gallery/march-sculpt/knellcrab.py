"""Knell Crab · Gorath’s answering blow.
blender -b -t 1 -P knellcrab.py -- /tmp/knell_crab/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1237)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/knell_crab.png"
h.front = scale = paint("Cloister shell", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.394


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Cardinal eye", (0.924, 0.086, 0.018), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 760, 1 - v / 1140


arm = bpy.data.armatures.new("Bronze and velvet")
rig = h.rig = bpy.data.objects.new("Knell Crab", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve

soot = layer("Pitted carapace", 0.42, 0.343)
cast = layer("Cast bell", 0.344, 0.481)
pile = layer("Black velvet", 0.834, 0.021)
old = ink("Old copper", (0.081, 0.042, 0.024), 0.46, 0.47)
dark = ink("Furnace", (0.023, 0.014, 0.013), 0.421, 0.25)
coal = ink("Claw tips", (0.056, 0.034, 0.027), 0.335, 0.395)
gut = ink("Fire under ash", (0.211, 0.029, 0.004), 0.455, 0.172, 0.48)
flame = ink("Ash vents", (0.477, 0.046, 0.005), 0.408, 0.246, 0.827)
cord = ink("Gold thread", (0.56, 0.256, 0.041), 0.337, 0.642)
tassel = ink("Ochre", (0.325, 0.108, 0.009))
fur = ink("Velour", (0.039, 0.022, 0.021), 0.884)


def P(x, d, z):
    return x * X + d * F + z * Z


body = P(0, 0, 0.694)
head = P(0, 0.446, 0.686)
joint("Head", head, head + F * 0.133, "Root")
root.head = body
root.tail = body + Z * 0.112
legs = {}
arms = {}
for s in sides:
    k = f".{s}"
    q = P(0.129 * s, 0.562, 0.694)
    joint("Eye" + k, q, P(s * 0.221, 0.749, 0.884), "Head")
    joint("Jaw" + k, P(0.132 * s, 0.548, 0.563), P(0.036 * s, 0.746, 0.468), "Head")
    for i in range(4):
        a = P(s * (0.487 - 0.029 * abs(i - 1.5)), 0.265 - i * 0.184, 0.533)
        b = P(
            s * [0.898, 1.289, 1.381, 1.061][i],
            [0.702, 0.356, -0.251, -0.656][i],
            [0.545, 0.59, 0.614, 0.603][i],
        )
        c = P(
            s * [1.048, 1.564, 1.664, 1.275][i],
            [0.994, 0.546, -0.475, -0.931][i],
            0.0007,
        )
        n = f"Stride.{i}" + k
        joint(n, a, b, "Root")
        joint(n + ".Toe", b, c, n)
        legs[n] = (a, b, c, s, i)
    a = P(s * 0.326, 0.386, 0.603)
    b = P(s * 1.075, 0.442, 0.664)
    c = P(s * 0.717, 0.892, 0.622)
    n = "Arm" + k
    joint(n, a, b, "Root")
    joint(n + ".Wrist", b, c, n)
    joint("Bell" if s < 0 else "Velvet", c, c + F * 0.44, n + ".Wrist")
    arms[s] = a, b, c
bell = arms[-1][-1]
soft = arms[1][-1]
joint("Clapper", bell + F * 0.168, bell + F * 0.707, "Bell")
joint("Pincer", soft + F * 0.255, soft + F * 0.803 - Z * 0.112, "Velvet")
fringe = []
for i in range(4):
    p = (
        soft
        + F * (0.307 - 0.05 * i)
        + X * (0.231 - 0.012 * i)
        + Z * (0.071 - 0.071 * i)
    )
    joint(f"Fringe.{i}", p, p - Z * 0.209, "Velvet")
    fringe.append(p)
h.sculpt()
w = group("Root")
face = group("Head")


def patch(x, y, a, b):
    return lambda t, v: uv(x + a * (t - 0.5), y + b * cos(tau * v) * 0.5)


def spike(p, d, r, w, m=old):
    tube(
        lambda t: p + t * d + Z * r * 0.36 * sin(t * pi),
        lambda t: r * (1 - 0.952 * t),
        w,
        m,
        5,
        6,
    )


def band(p, d, r, w, m=old):
    x = d.orthogonal().normalized() * r
    ring(p, x, d.normalized().cross(x), r * 0.071, w, m, 17, 5)


# The upper shell consists of twelve lancets with raised ribs, quatrefoil tracery
# and alternating hooks. The undercroft remains visible from behind the walking legs.
oval(body - Z * 0.103, X * 0.721, Y * 0.542, Z * 0.284, scale, w, 40, 18, uv(356, 422))
for j in range(6):
    z = 0.359 + 0.043 * j
    f = 0.572 + 0.077 * j
    oval(
        P(0, -0.014, z),
        X * (0.76 * f),
        Y * (0.556 * f),
        Z * 0.078,
        dark if j % 2 == 0 else old,
        w,
        27,
        6,
    )
for s in sides:
    for i in range(6):
        a = (i - 2.5) * 0.441
        p = P(s * 0.649 * cos(a), 0.501 * sin(a), 0.594 + 0.012 * cos(a * 4))
        oval(p, X * 0.083, Y * 0.097, Z * 0.122, gut, w)
        arc([p + Z * 0.062, p + X * 0.081 * s, p - Z * 0.073], 0.009, w, flame, 7, 5)
# Blackened tail fan under the rear spire, with hot seams exposed.
for i in range(7):
    a = (i - 3) * 0.18
    n = P(sin(a), -cos(a), 0)
    d = P(cos(a), sin(a), 0)
    center = P(0.553 * sin(a), -0.471 * cos(a), 0.526)
    oval(center, d * 0.082, n * 0.094, Z * 0.129, soot, w, 14, 9, uv(353, 411))
    arc(
        [center + Z * 0.106, center + n * 0.084, center - Z * 0.117],
        0.023,
        w,
        old,
        8,
        6,
    )
    arc(
        [center + Z * 0.106, center + n * 0.104, center - Z * 0.117],
        0.007,
        w,
        flame,
        8,
        6,
    )
    spike(center + n * 0.067 - Z * 0.03, n * 0.04 - Z * 0.118, 0.031, w, coal)


def vault(t, a):
    r = t * (1 + 0.024 * cos(12 * a) * t**2 + 0.021 * cos(36 * a) * t**6)
    z = (
        1.121
        - 0.084 * t
        - 0.281 * t**2
        - 0.061 * t**4
        + 0.063 * t**2 * cos(12 * a)
        + 0.017 * t * sin(a * 9)
    )
    return P(0.948 * r * sin(a), 0.662 * r * cos(a), z)


def slat(t, v):
    a = tau * v
    return (
        vault(t, a),
        w,
        uv(383 + 236 * t * sin(a), 386 + 59 * t * cos(a) - 52 * (1 - t)),
    )


grid(27, 168, slat, soot, True)
grid(
    7,
    168,
    lambda t, v: (vault(0.49 + 0.51 * t, tau * v) - Z * 0.192 * (1 - t), w, (0, 0)),
    dark,
)
for i in range(12):
    a = tau * i / 12
    p = vault(1, a)
    spike(p - Z * 0.017, (p - P(0, 0, p.z)) * 0.149 - Z * 0.048, 0.064, w, coal)
    tube(lambda t: vault(t, a), lambda t: 0.009 + 0.013 * t, w, old, 21, 6)
    for j in range(4):
        t = 0.309 + 0.192 * j
        spike(
            vault(t, a),
            (Z + P(sin(a), cos(a), 0) * t) * (0.039 + 0.021 * j),
            0.026,
            w,
            coal,
        )

    def trace(u, v):
        return vault(u, a + v * tau / 12) + Z * 0.009

    for s in sides:
        for o in (0.042, 0.097):
            arc(
                [
                    trace(0.93, 0.5 + s * (0.5 - o)),
                    trace(0.697, 0.5 + s * (0.5 - o)),
                    trace(0.519 + o, 0.5 + s * 0.334),
                    trace(0.364 + o, 0.5),
                ],
                0.008 if o < 0.05 else 0.004,
                w,
                bronze,
                14,
                5,
            )

    def leaf(t):
        r = 0.092 + 0.026 * cos(4 * t * tau)
        return trace(0.674 + r * cos(t * tau), 0.5 + 2.13 * r * sin(t * tau))

    tube(leaf, 0.009, w, old, 32, 5)
    tube(lambda t: trace(0.976, t), 0.009, w, bronze, 14, 5)
    for j in range(11):
        v = (j + 0.5) / 11
        q = trace(0.978, v)
        bead(q, 0.008, w, brass if j % 3 == 0 else old, 6)
        if j % 2:
            spike(q, P(0.052 * sin(a), 0.048 * cos(a), -0.068), 0.024, w)
spike(P(0, 0, 1.092), Z * 0.192, 0.062, w, old)
for j in range(4):
    ring(
        P(0, 0, 1.114 + 0.032 * j),
        X * (0.063 - 0.011 * j),
        Y * (0.063 - 0.011 * j),
        0.006,
        w,
        bronze,
    )
# Paired articulated lenses and rasps.
oval(
    head - Z * 0.063, X * 0.316, Y * 0.228, Z * 0.213, soot, face, 26, 16, uv(342, 475)
)
oval(head + F * 0.139 - Z * 0.148, X * 0.19, Y * 0.087, Z * 0.129, black, face, 17)
for s in sides:
    k = f".{s}"
    u = group("Eye" + k)
    p = P(0.129 * s, 0.562, 0.694)
    tip = P(s * 0.221, 0.749, 0.884)
    axis = tip - p
    tube(
        lambda t: p + t * axis,
        lambda t: 0.031 + 0.024 * (1 - t) ** 3 + 0.006 * cos(t * 9),
        u,
        old,
        16,
        11,
    )
    for j in range(5):
        band(p + axis * (0.073 + j * 0.096), axis, 0.053 - 0.005 * j, u, bronze)
    bead(tip, 0.054, u, dark, 16)
    ring(tip + F * 0.029, X * 0.039, Z * 0.039, 0.009, u, bronze)
    bead(tip + F * 0.032, 0.036, u, eye, 16)
    bead(tip + F * 0.061, 0.012, u, pupil)
    bead(tip + F * 0.064 + Z * 0.016 - X * 0.008, 0.007, u, sun)
    q = P(s * 0.156, 0.591, 0.593)
    jaw = group("Jaw" + k)
    pts = [
        q,
        P(s * 0.102, 0.714, 0.619),
        P(s * 0.047, 0.789, 0.567),
        P(s * 0.026, 0.762, 0.436),
    ]
    tube(
        lambda t: path(pts, t),
        lambda t: 0.087 * (1 - t**3) + 0.004,
        jaw,
        cast,
        14,
        13,
        patch(368, 519, 36, 27),
    )
    for j in range(6):
        t = 0.239 + 0.087 * j
        band(
            path(pts, t),
            path(pts, t + 0.024) - path(pts, t),
            0.087 * (1 - t**3),
            jaw,
            old,
        )
    for j in range(5):
        p = q + P(0.05 * s, -0.016, -0.029 * j)
        spike(
            p,
            P(-0.114 * s, 0.115, -0.114 + j * 0.018),
            0.044,
            jaw,
            bronze if j == 0 else coal,
        )
    for j in range(4):
        q = P(s * (0.083 + 0.03 * j), 0.649 - 0.008 * j, 0.665 + 0.026 * j)
        spike(q, P(s * 0.145, -0.018, 0.101), 0.036, face, old)


# Chitin plates hinge on softer coal-coloured joints. Barbs follow the
# extensor side of every toe, leaving a smooth bearing point on the floor.
def shaft(a, b, r, u, end=False):
    d = b - a
    unit = d.normalized()
    x = unit.cross(Z).normalized()
    y = x.cross(unit)

    def rail(t):
        return a + d * t + y * (r * 0.611 * sin(pi * t))

    def width(t):
        return (
            r
            * (0.851 + 0.126 * sin(t * pi) + 0.04 * cos(33 * t))
            * (1 - 0.991 * t**1.476 if end else 1 - 0.25 * t)
        )

    tube(rail, width, u, soot, 22, 10, patch(60, 606, 36, 41))
    bead(a, r * 1.004, u, dark, 12)
    for t in (0.116, 0.18, 0.722):
        band(rail(t), unit, width(t) * 1.019, u, coal)
    for j in range(6):
        t = 0.22 + 0.103 * j
        v = (y + x * (-1) ** j * 0.51).normalized()
        spike(
            rail(t) + v * width(t) * 0.824,
            (v + d) * width(t) * 0.856,
            r * 0.237,
            u,
            coal,
        )


for n, (a, b, c, s, i) in legs.items():
    shaft(a, b, 0.093, group(n))
    shaft(b, c, 0.092, group(n + ".Toe"), True)
for s, (a, b, c) in arms.items():
    n = f"Arm.{s}"
    shaft(a, b, 0.141, group(n))
    shaft(b, c, 0.164, group(n + ".Wrist"))
    bead(c, 0.154, group(n + ".Wrist"), dark, 17)
# Broken church bell. The chipped skirt is an open double wall with
# a defined broken edge. The striker swings separately inside it.
bw = group("Bell")


def radial(a):
    return X * sin(a) + Z * cos(a)


def rim(a):
    d = abs((a - 2.286 + 0.038 * sin(a * 71) + pi) % tau - pi)
    return (
        0.807
        - 0.239 * ease((0.82 - d) * 3)
        - 0.034 * ease((0.153 - abs(a - 5.14)) * 10)
        - 0.009 * (1 + cos(a * 79))
    )


def radius(t):
    return 0.143 + 0.123 * ease(t * 3) + 0.061 * t * t + 0.061 * ease((t - 0.63) * 3.13)


def casting(t, a, cut=0):
    y = min(t * 0.807, rim(a)) if t < 0.999 else rim(a)
    return bell + F * y + radial(a) * (radius(y / 0.807) - cut)


def outer(t, v):
    a = tau * v
    u = t * rim(a) / 0.807
    return casting(u, a), bw, uv(176 + 107 * sin(a), 511 + 133 * u - 15 * cos(a))


grid(19, 176, outer, cast, True)
grid(
    12,
    176,
    lambda t, v: (casting(t * rim(v * tau) / 0.807, v * tau, 0.029), bw, (0, 0)),
    old,
)
grid(2, 176, lambda t, v: (casting(1, v * tau, 0.029 * t), bw, (0, 0)), bronze, True)
for j in (0, 0.027):
    tube(lambda t: casting(1, t * tau, j), 0.005, bw, brass, 176, 5)
for t in (0.07, 0.18, 0.236, 0.291, 0.626, 0.651):
    ring(
        bell + F * t * 0.807,
        X * radius(t),
        Z * radius(t),
        0.013 if t == 0.236 else 0.008,
        bw,
        bronze if t not in (0.291, 0.651) else brass,
        61,
        7,
    )
for i in range(36):
    bead(casting(0.266, tau * i / 36), 0.009, bw, brass, 7)
for i in range(9):
    a = tau * i / 9
    v = radial(a)
    z = radial(a + pi / 2)
    q = casting(0.469, a)
    # A mask of a screaming parishioner inside each tiny arched panel.
    oval(q, z * 0.069, v * 0.033, F * 0.101, bronze, bw)
    mouth = q + v * 0.033 + F * 0.052
    oval(mouth, z * 0.032, v * 0.009, F * 0.038, black, bw)
    ring(mouth + v * 0.003, z * 0.032, F * 0.038, 0.006, bw, brass, 15)
    oval(q + v * 0.042 - F * 0.009, z * 0.012, v * 0.021, F * 0.027, brass, bw)
    for s in sides:
        e = q + z * 0.029 * s - F * 0.026 + v * 0.031
        oval(e, z * 0.019, v * 0.006, F * 0.011, tar, bw)
        arc(
            [e - z * 0.022 * s, e + z * 0.012 * s - F * 0.018, e + z * 0.032 * s],
            0.007,
            bw,
            brass,
            7,
            5,
        )
        arc(
            [
                casting(0.631, a + 0.316 * s),
                casting(0.447, a + 0.32 * s),
                casting(0.357, a + 0.211 * s),
                casting(0.301, a),
            ],
            0.008,
            bw,
            brass,
        )
        arc(
            [e + z * 0.017 * s, e + z * 0.037 * s + F * 0.033, mouth + z * 0.041 * s],
            0.006,
            bw,
            old,
            6,
            5,
        )
for a in (5.141, 1.673, 3.01):
    pts = [
        casting(rim(a) / 0.807 - j * 0.019, a + 0.022 * sin(j * 3) + 0.016 * j, -0.002)
        for j in range(15)
    ]
    arc(pts, lambda t: 0.008 * (1 - t) + 0.001, bw, black, 24, 5)
cw = group("Clapper")
tube(lambda t: bell + F * (0.153 + t * 0.597), 0.024, cw, brass, 14, 9)
bead(bell + F * 0.671, 0.089, cw, brass, 17)
for j in range(3):
    band(bell + F * (0.555 + j * 0.016), F, 0.029, cw, brass)
ring(bell + F * 0.758, X * 0.018, F * 0.029, 0.006, cw, bronze)
# Gilt brocade, woven piping and individually swinging tassels.
vw = group("Velvet")


def cuff(t, a):
    return soft + F * t * 0.339 + radial(a) * (0.164 + 0.097 * t)


grid(
    9,
    51,
    lambda t, v: (cuff(t, tau * v), vw, uv(594 + 42 * sin(v * tau), 536 + t * 39)),
    cast,
    True,
)
for t in (0.02, 0.083, 0.926, 0.997):
    tube(lambda v: cuff(t, v * tau), 0.009, vw, cord, 37, 6)
for i in range(16):
    for s in sides:
        tube(
            lambda t: cuff(0.124 + 0.759 * t, tau * (i + s * 0.397 * sin(t * pi)) / 16),
            0.006,
            vw,
            brass,
            12,
            5,
        )
    bead(cuff(0.5, tau * i / 16), 0.014, vw, cord)
for i, q in enumerate(fringe):
    weight = group(f"Fringe.{i}")
    p = q + X * 0.092 - Z * 0.112
    arc([q, q + X * 0.062, p], 0.009, weight, cord)
    bead(p, 0.027, weight, brass)
    for j in range(9):
        d = F * cos(tau * j / 9) + X * sin(tau * j / 9)
        tube(
            lambda t: p + d * (0.011 + 0.029 * t) - Z * 0.132 * t,
            0.01,
            weight,
            cord if j % 2 else tassel,
            6,
            4,
        )
oval(soft + F * 0.364, X * 0.213, Y * 0.19, Z * 0.196, pile, vw, 22, 11, uv(542, 631))
for s in sides:
    pts = [
        soft + F * 0.321,
        soft + P(-0.061, 0.535, s * 0.159),
        soft + P(-0.198, 0.764, s * 0.201),
        soft + P(-0.398, 0.846, s * 0.131),
    ]
    weight = vw if s == 1 else group("Pincer")

    def width(t):
        return 0.141 * (1 - t**1.85) + 0.001

    tube(lambda t: path(pts, t), width, weight, pile, 23, 17, patch(505, 645, 49, 35))
    for i in range(7):
        t = 0.452 + i * 0.073
        spike(
            path(pts, t) - Z * s * width(t) * 0.736,
            -Z * s * 0.051 + F * 0.019,
            0.026,
            weight,
            bronze,
        )
    for i in range(244):
        t = rf(0.016, 0.974)
        n = radial(rf(0, tau))
        p = path(pts, t) + width(t) * 0.897 * n
        spike(
            p,
            F * 0.032 - X * 0.016 + n * rf(0.016, 0.032),
            0.006,
            weight,
            fur if i % 3 else dark,
        )
h.finish("The parish answers")
counts = (90, 32, 86, 21, 88, 69)


def pose(name, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(i / 86 for i in f))

    air = sin(p) * (name == "Idle")
    survey = beat("Idle", 0.207, 0.362, 0.475, 0.771)
    walk = name == "Move"
    sway = sin(p) * walk
    bob = cos(2 * p) * walk
    tap = at(6, 13, 14, 20)
    wait = at(0, 6, 7, 12)
    rise = at(14, 26, 27, 34)
    first = at(25, 34, 35, 43)
    rebound = at(35, 42, 44, 52)
    second = at(43, 52, 53, 68)
    charge = at(14, 34, 68, 85)
    cross = at(35, 51, 55, 74)
    roll = at(34, 37, 37, 44) + at(52, 55, 55, 62)
    hit = beat("Hit", 0, 0.195, 0.211, 0.634)
    hurt = beat("Hit", 0.157, 0.556, 0.612, 1)
    boast = beat("Victory", 0.044, 0.334, 0.58, 0.821)
    pinch = beat("Victory", 0.316, 0.391, 0.444, 0.51) + beat(
        "Victory", 0.536, 0.61, 0.649, 0.711
    )
    fall = beat("Yield", 0.061, 0.411)
    hush = beat("Yield", 0.34, 0.683)
    die = beat("Yield", 0.645, 0.962)
    shift = P(
        0.022 * air
        + 0.043 * sway
        - 0.059 * rise
        - 0.052 * first
        + 0.286 * cross
        + 0.06 * hit
        - 0.064 * hurt
        - 0.073 * boast
        + 0.062 * hush,
        0.649 * charge - 0.134 * hit - 0.041 * hurt + 0.043 * boast - 0.017 * fall,
        0.023 * air
        + 0.026 * bob
        - 0.047 * walk
        - 0.051 * tap
        + 0.049 * rise
        - 0.084 * (first + second)
        + 0.048 * rebound
        - 0.081 * hit
        - 0.124 * hurt
        + 0.059 * boast
        - 0.087 * pinch
        - 0.166 * fall
        - 0.101 * hush,
    )
    bq = (
        Q(
            Z,
            0.042 * air
            + 0.039 * sway
            + 0.092 * rise
            + 0.204 * cross
            - 0.144 * hit
            + 0.07 * hurt
            + 0.149 * boast
            - 0.108 * hush,
        )
        @ Q(
            Y,
            0.048 * sway
            + 0.048 * tap
            + 0.12 * rise
            - 0.111 * first
            - 0.12 * hit
            + 0.063 * boast
            - 0.088 * fall,
        )
        @ Q(
            X,
            0.041 * bob
            + 0.037 * tap
            + 0.085 * (first + second)
            - 0.161 * hit
            + 0.087 * hurt
            - 0.122 * boast
            + 0.087 * hush,
        )
    )
    key("Root", bq, shift)
    key(
        "Head",
        Q(Z, 0.194 * survey - 0.144 * tap + 0.087 * sway + 0.107 * hit - 0.15 * boast)
        @ Q(
            X,
            0.053 * air
            - 0.068 * bob
            - 0.116 * rise
            + 0.186 * (first + second)
            + 0.156 * hurt
            + 0.214 * die,
        ),
    )
    for s in sides:
        n = f".{s}"
        key(
            "Jaw" + n,
            Q(
                Z,
                s
                * (
                    0.082 * air
                    + 0.173 * survey
                    + 0.11 * bob
                    + 0.22 * rise
                    + 0.139 * first
                    + 0.161 * second
                    + 0.249 * hit
                    + 0.346 * boast
                    - 0.281 * pinch
                    + 0.193 * hush
                ),
            ),
        )
        key(
            "Eye" + n,
            Q(
                Y,
                s
                * (
                    0.104 * air
                    + 0.103 * sway
                    - 0.286 * rise
                    + 0.214 * roll
                    + 0.471 * hurt
                    - 0.184 * boast
                    + 0.639 * die
                ),
            )
            @ Q(
                X,
                0.185 * tap
                - 0.183 * rise
                + 0.089 * bob
                + 0.219 * hit
                + 0.081 * pinch
                + 0.621 * hush,
            ),
        )

    def link(n, a, b, c, target, normal):
        top, bottom, slide = solve(
            a, b, c, body + shift + bq @ (a - body), target, normal
        )
        key(n, bq.inverted() @ top, bq.inverted() @ slide)
        return top, bottom

    for n, (a, b, c, s, i) in legs.items():
        j = (i + (s > 0)) % 2
        u = (t + j * 0.5) % 1
        lift = max(0, sin(pi * u / 0.456)) if walk and u < 0.456 else 0
        travel = (
            (2 * ease(u / 0.456) - 1) if u < 0.456 else (1 - 2 * (u - 0.456) / 0.544)
        )
        fwd = 0
        for r in range(2):
            f = 13 + r * 10 + 5 * j
            g = 68 + r * 9 + 4 * j
            fwd += 0.5 * at(f, f + 5, g, g + 4)
            lift += at(f, f + 2, f + 3, f + 5) + at(g, g + 2, g + 2, g + 4)
        lift += at(34 + j * 8, 38 + j * 8, 38 + j * 8, 42 + j * 8) + at(
            53 + j * 7, 56 + j * 7, 57 + j * 7, 60 + j * 7
        )
        target = c + P(
            s * (0.124 * hush + 0.098 * fall)
            + 0.246 * at(34 + j * 8, 42 + j * 8, 53 + j * 7, 60 + j * 7),
            0.12 * travel * walk + 0.637 * fwd + 0.043 * fall * (1.5 - i),
            0.114 * (lift if name in ("Move", "Attack") else 0)
            + 0.136 * boast * (i == 0),
        )
        top, bottom = link(n, a, b, c, target, Z + X * s * 0.43 + F * (1.5 - i) * 0.257)
        key(n + ".Toe", top.inverted() @ bottom)
    for s, (a, b, c) in arms.items():
        n = f"Arm.{s}"
        target = c + shift
        if s < 0:
            target += P(
                -0.087 * survey
                - 0.146 * rise
                + 0.225 * rebound
                + 0.082 * boast
                + 0.164 * hit,
                0.094 * survey
                + 0.081 * rise
                + 0.219 * rebound
                + 0.149 * boast
                - 0.123 * hurt,
                0.056 * air
                + 0.053 * sway
                + 0.69 * rise
                + 0.534 * rebound
                + 0.313 * boast
                - 0.053 * hurt
                + 0.077 * die,
            )
            target = target.lerp(P(-0.25, 2.19, 0.812), first).lerp(
                P(0.37, 2.10, 0.812), second
            )
            theta = (
                0.171
                + 0.059 * air
                + 0.062 * bob
                - 0.293 * rise
                - 0.143 * rebound
                - 0.207 * boast
                + 0.127 * hit
                - 0.243 * hush
            )
            theta += (pi / 2 - theta) * (first + second)
            # Arc the lip over the ground while rotating it onto its striking face.
            target.z = max(
                target.z,
                0.812 * max(sin(theta), 0)
                + 0.395 * cos(theta)
                + 0.197 * sin((first + second) * pi),
            )
            rot = Q(
                Z,
                0.088 * air
                + 0.114 * sway
                - 0.184 * rise
                + 0.249 * rebound
                + 0.144 * hurt
                - 0.367 * boast
                - 0.605 * hush,
            ) @ Q(X, theta)
        else:
            target += P(
                0.074 * survey + 0.243 * charge + 0.141 * boast + 0.066 * die,
                0.111 * survey - 0.271 * charge - 0.116 * hurt - 0.174 * die,
                0.04 * air
                - 0.054 * sway
                + 0.133 * wait
                + 0.186 * boast
                + 0.039 * hurt
                + 0.077 * die,
            )
            target = target.lerp(P(0.896, 0.539, 0.5928), tap)
            rot = Q(
                Z,
                -0.091
                + 0.141 * air
                + 0.113 * sway
                + 0.719 * charge
                + 0.374 * boast
                + 0.455 * hush,
            ) @ Q(
                X,
                0.194
                - 0.091 * wait
                + 0.321 * tap
                + 0.041 * bob
                - 0.206 * charge
                - 0.277 * boast
                - 0.226 * hush,
            )
        top, bottom = link(n, a, b, c, target, X * s + Z * 0.107 + Y * 0.267)
        key(n + ".Wrist", top.inverted() @ bottom)
        key("Bell" if s < 0 else "Velvet", bottom.inverted() @ rot)
    key(
        "Pincer",
        Q(
            X,
            0.082 * air
            + 0.044 * survey
            + 0.141 * wait
            - 0.157 * tap
            + 0.123 * charge
            + 0.106 * sway
            + 0.211 * hit
            + 0.191 * boast
            - 0.369 * pinch
            - 0.166 * die,
        ),
    )
    key(
        "Clapper",
        Q(
            X,
            0.133 * air
            + 0.218 * sway
            + 0.229 * rise
            - 0.312 * first
            + 0.239 * rebound
            - 0.332 * second
            + 0.501 * roll
            + 0.174 * hit
            - 0.173 * hurt
            + 0.274 * boast
            - 0.436 * pinch
            - 0.241 * die,
        ),
    )
    for i in range(4):
        key(
            f"Fringe.{i}",
            Q(
                X,
                (
                    0.095 * air
                    + 0.33 * sway
                    + 0.387 * tap
                    - 0.346 * rise
                    + 0.371 * roll
                    + 0.192 * hit
                    + 0.291 * pinch
                    - 0.196 * hush
                )
                * (1 - 0.09 * i),
            )
            @ Q(Y, -0.141 - 0.177 * tap - 0.221 * boast - 0.242 * hush),
        )


bake(rig, counts, pose)
