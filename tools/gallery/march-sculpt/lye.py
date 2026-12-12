"""Tova Lye. Sculpt the Cinderward soap maker and bake her two-handed mould carry."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 21579
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Soap maker")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(8155)
front = paint("Cinderward", folder / "march-concepts/tova_lye.webp")
rear = paint("Torn layers", folder / "march-back-paintings/tova_lye-rear.webp")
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
    material("Wisps " + str(i), (0.283 * k, 0.172 * k, 0.112 * k))
    for i, k in enumerate((0.253, 0.711, 1.26, 2.11))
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
cream = material("Washed linen", (0.462, 0.332, 0.245))
pale = material("Bleach", (0.59, 0.458, 0.374))
honey = material("Tallow", (0.649, 0.465, 0.304))
soap = material("Cured soap", (0.86, 0.737, 0.586))
loose = material("Lather", (0.881, 0.825, 0.741))
loose.roughness = 0.278
petal = material("Scarlet", (0.321, 0.042, 0.032))
hip = pt(0, 0, 0.928)
pivot = pt(0.021, 0.029, 1.663)
center = pt(0.021, 0.421, 1.177)
arms = {}
for s in (-1, 1):
    h = center + pt(s * 0.216, 0.019, -0.04)
    arms[str(s)] = (
        pt(0.201 * s, 0, 1.414),
        pt(0.302 * s, 0.089, 1.115),
        h + pt(0.037 * s, -0.091, 0.012),
        h,
    )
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
    for j, d in enumerate(digits):
        p = h + pt(0.009 * sign, 0.032 - 0.021 * j, -0.018)
        place(d + "." + s, p, p + pt(-0.051 * sign, 0.037, -0.033), "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(0.018 * sign, -0.015, 0.011),
        h + pt(0.009 * sign, 0.071, 0.029),
        "Hand." + s,
    )
    top = hip + X * 0.113 * sign
    foot = pt(sign * 0.189, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)
place("Implement", center, center + toward * 0.184, "Hand.1")
for j in range(5):
    a = tau * (0.393 + 0.115 * j)
    p = pt(0.202 * cos(a), 0.168 * sin(a), 1.119)
    place(f"Rear drape.{j}", p, p - Z * 0.436, "Root")
place("Hand towel", pt(-0.089, 0.204, 1.136), pt(-0.112, 0.324, 0.533), "Root")
place("Brush", pt(-0.232, 0.108, 1.118), pt(-0.286, 0.164, 0.811), "Root")
place("Brushing straw", pt(-0.286, 0.164, 0.811), pt(-0.298, 0.183, 0.696), "Brush")
place("Pouch", pt(-0.183, -0.166, 1.106), pt(-0.222, -0.215, 0.916), "Root")
place("Scarf", pt(-0.049, -0.133, 1.471), pt(-0.036, -0.211, 1.291), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "tova_lye",
    rig,
    brush,
    front,
    pivot,
    -0.109,
    0.171,
    2.061,
    False,
    0.552,
    0.00509,
)
# Her chin is lifted and turned. Round off the underside at the nape
# and turn it inside the neck instead of stretching the hidden cheek.
for v in bpy.data.objects["Mandible return"].data.vertices:
    t = (v.index % 23) / 22
    weight = smooth((v.index // 23) / 9)
    p = pt(
        0.018 + 0.047 * sin(pi * (t - 0.5)),
        0.011 + 0.033 * cos(pi * (t - 0.5)),
        1.593 + 0.046 * abs(2 * t - 1),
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
            1.782 - 0.049 * abs(u - 0.5),
        ),
        v,
    )


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (332 + 21 * u, 43 - 5 * v))
skull = pt(0.004, 0.015, 1.679)
oval(skull - pt(0, 0.015, 0.004), X * 0.084, Y * 0.082, Z * 0.102, shade, 33)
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
    ear = skull + pt(0.084 * s, -0.035 * s, -0.009)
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

        tube(brow, lambda t: 0.00104 * sin(pi * t) ** 2 + 0.00031, wisps[j % 2], 14)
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
# Parted at the brow and pinned over the nape with a narrow bone pin.
knot = pt(-0.038, -0.106, 1.708)


def crown(u, v):
    a = tau * u
    b = 1.784 - 0.724 * cos(a) - 0.051 * cos(a * 3)
    t = b * v
    return skull + pt(
        0.096 * sin(t) * sin(a + 0.331),
        0.113 * sin(t) * cos(a + 0.331) - 0.009,
        0.117 * cos(t) + 0.006,
    )


brush.grid("Blonde underlayer", crown, 64, 17, wisps[0])
oval(knot, X * 0.076, Y * 0.067, Z * 0.073, wisps[0], 22)
for s in (-1, 1):
    for j in range(81):
        k = rng.uniform(0.001, 0.485)
        phase = rng.random() * tau

        def sweep(t):
            p = crown(
                s * (k + (1 - k) * 0.295 * sin(2 * t) + 0.013 * sin(19 * t + phase)),
                1 - 0.471 * sin(t * pi),
            )
            return p.lerp(knot, smooth((t - 0.417) / 0.567)) + pt(
                s * 0.009 * cos(14 * t + phase),
                0.008 * sin(19 * t + phase),
                0.019 * sin(pi * t) + 0.007 * cos(15 * t + phase),
            )

        tube(
            sweep,
            lambda t: (0.0034 if j < 69 else 0.0009) * (0.824 + sin(pi * t)),
            rng.choice(wisps),
            27,
        )
    for j in range(11):
        root = crown(s * rng.uniform(0.016, 0.154), 0.722)
        h = rng.uniform(0.117, 0.211)

        def tendril(t):
            a = t * (9 + j * 0.986) + j * 2.13
            q = skull + pt(
                (0.093 + 0.0041 * (j % 6)) * s + 0.012 * cos(a),
                0.019 - 0.021 * s + 0.021 * sin(a) + 0.011 * (j % 7 - 3),
                0.091 - h * t,
            )
            return root.lerp(q, smooth(t * 3.19))

        tube(tendril, lambda t: 0.0024 * (1 - t) + 0.00039, wisps[(j % 3) + 1], 28)
# Roll hair up on both sides of her part with layered flyaways.
for s in (-1, 1):
    for j in range(54):
        u = j / 54
        phase = rng.random() * tau

        def roll(t):
            a = 1.113 - 2.491 * t
            b = (0.025 + 1.093 * u) * s * sin(pi * (t * 0.915 + 0.059))
            depth = 0.111 * sin(a)
            width = 0.106 * sin(b) * (0.756 + 0.244 * cos(a))
            folded = pt(
                0.929 * width + 0.337 * depth + 0.006 * cos(14 * t + phase),
                0.929 * depth - 0.337 * width - 0.005 + 0.006 * sin(19 * t + phase),
                0.127 * cos(a) * cos(b) + 0.012 + 0.009 * sin(11 * t + phase),
            )
            return (skull + folded).lerp(knot, smooth((t - 0.715) / 0.269))

        tube(
            roll,
            0.0011 if j % 5 == 0 else 0.0039,
            wisps[(j % 3) + 1 if j % 2 else 1],
            29,
        )
for j in range(54):
    a = j * tau / 54

    def bun(t):
        q = a + 2.564 * t
        return (
            knot
            + pt(
                0.072 * cos(q) * sin(t * pi),
                -0.068 * cos(t * pi),
                0.069 * sin(q) * sin(t * pi),
            )
            + 0.008 * pt(sin(16 * t + j), sin(17 * t + j), cos(12 * t + j))
        )

    tube(bun, 0.0054, wisps[j % 4], 24)
tube(lambda t: knot + pt(0.191 * (t - 0.5), -0.013, 0.098 * (t - 0.5)), 0.0047, cream)
bead(knot + pt(0.096, -0.013, 0.049), 0.013, brass)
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
    lambda t, v: (328 + 9 * sin(tau * v), 105 - 11 * t),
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
    lambda u, v: (364 + 11 * cos(tau * u), 186 - 17 * v),
)


# Bleached canvas jacket open over a dark buttoned bodice.
def coat(u, v):
    angle = 0.321 + 0.863 * u - 0.068 * v**2 * (u - 0.5)
    return bodice(angle, v) + pt(
        0.022 * cos(tau * angle), 0.022 * sin(tau * angle), 0.009 * v
    )


patch(
    "Boiled linen",
    coat,
    74,
    26,
    rear,
    lambda u, v: (298 + 34 * cos(u * tau), 213 - 63 * v),
)
for k in range(6):
    p = bodice(0.25, 0.146 + k * 0.113)
    ring(p + pt(0, 0.008, 0), X * 0.009, Z * 0.009, 0.0026, brass, 13)
    bead(p + pt(0, 0.008, 0), 0.006, reed[2])
for s in (-1, 1):

    def lapel(u, v):
        p = coat(0 if s < 0 else 1, u)
        return p + pt(
            s * v * (0.012 + 0.083 * sin(u * pi)),
            0.016 + 0.007 * sin(v * pi),
            0.033 * v * sin(pi * u),
        )

    patch(
        "Turned collar", lapel, 33, 8, front, lambda u, v: (310 + 16 * v, 136 + 24 * u)
    )
    for j in range(5):
        bead(lapel(0.104 + 0.119 * j, 0.446), 0.0083, iron)
    tube(lambda t: lapel(t, 0.973), 0.0032, cream, 28)
for j in range(4):

    def scarf(u, v):
        a = tau * u
        r = 0.113 + 0.013 * j + 0.019 * sin(pi * v) + 0.008 * sin(6 * a + 3 * v)
        return pt(
            r * cos(a),
            0.009 + r * sin(a),
            1.54
            - 0.025 * j
            + 0.041 * v
            - 0.063 * max(0, sin(a)) ** 3
            + 0.013 * sin(a * 2 + j),
        )

    patch(
        "Charcoal scarf",
        scarf,
        64,
        10,
        rear,
        lambda u, v: (349 + 21 * cos(tau * u), 96 + 16 * v),
    )
    tube(lambda t: scarf(t, 0.081), 0.003, reed[2], 52)
brush.grid(
    "Scarf lining",
    lambda u, v: scarf(u, 1).lerp(
        pt(0.043 * cos(u * tau), 0.019 + 0.043 * sin(u * tau), 1.517), v
    ),
    61,
    8,
    reed[1],
)
brush.bone = "Scarf"


def scarf_tip(u, v):
    return pt(
        -0.056 - 0.041 * v + 0.097 * (u - 0.5),
        -0.134 - 0.069 * sin(1.74 * v) - 0.013 * sin(12 * u),
        1.486 - 0.187 * v + 0.014 * sin(6 * u),
    )


patch("Knot", scarf_tip, 18, 13, rear, lambda u, v: (339 + 21 * u, 93 + 17 * v))
brush.bone = "Spine"


def strap(u, v):
    return pt(
        -0.148 + 0.262 * u + 0.041 * v,
        -0.137 - 0.076 * sin(pi * u),
        1.12 + 0.371 * u - 0.019 * v,
    )


patch(
    "Bag strap", strap, 28, 7, rear, lambda u, v: (377 - 32 * u + 7 * v, 208 - 52 * u)
)
for k in [0, 1]:
    tube(lambda t: strap(t, k), 0.0024, oak, 27)
ring(strap(0.61, 0.5) - 0.008 * toward, 0.021 * X, 0.023 * Z, 0.003, brass)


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


brush.bone = "Root"


def skirts(u, v, extra=0):
    a = tau * u
    r = (
        0.211
        + 0.101 * abs(v) ** 0.761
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
    lambda u, v: (320 + 71 * sin(tau * u), 392 + 144 * v),
)
tufts(lambda t: skirts(t, 1), 58, 0.0044, reed[:3])
for j in range(11):
    hem_length = rng.uniform(0.819, 0.945)

    def skirt(u, v):
        return skirts(
            (j + u * 1.139 - 0.008) / 11 + 0.014 * sin(4 * v + j),
            v * (hem_length + 0.019 * sin(8 * u + j) + 0.007 * cos(26 * u)),
            0.027 + 0.004 * sin(j + 7 * v),
        )

    patch(
        "Homespun",
        skirt,
        16,
        21,
        rear,
        lambda u, v: (281 + 59 * (j % 2) + 29 * u, 424 + 84 * v),
    )
    tube(lambda t: skirt(t, 0.981), 0.0033, reed[j % 4], 24)
    tufts(lambda t: skirt(t, 1), 10, 0.0034, reed)
# Five separately weighted tails flare above the older brown apron.
for j in range(5):
    brush.bone = f"Rear drape.{j}"

    def tail(u, v):
        return skirts(
            0.323 + (j + u * 1.173) * 0.137,
            v * (0.442 + 0.017 * sin(9 * u + j)),
            0.011 + 0.046 * smooth(v * 4) + 0.006 * cos(9 * u),
        )

    patch(
        "Duster tails",
        tail,
        25,
        18,
        rear,
        lambda u, v: (287 + 49 * (j % 2) + 38 * u, 249 + 103 * v),
    )
    tube(lambda t: tail(t, 0.966), 0.0029, cream, 25)
    tufts(lambda t: tail(t, 1), 14, 0.0033, [cream, straw, pale])
brush.bone = "Root"


def apron(u, v):
    return skirts(
        0.109 + 0.274 * u,
        v * (0.655 + 0.02 * sin(14 * u) + 0.018 * cos(21 * u)),
        0.051 + 0.028 * v + 0.009 * sin(38 * u + 3 * v),
    )


patch("Soap spatter", apron, 38, 29, front, lambda u, v: (346 + 67 * u, 283 + 152 * v))
tufts(lambda t: apron(t, 1), 36, 0.0027, [cream, reed[4], straw])
for j in range(92):
    u = rng.random()
    v = rng.uniform(0.25, 0.961)
    bead(apron(u, v) + pt(0, 0.005, 0), rng.uniform(0.0013, 0.0044), cream)


def belt(u, v):
    a = tau * u
    return pt(
        (0.273 - 0.053 * v) * cos(a),
        (0.239 - 0.051 * v) * sin(a),
        1.089 + 0.081 * v + 0.009 * sin(a * 4),
    )


patch(
    "Hide belt", belt, 59, 7, rear, lambda u, v: (333 + 12 * cos(tau * u), 222 + 9 * v)
)
for i in (0, 1):
    tube(lambda u: belt(u, i), 0.004, oak, 47)
ring(pt(-0.042, -0.219, 1.127), X * 0.026, Z * 0.033, 0.0056, brass)
brush.bone = "Hand towel"


def towel(u, v):
    return skirts(
        0.284 + u * 0.106,
        (0.603 + 0.154 * u + 0.026 * cos(6 * u)) * v,
        0.084 + 0.02 * sin(16 * u + v) + 0.017 * v,
    )


patch("Striped cloth", towel, 28, 26, front, lambda u, v: (319 + 26 * u, 301 + 112 * v))
for k in (0.86, 0.901, 0.943):
    tube(lambda u: towel(u, k), 0.004, red, 31)
tufts(lambda t: towel(t, 1), 26, 0.0031, [pale, cream])
brush.bone = "Brush"
handle = pt(-0.232, 0.108, 1.118)
bottom = pt(-0.286, 0.164, 0.811)
tube(lambda t: handle.lerp(bottom, t), lambda t: 0.014 + 0.011 * t**3, oak)
for j in (0.57, 0.917, 0.957, 1):
    ring(
        handle.lerp(bottom, j),
        X * (0.012 + 0.017 * j),
        Y * (0.012 + 0.017 * j),
        0.006,
        iron,
        19,
    )
brush.bone = "Brushing straw"
for j in range(93):
    a = j * tau / 93
    r = rng.uniform(0.007, 0.033)
    l = rng.uniform(0.102, 0.135)
    tube(
        lambda t: bottom.lerp(pt(-0.298, 0.183, 0.811 - l), t)
        + pt(cos(a), sin(a), 0) * r * (0.74 + 0.721 * t)
        + 0.003 * pt(sin(t * 7 + j), cos(t * 6 + j), 0),
        lambda t: 0.004 - 0.0021 * t,
        rng.choice([straw, honey, wisps[1]]),
        8,
    )
brush.bone = "Pouch"


def purse(u, v):
    a = tau * u
    return pt(
        -0.193 - 0.041 * v + 0.072 * cos(a),
        -0.163 - 0.046 * v + 0.043 * sin(a),
        1.1 - 0.152 * v,
    )


patch(
    "Button bag",
    purse,
    31,
    16,
    front,
    lambda u, v: (267 + 9 * cos(tau * u), 305 + 24 * v),
)
for k in (0, 0.4, 1):
    tube(lambda t: purse(t, k), 0.004, oak, 24)
oval(pt(-0.229, -0.209, 0.953), X * 0.074, Y * 0.043, Z * 0.014, oak)
bead(purse(0.753, 0.386), 0.011, brass)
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
        lambda u, v: (275 + 16 * sin(v * tau), 151 + 55 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, moss)
    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (378 + 13 * sin(tau * v), 139 + 21 * t),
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
            lambda u, v: (263 + 12 * cos(v * tau), 197 + 24 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
    patch(
        "Soaper forearm",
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
        lambda t, v: (286 + 6 * sin(v * tau) + 41 * t, 236 + 11 * t),
    )
    brush.bone = "Hand." + s
    oval(w, X * 0.032, Y * 0.031, Z * 0.032, skin, 17)

    def palm(t):
        return w.lerp(h + pt(0.023 * sign, -0.019, -0.013), t)

    tube(palm, lambda t: 0.031 - 0.004 * t, skin, 12)
    for j in range(4):
        tube(
            lambda t: palm(t) + pt(0.026 * sign, 0.003, 0.009 * (j - 1.5) * (0.6 + t)),
            lambda t: 0.0009 * sin(pi * t) + 0.0001,
            rose,
            10,
        )
    for j in range(2):
        ring(
            w + toward * (0.006 + j * 0.009), X * 0.032, Z * 0.032, 0.0036, reed[3], 22
        )
    bead(w + pt(sign * 0.033, 0.012, 0), 0.0066, brass)
    oval(
        h + pt(sign * 0.022, -0.027, -0.013), X * 0.024, Y * 0.066, Z * 0.036, skin, 20
    )
    for j, d in enumerate(digits):
        brush.bone = d + "." + s
        p = h + pt(0.021 * sign, 0.029 - 0.021 * j, -0.013)

        def bend(t):
            return p + pt(
                sign
                * (
                    0.004 * sin(pi * t)
                    - (0.066 - 0.004 * j) * smooth((t - 0.284) / 0.721)
                ),
                (0.069 - 0.009 * j) * sin(t * 1.891),
                -0.041 * sin(t * 1.872) + 0.007 * j * (t - 1),
            )

        tube(bend, lambda t: 0.0122 - 0.0024 * t - 0.00071 * j, skin, 16)
        oval(bend(0.918) - Z * 0.008, X * 0.008, Y * 0.006, Z * 0.0021, rose)
        for k in (0.395, 0.699):
            oval(bend(k), X * 0.011, Y * 0.011, Z * 0.011, skin, 9)
    brush.bone = "Thumb." + s

    def thumb(t):
        return h + pt(
            sign * (0.023 - 0.017 * t),
            -0.045 + 0.107 * t,
            0.036 * sin(t * 1.918) - 0.001,
        )

    tube(thumb, lambda t: 0.021 - 0.008 * t, skin, 17)
    bead(thumb(1), 0.013, skin)
    oval(thumb(0.926) + X * 0.01 * sign, X * 0.0026, Y * 0.009, Z * 0.008, rose)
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
        lambda u, v: (281 + 11 * sin(tau * u) + 15 * v, 634 - 43 * v),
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
# Small chamfered blocks. The mould is made of boards and half-lapped
# ends so the four soap recesses remain open from above.
brush.bone = "Implement"


def block(c, w, d, h, m, s=0):
    def section(u, v):
        a = u * tau
        size, z = at(
            v, [(0, -1), (0.916, -1), (1, -0.877), (1, 0.877), (0.916, 1), (0, 1)]
        )
        factor = size / (abs(cos(a)) ** 10 + abs(sin(a)) ** 10) ** 0.1
        return c + pt(w * cos(a) * factor, d * sin(a) * factor, z * h)

    if m == front:
        patch(
            "Oak",
            section,
            28,
            10,
            front,
            lambda u, v: (433 + 31 * sin(tau * u + s), 237 + 10 * v),
        )
    else:
        brush.grid("Pressed form", section, 24, 10, m)


block(center - Z * 0.067, 0.212, 0.179, 0.012, front)
for s in (-1, 1):
    block(center + pt(0.201 * s, 0, 0), 0.012, 0.184, 0.078, front, s)
    for j in range(3):
        block(
            center + pt(0, 0.17 * s, 0.05 * (j - 1)), 0.216, 0.012, 0.0248, front, j + s
        )
    for r in (-1, 1):
        for j in range(3):
            p = center + pt(s * 0.199, r * 0.169, 0.056 * (j - 1))
            block(p, 0.024, 0.022, 0.009, iron)
            bead(p + pt(0.017 * s, 0.022 * r, 0), 0.0055, brass)
# Offcuts and wear lines run along each seam. Leave the stamped
# maker's mark bright enough to read on the front in the turntable.
for s in (-1, 1):
    for j in range(27):
        u = rng.uniform(-0.179, 0.121)
        h = rng.uniform(-0.069, 0.069)
        n = rng.uniform(0.019, 0.069)
        tube(
            lambda t: center + pt(u + n * t, 0.1821 * s, h + 0.0017 * sin(6 * t + j)),
            lambda t: 0.00025 + 0.00083 * sin(pi * t),
            oak if j % 3 else straw,
            7,
        )
    for j in range(17):
        d = rng.uniform(-0.131, 0.079)
        h = rng.uniform(-0.068, 0.069)
        tube(
            lambda t: center
            + pt(0.213 * s, d + 0.059 * t, h + 0.0016 * sin(4 * t + j)),
            0.00094,
            oak,
            6,
        )
    for j in range(3):
        bead(center + pt(0.141 * s, 0.183, 0.046 * (j - 1)), 0.0044, iron)
crest = center + pt(0, 0.184, 0)
ring(crest, 0.034 * X, 0.017 * Z, 0.0021, straw)
for k in range(3):
    tube(
        lambda t: crest
        + pt((k - 1) * 0.012 + 0.006 * sin(5 * t), 0.001, 0.022 * (t - 0.5)),
        0.0016,
        brass,
        10,
    )
block(center, 0.007, 0.168, 0.066, cream)
block(center, 0.191, 0.007, 0.066, cream)
for j, (x, y) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
    p = center + pt(0.099 * x, 0.081 * y, 0.009 + 0.004 * sin(j))
    block(p, 0.079, 0.065, 0.061, honey if j == 2 else soap)
    ring(p + Z * 0.061, X * 0.031, Y * 0.024, 0.0022, cream, 18)
    for k in range(3):
        tube(
            lambda t: p
            + pt(0.014 * sin(pi * t) + 0.011 * (k - 1), 0.031 * (t - 0.5), 0.061),
            0.0019,
            cream,
            9,
        )
    for k in range(12):
        a = rng.random() * tau
        bead(
            p + pt(0.071 * cos(a), 0.059 * sin(a), 0.061),
            rng.uniform(0.002, 0.0054),
            loose,
        )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = idle * sin(2 * p)
    inspect = beat("Idle", 0.212, 0.387, 0.524, 0.757)
    check = beat("Idle", 0.423, 0.574, 0.612, 0.829)
    gather = beat("Attack", 0, 0.306, 0.365, 0.518)
    lift = beat("Attack", 0.167, 0.369, 0.417, 0.586)
    drive = beat("Attack", 0.384, 0.52, 0.529, 0.813)
    recoil = beat("Attack", 0.539, 0.726, 0.771, 0.981)
    stun = beat("Hit", 0, 0.192, 0.241, 0.692)
    catch = beat("Hit", 0.194, 0.523, 0.547, 1)
    salute = beat("Victory", 0.091, 0.302, 0.368, 0.576)
    present = beat("Victory", 0.336, 0.71)
    scan = beat("Victory", 0.627, 0.894)
    buckle = beat("Yield", 0, 0.192, 0.238, 0.486)
    sink = beat("Yield", 0.11, 0.799)
    bow = beat("Yield", 0.486, 0.941)
    shift = pt(
        0.019 * stride + 0.043 * gather - 0.019 * drive + 0.036 * stun - 0.057 * sink,
        -0.038 * gather
        + 0.234 * drive
        - 0.026 * recoil
        - 0.066 * stun
        + 0.032 * catch
        + 0.029 * present
        + 0.065 * sink,
        -0.006 * breath
        - 0.028 * stride**2
        - 0.052 * gather
        - 0.093 * drive
        - 0.019 * recoil
        - 0.056 * stun
        - 0.046 * catch
        - 0.024 * salute
        - 0.048 * buckle
        - 0.156 * sink,
    )
    key("Root", Q(), shift)
    lean = (
        0.013 * breath
        + 0.048 * inspect
        + 0.054 * walk
        - 0.111 * gather
        + 0.241 * drive
        - 0.023 * recoil
        - 0.201 * stun
        + 0.125 * catch
        + 0.049 * salute
        - 0.065 * present
        + 0.06 * buckle
        + 0.226 * sink
        + 0.149 * bow
    )
    spine = (
        Q(
            Z,
            0.094 * stride
            - 0.139 * check
            - 0.303 * gather
            + 0.026 * drive
            + 0.145 * recoil
            + 0.199 * stun
            + 0.218 * salute
            - 0.154 * present
            - 0.174 * sink,
        )
        @ Q(X, lean)
        @ Q(
            Y,
            0.051 * stride
            - 0.022 * breath
            + 0.114 * gather
            - 0.157 * stun
            - 0.106 * buckle
            - 0.124 * bow,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.281 * inspect
            + 0.204 * check
            - 0.055 * stride
            + 0.079 * gather
            - 0.247 * drive
            - 0.171 * stun
            - 0.219 * catch
            - 0.393 * salute
            + 0.294 * scan
            - 0.237 * bow,
        )
        @ Q(
            X,
            0.024 * breath
            + 0.426 * inspect
            - 0.029 * stride
            + 0.071 * gather
            - 0.215 * drive
            + 0.131 * recoil
            - 0.17 * stun
            + 0.374 * catch
            + 0.232 * salute
            - 0.136 * present
            + 0.164 * buckle
            + 0.353 * bow,
        ),
    )
    key(
        "Brush",
        Q(
            X,
            0.186 * stride
            + 0.069 * inspect
            + 0.309 * drive
            - 0.287 * recoil
            + 0.185 * stun
            - 0.116 * present
            + 0.223 * bow,
        )
        @ Q(Y, 0.086 * breath + 0.114 * gather - 0.126 * drive + 0.219 * sink),
    )
    key(
        "Brushing straw",
        Q(
            X,
            -0.242 * walk * cos(p)
            + 0.031 * breath
            + 0.198 * recoil
            - 0.253 * drive
            + 0.188 * catch
            - 0.194 * salute
            + 0.193 * buckle,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.141 * stride
            + 0.042 * breath
            - 0.133 * drive
            + 0.185 * recoil
            - 0.109 * stun
            - 0.159 * present
            - 0.106 * sink,
        ),
    )
    key(
        "Scarf",
        Q(
            X,
            -0.074 * breath
            - 0.223 * stride
            - 0.151 * gather
            - 0.346 * drive
            + 0.177 * stun
            + 0.036 * present
            - 0.221 * bow,
        ),
    )
    key(
        "Hand towel",
        Q(
            X,
            0.099 * stride
            + 0.058 * walk
            + 0.079 * drive
            + 0.063 * catch
            + 0.062 * salute
            + 0.063 * sink,
        )
        @ Q(
            Y,
            0.021 * breath
            + 0.095 * gather
            + 0.091 * recoil
            + 0.097 * stun
            - 0.104 * present
            + 0.084 * sink,
        ),
    )
    for j in range(5):
        a = tau * (0.393 + 0.115 * j)
        flare = (
            0.023 * breath
            + 0.069 * walk
            + 0.086 * stride * sin(a)
            + 0.062 * gather
            + 0.121 * drive
            + 0.074 * recoil
            + 0.041 * catch
            + 0.067 * present
            + 0.106 * sink
        )
        key(
            f"Rear drape.{j}",
            Q(pt(sin(a), -cos(a), 0), -flare)
            @ Q(
                Z,
                0.076 * stride
                - 0.055 * gather
                + 0.061 * recoil
                + 0.086 * stun
                - 0.034 * present
                + 0.062 * sink,
            ),
        )
    plant = beat("Attack", 0.283, 0.49, 0.638, 0.894)
    step = beat("Attack", 0.272, 0.37, 0.37, 0.491) + beat(
        "Attack", 0.637, 0.728, 0.728, 0.895
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(-0.024 * plant, 0.277 * plant, 0.069 * step) if s == "-1" else V())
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
    # Both palms stay locked to the box. Reconstruct each elbow from
    # its upper and lower arm lengths and a laterally splayed pole.
    offset = pt(
        -0.032 * stride
        - 0.04 * check
        - 0.052 * gather
        - 0.045 * drive
        + 0.036 * recoil
        + 0.047 * stun
        - 0.028 * salute
        + 0.013 * present
        - 0.046 * sink,
        0.016 * breath
        + 0.074 * inspect
        + 0.019 * walk
        - 0.054 * gather
        + 0.201 * drive
        + 0.029 * recoil
        - 0.035 * stun
        + 0.066 * catch
        + 0.031 * salute
        + 0.121 * present
        + 0.084 * sink,
        0.012 * breath
        + 0.062 * inspect
        + 0.018 * stride**2
        + 0.121 * gather
        + 0.116 * lift
        + 0.139 * drive
        - 0.023 * recoil
        + 0.108 * stun
        - 0.083 * catch
        + 0.162 * salute
        + 0.243 * present
        + 0.116 * buckle
        - 0.085 * sink
        + 0.073 * bow,
    )
    swing = (
        Q(
            Z,
            -0.081 * stride
            - 0.094 * inspect
            + 0.124 * check
            - 0.111 * lift
            + 0.033 * recoil
            - 0.144 * stun
            + 0.119 * salute
            + 0.117 * scan
            - 0.095 * sink,
        )
        @ Q(
            X,
            -lean
            + 0.032 * breath
            + 0.103 * inspect
            - 0.019 * walk
            - 0.105 * lift
            + 0.041 * drive
            + 0.122 * recoil
            + 0.193 * stun
            - 0.093 * catch
            + 0.135 * present
            + 0.104 * bow,
        )
        @ Q(
            Y,
            -0.046 * stride
            + 0.063 * check
            - 0.06 * gather
            + 0.09 * stun
            - 0.072 * salute
            + 0.071 * bow,
        )
    )
    for s, (a, e, w, h) in arms.items():
        target = center + offset + swing @ (w - center)
        assert (target - a).length <= (e - a).length + (w - e).length, (
            name,
            t,
            s,
            (target - a).length,
            (e - a).length + (w - e).length,
        )
        axis = (target - a).normalized()
        distance = (target - a).length
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(0.584 * int(s), -0.443, -1.04)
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
            key(
                d + "." + s,
                Q(
                    X,
                    0.028 * breath
                    + 0.019 * stride
                    + 0.056 * inspect
                    + 0.069 * gather
                    + 0.052 * drive
                    - 0.041 * stun
                    + 0.048 * present
                    - 0.039 * bow,
                ),
            )
        key(
            "Thumb." + s,
            Q(
                Y,
                0.096 * check
                - 0.074 * gather
                + 0.109 * recoil
                - 0.081 * stun
                + 0.089 * salute
                + 0.069 * bow,
            ),
        )
    key("Implement")


bake(rig, (106, 34, 50, 20, 68, 54), pose)
