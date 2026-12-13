"""Gallows Peacock · Iria’s covered mirror.
blender -b -t 1 -P gallows.py -- /tmp/gallows_peacock/model.glb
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
rng = random.Random(1259)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/gallows_peacock.png"
)
h.front = scale = paint("Oil feathers", art)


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
    return u / 600, 1 - v / 900


arm = bpy.data.armatures.new("Iria and the first peck")
rig = h.rig = bpy.data.objects.new("Gallows Peacock", arm)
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


blue = layer("Faded blue", 0.503, 0.276)
neckmat = layer("Chalk", 0.577, 0.066)
witness = layer("Witness", 0.258, 0.442)
down = ink("Raven", (0.019, 0.014, 0.026))
quill = ink("Navy rachis", (0.036, 0.052, 0.069), 0.347, 0.216)
barb = ink("Train edge", (0.056, 0.091, 0.117), 0.383, 0.231)
bleach = ink("Bleached bone", (0.582, 0.435, 0.323), 0.433)
nail = ink("Horn", (0.153, 0.081, 0.053), 0.339)
glass = ink("Mercury", (0.391, 0.409, 0.448), 0.124, 0.79, 0.019, 0.139)
halo = ink("Glass flare", (0.815, 0.869, 0.926), 0.231, 0.714, 0.824, 0.689)
ghost = ink("First peck", (0.224, 0.514, 0.798), 0.231, 0.053, 1.12)
ghosteye = ink("Last light", (0.974, 0.671, 0.271), 0.211, 0.128, 1.47)
linen = layer("Iria sleeve", 0.842, 0.0)
bone = ink("Hollow crown", (0.259, 0.154, 0.063), 0.334, 0.718)
rust = ink("Old blood", (0.159, 0.019, 0.011), 0.351)
base = group("Root")
center = P(0, -0.022, 1.007)
root.head = center
root.tail = center + Z * 0.138
stem = [
    P(0, d, z)
    for d, z in [
        (0.341, 1.146),
        (0.528, 1.522),
        (0.402, 1.832),
        (0.614, 2.061),
        (0.796, 1.971),
    ]
]
head = stem[-1]
for j in range(4):
    joint(f"Spire.{j}", stem[j], stem[j + 1], "Root" if j == 0 else f"Spire.{j-1}")
joint("Head", head, head + F * 0.093, "Spire.3")
beak = head + P(0, 0.141, -0.297)
joint("Beak", beak, beak + F * 0.031, "Head")
joint("Jaw", head - Z * 0.058, beak + Z * 0.059, "Head")
joint("Diadem", head + Z * 0.093, head + Z * 0.238, "Head")
legs = {}
hinge = P(0, -0.498, 1.113)
panels = {}
for s in sides:
    a = P(0.141 * s, -0.113, 1.003)
    b = P(0.167 * s, -0.228, 0.551)
    c = P(0.196 * s, 0.051 - 0.101 * s, 0.067)
    n = f"Shin.{s}"
    joint(n, a, b, "Root")
    joint(n + ".Lower", b, c, n)
    joint(n + ".Foot", c, c + F * 0.119, n + ".Lower")
    legs[n] = a, b, c, s
    joint(
        f"Lid.{s}",
        head + P(s * 0.083, 0.046, 0.021),
        head + P(s * 0.109, 0.049, 0.018),
        "Head",
    )
    joint(f"Wing.{s}", P(s * 0.198, 0.245, 1.102), P(s * 0.294, -0.368, 0.857), "Root")
    parent = f"Fan.{s}"
    joint(parent, hinge, hinge + P(s * 0.327, -0.241, 0.491), "Root")
    # The outer train arches back towards the crown like a gallows.
    for j, (x, d, z, r) in enumerate(
        [
            (0.273, -0.257, 2.572, 0.142),
            (0.614, -0.486, 2.486, 0.151),
            (0.922, -0.652, 2.274, 0.166),
            (1.126, -0.728, 1.944, 0.174),
            (1.194, -0.771, 1.58, 0.167),
            (1.134, -0.789, 1.209, 0.157),
            (0.951, -0.824, 0.894, 0.138),
            (0.443, -0.398, 2.094, 0.121),
            (0.706, -0.476, 1.836, 0.138),
            (0.816, -0.557, 1.497, 0.135),
            (0.738, -0.613, 1.139, 0.13),
            (0.637, -0.669, 0.861, 0.112),
        ]
    ):
        p = P(x * s, d, z)
        q = Q(Z, s * (0.337 + 0.26 * x)) @ Q(X, -0.067 + 0.177 * (z - 1.442))
        e = q @ X
        up = q @ Z
        out = q @ F
        k = f".{s}.{j}"
        joint("Iris" + k, p, p + up * r, parent)
        if s < 0 and j == 10:
            joint("Sleeve", p + up * r * 0.759, p - up * r, "Iris" + k)
        else:
            joint(
                "Vision" + k, p - out * 0.026, p - out * 0.026 + up * 0.056, "Iris" + k
            )
        panels[k] = (p, r, s, j, e, up, out)
h.sculpt()


def feather(start, tip, normal, width, w, m=scale, detail=0):
    u = (tip - start).normalized()
    axis = u.cross(normal).normalized()
    d = axis.cross(u)
    phase = rf(0, tau)
    cx, cy = (
        rng.choice([(289, 459), (372, 493), (259, 478), (158, 535)])
        if m == scale
        else rng.choice([(322, 86), (461, 71), (501, 286), (572, 423)])
    )

    def spine(t):
        return (
            start.lerp(tip, t)
            + d * width * sin(pi * t) * 0.411
            + axis * width * 0.157 * sin(5 * t + phase) * t
        )

    def wing(t, v):
        z = v * 2 - 1
        r = width * sin(pi * (0.102 + 0.897 * t)) ** 0.63
        slit = 0.371 * max(0, cos(42 * t - 3 * abs(z) + phase)) ** 9 * abs(z) ** 2
        p = (
            spine(t)
            + axis * z * r * (1 - slit)
            - d * (0.283 * r * abs(z) + z * 0.083 * width)
        )
        return p, w, uv(cx + 14 * z, cy + 48 * t)

    grid(11 if detail else 6, 4 if detail else 2, wing, m, True)
    if detail:
        tube(spine, lambda t: width * 0.062 * (1 - t * 0.926), w, quill, 12, 4)
        for i in range(detail):
            v = float(i % 2)
            t = 0.267 + 0.578 * i / detail
            arc(
                [
                    spine(t),
                    wing(t + 0.08, v)[0],
                    wing(t + 0.081, v)[0] + u * width * 0.591,
                ],
                lambda f: 0.0036 * (1 - f * 0.972),
                w,
                barb if i % 4 else bronze,
                5,
                3,
            )


oval(center, X * 0.322, Y * 0.558, Z * 0.341, scale, base, 31, 25, uv(176, 514))
oval(hinge, X * 0.282, Y * 0.242, Z * 0.222, scale, base, 24, 17, uv(314, 436))
for i in range(209):
    a = rf(0, tau)
    z = rf(-0.976, 0.973)
    n = P(cos(a) * sqrt(1 - z * z), sin(a) * sqrt(1 - z * z), z)
    p = center + V((0.317 * n.x, 0.551 * n.y, 0.337 * n.z))
    feather(
        p,
        p + Y * rf(0.041, 0.197) - Z * rf(0.128, 0.242) + n * 0.049,
        n,
        rf(0.023, 0.057),
        base,
    )
for s in sides:
    w = group(f"Wing.{s}")
    oval(
        P(s * 0.259, -0.041, 1.04),
        X * 0.117,
        Y * 0.487,
        Z * 0.226,
        scale,
        w,
        21,
        13,
        uv(221, 502),
    )
    for i in range(13):
        t = i / 12
        p = P(0.348 * s, 0.211 - 0.369 * t, 1.035 - 0.143 * t)
        feather(
            p,
            p + P(0.058 * s, -0.633 + 0.159 * t, -0.264 - 0.133 * t),
            X * s,
            0.091,
            w,
            blue if i % 3 else scale,
            5,
        )
    for j in range(4):
        for i in range(10):
            t = i / 9
            p = P(
                s * (0.291 + 0.031 * j),
                0.316 - 0.682 * t,
                1.229 - 0.068 * j + 0.041 * sin(pi * t),
            )
            feather(
                p,
                p + P(s * 0.029, -0.213, -0.092 - 0.041 * t),
                X * s,
                0.059,
                w,
                scale,
                2,
            )
# The shafts diverge from a single rump joint. Nested tiers keep the rings clear.
for k, (p, r, s, j, e, up, out) in panels.items():
    fan = f"Fan.{s}"
    w = group("Iris" + k)
    line = p - hinge
    top = j in (0, 1, 2, 7, 8)
    a = hinge + P(s * 0.085, -0.059, 0.019)
    b = a + line * 0.379 + P(s * 0.136, -0.46 if top else -0.152, 0.101)
    c = p - up * r * 0.75 - out * 0.126

    def rootline(t):
        return path([a, b, c, p - out * 0.039], t)

    def shaftweight(t):
        return mix(fan, "Iris" + k, ease((t - 0.66) * 3.51))

    tube(rootline, lambda t: 0.029 - 0.016 * t, shaftweight, quill, 18, 7)
    tangent = (p - b).normalized()
    for i in range(6):
        t = 0.083 + 0.108 * i
        start = rootline(t)
        end = rootline(t + 0.273) + e * (0.122 if i % 2 else -0.122) * s
        feather(start, end, out, 0.096, group(fan), blue)
    for i in range(17):
        u = tau * i / 17
        n = e * cos(u) + up * sin(u)
        cross = e * sin(u) - up * cos(u)
        reach = 0.202 if top else 0.178
        feather(
            p - out * 0.048 + n * r * 0.413,
            p
            - out * 0.051
            + n * (r + 0.071)
            + cross * s * 0.062
            + up * (0.033 if top else -0.027),
            out,
            0.063,
            w,
            blue,
            3 if i % 2 else 0,
        )
    # Hammered copper reverse, turned bezel, convex glass and visible reflected faces.
    oval(p - out * 0.027, e * r * 1.087, up * r * 1.087, out * 0.028, bronze, w, 24, 8)
    for u, m in ((1.039, brass), (0.952, bronze)):
        ring(p, e * u * r, up * u * r, 0.006, w, m, 33, 6)
    ring(p - out * 0.044, e * r * 0.716, up * r * 0.716, 0.006, w, bone, 22, 5)
    for i in range(8):
        u = tau * i / 8
        bead(p + (e * cos(u) + up * sin(u)) * r + 0.006 * out, 0.006, w, brass, 6)
    cx, cy, dx, dy = [
        (257, 62, 36, 41),
        (385, 126, 37, 52),
        (479, 458, 39, 51),
        (451, 622, 34, 43),
        (464, 235, 35, 39),
    ][j % 5]

    def disk(t, v):
        x = t * cos(tau * v)
        y = t * sin(tau * v)
        return (
            p + e * x * r * 0.944 + up * y * r * 0.944 + out * 0.003,
            w,
            uv(cx + x * dx, cy - y * dy),
        )

    grid(4, 32, disk, witness, True)
    if s < 0 and j == 10:

        def cloth(t, v):
            q = (
                p
                + e * r * (2 * v - 1) * (0.68 + 0.581 * t)
                + up * r * (0.916 - 2.51 * t + 0.327 * v - 0.14 * t * cos(v * 27))
                + out * (0.047 + 0.016 * sin(v * 29 + t))
            )
            return (
                q,
                mix("Iris" + k, "Sleeve", ease(t * 2)),
                uv(474 + 44 * v, 443 + 27 * t),
            )

        grid(14, 19, cloth, linen, True)
        bead(p + up * 0.102 + out * 0.064, 0.018, w, brass)
        for i in range(11):
            q = cloth(0.971, i / 11)[0]
            arc(
                [q, q + F * 0.021 - Z * 0.035, q + Y * 0.019 - Z * rf(0.051, 0.119)],
                0.0023,
                group("Sleeve"),
                bleach,
                6,
                4,
            )
        continue
    oval(p + out * 0.004, e * r * 0.941, up * r * 0.941, out * 0.016, glass, w, 31, 10)
    tube(
        lambda t: p
        + out * 0.014
        + (e * cos(0.611 + 0.791 * t) + up * sin(0.611 + 0.791 * t)) * r * 0.823,
        lambda t: 0.001 + 0.002 * sin(t * pi),
        w,
        halo,
        10,
        4,
    )
    # Each image has its own pivot under the convex face. In Attack the
    # reflected throat extends then folds before the living beak moves.
    vis = group("Vision" + k)
    src = p - out * 0.026
    arc(
        [
            src + up * r * 0.186 - e * r * s * 0.32,
            src + up * r * 0.29,
            src + up * r * 0.233 + e * r * s * 0.163,
        ],
        0.009,
        vis,
        ghost,
        7,
        5,
    )
    q = src + up * r * 0.205 + e * r * s * 0.159
    oval(q, e * r * 0.217, up * r * 0.182, out * 0.009, ghost, vis, 10, 6)
    bead(q + out * 0.009, 0.009, vis, ghosteye, 5)
    tube(
        lambda t: q + (e * s * 0.146 - up * 0.462) * r * t,
        lambda t: 0.017 * (1 - 0.943 * t),
        vis,
        ghosteye,
        6,
        5,
    )


# Ivory neck. The intermediate rings share two adjacent controls.
def winding(t):
    x = t * 4
    j = min(3, int(x))
    return mix(
        f"Spire.{j}", f"Spire.{j+1}" if j < 3 else "Head", ease((x - j - 0.672) * 3.05)
    )


tube(
    lambda t: path(stem, t),
    lambda t: profile([(0.177,), (0.104,), (0.073,), (0.068,), (0.094,)], t)[0],
    winding,
    neckmat,
    47,
    18,
    lambda t, v: uv(148 + 12 * sin(t * 8) + 9 * cos(v * tau), 382 - 156 * t),
)
for i in range(92):
    t = rf(0.016, 0.932)
    p = path(stem, t)
    direction = (path(stem, t + 0.012) - p).normalized()
    n = Q(direction, rf(0, tau)) @ X
    r = profile([(0.179,), (0.111,), (0.077,), (0.073,), (0.087,)], t)[0]
    pt = p + n * r * 0.966
    tube(
        lambda f: pt - direction * 0.079 * f + n * 0.024 * sin(f),
        lambda f: 0.009 * (1 - 0.981 * f),
        winding(t),
        bleach if i % 3 else nail,
        6,
        5,
    )
w = group("Head")
oval(head, X * 0.112, Y * 0.151, Z * 0.118, neckmat, w, 26, 17, uv(173, 217))
oval(
    head + P(0, 0.076, -0.052),
    X * 0.083,
    Y * 0.093,
    Z * 0.083,
    neckmat,
    w,
    21,
    15,
    uv(178, 226),
)
for s in sides:
    q = head + P(s * 0.073, 0.054, 0.003)
    n = (X * s + F * 0.566).normalized()
    e = Z.cross(n)
    oval(q, n * 0.029, e * 0.049, Z * 0.034, tar, w, 17, 9)
    oval(q + n * 0.022, n * 0.017, e * 0.021, Z * 0.017, eye, w, 17, 9)
    oval(q + n * 0.035, n * 0.006, e * 0.008, Z * 0.014, pupil, w, 13, 7)
    bead(q + n * 0.039 + Z * 0.007, 0.004, w, sun, 6)
    for side in sides:
        tube(
            lambda t: q
            + e * (t - 0.5) * 0.092
            + Z * (0.026 * side * sin(t * pi) - s * (t - 0.5) * 0.029)
            + n * 0.033,
            0.006,
            group(f"Lid.{s}") if side > 0 else w,
            rust,
            14,
            5,
        )

        # Continuous orbital ridges cradle the lacquered irises.
        def rim(t):
            return (
                q
                + e * (t - 0.5) * 0.107
                + Z * ((0.011 + 0.029 * sin(pi * t)) * side - s * (t - 0.5) * 0.027)
                + n * (0.013 + 0.013 * sin(pi * t))
            )

        tube(
            rim,
            lambda t: 0.004 + 0.009 * sin(pi * t),
            w,
            neckmat,
            17,
            7,
            lambda t, v: uv(168 + 13 * t, 217 - 15 * side + 3 * sin(tau * v)),
        )
    for i in range(5):
        pt = q + n * 0.031 + e * rf(-0.026, 0.021) - Z * 0.019
        arc(
            [pt, pt + P(s * 0.009, -0.019, -0.057), pt - Z * rf(0.094, 0.171)],
            lambda t: 0.0026 * (1 - 0.9 * t),
            w,
            rust,
            9,
            4,
        )
    for i in range(15):
        p = head + P(0.069 * s, -0.062, 0.089 - i * 0.008)
        feather(p, p + P(0.031 * s, -0.222, -0.064), X * s, 0.026, w, neckmat)
for m in (0, 1):
    jaw = w if not m else group("Jaw")
    arc(
        [
            head + P(0, 0.115, -0.051),
            head + P(0, 0.172 - 0.03 * m, -0.121),
            head + P(0, 0.179 - 0.018 * m, -0.202),
            beak + Z * 0.03 * m,
        ],
        lambda t: (0.044 - 0.012 * m) * (1 - t * 0.967),
        jaw,
        nail if m else neckmat,
        22,
        12,
    )
for s in sides:
    oval(
        head + P(0.029 * s, 0.184, -0.124),
        X * 0.007,
        Y * 0.012,
        Z * 0.014,
        tar,
        w,
        9,
        6,
    )
q = head + Z * 0.096
w = group("Diadem")
for j in range(3):
    ring(
        q + Z * j * 0.014,
        X * 0.126,
        Y * 0.141,
        0.011 if j == 1 else 0.006,
        w,
        bronze if j == 1 else brass,
    )
for i in range(11):
    a = tau * i / 11
    n = X * cos(a) + Y * sin(a)
    p = q + n * 0.132 + Z * 0.021
    tip = p + n * 0.061 + Z * (0.137 + 0.067 * cos(2.31 * i))
    bead(p, 0.013, w, brass)
    tube(lambda t: p.lerp(tip, t), lambda t: 0.012 * (1 - 0.967 * t), w, bone, 10, 6)
    hit = p.lerp(tip, 0.578)
    for s in sides:
        arc(
            [hit, hit + X * 0.022 * s + Z * 0.008, hit + X * 0.037 * s + Z * 0.029],
            lambda t: 0.005 * (1 - 0.964 * t),
            w,
            brass,
            6,
            4,
        )
    bead(tip, 0.005, w, brass, 6)

for n, (a, b, c, s) in legs.items():
    foot = group(n + ".Foot")
    lower = group(n + ".Lower")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: 0.114 - 0.081 * t,
        group(n),
        scale,
        14,
        11,
        lambda t, v: uv(244 + 31 * v, 502 + 97 * t),
    )
    oval(b, X * 0.046, Y * 0.054, Z * 0.071, neckmat, lower, 13, 8, uv(242, 628))
    arc(
        [b, b.lerp(c, 0.571) - Y * 0.013, c],
        lambda t: 0.034 - 0.012 * sin(pi * t),
        lower,
        neckmat,
        18,
        11,
    )
    for i in range(18):
        p = b.lerp(c, (i + 0.5) / 19) + F * 0.01
        ring(
            p,
            X * 0.027,
            (b - c).cross(X).normalized() * 0.024,
            0.004,
            lower,
            nail,
            9,
            4,
        )
    oval(
        c - Z * 0.023,
        X * 0.046,
        Y * 0.064,
        Z * 0.0435,
        neckmat,
        foot,
        11,
        8,
        uv(259, 774),
    )
    for i in range(-1, 3):
        d = Q(Z, i * 0.586) @ F if i < 2 else Y
        tip = c + d * (0.194 + 0.041 * (i == 0)) - Z * 0.051
        arc(
            [c, c + d * 0.093 - Z * 0.049, tip],
            lambda t: 0.02 - 0.01 * t,
            foot,
            neckmat,
            14,
            8,
        )
        bead(c + d * 0.093 - Z * 0.049, 0.016, foot, nail, 8)
        arc(
            [tip, tip + d * 0.026 + Z * 0.005, tip + d * 0.063 - Z * 0.013],
            lambda t: 0.011 * (1 - 0.932 * t),
            foot,
            tar,
            8,
            5,
        )
# Broken vanes drape down from the wing tips.
for s in sides:
    for i in range(41):
        u = rf(-0.176, 0.569)
        p = P(s * rf(0.249, 0.332), -u, rf(0.962, 1.134))
        feather(
            p,
            p + P(s * rf(0.046, 0.117), -0.329, -rf(0.285, 0.519)),
            X * s,
            rf(0.041, 0.069),
            group(f"Wing.{s}"),
            blue if i % 3 else scale,
            5,
        )
    for j in range(65):
        t = rf(0.039, 0.97)
        p = path(stem, t)
        direction = (path(stem, t + 0.012) - p).normalized()
        n = Q(direction, s * rf(0.153, 2.94)) @ X
        r = profile([(0.179,), (0.111,), (0.077,), (0.073,), (0.087,)], t)[0]
        pt = p + n * r * 0.932
        tube(
            lambda f: pt - direction * 0.067 * f + n * 0.021 * sin(f * 1.42),
            lambda f: 0.0049 * (1 - 0.861 * f),
            winding(t),
            bleach,
            5,
            4,
        )
h.finish("The witness glasses")
counts = (120, 38, 90, 24, 100, 76)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 90 for v in args))

    breath = (name == "Idle") * sin(p)
    walk = name == "Move"
    strut = walk * sin(p)
    bob = walk * sin(2 * p)
    gaze = beat("Idle", 0.211, 0.389, 0.471, 0.724)
    fan = at(3, 21, 43, 64)
    draw = at(12, 35, 37, 45)
    cast = at(18, 23, 34, 38)
    sting = at(35, 46, 48, 66)
    step = at(21, 34, 52, 78)
    shiver = at(48, 55, 56, 71)
    pain = beat("Hit", 0, 0.228, 0.341, 0.816)
    cry = beat("Victory", 0.094, 0.406, 0.58, 0.911)
    plume = beat("Victory", 0.411, 0.612, 0.671, 0.983)
    kneel = beat("Yield", 0.031, 0.581)
    fold = beat("Yield", 0.419, 0.908)
    blink = (
        beat("Idle", 0.132, 0.168, 0.182, 0.219)
        + beat("Idle", 0.712, 0.751, 0.783, 0.829)
        + pain
        + fold
    )
    root = P(
        0.021 * breath + 0.037 * strut + 0.043 * pain - 0.041 * fold,
        0.216 * step
        + 0.144 * sting
        - 0.043 * draw
        - 0.074 * pain
        - 0.061 * cry
        - 0.054 * kneel,
        0.017 * breath
        - 0.043 * walk
        + 0.026 * bob
        - 0.107 * sting
        - 0.046 * draw
        - 0.124 * pain
        + 0.019 * cry
        - 0.28 * kneel
        - 0.063 * fold,
    )
    bq = Q(
        Z,
        0.067 * strut
        + 0.057 * gaze
        + 0.128 * draw
        + 0.173 * pain
        + 0.216 * plume
        - 0.116 * fold,
    ) @ Q(
        X,
        0.054 * bob
        - 0.144 * draw
        + 0.216 * sting
        - 0.172 * pain
        - 0.117 * cry
        + 0.087 * kneel,
    )
    key("Root", bq, root)
    parent = bq
    # The bend rolls along the neck and unfurls in the sagittal plane.
    for j in range(4):
        v = stem[j + 1] - stem[j]
        final = v.rotation_difference(
            P(0, 1, [0.071, -0.159, -0.56, -0.841][j]).normalized()
        )
        local = Q(
            Z,
            (0.133 + j * 0.076) * gaze
            + 0.086 * breath
            - 0.119 * pain
            + 0.327 * plume
            - 0.421 * fold,
        ) @ Q(
            X,
            (0.086 if j % 2 else -0.063) * breath
            + 0.091 * strut
            + (0.214 if j % 2 else -0.162) * draw
            + 0.349 * shiver
            - 0.233 * pain
            - 0.136 * cry
            + [1.028, 1.819, 1.273, 0.387][j] * fold,
        )
        q = (bq @ local).slerp(final, sting)
        key(f"Spire.{j}", parent.inverted() @ q)
        parent = q
    look = (
        bq
        @ Q(
            Z,
            0.912 * gaze + 0.139 * breath - 0.207 * draw + 0.451 * plume - 0.363 * fold,
        )
        @ Q(X, 0.11 * bob + 0.274 * draw - 0.196 * pain - 0.47 * cry + -0.102 * fold)
    ).slerp(Q(X, -0.674), sting)
    key("Head", parent.inverted() @ look)
    key(
        "Jaw",
        Q(X, 0.161 * gaze + 0.397 * draw + 0.129 * pain + 0.47 * cry + 0.136 * shiver),
    )
    key(
        "Diadem",
        Q(
            Y,
            0.076 * breath + 0.143 * strut - 0.144 * sting + 0.18 * pain + 0.128 * fold,
        ),
    )
    for s in sides:
        key(f"Lid.{s}", Q(Y, s * 0.41 * blink), -Z * 0.03 * blink)
        key(
            f"Wing.{s}",
            Q(
                Y,
                s
                * (
                    -0.084 * breath
                    + 0.063 * strut
                    - 0.251 * fan
                    - 0.321 * sting
                    - 0.436 * pain
                    - 0.922 * cry
                    - 0.494 * kneel
                ),
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Z,
                s
                * (
                    0.041 * strut
                    - 0.166 * fan
                    + 0.189 * pain
                    - 0.24 * cry
                    + 0.304 * fold
                ),
            )
            @ Q(
                Y,
                s
                * (
                    0.021 * breath
                    + 0.061 * bob
                    + 0.126 * fan
                    - 0.142 * shiver
                    - 0.187 * pain
                    + 0.316 * cry
                    + 0.066 * fold
                ),
            ),
        )
    key(
        "Sleeve",
        Q(
            X,
            0.049 * breath
            + 0.236 * strut
            + 0.332 * sting
            - 0.087 * draw
            - 0.149 * fold,
        ),
    )
    for k, (point, r, s, j, e, up, out) in panels.items():
        key(
            "Iris" + k,
            Q(
                up,
                s
                * (
                    0.045 * breath
                    + 0.089 * bob
                    + 0.041 * sin(j + p) * walk
                    - 0.32 * fan
                    + 0.118 * shiver
                    + 0.207 * pain
                    + 0.339 * plume
                    + 0.214 * kneel
                ),
            ),
        )
        if s < 0 and j == 10:
            continue
        key(
            "Vision" + k,
            Q(out, s * (0.736 * cast - 1.413 * at(23, 30, 31, 37))),
            out * 0.041 * cast - up * r * 0.467 * at(23, 30, 31, 37),
        )
    for n, (a, b, c, s) in legs.items():
        g = (t + 0.5 * (s > 0)) % 1
        v = min(1, g / 0.45)
        stride = 0.167 * (
            (1 - 2 * ease(v)) if g < 0.45 else (2 * (g - 0.45) / 0.55 - 1)
        )
        high = 0.118 * sin(pi * v) * walk
        high += (
            0.14 * (at(20, 28, 28, 36) + at(52, 63, 63, 75)) * (s < 0)
            + 0.137 * pain * (s > 0)
            + 0.136 * cry * (s < 0)
        )
        goal = c + P(
            0.073 * s * kneel,
            0.416 * at(20, 36, 52, 75) * (s < 0) + stride * walk - 0.083 * kneel,
            high,
        )
        top, bottom, slide = solve(
            a, b, c, center + root + bq @ (a - center), goal, Y + X * s * 0.334
        )
        key(n, bq.inverted() @ top, bq.inverted() @ slide)
        key(n + ".Lower", top.inverted() @ bottom)
        key(n + ".Foot", bottom.inverted() @ Q(X, high * 0.718))


bake(rig, counts, pose)
