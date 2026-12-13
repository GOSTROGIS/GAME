"""Keir Cobb, Cinderward ember porter. Build a strapped insulated pannier, mitts and clogs."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 38733
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Ember porter")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(2143)
front = paint("Cinderward", folder / "march-concepts/keir_cobb.webp")
rear = paint("Pannier", folder / "march-back-paintings/keir_cobb-rear.webp")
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


red = material("Sienna", (0.219, 0.033, 0.019))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
moss = reed[1]
hip = pt(-0.01, 0, 0.956)
pivot = pt(0.008, 0.062, 1.722)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683
grey = [
    material("Pewter grey" + str(j), (0.113 * k, 0.096 * k, 0.093 * k))
    for j, k in enumerate([0.441, 1, 1.672, 2.542])
]

arms = {
    str(s): (
        pt(0.226 * s, 0.014, 1.461),
        pt(0.359 * s, 0.066, 1.176),
        pt(0.226 * s, 0.283, 1.318),
        pt(0.161 * s, 0.271, 1.364),
    )
    for s in (-1, 1)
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

        p = h + pt(-sign * 0.034, 0.006, 0.029 - 0.022 * j)
        place(d + "." + s, p, p + pt(0.015 * sign, -0.044, -0.007), "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(0.035 * sign, -0.028, 0.024),
        h + pt(-0.009 * sign, -0.021, 0.062),
        "Hand." + s,
    )
    top = hip + X * 0.113 * sign
    foot = pt(sign * 0.186, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)

bones.remove(bones["Implement"])
place("Pack", pt(0, -0.209, 1.504), pt(0, -0.367, 0.973), "Spine")
for j in range(5):
    a = (j - 2) * 1.104
    p = pt(0.248 * sin(a), -0.192 * cos(a), 1.115)
    place(f"Rear drape.{j}", p, p - Z * 0.337, "Spine")
place("Rope", pt(-0.331, -0.415, 1.495), pt(-0.331, -0.415, 1.065), "Pack")
place("Scarf", pt(-0.074, 0.191, 1.537), pt(-0.127, 0.214, 1.261), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "keir_cobb",
    rig,
    brush,
    front,
    pivot,
    -0.444,
    0.354,
    2.219,
    False,
    0.524,
    0.00571,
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


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (331 + 18 * u, 28 - 4 * v))
skull = pt(0.006, 0.041, 1.738)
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
    # The painted far ear is occluded. Continue the sideburn through
    # the temple recess to soften the turn into the inferred profile.
    ear = skull + pt(0.101 * s, -0.004 + 0.008 * s, -0.004)
    for j in range(31):
        p = ear + pt(-0.017 * s, 0.035 - 0.047 * j / 30, 0.062)
        q = ear + pt(
            -0.028 * s, 0.043 - 0.026 * j / 30, -0.034 - 0.019 * cos(j * 0.369)
        )

        def sideburn(t):
            return p.lerp(q, t) + pt(
                s * (0.007 * sin(t * pi) + 0.004 * cos(12 * t + j)),
                0.009 * sin(t * 8 + j * 0.42),
                0.004 * cos(t * 11 + j),
            )

        tube(
            sideburn,
            lambda t: 0.0041 - 0.0025 * t,
            rng.choice(wisps if j % 6 else grey[:2]),
            14,
        )

    oval(ear, 0.012 * X, 0.016 * Y, 0.026 * Z, skin)
    ring(ear + toward * 0.011, 0.011 * X, 0.022 * Z, 0.0033, skin)
    oval(ear + toward * 0.017, 0.009 * X, 0.004 * Y, 0.014 * Z, shadow)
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
        q = pt(0.006 + 0.052 * s, 0.067, 1.668 + 0.033 * (1 - j / 54))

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
                s * 0.00081 * j * t,
                0.005 + 0.006 * sin(pi * t) + 0.002 * sin(6 * t + j),
                0.0021 * sin(j + 4 * t) - 0.00034 * j - 0.012 * t**3,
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
            -0.051 * t,
        ),
        lambda t: 0.0032 * (1 - t) + 0.00056,
        rng.choice(grey if j % 4 else wisps),
        9,
    )


# Individual rolling waves, broken silhouette and salt at the temples.
def crown(u, v):
    a = tau * u
    b = (1.809 - 0.876 * cos(a) + 0.026 * cos(a * 3)) * v
    return skull + pt(
        0.108 * sin(a + 0.016) * sin(b),
        0.112 * cos(a + 0.016) * sin(b) - 0.013,
        0.126 * cos(b),
    )


brush.grid("Coils", crown, 52, 26, wisps[0])
for s in (-1, 1):
    for j in range(27):
        u = j / 26
        p = crown(s * 0.226, 0.65)
        q = skull + pt(
            s * (0.101 + 0.009 * sin(16 * u)),
            -0.036 - 0.009 * s + 0.065 * (u - 0.5),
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
    height = rng.uniform(0.008, 0.023)

    def lock(t):
        a = t * 9 + phase
        p = crown(u + 0.057 * sin(5 * t + phase) + 0.029 * cos(a), 0.046 + 0.935 * t)
        n = (p - skull).normalized()
        return (
            p
            + n * (0.011 + 0.01 * sin(a) + 0.006 * cos(a * 2))
            + pt(
                0.006 * cos(3 * a), 0.006 * sin(2 * a), height * sin(6 * t + phase) * t
            )
        )

    tube(
        lock,
        lambda t: (0.0016 if j > 91 else 0.0051) * (0.61 + 0.58 * sin(pi * t)),
        rng.choice(wisps if j % 7 else grey[:2]),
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
    lambda t, v: (325 + 8 * sin(tau * v), 70 - 12 * t),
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
    lambda u, v: (385 + 7 * cos(tau * u), 202 - 24 * v),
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


# Felt coat. Overlap the seams at the hips so each tail can swing separately.
for j in range(5):

    def coat(u, v):
        a = (j - 2) * 1.104 + (u - 0.5) * 1.186
        r = 0.24 + 0.074 * v + 0.009 * cos(16 * a - 5 * v) + 0.005 * sin(27 * a + 7 * v)
        return pt(
            (r + 0.003 * j) * sin(a),
            -0.862 * r * cos(a),
            1.173 - 0.361 * v + (0.008 * sin(33 * a) + 0.023 * j / 4) * v,
        )

    brush.bone = "Rear drape." + str(j)
    patch("Swing hem", coat, 33, 21, front, lambda u, v: (284 + 65 * u, 275 + 60 * v))
    tube(lambda u: coat(u, 0.96), 0.0038, reed[1], 24)
    tufts(lambda u: coat(u, 1), 29, 0.0023, reed[:4])
    repair(lambda v: coat(0.992, v), 12, X, reed[3])
brush.bone = "Spine"
for s in (-1, 1):

    def lapel(u, v):
        a = s * (0.19 + 2.84 * u + 0.14 * sin(v * pi))
        z, w, d = at(
            v,
            [
                (1.11, 0.246, 0.224),
                (1.331, 0.244, 0.207),
                (1.48, 0.241, 0.153),
                (1.54, 0.143, 0.094),
            ],
        )
        r = 0.009 * sin(19 * a + 5 * v) + 0.006 * cos(9 * a - 5 * v)
        return pt((w + r) * sin(a), (d + r) * cos(a) + v * 0.021, z)

    patch("Felt", lapel, 43, 25, rear, lambda u, v: (254 + 32 * u, 320 - 75 * v))
    repair(lambda v: lapel(0.015, v), 14, X, reed[3])
    tube(lambda u: lapel(u, 0), 0.006, oak, 33)
# Wind the neck warmer in three nested strips, with one frayed red end.
for i in range(3):

    def cowl(u, v):
        a = tau * u
        r = 0.201 - 0.025 * i + 0.011 * sin(v * pi) + 0.006 * cos(11 * a + 8 * v)
        return pt(
            r * cos(a),
            0.854 * r * sin(a) + 0.032,
            1.464
            + 0.048 * i
            + 0.069 * v
            + 0.021 * cos(a + 0.817 * i)
            + 0.009 * sin(5 * a + 5 * v),
        )

    patch(
        "Cinder scarf",
        cowl,
        62,
        16,
        front,
        lambda u, v: (319 + 18 * cos(tau * u), 92 + 13 * v),
    )
    tube(lambda u: cowl(u, 0.82), 0.005, reed[1], 52)
    # Tuck the upper edge under the chin and close the fold into the next layer.
    patch(
        "Tuck",
        lambda u, v: cowl(u, 1).lerp(
            pt(0.064 * cos(tau * u), 0.036 + 0.064 * sin(tau * u), 1.581), v
        )
        + Z * 0.014 * sin(v * pi),
        56,
        8,
        front,
        lambda u, v: (322 + 17 * cos(tau * u), 92 + 12 * v),
    )
brush.bone = "Scarf"


def end(u, v):
    return pt(
        -0.018 - 0.094 * u + 0.064 * v,
        0.218 + 0.047 * v + 0.012 * sin(20 * u + 8 * v),
        1.546 - 0.308 * v + 0.031 * u,
    )


patch("Fold", end, 21, 22, front, lambda u, v: (318 + 21 * u, 94 + 14 * v))
tufts(lambda u: end(u, 1), 29, 0.0025, [red, reed[0], oak])
brush.bone = "Root"


def waist(u, v):
    a = tau * u
    r = 0.216 + 0.024 * v + 0.012 * sin(11 * a + v)
    return pt(
        r * cos(a), 0.852 * r * sin(a), 1.144 - 0.246 * v + 0.019 * sin(a * 7 + v)
    )


patch(
    "Jerkin", waist, 72, 19, front, lambda u, v: (394 + 13 * cos(tau * u), 268 + 68 * v)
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
        lambda u, v: (386 + 17 * sin(tau * u), 213 + 13 * v),
    )
    tube(lambda t: belt(t, 0.941), 0.0042, reed[3], 52)
ring(pt(-0.022, 0.216, 1.173), X * 0.031, Z * 0.024, 0.0046, tin)
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.092 * X, 0.096 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.128 + 0.013 * v + 0.012 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (272 + 23 * sin(tau * u), 481 - 92 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # both in his long uphill step and when the pack brings him low.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.028 * cos(a), 0.028 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (275 + 19 * sin(tau * u), 479 - 31 * v),
    )
    for i in (0.057, 0.224):
        tube(lambda u: tucked(u, i), 0.0041, reed[2], 35)
    patch(
        "Seat",
        lambda u, v: trousers(u, 1).lerp(a + Z * 0.055, v),
        38,
        9,
        rear,
        lambda u, v: (273 + 23 * sin(tau * u), 433 - 33 * v),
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
        lambda u, v: (241 + 11 * sin(u * tau), 552 - 80 * v),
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
            lambda u, v: (241 + 11 * cos(tau * u), 521 + 11 * v),
        )
    brush.bone = "Foot." + s

    # Carve the upturned wooden toe and a recessed arch between toe and heel.
    sole = h - Z * h.z

    def clog(u, v):
        a = u * tau
        z, w, d, c = at(
            v,
            [
                (0, 0.078, 0.157, 0.068),
                (0.031, 0.084, 0.164, 0.067),
                (0.089, 0.082, 0.161, 0.067),
                (0.116, 0.078, 0.106, 0.028),
                (0.131, 0.068, 0.074, 0),
                (0.129, 0.049, 0.061, 0),
            ],
        )
        y = c + d * sin(a)
        return sole + pt(
            w * cos(a) + 0.127 * int(s) * y,
            y,
            z
            + 0.037 * smooth((y - 0.165) / 0.073)
            + 0.029 * exp(-(((y - 0.042) / 0.036) ** 2)) * (1 - v) ** 4,
        )

    patch(
        "Hollowed alder",
        clog,
        56,
        26,
        front,
        lambda u, v: (244 + 31 * cos(tau * u), 611 - 19 * v),
    )
    for v in [0.173, 0.811, 0.919]:
        tube(lambda u: clog(u, v), 0.004, oak if v < 0.9 else straw, 52)
    for j in [-1, 1]:
        bead(clog(0.25 + 0.235 * j, 0.633), 0.007, iron)
    for d in [-0.029, 0.138]:
        oval(
            sole + pt(d * 0.127 * int(s), d, 0.014),
            X * 0.064,
            Y * (0.048 if d < 0 else 0.079),
            Z * 0.014,
            reed[1],
            20,
        )
hide = material("Glazed oxblood", (0.142, 0.027, 0.018))
wear = material("Abraded hide", (0.289, 0.092, 0.056))
welt = material("Welt", (0.071, 0.015, 0.009))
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
        rear,
        lambda u, v: (256 + 19 * sin(v * tau), 145 + 69 * u),
    )
    oval(a, 0.089 * X, 0.089 * Y, 0.074 * Z, moss)

    patch(
        "Sleeve head",
        lambda t, v: sleeve(0, v).lerp(a + Z * 0.058, t) + Z * 0.012 * sin(t * pi),
        11,
        39,
        rear,
        lambda t, v: (258 + 12 * sin(tau * v), 145 + 21 * t),
    )
    repair(
        lambda u: sleeve(0.097 + 0.738 * u, 0.477 if sign == 1 else 0.02),
        13,
        Y,
        reed[3],
    )
    for i in range(3):
        tube(
            lambda t: sleeve(
                0.019 + 0.929 * t, 0.216 + i * 0.196 + 0.009 * cos(t * 13)
            ),
            0.0019,
            reed[1],
        )
    brush.bone = "Forearm." + s
    oval(e, 0.087 * X, 0.087 * Y, 0.084 * Z, reed[2], 20)
    rolled = arc(
        e - Z * 0.036,
        e.lerp(w, 0.54),
        lambda t, v: 0.083
        + 0.017 * sin(pi * t)
        + 0.007 * sin(5 * tau * v + 7 * t)
        + 0.009 * sin(15 * t),
        X,
    )
    patch(
        "Turned cuff",
        rolled,
        22,
        34,
        front,
        lambda u, v: (262 + 8 * cos(v * tau), 204 - 24 * u),
    )
    for u in (0.57, 0.832, 0.99):
        tube(lambda v: rolled(u, v), 0.007, reed[3], 32)
    glove = arc(
        e.lerp(w, 0.357),
        w,
        lambda u, v: 0.079
        - 0.032 * u
        + 0.006 * sin(6 * tau * v + 5 * u)
        + 0.006 * cos(13 * u),
        Z,
    )
    patch(
        "Kiln leather",
        glove,
        21,
        26,
        front,
        lambda u, v: (294 + 23 * u, 189 + 13 * cos(tau * v)),
    )
    for u in (0.081, 0.891, 0.949):
        tube(lambda v: glove(u, v), 0.004, red, 32)
    repair(lambda u: glove(u, 0.188), 9, Z, reed[3])
    brush.bone = "Hand." + s
    oval(w, 0.049 * X, 0.047 * Y, 0.046 * Z, hide, 20)
    # Bend one quilted leather shell around the loaded strap. The curled
    # side narrows through the gap between palm and chest.
    brush.bone = "Liner." + s
    rows = [
        (0.072, 0.009, -0.048, 0.041, 0.035),
        (0.059, 0.019, -0.033, 0.042, 0.042),
        (0.041, 0.027, -0.013, 0.035, 0.052),
        (0.019, 0.032, -0.003, 0.029, 0.055),
        (-0.009, 0.031, 0.002, 0.027, 0.054),
        (-0.032, 0.024, 0.003, 0.023, 0.053),
        (-0.047, 0.008, 0.001, 0.019, 0.052),
        (-0.049, -0.014, -0.001, 0.017, 0.051),
        (-0.037, -0.033, -0.003, 0.016, 0.05),
        (-0.015, -0.038, -0.006, 0.015, 0.048),
        (0.007, -0.037, -0.009, 0.013, 0.043),
        (0.019, -0.036, -0.011, 0.001, 0.03),
    ]

    def bend(t):
        x = max(0, min(1, t)) * (len(rows) - 1)
        k = min(int(x), len(rows) - 2)
        f = x - k
        return tuple(
            0.5
            * (
                2 * b
                + (-a + c) * f
                + (2 * a - 5 * b + 4 * c - d) * f * f
                + (-a + 3 * b - 3 * c + d) * f**3
            )
            for a, b, c, d in zip(
                rows[max(0, k - 1)],
                rows[k],
                rows[k + 1],
                rows[min(k + 2, len(rows) - 1)],
            )
        )

    def mitt(t, v):
        x, y, z, r, hgt = bend(t)
        pr = bend(t - 0.001)
        nx = bend(t + 0.001)
        normal = pt((nx[1] - pr[1]) * sign, pr[0] - nx[0], 0).normalized()
        p = tau * v * sign

        def flat(a):
            return abs(a) ** 0.69 * (1 if a >= 0 else -1)

        ripple = (
            0.0014 * sin(6 * p + 17 * t)
            + 0.00084 * sin(37 * t - 4 * p)
            + 0.0015 * sin(flat(sin(p)) * 12.57) * smooth((t - 0.19) / 0.27)
        )
        return (
            h
            + pt(sign * x, y, z + hgt * flat(sin(p)))
            + normal * ((r + ripple) * flat(cos(p)))
        )

    patch(
        "Kiln mitt",
        lambda t, v: mitt(t, 1 - v),
        56,
        40,
        front,
        lambda t, v: (316 + 29 * t, 162 + 13 * sin(tau * v * sign)),
    )
    for edge in (-1, 1):

        def seam(t):
            return mitt(t, edge * sign * 0.195)

        tube(seam, 0.0027, welt, 43)
        for k in range(14):
            tube(
                lambda t: mitt(
                    (k + 0.22 + 0.49 * t) / 14, edge * sign * (0.172 + 0.041 * t)
                )
                + Z * edge * 0.0018 * sin(t * pi),
                0.00119,
                wear,
                6,
            )
    for j in range(3):

        def fold(t):
            return mitt(
                0.293 + 0.42 * t, sign * ((j - 1) * 0.057 + 0.014 * sin(4 * t + j))
            )

        tube(fold, lambda t: 0.00138 * sin(t * pi), welt, 24)
    # Scuffs and repairs sit on the knuckles and heel, away from the palm.
    for i in range(21):
        u = 0.137 + 0.368 * abs(sin(2.75 * i))
        v = 0.131 * cos(i * 2.93)
        tube(
            lambda t: mitt(
                u + 0.021 * t, sign * (v + 0.013 * t + 0.004 * sin(7 * t + i))
            ),
            lambda t: 0.00159 * sin(t * pi),
            wear,
            6,
        )
    tube(
        lambda t: mitt(0.192 + 0.027 * sin(pi * t), sign * (-0.135 + 0.27 * t)),
        0.0031,
        welt,
        27,
    )
    for j in range(8):
        tube(
            lambda t: mitt(0.152 + 0.108 * t, sign * (-0.121 + 0.033 * j + 0.009 * t))
            + toward * 0.0017 * sin(pi * t),
            0.00145,
            wear,
            9,
        )
    brush.bone = "Thumb." + s

    def thumb(t):
        return h + pt(
            sign * (0.052 - 0.057 * t + 0.011 * sin(t * pi)),
            -0.004 - 0.017 * sin(2.42 * t),
            -0.019 + 0.064 * sin(t * 1.89),
        )

    tube(thumb, lambda t: 0.026 - 0.008 * t, hide, 26)
    bead(thumb(0), 0.026, hide)
    oval(thumb(1), X * 0.019, Y * 0.017, Z * 0.017, hide, 16)
    tube(
        lambda t: thumb(t) + pt(sign * 0.003, 0.003, 0.023 - 0.006 * t),
        0.0022,
        wear,
        16,
    )
# A broad carrying harness over each shoulder. Grip the near upright
# between the padded palm and the curled ends of the four fingers.
brush.bone = "Spine"


def buckle(p, x, y):
    tube(
        lambda t: p + x * soft(cos(t * tau), 0.366) + y * soft(sin(t * tau), 0.366),
        0.0047,
        brass,
        36,
    )
    tube(lambda t: p + x * (t * 2 - 1), 0.0036, iron)


def soft(x, k=0.148):
    return abs(x) ** k * (1 if x >= 0 else -1)


for s in (-1, 1):
    path = [
        (0.192, -0.277, 1.486),
        (0.183, -0.144, 1.532),
        (0.174, -0.029, 1.561),
        (0.171, 0.073, 1.547),
        (0.161, 0.166, 1.491),
        (0.161, 0.264, 1.383),
        (0.164, 0.251, 1.313),
        (0.194, 0.199, 1.253),
        (0.254, 0.121, 1.171),
        (0.26, -0.022, 1.115),
        (0.251, -0.185, 1.084),
        (0.244, -0.267, 1.132),
    ]

    def sling(t, v):
        a, b, c = at(t, path)
        angle = smooth((t - 0.526) / 0.162) * pi / 2
        tension = exp(-(((t - 0.479) / 0.074) ** 2))
        return pt(
            s * (a + (0.032 - 0.012 * tension) * cos(angle) * (2 * v - 1)),
            b + 0.006 * tension * cos(tau * v),
            c + 0.032 * sin(angle) * (2 * v - 1),
        )

    patch(
        "Oiled hide",
        sling,
        55,
        7,
        front,
        lambda t, v: (278 + 9 * v, 262 + 12 * sin(9 * t)),
    )
    for v in (0, 1):
        tube(lambda t: sling(t, v), 0.005, straw, 55)
    for v in (0.14, 0.86):
        tube(lambda t: sling(t, v), 0.0018, reed[2], 55)
    for edge in (0.08, 0.92):
        for k in range(15):
            tube(
                lambda u: sling(0.351 + 0.015 * (k + 0.58 * u), edge) + toward * 0.0028,
                0.0013,
                straw,
                5,
            )
    buckle(sling(0.337, 0.5) + toward * 0.006, 0.034 * X, pt(0, 0.022, -0.025))
    buckle(sling(0.754, 0.5) + X * s * 0.008, 0.034 * Z, 0.032 * Y)
    for i in range(6):
        bead(sling(0.213 + i * 0.019, 0.5) + Z * 0.003, 0.0042, iron)
# Box pannier, six upholstered faces with rust red reinforcements.
brush.bone = "Pack"
origin = pt(0, -0.409, 1.261)
W, D, H = 0.305, 0.202, 0.306


def leather(name, fn, m, xy):
    patch(name, fn, 29, 29, m, lambda u, v: (xy[0] + xy[2] * u, xy[1] + xy[3] * v))


for s in (-1, 1):
    for side in range(3):
        x, y, n = [
            (X * W, Z * H, Y * s * D),
            (Y * D, Z * H, X * s * W),
            (X * W, Y * D, Z * s * H),
        ][side]

        def panel(u, v):
            a, b = u * 2 - 1, v * 2 - 1
            puff = 0.091 * (1 - a * a) * (1 - b * b) + 0.006 * cos(
                23 * a + 8 * b
            ) * sin(17 * b) * (1 - abs(a * b))
            return origin + x * a + y * b + n * (1 + puff)

        leather("Insulated lining", panel, rear, (434, 263, 48, -109))
        for j in (0, 1):

            def guard(u, v):
                return panel(u, j + (0.192 * v if not j else -0.167 * v)) + n * 0.024

            leather("Oxide bands", guard, rear, (441, 142, 38, -21))
            tube(lambda u: guard(u, 1), 0.006, reed[1], 31)
            for k in range(8):
                bead(guard((k + 0.5) / 8, 0.795), 0.005, iron)
        for v in (0, 1):
            tube(lambda u: panel(u, v), 0.011, oak, 24)
            tube(lambda u: panel(v, u), 0.011, oak, 24)
        if side == 2:
            continue
        for pos in ([0.051, 0.282, 0.723, 0.949] if side == 0 else [0.239, 0.761]):

            def strap(u, v):
                return panel(pos + (u - 0.5) * 0.04, v) + n * 0.062

            brush.grid("Girth", strap, 6, 29, reed[1])
            for u in (0, 1):
                tube(lambda v: strap(u, v), 0.0043, oak, 27)
            for v in ([0.144, 0.553, 0.771] if 0.1 < pos < 0.9 else [0.557]):
                buckle(strap(0.5, v) + n * 0.027, x.normalized() * 0.019, Z * 0.023)
            for j in range(10):
                bead(strap(0.5, 0.061 + 0.095 * j) + n * 0.017, 0.0036, iron)

        def stay(u, v):
            return panel(u, 0.547 + 0.033 * v) + n * 0.041

        brush.grid("Brace", stay, 37, 5, oak)
        for j in range(13):
            bead(stay((j + 0.5) / 13, 0.5), 0.004, brass)
        if side == 0:
            for u in (0.282, 0.723):
                if s == 1:
                    tube(
                        lambda t: panel(u, 1).lerp(panel(u, 1) - n * 2, t)
                        + Z * (0.01 + 0.024 * sin(t * pi)),
                        0.014,
                        oak,
                        28,
                    )
                tube(
                    lambda t: panel(u, 0.131)
                    + pt(0.013 * sin(4 * t), -0.021 * s * t, -0.154 * t)
                    + n * 0.071,
                    0.011,
                    reed[1],
                )
for s in (-1, 1):
    p = origin + pt(s * 0.121, 0, 0.344)
    ring(p, 0.029 * X, 0.028 * Z, 0.007, iron)
    tube(
        lambda t: p + Z * 0.026 + pt(-s * 0.121 * t, 0, 0.029 * sin(t * pi * 0.5)),
        0.017,
        oak,
    )
    for i in range(7):
        ring(
            p + Z * 0.026 + pt(-s * 0.121 * i / 7, 0, 0.029 * sin(i * pi / 14)),
            0.017 * Y,
            0.017 * Z,
            0.0021,
            straw,
            12,
        )
# A reeled braided line is suspended freely on the left side.
brush.bone = "Rope"
for j in range(3):
    for k in range(3):

        def rope(t):
            a = t * tau
            b = 36 * a + tau * k / 3
            return origin + pt(
                -0.348 - 0.017 * j + 0.006 * cos(b),
                0.021 * j + (0.083 - 0.006 * j + 0.006 * sin(b)) * sin(a + 0.133 * j),
                0.042 + (0.208 - 0.024 * j + 0.006 * sin(b)) * cos(a),
            )

        tube(rope, 0.0058, reed[2 + k], 158)
for j in range(4):
    ring(
        origin + pt(-0.369, 0.017, 0.039 + 0.011 * j),
        0.042 * X,
        0.129 * Y,
        0.006,
        oak,
        30,
    )
tube(
    lambda t: origin + pt(-0.356 + 0.054 * t, -0.009, 0.236 + 0.026 * sin(pi * t)),
    0.014,
    reed[3],
)
finish(body, rig, None)
# Transfer the padded finger pocket continuously to the four finger joints.
for s, (_, _, _, h) in arms.items():
    liner = body.vertex_groups["Liner." + s]
    groups = [
        body.vertex_groups.get(d + "." + s) or body.vertex_groups.new(name=d + "." + s)
        for d in digits
    ]
    hand = body.vertex_groups["Hand." + s]
    for vertex in body.data.vertices:
        if not any(g.group == liner.index for g in vertex.groups):
            continue
        x, y, z = vertex.co - h
        weight = smooth((0.03 - int(s) * x + 0.34 * y) / 0.065)
        f = min(3, max(0, (0.035 - z) / 0.024))
        if weight < 1:
            hand.add([vertex.index], 1 - weight, "REPLACE")
        for j, group in enumerate(groups):
            w = weight * max(0, 1 - abs(f - j))
            if w > 0:
                group.add([vertex.index], w, "REPLACE")
    body.vertex_groups.remove(liner)


def pose(name, t, p, key, beat):
    # Listen uphill and regrip. Walk with the weight over the supporting clog.
    walk = float(name == "Move")
    stride = walk * sin(p)
    bounce = walk * sin(p) ** 2
    breath = float(name == "Idle") * sin(p * 2)
    look = beat("Idle", 0.091, 0.356, 0.402, 0.71)
    tug = beat("Idle", 0.291, 0.414, 0.446, 0.536) + 0.55 * beat(
        "Idle", 0.447, 0.564, 0.591, 0.799
    )
    # Unhook the right hand, dip low, then step through behind it.
    gather = beat("Attack", 0, 0.262, 0.313, 0.478)
    reach = beat("Attack", 0.036, 0.137, 0.298, 0.449)
    drive = beat("Attack", 0.316, 0.50, 0.501, 0.774)
    recoil = beat("Attack", 0.526, 0.674, 0.716, 0.942)
    plant = beat("Attack", 0.214, 0.44, 0.651, 0.94)
    step = beat("Attack", 0.214, 0.328, 0.335, 0.44) + beat(
        "Attack", 0.651, 0.804, 0.819, 0.94
    )
    hurt = beat("Hit", 0, 0.169, 0.219, 0.541)
    guard = beat("Hit", 0.129, 0.404, 0.523, 1)
    # Offer both mitts across the warm air and rub them together.
    share = beat("Victory", 0.039, 0.341, 0.739, 0.956)
    rub = share * sin(5 * p)
    nod = beat("Victory", 0.573, 0.691, 0.741, 0.912)
    rest = beat("Victory", 0.68, 0.93)
    release = beat("Yield", 0.021, 0.263)
    slip = beat("Yield", 0.175, 0.459)
    sink = beat("Yield", 0.302, 0.838)
    bow = beat("Yield", 0.623, 0.986)
    shift = pt(
        0.045 * stride
        + 0.012 * look
        + 0.063 * gather
        - 0.098 * drive
        - 0.044 * plant
        + 0.042 * hurt
        - 0.048 * slip,
        0.012 * bounce
        - 0.046 * gather
        + 0.178 * drive
        + 0.074 * plant
        - 0.065 * hurt
        + 0.042 * share
        - 0.094 * sink,
        0.008 * breath
        - 0.042 * bounce
        - 0.089 * gather
        - 0.062 * drive
        - 0.024 * plant
        - 0.044 * recoil
        - 0.092 * guard
        - 0.043 * share
        - 0.283 * sink
        - 0.058 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.081 * stride
        + 0.169 * look
        - 0.064 * tug
        - 0.427 * gather
        + 0.357 * drive
        + 0.117 * recoil
        - 0.213 * hurt
        + 0.105 * guard
        + 0.099 * share
        + 0.057 * rub
        - 0.143 * slip
    )
    pitch = (
        0.026 * breath
        + 0.029 * bounce
        - 0.044 * look
        + 0.07 * tug
        + 0.143 * gather
        + 0.313 * drive
        + 0.114 * recoil
        - 0.206 * hurt
        + 0.238 * guard
        + 0.133 * share
        - 0.092 * slip
        + 0.431 * sink
        + 0.211 * bow
    )
    lean = (
        0.077 * stride
        + 0.037 * look
        + 0.192 * gather
        - 0.102 * drive
        - 0.097 * recoil
        + 0.25 * hurt
        + 0.113 * guard
        - 0.042 * share
        - 0.103 * slip
        + 0.063 * bow
    )
    key("Spine", Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean))
    key(
        "Head",
        Q(Z, -0.76 * yaw + 0.224 * look - 0.072 * share - 0.122 * bow)
        @ Q(
            X,
            -0.68 * pitch
            - 0.084 * look
            + 0.084 * gather
            + 0.133 * guard
            + 0.088 * share
            + 0.133 * nod
            + 0.188 * rest
            + 0.221 * bow
            + 0.025 * breath,
        )
        @ Q(Y, -lean * 0.681 - 0.063 * tug + 0.166 * hurt),
    )
    key("Pack")
    key(
        "Rope",
        Q(
            X,
            -0.115 * stride
            - 0.102 * tug
            + 0.105 * gather
            + 0.312 * drive
            - 0.214 * recoil
            - 0.153 * hurt
            + 0.224 * guard
            + 0.086 * rub
            + 0.271 * sink,
        )
        @ Q(Y, 0.019 * breath - 0.029 * bounce - 0.066 * guard - 0.098 * recoil),
    )
    key(
        "Scarf",
        Q(
            X,
            -0.033 * breath
            - 0.109 * stride
            - 0.175 * tug
            - 0.076 * gather
            - 0.211 * recoil
            - 0.283 * guard
            - 0.065 * rub
            - 0.218 * bow,
        ),
    )
    for j in range(5):
        a = (j - 2) * 1.104
        key(
            f"Rear drape.{j}",
            Q(
                X,
                -0.014 * breath
                + 0.153 * stride * sin(a)
                - 0.179 * plant
                - 0.149 * drive
                + 0.077 * recoil
                - 0.193 * guard
                - 0.096 * share
                - 0.155 * sink
                - 0.326 * sink * abs(a / 2.21),
            )
            @ Q(
                Y,
                -0.077 * stride
                - sin(a)
                * (
                    0.088 * gather
                    + 0.213 * drive
                    + 0.204 * hurt
                    + 0.154 * share
                    + 0.326 * sink
                ),
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(-0.024 * plant, 0.346 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length as the porter kneels.
        axis = (dest - a).normalized()
        pole = toward + X * int(s) * (0.124 + 0.31 * sink)
        plane = (pole - axis * axis.dot(pole)).normalized()
        half = (dest - a).length * 0.5
        knee = (dest + a) * 0.5 + plane * sqrt(
            max(0.000069, (k - a).length_squared - half**2)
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
        sign = int(s)
        left = float(s == "-1")
        target = w + pt(
            sign
            * (
                0.006 * stride
                + 0.008 * tug
                + 0.013 * guard
                + 0.011 * release
                + 0.095 * slip
                + 0.176 * sink
                - 0.081 * share
                - 0.017 * rub
            ),
            0.003 * breath
            + 0.018 * tug
            + 0.014 * guard
            + 0.109 * release
            - 0.211 * slip
            + 0.278 * sink
            + 0.251 * share
            + 0.031 * rub,
            0.011 * sign * stride
            + 0.034 * tug
            + 0.034 * guard
            + 0.011 * release
            - 0.418 * slip
            - 0.117 * sink
            - 0.073 * share
            + 0.051 * rub * sign,
        )
        target += left * pt(
            -0.172 * reach + 0.095 * drive + 0.078 * recoil,
            0.113 * reach - 0.184 * gather + 0.365 * drive + 0.236 * recoil,
            0.091 * reach - 0.026 * gather + 0.172 * drive + 0.191 * recoil,
        )
        swing = (
            Q(
                Z,
                sign * (0.134 * tug + 0.384 * share + 0.614 * slip)
                + left
                * (-0.766 * reach - 0.462 * gather - 0.911 * drive - 0.538 * recoil),
            )
            @ Q(
                X,
                0.093 * guard
                - 0.389 * share
                + 1.966 * slip
                - 0.711 * sink
                + 0.366 * left * drive,
            )
            @ Q(
                Y,
                sign * (0.093 * stride + 0.181 * share + 0.348 * rub + 0.544 * slip)
                + left * (-0.368 * drive + 0.436 * recoil),
            )
        )
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        guide = pt(sign * (0.158 + 0.421 * left * reach), -0.041, -0.334)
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
        curl = (
            0.042 * breath
            + 0.031 * stride
            + 0.128 * tug
            + 0.094 * guard
            - 0.409 * share
            - 0.124 * rub
            - 0.449 * release
            - 0.309 * slip
            + left * (-0.411 * reach + 0.186 * drive + 0.081 * recoil)
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(Z, sign * curl * (0.83 + 0.061 * j)))
        key("Thumb." + s, Q(X, -0.61 * curl))


bake(rig, (126, 38, 50, 22, 86, 61), pose)
