"""Inder Clay. Carve a wire-repaired vessel and animate the patcher under his stitched hides."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 22055
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Crucible patcher")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(8871)
front = paint("Cinderward", folder / "march-concepts/inder_clay.webp")
rear = paint("Torn layers", folder / "march-back-paintings/inder_clay-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.139, 0.059, 0.032))
rose = material("Nail beds", (0.191, 0.108, 0.063))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.024 * k, 0.018 * k, 0.018 * k))
    for i, k in enumerate((0.21, 0.51, 1, 1.91))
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


red = material("Sienna", (0.16, 0.039, 0.023))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
moss = reed[1]
hip = pt(-0.01, 0, 0.956)
pivot = pt(0.016, 0.043, 1.722)
center = pt(0.316, 0.329, 1.324)
clay = material("Kiln ash", (0.112, 0.074, 0.061))
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683
wire = material("Copper wire", (0.331, 0.124, 0.058))
wire.metallic = 0.739
grey = [
    material("Pewter grey" + str(j), (0.113 * k, 0.096 * k, 0.093 * k))
    for j, k in enumerate([0.441, 1, 1.672, 2.542])
]
arms = {
    "-1": (
        pt(-0.216, -0.009, 1.456),
        pt(-0.301, 0.012, 1.122),
        pt(-0.298, 0.087, 0.861),
        pt(-0.296, 0.117, 0.786),
    ),
    "1": (
        pt(0.221, 0.0, 1.468),
        pt(0.495, 0.091, 1.363),
        pt(0.429, 0.428, 1.237),
        pt(0.362, 0.470, 1.218),
    ),
}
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
place("Spine", hip, pt(0, 0, 1.57), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    for j, d in enumerate(digits):
        p = h + (
            pt(0.017 * j, -0.009 * j, -0.017 - 0.008 * j)
            if sign == 1
            else pt(-0.008 * j, -0.019 * (j - 1.5), -0.031)
        )
        place(
            d + "." + s,
            p,
            p + pt(-0.048 if sign == 1 else 0.018, 0.013, -0.042),
            "Hand." + s,
        )
    place(
        "Thumb." + s,
        h + pt(0.019 * sign, -0.022, 0.021),
        h + pt(-0.037 * sign, 0.04, 0.013),
        "Hand." + s,
    )
    top = hip + X * 0.113 * sign
    foot = pt(sign * 0.179, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)
place("Implement", center, center + toward * 0.152, "Hand.1")
for j in range(7):
    a = (j - 3) * 0.419
    p = pt(0.268 * sin(a), -0.179 * cos(a), 1.473)
    place("Rear drape." + str(j), p, p - Z * 0.811, "Spine")
place("Mantle", pt(-0.219, 0.021, 1.462), pt(-0.363, 0.111, 0.891), "Arm.-1")
place("Bib", pt(-0.031, 0.191, 1.138), pt(-0.011, 0.267, 0.57), "Root")
place("Pincers", pt(0.119, 0.224, 1.064), pt(0.144, 0.281, 0.732), "Root")
place("Neckerchief", pt(0.044, 0.183, 1.471), pt(0.084, 0.223, 1.316), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "inder_clay",
    rig,
    brush,
    front,
    pivot,
    -0.106,
    0.171,
    2.173,
    False,
    0.562,
    0.00477,
)
# His chin is lifted and turned. Round off the underside at the nape
# and turn it inside the neck instead of stretching the hidden cheek.
for v in bpy.data.objects["Mandible return"].data.vertices:
    t = (v.index % 23) / 22
    weight = smooth((v.index // 23) / 9)
    p = pt(
        0.018 + 0.047 * sin(pi * (t - 0.5)),
        0.011 + 0.033 * cos(pi * (t - 0.5)),
        1.652 + 0.046 * abs(2 * t - 1),
    )
    v.co = v.co.lerp(p, weight)
# Extend the last measured brow row behind the hair part.
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    p = face[rim[round(u * (len(rim) - 1))]]
    return p.lerp(
        pt(
            0.053 * sin(pi * (u - 0.5)) + 0.016,
            0.066 * cos(pi * (u - 0.5)),
            1.841 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (326 + 18 * u, 28 - 4 * v))
skull = pt(0.002, 0.012, 1.738)
shade.diffuse_color = (0.091, 0.035, 0.021, 1)
oval(skull - pt(0, 0.015, 0.004), X * 0.073, Y * 0.074, Z * 0.097, shade, 33)
for s in (-1, 1):
    # Join the exposed edge of the measured cheeks and jaw to the skull.
    # On the near side the plane between hair and earlobe is fully visible.
    jaw = bpy.data.objects["Mandible return"].data.vertices
    i = 0 if s < 0 else 22
    outline = [jaw[j * 23 + i].co.copy() for j in reversed(range(10))]
    outline.extend(temple(0 if s < 0 else 1, j / 8) for j in range(1, 9))

    def sidewall(u, v):
        p = outline[round(17 * u)]
        end = skull + pt(s * 0.053, -0.002, 0.077 * u - 0.039)
        return p.lerp(end, v) + pt(0.014 * s * sin(v * pi), 0, 0)

    brush.grid("Temple return", sidewall, 17, 9, shade)
    ear = skull + pt(0.081 * s, -0.035 * s, -0.009)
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

        tube(brow, lambda t: 0.00177 * sin(pi * t) ** 2 + 0.00031, wisps[j % 2], 14)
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
# Build out the underside first. The copper wisps on the left jaw
# and the silver chin hairs must grow on a continuous surface.
chin = face[152]
oval(chin + pt(-0.012, -0.034, 0.008), X * 0.034, Y * 0.041, Z * 0.019, wisps[1], 25)
for s, idx in [
    (-1, [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152]),
    (1, [454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152]),
]:
    for j in range(55):
        p = V(at(j / 54, [face[i] for i in idx]))
        q = pt(0.021 + 0.046 * s, 0.043, 1.668 + 0.033 * (1 - j / 54))

        def whisk(t):
            return p.lerp(q, t) + pt(
                0.004 * s * sin(pi * t) + 0.002 * cos(11 * t + j),
                0.002 * sin(14 * t + j),
                -0.014 * sin(pi * t),
            )

        tube(whisk, lambda t: 0.0038 * (1 - 0.6 * t), rng.choice(wisps + grey[:2]), 9)
# Split upper lip, tarnished sideburns and greying chin, traced against
# the working face instead of a solid beard masking the lower jaw.
for s, lip, cheek in [
    (
        -1,
        [2, 97, 40, 39, 61, 146],
        [127, 234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152],
    ),
    (
        1,
        [2, 326, 270, 269, 291, 375],
        [356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152],
    ),
]:
    for j in range(27):

        def moustache(t):
            return V(at(t, [face[i] for i in lip])) + pt(
                s * 0.00061 * j * t,
                0.005 + 0.006 * sin(pi * t) + 0.002 * sin(6 * t + j),
                0.0016 * sin(j + 4 * t) - 0.00034 * j - 0.012 * t**3,
            )

        tube(moustache, lambda t: 0.0023 * (1 - 0.84 * t), rng.choice(wisps), 12)
    for j in range(77):
        t = j / 76
        p = V(at(t, [face[i] for i in cheek]))
        start = p + pt(
            -s * 0.013 * sin(pi * t), -0.006 + 0.009 * t, 0.019 + 0.009 * sin(t * 9 + j)
        )

        def whisker(u):
            return start.lerp(p, u) + pt(
                s * 0.006 * sin(t * 3) * sin(pi * u),
                0.009 * sin(u * 3.411) + 0.003 * cos(6 * u + j),
                (-0.017 + 0.004 * sin(8 * j)) * u,
            )

        tube(
            whisker,
            lambda u: 0.0034 * (1 - u) + 0.00084,
            rng.choice(grey[:3] if j > 41 and j % 3 else wisps),
            8,
        )
for j in range(33):
    p = V(at(j / 32, [face[i] for i in [146, 91, 181, 17, 405, 321, 375]]))
    tube(
        lambda t: p
        + pt(
            0.003 * cos(9 * t + j),
            0.008 + 0.003 * sin(7 * t + j) - 0.016 * t * t,
            -0.038 * t,
        ),
        lambda t: 0.0032 * (1 - t) + 0.00056,
        rng.choice(grey if j % 4 else wisps),
        9,
    )


# Individual rolling waves, broken silhouette and salt at the temples.
def crown(u, v):
    a = tau * u
    b = (1.856 - 0.926 * cos(a) + 0.131 * cos(a * 3)) * v
    return skull + pt(
        0.108 * sin(a + 0.463) * sin(b),
        0.119 * cos(a + 0.463) * sin(b) - 0.013,
        0.119 * cos(b),
    )


brush.grid("Coils", crown, 52, 26, wisps[0])
for s in (-1, 1):
    for j in range(27):
        u = j / 26
        p = crown(s * 0.226, 0.65)
        q = skull + pt(
            s * (0.089 + 0.007 * sin(16 * u)),
            0.041 - 0.047 * s + 0.054 * (u - 0.5),
            -0.036 - 0.024 * cos(8 * u),
        )

        def curl(t):
            return p.lerp(q, t) + pt(
                0.009 * sin(17 * t + u * 7),
                0.013 * cos(19 * t + u * 7),
                0.007 * sin(12 * t + j),
            )

        tube(curl, lambda t: 0.0046 - 0.003 * t, wisps[j % 4], 18)

for j in range(153):
    u = rng.random()
    phase = tau * rng.random()
    height = rng.uniform(0.013, 0.046)

    def lock(t):
        a = t * 9 + phase
        p = crown(u + 0.099 * sin(4 * t + phase) + 0.031 * cos(a), 0.035 + 0.98 * t)
        n = (p - skull).normalized()
        return (
            p
            + n * (0.006 + 0.011 * sin(a) + 0.006 * cos(a * 2))
            + pt(
                0.006 * cos(3 * a), 0.006 * sin(2 * a), height * sin(6 * t + phase) * t
            )
        )

    tube(
        lock,
        lambda t: (0.002 if j > 114 else 0.0061) * (0.61 + 0.58 * sin(pi * t)),
        rng.choice(wisps if j % 11 else grey[:2]),
        28,
    )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.068 + 0.006 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (317 + 8 * sin(tau * v), 93 - 12 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.199, 0.167, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.009 * cos(14 * a + 12 * v) + 0.005 * sin(9 * a - 17 * v)
    return pt((w + r) * cos(a), (d + r) * sin(a) + 0.016 * v, z)


patch(
    "Linen shirt",
    bodice,
    67,
    34,
    front,
    lambda u, v: (310 + 11 * cos(tau * u), 215 - 46 * v),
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


def repair(fn, n, side, mat):
    tube(fn, 0.0037, reed[1], 26)
    for j in range(n):
        p = fn((j + 0.43) / n)
        skew = side * 0.017 + 0.005 * pt(sin(j), 0, cos(j))
        tube(
            lambda t: p + skew * (2 * t - 1) + 0.004 * sin(pi * t) * pt(0.5, 1, 0.246),
            0.00194,
            mat,
            6,
        )


# The lowest edge runs behind his loose hand. Shorter hides open at
# the pot side. The two shoulders and collar overlap all seven tails.
for j in range(7):
    brush.bone = "Rear drape." + str(j)

    def cloak(u, v, extra=0):
        a = (j - 3 + 1.336 * (u - 0.494)) * 0.419 + 0.041 * cos(8 * v + j)
        reach = (1.191, 1.107, 1.064, 1.031, 1.085, 0.937, 0.887)[j]
        r = 0.022 * sin(11 * u + 6 * v) + 0.013 * sin(22 * u + 4 * v) + extra
        return pt(
            (0.244 + 0.211 * v + r * smooth(v * 6)) * sin(a),
            -(0.169 + 0.201 * v + r * smooth(v * 6)) * cos(a) - 0.059 * v,
            1.491
            - v
            * (
                reach
                + 0.037 * sin(5 * u + j)
                + 0.017 * cos(20 * u + j)
                + 0.009 * sin(36 * u)
            ),
        )

    patch(
        "Long hide",
        cloak,
        29,
        27,
        rear,
        lambda u, v: (242 + 21 * j + 34 * u, 237 + 182 * v),
    )
    tufts(lambda t: cloak(t, 1), 19, 0.0045, reed)
    repair(lambda t: cloak(0.131, 0.216 + 0.641 * t, 0.004), 14, X, straw)

    def offcut(u, v):
        return cloak(
            u,
            (0.514 + 0.26 * j / 6 + 0.142 * u + 0.028 * sin(8 * u + j)) * v,
            0.036 + 0.003 * sin(13 * u),
        )

    patch(
        "Overlapping skin",
        offcut,
        25,
        21,
        rear,
        lambda u, v: ((302 if j % 3 == 0 else 372) + 25 * u, 217 + 88 * v),
    )
    repair(lambda t: offcut(t, 0.931), 9, Z, straw)
    tufts(lambda t: offcut(t, 1), 14, 0.0038, reed)
brush.bone = "Spine"


def shoulder(u, v):
    a = (0.317 + u * 0.842) * tau
    r = 0.009 * cos(18 * a + 7 * v) + 0.014 * sin(8 * a + v)
    return pt(
        (0.112 + 0.261 * v + r) * cos(a),
        (0.114 + 0.172 * v + r) * sin(a),
        1.605 - 0.251 * v**2 - 0.034 * abs(cos(a)) * v + 0.009 * sin(a * 9),
    )


patch(
    "Cape collar",
    shoulder,
    82,
    21,
    rear,
    lambda u, v: (367 + 47 * cos(tau * u), 116 + 57 * v),
)
repair(lambda t: shoulder(t, 0.951), 39, Z, straw)
for j in range(4):

    def neck(u, v):
        a = tau * u
        r = 0.102 + 0.009 * j + 0.019 * sin(pi * v) + 0.007 * sin(a * 4 + j)
        return pt(
            r * cos(a),
            0.012 + r * sin(a),
            1.586
            + 0.034 * v
            - 0.021 * j
            - 0.058 * max(0, sin(a)) ** 4
            + 0.014 * cos(a * 2 + j),
        )

    patch(
        "Oxblood wrap",
        neck,
        52,
        9,
        front,
        lambda u, v: (318 + 15 * sin(u * tau), 108 + 11 * v),
    )
    if j == 0:
        brush.grid(
            "Lining",
            lambda u, v: neck(u, 1).lerp(
                pt(0.038 * cos(u * tau), 0.018 + 0.038 * sin(u * tau), 1.591), v
            ),
            54,
            8,
            reed[2],
        )
    tube(lambda t: neck(t, 1), 0.0028, reed[2], 47)


# Sew a diagonal seam over the seven shoulder joins.
def yoke(u, v):
    a = (u - 0.5) * 2.993
    r = 0.017 * cos(31 * u + 3 * v)
    return pt(
        (0.181 + 0.238 * v + r) * sin(a),
        -(0.139 + 0.16 * v + r) * cos(a) - 0.11 * v,
        1.536 - 0.296 * v + 0.117 * (u - 0.5) + 0.017 * sin(9 * u + v),
    )


patch("Back bib", yoke, 46, 16, rear, lambda u, v: (345 + 72 * u, 128 + 91 * v))
repair(lambda t: yoke(t, 0.927), 19, Z, straw)
tufts(lambda t: yoke(t, 1), 22, 0.003, reed)


def chest(u, v):
    return pt(
        -0.209 + 0.391 * u + 0.029 * v,
        0.172 + 0.066 * sin(pi * u) + 0.022 * sin(4 * u + 1),
        1.326 + 0.193 * u - 0.052 * v,
    )


patch(
    "Chest strap",
    chest,
    37,
    7,
    front,
    lambda u, v: (282 + 36 * u, 156 - 12 * u + 8 * v),
)
for i in (0, 1):
    tube(lambda t: chest(t, i), 0.004, oak, 34)
for j in range(13):
    bead(chest((j + 0.5) / 13, 0.73), 0.004, iron)
ring(
    chest(0.674, 0.5) + toward * 0.006,
    pt(0.032, 0, 0.016),
    pt(-0.016, 0, 0.032),
    0.005,
    brass,
)
brush.bone = "Neckerchief"


def tie(u, v):
    return pt(
        0.038 + 0.039 * v + 0.047 * (u - 0.5),
        0.168 + 0.062 * sin(1.72 * v) + 0.012 * cos(8 * u),
        1.511 - 0.187 * v + 0.014 * cos(6 * u),
    )


patch("Loose scarf", tie, 13, 19, front, lambda u, v: (327 + 11 * u, 118 + 31 * v))
tufts(lambda t: tie(t, 1), 11, 0.0031, [red, reed[2]])
brush.bone = "Mantle"


def mantle(u, v):
    a = -0.914 + 2.316 * u
    r = 0.094 + 0.062 * v + 0.016 * sin(u * 17 + v * 4)
    return pt(
        -0.218 - 0.091 * v - r * cos(a),
        0.014 + 0.023 * v + r * sin(a),
        1.489 - 0.574 * v + 0.037 * cos(a * 2) + 0.017 * sin(11 * u + v),
    )


patch(
    "Outside shoulder",
    mantle,
    29,
    32,
    front,
    lambda u, v: (253 + 31 * u - 44 * v, 153 + 133 * v),
)
repair(lambda t: mantle(0.719, t), 14, Y, straw)
tufts(lambda t: mantle(t, 1), 26, 0.004, reed)
brush.bone = "Root"


def waist(u, v):
    a = tau * u
    r = 0.216 + 0.024 * v + 0.012 * sin(11 * a + v)
    return pt(
        r * cos(a), 0.852 * r * sin(a), 1.144 - 0.246 * v + 0.019 * sin(a * 7 + v)
    )


patch(
    "Jerkin", waist, 72, 19, front, lambda u, v: (294 + 19 * cos(tau * u), 268 + 68 * v)
)
for j in range(2):

    def belt(u, v):
        a = tau * u
        return pt(
            0.236 * cos(a),
            0.208 * sin(a),
            1.092 + 0.062 * j + 0.053 * v + 0.009 * sin(a * 3),
        )

    patch(
        "Belts",
        belt,
        58,
        7,
        front,
        lambda u, v: (312 + 26 * sin(tau * u), 237 + 13 * v),
    )
    tube(lambda t: belt(t, 0.941), 0.0042, reed[3], 52)
ring(pt(-0.022, 0.216, 1.173), X * 0.031, Z * 0.024, 0.0046, tin)
brush.bone = "Bib"


def apron(u, v):
    a = tau * (0.056 + 0.396 * u)
    r = 0.254 + 0.027 * v + 0.013 * sin(25 * u + v * 3)
    return pt(
        r * cos(a),
        r * 0.894 * sin(a),
        1.112 - 0.577 * v + 0.031 * sin(4 * u + v) + 0.009 * cos(u * 15),
    )


patch("Apron", apron, 48, 26, front, lambda u, v: (271 + 53 * u, 339 + 97 * v))
repair(lambda t: apron(0.486 + 0.063 * t, t), 19, X, straw)
tufts(lambda t: apron(t, 1), 32, 0.0037, reed)
brush.bone = "Pincers"
for s in (-1, 1):
    p = pt(0.137 + 0.027 * s, 0.266, 0.793)
    ring(p, 0.022 * X, 0.062 * Z, 0.0064, iron, 26)
    tube(lambda t: p + pt(-0.052 * s * t, -0.037 * t, 0.061 + 0.173 * t), 0.0077, tin)
    tube(lambda t: p + pt(0.003, -0.014 * t, 0.047 + 0.162 * t), 0.004, reed[3])
bead(pt(0.134, 0.249, 0.933), 0.012, brass)
ring(pt(0.123, 0.222, 1.058), 0.038 * X, 0.032 * Z, 0.006, iron)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.092 * X, 0.096 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.11 + 0.019 * v + 0.012 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (285 + 20 * sin(tau * u), 508 - 84 * v),
    )
    brush.bone = "Shin." + s

    def leggings(u, v):
        q = u * tau
        r = (
            0.064
            + 0.038 * v
            + 0.019 * sin(15 * v + sin(q * 3)) * smooth(v * 4)
            + 0.008 * sin(9 * q + 8 * v)
        )
        return h.lerp(k, v) + pt(r * cos(q), r * sin(q), 0)

    patch(
        "Gathered shins",
        leggings,
        34,
        32,
        front,
        lambda u, v: (403 + 18 * sin(u * tau), 584 - 121 * v),
    )
    for j in range(3):
        tube(lambda t: leggings(t, 0.116 + j * 0.069), 0.009, reed[2], 34)
    for j in range(2):
        patch(
            "Bound cuffs",
            lambda u, v: leggings(u, 0.186 + j * 0.072 + 0.093 * v)
            + 0.007 * pt(cos(tau * u), sin(tau * u), 0),
            29,
            5,
            front,
            lambda u, v: (403 + 8 * cos(tau * u), 556 + 11 * v),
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
        lambda u, v: (264 + 12 * sin(tau * u) + 15 * v, 634 - 43 * v),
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
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(u, v):
        return (
            0.079
            + 0.017 * sin(pi * u)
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
        lambda u, v: (421 + 9 * sin(v * tau), 131 + 13 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, moss)
    if sign == 1:
        # Second short shoulder panel covers the patcher’s lifted arm.
        def lifted(u, v):
            arc = (u - 0.52) * 3.622
            p = a.lerp(e, 0.702 * v)
            r = 0.106 + 0.028 * sin(pi * v)
            return p + pt(
                0.01 * v, r * sin(arc), r * cos(arc) + 0.011 * cos(19 * u + v * 2)
            )

        patch(
            "Shoulder hide",
            lifted,
            24,
            16,
            rear,
            lambda u, v: (394 + 32 * u, 127 + 54 * v),
        )
        repair(lambda t: lifted(t, 0.921), 9, X, straw)

    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (405 + 12 * sin(tau * v), 139 + 21 * t),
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
            lambda u, v: (469 + 8 * cos(v * tau), 192 + 11 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.055 * X, 0.054 * Y, 0.055 * Z, skin)
    patch(
        "Workman",
        arc(
            e,
            w,
            lambda t, u: 0.051
            - 0.019 * t
            + 0.012 * sin(t * pi)
            + 0.002 * cos(5 * u * tau + t * 11),
            X,
        ),
        28,
        32,
        front,
        lambda t, u: (455 - 16 * t + 5 * sin(u * tau), 217 + 14 * t),
    )
    if sign < 0:

        def lower(t, u):
            return (
                0.076
                + 0.009 * cos(7 * u * tau + 12 * t)
                + 0.009 * sin(29 * t + 4 * u * tau)
            )

        linen = arc(e, w.lerp(e, 0.117), lower, X)
        patch(
            "Work sleeve",
            linen,
            26,
            34,
            front,
            lambda t, u: (239 + 11 * cos(u * tau), 306 + 23 * t),
        )
        for j in range(2):
            tube(lambda t: linen(0.83 + 0.11 * j, t), 0.007, reed[2], 33)
    brush.bone = "Hand." + s
    oval(w, X * 0.033, Y * 0.033, Z * 0.033, skin)
    tube(lambda t: w.lerp(h, t), lambda t: 0.031 + 0.006 * sin(pi * t), skin, 12)
    if sign == 1:
        oval(h + pt(0.023, -0.011, 0.001), 0.048 * X, 0.027 * Y, 0.037 * Z, skin, 21)

        def thumb(t):
            return h + pt(
                0.042 - 0.113 * t, 0.011 * sin(pi * t), 0.022 + 0.021 * sin(pi * t)
            )

    else:
        oval(h + pt(0, -0.011, 0.018), 0.037 * X, 0.045 * Y, 0.061 * Z, skin, 21)

        def thumb(t):
            return h + pt(
                0.021 + 0.031 * t, 0.014 + 0.022 * sin(pi * t), 0.042 - 0.086 * t
            )

    brush.bone = "Thumb." + s
    tube(thumb, lambda t: 0.019 - 0.007 * t, skin, 17)
    bead(thumb(1), 0.012, skin)
    oval(thumb(0.953) + pt(0, 0.011, 0), 0.009 * X, 0.002 * Y, 0.009 * Z, rose)
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        if sign == 1:

            def bend(t):
                return h + pt(
                    0.016 * j - 0.093 * t,
                    0.014 * sin(3 * t) - 0.008 * j - 0.031 * t**3,
                    -0.012 - 0.007 * j - 0.041 * sin(2.09 * t + 0.328 * j),
                )

        else:

            def bend(t):
                return h + pt(
                    0.013 - 0.011 * j + 0.052 * t**2,
                    0.021 - 0.019 * j + 0.013 * sin(pi * t),
                    -0.011 - (0.089 - 0.008 * j) * sin(1.69 * t),
                )

        tube(bend, lambda t: 0.0121 - 0.0021 * t - 0.00061 * j, skin, 14)
        for t in (0.317, 0.666, 1):
            bead(bend(t), 0.0118 - 0.002 * t, skin)
        oval(bend(0.941) + toward * 0.009, 0.007 * X, 0.002 * Y, 0.008 * Z, rose)
# The pot is a hollow loft, with real inner wall, flange and foot.
# Each of nine wire runs sits on the cracked ceramic in its own grooves.
brush.bone = "Implement"


def vessel(u, v, r=0):
    a = u * tau
    d, h = at(
        v,
        [
            (0.11, -0.151),
            (0.118, -0.139),
            (0.127, -0.104),
            (0.149, -0.057),
            (0.154, 0.009),
            (0.149, 0.068),
            (0.144, 0.122),
            (0.155, 0.136),
            (0.153, 0.15),
        ],
    )
    d += r + 0.003 * cos(4 * a + 2 * v) + 0.0018 * sin(11 * a + 4 * v)
    return center + pt(d * cos(a), d * sin(a), h + 0.002 * sin(3 * a))


patch(
    "Smoke blackened clay",
    vessel,
    98,
    40,
    front,
    lambda u, v: (402 + 30 * cos(tau * u), 239 - 61 * v),
)
brush.grid("Inner rim", lambda u, v: vessel(u, v, -0.018), 71, 26, reed[1])
for t in [0, 1]:
    brush.grid("End grain", lambda u, v: vessel(u, t, -0.018 * v), 71, 6, clay)
oval(center - Z * 0.141, 0.114 * X, 0.114 * Y, 0.011 * Z, reed[1])
for t in (0.027, 0.91, 0.97):
    tube(lambda u: vessel(u, t), 0.0076, iron, 71)
for i in range(13):
    a = rng.random()
    v = rng.uniform(0.153, 0.927)
    tube(
        lambda t: vessel(
            a + 0.037 * sin(6 * t + i) + 0.006 * sin(28 * t), v - 0.298 * t, 0.001
        ),
        0.00165,
        ash,
        26,
    )
for j in range(9):

    def seam(t):
        return vessel(j / 9 + 0.013 * sin(7 * t + j), 0.063 + 0.835 * t, 0.005)

    tube(seam, 0.0033, wire, 30)
    tube(lambda t: seam(t) + 0.003 * pt(cos(43 * t), sin(43 * t), 0), 0.0018, brass, 45)
    for t in [0, 0.437, 1]:
        p = seam(t)
        ring(
            p,
            0.009 * pt(-sin(tau * j / 9), cos(tau * j / 9), 0),
            0.011 * Z,
            0.0022,
            wire,
            11,
        )
        bead(p, 0.0052, brass)
for v in [0.063, 0.428, 0.896]:
    tube(lambda t: vessel(t, v, 0.008), 0.0039, wire, 66)
    tube(lambda t: vessel(t, v + 0.009 * sin(44 * tau * t), 0.011), 0.0017, brass, 172)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = idle * sin(p * 2)
    listen = beat("Idle", 0.151, 0.369, 0.546, 0.843)
    check = beat("Idle", 0.281, 0.432, 0.456, 0.602)
    gather = beat("Attack", 0, 0.281, 0.326, 0.492)
    coil = beat("Attack", 0.179, 0.343, 0.365, 0.504)
    drive = beat("Attack", 0.342, 0.5185, 0.528, 0.801)
    cross = beat("Attack", 0.45, 0.606, 0.642, 0.782)
    recoil = beat("Attack", 0.584, 0.749, 0.794, 0.986)
    hurt = beat("Hit", 0, 0.206, 0.254, 0.69)
    guard = beat("Hit", 0.172, 0.514, 0.558, 1)
    lift = beat("Victory", 0.059, 0.39, 0.53, 0.844)
    knock = beat("Victory", 0.21, 0.339, 0.35, 0.448) + beat(
        "Victory", 0.414, 0.508, 0.535, 0.651
    )
    bow = beat("Victory", 0.589, 0.882)
    slip = beat("Yield", 0, 0.223, 0.239, 0.548)
    sink = beat("Yield", 0.171, 0.763)
    stoop = beat("Yield", 0.514, 0.947)
    shift = pt(
        0.023 * stride
        + 0.047 * gather
        - 0.048 * cross
        - 0.054 * hurt
        + 0.041 * lift
        - 0.058 * sink,
        -0.064 * gather
        + 0.218 * drive
        - 0.046 * recoil
        - 0.069 * hurt
        + 0.035 * guard
        + 0.047 * bow
        + 0.061 * sink,
        -0.009 * breath
        - 0.035 * stride**2
        - 0.065 * gather
        - 0.079 * drive
        - 0.041 * cross
        - 0.053 * hurt
        - 0.032 * guard
        - 0.028 * knock
        - 0.037 * slip
        - 0.151 * sink,
    )
    key("Root", Q(), shift)
    lean = (
        0.018 * breath
        + 0.055 * walk
        + 0.084 * listen
        + 0.058 * gather
        - 0.136 * coil
        + 0.182 * drive
        + 0.071 * cross
        - 0.039 * recoil
        - 0.208 * hurt
        + 0.157 * guard
        - 0.054 * lift
        + 0.041 * knock
        + 0.111 * slip
        + 0.216 * sink
        + 0.178 * stoop
    )
    twist = (
        0.098 * stride
        + 0.073 * listen
        + 0.369 * gather
        - 0.063 * drive
        - 0.271 * cross
        + 0.141 * recoil
        - 0.286 * hurt
        + 0.193 * guard
        + 0.303 * lift
        + 0.138 * knock
        - 0.205 * bow
        + 0.131 * slip
        - 0.201 * sink
    )
    spine = (
        Q(Z, twist)
        @ Q(X, lean)
        @ Q(
            Y,
            0.041 * stride
            + 0.091 * listen
            + 0.716 * gather
            - 0.109 * drive
            - 0.156 * cross
            - 0.17 * hurt
            + 0.099 * guard
            + 0.091 * lift
            + 0.138 * slip
            - 0.062 * stoop,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.399 * idle * listen
            - 0.276 * stride
            - 0.571 * gather
            - 0.244 * drive
            + 0.176 * cross
            - 0.239 * recoil
            + 0.171 * hurt
            - 0.53 * lift
            - 0.131 * knock
            + 0.258 * bow
            - 0.369 * sink,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.322 * listen
            + 0.121 * gather
            - 0.101 * drive
            + 0.159 * cross
            - 0.171 * hurt
            + 0.247 * guard
            + 0.251 * lift
            + 0.093 * knock
            - 0.129 * bow
            + 0.146 * slip
            + 0.287 * stoop,
        )
        @ Q(Y, 0.161 * listen + 0.073 * cross - 0.101 * hurt - 0.142 * knock),
    )
    key(
        "Bib",
        Q(
            X,
            0.084 * walk
            + 0.034 * stride
            + 0.061 * drive
            + 0.072 * cross
            + 0.048 * guard
            + 0.076 * sink,
        )
        @ Q(
            Y,
            0.017 * breath
            + 0.037 * stride
            - 0.081 * coil
            + 0.082 * recoil
            + 0.05 * lift
            - 0.048 * stoop,
        ),
    )
    key(
        "Pincers",
        Q(
            X,
            0.047 * breath
            - 0.156 * stride
            - 0.078 * gather
            + 0.217 * drive
            - 0.133 * recoil
            + 0.172 * hurt
            + 0.129 * lift
            + 0.186 * slip
            + 0.091 * stoop,
        )
        @ Q(
            Y,
            0.043 * stride
            + 0.192 * coil
            - 0.188 * cross
            - 0.124 * hurt
            + 0.127 * knock
            - 0.179 * sink,
        ),
    )
    key(
        "Neckerchief",
        Q(
            X,
            0.044 * breath
            + 0.134 * stride
            + 0.121 * gather
            - 0.041 * drive
            + 0.099 * recoil
            + 0.114 * hurt
            + 0.174 * knock
            - 0.139 * stoop,
        ),
    )
    for j in range(7):
        a = (j - 3) * 0.419
        ripple = (
            0.046 * stride
            + 0.064 * walk * sin(p + j * 0.497)
            + 0.025 * breath
            + 0.061 * listen
            + 0.093 * gather
            + 0.192 * drive
            + 0.09 * cross
            + 0.018 * recoil
            + 0.062 * hurt
            + 0.086 * guard
            + 0.059 * lift
            + 0.076 * knock
            + 0.106 * slip
            + 0.033 * sink
        )
        key(
            "Rear drape." + str(j),
            Q(X, -0.653 * lean)
            @ Q(pt(cos(a), sin(a), 0), ripple + 0.124 * sink)
            @ Q(Z, -0.301 * twist + 0.052 * recoil),
        )
    key(
        "Mantle",
        Q(
            X,
            0.024 * breath
            + 0.084 * stride
            + 0.09 * coil
            - 0.161 * cross
            + 0.146 * hurt
            + 0.096 * knock
            - 0.073 * sink,
        ),
    )
    plant = beat("Attack", 0.269, 0.467, 0.604, 0.921)
    step = beat("Attack", 0.269, 0.37, 0.37, 0.469) + beat(
        "Attack", 0.604, 0.772, 0.772, 0.921
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.024 * plant, 0.346 * plant, 0.069 * step) if s == "1" else V())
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
    for s, (a, e, w, h) in arms.items():
        if s == "1":
            target = w + pt(
                0.014 * breath
                + 0.031 * stride
                + 0.029 * listen
                + 0.105 * gather
                + 0.077 * coil
                - 0.041 * drive
                - 0.157 * cross
                + 0.062 * recoil
                - 0.048 * hurt
                + 0.041 * guard
                - 0.081 * lift
                - 0.026 * knock
                + 0.071 * bow
                + 0.086 * slip
                - 0.061 * stoop,
                0.024 * breath
                + 0.057 * walk
                + 0.083 * listen
                - 0.064 * gather
                + 0.116 * coil
                + 0.242 * drive
                + 0.041 * cross
                + 0.061 * recoil
                - 0.044 * hurt
                + 0.099 * guard
                + 0.133 * lift
                + 0.067 * bow
                + 0.056 * slip
                + 0.143 * sink,
                0.01 * stride
                + 0.078 * listen
                - 0.031 * check
                - 0.133 * gather
                + 0.115 * coil
                + 0.057 * drive
                + 0.12 * cross
                - 0.059 * recoil
                + 0.131 * hurt
                - 0.083 * guard
                + 0.139 * lift
                + 0.025 * knock
                + 0.046 * bow
                - 0.177 * slip
                - 0.146 * sink
                - 0.089 * stoop,
            )
            swing = (
                Q(
                    Z,
                    0.076 * stride
                    + 0.716 * gather
                    + 0.594 * drive
                    + 0.153 * cross
                    + 0.091 * hurt
                    - 0.227 * lift
                    + 0.798 * sink
                    + 0.566 * slip
                    + 0.257 * listen,
                )
                @ Q(
                    X,
                    -0.071 * breath
                    - 0.213 * listen
                    + 0.316 * check
                    + 0.093 * walk
                    + 0.171 * gather
                    + 0.189 * coil
                    + 0.903 * drive
                    + 0.214 * cross
                    + 0.193 * recoil
                    + 0.124 * hurt
                    + 0.135 * guard
                    + 0.109 * lift
                    + 0.216 * knock
                    - 0.109 * bow
                    + 0.36 * slip
                    + 0.159 * stoop,
                )
                @ Q(
                    Y,
                    -0.136 * gather
                    + 0.189 * cross
                    - 0.083 * hurt
                    + 0.087 * lift
                    + 0.265 * slip,
                )
            )
        else:
            target = w + pt(
                -0.018 * breath
                - 0.041 * walk
                + 0.014 * listen
                - 0.066 * gather
                - 0.191 * drive
                - 0.134 * cross
                - 0.102 * hurt
                + 0.083 * guard
                + 0.139 * lift
                + 0.051 * knock
                - 0.081 * bow
                - 0.151 * slip
                - 0.062 * sink,
                0.021 * breath
                - 0.178 * stride
                + 0.053 * listen
                + 0.219 * gather
                - 0.149 * drive
                + 0.104 * cross
                + 0.169 * recoil
                + 0.14 * hurt
                + 0.289 * guard
                + 0.276 * lift
                + 0.044 * knock
                + 0.071 * bow
                + 0.187 * slip
                + 0.106 * sink
                + 0.103 * stoop,
                0.013 * breath
                + 0.064 * stride**2
                + 0.017 * listen
                + 0.213 * gather
                + 0.081 * coil
                + 0.217 * drive
                + 0.114 * cross
                + 0.126 * recoil
                + 0.281 * hurt
                + 0.173 * guard
                + 0.566 * lift
                + 0.029 * knock
                + 0.07 * bow
                + 0.239 * slip
                + 0.084 * stoop,
            )
            swing = Q(
                X,
                -0.117 * stride
                - 0.029 * listen
                - 0.511 * gather
                + 0.226 * drive
                - 0.253 * recoil
                - 0.374 * hurt
                - 0.735 * guard
                - 1.227 * lift
                - 0.154 * knock
                - 0.082 * bow
                - 0.424 * slip
                - 0.109 * stoop,
            ) @ Q(
                Y,
                0.151 * gather
                + 0.316 * drive
                - 0.366 * guard
                - 0.84 * lift
                + 0.129 * bow
                + 0.086 * sink,
            )
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(1.12, -0.56, 0.133) if s == "1" else pt(-0.19, -0.5, -0.72)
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
        for j, d in enumerate(digits):
            curl = (
                0.027 * breath
                + 0.047 * stride
                - 0.109 * listen
                + 0.323 * gather
                + 0.15 * drive
                - 0.394 * cross
                + 0.241 * hurt
                + 0.296 * guard
                - 0.267 * lift
                + 0.386 * knock
                + 0.092 * bow
                - 0.193 * slip
                - 0.182 * sink
            )
            key(d + "." + s, Q(Y, curl * (0.171 if s == "1" else 1 + j * 0.097)))
        key(
            "Thumb." + s,
            Q(
                X,
                0.049 * breath
                + 0.081 * listen
                + 0.112 * gather
                - 0.092 * drive
                + 0.125 * guard
                + 0.139 * lift
                - 0.12 * slip
                + 0.091 * sink,
            ),
        )
    key("Implement")


bake(rig, (110, 36, 54, 19, 74, 54), pose)
