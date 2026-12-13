"""Mother Ossua, Abbess of the Drowning Font. Blender 4.3, -- model.glb.

The nine braids thread a single halo under the stone font. Wet fingers
follow a dry cloth while the left hand keeps its hold on the rim.
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, cos, sin, sqrt, exp, atan2

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Ossua", bpy.data.armatures.new("Baptistery"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Pilgrim", bpy.data.meshes.new("Abbess"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Absolution", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(27351)
toward = -Y
right = X
front = paint(
    "Watermark",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/mother_ossua.png",
)
shader = front.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.846
shader.inputs["Specular IOR Level"].default_value = 0.149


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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 720,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 900,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    radius = r if callable(r) else lambda t: r
    if max(radius(0), radius(0.5), radius(1)) > 0.0043:
        brush.tube("Binding", fn, radius, mat, n)
        return
    # Four facets suffice for the coarse hair and fine goldwork threads.
    frames = []
    for i in range(n + 1):
        t = i / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def binding(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + radius(u) * (x * cos(tau * v) + y * sin(tau * v))

    brush.grid("Thread", binding, n, 4, mat)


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


def wave(rows, t):
    f = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - f
    a, b, c, d = [rows[min(len(rows) - 1, max(0, i))] for i in range(f - 1, f + 3)]
    return b.lerp(c, smooth(u)) + 0.5 * u * (1 - u) * ((c - a) * (1 - u) - (d - b) * u)


def pigment(name, color, rough=0.63, metal=0):
    mat = material(name, color)
    mat.metallic = metal
    mat.roughness = rough
    return mat


skin = pigment("Drowned", (0.069, 0.079, 0.063), 0.538)
crease = pigment("Verdigris", (0.031, 0.037, 0.021))
glint = pigment("Seeping", (0.169, 0.168, 0.119), 0.39)
tawny = pigment("Age", (0.096, 0.053, 0.023))
lips = pigment("Frostbite", (0.027, 0.014, 0.009))
pearl = pigment("Cataract", (0.292, 0.32, 0.29), 0.21)
black = pigment("Empty", (0.003, 0.0018, 0.0016))
ivory = pigment("Teeth", (0.271, 0.201, 0.12))
frost = pigment("Frost", (0.413, 0.49, 0.481), 0.24)
horn = pigment("Horn", (0.054, 0.026, 0.013), 0.311)
iron = pigment("Forged", (0.038, 0.032, 0.024), 0.39, 0.763)
gold = pigment("Trace gilt", (0.207, 0.116, 0.047), 0.437, 0.643)
gown = pigment("Sackcloth", (0.014, 0.009, 0.006))
silk = pigment("Tarnished satin", (0.137, 0.097, 0.058))
towel = pigment("Linen", (0.318, 0.221, 0.151))
lace = pigment("Fillet", (0.262, 0.197, 0.121))
braid = [
    pigment("Braid " + str(j), (0.032 * k, 0.017 * k, 0.009 * k), 0.273)
    for j, k in enumerate([0.61, 1, 1.46, 1.89])
]
slate = pigment("Siltstone", (0.041, 0.029, 0.019))
stone = pigment("Limestone", (0.093, 0.074, 0.054))
sea = pigment("Still water", (0.009, 0.019, 0.017), 0.144, 0.612)
wavelet = pigment("Eddy", (0.042, 0.071, 0.067), 0.21, 0.523)
wet = pigment("Sluice", (0.071, 0.193, 0.191), 0.179, 0.314)
foam = pigment("Foam", (0.289, 0.541, 0.521), 0.131, 0.211)
shine = pigment("Silver dew", (0.461, 0.631, 0.609), 0.127, 0.144)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    bone = bones.new(name)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


hip = pt(0, -0.121, 1.012)
neck = pt(0.021, -0.081, 2.039)
crown = pt(0.021, -0.024, 2.236)
pool = pt(0, 0.306, 1.47)
pivot = pool - Z * 0.107
place("Root", hip - Z * 0.126, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, crown + Z * 0.223, "Spine")
place(
    "Jaw",
    crown + toward * 0.108 - Z * 0.046,
    crown + toward * 0.189 - Z * 0.116,
    "Head",
)
place("Cross", pt(0.031, 0.253, 1.888), pt(0.031, 0.28, 1.633), "Spine")
place("Font", pivot, pivot - Z * 0.391, "Root")
place("Water", pool, pool + toward * 0.169, "Font")
place("Halo", pool - Z * 0.632, pool - Z * 0.89, "Font")
braids = []
for j in range(9):
    a = (j - 4) * 0.31
    b = pool + pt(0.414 * sin(a), 0.351 * cos(a), -0.557)
    braids.append(b)
    place(f"Braid.{j}", b, b - Z * 0.313, "Font")
    place(f"Lock.{j}", b - Z * 0.313, b - Z * 0.631, f"Braid.{j}")
arms = {
    "-1": (
        pt(-0.321, -0.11, 1.931),
        pt(-0.573, 0.141, 1.806),
        pt(-0.691, 0.472, 2.111),
        pt(-0.773, 0.547, 2.153),
    ),
    "1": (
        pt(0.384, -0.107, 1.904),
        pt(0.798, 0.211, 1.683),
        pt(0.666, 0.731, 1.618),
        pt(0.598, 0.81, 1.567),
    ),
}
legs = {}
digits = ["Index", "Middle", "Ring", "Little"]
for s, (a, e, w, h) in arms.items():
    side = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    place("Cuff." + s, w, w - Z * 0.357, "Forearm." + s)
    place(
        "Veil." + s,
        crown + pt(0.209 * side, 0.12, -0.056),
        pt(0.226 * side, 0.281, 1.623),
        "Head",
    )
    for j, d in enumerate(digits):
        p = h + pt((j - 1.5) * 0.051, -side * 0.003, 0.004)
        place(d + "." + s, p, p + toward * 0.073 - Z * 0.117, "Hand." + s)
    place("Thumb." + s, h, h - X * 0.091, "Hand." + s)
    base = pt(side * 0.373, -0.132, 1.017)
    k = pt(side * 0.56, 0.068, 0.611)
    foot = pt(side * 0.587, -0.071, 0.143)
    legs[s] = base, k, foot
    place("Thigh." + s, base, k, "Root")
    place("Shin." + s, k, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0.056 * side, 0.179, -0.12), "Shin." + s)
    place("Hem." + s, base + Z * 0.166, foot + Z * 0.127, "Root")
grip = arms["-1"][3] + pt(-0.023, 0.119, -0.156)
place("Pinch", grip, grip - Z * 0.136, "Hand.-1")
place("Towel", grip, grip - Z * 0.344, "Pinch")
place("Fringe", grip - Z * 0.344, grip - Z * 0.709, "Towel")
for j in range(8):
    place(f"Surge.{j}", pool, pool + Z * 0.094, "Font")
for j in range(17):
    place(f"Spray.{j}", pool, pool + Z * 0.043, "Font")
bpy.ops.object.mode_set(mode="OBJECT")
# The skin follows one continuous section through the jowls,
# recessed sockets and the tendons at the corners of the grin.
brush.bone = "Head"


def bump(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def relief(x, z):
    a = abs(x)
    grin = -0.049 + 1.83 * x * x
    return (
        0.037 * bump(a, z, 0.113, 0.002, 0.066, 0.037)
        + 0.025 * bump(a, z, 0.126, -0.066, 0.039, 0.062)
        + 0.023 * bump(a, z, 0.072, 0.096, 0.064, 0.029)
        - 0.011 * bump(a, z, 0.076, 0.056, 0.047, 0.021)
        + 0.029 * bump(a, z, 0.002, 0.062, 0.024, 0.066)
        + 0.063 * bump(x, z, 0, 0.017, 0.032, 0.023)
        + 0.027 * bump(a, z, 0.029, 0.008, 0.019, 0.015)
        + 0.058 * bump(x, z, 0, -0.106, 0.064, 0.039)
        - 0.004 * bump(a, z, 0.008, -0.109, 0.018, 0.012)
        - 0.013 * bump(a, z, 0.111, -0.028, 0.013, 0.021)
        + 0.029 * bump(x, z, 0, -0.028, 0.061, 0.034)
        - 0.013 * bump(a, z, 0.046 - 0.96 * (z + 0.003), -0.016, 0.011, 0.034)
        - 0.021 * bump(x, z, 0, grin, 0.096, 0.017)
        - 0.009 * bump(a, z, 0.019, 0.107, 0.009, 0.019)
        - 0.007 * bump(a, z, 0.081, 0.022, 0.043, 0.006)
        + 0.003
        * sin(138 * x + sin(51 * z))
        * sin(141 * z)
        * bump(a, z, 0.119, -0.094, 0.059, 0.051)
    )


def thickness(z):
    return sqrt(max(0.00001, 1 - (z / 0.205) ** 2))


def skinpoint(x, z):
    d = sqrt(max(0.00001, 1 - (z / 0.205) ** 2 - (x / 0.196) ** 2))
    return crown + pt(x, 0.177 * d + d * relief(x, z), z)


def section(u, v):
    z = 0.205 * sin(pi * (v - 0.5))
    a = tau * u
    d = thickness(z) * cos(a)
    x = 0.196 * thickness(z) * sin(a)
    return crown + pt(x, 0.177 * d + max(0, d) * relief(x, z), z)


patch(
    "Apple cheeks",
    section,
    172,
    122,
    front,
    lambda u, v: (
        396 + 11 * sin(tau * u * 3 + v) + 2 * cos(v * 24),
        147 + 6 * sin(tau * u + v * 4) + 2 * cos(v * 8),
    ),
)


def fold(fn, r=0.0021, mat=crease, n=24):
    tube(fn, lambda t: r * (0.219 + 0.781 * sin(pi * t)), mat, n)


for side in (-1, 1):
    # Raised bags above and below porcelain, pupil-less eyes.
    def lid(u, v):
        a = tau * u
        x = side * (0.078 + (0.034 + 0.029 * v) * cos(a))
        z = (
            0.055
            + (0.011 + 0.023 * v) * sin(a) * (1 - 0.384 * cos(a) ** 2)
            - 0.002 * cos(a)
        )
        depth = (1 - v) ** 2 * (0.013 - 0.006 * cos(a))
        return skinpoint(x, z) + toward * (depth + 0.012 * sin(v * pi))

    brush.grid("Socket", lid, 64, 21, skin)
    p = skinpoint(side * 0.078, 0.055)
    axis = pt(side * 0.038, -0.016, -0.004)
    oval(p + toward * 0.014, axis, Y * 0.011, Z * 0.013, pearl, 31)
    for j in range(3):
        tube(
            lambda t: lid(t, 0.009 + 0.057 * j),
            0.0034 - 0.0006 * j,
            lips if j == 0 else crease,
            54,
        )
        fold(lambda t: lid(0.515 + 0.449 * t, 0.319 + 0.18 * j), 0.0015, crease)
        fold(lambda t: lid(0.518 + 0.438 * t, 0.379 + 0.182 * j), 0.0017, skin)
        fold(lambda t: lid(0.039 + 0.379 * t, 0.207 + 0.097 * j), 0.0016, crease)
        fold(
            lambda t: skinpoint(
                side * (0.111 + 0.051 * t), 0.049 + 0.007 * j + (0.012 * j - 0.024) * t
            ),
            0.0014,
        )
    fold(
        lambda t: skinpoint(
            side * (0.024 + 0.117 * t), 0.084 + 0.009 * cos(5 * t) + 0.017 * sin(pi * t)
        ),
        0.0084,
    )
    for j in range(3):
        fold(
            lambda t: skinpoint(
                side * (0.033 + 0.086 * t), 0.079 + 0.004 * j + 0.012 * sin(pi * t)
            ),
            0.0038,
            skin,
            22,
        )
    for j in range(19):
        r = rng.random()
        fold(
            lambda t: skinpoint(
                side * (0.028 + 0.099 * r + 0.012 * t),
                0.087 + 0.014 * cos(3.1 * r) + 0.009 * t,
            ),
            0.0011,
            crease,
            5,
        )
    # Spreading nasolabial creases, small capillaries and age marks.
    for j in range(3):
        fold(
            lambda t: skinpoint(
                side * (0.041 + 0.089 * t + 0.007 * j),
                0.013 - 0.067 * t + 0.013 * sin(t * pi) - 0.007 * j,
            ),
            0.0014,
        )
        fold(
            lambda t: skinpoint(
                side * (0.101 + 0.034 * sin(pi * t) + 0.004 * j),
                -0.031 - 0.084 * t + 0.008 * j,
            ),
            0.0016,
        )
        fold(
            lambda t: skinpoint(
                side * (0.029 + 0.113 * t), -0.151 + 0.063 * t * t + 0.006 * j
            ),
            0.0014,
        )
    for j in range(47):
        x = side * rng.uniform(0.107, 0.157)
        z = rng.uniform(-0.084, 0.042)
        r = rng.uniform(0.0004, 0.0024)
        bead(skinpoint(x, z), r, rng.choice([tawny, skin, glint]))
    n = skinpoint(0.029 * side, 0.008)
    oval(n - toward * 0.003, 0.016 * X, 0.014 * Y, 0.009 * Z, skin, 19)
    oval(
        n + pt(-0.006 * side, 0.013, -0.005),
        pt(0.009 * side, -0.003, 0.002),
        0.004 * Y,
        0.0046 * Z,
        black,
        19,
    )
    for j in range(3):
        fold(
            lambda t: skinpoint(
                side * (0.003 + 0.039 * t), 0.027 + 0.006 * j + 0.008 * cos(4 * t)
            ),
            0.0015,
        )
for j in range(4):
    fold(
        lambda t: skinpoint(
            0.097 * (2 * t - 1), 0.121 + 0.011 * j + 0.003 * sin(12 * t)
        ),
        0.0013,
    )


def smile(u, v):
    x = (2 * u - 1) * 0.107
    z = (
        -0.049
        + 1.83 * x * x
        + (0.017 + 0.002 * cos(18 * u)) * (1 - (x / 0.112) ** 2) * (v * 2 - 1)
    )
    return skinpoint(x, z) + toward * 0.006


brush.grid("Grin", smile, 81, 17, black)
for k in (1, 0):
    if k == 0:
        brush.bone = "Jaw"
    tube(lambda t: smile(t, k), lambda t: 0.0024 + 0.0036 * sin(pi * t), lips, 62)
    for j in range(17):
        t = 0.116 + 0.047 * j
        if j in ([3, 14] if k else [2, 5, 7, 11, 15]):
            continue
        root = smile(t, k)
        l = rng.uniform(0.006, 0.014) + (0.006 if j in (4, 13) else 0)
        tube(
            lambda u: root + pt(0.002 * sin(j) * u, 0.006 * u, (1 - 2 * k) * u * l),
            lambda u: 0.0049 * (1 - 0.899 * u**2),
            ivory,
            9,
        )
    for j in range(71):
        t = rng.uniform(0.189, 0.837)
        root = smile(t, k)
        d = rng.uniform(0.001, 0.011)
        tube(
            lambda u: root + pt(0.003 * sin(j) * u, 0.005 * u, (1 - 2 * k) * u * d),
            lambda u: 0.0023 * (1 - 0.91 * u),
            frost,
            3,
        )
brush.bone = "Head"
for side in (-1, 1):
    rows = [
        pt(0.172, 0, 0.096),
        pt(0.269, 0.029, 0.171),
        pt(0.327, 0.019, 0.18),
        pt(0.391, 0.009, 0.109),
        pt(0.444, 0.026, 0.071),
        pt(0.474, 0.043, 0.091),
        pt(0.486, 0.057, 0.183),
    ]

    def curl(t):
        a = wave(rows, t)
        return crown + V((side * a.x, a.y, a.z))

    def radius(t):
        return (0.082 - 0.081 * t) * (1 + 0.056 * cos(132 * t) + 0.031 * cos(221 * t))

    tube(curl, radius, horn, 121)
    for j in range(32):
        t = 0.023 + j * 0.0299
        d = (curl(t + 0.004) - curl(t - 0.004)).normalized()
        b = d.cross(Y).normalized() * radius(t)
        ring(
            curl(t),
            b,
            d.cross(b),
            0.0043 - 0.0034 * t,
            rng.choice([horn, gold, braid[1], braid[3]]),
            17,
        )
    for j in range(7):
        u = 0.519 + 0.044 * j
        p = curl(u) - Z * (radius(u) * 0.893)
        d = rng.uniform(0.021, 0.115)
        tube(lambda t: p - Z * t * d, lambda t: 0.0023 * (1 - 0.66 * t), sea, 7)
        bead(p - Z * d, 0.0037, wavelet)


def lacework(fn, count, size, down=-Z):
    tube(fn, 0.0031, silk, count * 3)
    for k in range(2):
        tube(
            lambda t: fn(t)
            + down * size * (0.451 + 0.451 * sin(tau * count * t + pi * k)),
            0.00154,
            lace,
            count * 7,
        )
    for j in range(count):
        t = (j + 0.25) / count
        p = fn(t) + down * size
        r = (fn(t + 0.002) - fn(t - 0.002)).normalized()
        ring(p, 0.004 * r, down * 0.006, 0.0013, lace, 8)


# Flexible field boots with scalloped leather and splayed toes.
for s, (a, k, foot) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s
    tube(lambda t: a.lerp(k, t), lambda t: 0.146 + 0.059 * cos(pi * t), gown, 15)
    brush.bone = "Shin." + s
    leg = arc(
        k,
        foot,
        lambda t, b: 0.091 + 0.023 * sin(pi * t) + 0.008 * sin(51 * t + 33 * b),
        X,
    )
    patch(
        "Putties",
        leg,
        47,
        31,
        front,
        lambda u, v: (149 + 17 * sin(tau * v), 751 + 37 * u),
    )
    for j in range(9):
        tube(
            lambda t: leg(0.46 + 0.061 * j + 0.042 * sin(tau * t), t),
            0.0072,
            braid[3],
            21,
        )
    brush.bone = "Foot." + s
    f = pt(0.42 * side, 0.907, 0)
    l = pt(0.907, -0.42 * side, 0)

    def sole(u, v):
        x, y, r, z = at(
            v,
            [
                (0.081, 0.151, 0.042, 0.002),
                (0.101, 0.213, 0.088, 0),
                (0.109, 0.219, 0.088, 0.037),
                (0.099, 0.214, 0.088, 0.057),
                (0.103, 0.216, 0.089, 0.071),
                (0.092, 0.194, 0.077, 0.093),
                (0.078, 0.127, 0.036, 0.116),
                (0.081, 0.089, 0, 0.171),
                (0.073, 0.076, 0, 0.224),
            ],
        )
        return (
            foot + l * x * sin(u * tau) + (r + y * cos(u * tau)) * f + Z * (z - foot.z)
        )

    patch(
        "Turned shoes",
        sole,
        53,
        40,
        front,
        lambda u, v: (133 + 18 * sin(tau * u), 843 - 34 * v),
    )
    oval(foot + 0.09 * f - Z * 0.111, 0.109 * l, 0.203 * f, 0.031 * Z, braid[0], 24)
    for v in (0.19, 0.317, 0.526):
        tube(lambda u: sole(u, v), 0.0049, braid[1], 39)
    for j in range(26):
        tube(lambda t: sole((j + 0.68 * t) / 26, 0.229), 0.0022, braid[3], 3)
    brush.bone = "Hem." + s

    def hem(u, v):
        q = tau * u
        center = (a - Z * 0.846).lerp(a + Z * 0.319, v) + pt(side * 0.191, 0.011, 0) * (
            1 - v
        )
        r = (
            0.231
            - 0.023 * v
            + 0.021 * cos(16 * q - 3 * v)
            + 0.009 * sin(29 * q + v * 7)
        )
        return center + pt(
            side * r * sin(q),
            r * 1.311 * cos(q),
            (0.053 * cos(q) + 0.027 * sin(17 * q) + 0.012 * sin(49 * q)) * (1 - v) ** 2,
        )

    patch(
        "Skirt",
        hem,
        92,
        41,
        front,
        lambda u, v: (161 + 29 * sin(tau * u) + 6 * cos(14 * v), 742 - 207 * v),
    )
    for v in (0.071, 0.098, 0.143):
        tube(lambda u: hem(u, v), 0.0033, gold, 91)
    for j in range(26):
        tube(lambda t: hem((j + t) / 26, 0.118 + 0.019 * cos(t * tau)), 0.0026, silk, 9)
        tube(lambda t: hem((j + 0.5) / 26, 0.059 + 0.086 * t), 0.0021, gold, 5)
    for j in range(51):
        u = rng.random()
        d = rng.uniform(0.014, 0.061)
        tube(lambda t: hem(u + 0.007 * t, 0) - Z * d * t, 0.0029, braid[0], 4)
# A real hollow vessel, moulded in three courses around a shallow
# water surface. Each bay has its own worn standing saint.
brush.bone = "Font"


def radial(u, r, z):
    return pool + pt(r * sin(tau * u), r * cos(tau * u), z)


def vessel(u, v):
    r, z = at(
        v,
        [
            (0, -0.661),
            (0.327, -0.651),
            (0.49, -0.601),
            (0.603, -0.531),
            (0.681, -0.46),
            (0.689, -0.409),
            (0.674, -0.389),
            (0.7, -0.339),
            (0.714, -0.109),
            (0.742, -0.079),
            (0.765, -0.058),
            (0.771, 0.012),
            (0.761, 0.029),
            (0.611, 0.026),
            (0.587, 0.011),
            (0.581, -0.129),
            (0.451, -0.289),
            (0, -0.329),
        ],
    )
    return radial(
        u, r + 0.0034 * cos(21 * tau * u + 6 * v), z + 0.0027 * sin(34 * tau * u)
    )


patch(
    "Font",
    vessel,
    151,
    53,
    front,
    lambda u, v: (334 + 71 * cos(tau * u * 6), 547 - 173 * v),
)
for v in (0.252, 0.284, 0.457, 0.526, 0.574, 0.603, 0.639, 0.719, 0.746, 0.81):
    tube(
        lambda t: vessel(t, v),
        0.0091,
        stone if v in (0.252, 0.639, 0.719) else slate,
        144,
    )
bays = 16
for j in range(bays):

    def reliefpoint(x, z, r=0):
        return radial((j + x) / bays, 0.709 + 0.041 * z + r, z)

    def arch(t):
        a = pi * t
        return reliefpoint(0.426 * cos(a), -0.239 + 0.141 * sin(a), 0.026)

    tube(arch, 0.0156, slate, 27)
    tube(lambda t: arch(t) + 0.011 * Z, 0.0058, stone, 29)
    for k in range(7):
        bead(arch((1 + k) / 8) + 0.014 * Z, 0.0089, stone)
    p = reliefpoint(-0.5, -0.374, 0.017)
    tube(lambda t: p + 0.167 * t * Z, lambda t: 0.015 + 0.004 * sin(11 * t), stone, 16)
    for k in range(3):
        ring(
            p + Z * (0.146 + 0.009 * k),
            X * (0.024 + 0.003 * k),
            Y * (0.024 + 0.003 * k),
            0.0051,
            slate,
            12,
        )
    # The miniature icon has a halo, two folded arms and a face in
    # profile. Vary the gesture and depth of erosion around the bowl.
    ray = (reliefpoint(0, 0) - pool).normalized()
    tangent = ray.cross(Z)
    face = reliefpoint(0.031 * sin(j), -0.184, 0.019)
    ring(face, 0.039 * tangent, 0.041 * Z, 0.0041, gold, 21)
    oval(face + 0.009 * ray, tangent * 0.024, 0.023 * ray, 0.032 * Z, stone, 11)
    oval(face + 0.029 * ray, tangent * 0.006, 0.009 * ray, 0.011 * Z, stone, 8)
    for s in (-1, 1):
        oval(
            face + 0.029 * ray + s * tangent * 0.01 + Z * 0.008,
            tangent * 0.007,
            ray * 0.004,
            Z * 0.0035,
            slate,
            7,
        )
        tube(
            lambda t: face
            + tangent * s * (0.027 + 0.009 * sin(7 * t))
            + 0.02 * ray
            + Z * (0.016 - 0.087 * t),
            0.0071,
            slate,
            9,
        )
    tube(
        lambda t: face + tangent * 0.017 * (t - 0.5) + 0.03 * ray - 0.014 * Z,
        0.0023,
        slate,
        5,
    )

    def habit(u, v):
        return reliefpoint(
            (0.148 + 0.174 * v + 0.033 * cos(8 * tau * u + 5 * v)) * sin(tau * u),
            -0.214 - 0.158 * v,
            0.023 + 0.042 * cos(tau * u) + 0.013 * cos(6 * tau * u + 2 * v),
        )

    patch(
        "Votive",
        habit,
        23,
        11,
        front,
        lambda u, v: (360 + 8 * cos(tau * u), 458 + 36 * v),
    )
    for side in (-1, 1):
        path = [
            reliefpoint(x * side, z, 0.066)
            for x, z in (
                (0.081, -0.213),
                (0.166, -0.241),
                (0.146, -0.291),
                (0.012, -0.236 - 0.033 * sin(j)),
            )
        ]
        tube(
            lambda t: wave(path, t),
            lambda t: 0.016 - 0.008 * t,
            slate if j % 3 else stone,
            12,
        )
        bead(path[-1], 0.012, stone)
    for k in range(5):
        p = reliefpoint(rng.uniform(-0.457, 0.457), rng.uniform(-0.407, -0.362), 0.018)
        bead(p, rng.uniform(0.003, 0.019), rng.choice([stone, slate]))
brush.bone = "Water"


def surface(u, v):
    return radial(
        u,
        0.596 * v,
        0.003 * sin(v * 52 + tau * u) * sin(pi * v)
        + 0.002 * sin(6 * tau * u + 24 * v) * v,
    )


patch(
    "Black water",
    surface,
    94,
    49,
    front,
    lambda u, v: (357 + 132 * v * sin(tau * u), 333 + 8 * cos(tau * u) * v),
)
for j in range(31):
    u = rng.random()
    v = rng.uniform(0.101, 0.971)
    tube(
        lambda t: surface(u + t * 0.124, v + 0.004 * cos(31 * t)),
        lambda t: 0.0004 + 0.0017 * sin(pi * t),
        rng.choice([wavelet, sea, sea, stone]),
        18,
    )
# Nine wet braids. Strand pairs cross in front then behind a third
# strand. Each tassel continues swinging below the horizontal halo.
for j, b in enumerate(braids):
    length = 0.787 - 0.047 * abs(j - 4) - 0.039 * sin(7 * j)

    def strand(t, c):
        a = t * 61 + c * tau / 3
        return b + pt(0.022 * sin(a), 0.011 * sin(2 * a), -length * t)

    for k in range(3):
        brush.bone = f"Braid.{j}" if not k else f"Lock.{j}"
        for c in range(3):
            split = 0.313 / length
            lo, hi = [(0, split + 0.009), (split - 0.009, 0.856), (0.856, 0.917)][k]

            def rope(t):
                return strand(lo + (hi - lo) * t, c)

            tube(rope, 0.017 if k < 2 else 0.012, braid[c], 37 if k < 2 else 6)
            if k < 2:
                tube(lambda t: rope(t) + toward * 0.016, 0.0019, braid[3], 34)
    oval(b - Z * 0.313, 0.033 * X, 0.021 * Y, 0.031 * Z, braid[1], 12)
    p = b - 0.879 * length * Z
    for k in range(3):
        ring(p - 0.011 * k * Z, 0.033 * X, 0.023 * Y, 0.0051, gold, 14)
    for k in range(15):
        x = rng.uniform(-0.026, 0.026)
        z = rng.uniform(0.098, 0.151)
        tube(
            lambda t: p
            + pt(x + 0.006 * sin(6 * t + k), 0.016 * cos(4 * t + k), -z * t),
            lambda t: 0.0039 - 0.0036 * t,
            braid[k % 4],
            8,
        )
brush.bone = "Halo"
center = pool - Z * 0.872
ring(center, 0.498 * X, 0.466 * Y, 0.017, iron, 94)
ring(center + Z * 0.011, 0.503 * X, 0.471 * Y, 0.0038, gold, 91)
for j in range(12):
    theta = j * tau / 12
    p = center + pt(0.498 * sin(theta), 0.466 * cos(theta), 0)
    arm = pt(cos(theta), -sin(theta), 0)
    tube(lambda t: p + Z * (0.027 - 0.139 * t), lambda t: 0.014 - 0.012 * t, iron, 12)
    tube(lambda t: p + arm * (t - 0.5) * 0.097 - Z * 0.043, 0.0081, iron, 8)
    bead(p, 0.017, gold)
    for s in (-1, 1):
        tube(
            lambda t: p
            + arm * s * (0.01 + 0.037 * t)
            - Z * (0.054 + 0.009 * sin(pi * t) - 0.014 * t),
            0.0042,
            iron,
            8,
        )
brush.bone = "Spine"


def torso(u, v):
    r, d, y, z = at(
        v,
        [
            (0.467, 0.282, -0.174, 0.948),
            (0.591, 0.387, -0.156, 1.317),
            (0.511, 0.398, -0.146, 1.578),
            (0.489, 0.407, -0.117, 1.763),
            (0.398, 0.279, -0.108, 1.866),
            (0.216, 0.171, -0.091, 2.036),
            (0.163, 0.141, -0.092, 2.127),
        ],
    )
    r += 0.016 * cos(23 * tau * u + 2 * v)
    return pt(
        r * sin(tau * u), y + (d + 0.011 * cos(15 * tau * u - 3 * v)) * cos(tau * u), z
    )


patch(
    "Habit", torso, 95, 42, front, lambda u, v: (246 + 43 * sin(tau * u), 283 - 71 * v)
)


def mantle(u, v):
    a = tau * u
    d = 0.404 - 0.167 * v + 0.026 * sin(13 * tau * u + v)
    return pt(
        (d + 0.181 * (1 - v)) * sin(a),
        -0.148 + d * cos(a) - 0.059 * v,
        1.681
        + 0.429 * v
        + (0.106 * cos(a) + 0.06 * sin(14 * a)) * (1 - v)
        - 0.157 * v * max(cos(a), 0),
    )


patch(
    "Mantle",
    mantle,
    113,
    37,
    front,
    lambda u, v: (279 + 38 * sin(tau * u), 206 - 33 * v),
)
lacework(lambda t: mantle(t, 0), 41, 0.041)
for v in (0.039, 0.089):
    tube(lambda t: mantle(t, v), 0.0039, gold, 95)


def wimple(u, v):
    q = tau * u
    r = (
        0.373
        - 0.189 * v
        + 0.016 * cos(41 * v + 3 * cos(q))
        + 0.004 * sin(11 * tau * u + 37 * v)
    )
    return pt(
        0.027 + r * sin(q),
        -0.056 + r * cos(q),
        1.876 + 0.201 * v - (0.137 - 0.121 * v) * cos(q) + 0.024 * sin(q * 2 - 3 * v),
    )


patch(
    "Wimple",
    wimple,
    86,
    53,
    front,
    lambda u, v: (405 + 14 * sin(tau * u), 207 - 25 * v),
)
lacework(lambda t: wimple(t, 0.024), 34, 0.039)
for j in range(8):
    tube(
        lambda t: wimple(t, 0.049 + 0.128 * j + 0.027 * cos(tau * t + j)),
        0.0041,
        lace if j in (0, 1) else silk,
        71,
    )
for side in (-1, 1):
    brush.bone = "Arm." + str(side)
    a = arms[str(side)][0]

    def shoulder(u, v):
        angle = tau * u
        r = (0.226 + 0.012 * cos(11 * angle + 3 * v)) * sin(0.577 * pi * v)
        return a + pt(
            side * r * cos(angle),
            r * sin(angle),
            0.171 * cos(0.617 * pi * v) + 0.019 * sin(12 * angle + v) * v,
        )

    patch(
        "Epaulet",
        shoulder,
        67,
        17,
        front,
        lambda u, v: (221 + 16 * cos(tau * u), 217 + 46 * v),
    )
    lacework(lambda t: shoulder(t, 0.971), 27, 0.021)
    tube(lambda t: shoulder(t, 0.814), 0.0041, silk, 61)
brush.bone = "Cross"
p = pt(0.041, 0.364, 1.674)
for side in (-1, 1):
    tube(lambda t: p + pt(0.139 * t * side, -0.129 * t, 0.189 * t), 0.0047, gold, 15)
for a, b, r in [
    (p - Z * 0.112, p + Z * 0.083, 0.0097),
    (p - X * 0.069, p + X * 0.069, 0.0091),
]:
    tube(lambda t: a.lerp(b, t), r, gold, 13)
    for o in [a, b]:
        bead(o, 0.017, gold)
        bead(o + toward * 0.011, 0.008, lace)
ring(p, X * 0.032, Z * 0.032, 0.0043, gold)
bead(p, 0.021, iron)
bead(p + toward * 0.014, 0.011, pearl)
# Deep pleats under the black veil, with the high scalloped lace
# pointed at the forehead and the gauze falling over each shoulder.
brush.bone = "Head"


def veil(u, v):
    q = (u - 0.5) * pi
    r = 0.251 + 0.045 * v + 0.013 * cos(q * 17 + v)
    return crown + pt(
        r * sin(q),
        0.148 - 0.126 * v + 0.023 * sin(q * 8),
        r * cos(q) - 0.067 + 0.012 * v,
    )


def cap(u, v):
    q = (u - 0.5) * pi
    r = (0.266 + 0.022 * v + 0.011 * cos(17 * q + v)) * cos(v * pi * 0.444)
    return crown + pt(
        r * sin(q), 0.171 - 0.489 * sin(v * pi * 0.489), r * cos(q) - 0.036 - 0.073 * v
    )


patch("Coif", cap, 68, 31, front, lambda u, v: (359 + 34 * u, 33 + 20 * v))
patch("Overveil", veil, 78, 17, front, lambda u, v: (334 + 53 * u, 38 + 17 * v))
lacework(lambda t: veil(t, 0.021), 28, 0.033)
tube(lambda t: veil(t, 0.341), 0.0047, lace, 69)


def train(u, v):
    # A single cloth panel folds over the coif and clears the
    # shoulders. Keep the grain continuous across the crown.
    q = pi * (0.087 + 0.826 * u)
    r = 0.239 + 0.069 * v + 0.017 * cos(27 * q + v * 4)
    start = cap(0.039 + 0.922 * u, 0.259)
    mid = crown + pt(-r * cos(q), 0.065 - 0.481 * sin(q), 0.087 - 0.023 * cos(14 * q))
    slope = crown + pt(
        -r * cos(q), -0.039 - 0.51 * sin(q), -0.237 + 0.029 * sin(13 * q)
    )
    end = crown + pt(
        -r * cos(q),
        -0.016 - 0.517 * sin(q),
        -0.456 - 0.041 * cos(12 * q) - 0.032 * sin(7 * q),
    )
    return wave([start, mid, slope, end], v)


for i in range(3):
    lacework(lambda t: train(t, 0.837 + 0.067 * i), 29, 0.019)


def badge(x, z):
    return train(0.503 + x, 0.532 + z) - toward * 0.008


for sign in (-1, 1):
    tube(lambda t: badge(0.113 * sign * t, 0.019), 0.0043, gold, 17)
    tube(
        lambda t: badge(0.046 * sign * sin(tau * t), 0.167 * cos(tau * t)),
        0.0036,
        silk,
        29,
    )
tube(lambda t: badge(0, -0.258 + 0.591 * t), 0.0056, gold, 21)
bead(badge(0, 0), 0.013, gold)
patch("Trailing veil", train, 93, 41, front, lambda u, v: (231 + 36 * u, 192 + 86 * v))
lacework(lambda t: train(t, 1), 28, 0.014)
for side in (-1, 1):
    brush.bone = "Veil." + str(side)
    for j in range(2):

        def drape(u, v):
            r = 0.183 + 0.041 * v + 0.021 * cos(23 * u + 2 * v) + 0.023 * j
            return crown + pt(
                side * (r + 0.141 * v * u + 0.047 * (1 - v) * sin(pi * u)),
                0.161
                + 0.093 * v
                - 0.31 * u * (1 - 0.47 * v)
                + 0.031 * cos(21 * u + 4 * v)
                - 0.041 * j,
                0.107
                - (0.614 + 0.071 * j + 0.089 * sin(2 * u) + 0.021 * cos(21 * u)) * v,
            )

        patch(
            "Drop lace",
            drape,
            45,
            31,
            front,
            lambda u, v: (311 + 27 * u, 113 + 131 * v),
        )
        lacework(lambda t: drape(t, 0.991), 14, 0.027)
        lacework(lambda t: drape(0.012, t), 19, 0.019, -side * X)
        for k in range(4):
            tube(
                lambda t: drape(0.03 + 0.259 * k, t),
                0.0031,
                lace if k == 0 else silk,
                27,
            )
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s
    arm = arc(
        a,
        e,
        lambda u, v: 0.154
        + 0.013 * cos(9 * tau * v + 4 * u)
        + 0.009 * cos(2 * tau * v + 27 * u),
        X,
    )
    patch(
        "Hung elbow",
        arm,
        33,
        57,
        front,
        lambda u, v: (221 + 16 * sin(tau * v), 217 + 47 * u),
    )

    def elbow(u, v):
        angle = tau * u
        r = (
            0.169 + 0.014 * cos(8 * angle + 7 * v) + 0.012 * sin(24 * v + 3 * angle)
        ) * sin(pi * v)
        return e + pt(r * sin(angle), r * cos(angle), 0.176 * cos(pi * v))

    patch(
        "Gather",
        elbow,
        53,
        24,
        front,
        lambda u, v: (221 + 17 * sin(tau * u), 222 + 39 * v),
    )
    brush.bone = "Forearm." + s
    sleeve = arc(
        e,
        w,
        lambda u, v: 0.154
        - 0.024 * u
        + 0.017 * sin(8 * tau * v + 7 * u)
        + 0.009 * cos(2 * tau * v + 23 * u),
        X,
    )
    tip = 0.611 if sign < 0 else 0.886
    patch(
        "Sleeve",
        lambda u, v: sleeve(tip * u, v),
        27,
        52,
        front,
        lambda u, v: (217 + 17 * cos(tau * v), 247 + 29 * u),
    )
    for j in range(3):
        tube(
            lambda t: sleeve(0.31 + 0.026 * j + 0.014 * sin(5 * tau * t), t),
            0.0039,
            silk if j != 1 else gold,
            47,
        )
    for j in range(4):
        k = tip + 0.026 * j
        tube(lambda t: sleeve(k, t), 0.0091, lace if j == 3 else silk, 49)
    lacework(lambda t: sleeve(k, t), 17, 0.029, (w - e).normalized())
    skinarm = arc(
        e, w, lambda u, v: 0.127 - 0.071 * u + 0.004 * cos(7 * tau * v + 3 * u), X
    )
    patch(
        "Forearm",
        skinarm,
        32,
        36,
        front,
        lambda u, v: (122 + 5 * cos(tau * v), 131 - 19 * u),
    )
    for j in range(6):
        fold(
            lambda t: skinarm(0.729 + 0.253 * t, 0.127 * j + 0.016 * sin(11 * t + j)),
            0.0031,
            skin,
        )
    brush.bone = "Cuff." + s

    def tail(u, v):
        a = u * pi
        return (
            w
            + pt(
                sign * (0.142 * sin(a) + 0.074 * v + 0.026 * cos(37 * u + v)),
                0.153 * cos(a) + 0.037 * sin(17 * u + v) - 0.039 * v,
                -0.017 - v * (0.486 + 0.087 * sin(a) + 0.041 * sin(23 * u)),
            )
            - 0.137 * toward
        )

    patch(
        "Dripping sleeve",
        tail,
        39,
        27,
        front,
        lambda u, v: (621 + 21 * u, 353 + 82 * v),
    )
    lacework(lambda t: tail(t, 0.996), 17, 0.034)
    lacework(lambda t: tail(0.011, t), 22, 0.027)
    for i in range(4):
        tube(lambda t: tail(0.017 + 0.021 * i, t), 0.0047, silk if i % 2 else lace, 29)
    for j in range(9):
        u = rng.random()
        z = rng.uniform(0.024, 0.124)
        tube(lambda t: tail(u, 1) - t * z * Z, 0.0016, sea, 6)
        bead(tail(u, 1) - z * Z, 0.0034, foam)
    brush.bone = "Hand." + s
    oval(w, X * 0.065, Y * 0.066, Z * 0.063, skin, 20)
    tube(lambda t: w.lerp(h, t), lambda t: 0.062 + 0.014 * sin(pi * t), skin, 17)
    oval(h, 0.113 * X, 0.084 * Y, 0.049 * Z, skin, 24)
    for j, d in enumerate(digits):
        joint = h + pt((j - 1.5) * 0.049, 0.037, -0.007)
        bulge = w + pt((j - 1.5) * 0.021, 0.011, 0.044)
        tube(
            lambda t: bulge.lerp(joint, t) + Z * 0.041 * t,
            lambda t: 0.004 + 0.013 * t,
            skin,
            21,
        )
        if sign < 0:
            path = [
                joint,
                h + pt(-0.103 + 0.044 * j, 0.066 + 0.014 * j, -0.014),
                h
                + pt(
                    -0.113 + 0.049 * j,
                    0.104 + 0.012 * j,
                    -0.054 - 0.011 * sin(pi * j / 3),
                ),
                h + pt(-0.121 + 0.052 * j, 0.116 + 0.009 * j, -0.091),
                h
                + pt(
                    -0.141 + 0.066 * j,
                    0.123 + 0.011 * j,
                    -0.113 - 0.014 * sin(j * 2.49),
                ),
            ]
            if j == 2:
                path = [
                    joint,
                    h + pt(0.001, 0.079, -0.036),
                    grip + pt(0.002, 0.022, 0.076),
                    grip + pt(-0.004, 0.021, 0.033),
                    grip + pt(-0.009, 0.008, 0.012),
                ]
        else:
            path = [
                joint,
                h + pt(-0.091 + 0.056 * j, 0.081 - 0.028 * j, -0.013),
                h + pt(-0.086 + 0.062 * j, 0.133 - 0.033 * j, -0.051),
                h + pt(-0.067 + 0.061 * j, 0.128 - 0.031 * j, -0.104),
                h + pt(-0.054 + 0.058 * j, 0.117 - 0.03 * j, -0.126 + 0.012 * j),
            ]
        brush.bone = d + "." + s

        def digit(t):
            return wave(path, t)

        tube(digit, lambda t: 0.028 - 0.016 * t + 0.002 * cos(8 * pi * t), skin, 21)
        for k in (1, 2, 3):
            p = path[k]
            r = 0.026 - k * 0.003
            oval(p, X * r, Y * r, Z * r, skin, 13)
            x = (path[k + 1] - path[k - 1]).normalized()
            b = x.cross(X).normalized() * r
            for n in (-0.004, 0.004):
                ring(p + n * x, b, x.cross(b), 0.0013, crease, 12)
            bead(p + b * 0.971, 0.006, tawny)
        tail = path[-1]
        tube(
            lambda t: tail
            + pt(
                -0.023 * t if sign < 0 else -0.004 * t,
                0.014 * sin(pi * t) - 0.009 * t,
                -0.072 * t,
            ),
            lambda t: 0.015 - 0.014 * t,
            horn,
            13,
        )
        for k in (-1, 1):
            tube(
                lambda t: tail
                + pt(
                    k * 0.006 * (1 - t) + (-0.023 * t if sign < 0 else -0.004 * t),
                    0.012 * (1 - t) + 0.014 * sin(pi * t) - 0.009 * t,
                    -0.069 * t,
                ),
                0.0014,
                tawny,
                9,
            )
    brush.bone = "Thumb." + s
    path = (
        [
            h + pt(0.047, 0.007, -0.009),
            h + pt(0.069, 0.04, -0.077),
            grip + pt(0.036, -0.038, 0.034),
            grip + pt(0.004, -0.017, 0.008),
        ]
        if sign < 0
        else [
            h + pt(-0.052, 0, -0.014),
            h + pt(-0.107, 0.041, -0.028),
            h + pt(-0.128, 0.142, -0.038),
            h + pt(-0.106, 0.165, -0.076),
        ]
    )
    tube(lambda t: wave(path, t), lambda t: 0.046 - 0.027 * t, skin, 19)
    for p in path[1:-1]:
        bead(p, 0.029, skin)
    tube(
        lambda t: path[-1] + pt(-0.021 * t, 0.007 * sin(pi * t), -0.042 * t),
        lambda t: 0.016 - 0.015 * t,
        horn,
        11,
    )
brush.bone = "Pinch"
bead(grip, 0.023, towel)


def cloth(u, v):
    q = tau * u
    r = 0.019 + 0.141 * v**0.63 + 0.011 * sin(9 * q + 4 * v) * v
    return grip + pt(
        r * sin(q),
        r * cos(q) * 0.449 + 0.031 * v * cos(6 * q + 2 * v),
        -(0.716 + 0.06 * cos(3 * q) + 0.039 * sin(q)) * v,
    )


brush.bone = "Towel"
linen = patch(
    "Dry towel",
    cloth,
    76,
    42,
    front,
    lambda u, v: (64 + 11 * sin(tau * u), 209 + 103 * v),
)
edge = linen.vertex_groups.new(name="Fringe")
for i in range(43):
    amount = smooth((i - 14) / 12)
    row = list(range(77 * i, 77 * (i + 1)))
    linen.vertex_groups[0].add(row, 1 - amount, "REPLACE")
    edge.add(row, amount, "REPLACE")
brush.bone = "Fringe"
for v in (0.756, 0.799, 0.882, 0.973):
    tube(lambda u: cloth(u, v), 0.0034, towel, 81)
for j in range(2):
    tube(
        lambda u: cloth(u, 0.841 + 0.027 * sin(19 * tau * u + pi * j)),
        0.0024,
        silk,
        127,
    )
lacework(lambda t: cloth(t, 1), 31, 0.017)
# The hand below the surface. The curling column is one skin, so
# when she lifts the towel the water stretches without opening gaps.
brush.bone = "Surge.0"
oval(pool + Z * 0.073, X * 0.098, Y * 0.052, Z * 0.102, wet, 24)
for j in range(5):
    x = (j - 1.5) * 0.045
    h = [0.286, 0.313, 0.304, 0.251, 0.177][j]
    path = (
        [
            pt(0.73 * x, 0, 0.127),
            pt(x, 0.003, h - 0.089),
            pt(1.31 * x, 0.027, h - 0.046),
            pt(1.49 * x, 0.067, h - 0.013),
            pt(1.46 * x, 0.094, h),
        ]
        if j < 4
        else [
            pt(0.061, 0, 0.044),
            pt(0.106, 0.004, 0.062),
            pt(0.146, 0.044, 0.103),
            pt(0.153, 0.081, 0.147),
            pt(0.153, 0.106, 0.151),
        ]
    )

    def finger(t):
        return pool + wave(path, t)

    tube(finger, lambda t: 0.024 - 0.011 * t + 0.002 * cos(tau * 3 * t), wet, 17)
    tube(
        lambda t: finger(t) + toward * (0.023 - 0.01 * t),
        lambda t: 0.0031 * (1 - t),
        foam,
        11,
    )
    bead(finger(1), 0.0124, foam)
    for p in path[1:-1]:
        bead(pool + p, 0.019, wet)
        bead(pool + p + X * 0.019, 0.003, shine)
parts = [linen]


def surge(name, fn, n, m, mat):
    o = brush.grid(name, fn, n, m, mat)
    layers = [o.vertex_groups[0]] + [
        o.vertex_groups.new(name=f"Surge.{k}") for k in range(1, 8)
    ]
    for i in range(m + 1):
        row = list(range(i * (n + 1), (i + 1) * (n + 1)))
        layers[0].remove(row)
        k = min((7 * i) // m, 6)
        fraction = 7 * i / m - k
        for grp, weight in [(k, 1 - fraction), (k + 1, fraction)]:
            if weight > 0:
                layers[grp].add(row, weight, "REPLACE")
    parts.append(o)


def wake(u, v):
    q = u * tau
    r = 0.064 + 0.071 * v + 0.018 * sin(11 * q + 21 * v) + 0.014 * cos(8 * q - 21 * v)
    return pool + pt(r * sin(q), r * cos(q), 0.014 - 0.071 * v)


surge("Reaching", wake, 54, 42, wet)
for j in range(13):
    surge(
        "Foam",
        lambda u, v: wake(
            (j + 0.097 * u + 0.712 * v + 0.036 * sin(17 * v + j)) / 13, v
        ),
        2,
        35,
        foam if j % 2 else wavelet,
    )
for j in range(17):
    brush.bone = f"Spray.{j}"
    p = pool + pt(0.009 * sin(j), 0.009 * cos(j), 0)
    oval(p, 0.011 * X, 0.012 * Y, 0.023 * Z, foam, 11)
    for k in range(4):
        bead(
            p
            + pt(
                rng.uniform(-0.026, 0.026),
                rng.uniform(-0.04, 0.04),
                rng.uniform(-0.051, 0.051),
            ),
            rng.uniform(0.002, 0.007),
            shine,
        )
bpy.ops.object.select_all(action="DESELECT")
for obj in parts + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
lowpoints = {n: [] for n in ["Hem.-1", "Hem.1"] + [f"Lock.{j}" for j in range(9)]}
for v in body.data.vertices:
    if not v.groups or v.co.z > 0.711:
        continue
    name = body.vertex_groups[v.groups[0].group].name
    if name in lowpoints:
        lowpoints[name].append(v.co.copy() - rig.data.bones[name].head_local)


def pose(name, t, p, key, beat):
    # Ask for a name. The fingers just manage to surface and she
    # draws the linen away with a laugh.
    glance = beat("Idle", 0.019, 0.166, 0.241, 0.439)
    ask = beat("Idle", 0.169, 0.32, 0.429, 0.587)
    reach = beat("Idle", 0.314, 0.487, 0.529, 0.731)
    tease = beat("Idle", 0.424, 0.579, 0.632, 0.813)
    laugh = beat("Idle", 0.581, 0.691, 0.789, 0.971)
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = float(name == "Idle") * sin(3 * p)
    # Wind up in a low crouch, yank the towel skyward and recoil
    # against the font as the reaching hand goes over its lip.
    bait = beat("Attack", 0.014, 0.139, 0.196, 0.311)
    setdown = beat("Attack", 0.093, 0.236, 0.286, 0.421)
    snap = beat("Attack", 0.212, 0.369, 0.433, 0.597)
    cast = beat("Attack", 0.331, 43 / 82, 0.546, 0.683)
    lunge = beat("Attack", 0.353, 0.507, 0.574, 0.734)
    recoil = beat("Attack", 0.553, 0.661, 0.71, 0.824)
    drain = beat("Attack", 0.706, 0.819, 0.894, 0.981)
    shock = beat("Hit", 0, 0.172, 0.219, 0.441)
    slosh = beat("Hit", 0.124, 0.367, 0.477, 0.731)
    brace = beat("Hit", 0.398, 0.652, 0.773, 0.966)
    # Dangle the towel over the basin twice, then pull it away.
    promise = beat("Victory", 0.02, 0.221, 0.692, 0.838)
    dip = beat("Victory", 0.113, 0.266, 0.31, 0.451) + beat(
        "Victory", 0.409, 0.563, 0.617, 0.733
    )
    stretch = beat("Victory", 0.241, 0.387, 0.431, 0.521) + beat(
        "Victory", 0.512, 0.668, 0.731, 0.872
    )
    deny = beat("Victory", 0.635, 0.829)
    cackle = beat("Victory", 0.757, 0.927)
    # The empty towel drifts clear as the abbess buckles and
    # comes to rest over the water.
    stagger = beat("Yield", 0.014, 0.206, 0.319, 0.541)
    sag = beat("Yield", 0.137, 0.563)
    collapse = beat("Yield", 0.407, 0.886)
    sigh = beat("Yield", 0.689, 0.796, 0.87, 0.994)
    chuckle = (laugh + cackle) * sin(13 * p)
    sway = (
        0.12 * stride
        + 0.049 * breath
        - 0.203 * glance
        + 0.174 * ask
        - 0.157 * reach
        + 0.164 * tease
        - 0.181 * laugh
        + 0.044 * chuckle
        + 0.264 * bait
        - 0.123 * setdown
        - 0.374 * snap
        + 0.376 * lunge
        - 0.284 * recoil
        + 0.161 * drain
        + 0.347 * shock
        - 0.23 * slosh
        + 0.156 * brace
        + 0.119 * promise
        + 0.203 * dip
        - 0.181 * stretch
        - 0.23 * deny
        + 0.137 * cackle
        - 0.307 * stagger
        + 0.217 * sag
        - 0.087 * collapse
    )
    shift = pt(
        0.51 * sway,
        0.033 * stride**2
        + 0.073 * glance
        + 0.041 * ask
        - 0.064 * tease
        + 0.113 * bait
        - 0.146 * setdown
        - 0.046 * snap
        + 0.211 * lunge
        - 0.14 * recoil
        + 0.061 * drain
        - 0.111 * shock
        + 0.117 * slosh
        - 0.07 * brace
        + 0.074 * promise
        + 0.061 * dip
        - 0.047 * stretch
        - 0.09 * deny
        + 0.035 * stagger
        - 0.083 * sag
        + 0.153 * collapse,
        -0.094 * walk
        + 0.041 * stride**2
        + 0.013 * breath
        - 0.046 * glance
        - 0.03 * ask
        - 0.041 * tease
        - 0.036 * laugh
        + 0.017 * chuckle
        - 0.064 * bait
        - 0.103 * setdown
        + 0.011 * snap
        - 0.124 * lunge
        - 0.063 * recoil
        - 0.071 * drain
        - 0.077 * shock
        - 0.078 * slosh
        - 0.041 * brace
        - 0.063 * promise
        - 0.047 * dip
        + 0.042 * stretch
        - 0.033 * deny
        - 0.081 * stagger
        - 0.141 * sag
        - 0.14 * collapse
        - 0.022 * sigh,
    )
    contacts = {}
    for s, (a, k, h) in legs.items():
        side = int(s)
        phase = p + pi * (side > 0)
        step = walk * max(0, sin(phase)) ** 2
        front = beat("Attack", 0.211, 0.364, 0.729, 0.914) if side > 0 else 0
        lift = (
            (
                beat("Attack", 0.211, 0.259, 0.31, 0.364)
                + beat("Attack", 0.729, 0.793, 0.843, 0.914)
            )
            if side > 0
            else 0
        )
        foot = h + pt(
            side * (0.039 * step + 0.084 * collapse),
            -0.188 * walk * cos(phase) + 0.286 * front,
            0.104 * step + 0.121 * lift,
        )
        contacts[s] = foot
        limit = (
            foot.z
            - a.z
            + sqrt(
                max(
                    0.0001,
                    ((k - a).length + (h - k).length - 0.002) ** 2
                    - (foot - a - shift).xy.length_squared,
                )
            )
        )
        shift.z = min(shift.z, limit)
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        side = int(s)
        dest = contacts[s] - shift
        axis = (dest - a).normalized()
        pole = toward + 0.776 * side * X
        perp = (pole - axis * pole.dot(axis)).normalized()
        span = (dest - a).length
        along = ((k - a).length_squared - (h - k).length_squared + span**2) / (2 * span)
        knee = (
            a
            + axis * along
            + perp * sqrt(max(0.00001, (k - a).length_squared - along**2))
        )
        up = (k - a).rotation_difference(knee - a)
        low = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, up)
        key("Shin." + s, up.inverted() @ low, up.inverted() @ (knee - a) - (k - a))
        key("Foot." + s, low.inverted(), low.inverted() @ (dest - knee) - (h - k))
        n = "Hem." + s
        q = Q(X, -0.144 * side * stride - 0.06 * lunge - 0.204 * sag) @ Q(
            Y, -side * (0.113 * walk + 0.141 * lunge + 0.323 * sag)
        )
        follow = 0.351 * (dest - h) + 0.227 * (knee - k)
        low = (
            rig.data.bones[n].head_local.z
            + shift.z
            + follow.z
            + min((q @ v).z for v in lowpoints[n])
        )
        key(n, q, follow + Z * max(0.016 - low, 0))
    yaw = (
        0.44 * sway
        - 0.087 * stride
        + 0.106 * glance
        - 0.073 * ask
        + 0.096 * bait
        - 0.103 * snap
        + 0.128 * cast
        + 0.117 * shock
        - 0.091 * brace
        + 0.081 * dip
        - 0.081 * deny
        + 0.113 * stagger
        - 0.139 * collapse
    )
    pitch = (
        0.031 * breath
        + 0.019 * walk
        + 0.117 * glance
        - 0.044 * ask
        - 0.052 * tease
        + 0.071 * bait
        + 0.021 * setdown
        - 0.083 * snap
        + 0.171 * lunge
        - 0.066 * recoil
        + 0.11 * drain
        - 0.129 * shock
        + 0.116 * slosh
        + 0.031 * brace
        + 0.057 * promise
        + 0.047 * dip
        - 0.051 * stretch
        - 0.071 * deny
        + 0.143 * stagger
        + 0.137 * sag
        + 0.231 * collapse
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, 0.417 * sway)
    key("Spine", spine)
    key("Cross", spine.inverted() @ Q(X, -0.069 - 0.167 * pitch) @ Q(Y, -0.313 * sway))
    head = (
        Q(
            Z,
            -yaw * 0.61
            - 0.224 * stride
            - 0.297 * glance
            + 0.311 * ask
            - 0.227 * reach
            + 0.181 * tease
            + 0.173 * laugh
            - 0.247 * bait
            - 0.157 * snap
            + 0.144 * lunge
            - 0.273 * recoil
            + 0.207 * drain
            + 0.371 * shock
            - 0.349 * slosh
            + 0.17 * brace
            - 0.241 * promise
            - 0.217 * dip
            + 0.194 * stretch
            + 0.354 * deny
            - 0.219 * stagger
            + 0.279 * sag
            - 0.471 * collapse,
        )
        @ Q(
            X,
            0.103
            + 0.053 * stride
            + 0.298 * glance
            - 0.133 * ask
            + 0.224 * reach
            - 0.126 * tease
            - 0.237 * laugh
            + 0.114 * chuckle
            + 0.178 * bait
            + 0.267 * setdown
            - 0.331 * snap
            + 0.069 * lunge
            - 0.211 * recoil
            + 0.291 * drain
            - 0.39 * shock
            + 0.277 * slosh
            - 0.162 * brace
            + 0.144 * promise
            + 0.237 * dip
            - 0.143 * stretch
            - 0.26 * deny
            + 0.281 * stagger
            - 0.093 * sag
            + 0.34 * collapse
            + 0.077 * sigh,
        )
        @ Q(
            Y,
            -0.284
            + 0.141 * stride
            + 0.317 * glance
            - 0.146 * ask
            + 0.243 * tease
            + 0.273 * bait
            - 0.094 * snap
            + 0.39 * cast
            + 0.631 * shock
            - 0.141 * slosh
            + 0.286 * promise
            + 0.206 * dip
            - 0.094 * deny
            + 0.431 * sag
            + 0.19 * collapse,
        )
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.034 * breath
            + 0.106 * ask
            + 0.064 * tease
            + 0.137 * laugh
            + 0.071 * chuckle
            + 0.117 * snap
            + 0.096 * cast
            + 0.171 * shock
            + 0.111 * stretch
            + 0.137 * cackle
            + 0.067 * sigh,
        ),
    )
    for side in (-1, 1):
        key(
            f"Veil.{side}",
            Q().slerp((spine @ head).inverted(), 0.664)
            @ Q(
                Y,
                -side
                * (0.036 + 0.133 * walk + 0.144 * cast + 0.173 * slosh + 0.14 * sag),
            )
            @ Q(X, -0.101 - 0.159 * stride - 0.154 * lunge - 0.273 * collapse),
        )
    font = (
        Q(Z, 0.316 * sway)
        @ Q(
            X,
            0.034 * stride
            - 0.057 * setdown
            + 0.097 * lunge
            - 0.101 * shock
            + 0.079 * slosh
            + 0.097 * collapse,
        )
        @ Q(Y, 0.253 * sway)
    )
    key("Font", font)
    key(
        "Water",
        font.inverted()
        @ Q(
            X,
            0.031 * stride
            + 0.016 * breath
            + 0.079 * snap
            - 0.107 * cast
            + 0.109 * recoil
            + 0.149 * slosh
            - 0.103 * brace
            + 0.071 * stretch
            + 0.067 * collapse,
        )
        @ Q(Y, 0.067 * sway),
    )
    key(
        "Halo",
        Q(Y, -0.391 * sway) @ Q(X, 0.091 * stride + 0.096 * shock - 0.114 * collapse),
    )
    for j, b in enumerate(braids):
        drift = (
            0.039 * breath
            + 0.066 * stride
            + 0.143 * snap
            - 0.19 * cast
            + 0.139 * recoil
            - 0.12 * slosh
            + 0.087 * stretch
            - 0.073 * deny
        )
        q = Q(X, drift + 0.039 * sin(j * 3 + p) * walk) @ Q(Y, -0.391 * sway)
        twist = Q(X, 0.961 * drift + 0.18 * stride + 0.291 * sag) @ Q(
            Y, -0.277 * sway - 0.041 * cos(j * 3) * walk
        )
        d = pivot + shift + font @ (b - pivot)
        tip = d - font @ q @ (Z * 0.313)
        n = f"Lock.{j}"
        # Sweep the tassels forward as the braid touches stone.
        # Keep the knot attached and clear the floor by bending
        # about the hinge below the halo, never sliding the halves.
        free = font @ q @ twist
        angle = 0.121 + 0.061 * cos(2 * j) + 0.217 * walk + 0.38 * sag

        def brush_angle(x):
            return Q(X, -x) @ free

        def clearance(x):
            row = brush_angle(x).inverted() @ Z
            return tip.z + min(row.dot(v) for v in lowpoints[n])

        if clearance(angle) < 0.016:
            lo, hi = angle, 1.986
            for _ in range(10):
                mid = (lo + hi) / 2
                if clearance(mid) > 0.018:
                    hi = mid
                else:
                    lo = mid
            angle = hi
        key(f"Braid.{j}", q)
        key(n, (font @ q).inverted() @ brush_angle(angle))
    for s, (a, e, w, h) in arms.items():
        side = int(s)
        if side < 0:
            goal = h + pt(
                0.106 * stride
                + 0.137 * glance
                + 0.21 * ask
                - 0.179 * tease
                - 0.062 * laugh
                + 0.341 * bait
                + 0.173 * setdown
                - 0.231 * snap
                - 0.134 * lunge
                + 0.144 * recoil
                + 0.126 * drain
                - 0.207 * shock
                + 0.26 * slosh
                - 0.183 * brace
                + 0.336 * promise
                + 0.194 * dip
                - 0.094 * stretch
                - 0.214 * deny
                - 0.191 * stagger
                + 0.161 * sag
                - 0.119 * collapse,
                -0.117 * stride
                + 0.04 * walk
                - 0.049 * glance
                + 0.184 * ask
                + 0.107 * tease
                + 0.179 * bait
                - 0.061 * setdown
                + 0.119 * snap
                + 0.073 * lunge
                - 0.119 * recoil
                + 0.14 * shock
                + 0.137 * slosh
                + 0.151 * promise
                + 0.073 * stretch
                + 0.116 * deny
                + 0.184 * stagger
                + 0.136 * sag
                + 0.071 * collapse,
                -0.071 * walk
                + 0.083 * stride
                + 0.064 * breath
                - 0.143 * glance
                - 0.147 * ask
                + 0.119 * tease
                + 0.087 * laugh
                + 0.028 * chuckle
                - 0.279 * bait
                - 0.067 * setdown
                + 0.341 * snap
                + 0.167 * lunge
                - 0.164 * recoil
                - 0.139 * drain
                + 0.136 * shock
                - 0.176 * slosh
                + 0.147 * brace
                + 0.138 * promise
                - 0.314 * dip
                + 0.253 * stretch
                + 0.264 * deny
                - 0.194 * stagger
                - 0.312 * sag
                - 0.161 * collapse,
            )
            wrist = (
                Q(
                    Z,
                    -0.37 * sway
                    + 0.279 * ask
                    - 0.391 * tease
                    + 0.41 * bait
                    - 0.537 * snap
                    + 0.413 * cast
                    - 0.117 * recoil
                    - 0.493 * shock
                    + 0.39 * promise
                    + 0.244 * dip
                    - 0.439 * deny
                    + 0.443 * stagger
                    - 0.427 * collapse,
                )
                @ Q(
                    X,
                    0.163 * stride
                    + 0.179 * glance
                    + 0.347 * ask
                    - 0.47 * tease
                    + 0.347 * bait
                    - 0.637 * snap
                    + 0.391 * cast
                    - 0.311 * recoil
                    + 0.393 * shock
                    + 0.31 * dip
                    - 0.346 * deny
                    + 0.49 * sag
                    + 0.34 * collapse,
                )
                @ Q(Y, 0.714 * sway)
            )
        else:
            wrist = spine.inverted() @ font
            goal = hip + spine.inverted() @ (pivot - hip + font @ (h - pivot))
        target = goal - wrist @ (h - w)
        guide = e - a + pt(0.079 * side, -0.136, -0.051)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
        pole_axis = (guide - axis * axis.dot(guide)).normalized()
        joint = (
            a
            + length * axis
            + pole_axis * sqrt(max(0.00009, (e - a).length_squared - length**2))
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
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        key(
            "Cuff." + s,
            (spine @ lower).inverted()
            @ Q(
                Y,
                -side
                * (
                    0.181
                    + 0.231 * walk
                    + 0.213 * snap
                    + 0.263 * slosh
                    + 0.219 * collapse
                ),
            )
            @ Q(X, -0.043 + 0.181 * stride - 0.176 * cast + 0.241 * shock),
        )
        for j, d in enumerate(digits):
            curl = (
                (
                    0.16 * stride
                    + 0.14 * tease
                    + 0.23 * snap
                    + 0.27 * shock
                    - 0.119 * deny
                    + 0.321 * collapse
                )
                * (j - 2)
                / 3
            )
            key(d + "." + s, Q(X, curl if side < 0 else curl * 0.39))
        key("Thumb." + s)
        if side < 0:
            key("Pinch")
            gravity = Q(
                X,
                0.061
                + 0.219 * stride
                + 0.174 * ask
                - 0.231 * tease
                + 0.294 * bait
                - 0.43 * snap
                + 0.186 * cast
                + 0.306 * recoil
                - 0.371 * shock
                + 0.327 * slosh
                + 0.223 * dip
                - 0.391 * stretch
                - 0.114 * deny
                + 0.414 * collapse,
            ) @ Q(
                Y,
                0.186
                - 0.293 * stride
                + 0.166 * ask
                - 0.146 * tease
                + 0.297 * bait
                - 0.283 * snap
                + 0.177 * cast
                + 0.419 * shock
                + 0.239 * promise
                + 0.071 * dip
                - 0.209 * deny
                + 0.114 * sag,
            )
            key("Towel", (spine @ wrist).inverted() @ gravity)
            key(
                "Fringe",
                Q(
                    X,
                    0.149 * stride
                    + 0.271 * ask
                    - 0.186 * tease
                    + 0.196 * bait
                    - 0.338 * snap
                    + 0.431 * cast
                    - 0.283 * recoil
                    + 0.29 * slosh
                    - 0.317 * stretch
                    + 0.173 * deny
                    + 0.317 * collapse,
                )
                @ Q(Y, 0.47 * sway),
            )
    origin = pivot + shift + font @ (pool - pivot)
    # Overshoot at the crest of the arc; keep the fingertip on
    # the centreline as the wave tips towards the courtyard floor.
    rise = beat("Attack", 0.156, 0.346, 0.671, 0.873)
    across = beat("Attack", 0.339, 43 / 82, 0.525, 0.717)
    load = rise + reach + stretch + 0.61 * slosh + 0.44 * sigh
    turn = Q(X, 0.187 * reach + 0.146 * rise + 0.114 * stretch + 0.214 * slosh) @ Q(
        Y, -0.676 * reach - 0.091 * rise - 0.719 * stretch
    )
    end = pt(
        -0.199 * rise - 0.291 * reach - 0.214 * stretch,
        0.19 * rise + 0.071 * reach + 0.081 * stretch,
        -0.354
        + 0.691 * rise
        + 0.483 * reach
        + 0.647 * stretch
        + 0.394 * slosh
        + 0.213 * sigh,
    )
    end = end.lerp(font.inverted() @ (pt(0, 2.079, 1.31) - origin), across)
    end += Z * 0.283 * sin(pi * across)
    for j in range(8):
        v = j / 7
        arc = sin(pi * v)
        dest = end.lerp(pt(0, 0, -0.171), v) + pt(
            -0.106 * arc * rise,
            0.146 * arc * stretch,
            arc * (0.073 * load + 0.427 * across),
        )
        q = turn.slerp(font.inverted() @ Q(X, 1.643 - 1.487 * v), across)
        key(f"Surge.{j}", q, dest)
    for j in range(17):
        u = j / 17
        a = j * 2.399
        spill = (
            beat("Attack", 0.267 + 0.217 * u, 0.596 + 0.179 * u)
            + beat("Victory", 0.318 + 0.319 * u, 0.614 + 0.311 * u)
            + beat("Idle", 0.371 + 0.057 * u, 0.711 + 0.146 * u)
            + beat("Hit", 0.003 + 0.171 * u, 0.516 + 0.304 * u)
        )
        lift = sin(pi * spill)
        q = Q(X, spill * tau) @ Q(Y, j + 2 * pi * spill)
        direction = pt(0.319 * cos(a), 0.279 * sin(a), 0.337 + 0.419 * u)
        drop = pt(0, 0, -0.139) + direction * lift
        drop += pt(0.239 * cos(a), 1.307, 0.179) * across * lift
        key(f"Spray.{j}", q, drop)


bake(rig, (124, 44, 82, 20, 98, 78), pose)
