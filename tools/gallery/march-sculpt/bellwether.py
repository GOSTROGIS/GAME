"""Snow Bellwether · The voices inside the wool.
blender -b -t 1 -P bellwether.py -- /tmp/snow_bellwether/model.glb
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
rng = random.Random(1593)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/snow_bellwether.png"
)
h.front = scale = paint("Black fleece", art)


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


arm = bpy.data.armatures.new("Low voices")
rig = h.rig = bpy.data.objects.new("Snow Bellwether", arm)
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


oat = layer("Ash wool", 0.71, 0.06)
beard = layer("Guard locks", 0.83, 0.03)
skin = layer("Rose hide", 0.669, 0.014)
bell = layer("Bell metal", 0.358, 0.541)
chalk = layer("Frost wool", 0.533, 0.071)
briar = ink("Peat", (0.041, 0.027, 0.021), 0.809)
grey = ink("Tipped wool", (0.153, 0.129, 0.091), 0.73)
ear = ink("Ear", (0.264, 0.095, 0.057), 0.717)
wine = ink("Snout", (0.171, 0.054, 0.032), 0.621)
lash = ink("Wet fur", (0.036, 0.019, 0.014), 0.496)
milk = ink("Blind pearl", (0.513, 0.493, 0.443), 0.231, 0.153, 0.111)
frost = ink("Frost", (0.683, 0.713, 0.693), 0.293, 0.213, 0.108)
ice = ink("Clear ice", (0.531, 0.646, 0.694), 0.147, 0.254, 0.176, 0.541)
shard = ink("Shed snow", (0.61, 0.716, 0.803), 0.347, 0.111, 0.439)
slate = ink("Clouded ice", (0.23, 0.268, 0.275), 0.552)
horn = ink("Black horn", (0.061, 0.029, 0.018), 0.389)
bright = ink("Melted gold", (0.518, 0.241, 0.037), 0.319, 0.487, 0.131)
base = group("Root")
axis = P(0, 0.002, 0.981)
root.head = axis
root.tail = axis + Z * 0.219
throat = P(0, 0.604, 1.147)
face = P(0, 0.984, 1.743)
pivot = P(0, 1.128, 1.259)
joint("Neck", throat, face, "Root")
joint("Head", face, face + F * 0.182, "Neck")
joint("Jaw", face + P(0, 0.012, -0.118), face + P(0, 0.185, -0.243), "Head")
joint("Bell", pivot, pivot - Z * 0.356, "Root")
joint("Clapper", pivot - Z * 0.134, pivot - Z * 0.496, "Bell")
legs = {}
choir = {}
for s in sides:
    k = f".{s}"
    joint(
        "Ear" + k,
        face + P(s * 0.134, 0.003, 0.024),
        face + P(s * 0.441, 0.021, -0.072),
        "Head",
    )
    joint(
        "Lid" + k,
        face + P(s * 0.11, 0.138, 0.038),
        face + P(s * 0.17, 0.136, 0.011),
        "Head",
    )
    for j, n in enumerate(("Fore", "Middle", "Hind")):
        n += k
        a = P(
            s * (0.259 if j == 1 else 0.202),
            [0.642, -0.083, -0.736][j],
            [0.928, 0.964, 0.923][j],
        )
        b = P(
            s * (0.297 if j == 1 else 0.245),
            [0.411, 0.253, -0.982][j],
            [0.478, 0.478, 0.504][j],
        )
        c = P(
            s * (0.318 if j == 1 else 0.268),
            [0.742, -0.054, -0.719][j] + s * (0 if j == 1 else 0.073),
            0.106,
        )
        legs[n] = (a, b, c, s, j)
        joint(n, a, b, "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, c + P(0, 0.092, -0.059), n + ".Lower")
        point = P(s * 0.412, 0.45 - 0.426 * j, [1.231, 0.958, 1.261][j])
        choir[n] = point
        joint("Witness." + n, point, point + X * 0.073 * s, "Root")
        joint(
            "Voice." + n,
            point + P(s * 0.082, 0, -0.032),
            point + P(s * 0.093, 0, -0.109),
            "Witness." + n,
        )
        joint(
            "Skirt." + n,
            P(s * 0.24, 0.51 - 0.512 * j, 1.105),
            P(s * 0.346, 0.47 - 0.512 * j, 0.648),
            "Root",
        )
joint("Tail", P(0, -0.994, 1.123), P(0, -1.131, 0.846), "Root")
for j in range(15):
    joint(f"Floe.{j}", axis, axis + Z * 0.068, "Root")
h.sculpt()


def icicle(p, r, length, w, m=ice):
    tip = p - Z * length + P(r * 0.361, -r * 0.413, 0)
    arc(
        [p, p - Z * length * 0.43, tip],
        lambda t: r * (1 - 0.952 * t) * (0.892 + 0.115 * cos(22 * t)),
        w,
        m,
        8,
        5,
    )
    tube(
        lambda t: p.lerp(tip, t) + X * 0.772 * r * (1 - t),
        lambda t: 0.0026 * (1 - 0.92 * t),
        w,
        frost,
        7,
        3,
    )


# Each lock arcs around its own centreline, with a second finer strand
# breaking away from the spiral where meltwater has caught the tips.
def curl(p, d, r, w, m=scale, glaze=False):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    phase = rf(0, tau)
    spin = rf(6.2, 14.9)
    x, y = rng.choice([(191, 346), (157, 434), (92, 481), (239, 334), (182, 532)])
    if m == chalk:
        x, y = 186, 245
    if m == beard:
        x, y = 314, 492
    if m == oat:
        x, y = 237, 367

    def twist(t):
        return a * sin(spin * t + phase) + b * cos(spin * t + phase)

    def strand(t):
        return p + d * t + r * (twist(t) * 0.483 + a * sin(pi * t) * 0.764)

    def at(t, v):
        angle = v * tau + 5 * t
        radial = a * cos(angle) + b * sin(angle)
        return (
            strand(t)
            + radial
            * r
            * (1 - 0.943 * t) ** 0.684
            * (1 + 0.119 * sin(t * 32 + angle * 3)),
            w,
            uv(x + 14 * cos(tau * v), y + 47 * t),
        )

    grid(8, 5, at, m)
    if rng.random() < 0.392:
        tube(
            lambda t: strand(t) + r * (1.038 - 0.715 * t) * twist(t),
            lambda t: r * 0.139 * (1 - 0.936 * t),
            w,
            grey if glaze else briar,
            11,
            3,
        )
    if glaze:
        q = strand(0.769)
        bead(q, 0.008 + r * 0.192, w, frost, 6)
        icicle(q, 0.013, rf(0.031, 0.117), w)


# Saddle rises at both ends, with a scoop beneath the spine.
stations = [
    (-1.116, 1.086, 0.019, 0.043),
    (-0.926, 1.087, 0.341, 0.438),
    (-0.623, 1.072, 0.426, 0.49),
    (-0.249, 1.038, 0.417, 0.466),
    (0.103, 1.013, 0.388, 0.447),
    (0.433, 1.069, 0.413, 0.494),
    (0.668, 1.136, 0.364, 0.489),
    (0.845, 1.184, 0.295, 0.393),
    (0.966, 1.237, 0.018, 0.061),
]


def mantle(t, v):
    d, z, r, w = profile(stations, t)
    return P(r * sin(v), d, z + w * cos(v))


grid(
    53,
    36,
    lambda t, v: (mantle(t, tau * v), base, uv(179 + 91 * t, 345 + 81 * cos(tau * v))),
    scale,
    True,
)
for i in range(608):
    t = rf(0.036, 0.961)
    v = rf(-2.541, 2.541)
    n = X * sin(v) + Z * cos(v)
    p = mantle(t, v) - n * 0.033
    d = P(
        0.067 * sin(v),
        -rf(0.097, 0.297),
        -rf(0.136, 0.321) * abs(sin(v)) + 0.051 * cos(v),
    )
    m = chalk if abs(v) < 0.431 and i % 5 == 0 else oat if i % 4 == 1 else scale
    curl(p, d + n * 0.082, rf(0.031, 0.071), base, m, i % 28 == 0)
for n, (a, b, c, s, j) in legs.items():
    w = group("Skirt." + n)
    for i in range(33):
        p = P(
            s * rf(0.265, 0.383),
            0.594 - 0.562 * j + rf(-0.246, 0.232),
            rf(0.669, 0.923),
        )
        curl(
            p,
            P(s * rf(-0.028, 0.091), -rf(0.016, 0.127), -rf(0.196, 0.359)),
            rf(0.023, 0.041),
            w,
            beard,
            i % 15 == 0,
        )
p = P(0, -0.985, 1.181)
for i in range(41):
    curl(
        p + P(rf(-0.102, 0.102), rf(-0.114, 0.023), rf(-0.108, 0.123)),
        P(0, -0.162, -0.271),
        rf(0.031, 0.067),
        group("Tail"),
        oat,
        i % 13 == 0,
    )

# Half a dozen faces embedded under the frost. The mouths open in order.
for n, p in choir.items():
    s = legs[n][3]
    w = group("Witness." + n)
    mouth = group("Voice." + n)
    f = Q(Z, -s * 0.26) @ (X * s)
    e = Z.cross(f)
    oval(p, e * 0.121, f * 0.091, Z * 0.152, slate, w, 19, 14)
    oval(
        p + f * 0.073 + Z * 0.034,
        e * 0.084,
        f * 0.028,
        Z * 0.073,
        chalk,
        w,
        14,
        10,
        uv(182, 238),
    )
    for side in sides:
        q = p + f * 0.087 + e * 0.046 * side + Z * 0.022
        oval(q, e * 0.029, f * 0.024, Z * 0.021, lash, w, 11, 7)
        oval(q + f * 0.017, e * 0.016, f * 0.009, Z * 0.012, milk, w, 9, 6)
        arc(
            [q - e * 0.029 + Z * 0.021, q + Z * 0.032, q + e * 0.029 + Z * 0.021],
            0.008,
            w,
            frost,
            7,
            4,
        )
        icicle(q + f * 0.027 - Z * 0.013, 0.007, 0.058, w)
    oval(p + f * 0.099 - Z * 0.007, e * 0.018, f * 0.026, Z * 0.032, frost, w, 11, 7)
    oval(p + f * 0.082 - Z * 0.063, e * 0.038, f * 0.022, Z * 0.039, black, w, 12, 7)
    oval(
        p + f * 0.078 - Z * 0.091, e * 0.054, f * 0.031, Z * 0.034, slate, mouth, 12, 7
    )
    arc(
        [
            p + f * 0.098 + e * 0.044 - Z * 0.062,
            p + f * 0.114 - Z * 0.077,
            p + f * 0.098 - e * 0.044 - Z * 0.062,
        ],
        0.007,
        mouth,
        frost,
    )
    oval(p + f * 0.031, e * 0.119, f * 0.042, Z * 0.157, ice, w, 17, 11)
    for i in range(19):
        v = i * tau / 19
        q = p + f * 0.068 + e * 0.119 * sin(v) + Z * 0.155 * cos(v)
        curl(q, P(0.018 * s, -0.083, -0.097), 0.021, w, chalk, i % 7 == 0)
# Rose-coloured muzzle, two soft drooping ears and glassy sightless eyes.
w = group("Neck")
tube(
    lambda t: throat.lerp(face, t),
    lambda t: 0.321 - 0.139 * t,
    w,
    scale,
    31,
    22,
    lambda t, v: uv(332 + 34 * sin(tau * v), 326 - 93 * t),
)
for i in range(156):
    t = rf(0.049, 1.02)
    n = Q((face - throat).normalized(), rf(0, tau)) @ X
    curl(
        throat.lerp(face, t) + n * (0.276 - 0.101 * t),
        P(0.051 * n.x, -0.127, -0.239) + n * 0.061,
        rf(0.028, 0.056),
        w,
        scale,
        i % 21 == 0,
    )
w = group("Head")
mask = [
    (0.019, 0.086, 0.052, 0.061),
    (0.028, 0.032, 0.169, 0.149),
    (0.065, -0.031, 0.164, 0.143),
    (0.112, -0.108, 0.121, 0.113),
    (0.15, -0.186, 0.094, 0.079),
    (0.134, -0.228, 0.063, 0.056),
    (0.146, -0.233, 0.021, 0.028),
]


def portrait(t, v):
    d, z, r, b = profile(mask, t)
    return (
        face + P(r * sin(v), d + b * cos(v), z - 0.021 * cos(v)),
        w,
        uv(459 + 41 * sin(v), 168 + 103 * t),
    )


grid(41, 37, lambda t, v: portrait(t, v * tau), skin, True)
for s in sides:
    k = f".{s}"
    u = face + P(s * 0.14, 0.007, 0.018)

    def earflap(t, v):
        width = 0.09 * sin(pi * (0.023 + 0.974 * t)) ** 0.633
        a = u + P(s * 0.286 * t, 0.016 * t, -0.164 * t * t + 0.009 * sin(t * 9))
        return (
            a + P(0, 0.079 * (v - 0.5) ** 2 - 0.019 * sin(t * pi), width * (2 * v - 1)),
            group("Ear" + k),
            uv(380 + 54 * t, 224 + 28 * v),
        )

    grid(18, 12, earflap, skin, s < 0)
    for v in (0, 1):
        tube(
            lambda t: earflap(t, v)[0],
            lambda t: 0.016 - 0.011 * t,
            group("Ear" + k),
            ear,
            17,
            6,
        )
    for i in range(16):
        p = earflap(rf(0.023, 0.952), 0.073)[0]
        curl(p, P(s * 0.033, -0.014, -0.043), 0.007, group("Ear" + k), beard)
    q = face + P(0.114 * s, 0.143, -0.011)
    normal = (F + X * s * 0.681).normalized()
    e = Z.cross(normal)
    oval(q, e * 0.046, normal * 0.027, Z * 0.037, wine, w, 17, 9)
    oval(q + normal * 0.018, e * 0.033, normal * 0.021, Z * 0.029, lash, w, 17, 9)
    oval(q + normal * 0.028, e * 0.024, normal * 0.017, Z * 0.024, milk, w, 19, 11)
    bead(q + normal * 0.043 + Z * 0.007, 0.006, w, sun)
    for side in sides:

        def lid(t):
            return (
                q
                + e * (t - 0.5) * 0.088
                + normal * (0.011 + 0.018 * sin(pi * t))
                + Z * (0.029 * side * sin(t * pi) + 0.024 * s * (t - 0.5))
            )

        tube(lid, 0.007, w if side < 0 else group("Lid" + k), ear, 17, 5)
        for j in range(3):
            tube(
                lambda t: lid(t) + side * Z * (j + 1) * 0.009 - normal * 0.017,
                lambda t: 0.007 - 0.004 * t,
                w,
                skin,
                13,
                4,
                lambda t, v: uv(458 + 17 * t, 212 + 3 * v),
            )
    p = face + P(s * 0.043, 0.222, -0.18)
    oval(p, X * 0.049, Y * 0.026, Z * 0.046, skin, w, 16, 11, uv(471, 246))
    a = Q(Y, s * 0.746) @ Z
    oval(p + F * 0.024, a * 0.027, Y * 0.009, a.cross(Y) * 0.009, wine, w, 12, 9)
    tube(lambda t: p + F * 0.031 + a * (t - 0.5) * 0.043, 0.004, w, black, 10, 4)
    for i in range(21):
        u = rf(0.294, 0.644)
        p = portrait(u, s * rf(0.349, 0.946))[0]
        arc(
            [p, p + X * s * 0.02 + F * 0.006, p + X * s * 0.038 - Z * 0.012],
            0.0023,
            w,
            ear,
            6,
            3,
        )
oval(face + P(0, 0.17, -0.214), X * 0.077, Y * 0.061, Z * 0.023, wine, w, 17, 8)
oval(
    face + P(0, 0.139, -0.235),
    X * 0.083,
    Y * 0.079,
    Z * 0.044,
    skin,
    group("Jaw"),
    17,
    8,
    uv(465, 265),
)
tube(lambda t: face + P(0, 0.243 - 0.011 * t, -0.182 - 0.041 * t), 0.003, w, wine, 7, 4)
for i in range(103):
    a = rf(0, tau)
    p = face + P(0.161 * sin(a), 0.137 * cos(a) - 0.056, rf(0.081, 0.168))
    curl(
        p,
        P(0.041 * sin(a), 0.078 * cos(a), -rf(0.043, 0.101)),
        rf(0.019, 0.038),
        w,
        scale if i % 5 else chalk,
    )

# Six split hooves with shaggy knees. The middle pair kneels on a felt pad.
for n, (a, b, c, s, j) in legs.items():
    lower = group(n + ".Lower")
    ankle = group(n + ".Foot")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: 0.131 - 0.058 * t,
        group(n),
        beard,
        16,
        10,
        lambda t, v: uv(229 + 26 * v, 475 + 133 * t),
    )
    oval(b, X * 0.084, Y * 0.095, Z * 0.107, skin, lower, 16, 10, uv(253, 637))
    tube(
        lambda t: b.lerp(c, t) + Y * 0.026 * sin(pi * t),
        lambda t: 0.066 - 0.031 * sin(pi * t) ** 0.58,
        lower,
        skin,
        21,
        12,
        lambda t, v: uv(239 + 19 * v, 638 + 97 * t),
    )
    for i in range(27):
        v = rf(0, tau)
        t = rf(0.452, 0.979)
        q = a.lerp(b, t) + P(0.082 * sin(v), 0.082 * cos(v), 0)
        curl(q, P(s * 0.019, -0.038, -0.098), 0.021, group(n), oat)
    for i in range(9):
        t = rf(0.013, 0.67)
        q = b.lerp(c, t) + P(s * 0.044, -0.03, 0.011)
        curl(q, P(s * 0.011, -0.016, -0.067), 0.009, lower, oat)
    oval(c, X * 0.068, Y * 0.07, Z * 0.064, skin, ankle, 14, 10, uv(246, 738))
    for i in sides:
        q = c + P(i * 0.037, 0.036, -0.052)
        oval(q, X * 0.036, Y * 0.084, Z * 0.0535, horn, ankle, 21, 12)
        tube(
            lambda t: q + P(-i * 0.031, 0.062 * (t - 0.5), 0.026),
            0.004,
            ankle,
            briar,
            8,
            3,
        )
        for j in range(4):
            angle = 0.029 * j
            ring(
                q + Z * (0.006 + j * 0.008),
                X * (0.036 - angle * 0.043),
                Y * (0.081 - angle * 0.074),
                0.0018,
                ankle,
                grey,
                16,
                3,
            )
# Knotted chain links freeze to the upper edge of an open bell.
for s in sides:
    for j in range(10):
        t = j / 9
        p = throat.lerp(pivot, t) + P(
            s * (0.318 - 0.273 * t), 0.152 * sin(pi * t), 0.274 * (1 - t)
        )
        a = P(-s * 0.254, 0.526 + 0.41 * cos(pi * t), -0.18).normalized()
        b = X if j % 2 else Z
        ring(p, a * 0.068, b * 0.034, 0.012, base, bronze, 14, 5)
        if j % 3 == 0:
            icicle(p, 0.012, 0.072, base)
w = group("Bell")
ring(pivot, X * 0.068, Z * 0.071, 0.022, w, brass, 23, 7)
rim = [
    (-0.046, 0.019),
    (-0.089, 0.122),
    (-0.137, 0.148),
    (-0.359, 0.179),
    (-0.421, 0.211),
    (-0.459, 0.219),
    (-0.465, 0.236),
    (-0.482, 0.242),
    (-0.501, 0.228),
    (-0.493, 0.201),
    (-0.362, 0.156),
    (-0.152, 0.111),
    (-0.097, 0.049),
]


def founding(t, v):
    z, r = profile(rim, t)
    return (
        pivot + P(r * sin(tau * v), r * cos(tau * v), z),
        w,
        uv(471 + 39 * sin(tau * v), 391 + 109 * min(1, t * 1.487)),
    )


grid(54, 40, founding, bell, True)
for z, r in (
    (0.125, 0.15),
    (0.145, 0.153),
    (0.34, 0.184),
    (0.371, 0.19),
    (0.44, 0.22),
    (0.482, 0.241),
):
    ring(pivot - Z * z, X * r, Y * r, 0.005, w, brass, 29, 5)
for j in range(15):
    n = Q(Z, tau * j / 15) @ F
    p = pivot + n * 0.192 - Z * 0.388
    bead(p, 0.009, w, bright)
    tip = pivot + n * 0.239 - Z * 0.481
    bead(tip, 0.014, w, frost, 6)
    icicle(tip, 0.017, rf(0.044, 0.116), w)
    for i in range(6):
        t = rf(0.267, 0.405)
        bead(pivot + n * t * 0.075 + n * 0.164 - Z * t, rf(0.002, 0.008), w, bronze, 6)
for j in range(4):
    n = Q(Z, j * pi / 2) @ F
    p = pivot + n * 0.177 - Z * 0.244
    tube(lambda t: p + (Z * 0.132 - n * 0.02) * (t - 0.5), 0.006, w, bright)
    ring(p + Z * 0.017, Z * 0.021, n.cross(Z) * 0.025, 0.005, w, bright, 11, 5)
w = group("Clapper")
tube(lambda t: pivot - Z * (0.106 + 0.409 * t), 0.017, w, tar)
bead(pivot - Z * 0.467, 0.052, w, brass, 15)
for j in range(15):
    w = group(f"Floe.{j}")
    for i in range(7):
        p = axis + P(rf(-0.047, 0.047), rf(-0.112, 0.096), rf(-0.049, 0.059))
        r = rf(0.009, 0.041)
        oval(
            p,
            X * r * 0.776,
            Y * r * 0.681,
            Z * r * 1.26,
            shard if i < 4 else ice,
            w,
            5,
            4,
        )
h.finish("Snow over the six witnesses")
counts = (108, 42, 92, 26, 90, 81)


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 92 for v in args))

    rest = name == "Idle"
    walk = name == "Move"
    breath = sin(p) * rest
    step = sin(p) * walk
    bob = sin(2 * p) * walk
    listen = beat("Idle", 0.169, 0.357, 0.598, 0.792)
    knee = at(2, 23, 31, 43)
    forward = at(24, 44, 50, 69)
    call = at(20, 38, 57, 76)
    chime = at(28, 44, 46, 59)
    return_swing = at(51, 63, 64, 78)
    echo = at(66, 77, 78, 91)
    pain = beat("Hit", 0, 0.231, 0.292, 0.786)
    shake = beat("Hit", 0.248, 0.537, 0.649, 0.981)
    salute = beat("Victory", 0.086, 0.317, 0.612, 0.886)
    bleat = beat("Victory", 0.313, 0.478, 0.632, 0.817)
    final = beat("Victory", 0.489, 0.71, 0.779, 0.998)
    fold = beat("Yield", 0.031, 0.513)
    sleep = beat("Yield", 0.419, 0.897)
    blink = (
        beat("Idle", 0.253, 0.289, 0.291, 0.327)
        + beat("Idle", 0.751, 0.783, 0.804, 0.837)
        + pain
        + sleep
    )
    offset = P(
        0.016 * breath
        + 0.048 * step
        + 0.071 * pain
        - 0.036 * shake
        + 0.031 * salute
        - 0.048 * sleep,
        0.041 * listen
        - 0.026 * knee
        + 0.147 * forward
        - 0.087 * pain
        + 0.036 * shake
        - 0.064 * salute
        - 0.061 * fold,
        0.018 * breath
        - 0.056 * walk
        + 0.036 * bob
        - 0.262 * knee
        - 0.022 * forward
        - 0.081 * pain
        - 0.123 * fold
        - 0.115 * sleep,
    )
    bq = (
        Q(
            Z,
            0.041 * step
            + 0.044 * listen
            - 0.077 * pain
            + 0.06 * salute
            + 0.143 * sleep,
        )
        @ Q(
            X,
            0.013 * breath
            + 0.023 * bob
            - 0.037 * forward
            - 0.056 * pain
            + 0.063 * shake
            - 0.041 * salute
            + 0.057 * sleep,
        )
        @ Q(Y, 0.051 * step + 0.082 * pain - 0.187 * sleep)
    )
    key("Root", bq, offset)
    key(
        "Neck",
        Q(
            X,
            0.056 * breath
            + 0.249 * listen
            + 0.087 * bob
            + 0.463 * knee
            - 0.263 * forward
            + 0.16 * echo
            - 0.237 * pain
            + 0.319 * shake
            - 0.264 * salute
            + 0.167 * final
            + 0.632 * fold
            + 0.29 * sleep,
        )
        @ Q(
            Z,
            0.189 * listen
            + 0.086 * step
            - 0.162 * pain
            - 0.219 * bleat
            + 0.544 * sleep,
        ),
    )
    key(
        "Head",
        Q(
            Y,
            0.087 * breath
            - 0.384 * listen
            + 0.113 * step
            - 0.127 * knee
            - 0.116 * forward
            + 0.36 * pain
            - 0.196 * bleat
            + 0.314 * sleep,
        )
        @ Q(
            X,
            0.173 * listen
            + 0.047 * bob
            + 0.193 * knee
            - 0.139 * forward
            - 0.113 * pain
            - 0.294 * bleat
            + 0.384 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.067 * breath
            + 0.063 * step
            + 0.324 * call
            + 0.217 * pain
            + 0.417 * bleat
            + 0.107 * fold,
        ),
    )
    bellq = Q(
        X,
        0.093 * breath
        + 0.197 * bob
        + 0.036 * listen
        + 0.096 * knee
        - 1.262 * chime
        + 0.133 * return_swing
        - 0.163 * echo
        + 0.107 * pain
        - 0.192 * shake
        + 0.112 * salute
        - 0.186 * final
        - 0.248 * sleep,
    ) @ Q(
        Y,
        0.079 * step
        + 0.073 * listen
        + 0.019 * sin(3 * p) * knee
        - 0.271 * pain
        + 0.447 * sleep,
    )
    key("Bell", bellq)
    key(
        "Clapper",
        Q(
            X,
            0.071 * breath
            - 0.197 * step
            - 0.089 * knee
            + 0.434 * chime
            - 0.522 * at(39, 46, 48, 56)
            + 0.214 * echo
            - 0.193 * pain
            + 0.224 * bleat,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.213 * breath
            + 0.238 * step
            + 0.248 * knee
            + 0.217 * chime
            - 0.224 * pain
            + 0.444 * salute
            + 0.419 * sleep,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.126 * breath
                    + 0.173 * listen
                    + 0.127 * bob
                    + 0.322 * knee
                    - 0.261 * chime
                    - 0.337 * pain
                    + 0.206 * bleat
                    + 0.361 * fold
                ),
            ),
        )
        key(f"Lid.{s}", Q(X, -0.513 * blink), -Z * 0.027 * blink)
    for n, (a, b, c, s, j) in legs.items():
        song = at(6 + 5 * j, 18 + 5 * j, 49 + 3 * j, 71 + 3 * j)
        key(
            "Witness." + n,
            Q(X, 0.147 * song - 0.147 * salute + 0.116 * pain),
            X * s * (0.031 * song + 0.01 * breath + 0.011 * bleat),
        )
        key(
            "Voice." + n,
            Q(Y, s * (0.314 * song + 0.223 * bleat)),
            -Z * (song * 0.022 + bleat * 0.015),
        )
        key(
            "Skirt." + n,
            Q(
                X,
                0.057 * breath
                + 0.177 * step
                + 0.126 * knee
                - 0.253 * forward
                + 0.234 * pain,
            )
            @ Q(Y, s * (0.136 * knee + 0.183 * sleep)),
        )
        g = (t + (j % 2) * 0.5 + (s > 0) * 0.5) % 1
        v = min(1, g / 0.43)
        stride = 0.138 * (
            (1 - 2 * ease(v)) if g < 0.43 else (2 * (g - 0.43) / 0.57 - 1)
        )
        h = 0.119 * sin(pi * v) * walk
        h += 0.101 * pain * (j == 0) + 0.151 * salute * (j == 0 and s < 0)
        k = knee * (j == 1)
        foot = c + P(
            s * (0.092 * fold + 0.057 * k),
            stride * walk - 0.548 * k - 0.031 * fold,
            h + 0.125 * k * (1 - k),
        )
        top, lower, slide = solve(
            a,
            b,
            c,
            axis + offset + bq @ (a - axis),
            foot,
            (F if j == 1 else Y) + X * s * 0.122,
        )
        key(n, bq.inverted() @ top, bq.inverted() @ slide)
        key(n + ".Lower", top.inverted() @ lower)
        key(n + ".Foot", lower.inverted() @ Q(X, 0.437 * h))
    # A shell of frozen droplets breaks from the bell lip, carries forward
    # and falls in a staggered arc. The centre shard arrives on frame 49.
    for j in range(15):
        side = (j - 7) / 7
        delay = round(3 * abs(side))
        u = (
            max(0, min(1, (t * 92 - 37 - delay) / 18))
            if name == "Attack" and t < 0.8
            else 0
        )
        size = at(37 + delay, 40 + delay, 52 + delay, 55 + delay)
        d = 1.421 + 1.589 * u
        pos = P(
            side * (0.197 + 0.59 * u),
            d - 0.224 * side * side,
            0.97 + 0.648 * u - 1.48 * u * u + 0.091 * sin(13 * j) * u,
        )
        label = f"Floe.{j}"
        key(
            label,
            Q(X, 4.07 * u) @ Q(Y, side * u * 3),
            bq.inverted() @ (pos - axis - offset) if size else V(),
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
