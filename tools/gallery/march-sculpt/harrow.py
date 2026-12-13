"""Siv Harrow. Rebuild the ditch cutter on the restored studio rig in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 14083
rig = body.find_armature()
# The original spade is joined to the hip hand by a painted strip.
# Reset the silhouette and use the original armature and paintings.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Ditch cutter")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(8542)
front = paint("Crescent and braid", folder / "march-concepts/siv_harrow.webp")
rear = paint("Torn layers", folder / "march-back-paintings/siv_harrow-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.207, 0.102, 0.062))
rose = material("Nail beds", (0.31, 0.174, 0.112))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.039 * k, 0.024 * k, 0.019 * k))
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
lip = material("Lip", (0.181, 0.063, 0.044))
ivory = material("Warm ivory", (0.27, 0.217, 0.167))
dark = material("Pupil", (0.008, 0.006, 0.006))
amber = material("Hazel", (0.083, 0.035, 0.011))
shine = material("Sky", (0.802, 0.767, 0.643))
edge = material("Worn edge", (0.306, 0.291, 0.284))
edge.metallic = 0.73
edge.roughness = 0.48
hip = pt(0, 0, 0.96)
pivot = pt(-0.013, 0.041, 1.696)
grip = pt(-0.297, 0.204, 0.946)
arms = {
    "-1": (
        pt(-0.183, 0.018, 1.449),
        pt(-0.229, 0.066, 1.167),
        grip + pt(0.011, -0.033, 0.072),
        grip,
    ),
    "1": (
        pt(0.184, 0.009, 1.475),
        pt(0.336, 0.006, 1.279),
        pt(0.186, 0.116, 1.174),
        pt(0.119, 0.152, 1.198),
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
place("Spine", hip, pt(0, 0, 1.51), "Root")
place("Head", pivot - pt(0, 0.022, 0.106), pivot + Z * 0.101, "Spine")
for s, (a, e, w, h) in arms.items():
    sign = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    for j, digit in enumerate(digits):
        p = (
            h + pt((1.5 - j) * 0.024, 0.026, 0.019)
            if sign < 0
            else h + pt(0, 0.012, (1.5 - j) * 0.023)
        )
        place(
            digit + "." + s,
            p,
            p + (-Z * 0.062 if sign < 0 else -X * 0.075),
            "Hand." + s,
        )
    place("Thumb." + s, h + Z * 0.038, h + pt(0.015, -0.022, -0.019), "Hand." + s)
    top = hip + right * (sign * 0.103)
    foot = pt(sign * 0.216, -0.061 * sign, 0.115)
    knee = top.lerp(foot, 0.481) + pt(-0.026 * sign, 0.117, 0)
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)
place("Implement", grip, grip + pt(-0.189, 0.111, -0.919), "Hand.-1")
for j in range(5):
    p = pt((j - 2) * 0.086, -0.113, 1.111)
    place("Rear drape." + str(j), p, p - Z * 0.621, "Root")
place("Braid", pt(-0.129, 0.037, 1.573), pt(-0.142, 0.161, 1.284), "Spine")
place("Kerchief", pt(-0.03, 0.132, 1.495), pt(-0.039, 0.174, 1.259), "Spine")
place("Pouch", pt(0.192, 0.068, 1.113), pt(0.234, 0.07, 0.879), "Root")
bpy.ops.object.mode_set(mode="OBJECT")

# Section landmarks plotted in pixels on a 660 px proof. Each section
# starts at the ear and ends on the raised, slightly off-centre profile.
rows = [
    (0.114, 0.019, 0.021, 0, 321, 14, 334, 15),
    (0.098, 0.05, 0.059, 0, 318, 18, 337, 19),
    (0.072, 0.074, 0.078, 0, 314, 24, 339, 23),
    (0.047, 0.081, 0.091, 0.004, 312, 29, 340, 31),
    (0.03, 0.083, 0.085, 0.009, 311, 33, 340, 35),
    (0.019, 0.085, 0.081, 0.016, 310, 38, 341, 38),
    (0.011, 0.084, 0.085, 0.023, 308, 42, 342, 41),
    (0.001, 0.084, 0.09, 0.029, 307, 45, 343, 43),
    (-0.009, 0.082, 0.088, 0.038, 307, 47, 344, 45),
    (-0.018, 0.081, 0.083, 0.033, 307, 49, 343, 47),
    (-0.026, 0.076, 0.081, 0.012, 306, 52, 342, 50),
    (-0.036, 0.071, 0.086, 0.005, 306, 55, 341, 54),
    (-0.044, 0.067, 0.092, 0, 307, 57, 340, 56),
    (-0.05, 0.064, 0.089, 0, 307, 59, 340, 58),
    (-0.057, 0.061, 0.094, 0, 308, 62, 340, 60),
    (-0.066, 0.057, 0.088, 0, 308, 64, 340, 63),
    (-0.08, 0.049, 0.089, 0, 311, 68, 339, 68),
    (-0.092, 0.038, 0.079, 0, 316, 71, 338, 72),
    (-0.098, 0.018, 0.056, 0, 323, 73, 337, 74),
]
brush.bone = "Head"
R = Q(Z, 0.303) @ right
F = Q(Z, 0.303) @ toward
turn = Q(toward, -0.132) @ Q(R, -0.215)


def head(x, y, z):
    return pivot + turn @ (x * R + y * F + Z * z)


def face(u, v):
    z, w, d, n, *_ = at(v, rows)
    a = (u - 0.5) * pi
    x = w * sin(a)
    # Keep the lip projection between the mouth corners. Running those
    # section depths all the way to the ear leaves ridges on the cheeks.
    around_mouth = smooth((-z - 0.017) / 0.024) * smooth((0.089 + z) / 0.019)
    d += (0.086 - d) * around_mouth * smooth((abs(x) - 0.011) / 0.023)
    y = d * cos(a) + n * 0.71 * exp(-((x / 0.0145) ** 2))
    y += 0.009 * exp(-((abs(x) - 0.046) ** 2 / 0.00067 + (z + 0.012) ** 2 / 0.0004))
    y -= 0.006 * exp(-((abs(x) - 0.035) ** 2 / 0.00055 + (z - 0.017) ** 2 / 0.000119))
    y += 0.002 * exp(-((x / 0.021) ** 2 + (z + 0.081) ** 2 / 0.000235))
    return head(x, y, z)


def faceUV(u, v):
    z, w, d, n, x1, y1, x2, y2 = at(v, rows)
    a = abs((u - 0.5) * pi)
    f = min(0.91, 0.84 * sin(a) + 0.16 * (1 - cos(a)))
    return x2 + (x1 - x2) * f, y2 + (y1 - y2) * f - 8 * f * exp(
        -(((z + 0.05) / 0.034) ** 2)
    )


patch("Furrowed cheeks and hooked nose", face, 104, 72, front, faceUV)
oval(head(0, -0.021, 0.012), 0.081 * R, 0.088 * F, 0.095 * Z, skin, 32)
# Blend the lower jaw back into the nape.
patch(
    "Jaw return",
    lambda u, v: face(u, 0.997).lerp(
        head(0.039 * sin((u - 0.5) * pi), -0.021, -0.063), v
    )
    - Z * 0.009 * sin(v * pi),
    40,
    10,
    front,
    lambda u, v: (318 + 17 * u, 67 + 5 * v),
)

for s in (-1, 1):
    ear = head(0.081 * s, 0.003, -0.008)
    oval(ear, 0.015 * R, 0.017 * F, 0.027 * Z, skin)
    ring(ear + 0.012 * F, 0.015 * R, 0.023 * Z, 0.0026, skin, 18)
    oval(ear + 0.016 * F, 0.009 * R, 0.005 * F, 0.015 * Z, shadow)

    def eye(t, h=0):
        return (
            face(0.5 + s * (0.064 + 0.121 * t), 5 / 18)
            + F * (0.001 + 0.004 * sin(pi * t))
            + Z * (0.0024 * (t - 0.5) + h * 0.0051 * sin(t * pi))
        )

    brush.grid("Sunken eye", lambda u, v: eye(u, 2 * v - 1), 22, 6, ivory)
    gaze = 0.508 + 0.015 * s

    # Both irises hug the eye surface and terminate under the upper lid.
    def lens(t, h, r, offset):
        a = (2 * t - 1) * r
        u = gaze + a
        limit = 0.985 * sin(pi * u)
        half = 5.95 * (r * r - a * a) ** 0.5
        lo = max(-limit, -0.04 - half)
        hi = min(limit, -0.04 + half)
        return eye(u, (lo + h * (hi - lo)) / sin(pi * u)) + F * offset

    brush.grid("Hazel iris", lambda u, v: lens(u, v, 0.223, 0.00038), 26, 8, amber)
    brush.grid("Pupil", lambda u, v: lens(u, v, 0.139, 0.00072), 20, 7, dark)
    bead(eye(gaze - 0.065 * s, 0.351) + F * 0.0011, 0.0008, shine)
    for side in (-1, 1):
        tube(
            lambda t: eye(t, side) + Z * side * 0.0013,
            lambda t: 0.00039 + 0.00118 * sin(pi * t),
            shadow,
            18,
        )
    for j in range(14):
        spread = rng.uniform(-0.0034, 0.0034)

        def eyebrow(t):
            return (
                face(0.5 + s * (0.041 + 0.203 * t), 3.0 / 18)
                + F * (0.002 + 0.003 * t)
                + R * s * 0.012 * t * t
                + Z * (0.005 * sin(pi * t) - 0.011 * t * t - 0.004 + spread * (0.5 + t))
            )

        tube(eyebrow, lambda t: 0.00067 * sin(pi * t) + 0.00015, rng.choice(wisps), 10)
    p = face(0.5 + s * 0.037, 9 / 18)
    oval(p, R * 0.0046, F * 0.003, Z * 0.0023, shadow)
tube(
    lambda u: face(0.37 + 0.26 * u, (13 + 0.79 * cos(pi * u) ** 2) / 18) + F * 0.002,
    lambda u: 0.0003 + 0.0015 * sin(pi * u),
    shadow,
    22,
)


for side in (-1, 1):
    tube(
        lambda t: face(
            0.379 + 0.242 * t,
            (13 + 0.69 * cos(t * pi) ** 2 + 0.53 * side * sin(t * pi)) / 18,
        )
        + F * 0.001,
        lambda t: 0.0003 + 0.00109 * sin(t * pi),
        lip,
        23,
    )
    tube(
        lambda t: face(0.5 + side * (0.141 + 0.127 * t), 0.37 + 0.117 * t) + F * 0.0004,
        lambda t: 0.00019 * sin(t * pi),
        shadow,
        12,
    )


# Flyaway locks lift from a twisted side part at different heights.
def crown(u, v):
    a = tau * u + 0.051 * sin(tau * 2 * u + 1.7 * v)
    b = (
        1.856
        - 0.924 * cos(a)
        + 0.036 * cos(3 * a)
        + 0.047 * sin(8 * a)
        + 0.023 * cos(13 * a)
    ) * v
    return head(
        0.099 * sin(a) * sin(b),
        (0.127 - 0.016 * v**6 - 0.008 * max(0, cos(a)) ** 6) * cos(a) * sin(b) - 0.019,
        0.126 * cos(b) + 0.007 + 0.004 * sin(5 * a) * v,
    )


patch(
    "Hairline", crown, 54, 24, rear, lambda u, v: (332 + 25 * cos(tau * u), 34 + 21 * v)
)
for side in (-1, 1):
    for j in range(57):
        a = rng.uniform(0.018, 0.357)
        phase = rng.uniform(0, tau)

        def lock(t):
            return (
                crown(
                    side * (a + 0.208 * t + 0.017 * sin(11 * t + phase)),
                    0.091 + 0.89 * t + 0.098 * sin(8 * t + phase),
                )
                + R * 0.008 * cos(7 * t + phase)
                + F * 0.007 * sin(11 * t + phase)
                + Z * 0.007 * cos(13 * t + phase)
            )

        tube(lock, lambda t: 0.00027 + 0.0048 * (1 - t**1.61), rng.choice(wisps), 18)
    for _ in range(23):
        rng.uniform(0.064, 0.168)
        rng.uniform(0.057, 0.151)
        rng.choice(wisps)
# Draw one side of the part further back. The painted hair has only
# a handful of loose temple locks, with a loop falling over the ear.
comb_rng = random.Random(1162)


def wave(points, strength, phase, radius):
    def path(t):
        f = max(0, min(1, t)) * (len(points) - 1)
        i = min(int(f), len(points) - 2)
        u = f - i
        a, b, c, d = (
            points[max(i - 1, 0)],
            points[i],
            points[i + 1],
            points[min(i + 2, len(points) - 1)],
        )
        return 0.5 * (
            (2 * b)
            + (c - a) * u
            + (2 * a - 5 * b + 4 * c - d) * u**2
            + (3 * b - a - 3 * c + d) * u**3
        )

    def curl(t):
        a = phase + 18 * t
        return path(t) + strength * (
            R * sin(a) + F * cos(a) + Z * 0.57 * sin(a * 1.43)
        ) * (0.38 + 0.62 * sin(t * pi))

    tube(curl, lambda t: radius * (1 - 0.971 * t**1.65), comb_rng.choice(wisps), 26)
    if radius > 0.0027:
        tube(
            lambda t: curl(t) + radius * (R * cos(t * 19) + F * sin(t * 19)),
            lambda t: radius * 0.234 * (1 - t),
            wisps[3],
            26,
        )


for s in (-1, 1):
    for j in range(26):
        f = j / 25
        a = 0.108 * f
        start = crown(s * a, 0.73 + 0.14 * f)
        phase = comb_rng.uniform(0, tau)
        shift = 0.009 * sin(phase)
        wave(
            [
                start,
                head(
                    s * (0.018 + 0.043 * f),
                    0.082 - 0.017 * f,
                    0.092 - 0.019 * f + shift,
                ),
                head(
                    s * (0.052 + 0.026 * f),
                    0.082 - 0.014 * f,
                    0.088 - 0.026 * f + shift,
                ),
                head(s * (0.079 + 0.019 * f), 0.047, 0.049 - 0.036 * f + shift),
                head(s * 0.092, 0.007, 0.035 - 0.051 * f),
                head(s * 0.086, -0.047, 0.016 - 0.062 * f),
            ],
            0.0075,
            phase,
            0.0028 + 0.0018 * cos(f * pi * 0.6),
        )
    for j in range(11):
        f = j / 10
        phase = comb_rng.uniform(0, tau)
        wave(
            [
                head(0.064 * s, 0.04, 0.06),
                head(0.091 * s, 0.051, 0.07),
                head((0.096 + 0.005 * f) * s, 0.053, 0.031),
                head(0.091 * s, 0.048, -0.006),
                head(0.087 * s, 0.034, -0.025),
                head(s * (0.097 + 0.012 * cos(phase)), 0.051, -0.056 - 0.043 * f),
            ],
            0.008,
            phase,
            0.00125 + 0.0016 * sin(f * pi),
        )
    for j in range(11):
        f = j / 10
        wave(
            [
                crown(s * 0.165, 0.66),
                head(s * 0.091, -0.012, 0.062),
                head(s * 0.102, -0.021, 0.01),
                head(s * 0.096, -0.021, -0.054),
                head(s * 0.098, -0.035, -0.086 - 0.044 * f),
            ],
            0.012,
            2 * j,
            0.0017,
        )
# Gather the crown at the base of the long plait. Each lock sweeps
# from a different point on the part behind the head.
for j in range(43):
    h = j / 42
    phase = comb_rng.uniform(0, tau)

    def nape(t):
        theta = (
            0.5
            + (h - 0.5) * (0.187 - 0.103 * t * t)
            + 0.009 * sin(5 * t + phase)
            + 0.035 * sin(3 * t)
        )
        u = 0.056 + 0.719 * t + 0.026 * sin(9 * t + phase)
        return (
            crown(theta, u)
            - F * (0.0035 + 0.004 * cos(13 * t + phase))
            + Z * 0.003 * sin(7 * t + phase)
        )

    tube(
        nape,
        lambda t: 0.00016 + 0.00431 * sin(pi * t) ** 0.69,
        comb_rng.choice(wisps),
        27,
    )
    if j % 2:
        tube(
            lambda t: nape(t) - F * 0.0049 + R * 0.0021 * sin(12 * t + phase),
            lambda t: 0.0009 * sin(t * pi),
            wisps[j % 3],
            23,
        )

# An off-centre forelock crosses the high forehead and turns out before the lid.
for j in range(8):
    wave(
        [
            head(0.023, 0.071, 0.093),
            head(0.001, 0.089, 0.088),
            head(-0.029, 0.095, 0.076),
            head(-0.059, 0.078, 0.057),
            head(-0.057 - 0.002 * j, 0.069, 0.032),
        ],
        0.004,
        0.43 * j,
        0.0026 - 0.00016 * j,
    )
ring(head(-0.086, 0.006, -0.031), R * 0.009, Z * 0.013, 0.0019, iron, 16)


# A continuous three-part plait gathers at the nape and crosses the right
# shoulder. The loose end swings against the vest independently.
def plait(t):
    points = [
        pt(0.007, -0.081, 1.696),
        pt(0.01, -0.106, 1.626),
        pt(-0.028, -0.124, 1.557),
        pt(-0.108, -0.086, 1.532),
        pt(-0.148, 0.003, 1.546),
        pt(-0.144, 0.103, 1.502),
        pt(-0.124, 0.164, 1.431),
        pt(-0.126, 0.183, 1.366),
        pt(-0.147, 0.169, 1.305),
    ]
    return V(at(max(0, min(1, t)), points))


for j in range(3):
    for k in range(4):
        a = j * tau / 3 + 0.129 * k

        def braid(t):
            return plait(t) + pt(
                0.022 * sin(t * 33 + a) + 0.003 * k,
                0.012 * cos(66 * t + 2 * a),
                0.006 * sin(t * 21 + a),
            )

        for piece, bone in enumerate(("Head", "Spine", "Braid")):
            brush.bone = bone
            start, end = [(0, 0.147), (0.125, 0.651), (0.622, 1)][piece]
            tube(
                lambda t: braid(start + t * (end - start)),
                0.013 if k == 0 else 0.007,
                wisps[(j + k) % 4],
                26,
            )
brush.bone = "Braid"
for v in (0.97, 0.994):
    ring(plait(v), 0.027 * X, 0.021 * Y, 0.005, red, 19)
for j in range(21):
    drop = rng.uniform(0.036, 0.081)
    tube(
        lambda t: plait(1)
        + pt(0.018 * sin(j + t * 4), 0.008 * sin(8 * t + j), -drop * t),
        lambda t: 0.005 * (1 - t) + 0.0004,
        rng.choice(wisps),
        9,
    )
brush.bone = "Spine"
shape = arc(
    pt(-0.014, 0, 1.469),
    pivot - pt(0, 0.021, 0.051),
    lambda t, v: 0.061 - 0.011 * sin(t * pi) + 0.006 * cos(4 * v * tau),
)
patch(
    "Taut neck",
    shape,
    27,
    32,
    front,
    lambda u, v: (328 + 12 * sin(tau * v), 110 - 34 * u),
)


def vest(u, v, add=0):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.19, 0.149, 1.035),
            (0.146, 0.118, 1.155),
            (0.131, 0.108, 1.236),
            (0.167, 0.121, 1.298),
            (0.175, 0.123, 1.359),
            (0.198, 0.105, 1.444),
            (0.182, 0.089, 1.492),
            (0.071, 0.069, 1.522),
        ],
    )
    fold = 0.008 * cos(a * 12 + v * 7) + 0.006 * sin(a * 7 + v * 23)
    return pt(
        -0.011 + (w + fold + add) * cos(a),
        (d + fold + add) * sin(a) + 0.023 * v,
        z + 0.021 * cos(a) * v + 0.006 * sin(a * 4),
    )


patch(
    "Weathered leather jerkin",
    vest,
    95,
    44,
    rear,
    lambda u, v: (327 + 39 * cos(u * tau), 232 - 101 * v),
)


def shirt(u, v):
    return vest(
        0.25 + (0.062 * sin(pi * v * 0.6) + 0.017) * (2 * u - 1),
        0.365 + 0.635 * v,
        0.004,
    )


patch("Laced shirt", shirt, 28, 22, front, lambda u, v: (305 + 19 * u, 184 - 71 * v))
for j in range(6):
    for side in (-1, 1):
        tube(
            lambda t: shirt(0.5 + side * (t - 0.5), 0.126 + j * 0.117 + 0.125 * t)
            - Y * 0.003,
            0.0023,
            reed[2],
            7,
        )
for side in (-1, 1):

    def strap(u, v):
        a = 0.25 + (u - 0.5) * 0.053 + side * (0.065 + 0.107 * v)
        return vest(a, 0.386 + 0.518 * v, 0.008)

    patch("Lapels", strap, 9, 25, front, lambda u, v: (351 + 13 * u, 177 - 63 * v))
    for u in (0, 1):
        tube(lambda t: strap(u, t), 0.0028, reed[4], 18)
    # Rear shoulder seams and brass studs
    for u in (0.104, 0.173):

        def seam(t):
            return vest(0.75 + side * (u - 0.054 * (1 - t)), 0.33 + 0.518 * t, 0.004)

        tube(seam, 0.004, reed[4], 34)
        for j in (0.03, 0.26, 0.82):
            bead(seam(j), 0.005, iron)
    tube(
        lambda t: vest(0.75 + side * (0.029 + 0.117 * t), 0.458 + 0.287 * t, 0.006),
        0.0043,
        reed[1],
        21,
    )
for j in range(2):

    def scarf(u, v):
        a = u * tau
        r = 0.079 + 0.028 * v + 0.017 * j + 0.006 * cos(a * 7 + v * 3)
        return pt(
            -0.013 + r * cos(a),
            0.026 + r * sin(a),
            1.544
            - 0.035 * v
            - 0.048 * sin(a)
            - 0.013 * j
            + 0.025 * cos(a)
            + 0.01 * sin(3 * a + v * 6),
        )

    patch(
        "Madder kerchief",
        scarf,
        55,
        11,
        front,
        lambda u, v: (328 + 6 * cos(tau * u), 139 + 21 * v),
    )
patch(
    "Inside collar",
    lambda u, v: scarf(u, 0).lerp(
        pt(-0.013 + 0.05 * cos(u * tau), 0.019 + 0.05 * sin(u * tau), 1.511), v
    ),
    48,
    6,
    front,
    lambda u, v: (328 + 5 * cos(u * tau), 149 + 11 * v),
)
brush.bone = "Kerchief"


def knot(t, v):
    return pt(
        -0.016 + 0.025 * cos(7 * t) + 0.029 * (2 * v - 1),
        0.134 + 0.035 * sin(2 * t) + 0.012 * cos(8 * v),
        1.484 - 0.201 * t - 0.022 * sin(v * pi),
    )


patch("Knotted ends", knot, 29, 15, front, lambda t, v: (323 + 11 * v, 117 + 58 * t))
for j in range(11):
    p = knot(1, j * 0.093)
    tube(
        lambda t: p + pt(0.006 * sin(6 * t + j), 0.004 * sin(7 * t), -t * 0.034),
        lambda t: 0.0019 * (1 - t) + 0.00027,
        red,
        6,
    )

# Ragged work skirts hang lower at the back than the front. Separate
# panels open up around the boots as she braces in a wide stance.
brush.bone = "Root"


def skirts(u, v, extra=0):
    a = tau * u
    r = (
        0.174
        + 0.139 * v
        + 0.017 * sin(14 * a + v * 7)
        + 0.012 * cos(8 * a + v * 8)
        + extra
    )
    return pt(
        r * cos(a),
        0.037 * v + 0.741 * r * sin(a),
        1.168 - (0.603 - 0.102 * sin(a)) * v + 0.017 * cos(a * 5),
    )


patch(
    "Undercoat",
    lambda u, v: skirts(u, v * 0.833),
    84,
    26,
    rear,
    lambda u, v: (344 + 42 * sin(tau * u), 287 + 129 * v),
)
for j in range(15):
    brush.bone = "Rear drape." + str(j % 5) if j < 5 else "Root"
    a = 0.75 + (j - 2) / 15
    for layer in range(2):
        length = rng.uniform(0.885, 1.058) - layer * rng.uniform(0.139, 0.423)

        def strip(u, v):
            return skirts(
                a + 0.088 * (u - 0.5) + 0.016 * cos(4 * v + j),
                v * (length + 0.055 * sin(5 * u + j) + 0.02 * cos(26 * u)),
                0.019 + layer * 0.016 + 0.008 * cos(8 * u + 6 * v),
            )

        x, y = [(281, 283), (331, 318), (242, 299), (387, 326), (361, 286)][
            (j + layer * 2) % 5
        ]
        patch("Torn cloth", strip, 19, 21, rear, lambda u, v: (x + 29 * u, y + 83 * v))
        for k in range(6):
            p = strip(rng.random(), 1)
            length_f = rng.uniform(0.011, 0.054)
            tube(
                lambda t: p + pt(0.004 * sin(8 * t + j), 0, -length_f * t),
                lambda t: 0.0031 * (1 - t) + 0.0003,
                rng.choice(reed),
                5,
            )


def buckle(p, x, y, r):
    def frame(t):
        a = t * tau
        return p + (x * cos(a) + y * sin(a)) / max(
            0.17, (cos(a) ** 6 + sin(a) ** 6) ** (1 / 6)
        )

    tube(frame, r, iron, 31)
    tube(lambda t: p + x * (2 * t - 1), r * 0.62, iron, 5)


for j in range(2):
    brush.bone = "Root" if j == 0 else "Spine"

    def belt(u, v):
        a = tau * u
        return pt(
            -0.008 + (0.19 - 0.019 * j) * cos(a),
            (0.156 - 0.011 * j) * sin(a),
            1.155 + 0.068 * j + 0.059 * v + 0.016 * cos(a + j),
        )

    patch(
        "Double leather belt",
        belt,
        73,
        7,
        rear,
        lambda u, v: (328 + 24 * cos(u * tau), 213 - 12 * j + 12 * v),
    )
    for v in (0, 1):
        tube(lambda t: belt(t, v), 0.0038, reed[3], 58)
    for u in (0.255 + 0.012 * j, 0.759):
        buckle(belt(u, 0.5), 0.034 * X, 0.033 * Z, 0.0049)
    for k in range(9):
        bead(belt(k * 0.09, 0.49), 0.0043, iron)
brush.bone = "Root"


def sling(u, v):
    a = tau * u
    return pt(
        (0.207 + 0.021 * cos(a)) * cos(a),
        (0.17 + 0.015 * cos(a)) * sin(a),
        1.14 + 0.048 * v - 0.084 * cos(a),
    )


patch(
    "Angled tool strap",
    sling,
    78,
    9,
    rear,
    lambda u, v: (294 + 26 * sin(tau * u), 236 + 11 * v),
)
for side in (0.02, 0.98):
    tube(lambda t: sling(t, side), 0.0033, reed[2], 65)
ring(sling(0.164, 0.619), 0.028 * X, 0.032 * Z, 0.004, iron)
brush.bone = "Pouch"


def pouch(u, v):
    a = tau * u
    return pt(
        0.211 + 0.061 * cos(a) + 0.054 * v, 0.084 + 0.052 * sin(a), 1.115 - 0.213 * v
    )


patch(
    "Side bag",
    pouch,
    28,
    14,
    front,
    lambda u, v: (376 + 11 * cos(tau * u), 281 + 52 * v),
)
oval(pt(0.261, 0.084, 0.907), 0.062 * X, 0.052 * Y, 0.018 * Z, reed[3])
for v in (0.039, 0.258, 0.934):
    tube(lambda t: pouch(t, v), 0.0044, reed[2], 26)
buckle(pouch(0.256, 0.262), 0.016 * X, 0.019 * Z, 0.003)

for s, (a, e, w, h) in arms.items():
    sign = int(s)
    brush.bone = "Arm." + s
    oval(a, 0.074 * X, 0.079 * Y, 0.067 * Z, reed[2])

    def linen(t, v):
        return (
            0.073
            + 0.014 * sin(pi * t)
            + 0.012 * sin(t * 14 + v * 7 * tau)
            + 0.008 * sin(t * 24 + v * tau * 3)
        )

    shape = arc(a + Z * 0.032, e + Z * 0.028, linen, Y)
    patch(
        "Dirty linen",
        shape,
        38,
        49,
        front,
        lambda t, v: (398 + 53 * t + 14 * cos(v * tau), 112 + 54 * t),
    )

    def cap(t, v):
        return shape(0, v).lerp(a + Z * 0.032, 1 - cos(t * pi / 2)) + (
            a - e
        ).normalized() * 0.041 * sin(t * pi / 2)

    patch(
        "Gathered shoulder",
        cap,
        12,
        49,
        front,
        lambda t, v: (402 + 12 * cos(tau * v), 119 + 8 * t),
    )
    tube(lambda t: shape(0.052, t), 0.0033, reed[4], 44)
    for j in range(3):

        def cuff(u, v):
            return (
                shape(0.693 + 0.093 * j + 0.116 * v + 0.027 * cos(tau * u * 3), u)
                + 0.009 * sin(pi * v) * (shape(0.9, u) - e).normalized()
            )

        patch(
            "Rolled sleeve",
            cuff,
            43,
            7,
            front,
            lambda u, v: (438 + 17 * sin(tau * u), 157 + 8 * v),
        )
    if s == "-1":
        # Scuffed, hand-darned patch above the elbow
        patch(
            "Elbow patch",
            lambda u, v: shape(0.4 + 0.217 * v, 0.619 + 0.17 * u)
            + pt(-0.002, -0.004, 0),
            16,
            9,
            rear,
            lambda u, v: (392 + 11 * u, 188 + 13 * v),
        )
    brush.bone = "Forearm." + s
    oval(e, 0.041 * X, 0.042 * Y, 0.042 * Z, skin, 15)
    shape = arc(
        e + Z * 0.028,
        w,
        lambda t, v: 0.041
        + 0.007 * sin(t * 5)
        - 0.009 * t
        + 0.002 * sin(4 * tau * v + 5 * t),
        Y,
    )
    patch(
        "Forearm",
        shape,
        29,
        32,
        front,
        lambda t, v: (263 - 16 * t + 7 * sin(tau * v), 229 + 67 * t),
    )
    for j in range(3):
        tube(
            lambda t: shape(t, 0.171 * j + 0.027 * sin(t * 4 + j)),
            lambda t: 0.00121 * sin(pi * t),
            skin,
            15,
        )
    brush.bone = "Hand." + s
    oval(w, 0.03 * X, 0.029 * Y, 0.031 * Z, skin)
    if sign < 0:
        oval(h + pt(0, -0.016, 0.036), 0.051 * X, 0.038 * Y, 0.036 * Z, skin, 16)
    else:
        oval(w.lerp(h, 0.6), 0.049 * X, 0.032 * Y, 0.045 * Z, skin, 18)
    for j, digit in enumerate(digits):
        brush.bone = digit + "." + s

        def finger(t):
            if sign < 0:
                y, z = at(
                    t,
                    [
                        (-0.018, 0.058),
                        (0.019, 0.044),
                        (0.033, 0.015),
                        (0.031, -0.019),
                        (0.011, -0.031),
                        (-0.016, -0.024),
                    ],
                )
                return h + pt((1.5 - j) * 0.024, y, z - (j == 3) * 0.005)
            return h + pt(
                -(0.074 - 0.009 * abs(j - 1)) * t,
                0.013 + 0.018 * sin(pi * t) - 0.004 * t,
                (1.5 - j) * (0.022 + 0.009 * t) + 0.011 * sin(3 * t),
            )

        tube(finger, lambda t: 0.012 - 0.004 * t, skin, 16)
        for t in (0.35, 0.64, 0.996):
            bead(finger(t), 0.0118 - 0.003 * t, skin)
        if sign < 0:
            oval(
                finger(0.71) + pt(0, 0.006, -0.005),
                0.006 * X,
                0.006 * Y,
                0.003 * Z,
                rose,
            )
        else:
            oval(finger(0.929) + pt(0, 0.007, 0), 0.008 * X, 0.002 * Y, 0.006 * Z, rose)
        tube(
            lambda t: w.lerp(finger(0.21), t)
            + pt(0, 0.016 * sin(pi * t), 0.007 * sin(pi * t)),
            0.0029,
            rose,
            9,
        )
    brush.bone = "Thumb." + s
    if sign < 0:
        tube(
            lambda t: h
            + pt(0.029 + 0.019 * t, -0.039 + 0.026 * t * t, 0.043 - 0.068 * t),
            lambda t: 0.016 - 0.004 * t,
            skin,
        )
        bead(h + pt(0.048, -0.013, -0.025), 0.012, skin)
    else:
        tube(
            lambda t: w + pt(-0.061 * t, 0.018 * t, -0.022 - 0.021 * sin(pi * t)),
            lambda t: 0.015 - 0.004 * t,
            skin,
        )
        bead(w + pt(-0.061, 0.018, -0.022), 0.011, skin)

# A split wooden grip, iron shoes around the shaft and a cupped,
# asymmetric crescent with a worn, bright rim.
brush.bone = "Implement"
axis = pt(-0.197, 0.11, -0.936)
along = axis.normalized()
across = along.cross(Y).normalized()
normal = along.cross(across)
tube(lambda t: grip + X * 0.138 * (t - 0.5), 0.018, oak)
for side in (-1, 1):
    tube(
        lambda t: grip + X * side * (0.067 - 0.059 * t * t) + axis * (0.128 * t),
        0.012,
        reed[2],
    )
    bead(grip + X * side * 0.066, 0.016, iron)


def shaft(t, v):
    a = tau * v
    return (
        grip
        + axis * t
        + (0.017 + 0.004 * sin(t * 9) + 0.00064 * sin(9 * a + 4 * t))
        * (across * cos(a) + normal * sin(a))
    )


patch(
    "Ash shaft",
    lambda u, v: shaft(0.122 + 0.773 * u, v),
    46,
    24,
    front,
    lambda t, v: (232 - 33 * t + 3.5 * sin(tau * v), 360 + 143 * t),
)
for a, b in ((0.112, 0.154), (0.594, 0.641), (0.776, 0.878)):
    tube(lambda t: grip + axis * (a + t * (b - a)), 0.022, iron)
    for t in (a, b):
        ring(grip + axis * t, 0.024 * across, 0.024 * normal, 0.0029, reed[2], 21)


def crescent(u, v):
    x = 2 * u - 1
    breadth = 0.097 * (1 - 0.017 * v)
    depth = 0.764 + 0.044 * (1 - x * x) + v * (0.191 - 0.11 * abs(x) ** 2.65)
    return (
        grip
        + axis * depth
        + across * (x * breadth)
        + normal * (0.029 * x * x + 0.012 * v * v)
    )


patch(
    "Reed spade",
    crescent,
    45,
    24,
    front,
    lambda u, v: (172 + 21 * (u - 0.5) * 2 - 12 * v, 590 + 29 * v + 4 * cos(pi * u)),
)
tube(lambda t: crescent(t, 0), 0.004, iron, 37)
tube(lambda t: crescent(t, 1), 0.0037, edge, 43)
for t in (0, 1):
    tube(lambda v: crescent(t, v), 0.003, edge, 28)
for j in (-1, 1):
    tube(
        lambda t: crescent(0.5 + j * (0.039 + 0.11 * t), t * 0.906),
        lambda t: 0.011 * (1 - t) + 0.001,
        iron,
        23,
    )
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    patch(
        "Breeches",
        arc(
            a,
            k - Z * 0.088,
            lambda u, v: 0.118 - 0.015 * u + 0.009 * sin(v * tau * 8 + u * 6),
        ),
        28,
        26,
        rear,
        lambda u, v: (335 + 41 * int(s) + 24 * sin(v * tau), 306 + 121 * u),
    )
    brush.bone = "Shin." + s
    # A folded knee pad backs the hollow trouser cuff on the deepest bow.
    oval(k, right * 0.082, toward * 0.077, Z * 0.082, reed[1], 18)

    def gaiter(u, v, add=0):
        a = tau * u
        r = (
            0.063
            + 0.031 * v
            + 0.003 * cos(a * 5 + 8 * v)
            + 0.004 * sin(21 * v + a * 2)
            + add
        )
        return h.lerp(k, 0.023 + v * 0.849) + pt(
            r * cos(a), r * sin(a), 0.008 * sin(4 * a + 3 * v)
        )

    patch(
        "Tanned leather gaiter",
        gaiter,
        38,
        29,
        rear,
        lambda u, v: (345 + 68 * int(s) + 12 * sin(tau * u), 571 - 98 * v),
    )
    for j in range(3):

        def repair(u, v):
            a = 0.131 + 0.069 * j + 0.179 * u
            return gaiter(a, 0.172 + 0.203 * j + 0.179 * v, 0.006)

        patch(
            "Heel patches",
            repair,
            15,
            8,
            front,
            lambda u, v: (395 + 24 * u, 471 + j * 27 + 17 * v),
        )
        for i in range(5):
            tube(
                lambda t: repair((i + 0.5) / 5, 0.919 + 0.153 * t) + toward * 0.002,
                0.0019,
                straw,
                4,
            )
    for j in (-1, 1):
        tube(
            lambda t: gaiter(3.14 * t * j + 0.16, 0.042 + 0.86 * t, 0.009),
            0.0056,
            reed[4] if j < 0 else oak,
            73,
        )
    for j in range(2):
        patch(
            "Turned cuff",
            lambda u, v: gaiter(u, 0.79 + 0.104 * (j + v), 0.009 + 0.004 * sin(pi * v)),
            34,
            9,
            front,
            lambda u, v: (
                (286 + 15 * sin(u * tau), 437 + 9 * v)
                if s == "-1"
                else (408 + 15 * sin(u * tau), 484 + 9 * v)
            ),
        )
    p = gaiter(0.175, 0.807, 0.009)
    buckle(p, 0.016 * X, 0.021 * Z, 0.0031)
    for j in (-1, 1):
        tube(
            lambda t: p
            + pt(j * 0.031 * sin(pi * t), 0.028 * sin(pi * t), 0.025 * sin(2 * pi * t)),
            0.004,
            oak,
        )
        tube(
            lambda t: p + pt(0.014 * sin(8 * t), 0.008 * sin(4 * t), -0.104 * t),
            0.0038,
            reed[4],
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
        lambda u, v: (251 + 11 * sin(tau * u) + 15 * v, 609 - 35 * v),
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
# Sample the lowest extent of the curved shovel throughout the sweep.
edge_samples = [crescent(u / 26, 1) - grip for u in range(27)]


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = walk * sin(p)
    bob = walk * sin(2 * p)
    idle = sin(p) * (name == "Idle")
    breathe = sin(p * 2) * (name == "Idle")
    gather = beat("Attack", 0.018, 0.237, 0.304, 0.491)
    drive = beat("Attack", 0.263, 0.514, 0.55, 0.811)
    strike = beat("Attack", 0.331, 0.545, 0.595, 0.839)
    check = beat("Attack", 0.587, 0.734, 0.761, 1)
    hurt = beat("Hit", 0, 0.219, 0.278, 0.746)
    recoil = beat("Hit", 0.221, 0.516, 0.558, 1)
    lift = beat("Victory", 0.033, 0.389, 0.521, 0.726)
    salute = beat("Victory", 0.31, 0.593, 0.622, 0.882)
    proud = beat("Victory", 0.668, 0.949)
    sink = beat("Yield", 0.104, 0.934)
    bend = beat("Yield", 0.01, 0.307, 0.336, 0.659)
    shift = pt(
        0.028 * stride - 0.033 * gather + 0.034 * drive + 0.027 * hurt,
        0.009 * idle - 0.052 * gather + 0.074 * drive - 0.065 * hurt,
        0.008 * breathe
        - 0.017 * bob
        - 0.051 * gather
        - 0.067 * drive
        - 0.034 * check
        - 0.056 * recoil
        + 0.013 * lift
        - 0.181 * sink,
    )
    key("Root", Q(), shift)
    spine = Q(
        X,
        0.027 * idle
        + 0.034 * bob
        + 0.132 * gather
        + 0.216 * drive
        - 0.133 * check
        - 0.246 * hurt
        + 0.171 * recoil
        - 0.174 * lift
        - 0.083 * proud
        + 0.606 * sink
        + 0.136 * bend,
    ) @ Q(
        Z,
        0.074 * stride
        - 0.361 * gather
        + 0.114 * drive
        + 0.114 * strike
        - 0.111 * check
        + 0.208 * hurt
        + 0.239 * salute
        - 0.084 * proud
        - 0.182 * sink,
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            X,
            0.039 * breathe
            + 0.021 * bob
            + 0.203 * gather
            - 0.106 * drive
            + 0.166 * check
            - 0.228 * hurt
            + 0.211 * recoil
            - 0.125 * lift
            + 0.176 * salute
            - 0.103 * proud
            + 0.27 * sink,
        )
        @ Q(
            Z,
            -0.139 * idle
            + 0.32 * gather
            - 0.32 * drive
            - 0.267 * hurt
            - 0.349 * salute
            - 0.11 * proud
            + 0.155 * sink,
        ),
    )
    key(
        "Braid",
        Q(
            X,
            0.079 * idle
            + 0.126 * stride
            + 0.129 * gather
            - 0.222 * strike
            + 0.183 * check
            + 0.218 * hurt
            - 0.114 * salute
            - 0.269 * sink,
        )
        @ Q(toward, 0.122 * gather - 0.136 * drive),
    )
    key(
        "Kerchief",
        Q(
            X,
            -0.068 * idle
            + 0.122 * bob
            + 0.181 * gather
            - 0.258 * drive
            + 0.132 * check
            + 0.294 * hurt
            - 0.258 * sink,
        ),
    )
    key(
        "Pouch",
        Q(
            X,
            0.139 * stride
            + 0.074 * gather
            - 0.217 * drive
            + 0.156 * check
            + 0.182 * hurt
            - 0.079 * salute
            - 0.208 * sink,
        ),
    )
    for i in range(5):
        key(
            "Rear drape." + str(i),
            Q(
                X,
                0.04 * idle
                + 0.19 * walk * sin(p + i * 0.53)
                + 0.121 * gather
                - 0.163 * drive
                + 0.108 * check
                + 0.113 * hurt
                + 0.12 * sink,
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.142 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            - shift
        )
        knee = k.lerp((a + dest) * 0.5, 0.39) + toward * (
            0.046
            + 0.052 * max(0, phase)
            + 0.047 * drive
            + 0.031 * gather
            + 0.171 * sink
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
    # The free hand leaves the buckle on the windup and fans open. A
    # slower lift towards the brow on victory echoes a search for the nest.
    key(
        "Arm.1",
        Q(
            X,
            -0.17 * stride
            - 0.673 * gather
            + 0.537 * drive
            - 0.32 * hurt
            - 0.293 * recoil
            - 0.986 * lift
            - 0.614 * salute
            - 0.069 * proud
            + 0.258 * sink,
        )
        @ Q(
            toward,
            0.25 * gather + 0.366 * drive + 0.304 * hurt + 0.219 * lift + 0.21 * sink,
        ),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.211 * gather
            + 0.251 * strike
            - 0.418 * hurt
            - 0.947 * salute
            - 0.216 * lift
            - 0.522 * bend,
        )
        @ Q(Z, -0.479 * gather - 0.761 * drive - 0.543 * sink),
    )
    key(
        "Hand.1",
        Q(X, -0.264 * gather + 0.277 * drive + 0.572 * salute + 0.146 * bend)
        @ Q(Z, -0.419 * stride - 0.317 * drive + 0.427 * hurt + 0.132 * sink),
    )
    for i, digit in enumerate((*digits, "Thumb")):
        key(
            digit + ".1",
            Q(Y, (i - 1.5) * (0.139 * gather + 0.072 * drive + 0.078 * hurt))
            @ Q(Z, 0.251 * check + 0.151 * recoil + 0.224 * sink),
        )
    # Wrist and D-grip are one rigid transform. Solve the elbow in torso
    # space while the point remains clear of the ground on every clip.
    a, e, w, h = arms["-1"]
    swing = (
        Q(Z, 0.199 * strike - 0.078 * gather + 0.129 * salute)
        @ Q(
            X,
            -0.085 * walk
            - 0.227 * gather
            - 1.429 * strike
            - 0.237 * check
            - 0.346 * hurt
            - 0.671 * lift
            - 0.192 * salute
            - 0.143 * sink,
        )
        @ Q(
            toward,
            -0.096 * stride
            - 0.214 * gather
            + 0.128 * drive
            - 0.137 * hurt
            - 0.184 * lift,
        )
    )
    target = w + pt(
        -0.024 * stride
        - 0.055 * gather
        + 0.159 * drive
        - 0.062 * check
        - 0.093 * hurt
        - 0.171 * lift
        - 0.024 * proud
        - 0.113 * sink,
        0.018 * idle
        + 0.054 * stride
        - 0.116 * gather
        + 0.274 * drive
        + 0.055 * check
        + 0.036 * hurt
        + 0.125 * lift
        + 0.138 * sink,
        0.027 * walk
        + 0.035 * gather
        + 0.237 * drive
        + 0.192 * strike
        + 0.098 * check
        + 0.119 * hurt
        + 0.261 * lift
        + 0.074 * salute
        + 0.069 * bend
        + 0.046 * sink,
    )
    tip = min((swing @ (v + h - w)).z for v in edge_samples)
    world = hip + shift + spine @ (target - hip)
    clearance = world.z + tip
    if name == "Idle" or clearance < 0.009:
        target += spine.inverted() @ Z * (0.009 - clearance)
    axis = (target - a).normalized()
    distance = (target - a).length
    length = ((e - a).length_squared - (w - e).length_squared + distance * distance) / (
        2 * distance
    )
    guide = pt(-0.612, -0.91, -0.331)
    normal = (guide - axis * axis.dot(guide)).normalized()
    joint = (
        a
        + length * axis
        + normal * sqrt(max(0.00009, (e - a).length_squared - length**2))
    )
    upper = (e - a).rotation_difference(joint - a)
    lower = (w - e).rotation_difference(target - joint)
    key("Arm.-1", upper)
    key(
        "Forearm.-1", upper.inverted() @ lower, upper.inverted() @ (joint - a) - (e - a)
    )
    key(
        "Hand.-1",
        (spine @ lower).inverted() @ swing,
        lower.inverted() @ (target - joint) - (w - e),
    )
    key("Implement")


bake(rig, (88, 30, 42, 17, 65, 51), pose)
