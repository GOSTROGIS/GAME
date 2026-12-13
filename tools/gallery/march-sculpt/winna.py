"""Winna Chett · Wedding lace.
blender -b -t 1 -P winna.py -- /tmp/winna_chett/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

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
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1711)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/pelt_court/winna_chett.png"
h.front = scale = paint("Keeper of bridal linen", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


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
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 510, 1 - v / 765


arm = bpy.data.armatures.new("The quiet bride")
rig = h.rig = bpy.data.objects.new("Winna Chett", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


def ellipse(p, x, y, z, w, m, u, v, n=16, k=10):
    oval(p, X * x, Y * y, Z * z, m, w, n, k, uv(u, v))


def patch(u, v, x=15, y=28):
    return lambda t, r: uv(u + x * cos(tau * r) * 0.5, v - y * (t - 0.5))


def rim(fn, r, w, m, n=19, k=5):
    tube(fn, r, w, m, n, k)


axis = P(0, 0, 0.911)
chest = P(0, 0, 1.078)
neck = P(0, 0.013, 1.507)
head = P(0, 0.044, 1.797)
bundle = P(0, 0.31, 1.358)
seam = bundle + P(0.089, 0.169, 0.028)
legs = {}
arms = {}
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, neck, "Pelvis")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + Z * 0.134, "Neck")
joint("Bill", head + P(0, 0.079, -0.026), head + P(0, 0.216, -0.049), "Head")
joint("Linen", bundle, bundle + F * 0.118, "Chest")
joint("Lace", seam, seam - Z * 0.22, "Linen")
joint("Hem", seam - Z * 0.22, seam - Z * 0.48, "Lace")
joint("Notions", P(0.019, 0.168, 1.034), P(0.019, 0.173, 0.861), "Pelvis")
joint("Train", P(0, -0.17, 1.428), P(0, -0.223, 1.175), "Chest")
for s in sides:
    a = P(s * 0.194, 0, 1.436)
    b = P(s * 0.272, 0.11, 1.148)
    c = P(s * 0.152, 0.368, 1.211)
    arms[s] = a, b, c
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, c - X * s * 0.141, f"Forearm.{s}")
    joint(f"Grip.{s}", c - X * s * 0.058, c - X * s * 0.058 + F * 0.074, f"Hand.{s}")
    a = P(0.101 * s, 0, 0.879)
    b = P(0.136 * s, 0.09, 0.497)
    c = P(0.156 * s, -0.017 - 0.051 * s, 0.081)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Foot.{s}", c, c + F * 0.119, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.078 * s, 0.063, 0.047),
        head + P(0.078 * s, 0.063, 0.013),
        "Head",
    )
    joint(
        f"Veil.{s}",
        head + P(s * 0.104, -0.01, 0.05),
        head + P(s * 0.128, -0.025, -0.236),
        "Head",
    )
    joint(f"Bell.{s}", b, b - Z * 0.133, f"Forearm.{s}")
for i in range(12):
    a = tau * i / 12
    p = P(0.163 * sin(a), 0.155 * cos(a), 1.037)
    joint(f"Skirt.{i}", p, p - Z * 0.718, "Pelvis")
for i in range(29):
    joint(f"Thread.{i}", axis, axis + F * 0.186, "Pelvis")
h.sculpt()
C = group("Chest")
W = group("Head")
B = group("Pelvis")
L = group("Linen")
bill = layer("Orange bill", 0.361, 0.038)
grey = layer("Greylag", 0.537, 0.019)
linen = layer("Flax", 0.819, 0.021)
inkblue = layer("Faded indigo", 0.744, 0.023)
gold = ink("Gilt filaments", (0.522, 0.281, 0.093), 0.371, 0.513)
bone = ink("Whalebone", (0.54, 0.354, 0.169), 0.403, 0.151)
edge = ink("Worn lace", (0.378, 0.224, 0.108), 0.763, 0.08)
cream = ink("Ivory", (0.611, 0.437, 0.264), 0.639, 0.061)
umber = ink("Shaft", (0.156, 0.086, 0.039), 0.661)
iris = ink("Sienna", (0.411, 0.146, 0.029), 0.25, 0.27, 0.198)
rust = ink("Verge", (0.265, 0.082, 0.017), 0.461)
pearl = ink("Pearl", (0.787, 0.594, 0.369), 0.209, 0.175)
light = ink("Stolen vows", (0.984, 0.676, 0.367), 0.37, 0.201, 1.19)
rose = ink("Wedding rose", (0.692, 0.223, 0.089), 0.36, 0.191, 0.841)


# A bowed feather surface with paired barbs wrapping the central rib
def feather(p, d, wid, out, w, src=(245, 292), n=7, k=6, rib=False):
    across = out.cross(d).normalized()

    def plumage(t, v):
        u = 2 * v - 1
        return (
            p
            + d * (t - 0.11 * abs(u) * sin(pi * t))
            + across * (wid * u * path([0.26, 0.774, 1, 0.917, 0.713, 0.009], t))
            + out * wid * ((1 - abs(u)) * 0.418 + 0.21 * sin(4 * t))
        )

    grid(
        n,
        k,
        lambda t, v: (
            plumage(t, v),
            w,
            uv(src[0] + 13 * (v - 0.5), src[1] + 14 * (t - 0.5)),
        ),
        grey,
        True,
    )
    if rib:
        rim(lambda t: plumage(t * 0.923, 0.5), 0.0012, w, umber, n, 4)
        for j in sides:
            for i in range(4):
                rim(
                    lambda t: plumage(
                        0.192 + 0.126 * i + 0.16 * t, 0.5 + 0.414 * t * j
                    ),
                    0.0007,
                    w,
                    umber,
                    4,
                    3,
                )


def loft(p, rows, w, m, box, n=16, k=24, rough=0, exp=1):
    # height, offset along the sagittal plane and two cross-section radii
    x, y, l, d = box

    def at(t, v):
        z, o, rx, ry = profile(rows, t)
        a = tau * v
        u = sin(a)
        g = cos(a)
        frill = 1 + rough * (sin(8 * a + t * 3) + 0.43 * sin(13 * a - 5 * t))
        return (
            p
            + P(
                rx * frill * u * abs(u + 0.000001) ** (exp - 1),
                o + ry * frill * g * abs(g + 0.000001) ** (exp - 1),
                z,
            ),
            w(t) if callable(w) else w,
            uv(x + u * l * 0.5, y + d * (0.5 - t)),
        )

    grid(n, k, at, m)


def nw(t):
    return (
        h.mix("Chest", "Neck", ease((t - 0.19) * 2.1))
        if t < 0.692
        else h.mix("Neck", "Head", ease((t - 0.692) * 3.24))
    )


loft(
    V(),
    [
        (1.324, 0, 0.135, 0.145),
        (1.447, 0.017, 0.143, 0.131),
        (1.496, 0.016, 0.104, 0.093),
        (1.564, 0.007, 0.081, 0.069),
        (1.657, -0.003, 0.066, 0.063),
        (1.706, 0.008, 0.069, 0.071),
        (1.768, 0.023, 0.076, 0.073),
        (1.824, 0.03, 0.071, 0.06),
    ],
    nw,
    grey,
    (230, 131, 58, 82),
    33,
    28,
    0.011,
)
loft(
    head,
    [
        (-0.096, 0, 0.013, 0.015),
        (-0.081, 0.018, 0.056, 0.066),
        (-0.046, 0.024, 0.084, 0.087),
        (0.001, 0.022, 0.094, 0.099),
        (0.054, 0.012, 0.092, 0.107),
        (0.092, -0.006, 0.079, 0.087),
        (0.121, -0.012, 0.052, 0.053),
        (0.124, -0.018, 0.006, 0.006),
    ],
    W,
    grey,
    (241, 68, 54, 39),
    29,
    34,
    0.009,
)
for i in range(114):
    a = rf(-2, 2)
    z = rf(1.481, 1.699)
    out = P(sin(a), cos(a), 0)
    r = path([0.112, 0.092, 0.074, 0.065, 0.066], (z - 1.481) / 0.218)
    feather(
        Z * z + F * 0.011 + out * (r - 0.006),
        -Z * rf(0.026, 0.043) + out * 0.006,
        rf(0.008, 0.013),
        out,
        nw((z - 1.368) / 0.53),
        (233, 126),
        5,
        4,
    )
for s in sides:
    out = P(0.709 * s, 0.704, 0)
    across = P(-0.704 * s, 0.709, 0)
    p = head + P(0.078 * s, 0.069, 0.031)
    for i in range(23):
        f = rf(-1, 1)
        feather(
            p + across * (f * 0.042) + P(0, 0, rf(-0.059, -0.028)) - 0.009 * out,
            -across * 0.047 - Z * 0.019,
            rf(0.007, 0.014),
            out,
            W,
            (239, 78),
        )
    oval(p - out * 0.004, across * 0.033, Z * 0.029, out * 0.011, tar, W)
    oval(p, across * 0.026, Z * 0.022, out * 0.016, black, W, 21, 14)
    oval(p + out * 0.011, across * 0.016, Z * 0.015, out * 0.007, iris, W, 23, 14)
    oval(p + out * 0.018, across * 0.009, Z * 0.01, out * 0.002, black, W)
    bead(p + out * 0.019 + Z * 0.005 + across * 0.005, 0.0031, W, sun)
    bead(p + out * 0.017 - Z * 0.006 - across * 0.005, 0.0014, W, sun)
    for j in sides:

        def lid(t, j=j):
            u = 2 * t - 1
            return (
                p
                + across * u * 0.028
                + Z * (0.018 * j * (1 - u * u) + 0.004 * u)
                + out * (0.011 - 0.009 * u * u)
            )

        rim(lid, 0.003, W if j < 0 else group(f"Lid.{s}"), umber)
        tube(
            lambda t: lid(t) + Z * j * 0.008,
            lambda t: 0.002 + 0.006 * sin(t * pi),
            W,
            grey,
            16,
            8,
            patch(244, 61),
        )
        rim(lambda t: lid(t) + Z * j * 0.004, 0.0018, W, edge)
    tube(
        lambda t: lid(t) + Z * 0.017 - out * 0.004,
        lambda t: 0.006 + 0.009 * sin(t * pi),
        W,
        grey,
        15,
        9,
        patch(244, 61),
    )
    for j in range(7):
        a = lid(0.088 * j + 0.05)
        arc([a, a - across * 0.004 + out * 0.005 + Z * 0.006], 0.00075, W, tar, 3, 4)

    def blink(t, v):
        u = 2 * v - 1
        return (
            lid(v) + Z * (0.014 - 0.016 * t) * (1 - u * u) + out * 0.012 * sin(pi * t),
            group(f"Lid.{s}"),
            uv(241 + 9 * u, 52 + 5 * t),
        )

    grid(8, 17, blink, grey, s > 0)


def mandible(t, v, j):
    # A single compression dent on her right interrupts the keratin edge
    d, z, r, k = profile(
        [
            (0.073, -0.025, 0.043, 0.068),
            (0.099, -0.025, 0.046, 0.06),
            (0.119, -0.027, 0.043, 0.049),
            (0.147, -0.032, 0.036, 0.036),
            (0.171, -0.036, 0.032, 0.027),
            (0.194, -0.039, 0.031, 0.02),
            (0.208, -0.042, 0.033, 0.018),
            (0.221, -0.044, 0.026, 0.016),
            (0.232, -0.046, 0.002, 0.002),
        ],
        t,
    )
    a = v * pi
    dent = max(0, 1 - ((t - 0.684) / 0.124) ** 2) ** 2 * max(0, cos(a)) ** 3
    return head + P(
        -r * cos(a) * (1 - 0.331 * dent),
        d,
        z + 0.004 * dent + j * (k * (0.358 if j < 0 else 1) * sin(a) ** 0.786 + 0.002),
    )


jaw = group("Bill")
for j in sides:
    w = W if j > 0 else jaw
    grid(
        34,
        24,
        lambda t, v: (
            mandible(t, v, j),
            w,
            uv(263 + 32 * t, 75 - 10 * sin(v * pi) * j + 6 * t),
        ),
        bill,
        j > 0,
    )
    grid(
        29,
        5,
        lambda t, v: (mandible(t, 0, j).lerp(mandible(t, 1, j), v), w, (0, 0)),
        black,
        j < 0,
    )
    for r in (0, 1):
        rim(lambda t: mandible(t, r, j), 0.002, w, rust, 26)
        rim(lambda t: mandible(t, 0.04 + 0.92 * r, j), 0.001, w, edge, 27)
for s in sides:
    p = mandible(0.316, 0.5 + 0.257 * s, 1)
    out = P(0.778 * s, 0.324, 0.539).normalized()
    length = P(0, 0.017, -0.009)
    height = out.cross(length).normalized() * 0.006
    oval(p, length, height, out * 0.004, black, W)
    ring(p, length, height, 0.002, W, rust)
    for j in range(15):
        t = 0.223 + j * 0.036
        arc(
            [
                mandible(t, 0.5 + s * 0.46, 1),
                mandible(t, 0.5 + s * 0.494, 1) - Z * 0.004,
            ],
            0.0012,
            W,
            edge,
            3,
            4,
        )
for j in range(3):
    arc(
        [mandible(0.631 + 0.021 * j, v, 1) for v in (0.01, 0.042, 0.094, 0.128)],
        0.0011,
        W,
        rust,
        7,
        4,
    )
ellipse(head + P(0, 0.217, -0.036), 0.021, 0.013, 0.008, W, grey, 294, 81)


# Pinned double-layer hood and trailing veil
def hood(t, v):
    a = (v - 0.5) * 3.84
    q = 0.134 + 0.009 * sin(8 * a + 4 * t) + 0.01 * t
    return head + P(
        q * sin(a),
        0.117 - t * 0.243 - 0.098 * (1 - cos(a)) * (1 - t) + 0.006 * sin(3 * t + 4 * a),
        0.014 + q * cos(a) + 0.014 * sin(t * pi) - 0.079 * t * t - 0.026 * (1 - t) ** 4,
    )


grid(28, 46, lambda t, v: (hood(t, v), W, uv(196 + 52 * v, 39 + 56 * t)), linen)
for j in range(2):
    rim(lambda t: hood(0.043 * j, t), 0.003, W, cream if j == 0 else edge, 55, 5)
for i in range(32):
    rim(
        lambda t: hood(0.021 + 0.024 * sin(t * pi), (i + t) / 32), 0.0011, W, edge, 5, 4
    )


def back(t, v):
    a = (v - 0.5) * pi
    return P(
        0.23 * sin(a) * (0.74 + 0.26 * t),
        -0.096 - 0.181 * t + 0.067 * sin(a) ** 2 + 0.022 * sin(a * 9 + 6 * t),
        1.884 - 0.699 * t - 0.071 * abs(sin(a)) + 0.041 * sin(7 * a) * t,
    )


def trainw(t):
    return (
        h.mix("Head", "Chest", ease(t * 2.6))
        if t < 0.44
        else h.mix("Chest", "Train", ease((t - 0.44) * 3))
    )


grid(
    37,
    61,
    lambda t, v: (back(t, v), trainw(t), uv(177 + 26 * v, 83 + 73 * t)),
    linen,
    False,
)
rim(lambda t: back(1, t), 0.004, group("Train"), cream, 68)
for s in sides:

    def scarf(t, v):
        a = v * pi
        radius = (
            0.126 + 0.012 * sin(9 * a + 9 * t) + 0.012 * cos(13 * t + a * 4) + 0.052 * t
        )
        return head + P(
            s * radius,
            0.043 - 0.194 * v - 0.028 * t + 0.015 * cos(a * 4 + t * 7),
            0.071 - 0.331 * t - 0.111 * t * v + 0.032 * sin(4 * a) * t,
        )

    veil = f"Veil.{s}"

    def scarfw(t):
        return h.mix("Head", veil, ease(t * 2.71))

    grid(
        34,
        27,
        lambda t, v: (scarf(t, v), scarfw(t), uv(184 + 19 * v, 55 + t * 96)),
        linen,
        s > 0,
    )
    rim(lambda t: scarf(t, 0), 0.004, scarfw, cream, 38)
    rim(lambda t: scarf(t, 0.042), 0.002, scarfw, edge, 38)
    rim(lambda t: scarf(1, t), 0.003, group(veil), cream, 38)
    for i in range(22):
        a = scarf((i + 0.5) / 22, 0)
        ring(a, X * 0.005, Z * 0.009, 0.0013, scarfw((i + 0.5) / 22), cream, 8, 4)
    tip = head + P(0.091 * s, 0.061, -0.018)
    top = head + P(0.183 * s, 0.024, 0.152 - 0.013 * s)
    arc([tip, top], lambda t: 0.001 + 0.004 * t, W, bone, 14, 8)
    ring(top, X * 0.009, Z * 0.014, 0.003, W, bone, 18)
    bead(top + Z * 0.013, 0.005, W, pearl)
    for j in range(3):
        ring(
            top.lerp(tip, 0.073 + 0.018 * j), X * 0.005, Y * 0.005, 0.0017, W, brass, 12
        )


# Boned bodice and ruffled neckline
def torso(t):
    return h.mix("Pelvis", "Chest", ease(t * 3))


loft(
    V(),
    [
        (0.911, 0, 0.157, 0.161),
        (1.014, 0, 0.16, 0.15),
        (1.147, 0, 0.174, 0.161),
        (1.268, 0, 0.182, 0.179),
        (1.364, 0.013, 0.203, 0.172),
        (1.422, 0.004, 0.222, 0.144),
        (1.457, 0, 0.166, 0.14),
        (1.474, 0, 0.113, 0.103),
    ],
    torso,
    inkblue,
    (256, 198, 74, 21),
    31,
    46,
    0.018,
)
for j in range(5):

    def collar(t):
        a = tau * t
        return P(
            (0.125 + 0.012 * j) * sin(a),
            (0.131 + 0.002 * j) * cos(a),
            1.473 - 0.012 * j + 0.008 * sin(6 * a) + 0.002 * sin(52 * a),
        )

    rim(collar, 0.004, C, brass if j % 2 else edge, 93)
    if j == 1:
        for i in range(48):
            p = collar(i / 48)
            ring(
                p,
                P(cos(tau * i / 48), -sin(tau * i / 48), 0) * 0.009,
                Z * 0.015,
                0.002,
                C,
                cream,
                10,
                4,
            )
            bead(p + Z * 0.013, 0.003, C, pearl, 6)
for s in sides:
    line = [
        P(s * 0.139, 0.127, 1.342),
        P(s * 0.146, 0.106, 1.417),
        P(s * 0.161, 0.048, 1.481),
        P(s * 0.175, -0.036, 1.48),
        P(s * 0.161, -0.106, 1.416),
        P(s * 0.142, -0.129, 1.358),
    ]
    for j in (-1, 0, 1):
        rim(
            lambda t: path(line, t) + X * j * 0.012,
            0.003 if j else 0.013,
            C,
            brass if j else bronze,
        )
    for i in range(13):
        ring(path(line, i / 13), X * 0.012, Z * 0.012, 0.0016, C, edge, 9, 4)


def skirt(t, v):
    a = tau * v
    r = path([0.166, 0.21, 0.267, 0.298, 0.344, 0.382, 0.413], t)
    drape = (0.017 + 0.023 * t) * (
        0.591 * sin(17 * a + 0.43 * t)
        + 0.417 * cos(11 * a - 3 * t)
        + 0.23 * sin(24 * a + 2 * t)
    )
    return P(
        (r + drape) * sin(a),
        (0.852 * r + drape) * cos(a) - 0.071 * t,
        1.071
        - (0.928 - 0.046 * cos(a)) * t
        + 0.017 * t * cos(9 * a + 2)
        + 0.019 * t * sin(3 * a),
    )


def cloth(t, v):
    j = 12 * v
    a = int(j)
    name = f"Skirt.{a%12}"
    return (
        h.mix("Pelvis", name, ease(t * 7))
        if t < 0.15
        else h.mix(name, f"Skirt.{(a+1)%12}", j - a)
    )


grid(
    36,
    124,
    lambda t, v: (
        skirt(t, v),
        cloth(t, v),
        uv(178 + 117 * abs(sin(pi * v * 2)), 423 + t * 239 + 11 * cos(tau * v * 4)),
    ),
    inkblue,
    True,
)
for j in (0, 1):
    rim(
        lambda t: skirt(0.919 + 0.076 * j, t),
        0.0045,
        lambda t: cloth(1, t),
        edge,
        193,
        5,
    )
for i in range(48):
    # Chain stitch with four-petal inserts on alternate loops
    v = (i + 0.5) / 48

    def hoop(t):
        a = t * tau
        return skirt(0.962 + 0.055 * cos(a), v + 0.0106 * sin(a))

    rim(hoop, 0.0019, cloth(1, v), edge, 18, 4)
    p = skirt(0.966, v)
    side = (skirt(0.966, v + 0.001) - skirt(0.966, v - 0.001)).normalized()
    if i % 2 == 0:
        for j in range(4):
            a = pi * j * 0.5
            d = side * cos(a) + Z * sin(a)
            ring(
                p + d * 0.014,
                d * 0.014,
                (side * sin(a) - Z * cos(a)) * 0.007,
                0.0016,
                cloth(1, v),
                edge,
                8,
                4,
            )
    bead(p, 0.005, cloth(1, v), brass, 6)
    for j in (0, 1):
        q = skirt(0.996, v - 0.004 + j * 0.008)
        ring(q, side * 0.01, Z * 0.013, 0.002, cloth(1, v), edge, 8, 4)
for i in range(13):
    u = rf(0, 1)
    v = rf(0.133, 0.813)
    for j in range(4):
        p = skirt(v + 0.017 * j, u)
        arc(
            [p, skirt(v + 0.019 * j + 0.018, u + 0.003)],
            0.002,
            cloth(v, u),
            bronze,
            3,
            4,
        )
# Tread and webbing
for s in sides:
    a, b, c = legs[s]
    T = group(f"Thigh.{s}")
    S = group(f"Shin.{s}")
    H = group(f"Foot.{s}")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: path([0.106, 0.121, 0.108, 0.076], t),
        T,
        inkblue,
        14,
        14,
        patch(226, 533, 56, 77),
    )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.058, 0.069, 0.038, 0.024, 0.022], t),
        S,
        bill,
        19,
        16,
        patch(197, 705, 16, 18),
    )
    for j in range(14):
        p = c.lerp(b, 0.019 * j + 0.02)
        ring(
            p,
            X * (0.023 + 0.00027 * j),
            Y * (0.022 + 0.00028 * j),
            0.0022,
            S,
            rust,
            14,
            4,
        )
    ellipse(c - Z * 0.028, 0.033, 0.047, 0.037, H, bill, 202, 713)

    def web(t, u):
        return c + P(
            0.121 * u * t + s * 0.021 * t,
            0.191 * t - 0.041 * abs(u) * t - 0.019,
            -0.048 - 0.026 * t + 0.005 * sin(pi * t) + 0.005 * sin(2 * pi * u),
        )

    for j in (-1, 0, 1):
        line = [
            c - Z * 0.031,
            web(0.326, j) + Z * 0.01,
            web(0.672, j) + Z * 0.006,
            web(0.931, j) + Z * 0.003,
            web(1, j),
        ]
        tube(
            lambda t: path(line, t),
            lambda t: path([0.022, 0.015, 0.012, 0.009, 0.005], t),
            H,
            bill,
            17,
            9,
            patch(228, 731),
        )
        for k in range(7):
            p = path(line, 0.24 + k * 0.071)
            rim(
                lambda t: p
                + P(0.012 * cos(t * pi), -0.006 * j * cos(t * pi), 0.013 * sin(t * pi)),
                0.0012,
                H,
                rust,
                6,
                4,
            )
        arc(
            [web(1, j), web(1, j) + P(0.01 * j, 0.016, -0.005)],
            lambda t: 0.005 * (1 - 0.93 * t),
            H,
            umber,
            5,
            5,
        )
    for j in sides:
        grid(
            9,
            11,
            lambda t, v: (
                web(t * (1 - 0.164 * sin(pi * v)), v * j),
                H,
                uv(196 + j * v * 22, 718 + 21 * t),
            ),
            bill,
            j > 0,
        )
        rim(lambda t: web(1 - 0.164 * sin(pi * t), t * j), 0.002, H, rust, 13)
    idx = [i for i, q in enumerate(h.weights) if q == H]
    height = min(h.verts[i].z for i in idx)
    for i in idx:
        h.verts[i].z -= height
# Inner wing, covert feathers and embroidered bell sleeve
for s in sides:
    a, b, c = arms[s]
    A = group(f"Arm.{s}")
    K = group(f"Bell.{s}")
    D = group(f"Hand.{s}")
    R = group(f"Forearm.{s}")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: path([0.067, 0.092, 0.097, 0.094, 0.089, 0.094, 0.082], t),
        A,
        inkblue,
        17,
        19,
        patch(175, 249, 29, 48),
    )
    ellipse(a, 0.087, 0.082, 0.072, A, inkblue, 177, 214)
    for i in range(12):
        angle = tau * i / 12
        out = P(sin(angle), cos(angle), 0)
        tube(
            lambda t: a.lerp(b, t) + out * (0.073 + 0.017 * sin(4 * t + angle)),
            lambda t: 0.005 + 0.018 * sin(pi * t),
            A,
            inkblue,
            12,
            7,
            patch(183, 231, 11, 29),
        )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.056, 0.078, 0.088, 0.085, 0.076], t),
        R,
        grey,
        16,
        16,
        patch(247, 302, 37, 55),
    )

    def bell(t, v):
        w = tau * v
        r = 0.083 + 0.037 * t + 0.01 * sin(7 * w + 4 * t)
        return b + P(r * cos(w), 0.121 * t - 0.054, 0.012 - 0.035 * t + r * sin(w))

    grid(
        17,
        32,
        lambda t, v: (bell(t, v), K, uv(165 + 14 * cos(v * tau), 247 + 26 * t)),
        inkblue,
    )
    for j in range(3):
        rim(lambda t: bell(1 - j * 0.113, t), 0.004, K, edge, 43, 5)
    for j in range(25):
        p = bell(1, j / 25)
        ring(
            p,
            P(-sin(tau * j / 25), 0, cos(tau * j / 25)) * 0.016,
            F * 0.022,
            0.0019,
            K,
            edge,
            11,
            4,
        )
        bead(p + F * 0.018, 0.003, K, cream, 6)
    palm = c - X * s * 0.066
    ellipse(palm, 0.104, 0.066, 0.056, D, grey, 245, 309)
    for i in range(8):
        z = (i - 3.5) * 0.014
        feather(
            c + P(0.019 * s, 0.064 * (1 - 0.042 * (i - 4) ** 2), z),
            P(-s * (0.131 + 0.015 * cos(i)), 0.026, 0.014),
            0.018,
            F,
            D,
            (239, 294),
            8,
            6,
            i % 2 == 1,
        )
    for i in range(4):
        for j in range(7):
            t = 0.167 + i * 0.182
            angle = pi * (j - 3) / 6
            out = P(s * cos(angle) * 0.714, 0.689 * cos(angle), sin(angle))
            feather(
                b.lerp(c, t) + out * 0.084,
                P(-s * 0.078, 0.092, 0.022 * sin(angle)),
                0.023,
                out,
                R,
                (224 + 6 * j, 282 + i * 6),
                8,
                6,
                (i + j) % 4 == 1,
            )
    for i in range(13):
        out = P(s * sin(i * 0.23), cos(i * 0.23), 0)
        feather(
            a + out * 0.068 + Z * 0.039,
            out * 0.038 - Z * 0.093,
            0.023,
            out,
            A,
            (180, 202),
        )
# Three folded pieces with curled selvedges and raised floral embroidery
for j in range(3):
    p = bundle + P(0.006 * j, 0.009 * cos(j), -0.042 + 0.066 * j)

    def pillow(t, v):
        a = tau * v
        e = 0.31
        x = 0.227 * (1 - 0.046 * j) * sin(a) * abs(sin(a) + 0.00001) ** (e - 1)
        d = 0.154 * cos(a) * abs(cos(a) + 0.00001) ** (e - 1)
        roll = path([0.001, 0.66, 0.951, 1, 0.978, 0.986, 0.913, 0.613, 0.002], t)
        z = path([-0.033, -0.033, -0.031, -0.019, 0.004, 0.021, 0.031, 0.034, 0.035], t)
        return p + P(
            x * roll,
            d * roll,
            z + 0.005 * sin(a * 9) * roll + 0.004 * cos(a * 5 + t * 3) + 0.011 * j * x,
        )

    grid(
        19,
        51,
        lambda t, v: (
            pillow(t, v),
            L,
            uv(
                286 + (pillow(t, v).x - p.x) * 223,
                243 + 17 * j - 17 * t + 5 * sin(v * tau * 3),
            ),
        ),
        linen,
    )
    for i in (0, 1):
        rim(lambda t: pillow(0.433 + i * 0.158, t), 0.0032, L, cream if i else edge, 84)
    for s in sides:
        rim(
            lambda t: p
            + P(s * (0.214 - 0.009 * j), 0.139 * (2 * t - 1), 0.005 * cos(6 * t + j)),
            0.004,
            L,
            edge,
            28,
        )
    for i in range(14):
        x = (i - 6.5) * 0.028
        arc(
            [p + P(x, 0.151, 0), p + P(x + 0.012, 0.153, 0.003)], 0.0016, L, cream, 4, 4
        )


def flower(p, w, size, petals=6):
    for i in range(petals):
        v = tau * i / petals
        a = P(sin(v), 0, cos(v))
        d = P(cos(v), 0, -sin(v))
        ring(
            p + a * 0.55 * size,
            a * 0.54 * size,
            d * 0.209 * size,
            0.0019,
            w,
            cream,
            9,
            4,
        )
    bead(p + F * 0.003, size * 0.141, w, pearl, 9)


def lace(t, v):
    return seam + P(
        (v - 0.5) * (0.106 + 0.014 * cos(t * 49)) + 0.024 * sin(11 * t),
        0.018 + 0.022 * cos(9 * t) + 0.012 * sin(14 * v + 11 * t) + 0.019 * t,
        -0.511 * t + 0.029 * sin(6 * v) * t * t,
    )


def lacew(t):
    return h.mix("Lace", "Hem", ease((t - 0.298) * 3.41))


grid(
    39,
    21,
    lambda t, v: (lace(t, v), lacew(t), uv(329 + 39 * v, 258 + 178 * t)),
    linen,
    True,
)
for i in (0, 1):
    rim(lambda t: lace(t, i), 0.004, lacew, cream, 46)
    for j in range(19):
        t = (j + 0.5) / 19
        ring(lace(t, i), X * 0.012, Z * 0.017, 0.0018, lacew(t), cream, 11, 4)
        bead(lace(t, i) + X * 0.012 * (2 * i - 1), 0.0035, lacew(t), pearl, 6)
for i in range(6):
    t = (i + 0.5) / 6
    flower(lace(t, 0.5) + F * 0.015, lacew(t), 0.036, 7)
# Notion belt with pin cushion, bone thread reel, loops and brass thimble
for i in range(4):
    ring(
        P(0, 0, 1.034 + 0.008 * i),
        X * 0.19,
        Y * 0.165,
        0.005,
        B,
        bronze if i % 2 else brass,
        43,
    )
N = group("Notions")
for i in range(5):
    p = P((i - 2) * 0.061, 0.179 - 0.012 * abs(i - 2), 1.036)
    ring(p, X * 0.019, Z * 0.024, 0.003, N, brass)
    arc([p - Z * 0.024, p + F * 0.012 - Z * (0.047 + 0.013 * i)], 0.003, N, bronze)
p = P(0, 0.192, 0.94)
ellipse(p, 0.043, 0.026, 0.034, N, linen, 248, 402)
ring(p, X * 0.044, Y * 0.027, 0.004, N, brass)
for i in range(9):
    q = p + P(rf(-0.03, 0.03), rf(-0.01, 0.013), rf(0.039, 0.067))
    arc([p, q], 0.0011, N, brass, 3, 4)
    bead(q, 0.0035, N, pearl, 6)
for s in sides:
    p = P(s * 0.074, 0.181, 0.951 - s * 0.027)
    for i in range(11):
        r = 0.019 + 0.003 * cos(i * 0.377)
        ring(
            p - Z * 0.005 * i, X * r, Y * r, 0.003, N, edge if s > 0 else bronze, 14, 4
        )
    for i in (0, 1):
        ring(p - Z * 0.054 * i, X * 0.025, Y * 0.025, 0.005, N, gold)
for i in range(2):
    p = P(-0.12, 0.169, 0.972)
    ring(p + X * (i - 0.5) * 0.026, X * 0.014, Z * 0.017, 0.003, N, brass)
    arc(
        [p + X * (i - 0.5) * 0.023 - Z * 0.012, p + X * (0.5 - i) * 0.012 - Z * 0.109],
        lambda t: 0.004 * (1 - 0.913 * t),
        N,
        bronze,
        9,
        6,
    )
# A stitch made of joined silk sections unwinds into a bridal loop
for i in range(29):
    w = group(f"Thread.{i}")
    arc([axis, axis + F * 0.186], 0.007, w, light, 6, 7)
    for j in sides:
        rim(
            lambda t: axis
            + P(j * 0.019 * sin(t * pi), 0.186 * t, 0.013 * j * sin(t * tau)),
            0.0027,
            w,
            rose if j > 0 else light,
            11,
            5,
        )
    bead(axis, 0.013, w, pearl, 8)
    if i > 8 and i % 2:
        for j in range(6):
            a = tau * j / 6
            d = P(sin(a), 0, cos(a))
            ring(
                axis + d * 0.021,
                d * 0.019,
                P(cos(a), 0, -sin(a)) * 0.009,
                0.003,
                w,
                light,
                8,
                4,
            )
h.finish("Linen keeper")
counts = (110, 40, 88, 24, 93, 79)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def cast(*args):
        return beat("Attack", *(v / 88 for v in args))

    breath = sin(p) * (name == "Idle")
    look = beat("Idle", 0.131, 0.292, 0.384, 0.671)
    blink = beat("Idle", 0.232, 0.266, 0.282, 0.313) + beat(
        "Idle", 0.653, 0.68, 0.699, 0.731
    )
    step = sin(p) * (name == "Move")
    bob = sin(p * 2) * (name == "Move")
    gather = cast(2, 23, 27, 41)
    tug = cast(17, 30, 32, 43)
    throw = cast(28, 42, 46, 69)
    settle = cast(48, 62, 69, 87)
    dodge = beat("Hit", 0, 0.261, 0.324, 0.736)
    flinch = beat("Hit", 0.308, 0.611, 0.714, 1)
    draw = beat("Victory", 0, 0.24, 0.337, 0.581)
    lift = beat("Victory", 0.221, 0.476, 0.658, 0.92)
    sing = beat("Victory", 0.32, 0.501, 0.636, 0.814)
    yield1 = beat("Yield", 0, 0.377)
    yield2 = beat("Yield", 0.287, 0.861)
    swing = (
        0.056 * breath
        + 0.122 * step
        + 0.158 * gather
        - 0.256 * throw
        + 0.231 * settle
        + 0.31 * dodge
        - 0.309 * flinch
        - 0.162 * draw
        + 0.231 * lift
        + 0.191 * yield1
    )
    shift = P(
        0.024 * step + 0.041 * gather - 0.046 * throw + 0.031 * dodge - 0.034 * yield2,
        0.009 * breath
        - 0.043 * gather
        + 0.074 * throw
        - 0.067 * dodge
        - 0.076 * yield2,
        -0.013 * abs(step)
        - 0.021 * gather
        - 0.029 * throw
        - 0.019 * flinch
        - 0.021 * draw
        - 0.038 * yield2,
    )
    turn = Q(
        Z,
        0.11 * step
        + 0.089 * gather
        - 0.129 * throw
        - 0.157 * dodge
        + 0.095 * draw
        - 0.11 * yield1,
    )
    body = Q(
        X,
        0.023 * breath
        + 0.031 * bob
        + 0.114 * gather
        - 0.088 * tug
        + 0.143 * throw
        + 0.044 * settle
        - 0.164 * dodge
        + 0.189 * flinch
        + 0.139 * draw
        - 0.108 * lift
        + 0.14 * yield1
        + 0.152 * yield2,
    ) @ Q(
        Z,
        0.074 * look
        - 0.191 * step
        + 0.184 * gather
        - 0.213 * throw
        - 0.326 * dodge
        + 0.189 * lift
        + 0.184 * yield2,
    )
    curve = Q(
        X,
        0.033 * breath
        + 0.126 * look
        + 0.066 * bob
        + 0.134 * gather
        - 0.111 * tug
        - 0.098 * throw
        + 0.109 * settle
        - 0.209 * dodge
        + 0.129 * flinch
        + 0.137 * draw
        - 0.124 * lift
        + 0.16 * yield1
        - 0.136 * yield2,
    ) @ Q(
        Y,
        0.038 * look
        - 0.059 * step
        + 0.167 * gather
        - 0.134 * throw
        + 0.217 * dodge
        - 0.193 * lift
        + 0.171 * yield1,
    )
    nod = Q(
        Z,
        0.329 * look
        + 0.069 * step
        - 0.292 * gather
        + 0.296 * throw
        + 0.314 * dodge
        - 0.256 * lift
        + 0.504 * yield2,
    ) @ Q(
        X,
        0.054 * breath
        + 0.077 * look
        - 0.078 * bob
        + 0.128 * gather
        - 0.083 * tug
        - 0.117 * throw
        + 0.208 * settle
        - 0.199 * dodge
        + 0.232 * flinch
        + 0.155 * draw
        - 0.181 * sing
        + 0.152 * yield2,
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", body)
    key("Neck", curve)
    key("Head", nod)
    key(
        "Bill",
        Q(
            X,
            0.029 * breath
            + 0.048 * look
            + 0.051 * bob
            + 0.178 * throw
            + 0.201 * dodge
            + 0.254 * sing * (1 + 0.717 * sin(p * 9))
            + 0.049 * yield1,
        ),
    )
    key(
        "Train",
        Q(
            X,
            0.112 * abs(step)
            + 0.121 * throw
            + 0.23 * dodge
            - 0.037 * lift
            + 0.114 * yield2,
        )
        @ Q(Y, -swing * 0.37),
    )
    key(
        "Notions",
        Q(X, -0.63 * abs(swing) - 0.086 * throw - 0.181 * yield2) @ Q(Y, swing),
    )
    carry = P(
        0.011 * step + 0.036 * gather - 0.029 * throw + 0.024 * dodge - 0.017 * lift,
        0.011 * breath
        + 0.013 * bob
        - 0.035 * gather
        + 0.121 * throw
        + 0.017 * settle
        - 0.04 * dodge
        + 0.019 * lift
        + 0.071 * yield2,
        0.019 * breath
        + 0.024 * bob
        - 0.033 * gather
        + 0.044 * tug
        + 0.071 * throw
        - 0.032 * settle
        + 0.067 * dodge
        - 0.048 * draw
        + 0.121 * lift
        - 0.082 * yield2,
    )
    roll = Q(
        X,
        -0.018 * breath
        - 0.031 * bob
        + 0.105 * gather
        - 0.207 * tug
        + 0.116 * throw
        - 0.134 * dodge
        - 0.13 * lift
        - 0.217 * yield2,
    ) @ Q(
        Y,
        0.064 * step
        - 0.141 * gather
        + 0.104 * throw
        + 0.216 * dodge
        - 0.108 * lift
        + 0.113 * yield1,
    )
    key("Linen", roll, carry)
    key(
        "Lace",
        Q(
            X,
            -0.147
            - 0.048 * breath
            - 0.088 * bob
            - 0.154 * gather
            - 0.552 * throw
            - 0.167 * dodge
            - 0.325 * lift
            - 0.361 * yield2,
        )
        @ Q(Y, swing * 0.73),
    )
    key(
        "Hem",
        Q(
            X,
            0.147
            + 0.117 * breath
            + 0.113 * bob
            + 0.181 * tug
            + 0.345 * throw
            - 0.171 * settle
            + 0.227 * dodge
            + 0.136 * lift
            + 0.359 * yield2,
        )
        @ Q(Y, -swing),
    )
    for s in sides:
        key(
            f"Lid.{s}",
            shift=-Z
            * 0.022
            * (blink + 0.82 * dodge + 0.61 * draw + 0.617 * tug + 0.991 * yield2),
        )
        key(
            f"Veil.{s}",
            Q(
                Y,
                -s
                * (
                    0.042 * breath
                    + 0.077 * abs(step)
                    + 0.163 * gather
                    + 0.123 * throw
                    + 0.156 * dodge
                    + 0.133 * yield2
                ),
            )
            @ Q(
                X,
                -0.346 * curve.to_euler().x - 0.321 * nod.to_euler().x - 0.462 * swing,
            ),
        )
        a, b, c = arms[s]
        target = bundle + carry + roll @ (c - bundle)
        u, v, slide = solve(a, b, c, a, target, b - a)
        assert slide.length < 0.00001
        key(f"Arm.{s}", u)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Bell.{s}", Q(X, 0.223 * swing - 0.128 * lift + 0.214 * settle))
        key(f"Hand.{s}", v.inverted() @ roll)
        key(f"Grip.{s}")
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.414)
        stride = (
            0.118
            * (2 * ease(v) - 1 if phase < 0.414 else 1 - (phase - 0.414) * 2 / 0.586)
            * (name == "Move")
        )
        raisefoot = (
            0.086 * sin(pi * v) * (name == "Move")
            + 0.062 * dodge * (s > 0)
            + 0.061 * draw * (s < 0)
        )
        target = c + P(
            0.023 * s * yield2,
            stride - 0.081 * dodge * (s > 0) - 0.084 * yield2 * (s > 0),
            raisefoot,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.161 * s, 1, 0.04)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted() @ Q(X, 0.613 * raisefoot))
    for i in range(12):
        a = i * tau / 12
        billow = (
            0.018 * breath
            + 0.056 * step * sin(a)
            + 0.051 * bob * cos(a)
            + 0.033 * gather
            + 0.051 * throw
            + 0.039 * dodge
            + 0.03 * draw
            + 0.049 * lift
            + 0.039 * yield2
        )
        key(
            f"Skirt.{i}",
            Q(Y, -sin(a) * billow - 0.066 * step)
            @ Q(
                X,
                -cos(a) * billow
                - 0.071 * step
                - 0.037 * throw
                + 0.087 * dodge
                - 0.071 * yield2,
            ),
        )
    origin = (
        axis
        + shift
        + turn
        @ (chest - axis + body @ (bundle - chest + carry + roll @ (seam - bundle)))
    )
    openloop = cast(23, 47, 49, 72)
    radius = 0.471 * openloop
    center = origin.lerp(P(0, 2.47, 1.08), openloop)

    def halo(i):
        a = tau * (i - 9) / 20
        return center + radius * P(sin(a), 0, cos(a))

    def stitch(i):
        if i >= 9:
            return halo(i)
        v = i / 9
        return origin.lerp(halo(9), v) + P(
            0.159 * sin(7 * v - 3 * p), 0, 0.219 * sin(5 * v + 6 * p)
        ) * openloop * sin(v * pi)

    for i in range(29):
        n = f"Thread.{i}"
        point = stitch(i)
        d = stitch(i + 1) - point
        width = cast(23, 31, 58, 72)
        q = turn.inverted() @ F.rotation_difference(d.normalized()) if width else Q()
        key(n, q, turn.inverted() @ (point - axis - shift) if width else V())
        b = rig.pose.bones[n]
        b.scale = (
            max(0.0001, width),
            max(0.0001, d.length / 0.186),
            max(0.0001, width),
        )
        b.keyframe_insert("scale", frame=frame)


bake(rig, counts, pose)
