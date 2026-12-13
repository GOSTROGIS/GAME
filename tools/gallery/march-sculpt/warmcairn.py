"""Warm-Cairn Ram · Road Breaker.
blender -b -t 1 -P warmcairn.py -- /tmp/warm_cairn_ram/model.glb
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
rng = random.Random(7732)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/cairn-beasts/warm-cairn-ram-v1.png"
)
h.front = scale = paint("Cairn wool", art)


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
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 557, 1 - v / 836


arm = bpy.data.armatures.new("Road Breaker")
rig = h.rig = bpy.data.objects.new("Warm-Cairn Ram", arm)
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


from harbor_mesh import mix

granite = layer("Cist stone", 0.767, 0.043)
horn = layer("Compressed road", 0.514, 0.061)
skin = layer("Shale", 0.734, 0.021)
foot = layer("Cleft hoof", 0.574, 0.036)
chalk = ink("Lichen lip", (0.391, 0.353, 0.237), 0.901)
lichen = ink("Cup lichen", (0.223, 0.201, 0.124), 0.813)
moss = ink("Underleaf", (0.093, 0.081, 0.046), 0.881)
shale = ink("Split edge", (0.101, 0.086, 0.068), 0.725)
dust = ink("Weathered lip", (0.209, 0.182, 0.141), 0.694)
coal = ink("Fleece", (0.029, 0.024, 0.021), 0.814)
basalt = ink("Basalt kerb", (0.024, 0.019, 0.015), 0.589)
burr = ink("Scree", (0.046, 0.04, 0.033), 0.789)
ore = ink("Gold fault", (0.445, 0.242, 0.059), 0.393, 0.359, 0.081)
heat = ink("Pilgrim road", (1, 0.354, 0.041), 0.264, 0.132, 2.17)
wick = ink("Wayside ember", (1, 0.664, 0.197), 0.187, 0.072, 1.35)
iris = ink("Amber iris", (0.436, 0.219, 0.071), 0.276, 0.103, 0.064)
eye = ink("Obsidian", (0.013, 0.007, 0.003), 0.136)
rim = ink("Eyeline", (0.061, 0.037, 0.021), 0.548)
axis = P(0, -0.072, 1.12)
neck = P(0, 0.391, 1.238)
head = P(0, 0.999, 1.407)
root.head = axis
root.tail = axis + Z * 0.186
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.261, "Neck")
N = P(0, 0.752, -0.65915).normalized()
B = N.cross(X)


def H(x, d, z):
    return head + X * x + N * d + B * z


jaw = H(0, 0.154, -0.131)
chin = H(0, 0.407, -0.134)
joint("Jaw", jaw, chin, "Head")
joint("Beard", chin, chin - Z * 0.248, "Jaw")
dock = P(0, -0.928, 1.288)
joint("Tail", dock, dock + P(0, -0.172, -0.261), "Root")
legs = {}
faults = {}


def turn(s):
    return P(0.846 * s, -0.533, 0).normalized()


def spiral(s, t):
    # A conical spiral of compressed road. Each turn is set forward of the last.
    a = pi - 8.861 * t
    u = turn(s)
    q = P(0.533 * s, 0.846, 0).normalized()
    return (
        head
        + P(s * 0.528, 0.069, 0.08)
        + (0.431 - 0.382 * t) * (u * cos(a) + Z * sin(a))
        + q * (0.096 * t)
    )


def rail(t):
    return 0.028 + 0.112 * (1 - t) ** 1.34


for s in sides:
    k = f".{s}"
    joint("Ear" + k, H(s * 0.171, 0.004, -0.039), H(s * 0.387, -0.05, -0.117), "Head")
    joint("Lid" + k, H(s * 0.18, 0.248, 0.025), H(s * 0.219, 0.269, -0.018), "Head")
    for i in range(5):
        n = f"Fault.{s}.{i}"
        p = spiral(s, 0.09 + 0.18 * i)
        out = P(0.533 * s, 0.846, 0).normalized()
        faults[n] = s, i, out
        joint(n, p, p + out * 0.084, "Head")
    for fore in (True, False):
        n = ("Fore" if fore else "Rear") + k
        if fore:
            a = P(0.368 * s, 0.496, 1.195)
            b = P(0.406 * s, 0.381, 0.661)
            c = P(0.416 * s, 0.614 - 0.058 * s, 0.149)
        else:
            a = P(0.328 * s, -0.686, 1.189)
            b = P(0.375 * s, -0.918, 0.576)
            c = P(0.388 * s, -0.754 + 0.073 * s, 0.149)
        legs[n] = a, b, c, s, fore
        joint(n, a, b, "Root")
        joint(n + ".Shin", b, c, n)
        joint(n + ".Hoof", c, c + P(0, 0.168, -0.098), n + ".Shin")
h.sculpt()
body = group("Root")
skull = group("Head")


def taper(r):
    return lambda t: r * (1.034 - t * t)


def curl(p, d, r, w, m):
    # Matted locks droop, bulge at the root and split to fine points.
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    tube(
        lambda t: p
        + d * t
        + r * (x * sin(5.73 * t) + y * 0.687 * cos(t * 6.1)) * sin(pi * t),
        lambda t: r * (0.78 + 0.381 * sin(t * pi)) * (1.03 - t**1.5),
        w,
        m,
        5,
        4,
    )


def petal(p, n, r, w, m):
    a = n.orthogonal().normalized()
    b = n.cross(a)

    def cup(t, v):
        g = tau * v
        return (
            p
            + r
            * (
                t * (a * cos(g) + b * sin(g)) * (0.916 + 0.107 * sin(5 * g))
                + n * t * t * (0.343 + 0.166 * sin(g * 4))
            ),
            w,
            (t, v),
        )

    grid(2, 7, cup, m, True)


def floret(p, n, w, r):
    n = n.normalized()
    x = n.orthogonal().normalized()
    y = n.cross(x)
    for j in range(5):
        a = tau * j / 5
        v = x * cos(a) + y * sin(a)
        q = p + v * r * 0.81
        petal(
            q,
            (n + v * 0.4).normalized(),
            r * rf(0.63, 1.02),
            w,
            rng.choice((lichen, chalk, lichen)),
        )
    petal(p + n * 0.009, n, 0.674 * r, w, chalk)


def flint(p, n, x, rx, ry, d, w, mat=granite, vein=False):
    # Broken planar crown surrounded by worn chamfers and a wider sunk root.
    n = n.normalized()
    x = (x - n * x.dot(n)).normalized()
    y = n.cross(x)
    cuts = rng.choice((6, 7, 7, 8))
    offset = rf(-0.412, 0.412)
    poly = []
    for i in range(cuts):
        a = offset + tau * (i + rf(-0.152, 0.152)) / cuts
        poly.append(
            (cos(a) * rf(0.854, 1.139), sin(a) * rf(0.834, 1.113), rf(-0.099, 0.129))
        )
    poly.append(poly[0])
    u, v = rng.choice(
        (
            (291, 423),
            (315, 381),
            (486, 394),
            (296, 533),
            (114, 401),
            (316, 419),
            (410, 377),
            (290, 290),
        )
    )

    def point(j, i):
        f, g, z = poly[i]
        r, hgt = [
            (0.001, -0.64),
            (0.73, -0.371),
            (1, 0.194),
            (0.957, 0.687),
            (0.816, 0.917),
            (0.001, 1.012),
        ][j]
        return (
            p
            + x * (rx * (f * r + 0.091 * hgt))
            + y * (ry * (g * r - 0.071 * hgt))
            + n * d * (hgt + z * r)
        )

    def sample(t, vv):
        j = round(t * 5)
        i = round(vv * cuts)
        q = point(j, i)
        return q, w, uv(u + 171 * (q - p).dot(x), v + 171 * (q - p).dot(y))

    start = len(h.faces)
    grid(5, cuts, sample, mat)
    h.flat.update(range(start, len(h.faces)))
    if vein:
        j = rng.randrange(cuts)
        a, b = point(4, j), point(4, j + 1)
        mid = a.lerp(b, 0.49)
        r = min(rx, ry) * 0.029
        arc(
            [
                point(2, j),
                point(3, j) + n * 0.002,
                a + n * 0.003,
                mid + n * 0.004,
                b + n * 0.003,
            ],
            taper(r),
            w,
            ore,
            7,
            4,
        )
        arc(
            [
                mid + n * 0.004,
                mid.lerp(p + n * d, 0.364) + n * 0.004,
                mid.lerp(p + n * d, 0.683) + x * r * 4,
            ],
            taper(r * 0.723),
            w,
            ore,
            4,
            4,
        )
    return p + n * d


# Wide chest and high withers. The fleece is a continuous skin underneath the stones.
ribs = [
    (-1.126, 1.121, 0.028, 0.044),
    (-1.033, 1.149, 0.277, 0.364),
    (-0.819, 1.139, 0.412, 0.502),
    (-0.593, 1.112, 0.458, 0.552),
    (-0.3, 1.109, 0.489, 0.616),
    (-0.028, 1.132, 0.518, 0.677),
    (0.241, 1.177, 0.543, 0.718),
    (0.467, 1.211, 0.517, 0.708),
    (0.632, 1.237, 0.447, 0.633),
    (0.783, 1.308, 0.366, 0.457),
    (0.918, 1.398, 0.29, 0.317),
    (1.058, 1.414, 0.126, 0.153),
    (1.116, 1.423, 0.022, 0.045),
]


def rib(t, v):
    d, z, a, b = profile(ribs, t)
    w = (
        mix("Root", "Neck", ease((d - 0.133) / 0.565))
        if d < 0.697
        else mix("Neck", "Head", ease((d - 0.697) / 0.352))
    )
    return P(a * cos(v), d, z + b * sin(v)), w


def fleece(t, v):
    p, w = rib(t, v * tau)
    return p, w, uv(455 - 196 * t, 389 - 27 * sin(v * tau) + 17 * cos(t * 6))


grid(71, 56, fleece, scale)


def normal(t, v):
    dt = rib(t + 0.001, v)[0] - rib(t - 0.001, v)[0]
    dv = rib(t, v + 0.001)[0] - rib(t, v - 0.001)[0]
    return dv.cross(dt).normalized()


for i in range(1570):
    t = rf(0.016, 0.916)
    v = rf(0, tau)
    p, w = rib(t, v)
    n = normal(t, v)
    d = n * rf(0.033, 0.084) - Z * rf(0.05, 0.128) - F * rf(0.013, 0.061)
    curl(
        p - n * 0.014, d, rf(0.007, 0.021), w, rng.choice((burr, coal, coal, tar, burr))
    )
for j in range(12):
    t = 0.058 + j * 0.064
    for i in range(14):
        v = tau * (i + (j % 2) * 0.5) / 14 + rf(-0.048, 0.048)
        p, w = rib(t, v)
        n = normal(t, v)
        if sin(v) < -0.47 or (
            abs(cos(v)) > 0.69 and (t < 0.293 or 0.52 < t < 0.724) and sin(v) < -0.018
        ):
            continue
        r = rf(0.088, 0.132) * (1 if t > 0.108 else 0.748)
        q = flint(
            p, n, F, r, rf(0.101, 0.164), rf(0.036, 0.079), w, vein=rng.random() < 0.519
        )
        if sin(v) > 0.671 and rng.random() < 0.778:
            for m in range(4):
                floret(
                    q + P(rf(-0.042, 0.042), rf(-0.052, 0.052), rf(-0.008, 0.012)),
                    n,
                    w,
                    rf(0.017, 0.034),
                )
# Short tail emerging beneath the last plates.
tw = group("Tail")
tube(
    lambda u: dock + P(0, -0.191 * sin(1.66 * u), -0.339 * u),
    lambda u: 0.089 * (1.011 - u**2),
    tw,
    scale,
    18,
    11,
    lambda t, v: uv(384 + 24 * v, 364 + 49 * t),
)
for j in range(72):
    t = rf(0.12, 0.89)
    p = dock + P(rf(-0.056, 0.056), -0.19 * sin(1.66 * t), -0.326 * t)
    curl(
        p,
        P(rf(-0.052, 0.052), -0.084, -0.143),
        rf(0.013, 0.025),
        tw,
        rng.choice((coal, burr, shale)),
    )

# The rocks over the joints separate at the hock. Each half-hoof is a curved,
# closed wedge with a level sole. No bone translation is needed below the fetlock.
for name, (a, b, c, s, fore) in legs.items():
    upper = group(name)
    shin = group(name + ".Shin")
    pad = group(name + ".Hoof")

    def thigh(t):
        return a.lerp(b, t) + P(s * 0.022, 0.042 if fore else 0.164, 0.053) * sin(
            pi * t
        )

    def width(t):
        return (0.249 if fore else 0.232) - (0.113 if fore else 0.112) * ease(t)

    oval(
        a,
        X * 0.215,
        Y * 0.265,
        Z * 0.277,
        scale,
        upper,
        26,
        19,
        uv(285 if fore else 482, 423),
    )
    tube(
        thigh,
        width,
        upper,
        scale,
        31,
        24,
        lambda t, v: uv((274 if fore else 466) + 27 * v, 411 + t * 79),
    )
    for j in range(7):
        t = -0.202 + 0.204 * j
        for i in range(6):
            v = tau * (i + 0.5 * (j % 2)) / 6
            n = P(cos(v), sin(v), 0.093)
            if n.x * s < -0.647:
                continue
            p = thigh(t) + n * (width(t) - 0.007)
            r = rf(0.084, 0.114)
            flint(
                p,
                n,
                Z,
                r,
                r * (1.297 - 0.47 * t),
                rf(0.038, 0.067),
                upper,
                vein=(i + j) % 3 == 1,
            )
    for j in range(116):
        t = rf(0, 1)
        v = rf(0, tau)
        n = P(cos(v), sin(v), 0)
        p = thigh(t) + n * width(t)
        curl(
            p,
            n * 0.036 + P(0.011 * s, -0.034, rf(-0.149, -0.064)),
            rf(0.01, 0.024),
            upper,
            rng.choice((burr, coal, shale)),
        )
    oval(b, X * 0.14, Y * 0.151, Z * 0.161, skin, shin, 20, 14, uv(286, 514))

    def tibia(t):
        return b.lerp(c, t) - F * (0.029 if fore else 0.041) * sin(pi * t)

    tube(
        tibia,
        lambda t: 0.116 - 0.028 * sin(pi * t),
        shin,
        skin,
        25,
        16,
        lambda t, v: uv(280 + 23 * v, 514 + 91 * t),
    )
    for j in range(4):
        for i in range(5):
            t = 0.048 + j * 0.251
            v = tau * (i + 0.5 * (j % 2)) / 5
            n = P(cos(v), sin(v), 0.083)
            p = tibia(t) + n * (0.102 - 0.025 * sin(pi * t))
            flint(
                p,
                n,
                Z,
                rf(0.066, 0.08),
                rf(0.06, 0.081),
                rf(0.034, 0.061),
                shin,
                vein=j == 1 and i % 2 == 1,
            )
    for i in range(49):
        t = rf(0.258, 0.789)
        v = rf(0, tau)
        n = P(cos(v), sin(v), 0.039)
        curl(
            tibia(t) + n * 0.098,
            n * 0.028 - Z * rf(0.053, 0.087),
            rf(0.008, 0.019),
            shin,
            rng.choice((burr, coal, shale)),
        )
    oval(
        c + Z * 0.052, X * 0.131, Y * 0.144, Z * 0.117, skin, pad, 20, 14, uv(295, 608)
    )
    for i in range(7):
        v = i * tau / 7
        n = P(cos(v), sin(v), 0.035)
        flint(c + n * 0.11 + Z * 0.042, n, Z, 0.067, 0.057, 0.037, pad)
    for j in sides:

        def wedge(t, v):
            # A pronounced split, two broad heels and a bevel at the ground.
            z, r, offset = profile(
                [
                    (0.00029, 0.01, 0.06),
                    (0.00029, 0.938, 0.064),
                    (0.019, 1, 0.065),
                    (0.073, 0.95, 0.041),
                    (0.146, 0.789, 0.013),
                    (0.172, 0.611, -0.006),
                    (0.204, 0.01, -0.008),
                ],
                t,
            )
            u = tau * v
            return (
                c
                + P(
                    j * (0.083 + 0.021 * sin(u)) + 0.073 * cos(u) * r,
                    0.184 * sin(u) * r + offset,
                    max(0.00029, z) - 0.149,
                ),
                pad,
                uv(283 + 11 * cos(u), 648 - 91 * z + 5 * sin(u)),
            )

        grid(21, 20, wedge, foot, True)
        for j2 in range(2):
            arc(
                [
                    c + P(0.115 * j, -0.033, -0.038 - j2 * 0.03),
                    c + P(0.124 * j, 0.063, -0.043 - j2 * 0.03),
                    c + P(0.116 * j, 0.141, -0.065 - j2 * 0.03),
                ],
                taper(0.0028),
                pad,
                burr,
            )
        # Small curved dewclaw behind each main toe.
        arc(
            [
                c + P(0.063 * j, -0.097, 0.112),
                c + P(0.085 * j, -0.133, 0.063),
                c + P(0.066 * j, -0.154, 0.009),
            ],
            taper(0.039),
            pad,
            shale,
            9,
            7,
        )

# Long ovine skull, the nasal arch distinctly higher than its cheek surfaces.
sections = [
    (-0.219, 0.016, 0.031, 0.028),
    (-0.139, 0.024, 0.198, 0.192),
    (-0.021, 0.027, 0.25, 0.247),
    (0.094, 0.032, 0.246, 0.237),
    (0.193, 0.023, 0.216, 0.192),
    (0.272, 0.019, 0.19, 0.159),
    (0.343, 0.008, 0.155, 0.148),
    (0.419, -0.009, 0.132, 0.119),
    (0.493, -0.032, 0.131, 0.097),
    (0.564, -0.057, 0.103, 0.079),
    (0.601, -0.067, 0.053, 0.042),
    (0.61, -0.068, 0.009, 0.012),
]


def face(t, v):
    d, z, a, b = profile(sections, t)
    return (
        H(a * cos(v * tau), d, z + b * sin(v * tau)),
        skull,
        uv(106 + 21 * cos(v * tau), 329 + t * 131),
    )


grid(61, 43, face, skin)


def brow(t, v):
    p = face(t, v / tau)[0]
    n = X * cos(v) + B * sin(v)
    return p, n


for i in range(312):
    t = rf(0.061, 0.629)
    v = rf(0, tau)
    p, n = brow(t, v)
    if n.dot(B) > 0.374:
        continue
    curl(
        p - n * 0.008,
        n * 0.036 - N * rf(0.032, 0.085) - Z * rf(0.026, 0.091),
        rf(0.007, 0.02),
        skull,
        rng.choice((tar, burr, coal)),
    )
# Offset keystones prevent a vertical seam down the brow.
for j in range(7):
    t = 0.175 + 0.097 * j
    p, n = brow(t, pi / 2)
    r = 0.092 - 0.006 * j
    flint(
        p + X * 0.013 * cos(j * pi),
        n,
        X,
        r,
        0.076 - 0.005 * j,
        0.028 - 0.002 * j,
        skull,
        vein=j % 2 == 0,
    )
    for s in sides:
        v = pi / 2 - s * (0.646 + 0.063 * sin(j * 3))
        p, n = brow(t + 0.026, v)
        flint(
            p,
            n,
            X,
            r * 0.943,
            0.068 - 0.003 * j,
            0.023 - 0.002 * j,
            skull,
            vein=j % 3 == 1,
        )
for s in sides:
    for t in [0.251, 0.36, 0.594, 0.703, 0.819]:
        p, n = brow(t, 0.246 if s == 1 else pi - 0.246)
        flint(p, n, B, 0.062 if t < 0.7 else 0.041, 0.061, 0.026, skull, vein=t == 0.36)
earmat = ink("Pinna", (0.102, 0.071, 0.049), 0.722)
for s in sides:
    w = group(f"Ear.{s}")
    e = H(s * 0.285, -0.023, -0.094)
    u = P(0.159 * s, -0.073, -0.037)
    v = P(0.017 * s, 0.011, 0.079)
    oval(e, u, Y * 0.046, v, scale, w, 20, 14, uv(215, 357))
    oval(e + F * 0.031, u * 0.821, Y * 0.017, v * 0.779, earmat, w, 17, 11)
    ring(e + F * 0.029, u * 0.898, v * 0.852, 0.011, w, burr, 23, 6)
    for i in range(23):
        t = rf(-0.692, 0.91)
        p = e + u * t + F * 0.041
        curl(
            p,
            P(0.053 * s, 0.016, -0.022),
            rf(0.005, 0.011),
            w,
            rng.choice((burr, coal)),
        )
    # Narrow horizontal pupils behind a swept upper lid. A pale lower rim catches light.
    c = H(0.182 * s, 0.248, 0.006)
    n = (X * s * 0.791 + F * 0.612).normalized()
    u = P(0.612 * s, -0.791, 0)
    v = Z
    oval(c - n * 0.008, u * 0.091, n * 0.046, v * 0.078, tar, skull, 24, 14)
    oval(c + n * 0.019, u * 0.063, n * 0.043, v * 0.048, eye, skull, 26, 15)
    oval(c + n * 0.047, u * 0.041, n * 0.017, v * 0.029, iris, skull, 25, 13)
    oval(c + n * 0.06, u * 0.036, n * 0.009, v * 0.0069, eye, skull, 23, 9)
    bead(c + n * 0.067 - u * 0.018 + Z * 0.011, 0.0059, skull, sun)
    bead(c + n * 0.067 + u * 0.026 - Z * 0.014, 0.0036, skull, wick)
    for j in sides:
        w = group(f"Lid.{s}") if j == 1 else skull
        arc(
            [
                c - u * 0.078 + n * 0.011 - Z * 0.014,
                c - u * 0.043 + n * 0.038 + Z * 0.023 * j,
                c + n * 0.053 + Z * 0.029 * j,
                c + u * 0.041 + n * 0.033 + Z * (0.031 * j + 0.011),
                c + u * 0.085 + n * 0.01 + Z * 0.025,
            ],
            0.009,
            w,
            rim,
            16,
            7,
        )
        arc(
            [
                c - u * 0.068 + n * 0.005 - Z * 0.019,
                c + n * 0.042 + Z * 0.043 * j,
                c + u * 0.106 + Z * 0.029,
            ],
            0.014,
            w,
            burr,
            13,
            7,
        )
    for j in range(34):
        r = rf(-0.034, 0.061)
        p = c + u * r + n * (0.032 - 0.171 * abs(r)) + Z * (0.072 + 0.14 * r)
        curl(
            p,
            u * 0.069 + Z * 0.033 + n * 0.011,
            0.008,
            skull,
            rng.choice((burr, coal, shale)),
        )
# Soft nostril folds and mouth seam, under the end of the stone bridge.
soft = ink("Nose velvet", (0.046, 0.04, 0.035), 0.521)
oval(H(0, 0.566, -0.031), X * 0.129, N * 0.091, B * 0.091, soft, skull, 27, 14)
for s in sides:
    p = H(0.069 * s, 0.623, -0.009)
    u = X * s * 0.048 + B * 0.033
    oval(p, u, N * 0.036, B * 0.022, black, skull, 20, 12)
    arc(
        [p - u, p + B * 0.023 + N * 0.028, p + u, p + u - B * 0.026], 0.008, skull, burr
    )
    oval(
        H(s * 0.067, 0.514, -0.091),
        X * 0.078,
        N * 0.083,
        B * 0.054,
        skin,
        skull,
        19,
        11,
        uv(104, 445),
    )
    for k in range(9):
        p = H(s * 0.131, 0.476 + rf(0, 0.053), -0.101 + rf(-0.017, 0.021))
        arc(
            [
                p,
                p + X * s * 0.041 + F * 0.017,
                p + X * s * 0.069 + F * 0.019 - Z * rf(0.018, 0.06),
            ],
            taper(0.0014),
            skull,
            dust,
            7,
            4,
        )
    arc(
        [
            H(0, 0.612, -0.113),
            H(0.078 * s, 0.555, -0.148),
            H(0.117 * s, 0.454, -0.145),
            H(0.119 * s, 0.381, -0.121),
        ],
        0.008,
        skull,
        black,
    )
arc(
    [H(0, 0.656, -0.016), H(0, 0.638, -0.085), H(0, 0.612, -0.113)],
    0.0043,
    skull,
    black,
)
w = group("Jaw")
oval(
    H(0, 0.356, -0.148), X * 0.119, N * 0.214, B * 0.061, skin, w, 28, 13, uv(116, 448)
)
for i in range(128):
    p = chin + X * rf(-0.096, 0.096) + F * rf(-0.08, 0.054) - Z * rf(0.009, 0.05)
    curl(
        p,
        P(rf(-0.023, 0.023), rf(-0.072, 0.01), rf(-0.207, -0.084)),
        rf(0.008, 0.018),
        group("Beard"),
        rng.choice((coal, tar, burr)),
    )
# The horn roots pass through a scalloped bony casque. Taper it down into
# the two brows so that the first growth ring never ends against open air.
for s in sides:
    p = spiral(s, 0)
    q = H(s * 0.143, 0.132, 0.121)

    def socket(t):
        return q.lerp(p + Z * 0.032, t) + F * 0.032 * sin(pi * t)

    tube(
        socket,
        lambda t: 0.138 + 0.026 * sin(pi * t),
        skull,
        skin,
        16,
        21,
        lambda t, v: uv(100 + 18 * cos(v * tau), 357 + 44 * t),
    )
    for j in range(3):
        for k in range(5):
            a = 0.117 + k * pi / 4
            n = P(s * cos(a), sin(a), -0.331)
            t = 0.231 + 0.273 * j
            v = socket(t) + n * 0.131
            flint(v, n, Z, 0.073, 0.059, 0.024, skull, vein=(k + j) % 3 == 1)
    for j in range(4):
        p = H(s * (0.099 + 0.044 * j), 0.252 - 0.023 * j, 0.089)
        flint(p, F + Z * 0.4, X, 0.061, 0.059, 0.031, skull)
# Cracked bridge fades into the softer, pebbled nose leather.
flint(H(0, 0.592, 0.041), B + N * 0.611, X, 0.055, 0.047, 0.014, skull)
for s in sides:
    flint(
        H(s * 0.076, 0.562, 0.037),
        B + N * 0.55 + X * s * 0.492,
        N,
        0.039,
        0.041,
        0.017,
        skull,
    )
    for j in range(48):
        x = s * rf(0.002, 0.081)
        z = rf(-0.049, 0.013)
        p = H(
            x,
            0.566
            + 0.091 * max(0, 1 - (x / 0.129) ** 2 - ((z + 0.031) / 0.091) ** 2) ** 0.5,
            z,
        )
        bead(p, rf(0.0011, 0.0024), skull, rng.choice((burr, basalt, shale)), 5)

# Each horn is a narrowing road of fitted basalt blocks. Mitred kerbs at the
# joints stay dark when the vein connecting the stones lights from root to tip.
for s in sides:
    out = P(0.533 * s, 0.846, 0).normalized()

    def point(t, v, r=1):
        d = (spiral(s, t + 0.0001) - spiral(s, t - 0.0001)).normalized()
        x = (out - d * out.dot(d)).normalized()
        y = d.cross(x)
        return spiral(s, t) + (x * cos(v) + y * sin(v)) * rail(t) * r

    def pave(t, v):
        return point(t, tau * v, 0.908), skull, (t, v)

    grid(163, 19, pave, basalt)
    # Smaller stones complete the inner curl.
    count = 37

    def span(i):
        return 0.998 * (0.64 * (i / count) + 0.36 * (i / count) ** 2)

    for i in range(count):
        start, end = span(i), span(i + 1)
        u, v = rng.choice(
            ((188, 266), (208, 252), (282, 255), (292, 312), (161, 309), (63, 252))
        )
        jitter = rf(0, tau)
        rise = rf(0.992, 1.036)

        def block(t, q):
            a = q * tau
            f = path([0.006, 0.04, 0.114, 0.437, 0.818, 0.957, 0.994], t)
            l = start + (end - start) * (f + 0.026 * sin(a * 2 + jitter))
            r = path([0.878, 0.965, 0.996, 1.01, 1, 0.96, 0.883], t) * rise
            r *= 1 + 0.013 * cos(a * 5 + jitter) + 0.026 * sin(a * 3 + 0.013 * i)
            return (
                point(l, a, r),
                skull,
                uv(290 + 8 * cos(a) + 4 * sin(i), 424 + 11 * (t - 0.5) + 9 * sin(a)),
            )

        grid(6, 18, block, horn)
        if i < 24:
            tube(
                lambda f: block(0.161, 0.389 * f - 0.19)[0],
                taper(0.0026),
                skull,
                shale,
                10,
                4,
            )
        for j in range(2 if i < 15 else 1):
            a = rf(0.111, 1.136) * rng.choice(sides)
            arc(
                [
                    point(start, a, 0.948),
                    point(start, a + 0.108, 0.956),
                    point(start, a + 0.183, 0.928),
                ],
                taper(0.0028),
                skull,
                ore,
                5,
                4,
            )
    oval(
        spiral(s, 0.997),
        X * 0.029,
        Y * 0.026,
        Z * 0.028,
        horn,
        skull,
        14,
        7,
        uv(226, 334),
    )
    # The surface breaks from the inside. Each short seam lies below the stone
    # at rest, then rises along the local outward normal in a travelling wave.
    for i in range(5):
        w = group(f"Fault.{s}.{i}")

        def line(u):
            t = 0.019 + 0.171 * (i + u)
            a = 0.167 * sin(91 * t) + 0.07 * cos(173 * t) + 0.06 * sin(308 * t)
            return point(t, a, 1.011) - out * 0.0132

        tube(
            line,
            lambda u: 0.0031 + 0.00166 * (1 - u) + 0.0009 * sin(u * 17),
            w,
            heat,
            35,
            5,
        )
        for j in range(5):
            u = (j + 0.381) / 5
            t = 0.019 + 0.171 * (i + u)
            a = 0.167 * sin(91 * t) + 0.07 * cos(173 * t) + 0.06 * sin(308 * t)
            side = (-1) ** j
            arc(
                [
                    line(u),
                    point(t + 0.006, a + 0.22 * side, 1.024) - out * 0.013,
                    point(t + 0.005, a + 0.34 * side, 1.026) - out * 0.013,
                    point(t + 0.011, a + 0.56 * side, 1.02) - out * 0.013,
                ],
                taper(0.0035),
                w,
                heat,
                11,
                5,
            )
            bead(line(u), 0.0047, w, wick, 7)
h.finish("Warm-Cairn Ram")

counts = (106, 38, 88, 24, 91, 68)


def pose(name, t, p, key, beat):
    def at(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    move = name == "Move"
    idle = name == "Idle"
    breath = sin(p) * idle
    air = sin(2 * p) * idle
    walk = sin(p) * move
    glance = beat("Idle", 0.136, 0.329, 0.466, 0.761)
    blink = beat("Idle", 0.36, 0.398, 0.416, 0.445) + beat(
        "Idle", 0.801, 0.842, 0.854, 0.887
    )
    scrape = at(4, 12, 14, 20)
    paw = at(14, 20, 21, 26)
    brace = at(5, 21, 24, 36)
    rush = at(25, 46, 49, 84)
    strike = at(34, 45, 47, 59)
    buck = at(47, 54, 57, 72)
    recoil = at(55, 66, 69, 84)
    hit = beat("Hit", 0, 0.166, 0.242, 0.562)
    roll = beat("Hit", 0.223, 0.53, 0.611, 0.971)
    call = beat("Victory", 0.079, 0.378, 0.536, 0.784)
    challenge = beat("Victory", 0.524, 0.717, 0.758, 0.976)
    sink = beat("Yield", 0.027, 0.496)
    bow = beat("Yield", 0.384, 0.917)
    active = move or at(22, 25, 84, 88)
    # Two planted strides into impact. Diagonal pairs exchange stance with the
    # body already moving, then the front feet plant to arrest the rebound.
    pace = t if move else 2 * rush
    travel = 1.655 * rush
    bounce = sin(4 * pi * pace)
    shift = P(
        0.026 * walk + 0.033 * scrape - 0.042 * paw + 0.077 * hit - 0.064 * sink,
        travel
        - 0.133 * brace
        - 0.039 * hit
        - 0.064 * recoil
        - 0.054 * call
        + 0.058 * challenge
        - 0.071 * sink,
        0.014 * breath
        + 0.039 * active * bounce
        - 0.046 * active
        - 0.097 * brace
        - 0.043 * strike
        + 0.033 * buck
        - 0.123 * hit
        - 0.013 * call
        - 0.072 * challenge
        - 0.161 * sink
        - 0.083 * bow,
    )
    q = (
        Q(Z, 0.04 * walk + 0.038 * glance - 0.066 * hit + 0.061 * roll + 0.064 * bow)
        @ Q(
            X,
            0.014 * breath
            + 0.017 * walk
            + 0.066 * brace
            + 0.042 * strike
            - 0.098 * buck
            + 0.069 * hit
            - 0.096 * call
            + 0.052 * challenge
            + 0.136 * sink
            - 0.056 * bow,
        )
        @ Q(Y, 0.019 * walk + 0.067 * hit + 0.074 * bow)
    )
    key("Root", q, shift)
    nq = Q(
        Z, 0.077 * glance - 0.033 * walk - 0.079 * hit + 0.079 * roll + 0.093 * bow
    ) @ Q(
        X,
        0.026 * breath
        + 0.051 * walk
        - 0.089 * scrape
        + 0.136 * brace
        + 0.206 * strike
        - 0.173 * buck
        - 0.092 * hit
        + 0.103 * roll
        - 0.203 * call
        + 0.201 * challenge
        + 0.209 * sink
        + 0.166 * bow,
    )
    key("Neck", nq)
    hq = (
        Q(
            Z,
            0.064 * breath
            + 0.204 * glance
            - 0.036 * walk
            + 0.047 * scrape
            - 0.038 * paw
            - 0.156 * hit
            + 0.145 * roll
            + 0.124 * bow
            + 0.088 * call * sin(4 * p),
        )
        @ Q(
            X,
            0.039 * air
            + 0.018 * active * bounce
            + 0.187 * brace
            + 0.273 * strike
            - 0.124 * buck
            + 0.126 * recoil
            - 0.143 * hit
            + 0.191 * roll
            - 0.224 * call
            + 0.108 * challenge
            + 0.179 * bow,
        )
        @ Q(Y, 0.071 * glance + 0.019 * walk + 0.11 * hit - 0.091 * roll + 0.086 * bow)
    )
    key("Head", hq)
    key(
        "Jaw",
        Q(
            X,
            0.024 * (1 + breath)
            + 0.035 * move
            + 0.041 * scrape
            + 0.09 * buck
            + 0.096 * hit
            + 0.164 * call * (0.817 + 0.183 * cos(5 * p))
            + 0.041 * sink,
        ),
    )
    key(
        "Beard",
        Q(
            X,
            0.133 * breath
            + 0.126 * walk
            - 0.227 * brace
            - 0.281 * strike
            + 0.233 * buck
            - 0.239 * hit
            + 0.132 * call
            - 0.291 * bow,
        )
        @ Q(Y, 0.101 * air + 0.149 * walk + 0.218 * roll - 0.117 * bow),
    )
    key(
        "Tail",
        Q(
            Z,
            0.121 * sin(2 * p)
            + 0.143 * walk
            - 0.229 * brace
            + 0.211 * strike
            - 0.176 * hit
            + 0.181 * call,
        )
        @ Q(
            X,
            0.125 * breath
            + 0.11 * active * bounce
            + 0.17 * brace
            + 0.24 * strike
            - 0.149 * sink,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                F,
                s
                * (
                    0.09 * air
                    + 0.27 * glance
                    + 0.132 * walk
                    + 0.218 * brace
                    + 0.29 * strike
                    - 0.142 * buck
                    + 0.24 * hit
                    - 0.28 * call
                    + 0.28 * bow
                ),
            ),
        )
        key(
            f"Lid.{s}",
            Q(X, 0.34 * (blink + hit + bow)),
            Z * (-0.029 * (blink + hit + bow)),
        )
    for n, (s, i, out) in faults.items():
        lit = at(6 + i * 3, 11 + i * 3, 48 + i, 56 + i) + beat(
            "Victory",
            0.082 + 0.047 * i,
            0.136 + 0.047 * i,
            0.564 + 0.026 * i,
            0.67 + 0.025 * i,
        )
        key(n, Q(), out * (0.0184 * lit))
    for n, (a, b, c, s, fore) in legs.items():
        loop = (pace + (0.5 if fore == (s > 0) else 0)) % 1
        down = (
            loop
            if loop < 0.25
            else loop - 1 if loop > 0.75 else loop - ease((loop - 0.25) * 2)
        )
        lift = max(0, -cos(tau * loop)) ** 2 * active
        rasp = (scrape if s < 0 else paw) if fore else 0
        stamp = beat("Victory", 0.45, 0.589, 0.622, 0.681) if fore and s < 0 else 0
        z = 0.148 * lift + 0.103 * rasp + 0.191 * stamp
        goal = c + P(
            0,
            travel
            - down * active * (0.76 if move else 0.8275)
            + 0.113 * rasp
            + 0.134 * stamp,
            z,
        )
        pole = P(0.084 * s, -1 if fore else -0.91, 0.072)
        top, bottom, extra = solve(
            a, b, c, a, q.inverted() @ (goal - shift - axis) + axis, pole
        )
        key(n, top, extra)
        key(n + ".Shin", top.inverted() @ bottom)
        key(
            n + ".Hoof",
            bottom.inverted()
            @ q.inverted()
            @ Q(X, 0.263 * lift + 0.198 * rasp + 0.39 * stamp),
        )


bake(rig, counts, pose)
