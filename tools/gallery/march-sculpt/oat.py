"""Rhea Oat, wool sorter. Restore the face from the 468 recorded landmarks and rebuild the torn mantle and both carding hands."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 29638
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Wool sorter")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(6803)
front = paint("Sorter and fleece", folder / "march-concepts/rhea_oat.webp")
rear = paint("Torn layers", folder / "march-back-paintings/rhea_oat-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.255, 0.111, 0.067))
rose = material("Nail beds", (0.31, 0.174, 0.112))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.094 * k, 0.029 * k, 0.011 * k))
    for i, k in enumerate((0.31, 0.76, 1, 1.66))
]
reed = [
    material("Raw umber " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0, -1, 0))
right = Z.cross(toward)


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 660,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 660,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    brush.tube("Binding", fn, r if callable(r) else lambda t: r, mat, n)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


red = material("Madder", (0.113, 0.022, 0.019))
steel = material("Tarnished tines", (0.274, 0.228, 0.178))
steel.metallic = 0.67
steel.roughness = 0.51
brass = material("Clasp", (0.357, 0.217, 0.104))
brass.metallic = 0.69
leaf = material("Lichen", (0.148, 0.104, 0.038))
moss = material("Moss", (0.069, 0.062, 0.023))
wool = [
    material("Raw fleece " + str(i), (0.536 * k, 0.419 * k, 0.297 * k))
    for i, k in enumerate((0.42, 0.65, 0.79, 1, 1.22))
]
hip = pt(0, 0, 0.914)
pivot = pt(0.027, 0.023, 1.678)
arms = {
    "-1": (
        pt(-0.211, 0.006, 1.422),
        pt(-0.288, 0.106, 1.169),
        pt(-0.197, 0.269, 1.158),
        pt(-0.145, 0.306, 1.173),
    ),
    "1": (
        pt(0.216, 0.011, 1.425),
        pt(0.288, 0.141, 1.155),
        pt(0.327, 0.258, 1.008),
        pt(0.304, 0.319, 0.941),
    ),
}
handles = {
    "1": pt(-0.418, 0.238, -0.881).normalized(),
    "-1": pt(0.581, 0.041, 0.813).normalized(),
}
tools = {"1": "Implement", "-1": "Second comb"}
digits = ("Index", "Middle", "Ring", "Little")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


place("Root", hip - Z * 0.162, hip)
place("Spine", hip, pt(0, 0, 1.51), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    axis = handles[s]
    place(tools[s], h, h + axis * 0.307, "Hand." + s)
    for j, d in enumerate(digits):
        p = h + axis * (0.034 - j * 0.022) + toward * 0.028
        place(d + "." + s, p, p - sign * X * 0.043, "Hand." + s)
    place("Thumb." + s, h + 0.043 * axis, h + 0.041 * toward, "Hand." + s)
    top = hip + X * 0.113 * sign
    foot = pt(sign * 0.189, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)
for j in range(7):
    a = (j - 3) * 0.523
    p = pt(0.271 * sin(a), -0.174 * cos(a), 1.29)
    place("Rear drape." + str(j), p, p - Z * 0.67, "Spine")
place("Satchel", pt(-0.121, 0.227, 1.14), pt(-0.168, 0.333, 0.793), "Root")
place("Tuft", pt(-0.144, 0.344, 0.939), pt(-0.211, 0.393, 0.818), "Satchel")
place("Front plait", pt(-0.111, 0.078, 1.558), pt(-0.158, 0.223, 1.327), "Spine")
place("Back plait", pt(-0.021, -0.109, 1.608), pt(0.041, -0.211, 1.36), "Spine")
place("Apron", pt(0.003, 0.183, 1.101), pt(0.005, 0.352, 0.417), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# Rhea leans her chin slightly upward. The face landmarks already contain
# the gaze turn, including the depth difference between her cheeks.
local, R, F, up, face, shade = fit_face(
    folder,
    "rhea_oat",
    rig,
    brush,
    front,
    pivot,
    0.032,
    0.199,
    2.051,
    False,
    0.528,
    0.00428,
)
# Extend the last measured brow row behind the hair part.
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    p = face[rim[round(u * (len(rim) - 1))]]
    return p.lerp(
        pt(
            0.073 * sin(pi * (u - 0.5)),
            0.058 * cos(pi * (u - 0.5)),
            1.782 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (325 + 31 * u, 36 - 8 * v))
skull = pt(0, 0.012, 1.683)
oval(skull - pt(0, 0.015, 0.004), X * 0.084, Y * 0.082, Z * 0.102, shade, 33)
for s in (-1, 1):
    ear = skull + pt(0.082 * s, -0.029 * s, -0.006)
    oval(ear, 0.016 * X, 0.019 * Y, 0.029 * Z, skin)
    ring(ear + toward * 0.011, 0.014 * X, 0.024 * Z, 0.0033, skin)
    oval(ear + toward * 0.017, 0.009 * X, 0.004 * Y, 0.014 * Z, shadow)
    ring(ear - Z * 0.028, 0.007 * X, 0.012 * Z, 0.0017, brass, 15)
for indices in [(107, 66, 105, 63, 70), (336, 296, 334, 293, 300)]:
    for j in range(11):

        def brow(t):
            return V(at(t, [face[i] for i in indices])) + pt(
                0.0015 * j * t,
                0.004 + 0.001 * sin(6 * t + j),
                0.00071 * j - 0.006 + 0.003 * sin(4 * t + j * 0.17),
            )

        tube(brow, lambda t: 0.00104 * sin(pi * t) ** 2 + 0.00031, wisps[j % 3], 14)
for line, r, m in [
    ([61, 78, 81, 13, 311, 308, 291], 0.00135, shadow),
    ([61, 146, 91, 181, 17, 405, 321, 375, 291], 0.00161, red),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in line])) + toward * 0.0009,
        lambda t: 0.00024 + r * sin(pi * t),
        m,
        26,
    )
for i in (98, 327):
    oval(face[i] + pt(0, 0.001, 0.001), 0.004 * X, 0.002 * Y, 0.0018 * Z, shadow)


def hair(u, v):
    a = u * tau
    b = v * (1.712 - 0.801 * cos(a - 0.32) + 0.017 * sin(13 * a))
    return skull + pt(
        0.106 * sin(a) * sin(b), 0.132 * cos(a) * sin(b) - 0.018, 0.117 * cos(b) + 0.012
    )


patch(
    "Chestnut curls",
    hair,
    54,
    30,
    rear,
    lambda u, v: (335 + 31 * cos(tau * u), 24 + 49 * v),
)
for s in (-1, 1):
    for j in range(84):
        a = rng.uniform(0.006, 0.424)
        phase = rng.random() * tau

        def coil(t):
            q = phase + t * (13 + j % 17)
            return hair(
                0.038 + s * (a + 0.116 * t + 0.019 * cos(q)),
                0.072 + 0.888 * t + 0.068 * sin(q),
            ) + pt(0.01 * sin(q), 0.011 * cos(q), 0.009 * sin(q + 1))

        tube(coil, lambda t: 0.00062 + 0.0057 * (1 - t**1.4), rng.choice(wisps), 22)
    for j in range(24):

        def tuft(t):
            q = 11 * t + j
            return hair(
                0.032 + s * (0.0021 * j + 0.038 * t + 0.014 * sin(q)),
                0.596 + 0.439 * t + 0.048 * sin(q),
            ) + pt(0.007 * sin(q), 0.009 + 0.004 * cos(q), 0.003 * cos(q))

        tube(tuft, lambda t: 0.0033 * (1 - t) + 0.00017, wisps[j % 4], 14)
    for j in range(29):
        a = rng.uniform(0.056, 0.228)
        end = rng.uniform(0.037, 0.213)

        def tendril(t):
            q = t * 15 + j
            return hair(
                0.037 + s * (a + 0.056 * t + 0.027 * cos(q)), 0.61 + 0.367 * t
            ) + pt(
                s * (0.019 + 0.015 * sin(q)),
                0.024 + 0.008 * sin(q),
                0.018 * cos(q) - end * t * t,
            )

        tube(tendril, lambda t: 0.0023 * (1 - t) + 0.00021, rng.choice(wisps), 21)


def braid(frontward):
    points = (
        [
            pt(-0.064, -0.047, 1.673),
            pt(-0.109, 0.014, 1.566),
            pt(-0.131, 0.182, 1.513),
            pt(-0.156, 0.233, 1.442),
            pt(-0.179, 0.237, 1.377),
        ]
        if frontward
        else [
            pt(-0.012, -0.087, 1.703),
            pt(-0.009, -0.118, 1.597),
            pt(0.023, -0.232, 1.517),
            pt(0.031, -0.326, 1.436),
            pt(0.043, -0.319, 1.345),
        ]
    )

    def path(t):
        return V(at(t, points))

    for j in range(3):
        for k in range(4):
            a = j * tau / 3 + 0.15 * k

            def strand(t):
                return path(t) + pt(
                    0.024 * sin(t * 29 + a) + 0.002 * k,
                    0.013 * cos(t * 58 + 2 * a),
                    0.005 * sin(t * 13 + a),
                )

            for bone, lo, hi in [
                ("Head", 0, 0.282),
                ("Front plait" if frontward else "Back plait", 0.215, 1),
            ]:
                brush.bone = bone
                tube(
                    lambda t: strand(lo + (hi - lo) * t),
                    0.013 if not k else 0.006,
                    wisps[(j + k) % 4],
                    24,
                )
    for t in [0.951, 0.983]:
        ring(path(t), 0.026 * X, 0.022 * Y, 0.005, reed[4], 17)
    for j in range(18):
        drop = rng.uniform(0.051, 0.098)
        tube(
            lambda t: path(1)
            + pt(0.02 * sin(7 * t + j), 0.011 * cos(6 * t + j), -drop * t),
            lambda t: 0.005 * (1 - t) + 0.00033,
            wisps[j % 4],
            13,
        )


braid(False)
braid(True)
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.441),
        pt(0.005, 0.024, 1.637),
        lambda t, v: 0.068 + 0.006 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (336 + 14 * sin(tau * v), 114 - 32 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.199, 0.167, 1.18),
            (0.225, 0.199, 1.288),
            (0.243, 0.191, 1.371),
            (0.227, 0.126, 1.464),
            (0.064, 0.069, 1.502),
        ],
    )
    r = 0.009 * cos(14 * a + 12 * v) + 0.005 * sin(9 * a - 17 * v)
    return pt((w + r) * cos(a), (d + r) * sin(a) + 0.016 * v, z)


patch(
    "Flax bodice",
    bodice,
    67,
    34,
    front,
    lambda u, v: (376 + 16 * cos(tau * u), 212 - 54 * v),
)
for j in range(3):

    def sash(u, v):
        a = tau * u
        return pt(
            0.221 * cos(a),
            0.189 * sin(a),
            1.134 + 0.039 * j + 0.049 * v + 0.014 * sin(a * 3 + j) + 0.009 * cos(a),
        )

    patch(
        "Waist wraps",
        sash,
        56,
        8,
        front,
        lambda u, v: (370 + 24 * cos(tau * u), 221 - 10 * v),
    )
    tube(lambda t: sash(t, 0), 0.0039, reed[1], 47)


# Dense folded olive mantle. Its seven unequal panels overlap where they
# travel apart on a turn. The centre hem is shorter than the side wings.
def cape(t, v, offset=0):
    a = t * 1.887
    w, d, z = at(
        v,
        [
            (0.212, 0.139, 1.527),
            (0.291, 0.196, 1.418),
            (0.364, 0.249, 1.221),
            (0.404, 0.309, 0.961),
            (0.457, 0.372, 0.689),
            (0.464, 0.402, 0.361),
        ],
    )
    ripple = (
        0.016 * cos(13 * a + 3 * v)
        + 0.011 * sin(23 * a - 4 * v)
        + 0.004 * sin(49 * a + 6 * v)
    ) * (0.66 + v * 0.77) + offset
    shortening = 0.386 * exp(-(((t + 0.077) / 0.578) ** 2)) * v**2
    return pt(
        (w + ripple) * sin(a),
        -(d + ripple) * cos(a) - 0.044 * v,
        z
        + shortening
        + 0.049 * sin(7 * a + v) * v
        + 0.019 * cos(17 * a) * v
        + 0.011 * sin(48 * a) * v,
    )


def tufts(fn, n, r, colors):
    for k in range(n):
        p = fn((k + rng.random()) / n)
        length = rng.uniform(0.013, 0.051)
        curl = rng.uniform(0.002, 0.009)
        tube(
            lambda t: p
            + pt(curl * sin(11 * t + k), curl * cos(9 * t + k), -t * length),
            lambda t: r * (1 - t) + 0.00033,
            rng.choice(colors),
            7,
        )


for j in range(7):
    brush.bone = "Rear drape." + str(j)

    def panel(u, v):
        return cape(
            (j + u * 1.17 - 0.076) / 3.5 - 1,
            v * (0.98 + 0.024 * sin(11 * u + j) + 0.009 * cos(26 * u)),
            0.008 * (j % 2),
        )

    patch(
        "Moss mantle",
        panel,
        24,
        34,
        rear,
        lambda u, v: (243 + 42 * (j % 3) + 82 * u, 211 + 104 * v),
    )
    tufts(lambda t: panel(t, 1), 19, 0.0038, [leaf, moss, reed[2], reed[3]])
    tube(lambda t: panel(t, 1), 0.004, moss, 25)
    for i in range(14):
        u, v = rng.random() * 0.967, rng.random() * 0.969
        tube(lambda t: panel(u + 0.027 * t, v + 0.018 * sin(5 * t)), 0.0024, leaf, 6)
    if j in (0, 6):
        tube(lambda t: panel(j / 6, t), 0.0061, leaf, 37)
brush.bone = "Spine"
for side in (-1, 1):

    def shoulder(u, v):
        # The raised comb needs clearance on the right of her chest.
        a = u * 1.979
        z = (
            1.484
            - 0.101 * u
            + 0.042 * sin(4 * a)
            - (0.087 + 0.08 * u) * v
            + 0.016 * sin(12 * a + v * 9)
        )
        r = 0.014 * sin(11 * a + 7 * v)
        return pt(
            0.021 + side * ((0.254 + 0.096 * v + r) * sin(a) + 0.052 * u),
            (0.177 + 0.039 * v + r) * cos(a) + 0.046,
            z + 0.016 * (side < 0) * u,
        )

    patch(
        "Draped shoulder",
        shoulder,
        51,
        14,
        rear,
        lambda u, v: (292 + 68 * u, 217 + 78 * v),
    )
    tufts(lambda t: shoulder(t, 1), 38, 0.0039, [moss, leaf, reed[3]])
    tube(lambda t: shoulder(t, 1), 0.006, moss, 37)

    # A continuous shoulder yoke underneath the ruched hood.
    def yoke(u, v):
        return shoulder(u, 0.059).lerp(
            pt(0.014 + 0.24 * side * sin(2 * u), 0.145 * cos(2 * u), 1.377), v
        ) + Z * 0.019 * sin(pi * v)

    patch(
        "Shoulder lining", yoke, 31, 13, rear, lambda u, v: (256 + 86 * u, 227 + 83 * v)
    )
    tube(lambda t: shoulder(t, 0.031), 0.012, moss, 26)


def collar(u, v):
    a = u * tau
    return pt(
        (0.064 + 0.217 * v) * sin(a),
        -(0.073 + 0.121 * v) * cos(a),
        1.537 - 0.119 * v + 0.019 * sin(a * 9 + 5 * v),
    )


patch(
    "Mantle lining",
    collar,
    65,
    12,
    rear,
    lambda u, v: (329 + 82 * sin(u * tau), 220 + 77 * v),
)
for j in range(4):

    def hood(u, v):
        a = tau * u
        fold = 0.042 * j + 0.049 * v + 0.029 * sin(pi * v) + 0.008 * cos(9 * a + v)
        return pt(
            (0.105 + 0.778 * fold) * sin(a),
            -(0.092 + 0.758 * fold) * cos(a) - 0.038,
            1.546
            - 0.041 * j
            - 0.047 * v
            - 0.015 * cos(a * 3 + j)
            + (0.046 * j - 0.003) * sin(a) ** 2,
        )

    def turnback(u, v):
        a = tau * u
        return hood(u, 0).lerp(collar(u, 0.11 + 0.237 * j), v) + Z * 0.008 * sin(v * pi)

    patch(
        "Hood lining",
        turnback,
        48,
        6,
        rear,
        lambda u, v: (323 + 69 * sin(tau * u), 240 + 57 * v),
    )
    patch(
        "Ruched hood",
        hood,
        68,
        12,
        rear,
        lambda u, v: (334 + 84 * sin(tau * u), 218 + 21 * j + 27 * v),
    )
    tube(lambda t: hood(t, 1), 0.006, moss, 63)

    # Narrow welts hold the folds apart around her nape.
    def welt(t):
        a = tau * (t - 0.5) * 0.56
        return hood(a / tau, 0.51) + pt(
            0.008 * sin(a), -0.026 * cos(a), 0.003 * sin(11 * a)
        )

    tube(welt, lambda t: 0.004 + 0.005 * sin(pi * t), moss, 46)
    tube(lambda t: welt(t) + pt(0, -0.007, 0.003), 0.0029, leaf, 46)
    tufts(lambda t: hood(t, 1), 19, 0.0034, [moss, leaf, reed[3]])
clasp = pt(0.021, 0.261, 1.458)
ring(clasp, 0.024 * X, 0.023 * Z, 0.0041, brass, 25)
tube(lambda t: clasp + pt(-0.026 + 0.052 * t, 0.004, 0.009 - 0.017 * t), 0.0028, brass)
for side in (-1, 1):
    tube(
        lambda t: clasp + pt(side * t * 0.024, 0.003 + 0.006 * sin(6 * t), -0.088 * t),
        0.004,
        oak,
        14,
    )
# Multiple skirts. The brown overdress opens to reveal a dark petticoat.
brush.bone = "Root"


def skirts(u, v, extra=0):
    a = tau * u
    r = (
        0.211
        + 0.191 * v**0.761
        + extra
        + 0.013 * sin(18 * a + v * 4)
        + 0.012 * cos(9 * a - 6 * v)
        + 0.005 * sin(35 * a)
    )
    return pt(
        r * cos(a),
        0.033 * v + 0.841 * r * sin(a),
        1.155 - 0.874 * v + 0.023 * cos(7 * a) * v + 0.009 * sin(22 * a + v),
    )


patch(
    "Underskirt",
    skirts,
    122,
    29,
    rear,
    lambda u, v: (334 + 72 * sin(tau * u), 379 + 169 * v),
)
tufts(lambda t: skirts(t, 1), 58, 0.0044, reed[:3])
for j in range(11):
    length = rng.uniform(0.819, 0.945)

    def skirt(u, v):
        return skirts(
            (j + u * 1.139 - 0.008) / 11 + 0.014 * sin(4 * v + j),
            v * (length + 0.019 * sin(8 * u + j) + 0.007 * cos(26 * u)),
            0.027 + 0.004 * sin(j + 7 * v),
        )

    patch(
        "Homespun",
        skirt,
        16,
        21,
        rear,
        lambda u, v: (278 + 59 * (j % 2) + 29 * u, 385 + 91 * v),
    )
    tube(lambda t: skirt(t, 0.981), 0.0033, reed[j % 4], 24)
    tufts(lambda t: skirt(t, 1), 10, 0.0034, reed)
brush.bone = "Apron"


def apron(u, v):
    return skirts(
        0.149 + 0.227 * u,
        v * (0.818 + 0.024 * cos(15 * u) + 0.009 * sin(39 * u)),
        0.048 + 0.01 * cos(28 * u + 3 * v),
    )


patch(
    "Threadbare apron", apron, 55, 32, rear, lambda u, v: (394 - 82 * u, 389 + 101 * v)
)
tufts(lambda t: apron(t, 1), 37, 0.0036, reed)
for v in (0.089, 0.949, 0.969):
    tube(lambda t: apron(t, v), 0.0032, reed[2], 34)

# Slung bag with raw wool spilling over its lower front lip.
brush.bone = "Satchel"


def bag(u, v):
    a = tau * u
    r = 0.082 + 0.038 * sin(pi * v) + 0.007 * sin(6 * a + v * 8)
    return pt(
        -0.155 + r * cos(a),
        0.294 + 0.049 * v + 0.768 * r * sin(a),
        0.997 - 0.21 * v - 0.043 * sin(a) * (1 - v) + 0.012 * cos(2 * a),
    )


patch(
    "Hemp satchel",
    bag,
    52,
    25,
    front,
    lambda u, v: (296 + 24 * cos(tau * u), 318 + 47 * v),
)
oval(pt(-0.155, 0.344, 0.791), 0.088 * X, 0.067 * Y, 0.026 * Z, reed[4], 22)
for v in (0.004, 0.056, 0.957):
    tube(lambda t: bag(t, v), 0.0056, straw, 45)
for i in (0, 0.5):
    for j in range(2):
        tube(
            lambda t: bag(i, 0).lerp(pt(-0.012 - 0.178 * i * 2, 0.192, 1.186), t)
            + pt(
                0.004 * sin(19 * t + j * pi),
                0.019 * sin(pi * t),
                0.004 * cos(19 * t + j * pi),
            ),
            0.0053,
            reed[j + 3],
            22,
        )
for j in range(26):
    a = j * 2.39
    r = 0.095 * sqrt(j / 26)
    p = pt(
        -0.151 + r * cos(a),
        0.309 + 0.836 * r * sin(a),
        1.051 - 0.054 * j / 26 + 0.017 * sin(3 * j),
    )
    if j > 19 and sin(a) > 0.08:
        brush.bone = "Tuft"
        p += pt(-0.024, 0.039, -0.051)
    else:
        brush.bone = "Satchel"
    oval(p, 0.043 * X, 0.036 * Y, 0.039 * Z, rng.choice(wool[:3]), 10)
    for i in range(7):
        b = 0.898 * i

        def curl(t):
            q = t * 18 + j + 2 * i
            return p + pt(
                0.032 * cos(b) + 0.013 * cos(q),
                0.026 * sin(b) + 0.013 * sin(q),
                0.051 - 0.103 * t + 0.011 * cos(14 * t + b),
            )

        tube(curl, lambda t: 0.008 * sin(t * pi) + 0.0024, rng.choice(wool), 15)

# The two combs have opposed grips. Build each fist around its own axis.
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(u, v):
        return (
            0.084
            + 0.019 * sin(pi * u)
            + 0.009 * sin(7 * v * tau + 13 * u)
            + 0.006 * cos(v * tau * 11 + 8 * u)
        )

    sleeve = arc(a + Z * 0.029, e - Z * 0.011, linen, Y)
    patch(
        "Blouse",
        sleeve,
        32,
        46,
        front,
        lambda u, v: (427 + 11 * sin(v * tau), 218 + 29 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, moss)
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (317 + 29 * sin(tau * v), 241 + 28 * t),
    )
    for j in range(2):

        def cuff(u, v):
            return (
                sleeve(0.689 + 0.112 * j + 0.14 * u + 0.054 * cos(tau * v * 3 + j), v)
                + 0.011 * sin(pi * u) * (sleeve(0.952, v) - e).normalized()
            )

        patch(
            "Gathered cuff",
            cuff,
            11,
            49,
            front,
            lambda u, v: (422 + 11 * cos(v * tau), 231 + 18 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
    patch(
        "Sorter forearm",
        arc(
            e,
            w,
            lambda t, v: 0.046
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        front,
        lambda t, v: (438 + 5 * sin(v * tau), 264 + 34 * t),
    )
    brush.bone = "Hand." + s
    axis = handles[s]
    width = axis.cross(Y).normalized()
    oval(w, 0.039 * X, 0.042 * Y, 0.042 * Z, skin)
    oval(
        w.lerp(h, 0.69) - toward * 0.008,
        width * 0.041,
        toward * 0.043,
        axis * 0.058,
        skin,
        18,
    )
    for j, digit in enumerate(digits):
        brush.bone = digit + "." + s
        base = h + axis * (0.033 - 0.022 * j)

        def curl(t):
            q = t * 3.867 - 0.856
            return (
                base
                + width * (0.034 * cos(q))
                + toward * (0.034 * sin(q))
                + 0.004 * axis * sin(t * 4)
            )

        tube(curl, lambda t: (0.013 - 0.003 * t) * (0.876 if j == 3 else 1), skin, 20)
        oval(
            curl(0.851) - width * 0.009,
            axis * 0.0067,
            toward * 0.008,
            width * 0.0021,
            rose,
        )
        for v in (0.327, 0.649):
            c = curl(v)
            oval(c, 0.0121 * axis, 0.013 * toward, 0.0121 * width, skin)
    brush.bone = "Thumb." + s

    def thumb(t):
        return (
            h
            + axis * (0.036 + 0.015 * sin(t * pi))
            + width * (-0.029 + 0.048 * t)
            + toward * (-0.021 + 0.067 * t)
        )

    tube(thumb, lambda t: 0.019 - 0.005 * t, skin)
    oval(thumb(0.864) + toward * 0.009, width * 0.008, axis * 0.01, Y * 0.002, rose)
    brush.bone = tools[s]
    tube(
        lambda t: h + axis * (-0.079 + 0.228 * t),
        lambda t: 0.019 + 0.009 * t**6 + 0.005 * (1 - t) ** 9,
        oak,
    )
    for i in (-0.069, 0.086, 0.096):
        ring(h + i * axis, 0.021 * width, 0.021 * Y, 0.0031, brass)
    center = h + 0.141 * axis

    def stock(u, v):
        a = v * tau
        return (
            center
            + width * (0.21 * u - 0.105)
            + (0.014 * Y * cos(a) + 0.029 * axis * sin(a))
            * (0.994 - 0.289 * abs(2 * u - 1) ** 7)
        )

    patch(
        "Carved comb back",
        stock,
        26,
        16,
        front,
        lambda u, v: (401 + 37 * u, 342 + 24 * u + 6 * sin(tau * v)),
    )
    for i in (-1, 1):
        oval(center + i * 0.104 * width, 0.008 * width, 0.014 * Y, 0.022 * axis, oak)
    for i in (-1, 0, 1):
        for side in (-1, 1):
            bead(center + width * (0.076 * i) + Y * 0.015 * side, 0.0062, brass)
    for j in range(15):
        p = center + width * (j - 7) * 0.0131
        tube(
            lambda t: p
            + axis * (0.023 + t * (0.124 + 0.003 * sin(j)))
            + toward * 0.008 * t * t,
            lambda t: 0.00496 * (1 - t**2) + 0.00043,
            steel,
            8,
        )
        ring(p + axis * 0.028, width * 0.005, Y * 0.005, 0.0019, iron, 8)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.092 * X, 0.096 * Y, 0.273 * Z, reed[1], 16)
    brush.bone = "Shin." + s

    def hose(u, v):
        a = tau * u
        r = 0.057 + 0.028 * v + 0.006 * sin(33 * v + 6 * a)
        return h.lerp(k, v) + pt(r * cos(a), r * sin(a), 0)

    patch(
        "Leg wraps",
        hose,
        36,
        26,
        front,
        lambda u, v: (286 + 13 * sin(tau * u), 565 - 31 * v),
    )
    for j in range(3):
        tube(
            lambda t: hose(t, 0.082 + 0.06 * j + 0.04 * cos(t * tau)),
            0.007,
            reed[3],
            26,
        )
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.131, 0.052),
                (0.025, 0.074, 0.146, 0.055),
                (0.065, 0.072, 0.142, 0.051),
                (0.089, 0.071, 0.107, 0.028),
                (0.119, 0.066, 0.071, 0),
                (0.175, 0.072, 0.071, 0),
            ],
        )
        return sole + pt(width * cos(a), shift + length * sin(a), z)

    patch(
        "Leather boot",
        shoe,
        46,
        25,
        front,
        lambda u, v: (258 + 11 * sin(tau * u) + 15 * v, 622 - 34 * v),
    )
    oval(sole + pt(0, 0.052, 0.012), right * 0.066, toward * 0.132, Z * 0.012, ash, 18)
    for v in (0.15, 0.21, 0.72, 0.91):
        tube(lambda t: shoe(t, v), 0.006, oak if v > 0.31 else ash, 40)
    for j in range(3):
        p = h + pt(0, 0.063 - 0.015 * j, -0.034 + j * 0.021)
        tube(
            lambda t: p
            + pt(0.053 * (2 * t - 1), 0.037 * sin(pi * t), 0.01 * sin(pi * t)),
            0.006,
            reed[2],
            14,
        )


finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = walk * sin(p)
    step = walk * sin(2 * p)
    look = (name == "Idle") * sin(p)
    breath = (name == "Idle") * sin(2 * p)
    sort = beat("Idle", 0.092, 0.39, 0.531, 0.842)
    gather = beat("Attack", 0.016, 0.239, 0.306, 0.45)
    drive = beat("Attack", 0.299, 0.518, 0.538, 0.742)
    rake = beat("Attack", 0.351, 0.529, 0.564, 0.828)
    check = beat("Attack", 0.583, 0.75, 0.805, 1)
    hurt = beat("Hit", 0, 0.161, 0.247, 0.603)
    recoil = beat("Hit", 0.25, 0.544, 0.621, 1)
    lift = beat("Victory", 0.03, 0.358, 0.57, 0.862)
    spread = beat("Victory", 0.308, 0.577, 0.674, 0.936)
    proud = beat("Victory", 0.692, 0.941)
    sink = beat("Yield", 0.153, 0.834)
    bend = beat("Yield", 0.01, 0.216, 0.262, 0.553)
    shift = pt(
        0.023 * stride + 0.042 * gather - 0.044 * drive - 0.032 * hurt,
        0.012 * look - 0.049 * gather + 0.101 * drive - 0.05 * hurt - 0.027 * sink,
        0.007 * breath
        - 0.013 * step
        - 0.039 * gather
        - 0.053 * drive
        - 0.033 * check
        - 0.058 * recoil
        + 0.021 * lift
        - 0.112 * sink,
    )
    key("Root", Q(), shift)
    pitch = (
        0.018 * breath
        + 0.021 * step
        + 0.091 * gather
        + 0.271 * drive
        + 0.039 * check
        - 0.197 * hurt
        + 0.138 * recoil
        - 0.093 * lift
        - 0.071 * proud
        + 0.398 * sink
        + 0.207 * bend
    )
    yaw = (
        0.093 * stride
        + 0.066 * look
        + 0.39 * gather
        - 0.21 * drive
        - 0.091 * rake
        + 0.087 * check
        - 0.281 * hurt
        - 0.123 * lift
        + 0.15 * spread
        + 0.101 * sink
    )
    spine = Q(X, pitch) @ Q(Z, yaw)
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.194 * look
            + 0.143 * stride
            - 0.431 * gather
            + 0.132 * drive
            + 0.296 * hurt
            - 0.387 * lift
            + 0.35 * spread
            - 0.151 * proud
            + 0.243 * sink,
        )
        @ Q(
            X,
            0.199 * sort
            + 0.042 * step
            + 0.116 * gather
            - 0.148 * drive
            + 0.195 * check
            - 0.304 * hurt
            + 0.267 * recoil
            - 0.221 * lift
            + 0.117 * spread
            - 0.051 * proud
            + 0.369 * sink,
        ),
    )
    key(
        "Front plait",
        Q(
            X,
            -0.074 * look
            + 0.169 * stride
            + 0.146 * gather
            - 0.233 * drive
            + 0.163 * check
            + 0.287 * hurt
            - 0.213 * lift
            - 0.319 * sink,
        )
        @ Q(Y, -0.207 * drive + 0.155 * lift),
    )
    key(
        "Back plait",
        Q(
            Y,
            0.084 * look
            + 0.214 * stride
            - 0.222 * gather
            + 0.313 * drive
            - 0.186 * check
            + 0.221 * hurt
            + 0.272 * spread
            + 0.112 * sink,
        )
        @ Q(X, -0.244 * hurt + 0.143 * recoil + 0.192 * lift - 0.261 * sink),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.046 * look
            + 0.131 * stride
            + 0.159 * gather
            - 0.239 * drive
            + 0.181 * check
            + 0.226 * hurt
            - 0.103 * lift
            - 0.268 * sink,
        )
        @ Q(Y, 0.104 * hurt - 0.121 * spread),
    )
    key(
        "Tuft",
        Q(
            Y,
            0.115 * stride
            + 0.092 * sort
            + 0.257 * rake
            - 0.154 * check
            + 0.225 * recoil
            - 0.209 * spread
            - 0.307 * bend,
        ),
    )
    key(
        "Apron",
        Q(
            X,
            0.059 * step
            + 0.056 * gather
            - 0.109 * drive
            + 0.105 * check
            + 0.113 * hurt
            - 0.133 * lift
            - 0.224 * sink,
        ),
    )
    for j in range(7):
        side = (j - 3) / 3
        key(
            "Rear drape." + str(j),
            Q(
                X,
                -pitch * 0.686
                + 0.043 * look
                + 0.136 * walk * sin(p + j * 0.439)
                + 0.081 * gather
                - 0.079 * rake
                + 0.108 * check
                + 0.151 * hurt
                - 0.119 * lift
                + 0.076 * spread
                + 0.08 * sink,
            )
            @ Q(
                Y,
                -side
                * (
                    0.059 * sort
                    + 0.101 * gather
                    + 0.145 * rake
                    + 0.086 * hurt
                    + 0.205 * lift
                    + 0.115 * sink
                ),
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            - shift
        )
        knee = k.lerp((a + dest) * 0.5, 0.39) + toward * (
            0.046
            + 0.052 * max(0, phase)
            + 0.047 * drive
            + 0.031 * gather
            + 0.138 * sink
            + 0.029 * recoil
        )
        upper = (k - a).rotation_difference(knee - a)
        lower = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, upper)
        key(
            "Shin." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (knee - a) - (k - a),
        )
        key("Foot." + s, lower.inverted(), lower.inverted() @ (dest - knee) - (h - k))
    # Both wrists follow independent targets. Keeping each handle rigid to
    # the palm lets the combs turn over as the elbows change direction.
    for s, (a, e, w, h) in arms.items():
        if s == "1":
            swing = (
                Q(Z, -0.162 * rake + 0.217 * check - 0.09 * stride)
                @ Q(
                    X,
                    -1.43 * rake
                    - 0.601 * check
                    + 0.223 * gather
                    - 0.271 * hurt
                    - 0.346 * sink
                    - 1.878 * lift
                    - 0.711 * spread,
                )
                @ Q(Y, -0.297 * rake + 0.446 * gather - 0.212 * lift + 0.417 * spread)
            )
            target = w + pt(
                0.027 * stride
                + 0.088 * gather
                - 0.012 * drive
                + 0.076 * check
                + 0.053 * hurt
                - 0.091 * lift
                + 0.298 * spread
                + 0.054 * sink,
                0.041 * stride
                - 0.121 * gather
                + 0.251 * drive
                + 0.102 * check
                + 0.03 * hurt
                + 0.141 * lift
                - 0.121 * spread
                + 0.039 * sink,
                0.026 * walk
                + 0.121 * gather
                + 0.381 * drive
                + 0.074 * rake
                + 0.158 * check
                + 0.103 * hurt
                + 0.475 * lift
                + 0.143 * spread
                + 0.031 * bend
                + 0.047 * sink,
            )
        else:
            swing = (
                Q(
                    Z,
                    0.213 * sort
                    + 0.161 * stride
                    - 0.479 * gather
                    + 0.25 * drive
                    + 0.211 * hurt
                    - 0.246 * spread,
                )
                @ Q(
                    X,
                    0.148 * sort
                    + 0.229 * gather
                    - 0.312 * drive
                    + 0.162 * check
                    + 0.297 * hurt
                    - 0.172 * lift
                    + 0.441 * spread
                    + 0.97 * sink,
                )
                @ Q(
                    Y,
                    -0.234 * sort
                    - 0.257 * gather
                    - 0.11 * rake
                    - 0.474 * lift
                    - 0.611 * spread
                    + 0.502 * sink,
                )
            )
            target = w + pt(
                -0.032 * stride
                + 0.047 * sort
                - 0.042 * gather
                - 0.147 * drive
                + 0.064 * check
                + 0.063 * hurt
                - 0.114 * lift
                - 0.127 * spread
                - 0.085 * sink,
                -0.026 * stride
                + 0.053 * sort
                + 0.108 * gather
                - 0.115 * drive
                + 0.039 * check
                + 0.047 * hurt
                + 0.111 * lift
                - 0.119 * spread
                + 0.043 * sink,
                0.01 * breath
                - 0.041 * sort
                + 0.108 * gather
                - 0.056 * drive
                + 0.113 * recoil
                + 0.18 * lift
                + 0.158 * spread
                - 0.097 * sink,
            )
        axis = (target - a).normalized()
        # Keep both arms one continuous chain even at the bottom of Yield.
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.001)
        target = a + axis * distance
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(0.789 * int(s), -0.69, -0.812)
        normal = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + normal * sqrt(max(0.00009, (e - a).length_squared - length**2))
        )
        upper = (e - a).rotation_difference(joint - a)
        lower = (w - e).rotation_difference(target - joint)
        key("Arm." + s, upper)
        key(
            "Forearm." + s,
            upper.inverted() @ lower,
            upper.inverted() @ (joint - a) - (e - a),
        )
        key(
            "Hand." + s,
            lower.inverted() @ swing,
            lower.inverted() @ (target - joint) - (w - e),
        )
        key(tools[s])
        for j, d in enumerate(digits):
            key(
                d + "." + s,
                Q(
                    handles[s],
                    0.022 * breath
                    + 0.058 * sort
                    - 0.051 * gather
                    + 0.069 * hurt
                    - 0.06 * lift
                    + 0.143 * sink,
                ),
            )
        key(
            "Thumb." + s,
            Q(
                handles[s],
                0.069 * sort
                + 0.062 * drive
                + 0.073 * recoil
                + 0.074 * spread
                - 0.089 * sink,
            ),
        )


bake(rig, (90, 34, 46, 20, 72, 54), pose)
