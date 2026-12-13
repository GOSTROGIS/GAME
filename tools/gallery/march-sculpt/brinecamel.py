"""Brine Camel · The last dose.
blender -b -t 1 -P brinecamel.py -- /tmp/brine_camel/model.glb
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
rng = random.Random(1613)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/brine_camel.png"
h.front = scale = paint("Bitter Road coat", art)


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
    return u / 600, 1 - v / 900


arm = bpy.data.armatures.new("Pillars and pans")
rig = h.rig = bpy.data.objects.new("Brine Camel", arm)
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


hide = layer("Dry hide", 0.718, 0.028)
sock = layer("Hock hair", 0.812, 0.03)
salt = layer("Brine pillars", 0.323, 0.144)
leather = layer("Tooth pouch", 0.746, 0.054)
muzzle = layer("Velvet muzzle", 0.613, 0.033)
tuft = ink("Dark locks", (0.039, 0.022, 0.013), 0.846)
dust = ink("Mane tips", (0.122, 0.074, 0.049), 0.841)
cream = ink("Bone", (0.692, 0.512, 0.317), 0.413)
chalk = ink("White crust", (0.873, 0.763, 0.581), 0.39, 0.19, 0.184)
shine = ink("Salt edge", (0.653, 0.503, 0.367), 0.28, 0.163, 0.131)
rust = ink("Carmine rope", (0.215, 0.026, 0.007), 0.781)
cord = ink("Braided cords", (0.174, 0.078, 0.023), 0.671)
glass = ink("Burnt glass", (0.346, 0.083, 0.012), 0.19, 0.127, 0.039, 0.697)
dose = ink("Last dose", (0.393, 0.086, 0.004), 0.214, 0.057, 0.177)
lash = ink("Eye socket", (0.027, 0.014, 0.009), 0.543)
amber = ink("Camel iris", (0.223, 0.074, 0.019), 0.196)
horn = ink("Horn", (0.137, 0.093, 0.061), 0.467)
axis = P(0, -0.073, 1.257)
root.head = axis
root.tail = axis + Z * 0.3
throat = P(0, 0.423, 1.344)
face = P(0, 1.057, 2.196)
jaw = face + P(0, 0.104, -0.066)
bag = face + P(0, 0.277, -0.149)
bottle = P(0, 1.054, 1.289)
joint("Neck", throat, face, "Root")
joint("Head", face, face + F * 0.223, "Neck")
joint("Jaw", jaw, bag, "Head")
joint("Pouch", bag, bag - Z * 0.386, "Jaw")
joint("Medicine", bottle, bottle - Z * 0.271, "Neck")
joint("Tail", P(0, -1.018, 1.431), P(0, -1.193, 0.764), "Root")
limbs = {}
for s in sides:
    joint(
        f"Ear.{s}",
        face + P(s * 0.107, -0.019, 0.058),
        face + P(s * 0.243, -0.082, 0.108),
        "Head",
    )
    joint(
        f"Lid.{s}",
        face + P(s * 0.136, 0.15, 0.079),
        face + P(s * 0.173, 0.162, 0.027),
        "Head",
    )
    for fore in (True, False):
        n = ("Fore" if fore else "Hind") + f".{s}"
        if fore:
            a, b, c = (
                P(s * 0.231, 0.393, 1.317),
                P(s * 0.307, 0.271, 0.632),
                P(s * 0.346, 0.538 + 0.087 * s, 0.113),
            )
        else:
            a, b, c = (
                P(s * 0.218, -0.698, 1.286),
                P(s * 0.278, -0.974, 0.648),
                P(s * 0.303, -0.734 - 0.076 * s, 0.113),
            )
        limbs[n] = a, b, c, s, fore
        joint(n, a, b, "Root")
        joint(n + ".Shin", b, c, n)
        joint(n + ".Pad", c, c + P(0, 0.132, -0.064), n + ".Shin")
teeth = []
for j in range(11):
    a = tau * j / 11
    z = (0.22, 0.49, 0.76)[j % 3]
    p = bag + P(0.097 * sin(a), 0.096 * cos(a), -0.116 - 0.267 * z)
    teeth.append(p)
    joint(f"Tithe.{j}", p, p - Z * 0.06, "Pouch")
chips = []
for i in range(19):
    p = P(
        0.161 + 0.058 * sin(i * 2), 0.281 + 0.17 * cos(i * 2), 1.869 + 0.522 * (i / 19)
    )
    chips.append(p)
    joint(f"Flake.{i}", p, p + Z * 0.074, "Root")
h.sculpt()
body = group("Root")
skull = group("Head")
neck = group("Neck")


def lock(p, d, w, r, m, streak=False):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    v = rf(0, tau)

    def strand(t):
        return (
            p
            + d * t
            + r
            * (a * 0.514 * sin(v + 8 * t) + b * 0.732 * sin(10 * t + v))
            * sin(pi * t)
        )

    def tuft_at(t, u):
        point = strand(t) + r * (1 - 0.981 * t) * (
            a * cos(u * tau) + b * 0.613 * sin(u * tau)
        )
        return point, w, uv(251 + 21 * sin(tau * u), 293 + 113 * t)

    grid(6, 4, tuft_at, m)
    if streak:
        tube(
            lambda t: strand(t) + a * r * (1 - 0.562 * t),
            lambda t: r * 0.114 * (1 - 0.96 * t),
            w,
            dust,
            11,
            3,
        )


def robe(p, d, w, r, j):
    lock(p, d, w, r, scale if j % 3 else tuft, j % 7 == 1)


# Long dark coat over a narrow, deep rib cage, split at the front legs.
form = [
    (-1.158, 1.274, 0.026, 0.037),
    (-1.014, 1.249, 0.291, 0.364),
    (-0.731, 1.244, 0.371, 0.424),
    (-0.431, 1.217, 0.359, 0.432),
    (-0.139, 1.213, 0.357, 0.457),
    (0.137, 1.263, 0.387, 0.487),
    (0.389, 1.283, 0.344, 0.449),
    (0.579, 1.31, 0.248, 0.364),
    (0.721, 1.315, 0.026, 0.119),
]


def flank(t, v):
    d, z, r, b = profile(form, t)
    return P(r * sin(v), d, z + b * cos(v))


grid(
    63,
    39,
    lambda t, u: (
        flank(t, u * tau),
        body,
        uv(507 - 246 * t + 28 * sin(tau * u), 326 + 48 * cos(tau * u)),
    ),
    scale,
    True,
)
for i in range(822):
    t, v = rf(0.069, 0.959), rf(-2.983, 2.983)
    p = flank(t, v)
    n = X * sin(v) + Z * cos(v)
    d = P(0.071 * sin(v), -rf(0.057, 0.181), -rf(0.139, 0.357) + 0.092 * cos(v))
    robe(p - n * 0.022, d + n * 0.061, body, rf(0.017, 0.054), i)


def spine(t):
    return path(
        [throat, P(0, 0.663, 1.364), P(0, 0.881, 1.577), P(0, 0.95, 1.92), face], t
    )


def mane(t, v):
    tangent = (spine(min(1, t + 0.001)) - spine(max(0, t - 0.001))).normalized()
    n = X.cross(tangent).normalized()
    r = 0.304 - 0.188 * ease(t) + 0.037 * sin(7 * t) ** 2
    return spine(t) + r * (X * sin(v) + n * 1.051 * cos(v))


grid(
    56,
    32,
    lambda t, v: (mane(t, tau * v), neck, uv(113 + 21 * cos(v * tau), 338 - 213 * t)),
    scale,
)
for i in range(388):
    t = rf(0.081, 0.976)
    v = rf(0.811, 5.472)
    p = mane(t, v)
    robe(p, P(0.038 * sin(v), -0.078, -rf(0.124, 0.277)), neck, rf(0.009, 0.033), i)
w = group("Tail")


def tail(t):
    return path(
        [
            P(0, -0.953, 1.457),
            P(0.067, -1.197, 1.302),
            P(0.097, -1.212, 0.967),
            P(0.029, -1.214, 0.727),
        ],
        t,
    )


tube(tail, lambda t: 0.084 - 0.039 * t, w, tuft, 27, 11)
for i in range(46):
    p = tail(rf(0.671, 0.999)) + P(rf(-0.037, 0.052), rf(-0.041, 0.044), 0)
    robe(p, P(-0.046, -0.081, -rf(0.119, 0.277)), w, rf(0.014, 0.037), i)
# Split pads, flexor cords and hair at each joint.
for n, (a, b, c, s, fore) in limbs.items():
    thigh, shin, pad = map(group, (n, n + ".Shin", n + ".Pad"))
    oval(a, X * 0.221, Y * 0.302, Z * 0.332, scale, thigh, 23, 17, uv(268, 387))

    def upper(t):
        return a.lerp(b, t) + P(s * 0.031, 0.104 if not fore else 0.061, 0) * sin(
            t * pi
        )

    tube(
        upper,
        lambda t: 0.209 - 0.129 * ease(t * 1.2),
        thigh,
        hide,
        31,
        19,
        lambda t, v: uv(302 + 17 * sin(tau * v), 394 + 172 * t),
    )
    # A falling mantle covers each shoulder without obscuring the knee.
    for i in range(89):
        phi, v = rf(-0.723, 0.976), rf(-1.239, 1.239)
        q = a + P(
            s * 0.212 * cos(v) * cos(phi), 0.293 * sin(v) * cos(phi), 0.317 * sin(phi)
        )
        robe(q, P(s * 0.042, -0.098, -rf(0.091, 0.269)), thigh, rf(0.022, 0.041), i)
    for i in range(97):
        t, v = rf(0.03, 0.748), rf(0, tau)
        r = 0.195 - 0.134 * ease(t * 1.2)
        nrm = X * sin(v) + Y * cos(v)
        robe(
            upper(t) + nrm * r,
            nrm * 0.054 + P(0.009 * s, -0.037, -rf(0.133, 0.281)),
            thigh,
            rf(0.012, 0.033),
            i,
        )
    oval(b, X * 0.096, Y * 0.105, Z * 0.123, hide, shin, 18, 12, uv(271, 587))

    def shank(t):
        return b.lerp(c, t) + P(0.017 * s, -0.023, 0) * sin(t * pi)

    tube(
        shank,
        lambda t: 0.081 - 0.032 * sin(t * pi) ** 0.641,
        shin,
        hide,
        31,
        15,
        lambda t, v: uv(156 + 15 * sin(v * tau), 613 + 97 * t),
    )
    for j in sides:
        tube(
            lambda t: shank(t)
            + P(s * (0.064 - 0.023 * sin(t * pi)), j * 0.032, -0.006),
            lambda t: 0.016 - 0.009 * sin(t * pi),
            shin,
            h.mink if j == 1 else tuft,
            14,
            5,
        )
    for i in range(34):
        v = rf(0, tau)
        normal = X * cos(v) + Y * sin(v)
        robe(
            b + normal * 0.082,
            P(s * 0.009, -0.014, -rf(0.048, 0.14)) + normal * 0.014,
            shin,
            0.011,
            i,
        )
    oval(
        c + Z * 0.017, X * 0.123, Y * 0.107, Z * 0.105, sock, pad, 18, 12, uv(158, 716)
    )
    for j in sides:
        q = c + P(j * 0.067, 0.069, -0.031)
        oval(q, X * 0.071, Y * 0.159, Z * 0.0815, hide, pad, 22, 16, uv(254, 796))
        oval(
            q + F * 0.124 - Z * 0.012,
            X * 0.062,
            Y * 0.071,
            Z * 0.061,
            horn,
            pad,
            19,
            13,
        )
        for k in range(6):
            r = k / 6
            tube(
                lambda t: q
                + P(
                    0.059 * cos(pi * t),
                    0.122 + 0.069 * sin(pi * t) - 0.019 * r,
                    -0.039 + 0.064 * r,
                ),
                0.0021,
                pad,
                h.mink,
                14,
                4,
            )
# Domed forehead, recessed eyes and the paired lobes of a camel's lip.
profile_head = [
    (-0.182, 0.029, 0.024, 0.042),
    (-0.109, 0.028, 0.132, 0.148),
    (0.008, 0.023, 0.176, 0.174),
    (0.112, 0.018, 0.174, 0.149),
    (0.19, 0.001, 0.142, 0.117),
    (0.266, -0.002, 0.118, 0.107),
    (0.323, -0.007, 0.127, 0.099),
    (0.377, -0.018, 0.092, 0.072),
    (0.389, -0.018, 0.037, 0.048),
]


def facial(t, u):
    d, z, r, b = profile(profile_head, t)
    a = tau * u
    p = face + P(r * sin(a), d, z + b * cos(a))
    return p, skull, uv(85 + 31 * sin(a), 52 + 49 * t - 7 * cos(a))


grid(61, 49, facial, muzzle, True)
for i in range(71):
    t = rf(0.073, 0.412)
    v = rf(-0.163, 0.163)
    p = facial(t, v)[0]
    robe(p, P(0.018, -0.119, 0.039), skull, rf(0.006, 0.022), i)
for s in sides:
    k = f".{s}"
    w = group("Ear" + k)
    a = face + P(0.128 * s, -0.029, 0.079)

    def ear(t, v):
        r = 0.064 * sin(pi * (0.016 + 0.967 * t)) ** 0.7
        return (
            a
            + P(
                s * 0.161 * t,
                -0.067 * t + 0.049 * (2 * v - 1) ** 2,
                0.061 * t + r * (2 * v - 1),
            ),
            w,
            uv(164 + 19 * t, 66 + 18 * v),
        )

    grid(18, 11, ear, muzzle, s > 0)
    for j in (0, 1):
        tube(lambda t: ear(t, j)[0], lambda t: 0.017 - 0.013 * t, w, tuft, 17, 7)
        for i in range(13):
            robe(
                ear(rf(0.213, 0.993), j)[0],
                P(0.046 * s, -0.014, 0.017 * (2 * j - 1)),
                w,
                0.01,
                i,
            )
    q = face + P(s * 0.126, 0.124, 0.036)
    m = (X * s + F * 0.694 + Z * 0.094).normalized()
    e = Z.cross(m)
    oval(q, e * 0.071, m * 0.037, Z * 0.064, lash, skull, 24, 15)
    oval(q + m * 0.023, e * 0.047, m * 0.022, Z * 0.031, black, skull, 21, 15)
    oval(q + m * 0.038, e * 0.029, m * 0.011, Z * 0.023, amber, skull, 21, 15)
    for i in range(18):
        a = i * tau / 18
        n = e * cos(a) + Z * 0.857 * sin(a)
        tube(
            lambda t: q + m * (0.048 - 0.004 * t) + n * (0.018 + 0.007 * t),
            0.0017,
            skull,
            h.rust,
            6,
            3,
        )
    oval(q + m * 0.049, e * 0.023, m * 0.006, Z * 0.017, black, skull, 15, 11)
    bead(q + m * 0.054 + Z * 0.011 - e * 0.009, 0.005, skull, sun)
    for side in sides:
        w = group("Lid" + k) if side > 0 else skull

        def lid(t):
            return (
                q
                + m * 0.042
                + e * 0.044 * cos(pi * t)
                + Z * (side * 0.026 * sin(pi * t) - s * 0.007 * cos(pi * t))
            )

        tube(lid, lambda t: 0.006 + 0.004 * sin(pi * t), w, lash, 19, 7)
        tube(
            lambda t: lid(t) + Z * 0.018 * side - m * 0.012,
            lambda t: 0.013 + 0.009 * sin(pi * t),
            skull,
            tuft,
            18,
            6,
        )
        if side > 0:
            for i in range(17):
                p = lid((i + 1) / 18)
                tube(
                    lambda t: p + m * 0.022 * t + Z * 0.013 * t * t,
                    lambda t: 0.0022 * (1 - 0.937 * t),
                    w,
                    tar,
                    7,
                    3,
                )
    for i in range(23):
        p = q + m * rf(0.015, 0.032) + e * rf(-0.051, 0.047) + Z * rf(0.034, 0.066)
        robe(p, P(s * 0.021, -0.027, 0.011), skull, 0.009, i)
    # Rim of the slit nostril pinches to a point above the cleft.
    p = face + P(s * 0.059, 0.371, 0.014)
    q = face + P(s * 0.053, 0.349, -0.033)
    oval(q, X * 0.079, Y * 0.068, Z * 0.078, muzzle, skull, 24, 17, uv(83, 88))
    n = (X * 0.41 * s + F + Z * 0.431).normalized()
    e = Z.cross(n) * s

    def cut(t):
        return p + P(
            0.082 * s * (t - 0.466),
            0.039 - 0.017 * t,
            -0.009 + 0.022 * sin(t * pi) + 0.027 * t,
        )

    tube(cut, lambda t: 0.012 * sin(pi * t) ** 0.54 + 0.001, skull, black, 22, 9)
    for j in sides:
        tube(
            lambda t: cut(t) + Z * j * 0.011 - n * 0.007,
            lambda t: 0.005 + 0.004 * sin(pi * t),
            skull,
            horn,
            19,
            7,
        )
    # Fine folds run from the bridge into the upper edge of each nostril.
    for i in range(3):
        c = face + P((0.041 + 0.006 * i) * s, 0.288, 0.092 - 0.006 * i)
        arc(
            [
                c,
                face + P(0.062 * s, 0.336, 0.058 - i * 0.005),
                cut(0.63) + Z * (0.012 - 0.004 * i) - F * 0.008,
            ],
            0.004,
            skull,
            horn,
        )
    for j in range(33):
        u = rf(0.1, 1.198)
        v = rf(-0.902, -0.021)
        n = P(s * sin(u) * cos(v), cos(u) * cos(v), sin(v))
        p = q + P(0.079 * n.x, -0.068 * n.y, 0.078 * n.z)
        tube(
            lambda t: p + n * 0.049 * t - Z * 0.027 * t * t,
            lambda t: 0.0016 * (1 - 0.951 * t),
            skull,
            dust,
            8,
            3,
        )
    for i in range(62):
        robe(
            face + P(s * rf(0.116, 0.157), rf(-0.073, 0.151), rf(-0.087, 0.034)),
            P(0.017 * s, -0.054, -rf(0.074, 0.179)),
            skull,
            rf(0.007, 0.019),
            i,
        )
arc(
    [face + P(0, 0.401, 0.029), face + P(0, 0.411, -0.053), face + P(0, 0.373, -0.094)],
    0.0037,
    skull,
    lash,
)
oval(face + P(0, 0.298, -0.087), X * 0.116, Y * 0.103, Z * 0.036, black, skull)
w = group("Jaw")
oval(
    face + P(0, 0.229, -0.113),
    X * 0.118,
    Y * 0.168,
    Z * 0.065,
    muzzle,
    w,
    27,
    15,
    uv(83, 112),
)
for j in range(53):
    a = rf(-1.19, 1.19)
    robe(
        face + P(0.107 * sin(a), 0.234 + 0.128 * cos(a), -0.141),
        P(0.016, -0.029, -0.073),
        w,
        0.009,
        j,
    )
# Drawstring bag with loose molars, each on its own loop.
w = group("Pouch")


def sack(t, v):
    r = 0.027 + 0.084 * sin(pi * t) ** 0.651 + 0.019 * sin(17 * v + 2 * t) * sin(pi * t)
    return (
        bag + P(r * sin(v), r * cos(v) - 0.026 * t, -0.519 * t),
        w,
        uv(69 + 34 * sin(v), 158 + 144 * t),
    )


grid(49, 32, lambda t, v: sack(t, v * tau), leather, True)
for i in range(7):
    a = i * tau / 7
    tube(lambda t: sack(t, a + 0.294 * sin(6 * t))[0], 0.005, w, cord, 21, 5)
for i in range(83):
    p = sack(rf(0.213, 0.951), rf(0, tau))[0]
    robe(p, P(0.007, -0.031, -rf(0.043, 0.094)), w, rf(0.006, 0.019), i)
for i, p in enumerate(teeth):
    a = i * tau / 11
    n = P(sin(a), cos(a), 0)
    e = Z.cross(n)
    arc([p - n * 0.089 + Z * 0.12, p + Z * 0.024, p], 0.005, w, cord)
    v = group(f"Tithe.{i}")
    q = p + n * 0.016 - Z * 0.019
    oval(q, e * 0.026, n * 0.021, Z * 0.031, cream, v, 11, 8)
    for j in sides:
        oval(
            q + e * 0.012 * j + Z * 0.017,
            e * 0.014,
            n * 0.019,
            Z * 0.016,
            cream,
            v,
            9,
            6,
        )
        tube(
            lambda t: q + P(0, 0, -0.054 * t) + e * j * (0.006 + 0.013 * t),
            lambda t: 0.011 * (1 - 0.873 * t),
            v,
            h.ivory,
            8,
            6,
        )
    ring(q - Z * 0.011, e * 0.027, n * 0.024, 0.004, v, cord, 11, 5)
# Amber medicine flask hangs from the red cord. The liquid and stopper
# are visible through the outside shell.
for s in sides:
    points = [
        bottle,
        P(s * 0.206, 0.993, 1.466),
        P(s * 0.277, 0.817, 1.611),
        P(s * 0.151, 0.514, 1.664),
        P(0, 0.481, 1.607),
    ]
    arc(points, 0.016, neck, rust, 32, 7)
    tube(
        lambda t: path(points, t) + P(0.011 * cos(91 * t), 0.012 * sin(91 * t), 0.004),
        0.004,
        neck,
        cord,
        96,
        4,
    )
bead(bottle, 0.031, neck, rust)
w = group("Medicine")
shape = [
    (0.032, 0.019),
    (0.051, 0.034),
    (0.061, 0.033),
    (0.078, 0.024),
    (0.126, 0.026),
    (0.154, 0.057),
    (0.232, 0.058),
    (0.239, 0.051),
    (0.24, 0.007),
]


def flask(t, v):
    z, r = profile(shape, t)
    return bottle + P(r * sin(tau * v), r * cos(tau * v), -z), w, (t, v)


grid(37, 26, flask, glass, True)
tube(lambda t: bottle - Z * (0.009 + 0.061 * t), 0.024, w, cord, 9, 13)
oval(bottle - Z * 0.197, X * 0.05, Y * 0.05, Z * 0.043, dose, w, 19, 12)
for z, r in ((0.061, 0.034), (0.091, 0.029), (0.158, 0.061), (0.231, 0.061)):
    ring(bottle - Z * z, X * r, Y * r, 0.004, w, brass, 21, 5)
tube(lambda t: bottle + P(0.017, 0.055, -0.163 - 0.053 * t), 0.002, w, sun, 9, 4)


# Stepped cubic cleavage with a sloping shattered top. The two pillars
# have separate growth axes and descend into beds of loose rock salt.
def block(p, r, height, angle, tilt, w, m=salt):
    q = Q(Z, angle) @ Q(Y, tilt)
    x, y, z = q @ X, q @ Y, q @ Z
    width = rf(0.618, 1.122)
    corners = [
        (-0.79, -1),
        (0.87, -1),
        (1, -0.817),
        (1, 0.728),
        (0.729, 1),
        (-0.839, 1),
        (-1, 0.82),
        (-1, -0.744),
    ]
    top = []
    low = []
    for a, b in corners:
        point = p + x * (a * r) + y * (b * r * width)
        low.append(point - z * 0.017)
        top.append(point + z * (height + r * (0.213 * a + 0.121 * b + rf(-0.1, 0.113))))
    u, v = rf(272, 301), rf(76, 163)
    start = len(h.faces)

    def wall(t, vv):
        i = round(8 * vv) % 8
        return low[i].lerp(top[i], t), w, uv(u + 24 * sin(vv * tau), v + 51 * (1 - t))

    grid(1, 8, wall, m)
    for end, pts in enumerate((low, top)):
        mid = sum(pts, X * 0) / 8
        grid(
            1,
            8,
            lambda t, j: (
                mid.lerp(pts[round(8 * j) % 8], t),
                w,
                uv(u + 12 * cos(tau * j), v + 19 * sin(tau * j)),
            ),
            m,
            bool(end),
        )
    h.flat.update(range(start, len(h.faces)))
    if r > 0.042:
        for i in (0, 2, 6):
            tube(
                lambda t: low[i].lerp(top[i], t),
                lambda t: 0.001 + 0.002 * t,
                w,
                shine,
                6,
                3,
            )
        for i in range(8):
            tube(lambda t: top[i - 1].lerp(top[i], t), 0.002, w, shine, 3, 3)


for j in (0, 1):
    d = (0.277, -0.583)[j]
    base = (1.603, 1.536)[j]
    length = (0.912, 0.772)[j]
    for x in range(-2, 3):
        for y in range(-2, 3):
            span = (x * x + y * y) ** 0.5
            if span > 2.3:
                continue
            p = P(0.092 * x, d + 0.097 * y, base - 0.051 * span)
            height = length * (1 - 0.211 * span) + rf(-0.121, 0.083)
            block(
                p,
                rf(0.067, 0.09),
                height,
                0.213 + 0.326 * j + rf(-0.077, 0.109),
                0.042 * x,
                body,
            )
    for i in range(154):
        a = rf(0, tau)
        t = rf(0.047, 0.947)
        r = 0.308 - 0.197 * t
        p = P(r * sin(a), d + r * cos(a), base + length * t - 0.198)
        block(
            p,
            rf(0.014, 0.059),
            rf(0.051, 0.202),
            a,
            0.286 * sin(a),
            body,
            shine if i % 9 == 0 else salt,
        )
    # Crusted ridges bind the foot of each pillar into the hair.
    for i in range(57):
        a = rf(0, tau)
        p = P(0.246 * sin(a), d + 0.259 * cos(a), base - 0.031 + rf(-0.032, 0.087))
        block(p, rf(0.019, 0.042), rf(0.062, 0.151), a, 0.369 * sin(a), body)
for i, p in enumerate(chips):
    w = group(f"Flake.{i}")
    for j in range(5):
        q = p + P(rf(-0.023, 0.029), rf(-0.047, 0.051), rf(-0.062, 0.071))
        block(
            q,
            rf(0.015, 0.034),
            rf(0.031, 0.072),
            rf(0, tau),
            rf(-0.671, 0.619),
            w,
            chalk,
        )
h.finish("Debt in salt")
counts = (110, 40, 90, 26, 88, 74)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 90 for v in args))

    breath = sin(p) * (name == "Idle")
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    look = beat("Idle", 0.148, 0.341, 0.562, 0.829)
    blink = beat("Idle", 0.171, 0.206, 0.228, 0.269) + beat(
        "Idle", 0.688, 0.722, 0.742, 0.786
    )
    shake = at(3, 13, 16, 26)
    load = at(11, 27, 31, 40)
    rush = at(29, 46, 47, 79)
    bash = at(32, 46, 47, 64)
    slump = at(47, 57, 61, 78)
    rise = at(64, 78, 79, 89)
    hurt = beat("Hit", 0, 0.218, 0.278, 0.738)
    recoil = beat("Hit", 0.223, 0.514, 0.561, 0.969)
    rear = beat("Victory", 0.062, 0.352, 0.574, 0.83)
    call = beat("Victory", 0.209, 0.383, 0.571, 0.729)
    settle = beat("Victory", 0.671, 0.796, 0.829, 0.982)
    kneel = beat("Yield", 0.014, 0.479)
    sleep = beat("Yield", 0.357, 0.876)
    shift = P(
        0.038 * step
        + 0.017 * breath
        - 0.088 * load
        + 0.119 * rush
        + 0.072 * hurt
        - 0.067 * sleep,
        0.037 * look
        - 0.121 * load
        + 1.067 * rush
        - 0.093 * hurt
        - 0.087 * rear
        - 0.042 * kneel,
        0.017 * breath
        - 0.042 * (name == "Move")
        + 0.029 * bob
        - 0.084 * at(29, 35, 39, 44)
        - 0.094 * load
        - 0.233 * bash
        - 0.156 * slump
        - 0.051 * at(58, 63, 67, 72)
        - 0.069 * hurt
        - 0.217 * kneel
        - 0.091 * sleep,
    )
    turn = (
        Q(
            Z,
            0.038 * step
            + 0.032 * look
            - 0.112 * load
            + 0.084 * bash
            + 0.063 * hurt
            - 0.132 * sleep,
        )
        @ Q(
            X,
            0.013 * breath
            + 0.037 * bob
            + 0.028 * load
            + 0.123 * bash
            - 0.063 * hurt
            + 0.031 * recoil
            - 0.159 * rear
            + 0.199 * kneel
            - 0.177 * sleep,
        )
        @ Q(
            Y,
            0.043 * step
            - 0.067 * shake
            + 0.271 * bash
            - 0.093 * slump
            + 0.083 * hurt
            - 0.123 * sleep,
        )
    )
    key("Root", turn, shift)
    # Tuck the jaw across the opposite side to expose the charging shoulder.
    neckq = (
        Q(
            Z,
            0.097 * look
            + 0.064 * step
            - 0.663 * bash
            - 0.132 * slump
            + 0.092 * hurt
            - 0.274 * sleep,
        )
        @ Q(Y, -0.229 * bash + 0.041 * recoil)
        @ Q(
            X,
            0.056 * breath
            + 0.097 * look
            + 0.102 * bob
            + 0.238 * load
            - 0.421 * bash
            + 0.242 * slump
            - 0.168 * hurt
            + 0.109 * recoil
            - 0.154 * rear
            + 0.113 * settle
            + 0.418 * kneel
            + 0.36 * sleep,
        )
    )
    key("Neck", neckq)
    key(
        "Head",
        Q(
            Z,
            0.288 * look
            + 0.061 * step
            - 0.413 * bash
            - 0.067 * rise
            - 0.24 * hurt
            + 0.117 * recoil
            + 0.093 * call * sin(4 * p)
            - 0.243 * sleep,
        )
        @ Q(
            X,
            0.066 * breath
            - 0.127 * look
            + 0.058 * bob
            + 0.094 * load
            - 0.201 * bash
            + 0.187 * slump
            - 0.184 * hurt
            + 0.26 * recoil
            - 0.211 * call
            + 0.143 * settle
            + 0.189 * kneel
            + 0.21 * sleep,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.031
            + 0.026 * breath
            + 0.033 * step
            + 0.231 * shake
            + 0.217 * bash
            + 0.324 * hurt
            + 0.56 * call
            - 0.023 * kneel,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            -0.13 * breath
            + 0.117 * look
            - 0.316 * bob
            - 0.277 * load
            + 0.211 * bash
            - 0.472 * slump
            + 0.249 * rise
            + 0.274 * hurt
            - 0.41 * recoil
            - 0.089 * call
            - 0.223 * settle
            - 0.501 * kneel
            - 0.253 * sleep,
        )
        @ Q(
            Y,
            0.103 * look
            + 0.179 * step
            + 0.429 * shake
            - 0.32 * load
            + 0.31 * bash
            - 0.277 * slump
            - 0.361 * hurt
            + 0.341 * sleep,
        ),
    )
    key(
        "Medicine",
        Q(
            X,
            -0.074 * breath
            - 0.225 * bob
            - 0.185 * load
            + 0.344 * rush
            - 0.618 * slump
            + 0.244 * rise
            + 0.36 * hurt
            - 0.274 * recoil
            + 0.217 * rear
            - 0.159 * settle
            - 0.427 * kneel
            - 0.336 * sleep,
        )
        @ Q(
            Y,
            0.196 * step
            - 0.243 * shake
            + 0.339 * load
            - 0.517 * bash
            + 0.27 * slump
            - 0.11 * rise
            + 0.315 * hurt
            + 0.157 * sleep,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.231 * breath
            + 0.206 * step
            - 0.411 * shake
            + 0.363 * bash
            + 0.151 * hurt
            + 0.318 * rear
            + 0.41 * sleep,
        )
        @ Q(X, 0.15 * step + 0.139 * load + 0.438 * bash - 0.154 * hurt + 0.28 * rear),
    )
    for i in range(len(teeth)):
        swing = (
            0.044 * breath
            + 0.188 * bob
            + 0.471 * shake
            + 0.327 * bash
            + 0.219 * slump
            + 0.432 * hurt
            + 0.266 * call
            - 0.192 * sleep
        )
        key(
            f"Tithe.{i}",
            Q(X, swing * sin(i + 5 * p)) @ Q(Y, swing * cos(i * 1.38 + 4 * p)),
        )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.146 * breath
                    + 0.193 * step
                    - 0.146 * look
                    + 0.117 * shake
                    + 0.293 * bash
                    + 0.467 * hurt
                    - 0.316 * rear
                    + 0.477 * sleep
                ),
            ),
        )
        key(f"Lid.{s}", shift=-Z * 0.033 * (blink + hurt + sleep))
    for n, (a, b, c, s, fore) in limbs.items():
        # A lateral pacing gait. Forefeet follow the hindfeet on their own side.
        g = (t + 0.083 * fore + 0.5 * (s > 0)) % 1
        v = min(1, g / 0.421)
        stride = (
            0.147
            * ((1 - 2 * ease(v)) if g < 0.421 else (2 * (g - 0.421) / 0.579 - 1))
            * (name == "Move")
        )
        lift = 0.159 * sin(pi * v) * (name == "Move")
        travel = (
            at(25, 38, 51, 64)
            if fore and s > 0
            else (
                at(38, 49, 64, 79)
                if fore
                else at(38, 51, 64, 79) if s > 0 else at(27, 38, 51, 64)
            )
        )
        lift += 0.176 * 4 * travel * (1 - travel)
        lift += (
            0.119 * hurt * (fore and s > 0)
            + 0.32 * rear * fore
            + 0.103 * kneel * (1 - kneel) * fore
        )
        d = 1.052 * travel if fore else 0.977 * travel
        foot = c + P(
            s * (0.093 * kneel + 0.043 * travel),
            stride + d - 0.084 * rear * fore - 0.276 * kneel * fore - 0.096 * sleep,
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), foot, P(s * 0.087, -1, 0)
        )
        key(n, turn.inverted() @ u, turn.inverted() @ slide)
        key(n + ".Shin", u.inverted() @ v)
        key(n + ".Pad", v.inverted() @ Q(X, 0.371 * lift))
    for i, p0 in enumerate(chips):
        k = i % 7
        u = max(0, min(1, (90 * t - 9 - k) / 15)) if name == "Attack" else 0
        label = f"Flake.{i}"
        size = 1 - at(19 + k, 24 + k, 68 + k, 78 + k)
        pos = p0 + P(
            (0.518 + 0.106 * sin(12 * i)) * u,
            (0.319 + 0.167 * cos(i * 3)) * u,
            0.143 * u - (p0.z - 0.117) * u * u,
        )
        key(
            label,
            Q(X, 4.33 * u * size if t < 0.56 else 0)
            @ Q(Y, k * 0.276 * u * size if t < 0.56 else 0),
            pos - p0 if u < 1 else V(),
        )
        b = rig.pose.bones[label]
        b.scale = (max(0.0001, size),) * 3
        b.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )


bake(rig, counts, pose)
