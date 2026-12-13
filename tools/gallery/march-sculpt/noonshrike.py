"""Noon Shrike · The minute the shadow held still.
blender -b -t 1 -P noonshrike.py -- /tmp/noon_shrike/model.glb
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
rng = random.Random(1619)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/noon_shrike.png"
h.front = scale = paint("Noon plumage", art)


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


arm = bpy.data.armatures.new("A loan of noon")
rig = h.rig = bpy.data.objects.new("Noon Shrike", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13


def P(x, d, z):
    return X * x + F * d + Z * z


wing = layer("Primary feathers", 0.653, 0.063)
chest = layer("Breast feathers", 0.769, 0.04)
rust = layer("Tawny mantle", 0.679, 0.049)
tail = layer("Rufous tail", 0.698, 0.057)
talon = layer("Scaly toes", 0.49, 0.11)
ivory = ink("Cream tips", (0.644, 0.451, 0.273), 0.774)
down = ink("Soft down", (0.419, 0.244, 0.128), 0.548)
ochre = ink("Feather spine", (0.24, 0.103, 0.041), 0.448)
umber = ink("Flight barbs", (0.087, 0.036, 0.012), 0.638)
mask = ink("Eye stripe", (0.013, 0.007, 0.005), 0.724)
iris = ink("Blood iris", (0.287, 0.039, 0.009), 0.193)
gilt = ink("Brass beak", (0.557, 0.241, 0.041), 0.234, 0.727)
wick = ink("Cutting edge", (0.854, 0.463, 0.107), 0.237, 0.583, 0.067)
blood = ink("Red shadow", (0.158, 0.001, 0.002), 0.869, 0.0, 0.314)
red = ink("Unstruck noon", (0.519, 0.004, 0.001), 0.744, 0.0, 0.492)
axis = P(0, -0.046, 1.243)
root.head = axis
root.tail = axis + Z * 0.172
face = P(0, 0.362, 1.549)
beak = face + P(0, 0.184, -0.037)
tip = face + P(0, 0.375, -0.114)
joint("Head", face, beak, "Root")
joint("Mandible", beak - Z * 0.017, tip, "Head")
joint("Point", tip, tip - Z * 0.034, "Head")
joint("Shadow", P(0, 0, 0.021), P(0, 0, 0.141), "Root")
limbs = {}
for s in sides:
    k = f".{s}"
    joint(
        "Lid" + k,
        face + P(s * 0.134, 0.111, 0.051),
        face + P(s * 0.165, 0.149, 0.039),
        "Head",
    )
    a, b, c = (
        P(s * 0.154, 0.079, 1.374),
        P(s * 0.486, -0.164, 1.487),
        P(s * 0.842, 0.092, 1.643),
    )
    limbs[s] = a, b, c
    joint("Wing" + k, a, b, "Root")
    joint("Elbow" + k, b, c, "Wing" + k)
    joint("Wrist" + k, c, c + P(s * 0.361, 0.043, 0.069), "Elbow" + k)
    for j in range(9):
        p = c + P(s * j * 0.033, 0.11 - j * 0.012, j * 0.007)
        joint(f"Primary.{s}.{j}", p, p + P(s * 0.197, -0.067, 0.038), "Wrist" + k)
    joint("Thigh" + k, P(0.112 * s, -0.057, 1.134), P(0.156 * s, -0.156, 0.91), "Root")
    joint(
        "Ankle" + k, P(0.156 * s, -0.156, 0.91), P(s * 0.198, 0.122, 0.842), "Thigh" + k
    )
    for i in range(4):
        p = P(s * 0.198, 0.122, 0.842)
        joint(f"Toe.{s}.{i}", p, p + P(s * 0.027, 0.027, -0.054), "Ankle" + k)
rump = P(0, -0.419, 1.031)
joint("Tail", rump, rump + P(0, -0.357, -0.193), "Root")
for i in range(-5, 6):
    p = rump + X * 0.013 * i
    joint(f"Fan.{i}", p, p + P(0.023 * i, -0.143, -0.043), "Tail")
h.sculpt()
body = group("Root")
skull = group("Head")
# The point and the disc stay on the floor as the shrike banks above.
w = group("Shadow")
p = P(0, 0, 0.021)
oval(p, X * 0.619, Y * 0.619, Z * 0.006, blood, w, 64, 8)
ring(p, X * 0.609, Y * 0.609, 0.006, w, red, 64, 4)
bead(p + Z * 0.006, 0.008, w, red)


# Each flight feather has an asymmetric, arched vane. The cuts in the
# trailing edge and the soft barbs trail the shaft on the downstroke.
def feather(a, b, n, r, w, m, patch, detail=False):
    d = b - a
    e = d.cross(n).normalized()
    n = e.cross(d).normalized()
    sweep = rf(-0.442, 0.573)
    phase = rf(0, 6)

    def vane(t, v):
        u = 2 * v - 1
        span = (sin(pi * (0.018 + 0.978 * t)) ** 0.369) * (0.643 + 0.371 * t)
        rag = 1 - 0.164 * (sin(43 * t + phase) ** 16) * abs(u) ** 4
        width = (u - 0.121 * abs(u)) * r * span * rag
        pos = (
            a
            + t * d
            + e * (width + r * sweep * sin(pi * t))
            + n * (r * (0.291 * sin(t * pi) - 0.25 * u * u * span))
        )
        return (
            pos,
            w,
            uv(patch[0] + t * patch[2] + u * 9, patch[1] + t * patch[3] + u * 7),
        )

    grid(18 if detail else 6, 6 if detail else 3, vane, m)
    if detail:
        tube(
            lambda t: vane(t, 0.5)[0] + n * 0.002,
            lambda t: 0.0046 * (1 - 0.924 * t),
            w,
            ochre,
            15,
            4,
        )
        for j in range(15):
            t = 0.110 + j * 0.049
            v = 0.018 if j % 2 else 0.984
            arc(
                [
                    vane(t, 0.501)[0],
                    vane(t + 0.051, (v + 0.5) / 2)[0] + n * 0.002,
                    vane(t + 0.131, v)[0],
                ],
                0.0011,
                w,
                umber if j % 5 else down,
                6,
                3,
            )


# Round keel, warm flanks and a white bib beneath the black mask.
def barrel(t, v):
    a = pi * t
    n = X * sin(v) + P(0, -0.491, 0.871) * cos(v)
    p = axis + P(0, 0.514, 0.29) * (-cos(a)) + n * sin(a) * (0.257 + 0.039 * sin(a * 2))
    return p, n


def torso(t, u):
    p, n = barrel(t, u * tau)
    return p, body, uv(283 + 29 * sin(u * tau), 353 - 83 * t - 36 * cos(u * tau))


grid(39, 37, torso, rust, True)
for i in range(471):
    t, v = rf(0.149, 0.961), rf(0, tau)
    p, n = barrel(t, v)
    pale = cos(v) < -0.429
    d = P(0.033 * sin(v), -0.142, -0.077) + n * 0.071
    feather(
        p - n * 0.009,
        p + d,
        n,
        rf(0.027, 0.059),
        body,
        chest if pale else rust,
        (292, 282, -31, 51) if pale else (258, 288, -71, 19),
    )
oval(face, X * 0.201, Y * 0.211, Z * 0.191, ochre, skull, 39, 29, uv(326, 234))
oval(
    face + P(0, 0.018, -0.093),
    X * 0.182,
    Y * 0.187,
    Z * 0.114,
    down,
    skull,
    29,
    17,
    uv(321, 286),
)
for s in sides:
    k = f".{s}"
    for i in range(46):
        a = rf(-0.029, 2.89)
        u = rf(-0.796, 1.28)
        n = P(s * sin(a) * cos(u), cos(a) * cos(u), sin(u))
        p = face + n * 0.186
        feather(
            p,
            p + P(0.017 * s, -0.132, -0.061) + n * 0.041,
            n,
            0.037,
            skull,
            chest if u < -0.14 else rust,
            (324, 284, -33, 14) if u < -0.14 else (359, 236, -44, -9),
        )
    # Follow the skull in short overlapping rows from the cere back
    # to the nape. White throat feathers stop at the lower mask line.
    for i in range(472):
        a = rf(0, pi)
        u = rf(0.161, 1.54) if i % 5 < 3 else rf(-1.446, -0.197)

        def scalp(a, u):
            return face + P(
                0.202 * sin(a) * cos(u) * s, 0.215 * cos(a) * cos(u), 0.197 * sin(u)
            )

        p = scalp(a, u)
        q = scalp(min(pi, a + rf(0.3, 0.56)), u + (0.19 if a < 1.332 else -0.164))
        n = (p - face).normalized()
        e = (q - face).normalized()
        m = rust if u > 0 else chest
        patch = (
            (rf(328, 367), rf(227, 244), -19, 3)
            if u > 0
            else (rf(303, 325), rf(276, 286), -22, 4)
        )
        feather(
            p - n * 0.007,
            q + e * rf(0.009, 0.021),
            n,
            rf(0.013, 0.028),
            skull,
            m,
            patch,
        )

    def stripe(t, v):
        a = 0.026 + 2.203 * t
        u = (v - 0.5) * 0.428 * sin(0.111 + 2.901 * t) ** 0.34 + 0.043 - 0.13 * t
        normal = P(s * sin(a) * cos(u), cos(a) * cos(u), sin(u))
        return (
            face + P(0.213 * normal.x, -0.223 * normal.y, 0.206 * normal.z),
            skull,
            (t, v),
        )

    grid(37, 11, stripe, mask, s > 0)
    for i in range(92):
        t = rf(0.142, 0.991)
        q = stripe(t, rf(0.043, 0.886))[0]
        n = (q - face).normalized()
        feather(
            q - n * 0.006,
            stripe(min(t + 0.097, 1), 0.413)[0] + n * 0.009,
            n,
            0.014,
            skull,
            mask,
            (0, 0, 0, 0),
        )
    for i in range(47):
        t = rf(0.173, 0.959)
        q = stripe(t, 1)[0]
        n = (q - face).normalized()
        feather(
            q + n * 0.003,
            q + P(0.022 * s, -0.064, 0.005) + n * 0.009,
            n,
            0.009,
            skull,
            ivory if i % 4 == 2 else down,
            (0, 0, 0, 0),
        )
    p = stripe(0.461, 0.499)[0]
    p = p.lerp(face, 0.076)
    n = (p - face).normalized()
    e = Z.cross(n).normalized()
    oval(p, e * 0.048, n * 0.025, Z * 0.044, mask, skull, 19, 12)
    oval(p + n * 0.018, e * 0.033, n * 0.019, Z * 0.032, iris, skull, 21, 14)
    oval(p + n * 0.024, e * 0.025, n * 0.02, Z * 0.024, black, skull, 22, 15)
    bead(p + n * 0.041 + Z * 0.009 - e * 0.009, 0.004, skull, sun)
    for j in sides:
        w = group("Lid" + k) if j == 1 else skull
        tube(
            lambda t: p
            + n * 0.027
            + e * 0.039 * cos(t * pi)
            + Z * 0.031 * j * sin(t * pi),
            lambda t: 0.003 + 0.003 * sin(t * pi),
            w,
            tar,
            18,
            5,
        )
    for i in range(36):
        t = rf(0.269, 0.966)
        q = stripe(t, 0.061)[0]
        n = (q - face).normalized()
        feather(
            q,
            q + P(0.013 * s, -0.071, -0.009) + n * 0.012,
            n,
            0.016,
            skull,
            mask,
            (0, 0, 0, 0),
        )
# Central forehead feathers sweep directly back from the brass cere,
# while the bib follows the underside of the chin to the breastbone.
plumage_state = rng.getstate()
for i in range(154):
    a = rf(-0.483, 0.483)
    upper = i % 3 != 0
    u = rf(0.162, 1.111) if upper else rf(-1.251, -0.206)

    def bridge_down(t):
        v = u + t * (0.389 if upper else -0.427)
        return P(sin(a) * cos(v), cos(a) * cos(v), sin(v))

    p = face + bridge_down(0) * 0.204
    q = face + bridge_down(1) * 0.223
    feather(
        p,
        q,
        bridge_down(0),
        rf(0.014, 0.023),
        skull,
        rust if upper else chest,
        (
            (rf(311, 353), rf(229, 244), -14, 2)
            if upper
            else (rf(307, 322), rf(277, 287), -15, 4)
        ),
    )
rng.setstate(plumage_state)
# Hooked maxilla in two tones of brass, a dark cutting seam and two
# recessed nostrils beneath the folded ribbon edge.
bill = [
    (0.151, 0.014, 0.099, 0.034),
    (0.196, 0.007, 0.079, 0.048),
    (0.257, -0.008, 0.053, 0.037),
    (0.324, -0.033, 0.033, 0.024),
    (0.363, -0.074, 0.011, 0.017),
    (0.375, -0.114, 0.001, 0.002),
]


def bridge(t, a):
    d, z, r, b = profile(bill, t)
    return face + P(r * sin(a), d, z + b * cos(a))


grid(37, 31, lambda t, v: (bridge(t, tau * v), skull, (t, v)), gilt, True)
bead(tip, 0.002, group("Point"), wick)
for s in sides:
    p = bridge(0.293, 1.21 * s)
    n = (X * s + Z * 0.479 + F * 0.427).normalized()
    e = Z.cross(n).normalized()
    oval(p, e * 0.018, n * 0.007, Z * 0.009, bronze, skull, 13, 9)
    oval(p + n * 0.004, e * 0.013, n * 0.006, Z * 0.006, black, skull, 13, 7)
    tube(
        lambda t: bridge(t, 2.239 * s),
        lambda t: 0.006 * (1 - 0.971 * t),
        skull,
        wick,
        27,
        5,
    )
    tube(
        lambda t: bridge(t * 0.847, 2.53 * s) - Z * 0.003,
        lambda t: 0.006 * (1 - 0.931 * t),
        skull,
        black,
        23,
        5,
    )
tube(lambda t: bridge(t, 0.061), lambda t: 0.004 * (1 - 0.937 * t), skull, wick, 27, 4)


def lower(t, v):
    radius = 0.072 * (1 - 0.957 * t)
    return (
        face
        + P(
            radius * sin(tau * v),
            0.165 + 0.182 * t,
            -0.057 - 0.014 * t + 0.022 * cos(tau * v) * (1 - 0.846 * t),
        ),
        group("Mandible"),
        (t, v),
    )


grid(23, 18, lower, brass, True)
# Nine primaries per wrist, separate secondaries and three courses of
# overlapping coverts for the exposed underside of the soaring wing.
for s, (a, b, c) in limbs.items():
    k = f".{s}"
    upper, lower_w, wrist = map(group, ("Wing" + k, "Elbow" + k, "Wrist" + k))
    for start, finish, w in ((a, b, upper), (b, c, lower_w)):
        tube(
            lambda t: start.lerp(finish, t),
            lambda t: 0.116 - 0.051 * t,
            w,
            rust,
            19,
            14,
            lambda t, v: uv(213 + 18 * sin(tau * v), 246 - 49 * t),
        )
        oval(finish, X * 0.092, Y * 0.107, Z * 0.081, rust, w, 16, 11, uv(193, 186))
    # The leading edge has two courses of short, swept coverts,
    # including those wrapping under the elbow on the return stroke.
    for j in range(265):
        u = rf(0.018, 0.992)
        segment = upper if u < 0.5 else lower_w
        q = a.lerp(b, 2 * u) if u < 0.5 else b.lerp(c, 2 * u - 1)
        d = (b - a if u < 0.5 else c - b).normalized()
        n = (F - F.dot(d) * d).normalized()
        n = Q(d, rf(-1.661, 1.539)) @ n
        p = q + n * (0.111 - 0.051 * ((2 * u) % 1))
        feather(
            p - 0.005 * n,
            p + 0.139 * d + n * 0.014 + Y * 0.037,
            n,
            0.033,
            segment,
            rust,
            (rf(183, 204), rf(184, 242), -26, 14),
        )
    for j in range(9):
        u = j / 8
        start = c + P(s * j * 0.033, 0.11 - j * 0.012, j * 0.007)
        end = P(
            s * (1.691 - 0.314 * u * u),
            0.348 - 0.924 * u,
            2.187 - 0.611 * u + 0.143 * sin(pi * u),
        )
        feather(
            start,
            end,
            Z,
            0.101,
            group(f"Primary.{s}.{j}"),
            wing,
            (155, 124, -93, 48),
            True,
        )
    for j in range(14):
        u = j / 13
        q = a.lerp(b, 2 * u) if u <= 0.5 else b.lerp(c, 2 * u - 1)
        end = P(
            s * (0.261 + 1.136 * u),
            -0.47 - 0.34 * sin(u * pi * 0.88),
            1.227 + 0.408 * u,
        )
        w = upper if u <= 0.5 else lower_w
        feather(q, end, Z, 0.108, w, wing, (185, 214, -98, 41), True)
    for j in range(3):
        for i in range(29):
            u = i / 28
            w = upper if u < 0.333 else lower_w if u < 0.667 else wrist
            q = path([a, b, c, c + P(s * 0.31, 0.089, 0.143)], u)
            d = P(s * (0.132 + 0.121 * u), -0.383 + 0.132 * u, 0.029)
            for sign in sides:
                p = q + Z * sign * (0.074 + 0.009 * j) + F * (0.036 * j - 0.033)
                feather(
                    p,
                    p + d * (1.18 - 0.306 * j) + P(0.024 * s, 0, -0.063 * sign),
                    Z * sign,
                    0.078,
                    w,
                    rust,
                    (206, 194, -58, 25),
                )
    for i in range(42):
        u = rf(0.017, 0.93)
        q = path([a, b, c, c + P(s * 0.31, 0.089, 0.143)], u) + P(0, 0.064, 0.043)
        w = upper if u < 0.333 else lower_w if u < 0.667 else wrist
        feather(
            q, q + P(s * 0.114, -0.093, 0.043), Z, 0.042, w, rust, (196, 178, 10, 31)
        )
# Long notched fan. The outer rectrices open first before impact.
for i in range(-5, 6):
    p = rump + X * 0.013 * i
    q = p + P(i * 0.083, -0.991 + 0.015 * i * i, -0.641 + 0.008 * i * i)
    feather(
        p,
        q,
        P(0, -0.487, 0.874),
        0.111,
        group(f"Fan.{i}"),
        tail,
        (157, 451, 8 * i, 153),
        True,
    )
for i in range(53):
    p = rump + P(rf(-0.105, 0.105), rf(0.037, 0.18), rf(-0.041, 0.073))
    feather(
        p,
        p + P(rf(-0.129, 0.129), -0.391, -0.204),
        Z,
        0.057,
        group("Tail"),
        rust,
        (191, 409, -42, 83),
    )
# Scaled legs and articulated perching toes, with a single rear hallux.
for s in sides:
    k = f".{s}"
    a, b, c = (
        P(0.112 * s, -0.057, 1.134),
        P(0.156 * s, -0.156, 0.91),
        P(s * 0.198, 0.122, 0.842),
    )
    w = group("Thigh" + k)
    tube(
        lambda t: a.lerp(b, t),
        lambda t: 0.106 - 0.058 * t,
        w,
        chest,
        18,
        15,
        lambda t, v: uv(229 + 12 * sin(tau * v), 331 + 59 * t),
    )
    for j in range(49):
        v = rf(0, tau)
        n = X * sin(v) + Y * cos(v)
        t = rf(0.039, 0.829)
        p = a.lerp(b, t) + n * (0.089 - 0.059 * t)
        feather(p, p + n * 0.043 - Z * 0.121, n, 0.029, w, chest, (221, 339, 4, 41))
    w = group("Ankle" + k)
    tube(
        lambda t: b.lerp(c, t),
        0.024,
        w,
        talon,
        21,
        10,
        lambda t, v: uv(259 + 8 * v, 389 + 5 * t),
    )
    for j in range(13):
        p = b.lerp(c, j / 13)
        ring(p, X * 0.025, Z * 0.024, 0.003, w, brass, 10, 4)
    bead(c, 0.036, w, bronze)
    for i in range(4):
        w = group(f"Toe.{s}.{i}")
        d = (
            P(s * 0.074 * (i - 1), 0.126 - 0.031 * abs(i - 1), -0.066)
            if i < 3
            else P(-s * 0.036, -0.107, -0.035)
        )
        q = c + d
        tube(
            lambda t: c + t * d + Z * 0.02 * sin(pi * t),
            lambda t: 0.017 - 0.004 * t,
            w,
            brass,
            13,
            7,
        )
        for j in range(5):
            t = (j + 1) / 6
            bead(c + t * d + Z * 0.021 * sin(pi * t), 0.017, w, bronze, 8)
        tube(
            lambda t: q
            + Z * (-0.078 * t - 0.018 * sin(t * pi))
            + d * 0.407 * sin(3.641 * t),
            lambda t: 0.017 * (1 - 0.974 * t * t),
            w,
            tar,
            16,
            7,
        )
h.finish("Borrowed midday")
counts = (100, 32, 80, 24, 90, 74)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 80 for v in args))

    idle = name == "Idle"
    flying = name == "Move"

    look = beat("Idle", 0.19, 0.29, 0.526, 0.644)
    blink = beat("Idle", 0.226, 0.247, 0.266, 0.292) + beat(
        "Idle", 0.691, 0.724, 0.739, 0.762
    )
    hold = at(0, 14, 48, 73)
    small = at(14, 24, 43, 62)
    gather = at(3, 19, 24, 33)
    fan = at(23, 34, 38, 47)
    soar = at(9, 24, 27, 39)
    dive = at(26, 39, 44, 64)
    stone = at(39, 43, 43, 50)
    bank = at(46, 55, 59, 74)
    hurt = beat("Hit", 0.011, 0.228, 0.287, 0.748)
    recoil = beat("Hit", 0.214, 0.583, 0.611, 0.951)
    dance = beat("Victory", 0.031, 0.316, 0.61, 0.966)
    sing = beat("Victory", 0.247, 0.401, 0.563, 0.719)
    land = beat("Yield", 0.086, 0.657)
    tuck = beat("Yield", 0.444, 0.976)
    # Stroke, recovery and the moment of stillness at the top of the dive.
    cycle = (
        p
        * {"Idle": 5, "Move": 2, "Attack": 4, "Hit": 1, "Victory": 5, "Yield": 3}[name]
    )
    flap = sin(cycle) * (1 - dive) * (1 - land) * (0.68 if idle else 1)
    lag = (sin(cycle - 0.926) - sin(-0.926)) * (1 - dive) * (1 - land)
    yaw = (
        0.077 * sin(p) * idle
        + 0.114 * sin(p) * flying
        - 0.207 * soar
        + 0.273 * bank
        + 0.154 * hurt
        - 0.269 * dance
        + 0.151 * land
    )
    roll = (
        0.092 * sin(p * 2) * idle
        + 0.183 * sin(p) * flying
        - 0.234 * soar
        + 0.421 * bank
        + 0.267 * hurt
        - 0.106 * recoil
        - 0.137 * dance
        + 0.311 * tuck
    )
    pitch = (
        0.048 * flap
        + 0.291 * flying
        - 0.223 * gather
        + 0.951 * dive
        + 0.361 * stone
        - 0.291 * bank
        - 0.241 * hurt
        + 0.109 * recoil
        - 0.161 * dance
        - 0.061 * land
        + 0.263 * tuck
    )
    turn = Q(Z, yaw) @ Q(Y, roll) @ Q(X, pitch)
    head = Q(
        Z,
        0.441 * look
        + 0.069 * sin(p) * flying
        + 0.119 * gather
        - 0.122 * bank
        - 0.281 * hurt
        + 0.269 * sing
        - 0.241 * tuck,
    ) @ Q(
        X,
        -0.064 * flap
        - 0.201 * flying
        + 0.133 * look
        + 0.351 * gather
        - 0.123 * bank
        + 0.274 * recoil
        - 0.223 * sing
        + 0.468 * tuck,
    )
    shift = P(
        0.09 * sin(p) * idle
        + 0.136 * sin(p) * flying
        - 0.182 * soar
        + 0.366 * bank
        - 0.136 * hurt
        + 0.094 * dance,
        0.079 * look
        - 0.286 * soar
        + 0.569 * bank
        - 0.22 * hurt
        + 0.071 * recoil
        + 0.171 * dance,
        0.069 * flap
        + 0.067 * sin(p) * idle
        + 0.476 * soar
        - 0.094 * flying
        - 0.137 * bank
        - 0.189 * hurt
        - 0.084 * recoil
        + 0.237 * dance
        - 0.451 * land,
    )
    # Resolve the beak against the exact contracted disc. It crosses chest
    # height first, then skims the stone and rolls out over the right wing.
    aim = P(0, 1.87, 0.84 - 0.782 * stone)
    strike = aim - axis - turn @ (face - axis + head @ (tip - face))
    shift = shift.lerp(strike, dive)
    key("Root", turn, shift)
    key("Head", head)
    key(
        "Mandible",
        Q(
            X,
            0.082 * flap
            + 0.201 * look
            + 0.144 * gather
            + 0.294 * hurt
            + 0.479 * sing
            + 0.143 * land,
        ),
    )
    key("Point")
    shadow = rig.pose.bones["Shadow"]
    mark = P(0, 0, 0.021)
    key(
        "Shadow",
        turn.inverted(),
        turn.inverted() @ (mark + F * (1.87 * hold) - axis - shift) - (mark - axis),
    )
    shadow.scale = (1 - 0.924 * small,) * 3
    shadow.keyframe_insert(
        "scale",
        frame=round(
            t
            * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
        ),
    )
    key(
        "Tail",
        Q(
            X,
            -0.111 * flap
            - 0.087 * look
            + 0.314 * flying
            - 0.121 * gather
            + 0.069 * dive
            + 0.143 * bank
            + 0.274 * hurt
            - 0.161 * dance
            + 0.514 * land
            + 0.147 * tuck,
        )
        @ Q(Z, -0.123 * roll + 0.071 * flap - 0.173 * recoil),
    )
    for i in range(-5, 6):
        spread = at(23 + (5 - abs(i)), 32 + (5 - abs(i)), 38, 48)
        key(
            f"Fan.{i}",
            Q(
                Z,
                i
                * 0.109
                * (
                    0.303 * look
                    + spread
                    + 0.41 * hurt
                    + 0.65 * sing
                    - 0.33 * flying
                    - 0.524 * tuck
                ),
            )
            @ Q(X, 0.041 * flap + 0.041 * spread * abs(i)),
        )
    for s in sides:
        k = f".{s}"
        key("Lid" + k, shift=-Z * 0.043 * (blink + hurt + tuck))
        sweep = (
            0.176 * flying
            + 0.192 * gather
            + 0.664 * dive
            - 0.211 * bank
            + 0.241 * hurt
            + 0.479 * land
        )
        lift = (
            0.891 * flap
            + 0.117 * gather
            + 0.124 * fan
            - 0.122 * dive
            + 0.191 * bank
            - 0.519 * hurt
            + 0.192 * dance
            + 0.241 * land
        )
        key("Wing" + k, Q(Z, s * sweep) @ Q(Y, -s * (lift + 0.093 * roll * s)))
        key(
            "Elbow" + k,
            Q(
                Y,
                -s
                * (
                    0.187 * lag
                    - 0.178 * flap
                    + 0.183 * fan
                    - 0.212 * dive
                    + 0.182 * recoil
                    - 0.064 * land
                ),
            )
            @ Q(Z, -s * (0.113 * flap + 0.196 * gather + 0.364 * dive + 0.266 * tuck)),
        )
        key(
            "Wrist" + k,
            Q(
                Z,
                s
                * (
                    0.156 * flap
                    + 0.243 * flying
                    - 0.147 * fan
                    + 0.748 * dive
                    + 0.357 * hurt
                    + 0.952 * land
                ),
            )
            @ Q(Y, s * (0.216 * lag - 0.037 * flap + 0.081 * dive + 0.146 * land)),
        )
        for j in range(9):
            key(
                f"Primary.{s}.{j}",
                Q(
                    Z,
                    s
                    * (j - 4)
                    * 0.027
                    * (
                        0.482 * flap
                        + 0.373 * fan
                        - 0.53 * dive
                        + 0.418 * sing
                        - 0.391 * land
                    ),
                )
                @ Q(Y, s * 0.061 * (j / 8) * lag),
            )
        key(
            "Thigh" + k,
            Q(
                X,
                0.246 * flap
                + 0.763 * flying
                + 0.213 * look
                + 0.853 * dive
                + 0.341 * hurt
                - 0.292 * sing
                + 0.187 * tuck,
            ),
        )
        key(
            "Ankle" + k,
            Q(
                X,
                0.102 * flap
                + 0.223 * flying
                + 0.201 * gather
                + 0.336 * dive
                - 0.151 * recoil
                + 0.254 * land,
            ),
        )
        for i in range(4):
            key(
                f"Toe.{s}.{i}",
                Q(
                    X,
                    (-1 if i == 3 else 1)
                    * (
                        0.13 * flap
                        + 0.437 * flying
                        + 0.33 * dive
                        + 0.291 * hurt
                        - 0.184 * sing
                        + 0.143 * tuck
                    ),
                ),
            )


bake(rig, counts, pose)
