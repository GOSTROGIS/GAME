"""Vellum Wolf · A warm current.
blender -b -t 1 -P vellumwolf.py -- /tmp/vellum_wolf/model.glb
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
rng = random.Random(1641)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/vellum_wolf.png"
h.front = scale = paint("Reed paper", art)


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


arm = bpy.data.armatures.new("Stolen roll")
rig = h.rig = bpy.data.objects.new("Vellum Wolf", arm)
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


page = layer("Torn leaves", 0.839, 0.051)
edge = layer("Paper fringe", 0.743, 0.067)
facepaper = layer("Vellum mask", 0.713, 0.039)
pleat = layer("Throat pleats", 0.726, 0.068)
warm = ink("Fold shadow", (0.251, 0.139, 0.069), 0.774)
gold = ink("Reed fibre", (0.731, 0.516, 0.301), 0.768)
ivory = ink("Cut edges", (0.849, 0.628, 0.407), 0.705)
red = ink("Court silk", (0.324, 0.009, 0.007), 0.28, 0.138, 0.039)
hem = ink("Woven edge", (0.656, 0.055, 0.019), 0.312, 0.089, 0.051)
crease = ink("Silk fold", (0.094, 0.002, 0.002), 0.348)
wax = ink("Seal wax", (0.247, 0.026, 0.008), 0.247, 0.104)
stamp = ink("Hot print", (0.414, 0.031, 0.009), 0.389, 0.147, 0.063)
eye = ink("Amber", (0.694, 0.345, 0.065), 0.21, 0.183, 0.243)
rush = ink("Warm air", (0.85, 0.593, 0.342), 0.283, 0.069, 0.427, 0.369)
rib = ink("Bellows light", (0.876, 0.516, 0.214), 0.617, 0.06, 0.166)
axis = P(0, -0.019, 1.038)
throat = P(0, 0.338, 1.179)
head = P(0, 0.839, 1.518)
snout = head + P(0, 0.358, -0.21)
jaw = head + P(0, 0.103, -0.101)
root.head = axis
root.tail = axis + Z * 0.214
joint("Neck", throat, head, "Root")
joint("Head", head, head + F * 0.221, "Neck")
joint("Jaw", jaw, snout - Z * 0.117, "Head")
bag = P(0, 0.691, 1.17)
joint("Bellows", bag, bag + Z * 0.284, "Neck")
legs = {}
for s in sides:
    k = f".{s}"
    joint(
        "Ear" + k,
        head + P(s * 0.121, -0.023, 0.113),
        head + P(s * 0.137, -0.084, 0.354),
        "Head",
    )
    joint(
        "Lid" + k,
        head + P(s * 0.102, 0.146, 0.001),
        head + P(s * 0.146, 0.172, -0.038),
        "Head",
    )
    for fore in (False, True):
        n = ("Fore" if fore else "Hind") + k
        if fore:
            a, b, c = (
                P(0.176 * s, 0.321, 1.134),
                P(0.218 * s, 0.038, 0.617),
                P(0.241 * s, 0.614 + 0.047 * s, 0.101),
            )
            if s < 0:
                c = P(s * 0.231, 0.742, 0.483)
        else:
            a, b, c = (
                P(s * 0.176, -0.596, 1.023),
                P(s * 0.241, -0.974, 0.476),
                P(s * 0.261, -0.628 - 0.097 * s, 0.101),
            )
        legs[n] = a, b, c, s, fore
        joint(n, a, b, "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, c + F * 0.141 - Z * 0.057, n + ".Lower")
plume = [
    P(0, -0.713, 1.1),
    P(0.062, -1.058, 0.993),
    P(0.071, -1.246, 0.706),
    P(-0.018, -1.199, 0.448),
    P(-0.081, -0.945, 0.314),
    P(-0.172, -0.774, 0.207),
]
for j in range(5):
    joint(f"Train.{j}", plume[j], plume[j + 1], "Root" if j == 0 else f"Train.{j-1}")


def silk(t):
    return path(
        [
            P(0, 1.063, 1.288),
            P(-0.024, 1.233, 1.182),
            P(0.048, 1.237, 1.001),
            P(0.132, 1.089, 0.914),
            P(0.286, 1.124, 0.819),
            P(0.301, 1.284, 0.718),
            P(0.221, 1.337, 0.599),
            P(0.242, 1.221, 0.473),
            P(0.317, 1.243, 0.348),
        ],
        t,
    )


for j in range(9):
    p = silk(j / 8)
    joint(f"Silk.{j}", p, p + F * 0.073, "Head")
prints = {}
for i in range(6):
    p = P(0.153 * (-1) ** i, -0.161 + 0.401 * i, 0.013)
    prints[f"Wax.{i}"] = p
    joint(f"Wax.{i}", p, p + Z * 0.031, "Root")
for i in range(12):
    joint(f"Air.{i}", axis, axis + Z * 0.09, "Root")
h.sculpt()
body = group("Root")
mask = group("Head")


# Flayed sheets are folded along sloping creases. The outer two edges
# carry tiny tears into the paper and reveal a pale core.
def sheet(p, q, n, width, w, patch=(251, 251), m=page, detail=False):
    d = q - p
    e = d.cross(n).normalized()
    n = e.cross(d).normalized()
    sweep = rf(-0.437, 0.437)
    k = rf(0, tau)

    def leaf(t, v):
        u = v * 2 - 1
        r = width * (0.873 + 0.167 * sin(t * pi)) * (1 - 0.991 * t**3) ** 0.619
        fold = (0.343 - 0.547 * abs(u) + 0.116 * abs(u - 0.52)) * r
        jag = 1 - 0.184 * abs(u) ** 4 * sin(t * 39 + k) ** 14
        point = (
            p
            + d * t
            + e * (u * r * jag + sweep * width * t * t)
            + n * (fold + width * 0.132 * sin(t * 10 + k))
        )
        return point, w, uv(patch[0] + u * 16 - t * 11, patch[1] + t * 24)

    start = len(h.faces)
    grid(15 if detail else 8, 4, leaf, m)
    h.flat.update(range(start, len(h.faces)))
    if detail:
        tube(
            lambda t: leaf(t, 0.5)[0] + n * 0.001,
            lambda t: 0.0024 * (1 - 0.946 * t),
            w,
            gold,
            14,
            3,
        )
        for side in (0, 1):
            tube(lambda t: leaf(t, side)[0], 0.0013, w, ivory, 15, 3)
            for j in range(4):
                t = rf(0.23, 0.81)
                a = leaf(t, side)[0]
                arc(
                    [
                        a,
                        a + d * 0.064 + n * 0.003,
                        a + e * 0.015 * (side - 0.5) + d * 0.131,
                    ],
                    lambda t: 0.0018 * (1 - 0.941 * t),
                    w,
                    gold,
                    5,
                    3,
                )


# Rib cage and two separate ranks of overlapping paper over the spine.
spine = [
    (-0.883, 1.02, 0.077, 0.086),
    (-0.696, 1.058, 0.206, 0.186),
    (-0.481, 1.076, 0.198, 0.147),
    (-0.263, 1.069, 0.167, 0.138),
    (-0.037, 1.048, 0.191, 0.212),
    (0.176, 1.047, 0.221, 0.273),
    (0.358, 1.099, 0.207, 0.299),
    (0.526, 1.142, 0.143, 0.116),
]


def flank(t, a):
    d, z, r, b = profile(spine, t)
    return P(r * sin(a), d, z + b * cos(a))


grid(
    48,
    28,
    lambda t, v: (flank(t, tau * v), body, uv(126 + 141 * t, 257 - 28 * cos(tau * v))),
    scale,
    True,
)
for i in range(185):
    t, v = rf(0.132, 0.965), rf(-2.831, 2.831)
    n = X * sin(v) + Z * cos(v)
    p = flank(t, v) - n * 0.019
    d = P(0.068 * sin(v), -rf(0.172, 0.314), 0.078 * cos(v) - 0.144 * abs(sin(v)))
    sheet(
        p,
        p + d + n * 0.044,
        n,
        rf(0.049, 0.122),
        body,
        (rf(152, 278), rf(233, 264)),
        page,
        i % 5 == 0,
    )
for j, (a, b) in enumerate(zip(plume, plume[1:])):
    w = group(f"Train.{j}")
    r = 0.111 - 0.014 * j
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (1 - 0.28 * t),
        w,
        edge,
        17,
        11,
        lambda t, v: uv(69 + 14 * sin(tau * v), 342 + 46 * t),
    )
    for i in range(21):
        u = rf(0, tau)
        d = (b - a).normalized()
        n = Q(d, u) @ d.orthogonal().normalized()
        p = a.lerp(b, rf(0.024, 0.746)) + n * r * 0.741
        q = p + d * (0.181 + r) + n * r * 0.833
        if j >= 3:
            q.z = max(q.z, 0.138)
        sheet(p, q, n, r * rf(0.61, 1.021), w, (63, 322), page, i % 4 == 0)
for name, (a, b, c, s, fore) in legs.items():
    thigh, shin, pad = map(group, (name, name + ".Lower", name + ".Foot"))
    r = 0.143 if fore else 0.176
    oval(a, X * r, Y * r * 1.149, Z * 0.194, scale, thigh, 15, 12, uv(261, 303))

    def upper(t):
        return a.lerp(b, t) + P(0.007 * s, 0.041 if fore else 0.169, 0.04) * sin(t * pi)

    tube(
        upper,
        lambda t: r - 0.088 * ease(t),
        thigh,
        scale,
        17,
        8,
        lambda t, v: uv(257 + 19 * sin(tau * v), 296 + 92 * t),
    )
    for i in range(38):
        v, t = rf(0, tau), rf(0.009, 0.687)
        n = X * sin(v) + Y * cos(v)
        p = upper(t) + n * (r - 0.067 * t)
        q = upper(t + 0.332) + n * (r + 0.047 - 0.083 * t)
        sheet(p, q, n, rf(0.044, 0.101), thigh, (259, 305), page, i % 4 == 0)
    oval(b, X * 0.081, Y * 0.082, Z * 0.092, scale, shin, 13, 9, uv(271, 378))
    tube(
        lambda t: b.lerp(c, t),
        lambda t: 0.067 - 0.034 * sin(pi * t),
        shin,
        scale,
        21,
        9,
        lambda t, v: uv(293 + 13 * sin(tau * v), 389 + 113 * t),
    )
    for i in range(14):
        t, v = rf(0.043, 0.541), rf(0, tau)
        n = Q((c - b).normalized(), v) @ (c - b).orthogonal().normalized()
        p = b.lerp(c, t) + n * 0.041
        sheet(p, b.lerp(c, t + 0.394) + n * 0.073, n, 0.036, shin, (267, 322), edge)
    oval(
        c + F * 0.059, X * 0.091, Y * 0.112, Z * 0.079, scale, pad, 17, 11, uv(301, 562)
    )
    oval(c + P(0, 0.039, -0.059), X * 0.079, Y * 0.071, Z * 0.0415, wax, pad, 13, 12)
    for j in range(4):
        q = c + P(0.047 * (j - 1.5), 0.139 - 0.016 * (j - 1.5) ** 2, -0.052)
        oval(q, X * 0.029, Y * 0.059, Z * 0.0485, wax, pad, 13, 12)
        tube(
            lambda t: q + P((j - 1.5) * 0.007 * t, 0.084 * t, -0.042 * t * t),
            lambda t: 0.013 * (1 - 0.921 * t),
            pad,
            crease,
            11,
            7,
        )
        tube(
            lambda t: c.lerp(q, t) + Z * 0.026,
            lambda t: 0.034 - 0.011 * t,
            pad,
            page,
            11,
            9,
            lambda t, v: uv(319 + 7 * cos(tau * v), 558 + 19 * t),
        )
w = group("Neck")
tube(
    lambda t: throat.lerp(head, t),
    lambda t: 0.253 - 0.121 * t,
    w,
    scale,
    35,
    20,
    lambda t, v: uv(316 + 34 * sin(tau * v), 253 - 71 * t),
)
for i in range(93):
    n = Q((head - throat).normalized(), rf(-0.867, 3.74)) @ X
    t = rf(0.221, 0.917)
    p = throat.lerp(head, t) + n * (0.274 - 0.114 * t)
    sheet(
        p,
        p + P(0.067 * n.x, -0.294, -0.084) + n * 0.061,
        n,
        rf(0.062, 0.138),
        w,
        (317, 206),
        page,
        i % 3 == 0,
    )
# Ten pleats fan out around the air sac like the pages of a small book.
w = group("Bellows")
for i in range(10):
    a = i / 9
    q = bag + P(0, 0.227 * a - 0.163, 0.227 * a - 0.029)

    def fold(t, v):
        r = 0.263 + 0.091 * sin(a * pi) - 0.096 * a
        b = r * (0.814 + 0.197 * (1 - abs(2 * t - 1)))
        p = q + P(
            b * 0.716 * sin(v * tau),
            b * 0.793 * cos(v * tau) + 0.049 * t,
            -b * cos(v * tau) + 0.019 * t,
        )
        return p, w, uv(345 + 31 * sin(tau * v), 243 + 11 * t)

    grid(4, 34, fold, pleat)
    tube(lambda v: fold(0.5, v)[0], 0.004, w, ivory, 29, 5)
    tube(lambda v: fold(0.009, v)[0], 0.005, w, rib, 29, 5)
# Long angular muzzle. The cap folds down to the bridge and leaves a
# sharp cutaway over each dark eye socket.
shape = [
    (-0.193, 0.027, 0.054, 0.061),
    (-0.084, 0.046, 0.174, 0.146),
    (0.021, 0.036, 0.192, 0.156),
    (0.124, -0.011, 0.152, 0.132),
    (0.197, -0.069, 0.128, 0.108),
    (0.264, -0.123, 0.084, 0.077),
    (0.348, -0.188, 0.064, 0.052),
    (0.367, -0.211, 0.032, 0.018),
]


def snout_skin(t, v):
    d, z, r, b = profile(shape, t)
    return (
        head + P(r * sin(tau * v), d, z + b * cos(tau * v)),
        mask,
        uv(386 + 72 * t, 187 + 58 * t - 12 * cos(tau * v)),
    )


start = len(h.faces)
grid(37, 17, snout_skin, facepaper, True)
h.flat.update(range(start, len(h.faces)))
oval(snout, X * 0.057, Y * 0.042, Z * 0.039, tar, mask, 19, 12)
for s in sides:
    k = f".{s}"
    n = P(0.673 * s, 0.719, 0.071).normalized()
    e = Z.cross(n)
    p = head + P(0.104 * s, 0.144, -0.033)
    oval(p, e * 0.076, n * 0.034, Z * 0.043, tar, mask, 19, 13)
    oval(p + n * 0.023, e * 0.043, n * 0.025, Z * 0.033, black, mask, 21, 14)
    oval(p + n * 0.041, e * 0.026, n * 0.011, Z * 0.022, eye, mask, 16, 13)
    oval(p + n * 0.051, e * 0.009, n * 0.006, Z * 0.018, black, mask, 15, 11)
    bead(p + n * 0.058 + Z * 0.008 - e * 0.009, 0.004, mask, sun)
    for j in sides:

        def edge_of_eye(t):
            return (
                p
                + n * 0.039
                + e * 0.058 * cos(pi * t)
                + Z * (0.027 * j * sin(pi * t) + s * 0.024 * cos(pi * t))
            )

        tube(edge_of_eye, 0.005, group(f"Lid.{s}") if j > 0 else mask, bronze, 17, 6)
    for i in range(9):
        a = p + n * 0.041 - e * (0.056 * s) + Z * (0.013 + 0.011 * i)
        sheet(
            a,
            a + P(0.065 * s, -0.192 - 0.013 * i, 0.083),
            n,
            0.032,
            mask,
            (406, 181),
            facepaper,
            i % 2 == 0,
        )
    for i in range(21):
        p = head + P(0.136 * s, rf(-0.103, 0.097), rf(-0.079, 0.069))
        sheet(
            p,
            p + P(0.074 * s, -0.233, -0.074),
            X * s,
            0.047,
            mask,
            (369, 211),
            page,
            i % 3 == 0,
        )
    for i in range(4):
        p = head + P(0.023 * s, 0.281, -0.067 - 0.021 * i)
        sheet(p, p + P(0.061 * s, -0.199, 0.213), n, 0.038, mask, (426, 187), facepaper)
    w = group("Ear" + k)
    p = head + P(0.106 * s, -0.014, 0.106)

    def flap(t, v):
        a = 2 * v - 1
        r = 0.099 * (1 - 0.979 * t**1.377)
        return (
            p + P(s * (0.063 * t + r * a), -0.123 * t + r * 0.891 * abs(a), 0.279 * t),
            w,
            uv(446 + 12 * a, 163 - 31 * t),
        )

    grid(17, 8, flap, edge, s > 0)
    for j in (0, 0.5, 1):
        tube(
            lambda t: flap(t, j)[0],
            lambda t: 0.009 * (1 - 0.941 * t),
            w,
            warm if j == 0.5 else gold,
            14,
            5,
        )
    for i in range(12):
        t = rf(0.106, 0.764)
        q = flap(t, 0)[0]
        sheet(q, q + P(0.026 * s, -0.119, 0.113), F, 0.014, w, (389, 157), edge)
    q = snout + P(0.026 * s, 0.031, 0.014)
    oval(q, X * 0.014, Y * 0.009, Z * 0.008, black, mask, 11, 7)
    for side in sides:
        w = mask if side > 0 else group("Jaw")

        def gums(t):
            return jaw + P(
                s * (0.118 - 0.079 * t),
                0.216 * t,
                -0.119 * t + (0.011 if side > 0 else -0.047),
            )

        tube(
            gums,
            lambda t: 0.039 - 0.024 * t,
            w,
            page,
            19,
            9,
            lambda t, v: uv(423 + 19 * t, 227 + 12 * v),
        )
        tube(lambda t: gums(t) - Z * 0.016 * side, 0.011, w, crease, 16, 6)
        for j in range(11):
            t = 0.047 + 0.089 * j
            p = gums(t) - Z * 0.016 * side
            tooth = 0.054 if j == 8 else 0.027
            tube(
                lambda t: p + P(0, -0.009 * t * t, -side * tooth * t),
                lambda t: 0.011 * (1 - 0.951 * t),
                w,
                gold,
                11,
                6,
            )

    def flesh(t, v):
        return (
            jaw + P(s * (0.103 - 0.041 * t), 0.102 * t, -0.047 * t - 0.091 * v),
            h.mix("Head", "Jaw", v),
            (t, v),
        )

    grid(9, 7, flesh, crease, s > 0)
for j in sides:
    w = mask if j > 0 else group("Jaw")
    p = jaw + P(0, 0.119, -0.057 if j > 0 else -0.125)
    oval(p, X * 0.081, P(0, 0.124, -0.067), Z * 0.034, crease, w, 19, 13)
    if j < 0:
        for i in range(9):
            p = jaw + P(0.014 * (i - 4), 0.198, -0.183)
            sheet(p, p + P(0, -0.192, 0.054), -Z, 0.026, w, (431, 219), facepaper)


# The ribbon is a single twisted piece of silk. Its woven edges stay
# continuous through the nine articulated sections.
def ribbon(t, v):
    i = min(7, int(8 * t))
    d = (silk(min(1, t + 0.001)) - silk(max(0, t - 0.001))).normalized()
    e = Q(d, 7 * t + sin(12 * t)) @ (X - d * d.x).normalized()
    n = e.cross(d)
    u = 2 * v - 1
    p = silk(t) + (e * u + n * 0.223 * sin(u * pi * 1.5)) * 0.057 * (1 - 0.958 * t**3)
    return p, h.mix(f"Silk.{i}", f"Silk.{i+1}", t * 8 - i), (t, v)


grid(81, 9, ribbon, red)
for u in (0.041, 0.941):
    tube(
        lambda t: ribbon(t, u)[0],
        lambda t: 0.0027 * (1 - 0.919 * t),
        lambda t: ribbon(t, u)[1],
        hem,
        71,
        4,
    )
# Six genuine impressions with a split heel and four pointed pads.
for name, p in prints.items():
    w = group(name)
    oval(p, X * 0.065, Y * 0.069, Z * 0.006, stamp, w, 17, 8)
    for i in range(4):
        q = p + P(0.046 * (i - 1.5), 0.087 - 0.018 * (i - 1.5) ** 2, 0)
        oval(q, X * 0.019, Y * 0.032, Z * 0.006, wax, w, 13, 6)
        oval(q + F * 0.043, X * 0.006, Y * 0.013, Z * 0.004, stamp, w, 8, 5)
# The gust carries straw fragments and shreds of the discharge roll.
for i in range(12):
    w = group(f"Air.{i}")
    a = i * tau / 12

    def stream(t):
        return axis + P(
            0.061 * sin(a + 0.891 * t), -0.431 * t, 0.061 * cos(a + 0.891 * t)
        )

    tube(stream, lambda t: 0.013 * (1 - 0.98 * t), w, rush, 18, 6)
    for j in range(3):
        p = axis + P(rf(-0.071, 0.071), rf(-0.26, 0.097), rf(-0.071, 0.071))
        sheet(p, p + P(0.041, -0.108, 0.039), X, 0.017, w, (261, 289), page)
h.finish("The last discharge")
counts = (104, 38, 90, 26, 85, 75)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 90 for v in args))

    idle = name == "Idle"
    move = name == "Move"
    breath = sin(p) * idle
    step = sin(p) * move
    look = beat("Idle", 0.184, 0.371, 0.513, 0.794)
    blink = beat("Idle", 0.301, 0.337, 0.348, 0.386) + beat(
        "Idle", 0.764, 0.791, 0.811, 0.843
    )
    inhale = at(6, 29, 31, 43)
    cry = at(26, 39, 49, 64)
    wind = at(32, 45, 47, 69)
    shrink = at(49, 64, 68, 84)
    rise = at(70, 83, 84, 90)
    pain = beat("Hit", 0, 0.207, 0.316, 0.746)
    shake = beat("Hit", 0.262, 0.546, 0.622, 0.911)
    howl = beat("Victory", 0.047, 0.337, 0.553, 0.863)
    call = beat("Victory", 0.197, 0.414, 0.626, 0.797)
    bow = beat("Victory", 0.654, 0.817, 0.826, 0.984)
    fold = beat("Yield", 0.076, 0.538)
    sleep = beat("Yield", 0.453, 0.904)
    shift = P(
        0.026 * breath + 0.031 * step + 0.053 * pain - 0.046 * sleep,
        0.027 * look
        - 0.093 * inhale
        + 0.161 * wind
        - 0.071 * pain
        - 0.071 * howl
        - 0.064 * sleep,
        0.016 * breath
        - 0.047 * move
        + 0.036 * sin(2 * p) * move
        - 0.027 * inhale
        - 0.093 * wind
        - 0.204 * shrink
        - 0.067 * pain
        - 0.073 * bow
        - 0.243 * fold
        - 0.068 * sleep,
    )
    turn = (
        Q(Z, 0.064 * step + 0.046 * look - 0.069 * pain + 0.172 * sleep)
        @ Q(
            X,
            0.019 * breath
            + 0.037 * step
            - 0.081 * inhale
            + 0.087 * wind
            + 0.091 * shrink
            - 0.037 * rise
            - 0.073 * pain
            + 0.052 * shake
            - 0.193 * howl
            + 0.074 * bow
            + 0.127 * fold
            - 0.034 * sleep,
        )
        @ Q(Y, 0.041 * step + 0.056 * pain - 0.165 * sleep)
    )
    key("Root", turn, shift)
    nq = Q(Z, 0.153 * look + 0.053 * step - 0.116 * pain - 0.279 * sleep) @ Q(
        X,
        0.077 * breath
        + 0.074 * step
        - 0.136 * inhale
        + 0.097 * wind
        + 0.247 * shrink
        - 0.081 * rise
        - 0.143 * pain
        + 0.172 * shake
        - 0.197 * howl
        + 0.113 * bow
        + 0.272 * fold,
    )
    hq = (
        Q(
            Z,
            0.271 * look
            + 0.079 * step
            + 0.083 * inhale
            - 0.179 * shrink
            - 0.167 * pain
            + 0.124 * shake
            + 0.223 * call
            - 0.183 * sleep,
        )
        @ Q(
            X,
            0.064 * breath
            - 0.062 * look
            - 0.079 * step
            + 0.116 * inhale
            - 0.191 * wind
            + 0.163 * shrink
            - 0.104 * rise
            - 0.109 * pain
            + 0.161 * shake
            - 0.491 * howl
            + 0.239 * bow
            + 0.27 * fold,
        )
        @ Q(
            Y,
            0.163 * look
            + 0.094 * step
            + 0.093 * inhale
            - 0.168 * shrink
            + 0.127 * pain
            + 0.249 * sleep,
        )
    )
    key("Neck", nq)
    key("Head", hq)
    key(
        "Jaw",
        Q(
            X,
            0.21
            + 0.051 * breath
            + 0.092 * step
            - 0.13 * inhale
            + 0.453 * cry
            - 0.166 * shrink
            + 0.24 * pain
            + 0.394 * call
            - 0.179 * fold,
        ),
    )
    key(
        "Bellows",
        Q(X, 0.062 * breath - 0.088 * inhale + 0.107 * wind - 0.126 * shrink),
        F * (0.071 * inhale - 0.049 * wind - 0.046 * sleep),
    )
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def resize(label, amount):
        b = rig.pose.bones[label]
        b.scale = (max(0.0001, amount),) * 3
        b.keyframe_insert("scale", frame=frame)

    resize(
        "Bellows",
        1
        + 0.052 * breath
        + 0.063 * step
        + 0.327 * inhale
        - 0.27 * wind
        - 0.324 * shrink
        - 0.097 * pain
        + 0.263 * call
        - 0.313 * fold,
    )
    for j in range(5):
        key(
            f"Train.{j}",
            Q(
                Z,
                0.107 * breath
                + 0.134 * step
                - 0.149 * inhale
                + 0.133 * wind
                + 0.157 * shrink
                + 0.171 * pain
                - 0.077 * shake
                - 0.136 * howl
                - 0.198 * fold,
            )
            @ Q(
                X,
                (
                    0.114 * move
                    + 0.158 * inhale
                    + 0.103 * pain
                    + 0.17 * howl
                    + 0.261 * fold
                )
                * (j == 0)
                + 0.016 * step
                - 0.093 * wind
                - 0.056 * shrink
                - 0.046 * pain
                - 0.149 * howl
                - 0.112 * fold,
            ),
        )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.148 * breath
                    + 0.086 * look
                    + 0.133 * step
                    + 0.216 * inhale
                    + 0.361 * wind
                    - 0.163 * rise
                    + 0.471 * pain
                    - 0.214 * howl
                    + 0.533 * fold
                ),
            ),
        )
        key(f"Lid.{s}", shift=-Z * 0.037 * (blink + pain + sleep))
    for n, (a, b, c, s, fore) in legs.items():
        g = (t + 0.5 * (s > 0) + 0.5 * fore) % 1
        u = min(1, g / 0.421)
        stride = (
            0.141
            * ((1 - 2 * ease(u)) if g < 0.421 else (2 * (g - 0.421) / 0.579 - 1))
            * move
        )
        hold = (
            idle * (0.86 + 0.14 * breath) + at(0, 4, 6, 17) + 0.42 * rise + howl
        ) * (s < 0 and fore)
        lift = (
            0.157 * sin(pi * u) * move + 0.366 * hold + 0.089 * pain * (s > 0 and fore)
        )
        landing = P(
            s * (abs(c.x) + 0.082 * fold),
            (0.614 + 0.047 * s if fore else -c.y)
            + stride
            + 0.127 * hold
            - 0.097 * fold,
            0.101 + lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), landing, P(s * 0.116, -1, 0.107)
        )
        key(n, turn.inverted() @ u, turn.inverted() @ slide)
        key(n + ".Lower", u.inverted() @ v)
        key(n + ".Foot", v.inverted() @ Q(X, 0.383 * lift + 0.716 * hold))
    # The red ribbon starts inside the jaws, then straightens into the
    # breath stream one knot at a time. Fold it back before lowering the head.
    orientation = turn @ nq @ hq
    anchor = axis + shift + turn @ (throat - axis + nq @ (head - throat))
    for j in range(9):
        k = j / 8
        home = silk(k)
        flutter = sin(3 * p + j * 0.612)
        ruffle = (
            P(
                0.097 * flutter + 0.051 * step,
                0.079 * breath + 0.041 * step,
                0.074 * (1 + flutter) + 0.139 * move,
            )
            * k
        )
        q = (
            home
            + ruffle
            + P(0.22 * k, 0.181, 0.643)
            * k
            * (shrink + 0.746 * bow + 0.917 * fold + 0.262 * shake)
        )
        source = anchor + orientation @ (silk(0) - head)
        target = source.lerp(P(0, 2.251, 0.829), k) + P(
            0.069 * sin(12 * k), 0, 0.116 * sin(13 * k + 4 * p)
        ) * sin(pi * k)
        point = q.lerp(
            head + orientation.inverted() @ (target - anchor),
            at(31 + 3 * k, 43 + 2 * k, 48, 62),
        )
        key(
            f"Silk.{j}",
            Q(Y, 0.183 * k * flutter + 0.347 * k * wind) @ Q(X, -0.711 * wind * k),
            point - home,
        )
    for i, (label, q) in enumerate(prints.items()):
        reveal = at(7 + 5 * i, 11 + 5 * i, 72 + i, 82 + i)
        key(label, turn.inverted(), turn.inverted() @ (q - axis - shift) - (q - axis))
        resize(
            label,
            0.031 + 0.969 * reveal if name == "Attack" else 0.672 if idle else 0.013,
        )
    for i in range(12):
        u = max(0, min(1, (t * 90 - 34 - i % 4) / 18)) if name == "Attack" else 0
        a = i * tau / 12 + u * 0.921
        radius = (0.043 + 0.39 * u) * (0 if i == 0 else 1)
        point = P(
            radius * sin(a), 1.387 + u * 1.445, 0.933 - 0.169 * u + radius * cos(a)
        )
        size = at(34 + i % 4, 38 + i % 4, 46 + i % 4, 52 + i % 4)
        label = f"Air.{i}"
        key(
            label,
            turn.inverted() @ Q(Y, a * size),
            turn.inverted() @ (point - axis - shift) if size else V(),
        )
        resize(label, size)


bake(rig, counts, pose)
