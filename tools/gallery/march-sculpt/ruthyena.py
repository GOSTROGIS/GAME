"""Rut Hyena · The return crossing.
blender -b -t 1 -P ruthyena.py -- /tmp/rut_hyena/model.glb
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
rng = random.Random(1631)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/rut_hyena.png"
h.front = scale = paint("Cart brindle", art)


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


arm = bpy.data.armatures.new("Three knocks")
rig = h.rig = bpy.data.objects.new("Rut Hyena", arm)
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


fur = layer("Ruff", 0.827, 0.036)
muzzle = layer("Snarling cheeks", 0.568, 0.09)
wood = layer("Spoke wheel", 0.537, 0.279)
light = layer("White hackles", 0.751, 0.021)
cream = ink("Ridge", (0.801, 0.647, 0.434), 0.753)
shag = ink("Hackle tips", (0.323, 0.157, 0.049), 0.714)
dark = ink("Dark spots", (0.046, 0.019, 0.008), 0.816)
ebony = ink("Rim iron", (0.077, 0.034, 0.017), 0.28, 0.491)
tooth = ink("Yellow enamel", (0.673, 0.479, 0.237), 0.317, 0.079)
gum = ink("Gum", (0.184, 0.059, 0.027), 0.476)
tongue = ink("Throat", (0.081, 0.019, 0.007), 0.414)
pupil = ink("Threat", (0.306, 0.118, 0.013), 0.194, 0.149, 0.112)
brow = ink("Angry brow", (0.099, 0.049, 0.027), 0.564)
snuff = ink("Nose pad", (0.057, 0.024, 0.017), 0.304)
axis = P(0, 0, 0.928)
neck = P(0, 0.423, 1.119)
head = P(0, 0.841, 1.113)
tip = head + P(0, 0.448, -0.04)
tail = P(0, -0.769, 0.794)
hinge = head + P(0, 0.119, -0.096)
root.head = axis
root.tail = axis + Z * 0.183
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.248, "Neck")
joint("Muzzle", tip, tip + F * 0.024, "Head")
joint("Jaw", hinge, hinge + F * 0.211, "Head")
joint("Laugh", hinge + F * 0.143, hinge + F * 0.229, "Jaw")
joint("Tail", tail, tail + P(0, -0.226, -0.212), "Root")
joint("Brush", tail + P(0, -0.226, -0.212), tail + P(0, -0.327, -0.411), "Tail")
limbs = {}
ears = {}
for s in sides:
    k = f".{s}"
    a = head + P(s * 0.223, -0.013, 0.164)
    n = P(0.284 * s, 1, 0.113).normalized()
    joint("Ear" + k, a, a + n * 0.077, "Head")
    joint("Wheel" + k, a, a + n * 0.117, "Ear" + k)
    joint(
        "Lid" + k,
        head + P(s * 0.128, 0.171, 0.071),
        head + P(s * 0.166, 0.173, 0.042),
        "Head",
    )
    ears[s] = a, n
    for fore in (True, False):
        if fore:
            a, b, c = (
                P(s * 0.203, 0.364, 0.934),
                P(s * 0.264, 0.134, 0.539),
                P(s * 0.311, 0.684 + 0.079 * s, 0.101),
            )
        else:
            a, b, c = (
                P(s * 0.181, -0.532, 0.812),
                P(s * 0.269, -0.977, 0.347),
                P(s * 0.29, -0.663 - 0.101 * s, 0.101),
            )
        n = ("Fore" if fore else "Hind") + k
        limbs[n] = a, b, c, s, fore
        joint(n, a, b, "Root")
        joint(n + ".Lower", b, c, n)
        joint(n + ".Foot", c, c + F * 0.117 - Z * 0.042, n + ".Lower")
h.sculpt()
base = group("Root")
skull = group("Head")


# Brindling follows the curve of the barrel. Short hairs at the side
# turn longer and coarser at the dorsal crest and under the throat.
def lock(q, d, r, w, m, sx=293, sy=333, tuft=False):
    x = d.orthogonal().normalized()
    y = d.normalized().cross(x)
    phase = rf(-pi, pi)

    def strand(t):
        return (
            q
            + d * t
            + r * t * (x * 0.516 * sin(8 * t + phase) + y * 0.672 * cos(7 * t + phase))
        )

    def at(t, v):
        a = tau * v + t * 0.628
        b = r * (1 - 0.958 * t) ** 0.792
        return (
            strand(t) + b * (x * cos(a) + y * 0.631 * sin(a)),
            w,
            uv(sx + 8 * cos(a), sy + 21 * t),
        )

    grid(5, 4, at, m)
    if tuft:
        tube(
            lambda t: strand(t) + x * (r * (0.856 - 0.731 * t)),
            lambda t: 0.0015 * (1 - 0.94 * t),
            w,
            cream if m == light else shag,
            8,
            3,
        )


profile_back = [
    (-0.887, 0.746, 0.028, 0.054),
    (-0.733, 0.778, 0.221, 0.309),
    (-0.534, 0.841, 0.267, 0.339),
    (-0.287, 0.936, 0.269, 0.352),
    (-0.063, 1.053, 0.308, 0.393),
    (0.172, 1.091, 0.343, 0.394),
    (0.384, 1.032, 0.327, 0.384),
    (0.583, 0.991, 0.283, 0.287),
    (0.743, 1.061, 0.148, 0.139),
]


def flank(t, v):
    d, z, r, b = profile(profile_back, t)
    return P(r * sin(v), d, z + b * cos(v)), uv(
        114 + 245 * t + 41 * cos(v), 407 - 89 * t - 68 * cos(v)
    )


grid(
    69, 41, lambda t, u: (flank(t, tau * u)[0], base, flank(t, tau * u)[1]), scale, True
)
for i in range(1324):
    t = rf(0.021, 0.956)
    v = rf(-2.853, 2.853)
    p, (u, b) = flank(t, v)
    n = X * sin(v) + Z * cos(v)
    d = P(0.051 * sin(v), -rf(0.069, 0.158), 0.021 * cos(v) - 0.092 * abs(sin(v)))
    lock(
        p - n * 0.016,
        d + n * 0.032,
        rf(0.011, 0.033),
        base,
        scale,
        u * 600,
        (1 - b) * 900,
        i % 13 == 0,
    )


def blaze(t, u):
    p = flank(0.026 + 0.948 * t, (u - 0.5) * 0.321)[0] + Z * (
        0.014 - 0.016 * (2 * u - 1) ** 2
    )
    return p, base, uv(137 + 127 * t, 234 - 46 * t + 6 * u)


grid(59, 8, blaze, light, True)
for j in range(326):
    t = rf(0.036, 0.977)
    p = flank(t, rf(-0.152, 0.152))[0]
    d = P(rf(-0.028, 0.028), -rf(0.088, 0.192), rf(0.053, 0.117))
    lock(
        p - Z * 0.026,
        d,
        rf(0.012, 0.023),
        base,
        cream if j % 4 == 0 else light,
        201,
        216,
        True,
    )
for i in range(104):
    t = rf(0, 1)
    q = tail + P(rf(-0.077, 0.077), -0.328 * t, -0.417 * t)
    lock(
        q,
        P(rf(-0.037, 0.041), -0.054, -0.081),
        rf(0.017, 0.047),
        group("Tail" if t < 0.532 else "Brush"),
        dark if t > 0.703 else fur,
        106,
        414,
    )
tube(
    lambda t: tail + P(0, -0.328 * t, -0.417 * t),
    lambda t: 0.084 - 0.042 * t,
    lambda t: h.mix("Tail", "Brush", ease((t - 0.353) / 0.331)),
    dark,
    21,
    14,
)
tube(
    lambda t: neck.lerp(head, t),
    lambda t: 0.273 - 0.103 * t,
    group("Neck"),
    fur,
    26,
    21,
    lambda t, v: uv(319 + 65 * t, 345 - 28 * cos(v * tau)),
)
for i in range(217):
    t = rf(0.09, 0.936)
    v = rf(-3.01, 3.01)
    r = 0.257 - 0.107 * t
    n = X * sin(v) + Z * cos(v)
    q = neck.lerp(head, t) + n * r
    lock(
        q,
        P(0.034 * sin(v), -0.109, 0.081 * cos(v)) + n * 0.021,
        0.029,
        group("Neck"),
        fur if abs(v) > 0.267 else light,
        351 if abs(v) > 0.267 else 217,
        354 if abs(v) > 0.267 else 216,
    )
# A wedge of muscle and a short dewclaw below the wrist. The pads of
# the inner two toes carry the animal as it changes direction.
for n, (a, b, c, s, fore) in limbs.items():
    upper, lower, foot = map(group, (n, n + ".Lower", n + ".Foot"))
    d = 0.187 if fore else 0.211
    oval(
        a,
        X * d,
        Y * d * 1.103,
        Z * 0.262,
        scale,
        upper,
        24,
        16,
        uv(274 if fore else 124, 401),
    )

    def bend(t):
        return a.lerp(b, t) + F * (0.031 if fore else 0.174) * sin(t * pi)

    def taper(t):
        return d - (d - 0.077) * ease((t - 0.074) / 0.872)

    tube(
        bend,
        taper,
        upper,
        scale,
        33,
        21,
        lambda t, v: uv((281 if fore else 113) + 19 * sin(tau * v), 369 + t * 118),
    )
    # Spotted hair crosses the rounded haunch, from the broad cap
    # to the knee. Shorter locks lie over the outside of the shoulder.
    for j in range(152):
        v = rf(-1.631, 1.631)
        t = rf(-0.836, 1.016)
        normal = P(s * cos(v) * cos(t), sin(v) * cos(t), sin(t))
        q = a + P(0.941 * d * normal.x, -d * 1.058 * normal.y, 0.251 * normal.z)
        m = dark if sin(11 * t + sin(v * 7)) * cos(v * 7) > 0.459 else scale
        lock(
            q,
            P(0.033 * s, -0.079, -0.103) + normal * 0.018,
            rf(0.016, 0.036),
            upper,
            m,
            264 if fore else 117,
            rf(365, 414),
        )
    for i in range(146):
        t, v = rf(0.049, 0.912), rf(0, tau)
        nrm = X * sin(v) + Y * cos(v)
        q = bend(t) + nrm * (taper(t) - 0.014)
        lock(
            q,
            P(0.01 * s, -0.038, -0.083) + nrm * 0.042,
            rf(0.012, 0.029),
            upper,
            fur,
            rf(251, 283) if fore else rf(88, 147),
            369 + t * 97,
        )
    oval(b, X * 0.089, Y * 0.096, Z * 0.112, fur, lower, 15, 12, uv(298, 537))

    def shin(t):
        return b.lerp(c, t) - Z * 0.013 * sin(t * pi)

    tube(
        shin,
        lambda t: 0.086 - 0.027 * sin(t * pi),
        lower,
        fur,
        24,
        17,
        lambda t, v: uv(298 + 68 * t + 14 * sin(v * tau), 538 + t * 121),
    )
    for j in range(71):
        v = rf(-1.83, 1.83)
        t = rf(0.011, 0.889)
        nrm = X * sin(v) + Z * cos(v)
        q = shin(t) + nrm * (0.08 - 0.031 * sin(t * pi))
        lock(q, F * 0.039 - Z * 0.053 + nrm * 0.024, 0.011, lower, fur, 331, 596)
    oval(
        c + F * 0.033, X * 0.119, Y * 0.139, Z * 0.093, fur, foot, 19, 13, uv(371, 681)
    )
    for i in range(4):
        x = i - 1.5
        q = c + P(x * 0.062, 0.109 - 0.019 * x * x, -0.033)
        oval(
            q,
            X * 0.042,
            Y * 0.081,
            Z * 0.0676,
            fur,
            foot,
            14,
            12,
            uv(384 + 13 * i, 698),
        )
        tube(
            lambda t: q + P(0.008 * x * t, 0.049 + 0.071 * t, 0.017 - 0.067 * t * t),
            lambda t: 0.018 * (1 - 0.936 * t),
            foot,
            snuff,
            12,
            7,
        )
    tube(
        lambda t: c + P(-s * 0.069, -0.054 - 0.029 * t, 0.104 - 0.049 * t),
        lambda t: 0.013 * (1 - 0.911 * t),
        lower,
        snuff,
        9,
        6,
    )
# A blunt canid skull. Raised lips leave both rows of teeth visible,
# including the long opposing canines and broad rear crushing teeth.
shape = [
    (-0.189, 0.029, 0.061, 0.086),
    (-0.112, 0.021, 0.177, 0.181),
    (0.021, 0.013, 0.226, 0.197),
    (0.148, 0.004, 0.194, 0.161),
    (0.224, -0.012, 0.151, 0.119),
    (0.311, -0.026, 0.138, 0.086),
    (0.389, -0.041, 0.123, 0.069),
    (0.436, -0.039, 0.079, 0.054),
]


def mask(t, u):
    d, z, r, b = profile(shape, t)
    a = tau * u
    return (
        head + P(r * sin(a), d, z + b * cos(a)),
        skull,
        uv(413 + 118 * t, 371 - 26 * cos(a) + 11 * sin(a)),
    )


grid(57, 37, mask, muzzle, True)
for i in range(119):
    t = rf(0.11, 0.472)
    v = rf(-0.146, 0.146)
    q = mask(t, v)[0]
    lock(
        q, P(0.014 * sin(v * tau), -0.079, 0.029), 0.013, skull, fur, rf(376, 418), 328
    )
for s in sides:
    k = f".{s}"
    n = P(s * 0.697, 0.718, 0.076).normalized()
    e = Z.cross(n)
    q = head + P(s * 0.128, 0.173, 0.032)
    oval(q, e * 0.071, n * 0.037, Z * 0.052, brow, skull, 22, 16)
    oval(q + n * 0.019, e * 0.052, n * 0.036, Z * 0.031, black, skull, 21, 14)
    oval(q + n * 0.045, e * 0.026, n * 0.015, Z * 0.021, pupil, skull, 19, 14)
    oval(q + n * 0.058, e * 0.014, n * 0.007, Z * 0.015, black, skull, 16, 11)
    bead(q + n * 0.065 + Z * 0.008 - e * 0.007, 0.0048, skull, sun)
    for j in sides:
        w = group("Lid" + k) if j > 0 else skull

        def eyelid(t):
            return (
                q
                + n * 0.047
                + e * 0.056 * cos(pi * t)
                + Z * (0.021 * j * sin(t * pi) + s * 0.021 * cos(t * pi))
            )

        tube(eyelid, 0.007, w, tar, 19, 6)
        tube(
            lambda t: eyelid(t) - n * 0.013 + Z * j * 0.013,
            lambda t: 0.007 + 0.012 * sin(t * pi),
            w,
            brow,
            17,
            7,
        )
        if j > 0:
            for i in range(26):
                p = eyelid(rf(0.081, 0.973)) - n * 0.017 + Z * 0.023
                lock(p, P(s * 0.052, -0.034, 0.016), 0.012, w, muzzle, 468, 349)
    oval(
        head + P(s * 0.173, 0.042, -0.021),
        X * 0.086,
        Y * 0.147,
        Z * 0.119,
        fur,
        skull,
        19,
        12,
        uv(444, 382),
    )
    for i in range(107):
        a = rf(0.099, 2.863)
        b = rf(-0.744, 0.711)
        p = head + P(
            s * (0.177 + 0.072 * sin(a) * cos(b)),
            0.042 + 0.133 * cos(a),
            -0.021 + 0.119 * sin(b),
        )
        lock(
            p,
            P(0.043 * s, -0.107, -0.066),
            rf(0.012, 0.022),
            skull,
            fur,
            rf(407, 452),
            rf(345, 392),
        )
    q = head + P(s * 0.062, 0.352, -0.063)
    oval(q, X * 0.076, Y * 0.087, Z * 0.058, muzzle, skull, 19, 16, uv(517, 418))
    for i in range(13):
        a = rf(0.271, 1.427)
        p = q + P(s * 0.074 * sin(a), 0.079 * cos(a), rf(-0.032, 0.031))
        bead(p, 0.0035, skull, snuff, 6)
        length = rf(0.042, 0.097)
        drop = rf(-0.071, 0.038)
        tube(
            lambda t: p + P(s * length * t, 0.023 * t, drop * t - 0.019 * t * t),
            lambda t: 0.0007 * (1 - 0.94 * t),
            skull,
            brow,
            8,
            3,
        )
    for i in range(3):
        arc(
            [
                head + P(s * 0.037, 0.236 + 0.031 * i, 0.092 - 0.013 * i),
                head + P(s * 0.092, 0.241 + 0.031 * i, 0.061 - 0.018 * i),
                head + P(s * 0.119, 0.239 + 0.031 * i, 0.016),
            ],
            0.006,
            skull,
            brow,
        )
oval(tip, X * 0.086, Y * 0.046, Z * 0.061, snuff, group("Muzzle"), 24, 16)
for s in sides:
    p = tip + P(0.044 * s, 0.036, 0.011)
    oval(p, X * 0.024, Y * 0.012, Z * 0.013, black, group("Muzzle"), 15, 9)
    tube(
        lambda t: p + P(0.026 * cos(t * pi), 0.008, 0.013 * sin(pi * t)),
        0.004,
        group("Muzzle"),
        brow,
    )
tube(
    lambda t: tip + P(0, 0.046 - 0.015 * t, 0.014 - 0.074 * t),
    0.004,
    group("Muzzle"),
    tar,
)
jaw = group("Jaw")
oval(
    hinge + P(0, 0.119, -0.061),
    X * 0.139,
    Y * 0.171,
    Z * 0.059,
    muzzle,
    jaw,
    25,
    18,
    uv(491, 452),
)
oval(hinge + P(0, 0.116, -0.029), X * 0.126, Y * 0.163, Z * 0.031, tongue, jaw, 20, 13)
oval(
    hinge + P(0, 0.163, -0.007),
    X * 0.071,
    Y * 0.116,
    Z * 0.023,
    gum,
    group("Laugh"),
    19,
    13,
)
oval(hinge + P(0, 0.126, 0.016), X * 0.133, Y * 0.157, Z * 0.033, tongue, skull, 23, 14)
for s in sides:

    def fold(t, v):
        return (
            hinge
            + P(
                s * (0.108 + 0.033 * t - 0.028 * sin(pi * v)),
                -0.016 + 0.096 * t - 0.019 * sin(v * pi),
                0.026 - 0.093 * v,
            ),
            h.mix("Head", "Jaw", v),
            (t, v),
        )

    grid(12, 13, fold, tongue, s > 0)
    for j in range(4):
        tube(
            lambda t: fold(0.217 * j + 0.216, t)[0],
            0.004,
            lambda t: h.mix("Head", "Jaw", t),
            gum,
            15,
            4,
        )
    for upper in (True, False):
        w = skull if upper else jaw
        sign = -1 if upper else 1

        def gums(t):
            return hinge + P(
                s * (0.139 - 0.039 * t) * cos(t**4 * pi / 2),
                0.052 + 0.231 * t,
                0.006 if upper else -0.034,
            )

        tube(gums, 0.014, w, gum, 31, 7)
        tube(
            lambda t: gums(t) + P(s * 0.012, 0, -sign * 0.026),
            lambda t: 0.018 + 0.009 * sin(pi * t),
            w,
            snuff,
            29,
            7,
        )
        for j, t in enumerate((0.093, 0.239, 0.393, 0.523, 0.676, 0.811, 0.898, 0.972)):
            canine = j == (4 if upper else 5)
            p = gums(t)
            length = (0.109 if upper else 0.093) if canine else 0.042 - 0.012 * t
            r = 0.024 if canine else 0.019 - 0.009 * t
            tube(
                lambda u: p
                + P(
                    -0.006 * s * u,
                    (0.013 * u - 0.027 * u * u) if canine else -0.003 * u,
                    sign * length * u,
                ),
                lambda u: r * (1 - 0.94 * u**1.389),
                w,
                tooth,
                15,
                9,
            )
# Each ear mounts a wheel on its own swivelling axle. Individual oak
# staves meet beneath a riveted iron tire.
for s, (p, n) in ears.items():
    k = f".{s}"
    e = Z.cross(n).normalized()
    u = n.cross(e)
    w = group("Ear" + k)
    oval(p - n * 0.051, e * 0.136, n * 0.049, u * 0.151, dark, w, 21, 17)
    tube(lambda t: p - n * 0.079 + n * 0.159 * t, 0.031, w, bronze, 15, 14)
    w = group("Wheel" + k)
    ring(p, e * 0.152, u * 0.152, 0.021, w, ebony, 61, 9)
    ring(p + n * 0.016, e * 0.146, u * 0.146, 0.008, w, bronze, 51, 7)
    ring(p + n * 0.018, e * 0.159, u * 0.159, 0.006, w, brass, 52, 6)
    for i in range(13):
        v = i * tau / 13

        def spoke(a):
            return e * cos(a) + u * sin(a)

        radial = spoke(v)
        tube(
            lambda t: p + radial * (0.026 + t * 0.117),
            lambda t: 0.01 + 0.005 * cos(t * pi * 2),
            w,
            wood,
            14,
            9,
            lambda t, j: uv(375 + 14 * t, 282 + 12 * j),
        )
        tube(
            lambda t: p + n * 0.012 + spoke(v + t * 0.457) * 0.149,
            0.014,
            w,
            wood,
            12,
            9,
            lambda t, j: uv(389 + 11 * t, 267 + 11 * j),
        )
        bead(p + n * 0.031 + radial * 0.153, 0.005, w, brass)
    for r, depth, m in (
        (0.051, 0.027, wood),
        (0.041, 0.041, brass),
        (0.032, 0.051, ebony),
        (0.022, 0.063, bronze),
    ):
        oval(p + n * depth, e * r, u * r, n * 0.016, m, w, 19, 9, uv(398, 313))
    bead(p + n * 0.079, 0.011, w, brass)
    ring(p - n * 0.071, e * 0.118, u * 0.118, 0.011, w, bronze, 31, 6)
    ring(p - n * 0.094, e * 0.039, u * 0.039, 0.006, w, brass, 23, 5)
    bead(p - n * 0.098, 0.025, w, ebony)
    for j in range(13):
        r = spoke(j * tau / 13)
        tube(
            lambda t: p + r * (0.036 + 0.083 * t) - n * (0.096 - 0.019 * t),
            0.006,
            w,
            bronze,
            5,
            5,
        )
        bead(p + r * 0.118 - n * 0.081, 0.007, w, brass, 6)
# The gallery bind pose should expose the carnassials even while paused.
for i, (p, weights) in enumerate(zip(h.verts, h.weights)):
    amount = sum(v for k, v in weights if k in ("Jaw", "Laugh"))
    if amount:
        h.verts[i] = hinge + Q(X, amount * 0.417) @ (p - hinge)
h.finish("Three missed knocks")
counts = (96, 28, 108, 26, 79, 68)
# A long pass on the left rut, a tight turn beyond the crossing, then
# a return down the right. Yaw is unwrapped so the cart never reverses.
route = [
    (0, 0, 0, 0),
    (14, 0.041, -0.051, -0.081),
    (21, -0.061, -0.169, -0.209),
    (28, -0.383, 0.094, -0.178),
    (34, -0.625, 0.791, 0.236),
    (41, -0.586, 1.786, 0.021),
    (49, -0.658, 3.006, 0.06),
    (54, -0.417, 3.667, 0.759),
    (58, 0.091, 3.829, 1.593),
    (63, 0.579, 3.576, 2.707),
    (67, 0.627, 3.389, 3.11),
    (71, 0.626, 2.938, pi + 0.236),
    (78, 0.592, 1.906, pi - 0.056),
    (86, 0.596, 0.679, pi + 0.101),
    (91, 0.512, 0.107, pi + 0.397),
    (97, 0.177, -0.231, 4.671),
    (103, -0.049, -0.082, 5.919),
    (108, 0, 0, tau),
]


def course(frame):
    if frame <= 4 or frame >= 104:
        return 0, 0, 0 if frame <= 4 else tau
    for i in range(len(route) - 1):
        a, b = route[i][0], route[i + 1][0]
        if frame <= b:
            return [
                h.smooth(v, i + (frame - a) / (b - a)) for v in list(zip(*route))[1:]
            ]


def pose(name, t, p, key, beat):
    def at(*args):
        return beat("Attack", *(v / 108 for v in args))

    f = 108 * t
    strike = name == "Attack"
    walk = name == "Move"
    breath = sin(p) * (name == "Idle")
    step = sin(p) * walk
    listen = beat("Idle", 0.113, 0.318, 0.466, 0.672)
    spin = at(3, 16, 19, 26)
    run = at(19, 30, 94, 105)
    gallop = sin(tau * f / 4) * run
    bite = at(28, 34, 35, 40) + at(65, 71, 72, 78)
    bank = at(46, 55, 60, 67) + at(87, 97, 99, 105)
    pain = beat("Hit", 0.009, 0.213, 0.294, 0.776)
    recoil = beat("Hit", 0.248, 0.513, 0.548, 0.929)
    crow = beat("Victory", 0.054, 0.243, 0.787, 0.953)
    laugh = sum(
        beat("Victory", a, a + 0.061, a + 0.082, a + 0.167)
        for a in (0.216, 0.401, 0.613)
    )
    fold = beat("Yield", 0.063, 0.488)
    sleep = beat("Yield", 0.419, 0.919)
    blink = (
        beat("Idle", 0.341, 0.381, 0.391, 0.432)
        + beat("Idle", 0.784, 0.812, 0.842, 0.903)
        + pain
        + sleep
    )
    x, d, angle = course(f) if strike else (0, 0, 0)
    shift = P(
        x + 0.027 * step + 0.014 * breath + 0.051 * pain - 0.038 * sleep,
        d - 0.093 * pain + 0.046 * recoil - 0.059 * crow - 0.037 * fold,
        0.016 * breath
        + walk * (-0.036 + 0.023 * sin(2 * p))
        - 0.123 * spin
        - 0.098 * run
        + 0.037 * gallop
        - 0.039 * bank
        - 0.057 * pain
        + 0.029 * crow
        - 0.202 * fold
        - 0.043 * sleep,
    )
    turn = (
        Q(Z, angle + 0.046 * step - 0.08 * pain + 0.07 * crow)
        @ Q(
            X,
            0.053 * step
            - 0.037 * breath
            + 0.081 * spin
            + 0.027 * gallop
            - 0.097 * pain
            + 0.073 * recoil
            - 0.102 * crow
            + 0.167 * fold
            - 0.071 * sleep,
        )
        @ Q(Y, 0.041 * step + 0.169 * bank + 0.104 * pain - 0.226 * sleep)
    )
    key("Root", turn, shift)
    key(
        "Neck",
        Q(
            Z,
            0.142 * listen
            + 0.093 * step
            + 0.241 * bite
            + 0.316 * bank
            - 0.169 * pain
            - 0.263 * sleep,
        )
        @ Q(
            X,
            0.084 * breath
            + 0.23 * spin
            + 0.067 * gallop
            + 0.141 * bite
            - 0.183 * pain
            + 0.132 * recoil
            - 0.353 * crow
            + 0.371 * fold
            + 0.221 * sleep,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.219 * listen
            + 0.116 * step
            + 0.372 * bite
            + 0.184 * bank
            - 0.261 * pain
            + 0.136 * recoil
            + 0.116 * laugh
            - 0.347 * sleep,
        )
        @ Q(
            X,
            0.113 * listen
            - 0.241 * spin
            - 0.077 * gallop
            - 0.139 * bite
            - 0.103 * pain
            + 0.216 * recoil
            - 0.184 * laugh
            + 0.147 * sleep,
        )
        @ Q(
            Y,
            0.178 * listen
            + 0.084 * spin * sin(4 * p)
            - 0.271 * bank
            + 0.13 * laugh
            + 0.217 * sleep,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.093
            + 0.052 * breath
            + 0.087 * step
            + 0.213 * spin
            + 0.343 * at(24, 31, 33, 35)
            + 0.414 * at(62, 68, 70, 72)
            - 0.283 * at(33, 35, 38, 44)
            - 0.298 * at(70, 72, 76, 83)
            + 0.226 * pain
            + 0.403 * laugh
            - 0.256 * sleep,
        ),
    )
    key(
        "Laugh",
        Q(
            X,
            0.086 * breath
            + 0.067 * step
            + 0.124 * spin
            - 0.137 * bite
            + 0.18 * laugh
            + 0.114 * sleep,
        ),
    )
    key(
        "Muzzle",
        Q(
            X,
            0.034 * breath
            + 0.051 * step
            - 0.096 * spin
            - 0.143 * bite
            + 0.077 * pain
            - 0.062 * laugh,
        ),
    )
    key(
        "Tail",
        Q(
            Y,
            0.326 * breath
            + 0.269 * step
            + 0.292 * spin
            - 0.313 * bank
            - 0.284 * pain
            + 0.354 * crow
            - 0.371 * fold,
        )
        @ Q(
            X, 0.152 * step + 0.521 * run + 0.084 * gallop + 0.34 * crow + 0.165 * sleep
        ),
    )
    key(
        "Brush",
        Q(
            Y,
            0.319 * breath
            + 0.28 * step
            + 0.361 * spin
            - 0.292 * bite
            + 0.143 * bank
            + 0.233 * crow
            + 0.229 * sleep,
        )
        @ Q(X, 0.149 * gallop + 0.31 * run - 0.227 * pain + 0.284 * fold),
    )
    for s, (a, n) in ears.items():
        key(
            f"Ear.{s}",
            Q(
                Z,
                s
                * (
                    0.196 * listen
                    + 0.073 * step
                    + 0.137 * spin
                    + 0.157 * bite
                    + 0.207 * pain
                    + 0.098 * laugh
                    + 0.268 * sleep
                ),
            ),
        )
        speed = 2 * ease((f - 2) / 19) + 4 * ease((f - 19) / 81) if strike else 0
        key(
            f"Wheel.{s}",
            Q(
                n,
                s
                * (
                    tau * (speed + t * walk)
                    + 0.231 * breath
                    + 0.476 * listen
                    + 0.481 * pain
                    - 0.198 * recoil
                    + 0.606 * laugh
                    + 0.723 * fold
                ),
            ),
        )
        key(f"Lid.{s}", shift=-Z * 0.034 * blink)
    for n, (a, b, c, s, fore) in limbs.items():
        g = (t + (s > 0) * 0.5 + fore * 0.5) % 1
        u = min(1, g / 0.438)
        stride = (
            0.118
            * ((1 - 2 * ease(u)) if g < 0.438 else (2 * (g - 0.438) / 0.562 - 1))
            * walk
        )
        lift = (
            0.127 * sin(pi * u) * walk
            + 0.172 * pain * (fore and s < 0)
            + 0.164 * crow * (fore and s > 0)
        )
        pad_angle = angle
        target = c + P(0.093 * s * fold, stride - 0.081 * fold, lift)
        if strike:
            # Each diagonal pair holds the same world-space footprint
            # through stance, then swings to the next planted contact.
            def plant(frame):
                px, pd, a0 = course(frame)
                return axis + P(px, pd, 0) + Q(Z, a0) @ (c - axis)

            phase = (f - 4 * ((s > 0) != fore) + 2) % 8
            centre = f - phase + 2
            swing = ease((phase - 4) / 4)
            target = plant(centre).lerp(plant(centre + 8), swing)
            pad_angle = (1 - swing) * course(centre)[2] + swing * course(centre + 8)[2]
            lift = 0.158 * sin(pi * swing) * run
            target.z += lift
        # Solve in the rotating frame so the knees and hocks continue
        # to trail the animal as it wheels through the far bend.
        yaw = Q(Z, angle)
        local = yaw.inverted()
        origin = local @ (turn @ (a - axis))
        end = local @ (target - axis - shift)
        upper, lower, slide = solve(a, b, c, origin, end, P(s * 0.231, -1, 0.142))
        upper, lower, slide = yaw @ upper, yaw @ lower, yaw @ slide
        key(n, turn.inverted() @ upper, turn.inverted() @ slide)
        key(n + ".Lower", upper.inverted() @ lower)
        key(n + ".Foot", lower.inverted() @ Q(Z, pad_angle) @ Q(X, 0.377 * lift))


bake(rig, counts, pose)
