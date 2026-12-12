"""Orsa Glint. Rebuild the Dunmire weaver around her two rush mats and measured portrait on the restored factionless rig."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 30052
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Rush weaver")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(6931)
front = paint("The marsh current", folder / "march-concepts/orsa_glint.webp")
rear = paint("Torn layers", folder / "march-back-paintings/orsa_glint-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.19, 0.09, 0.055))
rose = material("Nail beds", (0.31, 0.174, 0.112))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.045 * k, 0.035 * k, 0.032 * k))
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
brass = material("Clasp", (0.357, 0.217, 0.104))
brass.metallic = 0.69
moss = material("Bog oak", (0.041, 0.029, 0.019))
rush = [
    material("Harvest " + str(i), (0.225 * k, 0.117 * k, 0.043 * k))
    for i, k in enumerate((0.19, 0.34, 0.56, 0.87, 1.17, 1.62))
]
pale = [
    material("Bleached warp " + str(i), (0.417 * k, 0.263 * k, 0.143 * k))
    for i, k in enumerate((0.414, 0.56, 0.723, 1.014, 1.191))
]
hip = pt(0, 0, 0.918)
pivot = pt(0.047, 0.045, 1.678)
arms = {
    "-1": (
        pt(-0.202, 0.016, 1.408),
        pt(-0.283, 0.171, 1.183),
        pt(-0.131, 0.306, 1.275),
        pt(-0.059, 0.334, 1.301),
    ),
    "1": (
        pt(0.205, 0.013, 1.413),
        pt(0.292, 0.139, 1.172),
        pt(0.156, 0.302, 1.239),
        pt(0.078, 0.343, 1.253),
    ),
}
handles = {
    "1": pt(0.38, -0.084, 0.924).normalized(),
    "-1": pt(0.701, 0.041, 0.712).normalized(),
}
tools = {"1": "Implement", "-1": "Shuttle"}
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
    foot = pt(sign * 0.179, -sign * 0.066, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)
for j in range(5):
    a = (j - 2) * 0.857
    p = pt(0.272 * sin(a), -0.163 * cos(a), 1.323)
    place("Rear drape." + str(j), p, p - 0.772 * Z, "Spine")
place("Creel", pt(-0.292, 0.052, 1.112), pt(-0.361, 0.06, 0.703), "Root")
place("Purse", pt(0.189, 0.158, 1.115), pt(0.219, 0.186, 0.794), "Root")
place("Apron", pt(0, 0.162, 1.096), pt(-0.037, 0.377, 0.457), "Root")
place("Sample", pt(0, -0.209, 1.43), pt(0.107, -0.361, 0.968), "Spine")
place("Back fringe", pt(0.107, -0.361, 0.968), pt(0.183, -0.442, 0.601), "Sample")
grip = arms["1"][-1]


# The woven section is bound to her left fist. Each of five fans of
# loose warp has a separate hinge across the end of the weave.
def mat(u, v):
    return grip + pt(
        -0.049 - 0.155 * v + (u - 0.5) * (0.153 + 0.069 * v),
        0.012 + 0.058 * v + 0.014 * sin(pi * v) + 0.006 * sin(tau * u),
        -0.037 - 0.295 * v - 0.059 * (u - 0.5) * v,
    )


for j in range(5):
    tip = mat((j + 0.5) / 5, 1)
    place("Fringe." + str(j), tip, tip + pt(-0.056, 0.032, -0.389), "Implement")
bpy.ops.object.mode_set(mode="OBJECT")
# The painting shows her turning right, with the outer eye nearly hidden
# by the bridge of the nose. Preserve the turn already in the landmarks.
local, R, F, up, face, shade = fit_face(
    folder,
    "orsa_glint",
    rig,
    brush,
    front,
    pivot,
    -0.041,
    0.051,
    2.098,
    False,
    0.558,
    0.00378,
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


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (339 + 31 * u, 36 - 8 * v))
skull = pt(0.009, 0.014, 1.683)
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
                0.00058 * j - 0.004 + 0.003 * sin(4 * t + j * 0.17),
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

for pair in [
    (33, 130, 226),
    (205, 216, 212),
    (116, 117, 118),
    (50, 187, 214),
    (36, 142, 203),
]:
    tube(
        lambda t: V(at(t, [face[i] for i in pair])) + toward * 0.0004,
        lambda t: 0.00024 * sin(t * pi) + 0.00005,
        shadow,
        9,
    )
for j in range(8):
    tube(
        lambda t: face[107].lerp(face[70], t)
        + pt(0.002 * sin(8 * t + j), 0.003, 0.001 + 0.00071 * j),
        0.00061,
        wisps[-1],
        14,
    )


def scalp(u, v):
    a = tau * u + 0.49
    b = (1.867 - 0.984 * cos(a - 0.442)) * v
    return skull + pt(
        0.097 * sin(a) * sin(b), 0.122 * cos(a) * sin(b) - 0.019, 0.125 * cos(b)
    )


brush.grid("Ash hair", scalp, 45, 24, wisps[1])
for s in (-1, 1):
    for j in range(56):
        a = rng.uniform(0.071, 0.227)
        end = rng.uniform(0.032, 0.184)

        def curl(t):
            q = 15 * t + j
            return scalp(s * (a + 0.027 * sin(q) + 0.083 * t), 0.056 + 0.883 * t) + pt(
                s * (0.017 + 0.009 * cos(q)),
                0.017 + 0.009 * sin(q),
                0.013 * sin(q + 1) - end * t**3,
            )

        tube(curl, lambda t: 0.0041 * (1 - t**2) + 0.00023, rng.choice(wisps), 21)
    for j in range(14):
        a = 0.032 + 0.004 * j

        def grey(t):
            return scalp(
                s * (a + 0.091 * t + 0.01 * sin(11 * t + j)), 0.38 + 0.641 * t
            ) + pt(
                0.007 * sin(7 * t + j), 0.021, 0.009 * sin(7 * t + j) - 0.041 * t * t
            )

        tube(grey, lambda t: 0.0025 * (1 - t) + 0.00013, wisps[j % 4], 15)


# Split and cured stems have flat faces. A transported section avoids
# twisting the broad side edge-on when it turns down over the crown.
def cane(fn, r, m, n=14):
    frames = []
    for i in range(n + 1):
        u = i / n
        tangent = (fn(min(1, u + 0.001)) - fn(max(0, u - 0.001))).normalized()
        axis = (
            tangent.orthogonal().normalized()
            if not i
            else old.rotation_difference(tangent) @ axis
        )
        frames.append((axis, tangent.cross(axis)))
        old = tangent

    def stem(u, v):
        x, y = frames[round(v * n)]
        return fn(v) + (r(v) if callable(r) else r) * (
            x * cos(tau * u) + 0.707 * y * sin(tau * u)
        )

    brush.grid("Rush", stem, 5, n, m)


def hood(u, v, extra=0):
    a = 0.81 + u * (tau - 1.51)
    w, d, z = at(
        v,
        [
            (0.218, 0.219, 1.486),
            (0.173, 0.207, 1.578),
            (0.164, 0.21, 1.71),
            (0.144, 0.187, 1.775),
            (0.087, 0.134, 1.815),
            (0.019, 0.031, 1.833),
        ],
    )
    r = 0.005 * sin(a * 11 + v * 3) + extra
    return pt(
        (w + r) * sin(a) + 0.054 * v + 0.016 * cos(a),
        (d + r) * cos(a) - 0.018 + 0.021 * v,
        z + 0.017 * cos(a) * (v + 0.139) + 0.011 * sin(a * 3 + v * 3),
    )


patch("Basket hood", hood, 64, 29, rear, lambda u, v: (293 + 76 * u, 94 - 66 * v))
for j in range(71):
    u = j / 70
    loose = rng.uniform(-0.026, 0.047)
    cane(
        lambda t: hood(
            u + 0.005 * sin(j + 8 * t),
            t * (1 - loose) + loose,
            0.006 + 0.003 * sin(23 * t + j),
        ),
        lambda t: 0.0068 * (1 - t * 0.486),
        rng.choice(rush),
        17,
    )
for v in (0.071, 0.267, 0.517, 0.739, 0.884):
    for k in range(2):
        cane(
            lambda t: hood(
                t,
                v + 0.013 * k + 0.011 * sin(t * tau * 8),
                0.011 + 0.003 * sin(t * 91 + k * pi),
            ),
            0.0056,
            rush[3 + k],
            52,
        )
for side in (0, 1):
    for j in range(3):
        cane(lambda t: hood(side, t, 0.008 + j * 0.008), 0.0067, rush[j + 2], 27)
    for j in range(23):
        length = rng.uniform(0.051, 0.173)
        u = (0.092 + 0.032 * cos(j * 3)) if side == 0 else (0.934 + 0.046 * sin(j * 3))
        cane(
            lambda t: hood(u, 0.937 - 0.631 * t, 0.016)
            + pt((1 - 2 * side) * 0.037 * t, 0.009 * sin(7 * t + j), -length * t * t),
            lambda t: 0.0044 * (1 - t) + 0.00059,
            rng.choice(rush),
            12,
        )
# At the brow the stems turn across the opening to a bound ridge.
for j in range(7):
    v = 0.702 + j * 0.037
    a, b = hood(0, v), hood(1, v)
    cane(
        lambda t: a.lerp(b, t) + pt(0, 0.039 * sin(pi * t), 0.014 * sin(pi * t)),
        0.0067,
        rush[(j % 4) + 2],
        21,
    )
for j in range(13):
    tip = hood(0.5, 0.746, 0.029)
    cane(
        lambda t: tip.lerp(hood(0.214 + 0.047 * j, 0.161, 0.017), t)
        + pt(0.007 * sin(8 * t + j), -0.024 * sin(t * pi), 0.021 * sin(t * pi)),
        0.0051,
        rush[j % 5],
        18,
    )
ring(tip, 0.027 * X, 0.019 * Z, 0.0064, rush[4], 16)
# Fold the standing ends across the small eye in the basket crown.
crown = pt(0.054, 0.002, 1.834)
oval(crown, 0.041 * X, 0.057 * Y, 0.019 * Z, rush[2], 18)
for j in range(7):
    a = hood(0.132 + 0.039 * j, 0.907, 0.004)
    b = hood(0.872 - 0.039 * j, 0.909, 0.004)
    cane(
        lambda t: a.lerp(b, t) + pt(0, 0.018 * sin(t * pi), 0.024 * sin(t * pi)),
        0.0055,
        rush[1 + j % 5],
        13,
    )
for j in range(4):
    ring(
        crown + Z * 0.005 * j,
        (0.036 - 0.004 * j) * X,
        (0.049 - 0.004 * j) * Y,
        0.0043,
        rush[1 + j],
        19,
    )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.441),
        pt(0.005, 0.024, 1.637),
        lambda t, v: 0.061 + 0.006 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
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
            (0.208, 0.169, 1.056),
            (0.175, 0.153, 1.18),
            (0.202, 0.168, 1.288),
            (0.221, 0.168, 1.371),
            (0.206, 0.12, 1.464),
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
    lambda u, v: (384 + 8 * cos(tau * u), 185 - 18 * v),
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
        lambda u, v: (383 + 8 * cos(tau * u), 266 - 22 * v),
    )
    tube(lambda t: sash(t, 0), 0.0039, reed[1], 47)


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


# Layered reed cape. The back opens around a narrower completed sample,
# its sides hung with longer bundles of dark rushes.
def mantle(u, v, r=0):
    a = 0.247 + u * (tau - 0.494)
    rad = (
        0.136 + 0.245 * v + 0.006 * sin(12 * a + 3 * v) + 0.008 * cos(6 * a + 4 * v) + r
    )
    return pt(
        rad * sin(a),
        (0.104 + 0.754 * (rad - 0.1)) * cos(a),
        1.574
        - 0.258 * v
        + 0.077 * cos(a) ** 2 * v
        + 0.014 * sin(6 * a + 3 * v)
        - 0.008 * sin(a) * v,
    )


patch(
    "Rush shoulder mat",
    mantle,
    87,
    27,
    rear,
    lambda u, v: (241 + 118 * u, 111 + 68 * v),
)
for j in range(122):
    u = (j + 0.327) / 122
    end = rng.uniform(0.971, 1.161)
    cane(
        lambda t: mantle(
            u + 0.003 * sin(8 * t + j), t * end, 0.013 + 0.008 * sin(8 * t + j)
        ),
        lambda t: 0.0077 * (1 - 0.69 * t**5),
        rng.choice(rush),
        12,
    )
for j in range(4):
    for k in range(2):
        cane(
            lambda t: mantle(
                t,
                0.103 + 0.231 * j + 0.023 * k + 0.041 * cos(6 * t * tau),
                0.026 + 0.004 * cos(96 * t + k * pi),
            ),
            0.0057,
            rush[3 + k],
            79,
        )
for j in range(5):
    brush.bone = "Rear drape." + str(j)

    def cape(u, v, r=0):
        a = (j - 2) * 0.819 + (u - 0.5) * 0.927
        w = 0.273 + 0.17 * v**0.69 + r + 0.011 * sin(17 * a + 4 * v)
        return pt(
            w * sin(a),
            -0.811 * w * cos(a) - 0.021 * v,
            1.416
            - v * (0.789 - 0.453 * cos(a) + 0.079 * sin(a) ** 2)
            + 0.019 * sin(9 * a + 3 * v),
        )

    patch("Rain mantle", cape, 23, 22, rear, lambda u, v: (227 + 42 * u, 175 + 143 * v))
    for i in range(31):
        length = rng.uniform(0.881, 1.226)

        def cane_path(t):
            return cape(
                (i + 0.29) / 31 + 0.022 * sin(7 * t + i),
                t * length,
                0.013 + 0.013 * sin(t * 4 + i),
            )

        cane(cane_path, lambda t: 0.0091 * (1 - 0.823 * t**6), rng.choice(rush), 11)
    for v in (0.188, 0.417, 0.694):
        cane(lambda t: cape(t, v + 0.047 * sin(6 * t + j), 0.036), 0.0057, rush[3], 24)
brush.bone = "Spine"
for side in (-1, 1):
    tube(
        lambda t: pt(side * (0.01 + 0.169 * t), 0.183 - 0.054 * t, 1.411 + 0.089 * t),
        0.0082,
        rush[3],
    )
    for i in range(7):
        tube(
            lambda t: pt(
                side * (0.003 + 0.022 * cos(tau * t)),
                0.197 + 0.011 * sin(6 * t + i),
                1.427 + 0.018 * sin(tau * t) + 0.006 * i,
            ),
            0.0028,
            rush[i % 5],
            11,
        )
brush.bone = "Root"


def skirts(u, v, extra=0):
    a = tau * u
    r = (
        0.198
        + 0.126 * v**0.761
        + extra
        + 0.013 * sin(18 * a + v * 4)
        + 0.012 * cos(9 * a - 6 * v)
        + 0.005 * sin(35 * a)
    )
    return pt(
        r * cos(a),
        0.033 * v + 0.841 * r * sin(a),
        1.155 - 0.974 * v + 0.023 * cos(7 * a) * v + 0.009 * sin(22 * a + v),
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
    length = rng.uniform(0.792, 0.966)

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
        lambda u, v: (263 + 49 * (j % 3) + 29 * u, 423 + 129 * v),
    )
    tube(lambda t: skirt(t, 0.981), 0.0033, reed[j % 4], 24)
    tufts(lambda t: skirt(t, 1), 10, 0.0034, reed)
brush.bone = "Apron"


def apron(u, v):
    return skirts(
        0.149 + 0.227 * u,
        v * (0.492 + 0.316 * u + 0.024 * cos(15 * u) + 0.009 * sin(39 * u)),
        0.048 + 0.01 * cos(28 * u + 3 * v),
    )


patch(
    "Madder apron",
    apron,
    58,
    31,
    front,
    lambda u, v: (356 + 19 * cos(pi * u), 328 + 73 * v),
)
tufts(lambda t: apron(t, 1), 42, 0.028, reed)
tube(lambda t: apron(t, 0.941), 0.004, reed[2], 39)
brush.bone = "Purse"


def bag(u, v):
    a = tau * u
    r = 0.048 + 0.027 * sin(pi * v) + 0.007 * sin(7 * a + v * 8)
    return pt(
        0.202 + r * cos(a) + 0.023 * v,
        0.187 + 0.037 * v + 0.861 * r * sin(a),
        1.099 - 0.194 * v + 0.014 * cos(3 * a + v * 6),
    )


patch(
    "Reed purse",
    bag,
    41,
    19,
    front,
    lambda u, v: (396 + 13 * cos(tau * u), 294 + 44 * v),
)
oval(pt(0.225, 0.222, 0.91), 0.052 * X, 0.047 * Y, 0.018 * Z, reed[3], 16)
for v in (0.026, 0.247, 0.89):
    tube(lambda t: bag(t, v), 0.004, reed[2], 33)
for side in (0, 0.5):
    tube(
        lambda t: bag(side, 0).lerp(pt(0.139 - 0.044 * side, 0.153, 1.237), t)
        + pt(0, 0.021 * sin(pi * t), 0),
        0.008,
        oak,
    )
patch(
    "Purse flap",
    lambda u, v: bag(0.129 + 0.219 * u, 0.086 + 0.442 * v) + toward * 0.008,
    12,
    12,
    front,
    lambda u, v: (383 + 19 * u, 303 + 23 * v),
)
bead(bag(0.231, 0.458) + toward * 0.009, 0.0086, brass)
brush.bone = "Creel"


def bundle(u, v, r=0):
    a = tau * u
    return pt(
        -0.351 + (0.051 + r) * cos(a), 0.059 + (0.056 + r) * sin(a), 1.089 - 0.308 * v
    )


for j in range(24):
    q = 2.4 * j
    r = 0.057 * sqrt((j + 0.19) / 24)
    base = pt(-0.351 + r * cos(q), 0.059 + r * sin(q), 1.049)
    end = pt(
        -0.398 + 1.78 * r * cos(q),
        0.069 + 1.561 * r * sin(q),
        1.193 + rng.uniform(-0.083, 0.116),
    )
    drop = pt(
        -0.342 + 1.281 * r * cos(q),
        0.039 + 1.17 * r * sin(q),
        0.768 + rng.uniform(-0.068, 0.039),
    )
    cane(lambda t: drop.lerp(base, t), 0.0098, rush[j % 5], 5)
    cane(lambda t: base.lerp(end, t), 0.0098, rush[j % 5], 5)
    oval(end, 0.008 * X, 0.008 * Y, 0.003 * Z, rush[5], 6)
for j in range(6):
    cane(
        lambda t: bundle(t, 0.041 + 0.028 * j + 0.029 * cos(tau * t * 3 + j), 0.013),
        0.008,
        rush[j % 4],
        23,
    )
for j in range(4):
    cane(
        lambda t: bundle(t, 0.69 + 0.033 * j + 0.03 * sin(tau * t * 4 + j), 0.019),
        0.006,
        rush[j % 4],
        21,
    )
tube(lambda t: pt(-0.214 - 0.141 * t, 0.011 + 0.031 * t, 1.162 - 0.109 * t), 0.011, oak)
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s

    def linen(u, v):
        return (
            0.073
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
    oval(a, 0.079 * X, 0.079 * Y, 0.068 * Z, moss)
    # Small reed guards overlap the mantle as the arm rises.
    for j in range(21):
        q = (j + 0.219) * pi / 21

        def guard(t):
            return a + pt(
                sign * (0.112 * t + 0.048) * sin(q),
                0.132 * cos(q),
                0.077 - 0.208 * t + 0.013 * sin(7 * q) + 0.032 * cos(4 * t + q),
            )

        cane(guard, lambda t: 0.007 * (1 - 0.469 * t), rush[j % 5], 9)
    for t in (0.336, 0.678):
        cane(
            lambda u: a
            + pt(
                sign * (0.112 * t + 0.058) * sin(pi * u),
                0.132 * cos(pi * u),
                0.077
                - 0.208 * t
                + 0.013 * sin(7 * pi * u)
                + 0.032 * cos(4 * t + pi * u),
            ),
            0.0059,
            rush[4],
            31,
        )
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
            lambda u, v: (431 + 9 * cos(v * tau), 207 + 31 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
    brush.grid(
        "Weaver forearm",
        arc(
            e,
            w,
            lambda t, v: 0.039
            + 0.006 * sin(t * 5)
            - 0.01 * t
            + 0.002 * sin(4 * tau * v + 5 * t),
            Y,
        ),
        24,
        31,
        skin,
    )
    for i in range(3):
        q = (w - e).normalized()
        tangent = q.cross(Y).normalized()
        normal = q.cross(tangent)

        def vein(t):
            a = 0.617 * i + 0.174 * sin(4 * t + i)
            return e.lerp(w, t) + (0.039 + 0.006 * sin(5 * t) - 0.01 * t) * (
                tangent * cos(a) + normal * sin(a)
            )

        tube(vein, lambda t: 0.0016 * sin(t * pi) ** 2 + 0.00017, skin, 14)
    brush.bone = "Hand." + s
    axis = handles[s]
    width = axis.cross(Y).normalized()
    oval(w, 0.034 * X, 0.034 * Y, 0.034 * Z, skin)
    tube(lambda t: w.lerp(h, t), lambda t: 0.033 + 0.003 * sin(pi * t), skin, 11)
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
                + width * (0.028 * cos(q))
                + toward * (0.026 * sin(q))
                + 0.004 * axis * sin(t * 4)
            )

        tube(curl, lambda t: (0.011 - 0.003 * t) * (0.876 if j == 3 else 1), skin, 20)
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

    oval(thumb(0.38) - axis * 0.009, 0.021 * axis, 0.016 * width, 0.023 * Y, skin)
    tube(thumb, lambda t: 0.017 - 0.005 * t, skin)
    oval(thumb(0.864) + toward * 0.009, width * 0.008, axis * 0.01, Y * 0.002, rose)
    brush.bone = tools[s]
    cane(
        lambda t: h + axis * (-0.116 + (0.528 if sign < 0 else 0.211) * t),
        lambda t: 0.0066 - 0.0044 * t**3,
        pale[2],
        9,
    )
    if sign < 0:
        # She works the smaller strip through one warp at a time.
        cane(
            lambda t: h
            + axis * 0.05
            + pt(0.148 * t, 0.011 * sin(t * 5), 0.112 * t - 0.018 * sin(pi * t)),
            0.0034,
            pale[4],
            8,
        )
    else:
        cane(lambda t: h.lerp(mat(0.341, 0), t), 0.0083, rush[3], 4)


def reedwork(fn, warp, weft, colors):
    # Alternate the forward strand at each crossing, then roll both edges.
    for j in range(warp):
        u = (j + 0.49) / warp

        def ribbon(x, v):
            return fn(u + (x - 0.5) * 0.94 / warp, v) + toward * (
                0.004 * sin(v * pi * weft + j * pi) + 0.003 * sin(x * pi)
            )

        brush.grid("Over and under", ribbon, 4, weft * 4, colors[j % len(colors)])
    for j in range(weft):
        for k in (0, 1):
            cane(
                lambda t: fn(t, (j + 0.41 + 0.126 * k) / weft)
                + toward * (0.005 * cos(pi * t * warp + j * pi) + 0.001),
                0.0049,
                rush[1 + k],
                warp * 3,
            )
    for u in (0.007, 0.993):
        cane(lambda t: fn(u, t), 0.0067, colors[-2], 23)
    for v in (0.024, 0.986):
        cane(lambda t: fn(t, v), 0.0065, colors[1], 24)


brush.bone = "Implement"
reedwork(mat, 17, 10, pale)
for j in range(25):
    brush.bone = "Fringe." + str(j // 5)
    u = (j + 0.481) / 25
    p = mat(u, 0.993)
    length = rng.uniform(0.288, 0.447)

    def loose(t):
        return p + pt(
            -0.087 * t + 0.097 * (u - 0.5) * t + 0.009 * sin(t * 5 + j),
            0.077 * t + 0.015 * sin(7 * t + j),
            -length * t + 0.019 * t * sin(6 * t + j),
        )

    cane(loose, lambda t: 0.0081 * (1 - t**4 * 0.623), pale[(j * 7) % 5], 11)
brush.bone = "Sample"


def sample(u, v):
    return pt(
        0.011 + 0.124 * v + (u - 0.5) * (0.132 + 0.077 * v),
        -0.259 - 0.177 * v - 0.067 * sin(v * pi) - 0.009 * sin(5 * u),
        1.443 - 0.491 * v + 0.038 * (u - 0.5),
    )


reedwork(sample, 15, 9, rush[2:6])
brush.bone = "Back fringe"
for j in range(16):
    p = sample((j + 0.5) / 16, 0.99)
    drop = rng.uniform(0.294, 0.418)
    cane(
        lambda t: p
        + pt(
            0.061 * t + 0.011 * sin(5 * t + j),
            -0.058 * t + 0.014 * sin(9 * t + j),
            -drop * t,
        ),
        0.0077,
        rush[1 + j % 4],
        11,
    )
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
        lambda u, v: (276 + 8 * sin(tau * u), 603 - 37 * v),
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
        lambda u, v: (266 + 9 * sin(tau * u) + 15 * v, 639 - 28 * v),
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
    breath = (name == "Idle") * sin(p)
    sort = beat("Idle", 0.056, 0.248, 0.287, 0.577) - beat(
        "Idle", 0.421, 0.683, 0.729, 0.952
    )
    gather = beat("Attack", 0.011, 0.237, 0.354, 0.532)
    drive = beat("Attack", 0.337, 0.546, 0.589, 0.826)
    snap = beat("Attack", 0.389, 0.558, 0.579, 0.791)
    check = beat("Attack", 0.583, 0.733, 0.786, 1)
    hurt = beat("Hit", 0, 0.214, 0.244, 0.659)
    recoil = beat("Hit", 0.231, 0.524, 0.638, 1)
    lift = beat("Victory", 0.05, 0.361, 0.667, 0.899)
    measure = beat("Victory", 0.291, 0.519, 0.619, 0.781)
    proud = beat("Victory", 0.678, 0.951)
    sink = beat("Yield", 0.031, 0.84)
    bend = beat("Yield", 0.049, 0.226, 0.292, 0.605)
    shift = pt(
        0.019 * stride - 0.053 * gather + 0.027 * drive + 0.038 * hurt,
        0.008 * breath - 0.049 * gather + 0.096 * drive - 0.073 * hurt - 0.018 * sink,
        0.009 * breath
        - 0.014 * step
        - 0.034 * gather
        - 0.058 * drive
        - 0.029 * check
        - 0.049 * recoil
        + 0.017 * lift
        - 0.104 * sink,
    )
    key("Root", Q(), shift)
    pitch = (
        0.018 * breath
        + 0.042 * step
        + 0.116 * gather
        + 0.179 * drive
        + 0.085 * check
        - 0.251 * hurt
        + 0.139 * recoil
        - 0.095 * lift
        - 0.065 * proud
        + 0.386 * sink
        + 0.134 * bend
    )
    yaw = (
        -0.094 * stride
        + 0.028 * breath
        - 0.31 * gather
        - 0.079 * drive
        + 0.154 * check
        + 0.34 * hurt
        + 0.218 * lift
        - 0.31 * measure
        - 0.078 * sink
    )
    key("Spine", Q(X, pitch) @ Q(Z, yaw))
    key(
        "Head",
        Q(
            Z,
            0.071 * sort
            - 0.123 * stride
            + 0.264 * gather
            - 0.363 * drive
            - 0.307 * hurt
            - 0.443 * lift
            + 0.486 * measure
            + 0.186 * proud
            - 0.178 * sink,
        )
        @ Q(
            X,
            0.064 * breath
            + 0.103 * sort
            + 0.051 * step
            + 0.13 * gather
            - 0.128 * drive
            + 0.123 * check
            - 0.189 * hurt
            + 0.302 * recoil
            - 0.146 * lift
            - 0.081 * measure
            - 0.144 * proud
            + 0.248 * sink,
        ),
    )
    key(
        "Purse",
        Q(
            X,
            0.137 * stride
            + 0.092 * gather
            - 0.196 * drive
            + 0.218 * check
            + 0.161 * hurt
            - 0.103 * lift
            - 0.162 * sink,
        )
        @ Q(Y, 0.071 * sort - 0.178 * hurt + 0.081 * measure),
    )
    key(
        "Creel",
        Q(
            X,
            -0.133 * stride
            - 0.139 * gather
            + 0.14 * drive
            - 0.128 * check
            - 0.136 * hurt
            + 0.072 * measure
            - 0.158 * sink,
        )
        @ Q(Y, 0.096 * gather + 0.177 * drive + 0.155 * recoil + 0.188 * sink),
    )
    key(
        "Apron",
        Q(
            X,
            0.086 * step
            - 0.112 * drive
            + 0.048 * check
            + 0.101 * hurt
            - 0.134 * lift
            - 0.188 * sink,
        ),
    )
    key(
        "Sample",
        Q(
            Y,
            0.12 * stride
            + 0.113 * gather
            - 0.204 * drive
            + 0.12 * check
            + 0.182 * hurt
            - 0.156 * measure,
        )
        @ Q(X, -pitch * 0.77 + 0.033 * breath),
    )
    key(
        "Back fringe",
        Q(
            Y,
            0.174 * stride
            - 0.086 * sort
            + 0.17 * gather
            - 0.287 * snap
            + 0.224 * check
            + 0.301 * recoil
            + 0.218 * lift
            - 0.215 * proud
            + 0.194 * bend,
        ),
    )
    for j in range(5):
        side = (j - 2) * 0.5
        key(
            "Rear drape." + str(j),
            Q(
                X,
                -pitch * 0.797
                + 0.036 * breath
                + 0.119 * walk * sin(p + j * 0.662)
                + 0.094 * gather
                - 0.084 * snap
                + 0.137 * check
                + 0.091 * hurt
                - 0.131 * lift
                + 0.081 * measure
                + 0.111 * sink,
            )
            @ Q(
                Y,
                -side
                * (
                    0.088 * gather
                    + 0.111 * snap
                    + 0.076 * hurt
                    + 0.152 * lift
                    + 0.069 * sink
                ),
            ),
        )
        # The five clusters trail her wrist, spread into a fan on the
        # downbeat and settle in order as she draws the mat back.
        flutter = beat(
            "Attack", 0.384 + 0.018 * j, 0.552 + 0.007 * j, 0.607, 0.811 + 0.019 * j
        )
        key(
            "Fringe." + str(j),
            Q(
                X,
                0.064 * step
                + 0.071 * sort
                + 0.099 * walk * sin(p + j * 0.33)
                + 0.183 * gather
                + 0.49 * drive
                - 0.51 * flutter
                - 0.353 * check
                + 0.223 * hurt
                - 0.163 * lift
                + 0.128 * measure
                - 0.208 * sink,
            )
            @ Q(
                Y,
                -side
                * (0.066 * breath + 0.476 * flutter + 0.19 * hurt + 0.158 * measure)
                + 0.172 * stride
                + 0.135 * gather
                - 0.077 * check
                + 0.139 * recoil
                - 0.11 * bend,
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.142 * cos(p) * walk, 0.082 * max(0, phase) ** 2)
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
            swing = (
                Q(Z, 0.099 * sort - 0.191 * gather + 0.141 * check + 0.157 * hurt)
                @ Q(
                    X,
                    -0.037 * sort
                    - 0.054 * stride
                    - 0.397 * gather
                    - 1.472 * snap
                    - 0.366 * check
                    - 0.396 * hurt
                    - 0.593 * lift
                    - 0.349 * measure
                    - 0.51 * sink,
                )
                @ Q(
                    Y,
                    0.103 * sort
                    + 0.326 * gather
                    - 0.378 * drive
                    - 0.231 * check
                    + 0.221 * hurt
                    - 0.432 * lift
                    - 0.213 * measure
                    - 0.227 * sink,
                )
            )
            target = w + pt(
                0.019 * sort
                - 0.138 * gather
                + 0.022 * drive
                + 0.136 * check
                + 0.023 * hurt
                + 0.089 * lift
                + 0.066 * measure
                + 0.121 * sink,
                0.014 * breath
                + 0.013 * stride
                + 0.059 * gather
                + 0.237 * drive
                + 0.123 * check
                - 0.048 * hurt
                + 0.073 * lift
                + 0.053 * measure
                + 0.041 * sink,
                0.016 * sort
                + 0.009 * step
                + 0.189 * gather
                + 0.061 * drive
                - 0.078 * check
                + 0.078 * hurt
                + 0.292 * lift
                + 0.03 * proud
                - 0.201 * sink,
            )
        else:
            swing = (
                Q(
                    Z,
                    -0.071 * sort
                    - 0.433 * gather
                    + 0.156 * drive
                    + 0.198 * hurt
                    - 0.324 * lift,
                )
                @ Q(
                    Y,
                    0.126 * sort
                    - 0.148 * gather
                    - 0.919 * drive
                    + 0.236 * check
                    - 0.574 * hurt
                    - 0.689 * lift
                    - 0.481 * measure
                    - 0.16 * sink,
                )
                @ Q(
                    X,
                    0.149 * sort
                    + 0.311 * gather
                    - 0.438 * drive
                    - 0.261 * recoil
                    - 0.159 * lift
                    + 0.387 * measure
                    + 0.72 * sink,
                )
            )
            target = w + pt(
                0.021 * sort
                - 0.118 * gather
                - 0.241 * drive
                - 0.079 * check
                - 0.137 * hurt
                - 0.062 * lift
                - 0.061 * measure
                - 0.127 * sink,
                0.019 * stride
                + 0.026 * sort
                + 0.024 * gather
                - 0.195 * drive
                + 0.029 * check
                + 0.054 * hurt
                + 0.113 * lift
                + 0.026 * measure
                + 0.038 * sink,
                0.016 * breath
                - 0.024 * sort
                + 0.086 * gather
                - 0.125 * drive
                - 0.084 * check
                + 0.122 * recoil
                + 0.092 * lift
                + 0.142 * measure
                - 0.206 * sink,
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
                + 0.074 * measure
                - 0.089 * sink,
            ),
        )


bake(rig, (100, 32, 52, 19, 70, 56), pose)
