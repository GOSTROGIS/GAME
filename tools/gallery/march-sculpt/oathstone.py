"""Oathstone Boar · measured burden.
blender -t 1 -b -P oathstone.py -- original.glb /tmp/oathstone_boar/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["geometry_0"]
assert len(old.data.vertices) == 51952
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Oathstone Boar"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "hips":
        bones.remove(bone)
F = -Y
rng = random.Random(6839)
rf = rng.uniform
sides = (-1, 1)
bones["hips"].name = "Root"
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/cairn-beasts/oathstone-boar-v1.png"
)
h.front = scale = paint("Grave granite", art)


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
eye = ink("Amber eye", (0.724, 0.313, 0.023), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(x, y):
    return x / 800, 1 - y / 533


root = V((0, 0.035, 0.787))
neck = V((0, -0.486, 0.868))
head = V((0, -0.898, 0.714))
tail = V((0, 1.015, 0.883))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.171
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.386 - Z * 0.239, "Neck")
joint("Tail", tail, tail + Y * 0.274 - Z * 0.154, "Root")
joint("Brush", tail + Y * 0.274 - Z * 0.154, tail + Y * 0.597 - Z * 0.271, "Tail")
legs = {}
for s in sides:
    k = f".{s}"
    a = head + V((s * 0.183, -0.047, -0.128))
    joint("Jaw" + k, a, a + F * 0.293 - Z * 0.105, "Head")
    p = head + V((s * 0.267, -0.266, 0.01))
    joint("Eye" + k, p, p + Z * 0.045, "Head")
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a, b, c = (
                V((s * 0.323, -0.425, 0.839)),
                V((s * 0.519, -0.223, 0.501)),
                V((s * 0.579, -0.677 - 0.061 * s, 0.172)),
            )
        else:
            a, b, c = (
                V((s * 0.293, 0.684, 0.821)),
                V((s * 0.392, 0.338, 0.559)),
                V((s * 0.46, 0.873 + 0.087 * s, 0.172)),
            )
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, c + F * 0.129 - Z * 0.111, label + ".Lower")
        legs[label] = a, b, c, s, f
home = V((0, -0.293, 0.692))
for i in range(13):
    joint(f"Vow.{i}", home, home + Z * 0.039, "Root")
h.sculpt()
rooted = group("Root")
face = group("Head")
stone = layer("Promise slabs", 0.647, 0.093)
tusk = layer("Inscribed tusk", 0.547, 0.12)
pelt = layer("Stone pelt", 0.728, 0.016)
sole = layer("Basalt cloven hoof", 0.626, 0.113)
char = ink("Open cleft", (0.009, 0.006, 0.005), 0.696)
lichen = ink("Grave lichen", (0.123, 0.114, 0.06), 0.811)
scar = ink("Weathered quartz", (0.261, 0.207, 0.156), 0.593)
ash = ink("Oath furrow", (0.036, 0.027, 0.022), 0.711)
shadow = ink("Dark socket", (0.008, 0.005, 0.004), 0.67)
burn = ink("Amber seam", (0.992, 0.277, 0.035), 0.32, 0.039, 1.634)
glow = ink("Furrow light", (0.968, 0.317, 0.048), 0.372, 0.11, 0.971, 0.24)


def chips(p, x, y, depth, w, patch=None, m=stone, n=8, vanes=False):
    # Three asymmetric weathered fracture planes. Each face receives
    # independent projection and flat shading, with a mineral bevel.
    start = len(h.faces)
    normal = x.cross(y).normalized()
    patch = patch or rng.choice(
        [(373, 167), (392, 131), (515, 246), (310, 248), (485, 340), (598, 206)]
    )
    wobble = [rf(0.906, 1.083) for i in range(n)]
    tilt = rf(-0.14, 0.14)

    def surface(t, v):
        a = tau * v
        u, v0 = cos(a), sin(a)
        r, height = profile(
            [
                (0.001, -0.832),
                (0.863, -0.5),
                (1, 0.381),
                (0.939, 0.641),
                (0.826, 0.931),
                (0.001, 1.007),
            ],
            t,
        )
        r *= wobble[round(v * n) % n]
        d = height + tilt * u * r
        return (
            p + x * u * r + y * v0 * r + normal * depth * d,
            w,
            uv(patch[0] + 22 * u * r, patch[1] - 18 * v0 * r - 7 * d),
        )

    grid(5, n, surface, m)
    h.flat.update(range(start, len(h.faces)))
    if vanes:
        q = p + normal * depth * 1.004
        arc(
            [
                q - x * 0.527 + y * 0.18,
                q - x * 0.23 + y * 0.09,
                q + y * 0.11,
                q + x * 0.379 - y * 0.246,
                q + x * 0.693 - y * 0.313,
            ],
            0.0032,
            w,
            char,
            8,
            4,
        )
        for j in range(4):
            c = q + X * rf(-0.019, 0.019) + y * rf(0.123, 0.662)
            bead(c, rf(0.003, 0.008), w, lichen, 6)


# Swept barrel. The rump is narrower than the storm of plates around the neck.
stations = [
    (-0.887, 0.78, 0.177, 0.21),
    (-0.674, 0.826, 0.442, 0.456),
    (-0.416, 0.876, 0.493, 0.517),
    (-0.144, 0.863, 0.51, 0.493),
    (0.213, 0.794, 0.477, 0.429),
    (0.578, 0.787, 0.43, 0.406),
    (0.821, 0.754, 0.39, 0.384),
    (1.018, 0.73, 0.279, 0.316),
    (1.119, 0.721, 0.007, 0.011),
]


def skin(t, v):
    a = tau * v
    y, z, r, d = profile(stations, t)
    bump = 0.012 * sin(19 * a + 3 * t) * sin(pi * t)
    return (
        V(((r + bump) * sin(a), y, z + (d + bump) * cos(a))),
        rooted,
        uv(519 + 34 * sin(a), 242 + 78 * t),
    )


grid(39, 58, skin, pelt)
for i in range(6):
    t = 0.11 + 0.151 * i
    for j in range(-3, 4):
        v = 0.082 * (j + 0.43 * (i % 2))
        a = tau * v
        q, w, _ = skin(t, v)
        x = X * cos(a) - Z * sin(a)
        y = (skin(t + 0.023, v)[0] - skin(t - 0.023, v)[0]).normalized()
        chips(
            q,
            x * rf(0.148, 0.201),
            y * rf(0.155, 0.204),
            rf(0.071, 0.126),
            w,
            vanes=(i + j) % 4 == 0,
        )
for s in sides:
    # Monument splinters above the paired shoulder blades.
    for i in range(3):
        q = V((s * (0.377 + 0.017 * i), -0.514 + 0.149 * i, 1.177))

        def splinter(t, v):
            a = tau * v
            r = 0.11 - 0.068 * t
            p = q + V(
                (
                    s * (0.076 * t + r * cos(a)),
                    r * sin(a) * 1.22 + 0.087 * t,
                    t * (0.528 - 0.061 * i) + 0.043 * cos(a) * t * t,
                )
            )
            return p, rooted, uv(458 + 8 * cos(a), 161 - 94 * t)

        start = len(h.faces)
        grid(4, 7, splinter, stone)
        h.flat.update(range(start, len(h.faces)))
        c = q + V((s * 0.076, 0.087, 0.528 - 0.061 * i))
        chips(c, X * 0.046, Y * 0.051, 0.021, rooted)
        tube(lambda t: splinter(t, 0.562)[0], 0.0031, rooted, scar, 6, 4)
# Snout descends under an interlocked front vault of slate.
oval(
    neck + F * 0.123,
    X * 0.404,
    Y * 0.384,
    Z * 0.36,
    pelt,
    group("Neck"),
    28,
    18,
    uv(302, 219),
)


def skull(t, v):
    a = tau * v
    y, z, r, d = profile(
        [
            (-0.58, -0.383, 0.024, 0.026),
            (-0.556, -0.376, 0.138, 0.137),
            (-0.45, -0.31, 0.18, 0.194),
            (-0.267, -0.174, 0.302, 0.251),
            (-0.121, -0.049, 0.365, 0.316),
            (0.074, 0.089, 0.396, 0.39),
            (0.264, 0.129, 0.368, 0.299),
        ],
        t,
    )
    return (
        head + V((r * sin(a), y, z + d * cos(a))),
        face,
        uv(268 + 49 * sin(a), 408 - 194 * t),
    )


grid(34, 44, skull, pelt)
for i in range(5):
    t = 0.284 + i * 0.144
    for j in [-1, 0, 1]:
        v = j * 0.108
        p = skull(t, v)[0]
        y = (skull(t + 0.03, v)[0] - skull(t - 0.03, v)[0]).normalized()
        x = (skull(t, v + 0.03)[0] - skull(t, v - 0.03)[0]).normalized()
        chips(
            p, x * (0.059 + 0.017 * i), y * 0.169, 0.039 + 0.012 * i, face, vanes=j == 0
        )
snout = head + V((0, -0.562, -0.336))
d = (F - Z * 0.297).normalized()
z = d.cross(X)
oval(snout, X * 0.171, d * 0.078, z * 0.136, stone, face, 26, 13, uv(220, 378))
arc(
    [
        snout + z * 0.12 + d * 0.029,
        snout + z * 0.044 + d * 0.079,
        snout - z * 0.069 + d * 0.064,
        snout - z * 0.129 + d * 0.012,
    ],
    0.009,
    face,
    char,
)
for s in sides:
    k = f".{s}"
    p = snout + d * 0.065 + X * s * 0.083 + z * 0.01
    oval(p, X * 0.038, d * 0.016, z * 0.059, shadow, face)
    ring(p + d * 0.006, X * 0.039, z * 0.058, 0.009, face, ash, 16)
    p = head + V((s * 0.273, -0.264, 0.007))
    n = (X * s * 0.757 + F * 0.646).normalized()
    x = Z.cross(n)
    oval(p, x * 0.101, n * 0.058, Z * 0.069, shadow, face, 18, 12)
    q = p + n * 0.051
    oval(q, x * 0.045, n * 0.026, Z * 0.021, eye, group("Eye" + k), 17, 9)
    oval(q + n * 0.019, x * 0.021, n * 0.014, Z * 0.018, pupil, group("Eye" + k))
    bead(q + n * 0.034 + Z * 0.006, 0.0058, group("Eye" + k), sun)
    chips(
        p + Z * 0.058 + n * 0.043,
        (x + Z * s * 0.217) * 0.169,
        -Z * 0.053,
        0.054,
        face,
        vanes=True,
    )
    chips(p - Z * 0.049 + n * 0.014, x * 0.128, -Z * 0.042, 0.046, face)
    jaw = group("Jaw" + k)
    a = head + V((s * 0.226, -0.147, -0.209))
    oval(a, X * 0.147, Y * 0.231, Z * 0.127, pelt, jaw, 21, 13, uv(369, 299))
    for j in range(3):
        chips(
            a + V((s * 0.097, -0.031 + 0.098 * j, 0.022)),
            Y * s * 0.108,
            Z * 0.106,
            0.074,
            jaw,
        )
    for j in range(2):
        points = (
            [
                (0.21, 0.197, -0.187),
                (0.353, 0.336, -0.253),
                (0.455, 0.551, -0.312),
                (0.423, 0.739, -0.28),
                (0.287, 0.908, -0.165),
            ]
            if j == 0
            else [
                (0.315, 0.102, -0.144),
                (0.51, 0.18, -0.178),
                (0.587, 0.321, -0.119),
                (0.638, 0.397, -0.036),
            ]
        )
        pts = [head + V((s * x, -y, z)) for x, y, z in points]
        w = jaw if not j else face

        def tine(t, v):
            p = path(pts, t)
            normal = (
                path(pts, min(1, t + 0.012)) - path(pts, max(0, t - 0.012))
            ).normalized()
            x = normal.cross(Z).normalized()
            y = normal.cross(x)
            r = (0.122 - 0.119 * t**1.664) * (0.655 if j else 1)
            a = tau * v
            r *= 1 + 0.038 * cos(3 * a + t * 12) + 0.053 * cos(29 * t + a)
            return (
                p + (x * sin(a) - y * cos(a)) * r,
                w,
                uv(128 + 41 * t, 389 + 12 * sin(a) - 12 * t),
            )

        start = len(h.faces)
        grid(27, 11, tine, tusk)
        h.flat.update(range(start, len(h.faces)))
        for t in [0.166, 0.234, 0.496, 0.711]:
            tube(
                lambda v: tine(t + 0.014 * sin(v * 17), v)[0],
                0.0035 if t < 0.3 else 0.0021,
                w,
                ash,
                16,
                4,
            )
        for i in range(6):
            v = 0.17 * i
            tube(
                lambda t: tine(0.24 + 0.51 * t, v + 0.027 * sin(13 * t + i))[0],
                0.002,
                w,
                scar,
                12,
                4,
            )


# Armoured taper from rump to the short ash brush.
def brush(t):
    return tail + V((0.096 * sin(t * 3), 0.645 * t, -0.127 * t - 0.212 * t * t))


def ew(t):
    return mix("Tail", "Brush", ease((t - 0.271) / 0.352))


tube(
    brush,
    lambda t: 0.087 - 0.032 * t,
    ew,
    pelt,
    23,
    12,
    lambda t, v: uv(665 + 54 * t, 225 + 8 * cos(v * tau)),
)
for i in range(7):
    t = 0.071 + i * 0.146
    chips(brush(t), X * 0.083, (Y - Z * 0.473) * 0.092, 0.068, ew(t))
for label, (a, b, c, s, f) in legs.items():
    upper, lower, foot = [group(label + name) for name in ("", ".Lower", ".Foot")]
    oval(a, X * 0.254, Y * 0.269, Z * 0.329, pelt, upper, 26, 16, uv(491, 258))
    for side in range(6):
        angle = tau * side / 6
        q = a + V((s * 0.213, 0.161 * cos(angle), 0.213 * sin(angle)))
        chips(q, Y * s * 0.153, Z * 0.162, 0.081, upper, vanes=side % 3 == 1)
    for j, (u, v, w) in enumerate([(a, b, upper), (b, c, lower)]):
        d = (v - u).normalized()
        x = d.cross(X).normalized()
        y = d.cross(x)

        def shin(t, r):
            alpha = tau * r
            size = (
                0.191
                - 0.049 * j
                - 0.047 * t
                + 0.013 * cos(16 * t)
                + 0.008 * sin(6 * alpha)
            )
            return (
                u.lerp(v, t) + (x * sin(alpha) - y * cos(alpha)) * size,
                w,
                uv(515 + 23 * cos(alpha), 271 + 93 * t),
            )

        grid(17, 23, shin, pelt)
        for i in range(4):
            for l in range(6):
                phi = (l + i * 0.5) * tau / 6
                tangent = x * cos(phi) + y * sin(phi)
                p = shin(0.136 + i * 0.217, phi / tau)[0]
                chips(
                    p,
                    tangent * (0.111 - 0.032 * j),
                    d * 0.094,
                    0.025,
                    w,
                    vanes=i == 1 and l == 1,
                )
    oval(b, X * 0.163, Y * 0.167, Z * 0.163, stone, lower, 14, 11, uv(511, 314))
    oval(c, X * 0.121, Y * 0.132, Z * 0.113, stone, foot, 15, 9, uv(487, 378))
    for side in sides:

        def cloven(t, v):
            a = tau * v
            z, r, b = profile(
                [
                    (0.0, 0.002, 0.055),
                    (0.0, 0.093, 0.069),
                    (0.042, 0.099, 0.068),
                    (0.114, 0.087, 0.053),
                    (0.176, 0.063, 0.015),
                    (0.209, 0.014, 0.006),
                ],
                t,
            )
            q = (
                c
                + Z * (max(0, z) - 0.1716)
                + X * (r * sin(a) + side * (0.046 + 0.042 * (1 - t)))
                + F * (b + 1.71 * r * cos(a))
            )
            return q, foot, uv(439 + 14 * sin(a), 455 - 41 * t)

        start = len(h.faces)
        grid(12, 13, cloven, sole)
        h.flat.update(range(start, len(h.faces)))
        tube(lambda v: cloven(0.29, v)[0], 0.0045, foot, ash, 15, 4)
        for i in range(4):
            tube(lambda t: cloven(t, i / 4)[0], 0.0022, foot, scar, 7, 4)
# Broken writing is exposed a few characters at a time along the ground.
for i in range(13):
    w = group(f"Vow.{i}")
    base = len(h.verts)
    d = 0.115
    points = [
        home + Y * d * 0.501,
        home + Y * 0.026 + X * rf(-0.021, 0.021),
        home + X * rf(-0.018, 0.018),
        home - Y * d * 0.501,
    ]
    arc(points, 0.006, w, burn, 9, 5)
    arc(points, 0.014, w, glow, 9, 5)
    for j in range(3):
        q = points[j]
        v = X * rf(0.031, 0.074) * rng.choice(sides)
        arc(
            [q, q + v * 0.477 - Y * 0.013, q + v + Y * 0.016],
            lambda t: 0.004 * (1 - t),
            w,
            burn,
            6,
            4,
        )
        bead(q + v + Z * rf(0.01, 0.065), rf(0.002, 0.005), w, burn, 6)
    for j in range(base, len(h.verts)):
        h.verts[j] = home + (h.verts[j] - home) * 0.019
for point in h.verts:
    point.z = max(0.0004, point.z)
h.finish("A broken promise")
counts = (94, 32, 84, 22, 84, 64)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    walk = name == "Move"
    stride = sin(p) * walk
    bob = cos(2 * p) * walk
    sniff = beat("Idle", 0.144, 0.274, 0.469, 0.762)

    def at(*frames):
        return beat("Attack", *(i / 84 for i in frames))

    scrape = at(4, 14, 18, 26)
    load = at(9, 24, 25, 35)
    shove = at(23, 39, 43, 70)
    slam = at(31, 39, 40, 49)
    recoil = at(40, 48, 51, 63)
    pant = sin(p * 9) * shove
    shock = beat("Hit", 0, 0.182, 0.257, 0.579)
    flinch = beat("Hit", 0.196, 0.482, 0.542, 1)
    roar = beat("Victory", 0.036, 0.375, 0.538, 0.877)
    snort = beat("Victory", 0.438, 0.697, 0.735, 0.913)
    sink = beat("Yield", 0, 0.584)
    lie = beat("Yield", 0.387, 0.851)
    dull = beat("Yield", 0.719, 0.975)
    shift = V(
        (
            0.027 * stride
            + 0.042 * scrape
            - 0.061 * shock
            + 0.081 * flinch
            - 0.131 * lie,
            0.076 * load
            - 0.679 * shove
            - 0.071 * slam
            + 0.083 * shock
            + 0.124 * flinch
            - 0.044 * roar
            + 0.084 * sink,
            -0.028 * walk
            + 0.018 * bob
            + 0.013 * idle
            - 0.074 * load
            - 0.026 * shove
            - 0.014 * slam
            + 0.014 * pant
            - 0.092 * shock
            - 0.083 * flinch
            + 0.061 * roar
            - 0.058 * snort
            - 0.108 * sink
            - 0.114 * lie,
        )
    )
    bodyQ = (
        Q(
            Z,
            0.047 * stride
            + 0.033 * scrape
            - 0.131 * shock
            + 0.118 * flinch
            - 0.11 * roar
            + 0.138 * lie,
        )
        @ Q(Y, 0.047 * stride - 0.084 * scrape + 0.066 * flinch - 0.164 * lie)
        @ Q(
            X,
            0.035 * bob
            + 0.023 * load
            - 0.055 * shove
            - 0.051 * slam
            + 0.088 * flinch
            - 0.128 * roar
            + 0.081 * snort
            + 0.045 * sink,
        )
    )
    key("Root", bodyQ, shift)
    key(
        "Neck",
        Q(
            X,
            0.021 * idle
            + 0.038 * bob
            - 0.116 * sniff
            + 0.066 * load
            - 0.049 * slam
            - 0.217 * recoil
            - 0.164 * shock
            - 0.316 * roar
            + 0.119 * snort
            - 0.102 * sink
            - 0.071 * lie,
        )
        @ Q(
            Z,
            0.124 * sniff - 0.047 * stride + 0.127 * shock + 0.117 * roar - 0.198 * lie,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.024 * idle
            - 0.087 * sniff
            - 0.035 * bob
            - 0.117 * scrape
            + 0.061 * load
            - 0.049 * slam
            - 0.116 * recoil
            + 0.121 * shock
            - 0.093 * flinch
            - 0.383 * roar
            + 0.167 * snort
            + 0.057 * dull,
        )
        @ Q(
            Y,
            0.116 * sniff + 0.072 * stride - 0.091 * shock + 0.087 * snort + 0.21 * lie,
        ),
    )
    for s in sides:
        k = f".{s}"
        split = (
            0.036 * idle
            + 0.102 * sniff
            + 0.053 * walk
            + 0.248 * scrape
            + 0.16 * load
            + 0.069 * slam
            + 0.288 * recoil
            + 0.096 * shock
            + 0.167 * flinch
            + 0.464 * roar
            + 0.116 * snort
            + 0.147 * dull
        )
        key("Jaw" + k, Q(Z, s * split) @ Q(X, 0.222 * split))
        key(
            "Eye" + k,
            Q(
                Z,
                -0.178 * sniff
                - 0.068 * stride
                + 0.112 * shock
                + 0.053 * load
                - 0.111 * roar,
            )
            @ Q(Y, 0.184 * s * lie),
        )
    key(
        "Tail",
        Q(
            Z,
            0.146 * idle
            + 0.311 * sniff
            - 0.226 * stride
            + 0.312 * scrape
            - 0.157 * roar
            + 0.174 * flinch
            + 0.259 * lie,
        )
        @ Q(
            X,
            0.084 * idle
            + 0.141 * walk
            + 0.342 * shove
            + 0.217 * shock
            + 0.321 * roar
            - 0.218 * lie,
        ),
    )
    key(
        "Brush",
        Q(
            Z,
            -0.111 * idle
            - 0.296 * sniff
            - 0.132 * stride
            - 0.217 * recoil
            + 0.254 * roar
            - 0.222 * lie,
        ),
    )
    for label, (a, b, c, s, f) in legs.items():
        phase = ((t + (0.25 if s * f > 0 else 0.75)) % 1) * 2
        slide = 0.143 * (
            (1 - 2 * ease(phase) + 2 * phase * (phase - 1) * (2 * phase - 1))
            if phase < 1
            else 2 * phase - 3
        )
        rise = 0.096 * walk * max(0, sin(pi * phase))
        j = 0 if s * f > 0 else 1
        l = 23 + j * 8
        r = 50 + j * 9
        travel = at(l, l + 8, r, r + 9)
        step = at(l, l + 4, l + 4, l + 8) + at(r, r + 4, r + 4, r + 9)
        rise += (
            0.131 * step
            + 0.12 * roar * (f < 0)
            + 0.094 * scrape * (s == -1 and f == -1)
        )
        target = c + V(
            (
                s * (0.066 * sink + 0.067 * lie),
                -0.689 * travel
                + slide * walk
                + 0.12 * scrape * (s == -1 and f == -1)
                + 0.156 * sink * f,
                rise,
            )
        )
        origin = root + shift + bodyQ @ (a - root)
        top, lower, extra = solve(
            a, b, c, origin, target, Y * (-f) + X * s * (0.371 + 0.541 * lie)
        )
        key(label, bodyQ.inverted() @ top, bodyQ.inverted() @ extra)
        key(label + ".Lower", top.inverted() @ lower)
        key(label + ".Foot", lower.inverted() @ Q(X, -0.913 * rise))
    for i in range(13):
        factor = max(0.001, at(4 + 1.46 * i, 8 + 1.46 * i, 31 + i, 38 + i))
        label = f"Vow.{i}"
        q = V((0, -1.122 - 0.115 * i, 0.056))
        key(
            label,
            bodyQ.inverted(),
            (
                bodyQ.inverted() @ (q - root - shift) - (home - root)
                if factor > 0.001
                else V()
            ),
        )
        bone = rig.pose.bones[label]
        bone.scale = (factor / 0.019,) * 3
        bone.keyframe_insert(
            "scale",
            frame=round(
                counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
                * t
            ),
        )


bake(rig, counts, pose)
