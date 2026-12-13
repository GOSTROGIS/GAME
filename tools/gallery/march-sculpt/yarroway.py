"""Hobb Yarroway · Second boundary stone.
blender -b -t 1 -P yarroway.py -- /tmp/hobb_yarroway/model.glb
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
rng = random.Random(6109)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/pelt_court/hobb_yarroway.png"
h.front = scale = paint("Diver oilskin", art)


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


arm = bpy.data.armatures.new("Bellows diver")
rig = h.rig = bpy.data.objects.new("Hobb Yarroway", arm)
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


def velvet(line, r, w, m, u, v, n=17, k=9):
    tube(lambda t: path(line, t), r, w, m, n, k, patch(u, v, 19, 22))


from harbor_mesh import mix

axis = P(0, 0, 0.93)
neck = P(0, 0.018, 1.493)
head = P(0, 0.091, 1.886)
joint("Chest", axis, neck, "Root")
joint("Neck", neck, head, "Chest")
joint("Head", head, head + F * 0.15, "Neck")
joint("Bill", head + P(0, 0.102, -0.03), head + P(0, 0.371, -0.123), "Head")
arms = {}
legs = {}
for s in sides:
    joint(
        f"Plume.{s}",
        head + P(0.115 * s, 0, 0.055),
        head + P(0.196 * s, -0.12, 0.188),
        "Head",
    )
    a = P(0.26 * s, 0, 1.416)
    k = P(0.372 * s, 0.103, 1.1 if s < 0 else 1.141)
    g = P(-0.197, 0.351, 1.022) if s < 0 else P(0.233, 0.395, 1.384)
    c = g + P(0.076 * s, -0.071, -0.026 if s > 0 else 0.062)
    arms[s] = (a, k, c, g)
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, g, f"Forearm.{s}")
    a = P(0.128 * s, 0, 0.863)
    k = P(0.149 * s, -0.076, 0.368)
    b = P(0.181 * s, 0.037 - 0.049 * s, 0.079)
    legs[s] = (a, k, b)
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, b, f"Thigh.{s}")
    joint(f"Foot.{s}", b, b + F * 0.169, f"Shin.{s}")
    joint(f"Skirt.{s}", P(0.159 * s, 0, 0.985), P(0.188 * s, -0.037, 0.723), "Chest")
grip = arms[1][-1]
joint("Hose", grip, grip - Z * 0.293, "Hand.1")
for i in range(10):
    joint(f"Foam.{i}", grip - Z * 0.306, grip - Z * 0.336, "Hose")
h.sculpt()
russet = ink("Copper cheek", (0.201, 0.058, 0.012))
pale = ink("Quill white", (0.462, 0.332, 0.208))
iris = ink("Diver eye", (0.361, 0.053, 0.004), 0.24, 0.04, 0.27)
down = ink("Velvet rim", (0.032, 0.016, 0.011))
tarnish = layer("Hammered weights", 0.43, 0.46)
sleeve = layer("Linen", 0.91, 0)
feathers = layer("Grebe plumage", 0.74, 0)
hide = layer("Oiled hide", 0.47, 0)
cord = layer("Hemp", 0.87, 0)
foam = ink("Air bubbles", (0.262, 0.396, 0.374), 0.16, 0.25, 0.256, 0.78)


def vane(p, d, span, r, w, shade, bend=0):
    # Two banks of barbs meet along a raised, curving shaft.
    side = span.normalized()
    normal = d.cross(side).normalized()
    phase = rf(0, tau)

    def spine(t):
        return p + t * d + normal * bend * t * t

    def barbs(t, u):
        v = 2 * u - 1
        breadth = (
            r
            * (0.016 + sin(pi * t) ** 0.67 * (0.76 + 0.46 * t))
            * (1 + 0.063 * sin(47 * t + phase + 3 * abs(v)))
        )
        return (
            spine(t)
            + side * v * breadth
            + normal * breadth * (0.32 - 0.36 * v * v)
            + d * 0.098 * abs(v) * sin(pi * t),
            w,
            uv(shade[0] + v * 6, shade[1] + t * 13),
        )

    grid(11, 4, barbs, feathers)
    if r > 0.012:
        tube(spine, lambda t: 0.00154 * (1 - 0.91 * t), w, down, 8, 4)


H = group("Head")
loft(
    head,
    [
        (-0.115, -0.052, 0.018, 0.036),
        (-0.084, -0.031, 0.111, 0.124),
        (-0.043, 0, 0.14, 0.158),
        (0.019, 0, 0.151, 0.167),
        (0.063, -0.014, 0.128, 0.129),
        (0.102, -0.032, 0.074, 0.076),
        (0.119, -0.036, 0.003, 0.011),
    ],
    H,
    feathers,
    (235, 74, 23, 34),
    26,
    42,
    0.013,
)
# Ivory throat, tapering dark cap and layered auricular fans.
loft(
    head,
    [
        (0.018, -0.016, 0.152, 0.169),
        (0.056, -0.009, 0.149, 0.159),
        (0.101, -0.027, 0.126, 0.12),
        (0.132, -0.043, 0.073, 0.081),
        (0.146, -0.048, 0.005, 0.009),
    ],
    H,
    feathers,
    (245, 43, 28, 19),
    16,
    42,
    0.018,
)
for s in sides:
    for j in range(5):
        for i in range(20):
            a = (i + rf(-0.3, 0.3)) / 19
            p = head + P(
                s * (0.099 + 0.018 * sin(pi * a)), 0.039 - 0.032 * j, 0.064 - 0.128 * a
            )
            d = P(
                s * (0.047 + 0.046 * sin(pi * a)),
                -0.091 - 0.024 * j,
                0.036 - 0.188 * a + rf(-0.033, 0.018),
            ) + Z * rf(-0.02, 0.014)
            color = [(205, 66), (199, 78), (189, 78), (187, 91), (183, 100)][j]
            vane(p, d, Z + X * s * (a - 0.31), rf(0.013, 0.025), H, color, 0.011 * s)
    w = group(f"Plume.{s}")
    for i in range(28):
        u = i / 27
        p = head + P(s * rf(0.038, 0.105), rf(-0.084, 0.016), 0.081)
        vane(
            p,
            P(s * rf(0.039, 0.15), -0.074 - 0.109 * u, rf(0.083, 0.159) - 0.034 * u),
            X + Z * 0.34 * s,
            rf(0.009, 0.021),
            w,
            (231, 31),
            -0.043,
        )
    eye = head + P(0.096 * s, 0.115, 0.011)
    D = P(0.65 * s, 0.757, 0)
    U = P(0.757 * s, -0.65, 0)
    oval(eye, U * 0.037, D * 0.024, Z * 0.029, black, H, 24, 12)
    oval(eye + D * 0.017, U * 0.019, D * 0.009, Z * 0.018, iris, H, 22, 14)
    bead(eye + D * 0.026, 0.0101, H, black, 16)
    bead(eye + D * 0.034 + Z * 0.004 + U * 0.003, 0.0034, H, sun)
    for l in (-1, 1):
        arc(
            [
                eye - U * 0.041 + D * 0.008 - Z * 0.012,
                eye + D * 0.022 + Z * l * 0.021,
                eye + U * 0.04 + Z * 0.014,
            ],
            0.0048,
            H,
            down,
        )
    velvet(
        [
            eye - U * 0.029 + Z * 0.017,
            eye + D * 0.016 + Z * 0.029,
            eye + U * 0.044 + Z * 0.041,
            head + P(0.139 * s, -0.031, 0.057),
        ],
        0.012,
        H,
        feathers,
        258,
        61,
    )
    for i in range(25):
        t = i / 24
        vane(
            eye - Z * (0.026 + 0.043 * t) - U * 0.012,
            P(0.071 * s, -0.12, -0.019 - 0.054 * t + rf(-0.024, 0.009)),
            Z,
            0.011,
            H,
            (237, 74),
        )
for l in (-1, 1):
    w = H if l == 1 else group("Bill")

    def beak(t, v):
        a = tau * v
        return (
            head
            + P(
                0.055 * (1 - t) ** 1.22 * sin(a),
                0.114 + 0.279 * t,
                -0.02 - 0.104 * t + l * (0.004 + 0.026 * (1 + cos(a)) * (1 - t) ** 1.4),
            ),
            w,
            uv(265 + 35 * t, 92 + 5 * cos(a)),
        )

    grid(29, 22, beak, hide)
    for s in sides:
        arc(
            [
                head + P(s * 0.059, 0.133, -0.029),
                head + P(s * 0.023, 0.272, -0.077),
                head + P(0, 0.393, -0.124),
            ],
            lambda t: 0.0041 * (1 - 0.85 * t),
            w,
            pale,
        )
for s in sides:
    oval(
        head + P(0.042 * s, 0.184, -0.023),
        P(0.005, 0, 0),
        P(0, 0.034, -0.013),
        Z * 0.005,
        black,
        H,
    )
for i in range(53):
    t = i / 52 - 0.5
    p = head + P(0.173 * t, 0.151 - 0.076 * abs(t), 0.048 + 0.032 * abs(t))
    vane(
        p,
        P(0.078 * t, -0.149, 0.096 + rf(-0.008, 0.016)),
        X,
        0.011,
        H,
        (239, 36),
        0.019,
    )
for s in sides:
    for i in range(52):
        u = rf(0, 1)
        vane(
            head + P(0.131 * s, rf(-0.12, 0.053), 0.026 - 0.092 * u),
            P(s * rf(0.059, 0.129), rf(-0.155, -0.045), -0.039 - 0.116 * u),
            Z,
            0.009,
            H,
            (202, 82),
        )
C = group("Chest")


def throat(t):
    return mix("Neck", "Head", ease((t - 0.58) * 2.45))


loft(
    neck,
    [
        (-0.156, -0.064, 0.176, 0.15),
        (0, 0, 0.121, 0.131),
        (0.142, 0.016, 0.092, 0.096),
        (0.286, 0.045, 0.081, 0.094),
        (0.403, 0.068, 0.091, 0.109),
    ],
    throat,
    sleeve,
    (242, 132, 34, 64),
    30,
    42,
    0.041,
)
for j in range(6):
    for i in range(31):
        a = tau * (i + rf(-0.35, 0.35)) / 31
        z = 0.049 + j * 0.057
        v = P(sin(a), cos(a), 0)
        vane(
            neck + Z * z + F * z * 0.16 + v * (0.097 - z * 0.063),
            v * rf(0.019, 0.048) - Z * rf(0.076, 0.132),
            Z.cross(v),
            0.016,
            throat((z + 0.15) / 0.56),
            (244, 119) if cos(a) > 0.22 else (213, 108),
        )
# Weighted oilskin, overlapping split skirts, creased waist and linen placket.
rows = [
    (-0.21, -0.046, 0.195, 0.161),
    (-0.064, -0.023, 0.228, 0.181),
    (0.043, 0, 0.221, 0.179),
    (0.103, 0, 0.217, 0.171),
    (0.14, 0.007, 0.24, 0.186),
    (0.176, 0, 0.223, 0.178),
    (0.249, 0.019, 0.254, 0.196),
    (0.357, 0.011, 0.28, 0.201),
    (0.448, 0, 0.292, 0.177),
    (0.502, -0.01, 0.274, 0.148),
    (0.539, -0.014, 0.195, 0.138),
    (0.568, 0, 0.106, 0.102),
]
loft(axis, rows, C, scale, (216, 232, 49, 137), 48, 64, 0.022)
for s in sides:

    def panel(t, v):
        a = (0.22 + 0.19 * t**4) + v * (3.01 - 0.17 * t**4)
        d = P(s * sin(a), cos(a), 0)
        return (
            axis
            + P(0, -0.024, 0.054 - 0.267 * t + 0.037 * t * sin(3 * a))
            + d
            * (
                0.197 + 0.091 * t + 0.032 * abs(sin(a)) + 0.014 * sin(9 * a + 2 * t) * t
            ),
            group(f"Skirt.{s}"),
            uv(161 + v * 49, 367 + 63 * t),
        )

    grid(18, 35, panel, scale, s < 0)
    for t in (0.917, 0.99):
        tube(lambda v: panel(t, v)[0], 0.004, group(f"Skirt.{s}"), bronze, 48)
    velvet(
        [
            P(0.119 * s, -0.104, 1.553),
            P(0.151 * s, 0.067, 1.542),
            P(0.14 * s, 0.152, 1.468),
            P(0.014 * s, 0.22, 1.316),
        ],
        0.035,
        C,
        scale,
        201,
        165,
    )
    arc(
        [
            P(0.181 * s, 0.094, 1.519),
            P(0.141 * s, 0.185, 1.458),
            P(0.014 * s, 0.237, 1.315),
        ],
        0.005,
        C,
        bronze,
    )
    ring(P(0.261 * s, 0.008, 1.374), Y * 0.151, Z * 0.147, 0.015, C, hide)
for i in range(4):
    p = P(0.017, 0.217 - 0.009 * i, 1.32 - 0.077 * i)
    velvet([p - X * 0.068, p + F * 0.013, p + X * 0.063], 0.014, C, hide, 241, 226)
    bead(p + F * 0.024, 0.016, C, bronze)
    bead(p + F * 0.039, 0.007, C, brass)
    ring(p + X * 0.033 + F * 0.024, X * 0.018, Z * 0.023, 0.004, C, bronze)
for j in range(3):
    for i in range(3):

        def rope(t):
            a = t * tau
            b = 3 * tau * i / 9 + 32 * a
            return P(
                (0.259 + 0.006 * cos(b)) * sin(a),
                (0.211 + 0.006 * cos(b)) * cos(a),
                1.043 + 0.006 * sin(b) - j * 0.021 - 0.029 * sin(a + 0.58 * j),
            )

        tube(rope, 0.007, C, cord, 354, 6, patch(245, 345))
for i in range(3):
    velvet(
        [
            P(0.061, 0.196, 1.04),
            P(0.081, 0.239, 1.018),
            P(0.111, 0.213, 0.869),
            P(0.091 + i * 0.023, 0.235, 0.791 - 0.087 * i),
        ],
        0.012,
        C,
        cord,
        249,
        356,
    )
    for j in range(12):
        arc(
            [
                P(0.091 + i * 0.023, 0.235, 0.791 - 0.087 * i),
                P(
                    0.091 + i * 0.023 + rf(-0.02, 0.02),
                    0.235 + rf(-0.022, 0.02),
                    0.724 - 0.087 * i + rf(-0.02, 0.021),
                ),
            ],
            0.0028,
            C,
            bronze,
        )
velvet(
    [
        P(-0.252, 0.151, 0.956),
        P(-0.117, 0.201, 1.122),
        P(0.022, 0.197, 1.301),
        P(0.208, 0.132, 1.463),
        P(0.214, -0.066, 1.465),
        P(0.111, -0.179, 1.329),
        P(-0.109, -0.197, 1.141),
        P(-0.252, -0.112, 0.962),
        P(-0.269, 0.057, 0.959),
        P(-0.252, 0.151, 0.956),
    ],
    0.032,
    C,
    hide,
    226,
    318,
    62,
)
ring(P(-0.111, 0.237, 1.132), P(0.027, 0, -0.022), P(0.024, 0, 0.034), 0.005, C, brass)
# Close-packed flank feathers and a short upright brush tail.
ellipse(
    P(0, -0.109, 0.725), 0.235, 0.246, 0.306, group("Root"), feathers, 206, 512, 26, 20
)
for i in range(91):
    t = rf(-1, 1)
    vane(
        P(0.16 * t, -0.185, 0.719),
        P(0.065 * t, rf(-0.335, -0.236), rf(0.014, 0.193)),
        X,
        0.046,
        group("Root"),
        (164, 491),
        -0.035,
    )
for s, (a, k, b) in legs.items():
    w = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    velvet(
        [a, a.lerp(k, 0.38), a.lerp(k, 0.74), k],
        lambda t: 0.061 + 0.103 * sin(pi * (t**0.69)),
        w,
        feathers,
        174,
        498,
        22,
        24,
    )
    for j in range(8):
        for i in range(25):
            ang = tau * (i + rf(-0.42, 0.42)) / 25
            t = 0.045 + 0.097 * j
            out = P(sin(ang), cos(ang), 0)
            base = a.lerp(k, t) + out * (0.055 + 0.099 * sin(pi * (t**0.69)))
            vane(
                base,
                (k - a) * rf(0.201, 0.378) + out * (0.053 - 0.083 * t),
                out.cross(Z),
                rf(0.019, 0.043),
                w,
                (174, 523) if cos(ang) > 0.64 else (144, 481),
            )
    velvet(
        [k, k.lerp(b, 0.43), b],
        lambda t: 0.027 + 0.025 * (2 * t - 1) ** 4,
        shin,
        hide,
        155,
        621,
        16,
        16,
    )
    for i in range(18):
        t = i / 18
        ring(
            k.lerp(b, t),
            X * (0.027 + 0.024 * (2 * t - 1) ** 4),
            Y * (0.028 + 0.024 * (2 * t - 1) ** 4),
            0.0035,
            shin,
            down,
            12,
            4,
        )
    ellipse(b, 0.052, 0.066, 0.041, foot, hide, 149, 683)
    toes = []
    for i in range(-1, 2):
        tip = b + P(0.143 * i + 0.058 * s, 0.276 - 0.091 * abs(i), -0.068)

        def toe(t):
            return b.lerp(tip, t) - Z * (0.023 * sin(pi * t))

        toes.append([toe(t / 14) for t in range(15)])
        tube(
            toe,
            lambda t: 0.025 - 0.015 * t + 0.002 * sin(37 * t),
            foot,
            hide,
            32,
            10,
            patch(153, 688),
        )
        arc(
            [
                tip - F * 0.014,
                tip + P(0.009 * i, 0.03, -0.005),
                tip + P(0.015 * i, 0.044, -0.009),
            ],
            lambda t: 0.011 * (1 - 0.972 * t),
            foot,
            black,
        )
        for j in range(9):
            bead(toe((j + 0.5) / 10) + Z * (0.021 - 0.0015 * j), 0.009, foot, down)
    for i in range(2):

        def web(t, v):
            u = t * (1 - 0.206 * sin(pi * v))
            p = path(toes[i], u).lerp(path(toes[i + 1], u), v)
            p.z = max(
                0.00021, p.z - 0.046 * sin(pi * v) * t**0.62 - 0.003 * sin(22 * v) * t
            )
            return p, foot, uv(133 + 26 * v, 712 + 11 * t)

        grid(24, 21, web, hide)
        tube(lambda v: web(1, v)[0] + Z * 0.004, 0.0041, foot, down, 24)
# Two hands grasp separate points on the flexible hose.
left = arms[-1][-1]
hose = [
    left,
    P(-0.151, 0.35, 0.827),
    P(0.028, 0.344, 0.704),
    P(0.246, 0.331, 0.791),
    P(0.336, 0.301, 1.094),
    P(0.297, 0.253, 1.414),
    P(0.241, 0.31, 1.501),
    grip,
]


def hosebind(t):
    return mix("Hand.-1", "Hand.1", ease(t))


tube(
    lambda t: path(hose, t),
    lambda t: 0.042 + 0.0013 * cos(127 * tau * t),
    hosebind,
    hide,
    426,
    19,
    patch(351, 353),
)
for i in range(12):
    t = (i + 0.37) / 12
    pos = path(hose, t)
    v = (path(hose, t + 0.01) - path(hose, t - 0.01)).normalized()
    u = v.orthogonal().normalized()
    d = u.cross(v)
    w = hosebind(t)
    for o in (-0.012, 0.012):
        ring(pos + v * o, u * 0.044, d * 0.044, 0.005, w, bronze)
    oval(pos, u * 0.046, d * 0.046, v * 0.031, tarnish, w, 18, 12, uv(301, 315))
    for j in range(6):
        bead(
            pos + 0.046 * (u * sin(j * tau / 6) + d * cos(j * tau / 6)), 0.004, w, brass
        )
    if i in (1, 3, 5):
        bead(pos - Z * 0.063, 0.041, w, bronze)
hw = group("Hose")
loft(
    grip,
    [
        (-0.318, 0, 0.039, 0.039),
        (-0.307, 0, 0.045, 0.045),
        (-0.25, 0, 0.049, 0.049),
        (-0.209, 0, 0.048, 0.048),
        (-0.194, 0, 0.065, 0.065),
        (-0.161, 0, 0.061, 0.061),
        (-0.145, 0, 0.045, 0.045),
        (-0.102, 0, 0.034, 0.034),
        (0, 0, 0.032, 0.032),
    ],
    hw,
    tarnish,
    (309, 282, 22, 96),
    40,
    32,
)
for z, r in (
    (0.048, 0.033),
    (0.112, 0.037),
    (0.156, 0.059),
    (0.18, 0.063),
    (0.206, 0.056),
    (0.235, 0.047),
    (0.294, 0.045),
    (0.315, 0.042),
):
    ring(grip - Z * z, X * r, Y * r, 0.006, hw, brass, 30)
for i in range(11):
    a = i * tau / 11
    for j in range(2):
        bead(
            grip + P(0.049 * sin(a), 0.049 * cos(a), -0.223 - 0.042 * j),
            0.009,
            hw,
            black,
        )
oval(grip - Z * 0.318, X * 0.037, Y * 0.037, Z * 0.003, black, hw)
for s, (a, k, c, g) in arms.items():
    w = group(f"Arm.{s}")
    fore = group(f"Forearm.{s}")
    hand = group(f"Hand.{s}")
    velvet(
        [a, a.lerp(k, 0.68), k],
        lambda t: 0.094 + 0.031 * sin(pi * t) + 0.008 * cos(24 * t),
        w,
        sleeve,
        143,
        232,
        34,
        24,
    )
    ellipse(a, 0.11, 0.124, 0.093, w, sleeve, 157, 208)
    ellipse(k, 0.119, 0.13, 0.109, w, sleeve, 132, 293)
    for i in range(21):
        v = (k - a).normalized()
        d = Q(v, i * tau / 21) @ v.orthogonal().normalized()
        velvet(
            [
                a + d * 0.089,
                a.lerp(k, 0.36) + d * 0.119,
                a.lerp(k, 0.79) + d * 0.113,
                k + d * 0.117,
            ],
            lambda t: 0.007 + 0.006 * sin(pi * t),
            w,
            sleeve,
            rf(126, 153),
            rf(206, 256),
        )
    v = (c - k).normalized()
    u = v.orthogonal().normalized()
    for i in range(6):
        p = k.lerp(c, 0.039 * i)
        tube(
            lambda t: p
            + Q(v, t * tau) @ u * (0.121 + 0.009 * sin(11 * t * tau + i))
            + 0.017 * v * sin(4 * t * tau + i),
            0.018,
            fore,
            sleeve,
            66,
            7,
            patch(134, 272),
        )
    velvet(
        [k, k.lerp(c, 0.4), c],
        lambda t: 0.101 - 0.041 * t,
        fore,
        feathers,
        166,
        360,
        22,
        18,
    )
    for j in range(5):
        for i in range(22):
            d = Q(v, i * tau / 22) @ u
            vane(
                k.lerp(c, 0.18 + j * 0.123) + d * (0.097 - 0.006 * j),
                v * rf(0.061, 0.116) + d * 0.019,
                v.cross(d),
                0.017,
                fore,
                (168, 341),
            )
    velvet([c, g + F * 0.045 + X * s * 0.019], 0.064, hand, hide, 205, 393)
    for i in range(4):
        z = Z * (0.045 - 0.029 * i)
        velvet(
            [
                c + z,
                g + P(0.063 * s, 0.029, 0) + z,
                g + P(0.018 * s, 0.069, 0) + z,
                g + P(-0.039 * s, 0.041, -0.009) + z,
            ],
            lambda t: 0.019 - 0.005 * t,
            hand,
            hide,
            198,
            384,
            17,
        )
        bead(g + P(-0.039 * s, 0.042, -0.009) + z, 0.013, hand, down)
    velvet(
        [
            c + Z * 0.038,
            g + P(-0.038 * s, -0.042, 0.047),
            g + P(-0.061 * s, 0.007, 0.012),
        ],
        0.025,
        hand,
        hide,
        196,
        390,
    )
for i in range(10):
    w = group(f"Foam.{i}")
    p = grip - Z * 0.306
    bead(p, 0.019, w, foam)
    for j in range(9):
        bead(
            p + P(rf(-0.009, 0.009), rf(-0.009, 0.009), rf(-0.009, 0.009)),
            0.008,
            w,
            sun,
        )
# Rounded keratin meets the substrate at the pads and the web margins.
for vertex, weights in zip(h.verts, h.weights):
    if weights[0][0].startswith("Foot.") and vertex.z < 0.008:
        vertex.z = 0.00012 + 0.00788 * max(0, vertex.z / 0.008) ** 1.45
# Staggered nape coverts, leather yoke, piping and center back seam.
for j in range(4):
    for i in range(18):
        a = pi + (i - 8.5) * 0.127
        n = P(sin(a), cos(a), 0)
        vane(
            head + n * (0.109 + j * 0.009) + Z * (0.068 - 0.039 * j),
            n * 0.046 - Z * rf(0.086, 0.162),
            n.cross(Z),
            0.023,
            H,
            (209, 95) if j == 3 else (241, 33),
        )
for s in sides:
    velvet(
        [
            P(0.146 * s, -0.07, 1.498),
            P(0.21 * s, -0.118, 1.453),
            P(0.174 * s, -0.155, 1.393),
            P(0, -0.202, 1.371),
        ],
        0.031,
        C,
        hide,
        217,
        316,
    )
    arc(
        [P(0, -0.216, 1.373), P(0.129 * s, -0.189, 1.398), P(0.242 * s, -0.122, 1.411)],
        0.005,
        C,
        bronze,
    )
for j in range(14):
    bead(P(0.005, -0.186, 0.999 + j * 0.023), 0.005, C, bronze)
h.finish("The second boundary stone")


def pose(name, t, p, key, beat):
    advance = beat("Attack", 0.25, 43 / 86, 0.569, 0.931)
    brace = beat("Attack", 0, 0.224, 0.263, 0.428)
    hit = beat("Hit", 0, 0.24, 0.29, 1)
    dip = beat("Yield", 0.12, 0.91)
    salute = beat("Victory", 0.08, 0.38, 0.73, 0.99)
    walk = float(name == "Move")
    shift = P(
        0.024 * walk * sin(p) - 0.029 * hit,
        0.071 * advance - 0.061 * hit - 0.042 * brace,
        0.011 * sin(2 * p)
        - 0.031 * advance
        - 0.124 * dip
        - 0.024 * brace
        + 0.016 * salute,
    )
    key("Root", Q(), shift)
    body = Q(
        X, 0.131 * advance - 0.192 * hit + 0.344 * dip - 0.058 * salute + 0.023 * sin(p)
    ) @ Q(Z, -0.193 * brace + 0.126 * advance + 0.061 * walk * sin(p))
    key("Chest", body)
    key(
        "Neck",
        Q(X, -0.083 * advance + 0.291 * dip - 0.141 * salute + 0.055 * sin(p - 0.48)),
    )
    key(
        "Head",
        Q(
            X,
            -0.037 * advance
            + 0.138 * hit
            - 0.172 * salute
            + 0.163 * dip
            + 0.051 * sin(p - 1),
        )
        @ Q(Z, 0.167 * sin(p) + 0.224 * brace - 0.268 * hit),
    )
    key(
        "Bill",
        Q(
            X,
            0.169 * hit
            + 0.111 * advance
            + salute * (0.19 + 0.081 * sin(4 * p))
            + 0.015 * (1 - cos(p)),
        ),
    )
    for s in sides:
        key(
            f"Plume.{s}",
            Q(
                Y,
                s
                * (
                    0.052 * sin(2 * p - 0.4)
                    + 0.181 * brace
                    - 0.125 * advance
                    + 0.264 * dip
                ),
            )
            @ Q(X, -0.151 * hit + 0.092 * salute),
        )
        key(
            f"Skirt.{s}",
            Q(
                X,
                s * 0.148 * walk * sin(p)
                - 0.169 * dip
                + 0.091 * brace
                + 0.031 * sin(p + 0.6),
            ),
        )
        a, k, b = legs[s]
        ph = p + pi * (s > 0)
        lift = walk * max(0, sin(ph)) ** 2
        q, m, e = solve(
            a, k, b, a + shift, b + F * walk * 0.139 * cos(ph) + Z * 0.109 * lift, k - a
        )
        key(f"Thigh.{s}", q, e)
        key(f"Shin.{s}", q.inverted() @ m)
        key(f"Foot.{s}", m.inverted() @ Q(X, 0.16 * lift))
        a, k, c, g = arms[s]
        if s == 1:
            target = g + P(
                -0.233 * advance + 0.08 * brace,
                0.279 * advance - 0.126 * brace - 0.094 * dip,
                -0.144 * advance
                + 0.131 * brace
                - 0.206 * dip
                + 0.208 * salute
                + 0.015 * sin(p),
            )
            hand = Q(
                X, -1.56 * advance - 0.31 * salute + 0.159 * hit + 0.071 * sin(p)
            ) @ Q(Y, -0.164 * brace)
        else:
            target = g + P(
                -0.031 * brace + 0.082 * advance,
                0.067 * advance,
                0.081 * brace + 0.016 * sin(p) + 0.077 * salute,
            )
            hand = Q(Z, 0.25 * advance - 0.17 * brace + 0.033 * sin(p))
        origin = axis + body @ (a - axis)
        q, m, e = solve(a, k, c, origin, target - hand @ (g - c), k - a)
        key(f"Arm.{s}", body.inverted() @ q, body.inverted() @ e)
        key(f"Forearm.{s}", q.inverted() @ m)
        key(f"Hand.{s}", m.inverted() @ hand)
        if s == 1:
            nozzle = target + shift - hand @ Z * 0.306
            aim = hand
    key("Hose")
    for i in range(10):
        j = i / 9
        jet = beat("Attack", 0.39 + 0.089 * j, 46 / 86, 0.538, 0.671 + 0.065 * j)
        point = P(
            (1 - j) * 0.089 * sin(i * 4 + p * 5),
            1.214 + 1.283 * j,
            1.092 + 0.096 * sin(pi * j) + (1 - j) * 0.074 * cos(i * 5 + 3 * p),
        )
        key(f"Foam.{i}", Q(Z, jet * i), aim.inverted() @ (point - nozzle) * jet)
        bone = rig.pose.bones[f"Foam.{i}"]
        bone.scale = (0.0001 + jet * (3.43 - 0.8 * j),) * 3
        bone.keyframe_insert(
            "scale",
            frame=round(
                t
                * dict(Idle=108, Move=40, Attack=86, Hit=24, Victory=94, Yield=74)[name]
            ),
        )


bake(rig, (108, 40, 86, 24, 94, 74), pose)
