"""Vera Hull, Dunmire net dyer. Rebuild her hand-knotted seine and winding drum."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv, fit_face
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 35960
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Net dyer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(7393)
front = paint("Verdigris", folder / "march-concepts/vera_hull.webp")
rear = paint("Torn layers", folder / "march-back-paintings/vera_hull-rear.webp")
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
    material("Wisps " + str(i), (0.061 * k, 0.025 * k, 0.014 * k))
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


red = material("Sienna", (0.16, 0.039, 0.023))
brass = material("Buckle", (0.345, 0.21, 0.113))
brass.metallic = 0.61
moss = reed[1]
teal = [
    material("Woad " + str(i), (0.016 * k, 0.071 * k, 0.072 * k))
    for i, k in enumerate((0.24, 0.55, 1, 1.83, 3.27))
]
hip = pt(0, 0, 0.918)
pivot = pt(0.033, 0.039, 1.665)
arms = {
    "-1": (
        pt(-0.201, 0, 1.406),
        pt(-0.294, 0.071, 1.122),
        pt(-0.376, 0.207, 0.911),
        pt(-0.381, 0.238, 0.831),
    ),
    "1": (
        pt(0.195, 0, 1.414),
        pt(0.293, 0.131, 1.184),
        pt(0.126, 0.227, 1.317),
        pt(0.066, 0.213, 1.382),
    ),
}
handles = {"-1": Z, "1": pt(0.61, -0.16, 0.789).normalized()}
tools = {"-1": "Implement", "1": "Strap"}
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
for j in range(5):
    bones.remove(bones["Rear drape." + str(j)])
hub = pt(0.369, -0.247, 1.315)
axle = pt(0.961, 0.219, 0.084).normalized()
place("Reel", hub, hub + axle * 0.288, "Spine")
for j in range(8):
    a = (j + 0.5) * tau / 8
    q = pt(0.198 * cos(a), 0.169 * sin(a), 1.124)
    place(f"Flounce.{j}", q, q - Z * 0.501, "Root")
place("Cup", pt(0.122, 0.237, 1.061), pt(0.152, 0.317, 0.817), "Root")
place("Ribbon", pt(-0.067, -0.075, 1.674), pt(-0.069, -0.097, 1.536), "Head")
grip = arms["-1"][-1]
length = 0.779
for panel in range(5):
    parent = "Implement"
    for j in range(4):
        p = grip - Z * length * j / 4
        joint = f"Seine.{panel}.{j}"
        place(joint, p, p - Z * length / 4, parent)
        parent = joint
bpy.ops.object.mode_set(mode="OBJECT")
local, R, F, up, face, shade = fit_face(
    folder,
    "vera_hull",
    rig,
    brush,
    front,
    pivot,
    0.006,
    0.105,
    2.112,
    False,
    0.596,
    0.00483,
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


patch("Brow to hairline", temple, 14, 8, front, lambda u, v: (347 + 22 * u, 38 - 4 * v))
skull = pt(0.004, 0.015, 1.679)
oval(skull - pt(0, 0.015, 0.004), X * 0.084, Y * 0.082, Z * 0.102, shade, 33)
for s in (-1, 1):
    ear = skull + pt(0.077 * s, -0.035 * s, -0.006)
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


# Swept hair gathered into a braided, ribboned knot. Leave broken curls
# at the ear and temple where the damp has undone the set.
def hairline(u, v):
    a = u * tau + 0.469
    t = v * (1.766 - 0.702 * sin(u * tau) + 0.057 * cos(12 * u * tau))
    return skull + pt(
        0.105 * sin(t) * cos(a), 0.108 * sin(t) * sin(a) - 0.007, 0.109 * cos(t) + 0.022
    )


brush.grid("Crown", hairline, 49, 21, wisps[0])
knot = pt(-0.061, -0.072, 1.684)
oval(knot, 0.063 * X, 0.056 * Y, 0.068 * Z, wisps[0], 24)
for j in range(129):
    u = j / 129

    def lock(t):
        p = hairline(
            u + 0.268 * cos(6.283 * u + 0.469) * t + 0.029 * sin(11 * t + j),
            1 - 0.969 * t,
        )
        return p.lerp(knot, 0.981 * smooth((t - 0.458) / 0.547)) + pt(
            0.006 * sin(17 * t + j), 0.005 * cos(17 * t + j), 0.027 * sin(t * pi)
        )

    tube(lock, lambda t: 0.0029 + 0.0034 * sin(pi * t), rng.choice(wisps[:3]), 30)
# Loose loops break up the sweep where it meets the knotted bow.
for j in range(36):
    p = hairline(j / 36, 0.883)

    def loop(t):
        a = tau * t + j
        return p.lerp(knot, smooth(t)) + pt(
            0.024 * sin(3 * a),
            0.034 * cos(2 * a),
            0.053 * sin(pi * t) + 0.014 * sin(3 * a),
        ) * sin(pi * t)

    tube(loop, lambda t: 0.0014 * (1.19 - t), wisps[j % 4], 36)
for j in range(27):
    a = j * tau / 27
    tube(
        lambda t: knot
        + pt(
            0.059 * cos(a + t * 4) * cos(t * pi),
            -0.064 * sin(t * pi),
            0.059 * sin(a + t * 4) * cos(t * pi),
        )
        + 0.008 * pt(sin(23 * t + j), cos(19 * t + j), sin(18 * t)),
        0.007,
        rng.choice(wisps),
        25,
    )
for s in [-1, 1]:
    for j in range(13):
        p = hairline((0.25 + s * (0.114 + j * 0.012)), 0.831)
        h = rng.uniform(0.082, 0.202)
        q = pt(0.097 * s, -0.013 * s, 0.069) + skull

        def curl(t):
            return p.lerp(q, smooth(t * 2.7)) + pt(
                0.013 * sin(j + (14 + j * 0.68) * t) + s * 0.011 * sin(4 * t),
                0.019 * sin((12 + j) * t + j) + (j - 5) * 0.004,
                -h * abs(t) ** 1.89,
            )

        tube(curl, lambda t: 0.0034 * (1 - t) + 0.0004, rng.choice(wisps[:3]), 29)
brush.bone = "Ribbon"
for s in (-1, 1):

    def bow(u, v):
        return knot + pt(
            0.059 * s * u,
            -0.051 - 0.023 * sin(pi * u),
            -0.029 + 0.034 * sin(3 * u) + 0.023 * (v - 0.5),
        )

    brush.grid("Loops", bow, 18, 6, teal[2])

    def tail(u, v):
        return knot + pt(
            0.041 * s * u + 0.018 * sin(6 * u + s) + 0.038 * (v - 0.5),
            -0.056 - 0.012 * sin(8 * u + 4 * v),
            -0.031 - 0.141 * u + 0.012 * v,
        )

    brush.grid("Ribbons", tail, 25, 7, teal[2])
    tube(lambda t: tail(t, 0), 0.0015, teal[3], 21)
bead(knot + pt(0, -0.063, -0.032), 0.014, brass)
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
    lambda t, v: (337 + 11 * sin(tau * v), 111 - 23 * t),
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
    lambda u, v: (297 + 14 * cos(tau * u), 216 - 57 * v),
)


# Gathered blouse edge under the overalls
def collar(u, v):
    a = tau * u
    r = 0.067 + 0.051 * v + 0.003 * cos(20 * a)
    return pt(
        r * cos(a), 0.017 + r * sin(a), 1.513 - 0.019 * v + 0.004 * sin(22 * a + v)
    )


patch(
    "Linen band",
    collar,
    72,
    7,
    front,
    lambda u, v: (395 + 9 * cos(tau * u), 144 + 8 * v),
)
tube(lambda t: collar(t, 0.951), 0.0033, straw, 73)
# The harness goes over each shoulder, crosses between the blades
# and turns around the axle support on the dyer's left flank.
for s in (-1, 1):

    def band(t):
        return V(
            at(
                t,
                [
                    (0.197 * s, 0.117, 1.103),
                    (0.06 * s, 0.192, 1.239),
                    (-0.062 * s, 0.179, 1.397),
                    (-0.155 * s, 0.107, 1.473),
                    (-0.17 * s, 0, 1.503),
                    (-0.156 * s, -0.117, 1.471),
                    (-0.064 * s, -0.217, 1.38),
                    (0.025 * s, -0.221, 1.268),
                    (0.15 * s, -0.182, 1.121),
                ],
            )
        )

    def belt(u, v):
        return band(u) + X * (v - 0.5) * 0.048

    patch(
        "Harness", belt, 41, 7, rear, lambda u, v: (281 + 17 * u + 12 * v, 113 + 19 * u)
    )
    for v in (0, 1):
        tube(lambda t: belt(t, v), 0.003, reed[3], 43)
    for j in range(17):
        bead(belt(j / 17, 0.844), 0.0028, brass)
ring(pt(0.004, -0.232, 1.26), X * 0.026, Z * 0.024, 0.0044, brass)
tube(
    lambda t: pt(
        0.079 * cos(pi * t), 0.063 + 0.133 * sin(pi * t), 1.517 - 0.154 * sin(pi * t)
    ),
    0.003,
    reed[2],
    31,
)
ring(pt(0, 0.212, 1.345), X * 0.014, Z * 0.02, 0.003, brass)
# Wooden winding drum. Grooves in the end boards follow the grain.
cross = Z.cross(axle).normalized()
up = axle.cross(cross)


def reel(t, d, r):
    return hub + axle * d + r * (cos(t * tau) * cross + sin(t * tau) * up)


tube(lambda t: hub + axle * (0.471 * t - 0.181), 0.019, oak, 16)
bead(hub + axle * 0.289, 0.019, oak)
for s in (-1, 1):
    tube(lambda t: hub + axle * s * (0.129 + 0.065 * t), 0.057, oak)
    ring(hub + axle * s * 0.186, 0.057 * cross, 0.057 * up, 0.006, brass)
for h in [1.086, 1.468]:
    tube(lambda t: pt(0.121, -0.177, h).lerp(hub - axle * 0.184, t), 0.026, reed[2])
brush.bone = "Reel"
for s in (-1, 1):
    d = s * 0.119
    for j in range(11):

        def plank(u, v):
            theta = pi * (j + u * 0.999) / 11
            return (
                hub
                + axle * d
                + 0.285 * (cross * cos(theta) + up * sin(theta) * (2 * v - 1))
            )

        patch(
            "Barrel staves",
            plank,
            5,
            11,
            front,
            lambda u, v: (459 + 11 * u, 107 + 26 * v),
        )
        tube(lambda t: plank(0, t), 0.0028, reed[1], 9)
    for r, m in [(0.281, iron), (0.062, iron), (0.264, reed[3])]:
        ring(hub + axle * d, cross * r, up * r, 0.014 if m == iron else 0.006, m, 64)
    for j in range(8):
        tube(lambda t: reel(j / 8, d + s * 0.004, 0.056 + 0.213 * t), 0.013, iron, 10)
        for r in [0.085, 0.197, 0.267]:
            bead(reel(j / 8, d + s * 0.017, r), 0.006, brass)
    for j in range(32):
        bead(reel(j / 32, d + s * 0.014, 0.281), 0.005, straw)
patch(
    "Wet twine",
    lambda u, v: reel(u, 0.224 * (v - 0.5), 0.246),
    84,
    25,
    front,
    lambda u, v: (408 + 21 * v, 106 + 29 * u),
)
for j in range(23):
    tube(
        lambda t: reel(
            t,
            (j - 11) * 0.0096 + 0.004 * sin(t * tau * 4 + j),
            0.247 + 0.003 * sin(t * tau * 6 + j),
        ),
        0.0056,
        rng.choice(teal[1:4]),
        60,
    )
for j in range(8):
    tube(
        lambda t: reel(t, 0.097 * sin(t * tau + j * 0.457), 0.254),
        0.003,
        straw if j % 3 == 1 else teal[2],
        56,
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


brush.bone = "Root"


def skirts(u, v, extra=0):
    a = tau * u
    r = (
        0.211
        + 0.144 * abs(v) ** 0.761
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
        lambda u, v: (235 + 59 * (j % 2) + 29 * u, 378 + 94 * v),
    )
    tube(lambda t: skirt(t, 0.981), 0.0033, reed[j % 4], 24)
    tufts(lambda t: skirt(t, 1), 10, 0.0034, reed)
brush.bone = "Apron"
# Salvaged overskirt panels, differently cut and dyed on each side.
for j in range(8):
    brush.bone = f"Flounce.{j}"

    def panel(u, v):
        angle = (j + 1.247 * u - 0.119) / 8 + 0.031 * sin(v * 3 + j)
        edge = (0.817, 0.638, 0.746, 0.591, 0.834, 0.711, 0.636, 0.731)[j]
        return skirts(
            angle,
            v * (edge + 0.052 * sin(u * 3 + j) + 0.016 * sin(23 * u + j)),
            0.043 + 0.009 * cos(17 * u + v * 5) + 0.031 * v,
        )

    patch(
        "Offcuts",
        panel,
        22,
        21,
        front if j < 4 else rear,
        lambda u, v: (
            (280, 322, 286, 408, 234, 316, 349, 301)[j] + 31 * u,
            341 + 98 * v,
        ),
    )
    tube(lambda t: panel(0, t), 0.0028, straw, 20)
    tufts(lambda t: panel(t, 1), 14, 0.0032, reed + teal[:3])
brush.bone = "Root"
for j in range(3):

    def sash(u, v):
        a = tau * u
        return pt(
            0.285 * cos(a),
            0.248 * sin(a),
            1.063 + 0.026 * j + 0.039 * v + 0.017 * sin(4 * a + j) + 0.005 * cos(9 * a),
        )

    patch(
        "Waist sash",
        sash,
        81,
        6,
        front,
        lambda u, v: (322 + 24 * sin(u * tau), 226 + 14 * v),
    )
    tube(lambda t: sash(t, 0.966), 0.0046, reed[3], 71)
ring(pt(-0.058, 0.255, 1.103), X * 0.028, Z * 0.033, 0.006, iron)
for s in (-1, 1):
    ring(pt(0.054 + 0.017 * s, 0.273, 0.856), X * 0.018, Z * 0.023, 0.004, iron)
    tube(
        lambda t: pt(
            0.054 + s * (0.017 - 0.029 * t), 0.273 + 0.026 * t, 0.836 - 0.129 * t
        ),
        lambda t: 0.006 * (1 - t) + 0.002,
        iron,
    )
    tube(
        lambda t: pt(0.061 + 0.016 * s * t, 0.218 + 0.057 * t, 1.105 - 0.224 * t),
        0.0033,
        reed[4],
    )
brush.bone = "Cup"
for s in [-1, 1]:
    tube(
        lambda t: pt(0.122 + s * 0.049 * t, 0.231 + 0.092 * t, 1.061 - 0.229 * t),
        0.003,
        reed[4],
        17,
    )


def cup(u, v):
    a = u * tau
    return pt(
        0.122 + (0.049 + 0.011 * v) * cos(a),
        0.324 + (0.049 + 0.011 * v) * sin(a),
        0.738 + 0.109 * v,
    )


patch(
    "Dye pot", cup, 30, 9, front, lambda u, v: (368 + 11 * sin(tau * u), 367 - 24 * v)
)
for v in [0, 0.096, 0.948, 1]:
    tube(lambda t: cup(t, v), 0.0045, iron, 32)
oval(pt(0.122, 0.324, 0.744), X * 0.051, Y * 0.051, Z * 0.009, teal[0])
for j in range(9):
    bead(cup(j / 9, 0.843), 0.0038, brass)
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
        lambda u, v: (402 + 11 * sin(v * tau), 137 + 31 * u),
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
            lambda u, v: (411 + 14 * cos(v * tau), 166 + 12 * u),
        )
        tube(lambda t: cuff(0.971, t), 0.004, reed[4], 49)
    brush.bone = "Forearm." + s
    oval(e, 0.051 * X, 0.051 * Y, 0.052 * Z, skin, 16)
    patch(
        "Dyer forearm",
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
        lambda t, v: (254 + 6 * sin(v * tau) - 19 * t, 236 + 33 * t),
    )
    brush.bone = "Hand." + s
    axis = handles[s]
    width = axis.cross(Y).normalized()
    oval(w, 0.039 * X, 0.042 * Y, 0.042 * Z, teal[1])
    oval(
        w.lerp(h, 0.69) - toward * 0.008,
        width * 0.041,
        toward * 0.043,
        axis * 0.058,
        teal[1],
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

        tube(
            curl, lambda t: (0.013 - 0.003 * t) * (0.876 if j == 3 else 1), teal[1], 20
        )
        oval(
            curl(0.851) - width * 0.009,
            axis * 0.0067,
            toward * 0.008,
            width * 0.0021,
            teal[3],
        )
        for v in (0.327, 0.649):
            c = curl(v)
            oval(c, 0.0121 * axis, 0.013 * toward, 0.0121 * width, teal[1])
    brush.bone = "Thumb." + s

    def thumb(t):
        return (
            h
            + axis * (0.036 + 0.015 * sin(t * pi))
            + width * (-0.029 + 0.048 * t)
            + toward * (-0.021 + 0.067 * t)
        )

    tube(thumb, lambda t: 0.019 - 0.005 * t, teal[1])
    oval(thumb(0.864) + toward * 0.009, width * 0.008, axis * 0.01, Y * 0.002, teal[3])
    brush.bone = "Forearm." + s
    gauntlet = arc(
        e, w, lambda t, v: 0.057 - 0.011 * t + 0.004 * sin(28 * t + v * 6), Y
    )
    patch(
        "Dipped gloves",
        lambda u, v: gauntlet(0.619 + 0.398 * u, v),
        14,
        29,
        front,
        lambda u, v: (229 - 11 * u + 6 * cos(v * tau), 280 + 22 * u),
    )
    for t in (0.623, 0.671, 0.923):
        tube(lambda v: gauntlet(t, v), 0.0045, teal[2], 19)
    for j in range(9):
        bead(gauntlet(0.659, j / 9), 0.0032, brass)
    bridge = arc(w, h, lambda t, v: 0.039 + 0.0017 * sin(4 * v * tau), Y)
    brush.grid("Wrist folds", bridge, 13, 19, teal[1])
    tube(lambda t: bridge(0.29, t), 0.0036, teal[2], 19)
    brush.bone = tools[s]
    tube(
        lambda t: h + axis * (0.134 * t - 0.067),
        0.022,
        teal[1] if s == "-1" else reed[2],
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
        lambda u, v: (414 + 11 * sin(tau * u) + 15 * v, 622 - 34 * v),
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
# Make a continuous diamond mesh. Weight by knot position across
# the five longitudinal cords and between each pair of hinges.
brush.bone = "Implement"


def seine(u, v):
    return grip + pt(
        (u - 0.5) * (0.036 + 0.329 * v),
        0.043 * sin(16 * u + v * 6) * v,
        -v * length + 0.019 * v**2 * (1 + cos(14 * u)),
    )


prior = set(bpy.data.objects)
for j in range(13):
    for s in [-1, 1]:

        def twine(t):
            u = (j + 0.5 * s * (1 - cos(16 * pi * t))) / 12
            return seine(u, t)

        if (j == 0 and s < 0) or (j == 12 and s > 0):
            continue
        tube(twine, 0.0036, straw if j < 3 else teal[2 + (j % 2)], 48)
    if j % 3 == 0:
        tube(lambda t: seine(j / 12, t), 0.005, teal[1], 24)
    for i in range(1, 9):
        bead(seine(j / 12, i / 8), 0.006, reed[4] if j < 3 else teal[2])
    oval(seine(j / 12, 1), X * 0.009, Y * 0.008, Z * 0.014, iron, 10)
tube(lambda t: seine(t, 1), 0.005, straw, 28)
for o in set(bpy.data.objects) - prior:
    o.vertex_groups.clear()
    groups = {}
    for v in o.data.vertices:
        dv = v.co - grip
        depth = max(0, min(1, -dv.z / length))
        u = max(0, min(4, 4 * (0.5 + dv.x / (0.036 + 0.329 * depth))))
        r = max(0, min(3, 4 * depth - 0.5))
        for i in [int(u), int(u) + 1]:
            for j in [int(r), int(r) + 1]:
                w = (1 - abs(u - i)) * (1 - abs(r - j))
                if w < 1e-5:
                    continue
                if (i, j) not in groups:
                    groups[i, j] = o.vertex_groups.new(name=f"Seine.{i}.{j}")
                groups[i, j].add([v.index], w, "REPLACE")
finish(body, rig, None)
# Include the multi-weight knotted panel in the single skinned export.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = idle * sin(p * 2)
    sort = beat("Idle", 0.16, 0.331, 0.398, 0.655)
    glance = beat("Idle", 0.402, 0.606, 0.762, 0.967)
    gather = beat("Attack", 0, 0.265, 0.291, 0.5)
    whip = beat("Attack", 0.235, 0.407, 0.419, 0.551)
    drive = beat("Attack", 0.34, 0.569, 0.583, 0.828)
    recoil = beat("Attack", 0.59, 0.765, 0.797, 0.982)
    hurt = beat("Hit", 0.0, 0.215, 0.266, 0.709)
    catch = beat("Hit", 0.26, 0.556, 0.619, 1)
    lift = beat("Victory", 0.066, 0.362, 0.615, 0.872)
    spread = beat("Victory", 0.492, 0.722)
    sink = beat("Yield", 0.183, 0.845)
    wince = beat("Yield", 0, 0.161, 0.192, 0.558)
    shift = pt(
        -0.022 * stride - 0.044 * gather + 0.032 * hurt + 0.039 * sink,
        0.069 * drive - 0.032 * gather - 0.05 * hurt + 0.026 * lift,
        -0.011 * breath
        - 0.033 * stride**2
        - 0.049 * gather
        - 0.036 * drive
        - 0.064 * hurt
        - 0.045 * catch
        - 0.156 * sink
        - 0.024 * wince,
    )
    key("Root", Q(), shift)
    spine = (
        Q(
            Z,
            0.096 * stride
            - 0.271 * gather
            + 0.291 * drive
            - 0.112 * glance
            - 0.192 * hurt
            + 0.153 * lift
            - 0.109 * sink,
        )
        @ Q(
            X,
            0.017 * breath
            + 0.062 * walk
            + 0.132 * drive
            - 0.094 * gather
            - 0.124 * hurt
            + 0.106 * catch
            - 0.047 * spread
            + 0.256 * sink,
        )
        @ Q(
            Y,
            0.042 * stride
            - 0.109 * gather
            - 0.056 * sort
            + 0.104 * drive
            + 0.099 * hurt
            + 0.107 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.148 * sort
            - 0.56 * glance
            - 0.216 * gather
            - 0.513 * drive
            - 0.078 * stride
            + 0.185 * hurt
            - 0.46 * lift
            + 0.152 * spread
            - 0.361 * sink,
        )
        @ Q(
            X,
            0.038 * breath
            + 0.162 * sort
            + 0.094 * glance
            + 0.227 * gather
            - 0.083 * drive
            - 0.134 * hurt
            + 0.217 * catch
            + 0.18 * lift
            - 0.119 * spread
            + 0.248 * sink
            - 0.089 * wince,
        ),
    )
    key(
        "Ribbon",
        Q(
            X,
            0.131 * breath
            + 0.206 * stride
            - 0.316 * whip
            + 0.326 * recoil
            + 0.172 * spread
            - 0.27 * hurt
            + 0.325 * wince,
        ),
    )
    key(
        "Cup",
        Q(
            X,
            0.096 * stride
            - 0.096 * gather
            + 0.211 * drive
            + 0.146 * hurt
            + 0.185 * sink,
        )
        @ Q(
            Y,
            0.029 * breath
            + 0.179 * stride
            + 0.121 * drive
            - 0.214 * recoil
            + 0.082 * lift,
        ),
    )
    key(
        "Reel",
        Q(
            axle,
            0.037 * breath
            + 0.238 * stride
            - 0.47 * gather
            + 1.561 * drive
            + 0.381 * recoil
            - 0.214 * hurt
            - 0.353 * lift
            + 0.12 * spread
            + 0.127 * sink,
        ),
    )
    for j in range(8):
        a = (j + 0.5) * tau / 8
        roll = (
            0.047 * stride
            + 0.048 * drive
            + 0.024 * gather
            + 0.024 * catch
            + 0.031 * lift
            + 0.087 * sink
        ) * (0.931 + 0.179 * sin(a + p))
        key(
            f"Flounce.{j}",
            Q(pt(sin(a), -cos(a), 0), -roll)
            @ Q(
                Z,
                0.018 * breath
                + 0.066 * stride
                + 0.053 * drive
                - 0.046 * hurt
                + 0.041 * lift
                - 0.065 * sink,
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
    for s, (a, e, w, h) in arms.items():
        if s == "-1":
            target = w + pt(
                -0.034 * sort
                - 0.068 * walk
                - 0.119 * gather
                - 0.193 * whip
                + 0.204 * drive
                - 0.162 * recoil
                - 0.074 * hurt
                - 0.119 * lift
                - 0.085 * sink,
                0.041 * breath
                + 0.102 * sort
                - 0.145 * stride
                + 0.136 * gather
                + 0.056 * whip
                + 0.36 * drive
                + 0.154 * recoil
                - 0.073 * hurt
                + 0.181 * catch
                + 0.216 * lift
                + 0.113 * spread
                + 0.252 * sink,
                0.011 * breath
                + 0.096 * sort
                + 0.093 * walk
                + 0.293 * gather
                + 0.331 * whip
                + 0.418 * drive
                + 0.211 * recoil
                + 0.241 * hurt
                + 0.128 * catch
                + 0.64 * lift
                + 0.162 * spread
                + 0.269 * sink
                + 0.192 * wince,
            )
            swing = Q(
                X,
                -0.163 * sort
                - 0.164 * walk
                - 0.458 * gather
                - 0.59 * whip
                - 1.331 * drive
                - 0.335 * recoil
                - 0.418 * hurt
                - 0.918 * lift
                - 0.324 * spread
                - 0.376 * sink,
            )
        else:
            target = w + pt(
                0.003 * stride,
                0.005 * breath + 0.008 * drive + 0.009 * hurt,
                0.006 * gather - 0.006 * sink,
            )
            swing = Q(
                Y,
                0.07 * stride
                - 0.051 * gather
                + 0.069 * drive
                - 0.066 * hurt
                + 0.043 * lift
                + 0.026 * sink,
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

        if s == "-1":
            # Target each section in world space. The five bands only fan
            # open after the wrist has turned through. The weighted edge trails.
            world = spine @ swing
            for i in range(5):
                prev = world
                for j in range(4):
                    cast = beat(
                        "Attack",
                        0.305 + 0.037 * j,
                        0.539 + 0.01 * j,
                        0.569 + 0.009 * j,
                        0.805 + 0.035 * j,
                    )
                    righting = beat(
                        "Attack",
                        0.589 + 0.016 * j,
                        0.694 + 0.013 * j,
                        0.714 + 0.016 * j,
                        0.85 + 0.026 * j,
                    )
                    pitch = (
                        0.119 * breath
                        + 0.207 * sort
                        + 0.374 * stride
                        - 0.246 * gather
                        - 0.454 * whip
                        + 0.146 * recoil
                        + 0.294 * hurt
                        - 0.231 * catch
                        + 0.531 * lift
                        - 0.227 * spread
                        + 0.599 * sink
                    )
                    pitch += cast * (1.612 - 0.054 * j) - 0.548 * righting
                    yaw = (
                        -0.082 * walk
                        - 0.068 * cast
                        - 0.263 * gather
                        - 0.343 * whip
                        + 0.147 * recoil
                        - 0.164 * hurt
                        - 0.274 * lift
                        - 0.344 * sink
                    )
                    tilt = (
                        0.136
                        + 0.141 * walk
                        + 0.113 * gather
                        + 0.164 * recoil
                        + 0.113 * hurt
                        + 0.264 * lift
                        + 0.184 * sink
                    )
                    tilt += 0.061 * sin(p * 2 + j * 0.74) * idle
                    desired = (
                        Q(Z, yaw)
                        @ Q(X, -pitch)
                        @ Q(
                            Y,
                            tilt * (1 - cast) - (i - 2) * (0.184 * cast + 0.051 * lift),
                        )
                    )
                    key(f"Seine.{i}.{j}", prev.inverted() @ desired)
                    prev = desired


bake(rig, (96, 34, 58, 18, 68, 54), pose)
