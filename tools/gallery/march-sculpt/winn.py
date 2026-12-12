"""Fara Winn, blanket gatherer. Run on the restored Afterward stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Afterward skeletal rig"]
body = bpy.data.objects["Fara Winn"]
assert len(body.data.vertices) == 22071
rng = random.Random(86)
b = portrait(rig)
front = paint("Dunmire grain", src.parent / "march-concepts/fara_winn.webp")
back = paint(
    "Cloth of the mire", src.parent / "march-back-paintings/fara_winn-rear.webp"
)
for mat in (front, back):
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Roughness"].default_value = 0.88
    node.inputs["Specular IOR Level"].default_value = 0.17
skin = material("Cold skin", (0.211, 0.109, 0.083))
horn = material("Horn", (0.127, 0.07, 0.052))
oxblood = material("Torn madder", (0.086, 0.018, 0.024))
russet = material("Thin vein", (0.113, 0.037, 0.027))
leather = material("Ribbon edge", (0.041, 0.024, 0.016))
flax = material("Flax", (0.25, 0.156, 0.091))
brass = material("Antique gilt", (0.337, 0.182, 0.075))
brass.metallic = 0.78
brass.roughness = 0.34
bronze = material("Old brass", (0.112, 0.067, 0.033))
bronze.metallic = 0.74


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def rod(a, c, r, m, n=7):
    tube(lambda u: a.lerp(c, u), r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def bind(o, fn, n, k):
    o.vertex_groups.clear()
    for i in range((n + 1) * (k + 1)):
        weights = fn((i % (n + 1)) / n, (i // (n + 1)) / k)
        for name, w in weights.items():
            if w > 1e-6:
                (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add(
                    [i], w, "REPLACE"
                )


def cloth(name, fn, n, k, m, pixel, weights=None):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    if weights:
        bind(obj, weights, n, k)
    return obj


# The early stage has a single faceted shell from bun to ankle, a bulky
# replica on the reverse, and straight stalks. Rebuild on its named pivots.
for obj in (body, bpy.data.objects["Icosphere"]):
    bpy.data.objects.remove(obj, do_unlink=True)
ink = material("Burnt umber", (0.029, 0.009, 0.008))
blush = material("Moth velvet", (0.338, 0.148, 0.112))
nail = material("Pearl", (0.332, 0.212, 0.133))
locks = [
    material(f"Charcoal {i}", c)
    for i, c in enumerate(
        [
            (0.02, 0.011, 0.008),
            (0.034, 0.018, 0.013),
            (0.053, 0.036, 0.019),
            (0.092, 0.063, 0.045),
        ]
    )
]
wick = material("Living light", (0.86, 0.42, 0.139))
wick.use_nodes = True
node = wick.node_tree.nodes.get("Principled BSDF")
node.inputs["Emission Color"].default_value = (1, 0.363, 0.086, 1)
node.inputs["Emission Strength"].default_value = 2.1
hip = V((0, 0.024, 0.928))
pivot = V((0.019, -0.089, 1.751))
yaw = 0.707
look = Q(Z, yaw) @ Q(X, -0.403)
right, forward, up = [look @ d for d in (X, -Y, Z)]


def local(x, y, z):
    return pivot + right * x + forward * y + up * z


def axis(side):
    return V((0.155 * side, -0.021, 1.512 - 0.019 * side))


def crown(side):
    return V((0.049 * side, -0.211, 1.454 - 0.018 * side))


def feeler(s, t):
    eye = local(0.036 * s, 0.065, 0.019)
    return (
        eye
        + X * (0.388 * t + s * 0.106 * t)
        + Y * (-0.527 * t + 0.094 * s * t)
        + Z
        * (
            0.331 * t
            - 0.403 * t * t
            + 0.117 * s * t * t
            + 0.019 * sin(t * 10)
            + 0.017 * sin(6 * t) * s
        )
    )


def stalk(s, i):
    return "Sensing filament" + str((s + 1) // 2) + ("." + str(i) if i else "")


def shroud(s):
    return "Folded shroud" + str(s)


legs = {}
arms = {}
for s in (-1, 1):
    a = hip + X * 0.074 * s
    h = V((0.106 * s, 0.043 * s, 0.103))
    legs[s] = (a, a.lerp(h, 0.502) - Y * 0.127, h)
    arms[s] = (
        axis(s),
        V((0.255 * s, -0.215, 1.275 - 0.019 * s)),
        crown(s) + V((0.061 * s, -0.018, -0.026)),
    )
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Filament seer"].name = "Head"


def joint(name, a, c, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = a
    j.tail = c
    if parent:
        j.parent = bones[parent]


joint("Body", hip - Z * 0.16, hip)
joint("Spine", hip, V((0, 0, 1.5)), "Body")
joint("Filament throat", V((0, 0, 1.483)), pivot - Z * 0.076, "Spine")
joint("Head", pivot - Z * 0.076, pivot + Z * 0.081, "Filament throat")
joint("Knot", local(0, -0.102, 0), local(0, -0.208, 0), "Head")
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = arms[s]
    joint(shroud(s), a, a + V((0.31 * s, 0.094, -0.733)), "Spine")
    joint(
        "Fold" + k,
        a + V((0.31 * s, 0.094, -0.733)),
        a + V((0.506 * s, 0.18, -1.19)),
        shroud(s),
    )
    joint("Arm" + k, a, e, "Spine")
    joint("Forearm" + k, e, w, "Arm" + k)
    joint("Hand" + k, w, crown(s), shroud(s))
    joint("Train" + k, hip + X * 0.115 * s, hip + X * 0.25 * s - Z * 0.666, "Body")
    a, knee, h = legs[s]
    joint("Thigh" + k, a, knee, "Body")
    joint("Shin" + k, knee, h, "Thigh" + k)
    joint("Pilgrim ankle" + str((s + 1) // 2), h, h - Y * 0.113 - Z * 0.07, "Shin" + k)
    for j in range(5):
        joint(
            stalk(s, j),
            feeler(s, j / 5),
            feeler(s, (j + 1) / 5),
            "Head" if j == 0 else stalk(s, j - 1),
        )
bpy.ops.object.mode_set(mode="OBJECT")

# No frontal landmarks survive in the archive. Fit horizontal sections to
# the profile. The bridge, nostrils, cheeks and empty sockets share one skin.
b.bone = "Head"
levels = [
    (-0.099, 0.007, 0.06, 0.021),
    (-0.093, 0.032, 0.079, -0.007),
    (-0.079, 0.049, 0.083, -0.034),
    (-0.067, 0.058, 0.075, -0.052),
    (-0.055, 0.061, 0.081, -0.069),
    (-0.041, 0.064, 0.078, -0.076),
    (-0.023, 0.069, 0.072, -0.084),
    (-0.008, 0.076, 0.071, -0.088),
    (0.009, 0.079, 0.068, -0.098),
    (0.021, 0.078, 0.069, -0.101),
    (0.036, 0.077, 0.078, -0.102),
    (0.056, 0.078, 0.074, -0.096),
    (0.074, 0.074, 0.07, -0.084),
    (0.092, 0.061, 0.054, -0.068),
    (0.107, 0.031, 0.026, -0.041),
    (0.11, 0.001, 0.002, -0.004),
]


def profile(a, z):
    for i, (lo, *p) in enumerate(levels[:-1]):
        hi, *q = levels[i + 1]
        if z <= hi + 0.00001:
            break
    t = (z - lo) / (hi - lo)
    w, f, g = [p[j] * (1 - t) + q[j] * t for j in range(3)]
    x = w * sin(a)
    y = (f + g + (f - g) * cos(a)) * 0.5
    if cos(a) > 0:

        def plane(u, v, rx, rz):
            return exp(-(((abs(x) - u) / rx) ** 2) - ((z - v) / rz) ** 2)

        y += 0.024 * plane(0, -0.004, 0.011, 0.034) + 0.018 * plane(
            0, -0.014, 0.013, 0.012
        )
        y += 0.009 * plane(0.048, -0.003, 0.022, 0.018) - 0.009 * plane(
            0.035, 0.019, 0.022, 0.017
        )
        y += 0.007 * plane(0.015, -0.021, 0.009, 0.006) - 0.006 * plane(
            0.047, -0.044, 0.018, 0.022
        )
        y += 0.004 * plane(0.031, 0.04, 0.022, 0.01) + 0.004 * plane(
            0.011, -0.047, 0.019, 0.012
        )
    return local(x, y, z)


def facepoint(u, v):
    return profile((u - 0.5) * tau, v * 0.209 - 0.099)


def faceuv(u, v):
    p = facepoint(min(u, 1 - u), v) - pivot
    return max(290, min(337, 313 + 258 * p.x)), max(42, min(79, 61 - 244 * p.z))


head = cloth("Orbital relief", facepoint, 108, 67, front, faceuv)
for s in (-1, 1):
    p = local(0.078 * s, -0.012, -0.007)
    orb(p, (0.013, 0.017, 0.029), skin, 17, (right, forward, up))
    ring(p + right * s * 0.011, forward * 0.013, up * 0.022, 0.0033, horn)
    ring(p - up * 0.035, forward * 0.012, up * 0.015, 0.0017, brass)
    orb(
        local(0.012 * s, 0.084, -0.023),
        (0.0041, 0.0024, 0.0021),
        ink,
        10,
        (right, forward, up),
    )
    # Concentric scar tissue closes around each sensory root.
    root = feeler(s, 0)
    orb(root - 0.014 * forward, (0.024, 0.022, 0.019), skin, 23, (right, forward, up))
    for j in range(3):

        def lip(t):
            a = t * tau
            return (
                root
                + right * ((0.025 - 0.004 * j) * sin(a))
                + up * ((0.017 - 0.003 * j) * cos(a))
                + forward * (0.003 * j - 0.012 * s * sin(a) + 0.0016 * cos(9 * a))
            )

        tube(
            lip,
            0.0046 - 0.00068 * j,
            skin if j == 0 else (russet if j == 1 else blush),
            33,
        )
    for j in range(6):
        tube(
            lambda t: profile(s * (0.479 + 0.528 * t), 0.019 - 0.005 * j - 0.023 * t)
            + forward * (0.009 * (1 - t)),
            lambda t: 0.00042 + 0.0011 * sin(pi * t),
            horn if j % 3 else skin,
            15,
        )
    tube(
        lambda t: profile(s * (0.167 + 0.672 * t), 0.04 + 0.009 * sin(t * pi))
        + forward * 0.001,
        lambda t: 0.0007 + 0.0019 * sin(t * pi),
        horn,
        18,
    )


def mouth(t):
    return (
        profile((2 * t - 1) * 0.451, -0.052 - 0.007 * (2 * t - 1) ** 2)
        + forward * 0.002
    )


tube(mouth, lambda t: 0.0005 + 0.0026 * sin(pi * t), ink, 27)
for side in (-1, 1):
    tube(
        lambda t: mouth(t) + up * side * (0.001 + 0.0033 * sin(t * pi)),
        lambda t: 0.0005 + 0.0032 * sin(t * pi),
        skin if side < 0 else horn,
        25,
    )

# Overlapping swept sections to a knotted bun with loose escaping wisps.
orb(local(0, -0.049, 0.027), (0.087, 0.079, 0.091), locks[0], 23, (right, forward, up))
for i in range(68):
    a = i * tau / 68
    phase = rng.random() * tau
    width = rng.uniform(0.003, 0.009)

    def curl(t):
        r = (
            0.069
            + 0.027 * sin(t * pi)
            + 0.007 * sin(7 * t + phase)
            + 0.003 * sin(18 * t + phase)
        )
        return local(
            r * sin(a + 0.359 * t) * (1 - 0.43 * t * t),
            0.015 + 0.029 * cos(a) - 0.173 * t + 0.009 * cos(12 * t + phase),
            0.028 + r * cos(a + 0.359 * t) * (0.625 + 0.369 * sin(t * pi)) - 0.014 * t,
        )

    tube(curl, lambda t: width * (0.22 + 0.921 * sin(t * pi)), locks[i % 4], 23)
    if i % 2:
        tube(lambda t: curl(t) + up * 0.006, 0.0011, locks[3], 22)
# Side part and a few fine strands tucked in front of the ears.
for s in (-1, 1):
    for i in range(12):

        def part(t):
            q = 0.041 * i
            return local(
                s * (0.079 * sin(t * 1.87) + 0.005 * sin(8 * t + q)),
                0.042 - 0.071 * t + 0.015 * cos(q * 13 + t * 3),
                0.095 - 0.087 * t * t + 0.009 * cos(t * 7 + q * 10),
            )

        tube(part, lambda t: 0.0057 * sin(pi * t) + 0.0006, locks[i % 4], 23)
b.bone = "Knot"
orb(local(0, -0.162, 0.007), (0.069, 0.06, 0.077), locks[0], 18, (right, forward, up))
for i in range(46):
    a = tau * i / 46

    def whorl(t):
        q = t * tau + a
        r = 0.062 + 0.016 * sin(q * 3 + a) + 0.012 * cos(6 * q - a)
        return local(r * sin(q), -0.163 + 0.051 * sin(q * 2 + a), 0.009 + r * cos(q))

    tube(whorl, 0.004 + 0.002 * cos(a), locks[i % 4], 32)
for i in range(27):
    a = tau * i / 27
    tube(
        lambda t: local(
            (0.073 + 0.057 * t) * sin(a) + 0.012 * sin(17 * t + a),
            -0.175 - 0.059 * t + 0.021 * cos(t * 18 + a),
            0.023 + 0.094 * cos(a) - 0.097 * t * t + 0.013 * cos(21 * t + a),
        ),
        lambda t: 0.0017 * (1 - 0.96 * t),
        locks[i % 4],
        27,
    )

# Five sections per organ with a blended sheath and a luminous, feathered tuft.
for s in (-1, 1):

    def probe(t, u):
        d = (feeler(s, t + 0.0001) - feeler(s, t - 0.0001)).normalized()
        x = d.cross(Z).normalized()
        r = 0.0038 + 0.009 * (1 - t) ** 4 + 0.0012 * cos(12 * t) ** 6
        return feeler(s, t) + r * (x * cos(tau * u) + x.cross(d) * sin(tau * u))

    def blend(t, u):
        i = max(0, min(3, int(t * 5 - 0.51)))
        k = smooth((t * 5 - i - 0.57) / 0.86)
        return {stalk(s, i): 1 - k, stalk(s, i + 1): k}

    feel = b.grid("Aerial", probe, 97, 13, blush)
    bind(feel, blend, 97, 13)
    for i in range(4):
        b.bone = stalk(s, i)
        p = feeler(s, 0.078 + 0.201 * i)
        d = (feeler(s, 0.079 + 0.201 * i) - p).normalized()
        x = d.cross(Z).normalized()
        r = 0.005 + 0.009 * (1 - 0.078 - 0.201 * i) ** 4
        ring(p, x * r, x.cross(d) * r, 0.0014, skin, 14)
    b.bone = stalk(s, 4)
    d = (feeler(s, 1) - feeler(s, 0.996)).normalized()
    x = d.cross(Z).normalized()
    y = d.cross(x)
    for j in range(17):
        q = feeler(s, 0.899 + j * 0.0059)
        a = tau * j / 5
        tube(
            lambda t: q
            + d * 0.031 * t
            + (x * cos(a) + y * sin(a)) * 0.013 * sin(t * 2),
            lambda t: 0.0038 * (1 - t) + 0.0002,
            nail if j % 3 else blush,
            8,
        )
    orb(feeler(s, 1) + d * 0.018, (0.007, 0.007, 0.017), wick, 15, (x, y, d))
b.bone = "Filament throat"


def neck(u, v):
    a = u * tau
    centre = V((0, -0.014, 1.463)).lerp(pivot - Z * 0.054, v)
    r = 0.053 + 0.019 * (1 - v) ** 2 + 0.003 * cos(a * 17 + v * 5)
    return centre + V((r * sin(a), -r * cos(a), 0.022 * cos(a)))


cloth(
    "Strained neck",
    neck,
    43,
    22,
    front,
    lambda u, v: (317 + 9 * sin(tau * u), 112 - 36 * v),
)
for i in range(6):
    tube(lambda t: neck((i - 3) * 0.039 + 0.027 * t, t), 0.0022, skin)
b.bone = "Spine"


def bodice(u, v):
    a = tau * u
    r = 0.148 - 0.047 * sin(pi * v) + 0.012 * v + 0.009 * sin(13 * a + v * 4)
    return hip + V(
        (r * sin(a), -r * cos(a) - 0.047 * v, 0.612 * v - 0.044 * sin(a) ** 2 * v)
    )


cloth(
    "Madder brocade",
    bodice,
    63,
    29,
    front,
    lambda u, v: (348 + 21 * sin(tau * u), 312 - 158 * v),
)
for j in range(8):
    a = 0.206 + j * 0.074
    p = bodice(0, a) - Y * 0.008
    ring(p, X * 0.009, Z * 0.011, 0.0027, bronze, 13)
    for s in (-1, 1):
        tube(
            lambda t: p.lerp(bodice(0.118 * s, a + 0.114), t) - Y * 0.031 * sin(t * pi),
            0.0032,
            leather,
        )
for j in range(3):

    def collar(u, v):
        a = u * tau
        r = 0.066 + 0.099 * v + 0.012 * j + 0.009 * sin(11 * a + 3 * v)
        return V(
            (
                r * sin(a),
                -0.036 - r * cos(a),
                1.576
                - 0.025 * j
                - 0.094 * v
                - 0.07 * cos(a) * v
                + 0.013 * sin(4 * a + 6 * v),
            )
        )

    cloth(
        "Tucked cloth",
        collar,
        48,
        11,
        back,
        lambda u, v: (324 + 32 * sin(tau * u), 103 + 14 * j + 16 * v),
    )
    tube(lambda t: collar(t, 1), 0.0039, horn, 49)
for s, (a, e, w) in arms.items():
    k = "." + str(s)
    b.bone = "Arm" + k
    orb(a, (0.063, 0.061, 0.063), skin, 19)
    rod(a, e, lambda t: 0.054 - 0.016 * t + 0.007 * sin(pi * t), skin)
    orb(e, (0.039, 0.04, 0.042), skin)
    for j in range(4):
        p = a.lerp(e, 0.489 + 0.038 * j)
        ring(p, X * 0.047, Y * 0.049, 0.0052, leather if j in (0, 3) else bronze, 24)
    b.bone = "Forearm" + k
    rod(e, w, lambda t: 0.039 + 0.005 * sin(pi * t) - 0.014 * t, skin)
    for j in range(4):
        tube(
            lambda t: e.lerp(w, t) + V((0.011 * (j - 1.5), -0.034 + 0.014 * t, 0)),
            0.0021,
            horn,
        )
    # Curled fingers keep their grip on the same pleat while it opens.
    b.bone = "Hand" + k
    c = crown(s)
    orb(w.lerp(c, 0.521) - Y * 0.021, (0.056, 0.026, 0.039), skin, 18)
    for j in range(4):

        def grip(t):
            return c + V(
                (
                    s * (0.055 - 0.088 * t),
                    -0.031 - 0.033 * sin(pi * t),
                    0.023 - 0.017 * j + 0.029 * sin(t * pi),
                )
            )

        tube(grip, lambda t: 0.011 - 0.004 * t, skin, 14)
        orb(grip(0.92) - Y * 0.006, (0.009, 0.004, 0.006), nail, 11)
        orb(grip(0.45), (0.012, 0.011, 0.012), skin, 9)
    tube(lambda t: w.lerp(c + Z * 0.042, t) - Y * 0.026 * sin(pi * t), 0.013, skin)
    ring(w.lerp(e, 0.137), X * 0.03, Y * 0.031, 0.005, bronze, 23)

# The lower edge of each lobe runs on a second joint. Its tessellated
# veins, short crossbars and scalloped selvage use the same weight field.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = shroud(s)

    def foldweights(u, v):
        f = smooth((v - 0.367) / 0.466)
        return {shroud(s): 1 - f, "Fold" + k: f}

    for j in range(3):

        def wing(u, v):
            a = u * pi
            fold = (
                0.017 * sin(14 * a + 4 * v)
                + 0.009 * sin(35 * a + 7 * v)
                + 0.005 * cos(a * 51 - 6 * v)
            )
            start = V(
                (
                    s * (0.055 + 0.124 * sin(a)),
                    -0.209 * cos(a) + 0.071 * sin(a),
                    1.448 + 0.079 * sin(a) - 0.021 * s + 0.017 * j,
                )
            )
            end = V(
                (
                    s * (0.157 + 0.305 * sin(a) + 0.081 * u),
                    -0.124 + 0.363 * u,
                    0.136
                    + 0.326 * (1 - u) ** 4
                    + 0.084 * sin(a * 2) ** 2
                    + 0.032 * sin(19 * a)
                    + 0.016 * cos(29 * a)
                    + 0.153 * j
                    + 0.062 * j * cos(a * 3),
                )
            )
            p = start.lerp(end, v)
            r = (
                (0.129 + 0.018 * j) * sin(pi * v)
                + 0.027 * j * v
                + fold * (0.36 + 0.64 * v)
            )
            p += V(
                (
                    s * (r * sin(a) + 0.066 * sin(v * pi) + 0.026 * j * v),
                    -r * cos(a) + 0.037 * sin(8 * v + a * 3),
                    0.042 * sin(7 * a + v * 4) * v,
                )
            )
            p.x += s * 0.033 * sin(10 * v + u * 3) * v
            # A scoop at the wrist exposes the inside of the crook.
            p.y += 0.118 * sin(pi * u) * sin(pi * (1 - v)) * (1 - v)
            p.z -= 0.149 * sin(tau * u) * exp(-v * 9)
            return p

        for reverse in (0, 1):

            def angle(u):
                return 0.5 * (u + reverse)

            def pigment(u, v):
                f = 1 - u if reverse else u
                return (
                    (325 if reverse else 321)
                    + (-s if reverse else s) * (f * (64 + 137 * v) + 32 * v),
                    (111 if reverse else 136)
                    + v * (384 - 58 * j)
                    + 0.5 * f * (77 + 13 * j),
                )

            cloth(
                "Leaf lobe",
                lambda u, v: wing(angle(u), v),
                36,
                35,
                back if reverse else front,
                pigment,
                foldweights,
            )

        def piping(fn, r, m, n=37):
            def edge(t, u):
                p = wing(*fn(t))
                d = (wing(*fn(t + 0.0001)) - wing(*fn(t - 0.0001))).normalized()
                x = d.cross(Y).normalized()
                return p + (x * cos(tau * u) + d.cross(x) * sin(tau * u)) * r

            obj = b.grid("Wing seam", edge, n, 5, m)
            bind(obj, lambda t, u: foldweights(*fn(t)), n, 5)

        piping(lambda t: (t, 1), 0.0037, flax, 81)
        piping(lambda t: (0, t), 0.0043, oxblood)
        piping(lambda t: (1, t), 0.0041, horn)
        for i in range(11):
            x = (i + 0.53) / 11

            def rib(t):
                return (
                    x + 0.141 * (1 - t) * sin(x * tau) + 0.009 * sin(8 * t + 4 * x),
                    t,
                )

            piping(rib, 0.0027, flax if (i + j) % 3 else horn, 27)
            for n in range(2):
                u, v = rib(0.386 + 0.268 * n)
                piping(
                    lambda t: (u + 0.057 * t, v + 0.167 * t + 0.015 * sin(t * pi)),
                    0.0016,
                    flax,
                    10,
                )

    # An additional twisted veil descends from the nape to the opposite hip.
    def cross(u, v):
        p = wing(0.582 + 0.297 * u + 0.086 * sin(v * 5), 0.812 * v)
        p.y += 0.056 + 0.012 * sin(u * 22)
        p.x -= s * 0.285 * (1 - v) ** 2
        return p

    cloth(
        "Braided overlap",
        cross,
        24,
        27,
        back,
        lambda u, v: (302 - s * (17 + 12 * u + 85 * v), 102 + 173 * v + 33 * u),
        lambda u, v: foldweights(u, 0.811 * v),
    )

    def pendulum(u, v):
        r = 0.021 * sin(25 * u + v * 6) + 0.012 * sin(43 * u)
        return V(
            (
                s * (0.102 + 0.221 * v + 0.109 * u * v + r),
                -0.114 + 0.34 * u + 0.015 * sin(14 * v),
                1.411 - 1.302 * v + 0.031 * sin(u * 12) * v,
            )
        )

    cloth(
        "Wine lining",
        pendulum,
        19,
        33,
        back,
        lambda u, v: (240 + 36 * u, 160 + 382 * v),
        foldweights,
    )
# Blanket edges interleave on the spine, each side sweeping down from
# its own shoulder blade. Spine and skirt share these inner panels.
for s in (-1, 1):
    k = "." + str(s)
    for j in range(2):

        def stole(u, v):
            x = s * (-0.128 + 0.173 * u + (0.119 + 0.324 * u) * v)
            y = (
                0.201
                + 0.113 * sin(pi * v)
                + 0.093 * v
                + 0.019 * j
                + 0.017 * sin(21 * u + 2 * v)
                + 0.006 * cos(57 * u + v)
            ) * (1 - 0.5 * u * v)
            z = (
                1.552
                - 0.052 * u
                - 0.14 * j
                - (1.26 - 0.123 * j - 0.181 * u) * v
                + 0.032 * sin(18 * u + 4 * v) * v
            )
            return V((x, y, z))

        def weight(u, v):
            f = smooth((v - 0.126) / 0.614)
            return {"Spine": 1 - f, "Train" + k: f}

        cloth(
            "Centre fold",
            stole,
            38,
            31,
            back,
            lambda u, v: (
                311 + s * (u - 0.313) * (52 + 42 * v),
                107 + 342 * v + 62 * j,
            ),
            weight,
        )

    def stole_front(u, v):
        return V(
            (
                s * (0.017 + 0.133 * u + 0.081 * u * v + 0.032 * sin(6 * v)),
                -0.196
                - 0.072 * v
                - 0.026 * sin(7 * u + 4 * v)
                - 0.009 * sin(26 * u)
                + 0.021 * s,
                1.43 - 1.127 * v + 0.146 * u * v + 0.033 * sin(8 * u + 2 * v) * v,
            )
        )

    cloth(
        "Madder drape",
        stole_front,
        24,
        28,
        front,
        lambda u, v: (345 + 23 * u + 8 * sin(7 * v), 154 + 251 * v),
        weight,
    )
for s, (a, knee, h) in legs.items():
    k = "." + str(s)
    b.bone = "Thigh" + k
    rod(a, knee, lambda t: 0.069 - 0.024 * t, horn)
    b.bone = "Shin" + k
    rod(knee, h, lambda t: 0.041 + 0.012 * sin(1.3 * pi * t), skin)
    for i in range(4):
        tube(
            lambda t: knee.lerp(h, t) + V((0.012 * (i - 1.5), -0.043 + 0.013 * t, 0)),
            0.0029,
            horn,
        )
    b.bone = "Pilgrim ankle" + str((s + 1) // 2)

    # A narrow heel, raised instep and a distinct fan of five toes.
    def foot(u, v):
        a = tau * u
        w, d, l, z = [
            (0.047, 0.096, -0.048, 0),
            (0.051, 0.11, -0.052, 0.017),
            (0.05, 0.11, -0.053, 0.038),
            (0.043, 0.08, -0.032, 0.062),
            (0.039, 0.055, -0.01, 0.089),
            (0.036, 0.038, 0, 0.121),
        ][round(v * 5)]
        return V(
            (h.x + w * sin(a) + s * 0.173 * (d * cos(a) - l), h.y - d * cos(a) + l, z)
        )

    cloth(
        "Bare sole",
        foot,
        27,
        5,
        front,
        lambda u, v: ((301 if s < 0 else 332) + 9 * sin(tau * u), 583 - 29 * v),
    )
    for i in range(5):
        x = 0.022 * (i - 2) * s + 0.027 * s
        r = 0.0147 - 0.00164 * i
        p = V((h.x + x, h.y - 0.165 + i * 0.006, 0.0158))
        orb(p, (r, 0.037 - 0.003 * i, r), skin, 14)
        orb(p + V((0, -0.019, r * 0.83)), (r * 0.67, r * 0.82, 0.0033), nail, 9)
        tube(
            lambda t: p.lerp(h + X * 0.008 * i, t) + Z * 0.015 * sin(pi * t),
            0.0034,
            skin,
        )
for j in range(4):

    def pleat(u, v):
        a = tau * u
        r = (
            0.113
            + (0.184 + 0.022 * j) * v
            + 0.021 * sin(21 * a + 3 * v)
            + 0.009 * sin(47 * a + 2 * v)
        )
        z0 = (
            0.118
            + 0.101 * j
            + 0.044 * sin(6 * a + j)
            + 0.017 * cos(33 * a)
            + 0.011 * sin(81 * a)
        )
        return V((sin(a) * r, -cos(a) * r + 0.031 * v, 1.154 + (z0 - 1.154) * v))

    def hemweight(u, v):
        f = smooth((v - 0.169) / 0.58)
        g = smooth((sin(tau * u) + 1) * 0.5)
        return {"Body": 1 - f, "Train.1": f * g, "Train.-1": f * (1 - g)}

    cloth(
        "Ragged blanket",
        pleat,
        112,
        25,
        front if j % 2 else back,
        lambda u, v: (
            (314 if j % 2 else 302) + sin(tau * u) * (32 + 29 * v),
            269 + v * (286 - 45 * j),
        ),
        hemweight,
    )
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type == "MESH" and o.find_armature() == rig:
        o.select_set(True)
bpy.context.view_layer.objects.active = head
bpy.ops.object.join()
head.name = "Silken pilgrim"


def pose(name, t, p, key, beat):
    walk = name == "Move"
    step = sin(p) * walk
    hush = sin(p) * (name == "Idle")
    openup = beat("Attack", 0, 0.291, 0.389, 0.646)
    draw = beat("Attack", 0.131, 0.35, 0.392, 0.506)
    strike = beat("Attack", 0.322, 0.507, 0.539, 0.786)
    lean = beat("Attack", 0.199, 0.441, 0.663, 0.979)
    trail = beat("Attack", 0.514, 0.674, 0.723, 0.971)
    hit = beat("Hit", 0, 0.161, 0.21, 0.68)
    reel = beat("Hit", 0.17, 0.371, 0.459, 0.987)
    search = beat("Victory", 0.031, 0.298, 0.382, 0.657)
    rise = beat("Victory", 0.256, 0.702)
    settle = beat("Victory", 0.654, 0.791, 0.851, 1)
    drop = beat("Yield", 0.063, 0.61)
    fold = beat("Yield", 0.271, 0.922)
    shift = V(
        (
            0.029 * step + 0.056 * draw - 0.073 * lean - 0.063 * hit + 0.045 * search,
            0.061 * draw - 0.12 * strike + 0.093 * hit + 0.028 * drop,
            0.009 * hush
            - 0.023 * step**2
            - 0.032 * draw
            - 0.058 * strike
            - 0.036 * hit
            + 0.022 * rise
            - 0.131 * drop,
        )
    )
    spin = (
        0.041 * hush
        + 0.099 * step
        + 0.218 * draw
        - 0.361 * strike
        + 0.114 * trail
        + 0.228 * hit
        - 0.145 * reel
        - 0.27 * search
        + 0.116 * rise
        + 0.134 * fold
    )
    pitch = (
        0.013 * hush
        - 0.166 * draw
        + 0.386 * strike
        - 0.187 * hit
        + 0.107 * reel
        + 0.124 * search
        - 0.123 * rise
        + 0.317 * drop
    )
    spine = (
        Q(Z, spin)
        @ Q(
            Y, 0.019 * step - 0.061 * draw + 0.102 * hit + 0.092 * search - 0.084 * drop
        )
        @ Q(X, pitch)
    )
    key("Body", Q(), shift)
    key("Spine", spine)
    key(
        "Filament throat",
        Q(
            X,
            0.046 * hush
            - 0.162 * draw
            + 0.175 * strike
            - 0.172 * hit
            + 0.116 * search
            - 0.076 * rise
            + 0.225 * fold,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.164 * hush
            - 0.091 * step
            - 0.26 * draw
            - 0.293 * strike
            + 0.341 * trail
            - 0.396 * hit
            + 0.194 * reel
            - 0.651 * search
            + 0.172 * rise
            - 0.359 * fold,
        )
        @ Q(
            X,
            0.033 * hush
            + 0.079 * draw
            - 0.131 * strike
            + 0.165 * trail
            - 0.162 * reel
            + 0.117 * search
            - 0.169 * rise
            + 0.261 * fold,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            0.039 * hush
            + 0.102 * step
            - 0.162 * draw
            + 0.273 * trail
            + 0.213 * hit
            - 0.123 * reel
            + 0.203 * fold,
        ),
    )
    for s, (a, e, w) in arms.items():
        k = "." + str(s)
        pulse = sin(p + 0.69 * s) * (name in ("Move", "Idle"))
        lift = (
            0.058
            + 0.028 * pulse
            + 0.044 * s * step
            + 0.694 * openup
            + 0.193 * strike
            + 0.117 * trail
            + 0.203 * hit
            + 0.063 * reel
            + 0.183 * search * s
            + 0.691 * rise
            - 0.139 * settle
            + 0.035 * drop
        )
        sweep = (
            0.023 * pulse
            + 0.075 * s * step
            + 0.236 * openup
            - 0.278 * strike
            + 0.187 * trail
            + 0.134 * hit
            + 0.247 * rise
            - 0.102 * drop
        )
        wing = Q(Y, -s * lift) @ Q(X, sweep)
        key(shroud(s), wing)
        airdrag = (
            0.038 * pulse
            + 0.083 * step * s
            + 0.356 * draw
            - 0.154 * strike
            + 0.281 * trail
            - 0.061 * hit
            + 0.131 * reel
            + 0.208 * rise
            + 0.231 * settle
            + 0.052 * drop
        )
        key(
            "Fold" + k,
            Q(Y, -s * airdrag)
            @ Q(
                X,
                -0.046 * step * s
                + 0.175 * strike
                - 0.157 * trail
                - 0.196 * rise
                + 0.138 * fold,
            ),
            Z * (0.156 * drop + 0.083 * strike + 0.048 * hit + 0.044 * search),
        )
        key(
            "Hand" + k,
            Q(
                X,
                0.071 * pulse
                + 0.172 * draw
                - 0.151 * strike
                + 0.174 * rise
                - 0.133 * drop,
            ),
        )
        # Keep the mantle caught in both fists throughout each wing beat.
        goal = a + wing @ (w - a)
        elbow = e + 0.52 * (goal - w) + X * s * (0.131 * openup + 0.133 * rise)
        upper = (e - a).rotation_difference(elbow - a)
        fore = (w - e).rotation_difference(goal - elbow)
        key("Arm" + k, upper)
        key(
            "Forearm" + k,
            upper.inverted() @ fore,
            upper.inverted() @ (goal - a - fore @ (w - e)) - (e - a),
        )
        key(
            "Train" + k,
            Q(
                X,
                0.093 * s * cos(p) * walk
                - 0.074 * strike
                + 0.044 * trail
                - 0.042 * hit,
            )
            @ Q(Y, -s * (0.073 * openup + 0.045 * rise + 0.136 * drop)),
            Z * max(0, -shift.z + 0.02 * walk) - Y * (0.114 * drop + 0.069 * lean),
        )
        # A travelling curl recedes toward each tuft before impact.
        for i in range(5):
            d = 0.019 * i
            whip = beat("Attack", 0.221 + d, 0.347 + d, 0.362 + d, 0.423 + d)
            recoil = beat("Attack", 0.421 + d, 0.524 + d, 0.566 + d, 0.782 + d)
            feel = sin(p - i * 0.52 + s * 0.97) * (name in ("Move", "Idle"))
            transverse = (
                0.057 * feel
                + 0.108 * s * whip
                - 0.119 * s * recoil
                + 0.114 * s * hit
                - 0.08 * s * reel
                + 0.118 * s * search
                - 0.063 * s * rise
                - 0.128 * s * fold
            )
            bend = (
                0.061 * feel
                - 0.248 * whip
                + 0.085 * recoil
                - 0.081 * hit
                + 0.126 * reel
                + 0.131 * search
                - 0.118 * rise
                + 0.076 * settle
                + 0.078 * fold
            )
            key(stalk(s, i), Q(Z, transverse) @ Q(X, bend))
        top, knee, ankle = legs[s]
        lead = lean if s > 0 else 0
        toe = 0.077 * max(0, step * s) ** 2 + 0.269 * lead * (1 - lead)
        target = (
            ankle
            - top
            - shift
            + Y * (0.134 * s * cos(p) * walk - 0.194 * lead)
            + Z * toe
        )
        thigh = knee - top
        lower = ankle - knee
        unit = target.normalized()
        extend = unit * max(0, target.length - thigh.length - lower.length + 0.0001)
        target -= extend
        axis = (thigh - unit * thigh.dot(unit)).normalized()
        length = (
            thigh.length_squared - lower.length_squared + target.length_squared
        ) / (2 * target.length)
        bend = (
            unit * length + axis * max(0, thigh.length_squared - length * length) ** 0.5
        )
        upper = thigh.rotation_difference(bend)
        calf = lower.rotation_difference(target - bend)
        key("Thigh" + k, upper, extend)
        key("Shin" + k, upper.inverted() @ calf)
        key("Pilgrim ankle" + str((s + 1) // 2), calf.inverted())


bake(rig, (92, 34, 60, 18, 68, 50), pose)
