"""Darr Woad. Rebuild the keeper of change on the restored studio rig in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 24668
rig = body.find_armature()
# The historical stage has overlapping hands and a head shell torn
# at the temples. Reuse its hierarchy and bind new surfaces.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Keeper of change")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(9321)
front = paint("Ferryman’s fare", folder / "march-concepts/darr_woad.webp")
rear = paint("Torn layers", folder / "march-back-paintings/darr_woad-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.228, 0.111, 0.069))
rose = material("Nail beds", (0.311, 0.183, 0.117))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.066 * k, 0.041 * k, 0.032 * k))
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
toward = V((0.42261826, -0.90630779, 0))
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


alloy = material("Verdigris", (0.197, 0.091, 0.036))
alloy.metallic = 0.63
alloy.roughness = 0.49
rim = material("Handled brass", (0.412, 0.235, 0.107))
rim.metallic = 0.66
rim.roughness = 0.61
cord = material("Flax", (0.162, 0.087, 0.043))
hip = pt(0, 0, 0.97)
pivot = pt(0, 0.045, 1.778)
arms = {}
for side in (-1, 1):
    arms[str(side)] = (
        pt(side * 0.215, 0, 1.519),
        pt(side * 0.291, -0.023, 1.344),
        pt(side * 0.365, 0.071, 1.142),
    )
# Each coin displaces an area of the unbroken purse wall. The discs are
# distributed around both flanks as well as the two painted views.
coins = [
    (0.21, 0.551),
    (0.289, 0.618),
    (0.156, 0.69),
    (0.239, 0.761),
    (0.347, 0.746),
    (0.078, 0.789),
    (0.042, 0.613),
    (0.902, 0.699),
    (0.781, 0.584),
    (0.69, 0.669),
    (0.795, 0.745),
    (0.603, 0.575),
    (0.536, 0.695),
    (0.457, 0.772),
    (0.451, 0.598),
    (0.342, 0.505),
    (0.101, 0.483),
    (0.889, 0.519),
    (0.66, 0.809),
]


def radial(u):
    return pt(cos(tau * u), sin(tau * u), 0)


def sac_centre(s, v):
    return arms[s][2] + pt(
        int(s) * (0.119 * v + 0.023 * sin(pi * v)), 0.023 * sin(pi * v), -0.537 * v
    )


def radius(v):
    if v > 0.83:
        return 0.109 * sqrt(max(0, 1 - ((v - 0.83) / 0.17) ** 2))
    return at(
        v,
        [
            (0.041,),
            (0.044,),
            (0.055,),
            (0.072,),
            (0.093,),
            (0.107,),
            (0.116,),
            (0.119,),
            (0.118,),
            (0.115,),
            (0.108,),
            (0.086,),
            (0.003,),
        ],
    )[0]


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def place(name, a, b, parent=None):
    joint = bones.get(name) or bones.new(name)
    joint.use_connect = False
    joint.head = a
    joint.tail = b
    if parent:
        joint.parent = bones[parent]


place("Root", hip - Z * 0.18, hip)
place("Spine", hip, pt(0, 0, 1.51), "Root")
place("Head", pivot - pt(0, 0.028, 0.094), pivot + Z * 0.101, "Spine")
legs = {}
for s, (a, e, w) in arms.items():
    side = int(s)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, w - Z * 0.091, "Forearm." + s)
    place("Sealed purse." + s, w, sac_centre(s, 0.84), "Hand." + s)
    for j, (u, v) in enumerate(coins):
        p = sac_centre(s, v) + radial(u) * radius(v)
        place(
            "Impression." + s + "." + str(j),
            p,
            p + 0.056 * radial(u),
            "Sealed purse." + s,
        )
    top = hip + right * (side * 0.109)
    foot = pt(side * 0.163, -0.057 * side, 0.118)
    knee = top.lerp(foot, 0.493) + pt(0, 0.124, 0)
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.139, -0.089), "Shin." + s)
    legs[s] = (top, knee, foot)
for j in range(12):
    p = pt(0, 0, 1.166) + 0.14 * radial(j / 12)
    place("Tatter." + str(j), p, p - 0.68 * Z, "Root")
pouch = pt(-0.169, 0.176, 1.126)
place("Tithe", pouch, pouch - Z * 0.209, "Root")
place("Hood", pt(0, -0.089, 1.569), pt(0, -0.173, 1.274), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")

# Temple and centreline landmarks measured on the 660px painting.
# The raised chin lengthens the visible underside of the mandible.
rows = [
    (0.104, 0.021, 0.021, 0, 335, 12, 340, 13),
    (0.09, 0.055, 0.066, 0, 330, 14, 351, 15),
    (0.065, 0.074, 0.081, 0.001, 327, 18, 353, 17),
    (0.043, 0.079, 0.093, 0.005, 327, 24, 355, 21),
    (0.031, 0.08, 0.091, 0.009, 327, 29, 356, 23),
    (0.021, 0.081, 0.084, 0.016, 327, 32, 358, 25),
    (0.012, 0.081, 0.087, 0.024, 327, 34, 360, 28),
    (0.001, 0.081, 0.091, 0.031, 327, 36, 362, 30),
    (-0.011, 0.078, 0.089, 0.039, 327, 39, 365, 32),
    (-0.019, 0.076, 0.084, 0.036, 327, 42, 364, 34),
    (-0.026, 0.073, 0.084, 0.014, 328, 44, 362, 37),
    (-0.034, 0.071, 0.091, 0.003, 328, 46, 361, 39),
    (-0.043, 0.07, 0.095, 0, 329, 49, 361, 42),
    (-0.049, 0.069, 0.091, 0, 329, 51, 361, 44),
    (-0.056, 0.068, 0.096, 0, 330, 53, 362, 46),
    (-0.064, 0.065, 0.092, 0, 330, 55, 362, 49),
    (-0.079, 0.058, 0.101, 0, 330, 58, 364, 53),
    (-0.089, 0.042, 0.092, 0, 334, 61, 365, 57),
    (-0.097, 0.019, 0.067, 0, 344, 62, 360, 59),
]
brush.bone = "Head"
R = Q(Z, 0.122) @ right
F = Q(Z, 0.122) @ toward
turn = Q(R, -0.319)


def head(x, y, z):
    return pivot + turn @ (x * R + y * F + Z * z)


def face(u, v):
    z, w, d, n, *_ = at(v, rows)
    a = (u - 0.5) * pi
    x = w * sin(a)
    y = d * cos(a) + n * 0.82 * exp(-((x / 0.0145) ** 2))
    y += 0.009 * exp(-((abs(x) - 0.046) ** 2 / 0.00067 + (z + 0.012) ** 2 / 0.0004))
    y -= 0.006 * exp(-((abs(x) - 0.035) ** 2 / 0.00055 + (z - 0.017) ** 2 / 0.000119))
    y += 0.004 * exp(-((x / 0.021) ** 2 + (z + 0.081) ** 2 / 0.000235))
    return head(x, y, z)


def faceUV(u, v):
    z, w, d, n, x1, y1, x2, y2 = at(v, rows)
    a = abs((u - 0.5) * pi)
    f = min(1, 0.69 * sin(a) + 0.31 * (1 - cos(a)))
    return x2 + (x1 - x2) * f, y2 + (y1 - y2) * f


patch("Furrowed cheeks and hooked nose", face, 104, 72, front, faceUV)
oval(head(0, -0.021, 0.012), 0.079 * R, 0.085 * F, 0.096 * Z, skin, 32)
# Blend the lower jaw back into the nape.
patch(
    "Jaw return",
    lambda u, v: face(u, 0.852 + 0.142 * (1 - abs(2 * u - 1))).lerp(
        head(0.051 * sin((u - 0.5) * pi), -0.009, -0.062), v
    )
    - Z * 0.009 * sin(v * pi),
    40,
    10,
    front,
    lambda u, v: (338 + 18 * u, 58 + 6 * v),
)

ivory = material("Pale milk", (0.79, 0.743, 0.649))
for s in (-1, 1):
    ear = head(0.077 * s, 0.003, -0.008)
    oval(ear, 0.015 * R, 0.017 * F, 0.027 * Z, skin)
    ring(ear + 0.012 * F, 0.015 * R, 0.023 * Z, 0.0026, skin, 18)
    oval(ear + 0.016 * F, 0.009 * R, 0.005 * F, 0.015 * Z, shadow)

    def eye(t, h=0):
        return (
            face(0.5 + s * (0.068 + 0.132 * t), 5 / 18)
            + F * (0.001 + 0.004 * sin(pi * t))
            + Z * (0.003 * (t - 0.5) + h * 0.0054 * sin(t * pi))
        )

    brush.grid("Sunken eye", lambda u, v: eye(u, 2 * v - 1), 22, 6, ivory)
    for side in (-1, 1):
        tube(
            lambda t: eye(t, side) + Z * side * 0.0013,
            lambda t: 0.0006 + 0.002 * sin(pi * t),
            shadow,
            18,
        )
    for j in range(14):
        spread = rng.uniform(-0.005, 0.005)

        def eyebrow(t):
            return (
                face(0.5 + s * (0.041 + 0.203 * t), 3.0 / 18)
                + F * (0.002 + 0.003 * t)
                + R * s * 0.012 * t * t
                + Z * (0.008 * sin(pi * t) - 0.017 * t * t + spread * (0.5 + t))
            )

        tube(eyebrow, lambda t: 0.0016 * (1 - t**1.8) + 0.0001, rng.choice(wisps), 10)
    p = face(0.5 + s * 0.053, 9 / 18)
    oval(p, R * 0.009, F * 0.003, Z * 0.003, shadow)
tube(
    lambda u: face(0.37 + 0.26 * u, (13 + 0.79 * cos(pi * u) ** 2) / 18) + F * 0.002,
    lambda u: 0.0003 + 0.0015 * sin(pi * u),
    shadow,
    22,
)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


# Pulled hollow cheeks, tendons under the chin and an ear-length cap
# of curls swept off the brow.
for sign in (-1, 1):
    tube(
        lambda t: face(0.5 + sign * (0.264 - 0.08 * t), 0.405 + 0.354 * t) + 0.001 * F,
        lambda t: 0.0001 + 0.00054 * sin(pi * t),
        shadow,
    )
    tube(
        lambda t: face(0.5 + sign * (0.279 - 0.08 * t), 0.396 + 0.35 * t) + 0.001 * F,
        lambda t: 0.0001 + 0.00073 * sin(pi * t),
        skin,
    )


def crown(u, v):
    a = tau * u
    b = (1.791 - 0.988 * cos(a)) * v
    return head(
        0.093 * sin(b) * sin(a), 0.106 * sin(b) * cos(a) - 0.022, 0.108 * cos(b) + 0.012
    )


patch(
    "Dark curls",
    crown,
    57,
    28,
    rear,
    lambda u, v: (322 + 27 * sin(tau * u) * v, 25 + 36 * v),
)
for j in range(124):
    u = rng.random()
    count = rng.uniform(13, 21)
    phase = rng.uniform(0, tau)
    start = rng.uniform(0.031, 0.512)
    width = rng.uniform(0.0023, 0.0063)
    length = rng.uniform(0.017, 0.049)

    def curl(t):
        a = phase + t * count
        v = start + (0.966 - start) * t
        return (
            crown(u + 0.023 * sin(a) + 0.081 * t * sin(tau * u), v)
            + R * 0.019 * cos(a)
            + 0.017 * F * sin(a)
            + Z * (0.018 * cos(a * 0.94) + 0.007 - length * t**4)
        )

    tube(curl, lambda t: width * (1 - t**3) + 0.0005, rng.choice(wisps), 24)
    if j % 4 == 0:
        tube(lambda t: curl(t) + Z * 0.004 + R * 0.004, 0.0013, wisps[3], 19)
# Fine ringlets around each ear catch light in profile.
for side in (-1, 1):
    for j in range(17):
        u = side * (0.179 + 0.12 * j / 16)

        def ringlet(t):
            a = t * (9 + j % 6) + j
            return (
                crown(u, 0.21 + 0.77 * t)
                + R * side * (0.023 * sin(t * pi) + 0.013 * cos(a))
                + Z * (0.016 * sin(a) - 0.038 * t**4)
                + F * 0.008 * cos(a * 0.74)
            )

        tube(ringlet, lambda t: 0.0003 + 0.0026 * (1 - t**2), wisps[j % 4], 23)
brush.bone = "Spine"
neck = arc(
    pt(0, 0, 1.531),
    pivot + pt(0, -0.019, -0.027),
    lambda t, v: 0.069
    - 0.017 * sin(t * pi)
    + 0.004 * cos(5 * tau * v)
    + 0.004 * sin(t * 4 + v * tau * 2),
)
patch(
    "Throat", neck, 19, 42, front, lambda t, v: (348 + 11 * sin(tau * v), 105 - t * 42)
)
for side in (-1, 1):
    tube(
        lambda t: neck(0.17 + 0.561 * t, 0.247 + side * (0.065 + 0.12 * t)),
        lambda t: 0.0004 + 0.0014 * sin(pi * t),
        shadow,
    )
oval(pt(0, 0, 1.562), right * 0.119, toward * 0.093, Z * 0.04, reed[2], 21)


def tunic(u, v):
    z, w, d = at(
        v,
        [
            (0.923, 0.183, 0.123),
            (1.08, 0.147, 0.111),
            (1.235, 0.133, 0.097),
            (1.353, 0.163, 0.127),
            (1.452, 0.192, 0.124),
            (1.531, 0.218, 0.103),
            (1.576, 0.081, 0.081),
        ],
    )
    a = tau * u
    fold = 0.006 * sin(17 * a + 7 * v) + 0.008 * sin(8 * a - 9 * v)
    return pt((w + fold) * cos(a), (d + fold) * sin(a), z + 0.009 * cos(7 * a + 11 * v))


patch(
    "Wine coat",
    tunic,
    76,
    45,
    front,
    lambda u, v: (351 + 31 * cos(tau * u), 337 - 206 * v),
)
for j in range(3):

    def wrap(u, v):
        a = tau * u
        return pt(
            (0.157 + 0.01 * j) * cos(a),
            (0.126 + 0.008 * j) * sin(a),
            1.146
            + 0.036 * v
            + 0.015 * j
            + 0.029 * cos(a + j * 2)
            + 0.006 * sin(3 * a + v),
        )

    patch(
        "Twisted sash",
        wrap,
        66,
        8,
        front,
        lambda u, v: (336 + 18 * sin(u * tau), 218 + 7 * j + 9 * v),
    )
    tube(lambda t: wrap(t, 0.94), 0.003, reed[3], 51)
for j in range(2):

    def scarf(u, v):
        a = tau * u
        w = 0.095 + 0.088 * v + 0.04 * j + 0.006 * sin(11 * a + v * 4)
        return pt(
            w * cos(a),
            (0.084 + 0.047 * v + 0.029 * j) * sin(a),
            1.619
            - 0.058 * v
            - 0.046 * j
            - 0.058 * sin(a)
            + 0.014 * cos(4 * a + v * 5)
            + 0.024 * cos(a),
        )

    patch(
        "Cowl",
        scarf,
        71,
        19,
        front,
        lambda u, v: (317 + 42 * j + 13 * cos(u * tau), 112 + 32 * v),
    )
    tube(lambda t: scarf(t, 1), 0.006, reed[2], 66)


# Close the gap behind the turned-out collar with its maroon lining.
def lining(u, v):
    a = tau * u
    return pt(0.068 * cos(a), 0.064 * sin(a), 1.551 - 0.029 * sin(a)).lerp(
        scarf(u, 0), v
    )


patch(
    "Lining",
    lining,
    51,
    12,
    front,
    lambda u, v: (295 + 13 * cos(tau * u), 111 + 22 * v),
)
brush.bone = "Hood"


def hood(u, v):
    a = 2 * u - 1
    x = 0.224 * a * (1 - 0.19 * v)
    z = (
        1.587
        - (0.303 - 0.168 * abs(a)) * v
        - 0.047 * sin(pi * u)
        + 0.008 * sin(u * 23 + v * 4)
    )
    y = -0.094 - (0.074 + 0.032 * cos(19 * v + abs(a) * 4) + 0.028 * sin(pi * v)) * (
        1 - 0.634 * a * a
    )
    return pt(x, y, z)


patch(
    "Open hood",
    hood,
    52,
    38,
    rear,
    lambda u, v: (326 + 51 * (2 * u - 1), 102 + 68 * v * (1 - 0.51 * abs(2 * u - 1))),
)
for v in (0, 0.955):
    tube(lambda t: hood(t, v), 0.008, reed[2], 41)
# Both sides of the tattered shoulder mantle wrap toward the elbows.
brush.bone = "Spine"
for s in (-1, 1):
    for j in range(4):

        def panel(u, v):
            return pt(
                s * (0.098 + 0.047 * j + 0.053 * u - 0.015 * v),
                -0.087 - 0.04 * (1 - j * 0.19) - 0.047 * v + 0.019 * sin(8 * u + 4 * v),
                1.538
                + 0.029 * u
                - v
                * (0.386 - 0.023 * j + 0.054 * sin(6 * u + j) + 0.016 * cos(28 * u)),
            )

        patch(
            "Mantle",
            panel,
            21,
            24,
            rear,
            lambda u, v: (271 + 21 * u + 6 * j, 128 + 98 * v),
        )


def token(p, r, basis, normal):
    oval(p, r * basis, 0.004 * normal, r * Z, alloy, 14)
    ring(p + 0.004 * normal, 0.884 * r * basis, 0.884 * r * Z, 0.0026, rim, 19)
    ring(p + 0.004 * normal, 0.612 * r * basis, 0.612 * r * Z, 0.0013, iron, 13)
    bead(p + 0.005 * normal, 0.003, rim)
    ring(p + 0.99 * r * Z, 0.007 * basis, 0.011 * Z, 0.0023, alloy, 10)


# Asymmetrical pendant rows on the collar and a net of interlaced cord
# around the smaller purse, hung below the knotted cross-body sling.
for j in range(2):
    p = pt(-0.151 + 0.055 * j, 0.119 + 0.031 * j, 1.508 - 0.024 * j)
    tube(lambda t: p + pt(0.027 * t, 0.019 * t, -t * (0.191 - 0.061 * j)), 0.004, cord)
    for i in range(3 - j):
        token(
            p + pt(0.009 * i, 0.007 * i + 0.007, -0.053 - 0.069 * i),
            0.023,
            right,
            toward,
        )
for f in (-1, 1):
    for j in range(3):

        def cross(t):
            return pt(
                0.15 - 0.319 * t + 0.011 * j,
                f * (0.096 + 0.018 * sin(t * pi) + 0.064 * t),
                1.551 - 0.421 * t,
            )

        tube(cross, 0.009, reed[3 if j == 1 else 2], 28)
brush.bone = "Root"
tube(lambda t: pouch.lerp(pt(-0.151, 0.116, 1.174), t), 0.012, reed[3])
brush.bone = "Tithe"


def net(u, v, add=0):
    r = 0.025 + 0.062 * sin(pi * v) ** 0.674 + 0.004 * sin(tau * u * 9) + add
    return pouch + pt(r * cos(tau * u), r * 0.8 * sin(tau * u), -0.203 * v)


patch(
    "Fare bag", net, 46, 27, front, lambda u, v: (325 + 18 * cos(tau * u), 284 + 52 * v)
)
for j in range(9):
    for side in (-1, 1):
        tube(
            lambda t: net(j / 9 + side * t * 0.427, 0.027 + t * 0.941, 0.004),
            0.0031,
            cord,
            23,
        )
for v in (0.023, 0.098, 0.874):
    tube(lambda t: net(t, v, 0.004), 0.004, reed[4], 28)
oval(pouch - Z * 0.196, right * 0.044, toward * 0.047, Z * 0.019, reed[2])
ring(pouch, 0.029 * right, 0.039 * Z, 0.005, alloy)
brush.bone = "Root"
for i in range(4):
    p = pt(-0.061 + 0.048 * i, 0.17, 1.117 - 0.016 * (i % 2))
    tube(lambda t: p + pt(0.008 * sin(t * pi), 0, 0.037 - 0.064 * t), 0.004, reed[2])
    token(p - Z * 0.043, 0.021, right, toward)


# Wind-worn coat in overlapping triangular leaves. The cut leaves
# part over the front breeches, clearing the shins during a long step.
def skirt(u, v, offset=0):
    a = tau * u
    r = (
        0.167
        + 0.117 * v
        + offset
        + 0.012 * sin(a * 15 + v * 7)
        + 0.011 * sin(a * 7 - v * 4)
    )
    return pt(r * cos(a), 0.058 * v + 0.758 * r * sin(a), 1.169 - 0.817 * v)


brush.bone = "Root"
patch(
    "Petticoat",
    lambda u, v: skirt(u, 0.763 * v),
    68,
    26,
    rear,
    lambda u, v: (325 + 36 * sin(tau * u), 253 + 198 * v),
)
for j in range(12):
    brush.bone = "Tatter." + str(j)
    for i in range(2):
        hem = (
            rng.uniform(0.925, 1.029)
            - i * rng.uniform(0.098, 0.413)
            - 0.131 * max(0, sin(tau * j / 12))
        )

        def strip(u, v):
            t = v * (
                hem
                + 0.053 * sin(u * 6 + j)
                + 0.024 * cos(12 * u + j)
                + 0.015 * sin(37 * u + j)
            )
            return skirt(
                j / 12 + 0.115 * (u - 0.5) + 0.01 * sin(v * 4 + j),
                t,
                0.013 + 0.019 * i + 0.007 * sin(17 * u + t * 5),
            )

        x, y = [(249, 290), (334, 282), (285, 272), (367, 342), (308, 257)][
            (j + i * 2) % 5
        ]
        patch(
            "Tattered hem", strip, 24, 21, rear, lambda u, v: (x + 23 * u, y + 117 * v)
        )
        for k in range(5):
            p = strip(rng.random(), 1)
            drop = rng.uniform(0.01, 0.037)
            tube(
                lambda t: p + pt(0.003 * cos(7 * t), 0.002 * sin(5 * t), -t * drop),
                lambda t: 0.003 * (1 - t) + 0.0002,
                rng.choice(reed),
                5,
            )

for s, (a, e, w) in arms.items():
    brush.bone = "Arm." + s
    oval(a, right * 0.059, toward * 0.062, Z * 0.044, reed[2], 18)

    def shoulder(u, v):
        b = v * pi * 0.66
        r = 0.095 + 0.006 * cos(u * tau * 7 + v * 4)
        return a + pt(
            r * cos(u * tau) * sin(b), r * sin(u * tau) * sin(b), 0.067 * cos(b)
        )

    patch(
        "Mantle join",
        shoulder,
        40,
        14,
        front,
        lambda u, v: (287 + 16 * sin(tau * u), 122 + 34 * v),
    )

    def sleeve(t, v):
        return (
            0.071
            + 0.022 * t
            + 0.007 * cos(t * 17 + v * tau * 3)
            + 0.014 * sin(tau * v * 8 + t * 4)
        )

    shape = arc(a + Z * 0.042, e + Z * 0.033, sleeve)
    patch(
        "Short mantle",
        lambda t, v: shape(
            t + t**4 * (0.107 * sin(tau * v * 6) + 0.035 * cos(28 * tau * v)), v
        ),
        25,
        72,
        front,
        lambda t, v: (302 - 19 * t + 16 * sin(tau * v), 119 + 65 * t),
    )
    shape = arc(
        a,
        e - Z * 0.024,
        lambda t, v: 0.044 + 0.017 * sin(t * pi) - 0.009 * t + 0.003 * cos(tau * v * 4),
    )
    patch(
        "Upper arm",
        shape,
        22,
        29,
        front,
        lambda t, v: (288 - 16 * t + 5 * cos(tau * v), 187 + 54 * t),
    )
    brush.bone = "Forearm." + s
    oval(e, right * 0.043, toward * 0.043, Z * 0.045, skin)
    shape = arc(
        e + Z * 0.031,
        w - Z * 0.015,
        lambda t, v: 0.042 + 0.006 * sin(6 * t) + 0.004 * sin(tau * v * 6 + 1.3 * t),
    )
    patch(
        "Sinewy arm",
        shape,
        22,
        34,
        front,
        lambda t, v: (285 - 18 * t + 6 * cos(tau * v), 187 + 59 * t),
    )
    for j in range(5):
        tube(
            lambda t: shape(t, j / 5 + 0.036 * sin(t * 7 + j)),
            lambda t: 0.0006 + 0.0023 * sin(pi * t),
            shadow if j % 2 else skin,
            15,
        )
    for j in range(4):
        p = w + Z * (0.052 - 0.014 * j)
        ring(
            p,
            0.051 * right,
            0.049 * toward + Z * (0.009 * sin(3 * j)),
            0.007,
            alloy if j % 2 else rim,
            26,
        )
    brush.bone = "Hand." + s
    oval(w, right * 0.043, toward * 0.044, Z * 0.052, skin, 14)
    brush.bone = "Sealed purse." + s

    # Relief raised directly out of the skin. The press mark is a flat
    # centre, a raised rim, then a shallow depression in the tissue.
    def distance(u, v, centre):
        a, b = centre
        du = (u - a + 0.5) % 1 - 0.5
        return sqrt((du * tau * radius(b)) ** 2 + ((v - b) * 0.537) ** 2)

    def skin_surface(u, v):
        dist = min(distance(u, v, c) for c in coins)
        relief = (
            0.0088 * smooth((0.032 - dist) / 0.013)
            + 0.005 * exp(-(((dist - 0.024) / 0.0034) ** 2))
            - 0.003 * exp(-(((dist - 0.033) / 0.005) ** 2))
        )
        muscle = (
            0.005 * sin(8 * tau * u + v * 8)
            + 0.003 * cos(15 * tau * u - 11 * v)
            + 0.002 * sin(v * 27 + u * tau * 4)
        ) * (1 - 0.71 * v)
        return sac_centre(s, v) + radial(u) * (radius(v) + relief + muscle)

    def skinUV(u, v):
        # Take the bruised tones from the fleshy area between the painted
        # coin centres to avoid stamping a second static set over the relief.
        x, y = at(
            v,
            [
                (262, 266),
                (259, 292),
                (253, 321),
                (248, 342),
                (234, 364),
                (229, 386),
                (218, 405),
                (226, 422),
            ],
        )
        spread = at(v, [(7,), (12,), (21,), (17,), (10,), (7,), (6,), (4,)])[0]
        return (
            x
            + spread * cos(tau * u + v * 4)
            + 4 * sin(17 * v + tau * u * 3)
            + 1.8 * cos(u * tau * 9 - 23 * v),
            y
            + 6 * sin(u * tau * 3 + v * 11)
            + 5 * cos(tau * u * 2 + 6 * v)
            + 3 * cos(u * tau * 6 + 28 * v),
        )

    patch("Purse membrane", skin_surface, 117, 88, front, skinUV)

    for j in range(8):
        v = 0.259 + 0.12 * sin(j * 3)
        tube(
            lambda t: skin_surface(j / 8 + 0.017 * sin(t * 6 + j), v * t),
            lambda t: 0.005 * (1 - t) + 0.0003,
            skin if j % 2 else shadow,
            17,
        )
    for j, (a, b) in enumerate(coins):
        # The brass colour is a stain beneath the skin. This pigmented
        # surface and its edge move on the same weights as the membrane.
        def impression(t, v):
            u = a + 0.0235 * v * cos(tau * t) / (tau * radius(b))
            h = b + 0.0235 * v * sin(tau * t) / 0.537
            return skin_surface(u, h) + 0.001 * radial(u)

        x, y = [(205, 367), (190, 391), (183, 369), (192, 351), (199, 399)][j % 5]
        patch(
            "Ghost of a coin",
            impression,
            21,
            6,
            rear,
            lambda t, v: (x + 7.6 * v * cos(tau * t), y + 7.6 * v * sin(tau * t)),
        )
        tube(lambda t: impression(t, 1), 0.0012, skin if j % 2 else cord, 21)
    for j in range(6):
        phase = j / 6 + 0.02 * int(s)
        tube(
            lambda t: skin_surface(
                phase + 0.033 * sin(6 * t + j) + 0.008 * sin(23 * t), 0.059 + 0.428 * t
            ),
            lambda t: 0.0003 + 0.0012 * sin(pi * t),
            shadow if j % 2 else skin,
            19,
        )
    for j in range(7):
        phase = (j + 0.31 * int(s)) / 7

        def vein(t):
            return skin_surface(
                phase + 0.033 * sin(8 * t + j) + 0.008 * sin(17 * t + j),
                0.18 + 0.392 * t,
            )

        tube(vein, lambda t: 0.00024 + 0.00089 * sin(pi * t), shadow, 21)
        tube(
            lambda t: vein(0.24 + t * 0.497)
            + radial(phase + 0.25) * sin(pi * t) * 0.007,
            0.0005,
            skin,
            17,
        )
    for j in range(2):
        tube(
            lambda t: skin_surface(t, 0.88 + 0.013 * j + 0.01 * sin(t * tau * 4)),
            0.0018,
            shadow,
            49,
        )

# Sewn boots and layered ankle wrappings. The soles share one ground plane.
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
        lambda u, v: (295 + 26 * sin(v * tau), 346 + 154 * u),
    )
    brush.bone = "Shin." + s
    # A folded knee pad backs the hollow trouser cuff on the deepest bow.
    oval(k, right * 0.082, toward * 0.077, Z * 0.082, reed[1], 18)
    patch(
        "Puttee",
        arc(h, k, lambda u, v: 0.059 + 0.027 * u + 0.004 * cos(v * tau * 4)),
        27,
        24,
        front,
        lambda u, v: (283 + 3 * u + 10 * cos(v * tau), 588 - 74 * u),
    )
    for j in range(8):

        def wrap(u, v):
            a = tau * u
            progress = (j + u + 0.97 * v) * 0.105
            r = 0.064 + 0.024 * progress + 0.003 * sin(a * 5) + 0.005 * sin(pi * v)
            return h.lerp(k, progress) + pt(
                r * cos(a), r * sin(a), 0.015 * cos(a * 2 + j)
            )

        patch(
            "Linen wrap",
            wrap,
            24,
            5,
            front,
            lambda u, v: (282 + 0.61 * j + 10 * sin(u * tau), 585 - 7 * j - 9 * v),
        )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.069 + 0.018 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.007, reed[1], 60)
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
        lambda u, v: (280 + 14 * sin(tau * u) + 2 * v, 628 - 42 * v),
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

# Blend the impressions into a continuous surface, including their
# undersides. A wide falloff lets the surrounding hide follow the coin
# before stretching back to the shape of the suspended hand.
for s in arms:
    bag = body.vertex_groups["Sealed purse." + s]
    groups = [
        body.vertex_groups.new(name="Impression." + s + "." + str(j))
        for j in range(len(coins))
    ]
    centres = [sac_centre(s, b) + radial(a) * (radius(b) + 0.009) for a, b in coins]
    for v in body.data.vertices:
        if not any(g.group == bag.index for g in v.groups):
            continue
        weights = []
        for g, p in zip(groups, centres):
            amount = smooth((0.052 - (v.co - p).length) / 0.032)
            if amount > 0:
                weights.append((amount, g))
        weights = sorted(weights, key=lambda pair: -pair[0])[:3]
        total = sum(val for val, g in weights)
        if total:
            bag.add([v.index], max(0, 1 - total), "REPLACE")
            for val, g in weights:
                g.add([v.index], val / max(1, total), "REPLACE")


def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = sin(p) * walk
    bob = sin(2 * p) * walk
    idle = sin(p) * (name == "Idle")
    inhale = sin(p * 2) * (name == "Idle")
    wind = beat("Attack", 0, 0.224, 0.273, 0.441)
    arc = beat("Attack", 0.23, 0.456, 0.516, 0.771)
    strike = beat("Attack", 0.303, 0.505, 0.563, 0.777)
    recoil = beat("Attack", 0.529, 0.71, 0.754, 0.968)
    shock = beat("Hit", 0, 0.208, 0.293, 0.677)
    sink = beat("Hit", 0.193, 0.501, 0.572, 1)
    offer = beat("Victory", 0.016, 0.397, 0.677, 0.933)
    weigh = beat("Victory", 0.369, 0.592, 0.624, 0.889)
    look = beat("Victory", 0.603, 0.913)
    slump = beat("Yield", 0.051, 0.817)
    quail = beat("Yield", 0, 0.226, 0.254, 0.645)
    shift = pt(
        0.027 * stride - 0.019 * wind + 0.029 * strike - 0.024 * shock,
        -0.044 * wind + 0.087 * arc - 0.059 * shock + 0.017 * idle,
        -0.015 * bob
        + 0.006 * inhale
        - 0.048 * wind
        - 0.038 * strike
        - 0.023 * recoil
        - 0.061 * sink
        + 0.017 * weigh
        - 0.194 * slump,
    )
    key("Root", Q(), shift)
    spine = Q(
        right,
        0.018 * idle
        + 0.038 * bob
        - 0.084 * wind
        + 0.148 * arc
        + 0.074 * strike
        - 0.173 * shock
        + 0.117 * sink
        - 0.138 * offer
        + 0.065 * weigh
        - 0.082 * quail
        + 0.581 * slump,
    ) @ Q(
        Z,
        0.082 * stride
        - 0.392 * wind
        + 0.363 * arc
        + 0.161 * strike
        - 0.104 * recoil
        - 0.274 * shock
        + 0.137 * sink
        + 0.113 * weigh
        - 0.074 * slump,
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            right,
            0.069 * idle
            + 0.039 * bob
            + 0.247 * wind
            + 0.168 * arc
            + 0.095 * strike
            - 0.283 * shock
            + 0.429 * sink
            + 0.511 * offer
            - 0.357 * weigh
            - 0.156 * look
            + 0.413 * slump,
        )
        @ Q(
            Z,
            0.11 * idle
            + 0.068 * stride
            + 0.36 * wind
            - 0.423 * arc
            + 0.168 * shock
            - 0.357 * offer
            + 0.689 * weigh
            - 0.113 * look
            + 0.193 * slump,
        ),
    )
    key(
        "Hood",
        Q(
            right,
            0.049 * idle
            + 0.106 * bob
            + 0.147 * wind
            - 0.149 * strike
            + 0.141 * recoil
            + 0.199 * shock
            - 0.092 * sink
            + 0.101 * offer
            - 0.216 * slump,
        ),
    )
    key(
        "Tithe",
        Q(
            right,
            0.154 * stride
            + 0.063 * idle
            - 0.157 * wind
            + 0.209 * arc
            - 0.171 * recoil
            + 0.264 * shock
            - 0.257 * sink
            - 0.085 * offer
            - 0.303 * slump,
        ),
    )
    for j in range(12):
        key(
            "Tatter." + str(j),
            Q(
                right,
                0.031 * idle
                + 0.163 * stride * cos(tau * j / 12)
                + 0.081 * bob
                + 0.103 * wind
                - 0.176 * arc
                + 0.095 * recoil
                + 0.139 * shock
                - 0.116 * sink
                - 0.086 * offer
                - 0.392 * slump * max(0, sin(tau * j / 12)),
            ),
        )
    for s, (a, k, h) in legs.items():
        side = int(s)
        phase = side * stride
        dest = (
            h + pt(0, -0.156 * side * cos(p) * walk, 0.087 * max(0, phase) ** 2) - shift
        )
        knee = k.lerp((a + dest) * 0.5, 0.49) + toward * (
            0.061
            + 0.055 * max(0, phase)
            + 0.042 * strike
            + 0.019 * wind
            + 0.024 * sink
            + 0.169 * slump
        )
        thigh = (k - a).rotation_difference(knee - a)
        shin = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, thigh)
        key(
            "Shin." + s,
            thigh.inverted() @ shin,
            thigh.inverted() @ (knee - a) - (k - a),
        )
        key("Foot." + s, shin.inverted(), shin.inverted() @ (dest - knee) - (h - k))
        # A weighted pendulum. The purse lags the shoulder on the upswing,
        # then draws the arm across as the shoulder starts its recovery.
        heavy = s == "-1"
        swing = side * walk * cos(p)
        arm = Q(
            right,
            0.087 * idle
            + side * 0.042 * inhale
            + 0.37 * swing
            + (
                0.591 * wind - 1.37 * arc - 0.19 * strike
                if heavy
                else -0.58 * wind + 0.539 * arc
            )
            + 0.392 * shock
            - 0.184 * sink
            - 0.623 * offer
            + 0.121 * side * weigh
            + 0.274 * slump
            - 0.339 * quail,
        ) @ Q(
            toward,
            side
            * (
                0.054 * idle
                + 0.211 * wind
                + 0.186 * arc
                + 0.184 * shock
                + 0.146 * offer
                + 0.154 * slump
            ),
        )
        elbow = Q(
            right,
            -0.126 * idle
            - 0.127 * stride * side
            - 0.37 * wind
            - (0.377 * strike if heavy else 0.28 * arc)
            - 0.414 * shock
            + 0.12 * sink
            - 0.831 * offer
            - 0.133 * side * weigh
            - 0.271 * quail,
        )
        key("Arm." + s, arm)
        key("Forearm." + s, elbow)
        key(
            "Hand." + s,
            Q(
                Z,
                -0.161 * side * idle
                - 0.134 * stride
                + 0.176 * wind
                - 0.341 * strike
                + 0.167 * shock
                + 0.281 * side * offer,
            ),
        )
        drag = Q(
            right,
            0.123 * idle
            - 0.168 * side * stride
            + 0.037 * swing
            + (
                -0.185 * wind + 0.493 * arc - 0.431 * strike - 0.419 * recoil
                if heavy
                else 0.081 * wind - 0.282 * arc + 0.124 * recoil
            )
            + 0.293 * shock
            - 0.386 * sink
            + 0.954 * offer
            + 0.211 * side * weigh
            - 0.178 * slump
            + 0.332 * quail,
        ) @ Q(
            toward,
            side
            * (
                0.036 * inhale
                + 0.172 * wind
                - 0.071 * strike
                + 0.167 * shock
                - 0.106 * offer
                + 0.059 * slump
            ),
        )
        key("Sealed purse." + s, drag)
        for j, (u, v) in enumerate(coins):
            # A wave crosses each coin cluster. Shared tangential travel
            # keeps adjacent discs from intersecting under the skin.
            phase = tau * u + side * 0.5
            run = (
                sin(p * 2 + phase)
                if walk
                else (sin(p + phase) - sin(phase)) * 0.63 * (name == "Idle")
            )
            fall = (
                0.017 * run
                + 0.012 * wind
                - 0.018 * arc
                + 0.019 * recoil
                - 0.016 * shock
                + 0.018 * sink
                - 0.014 * offer
                + 0.013 * weigh
                + 0.016 * slump
            )
            tangent = radial(u + 0.25)
            key(
                "Impression." + s + "." + str(j),
                Q(tangent, fall * 2),
                Z * fall
                + 0.006 * run * tangent
                + radial(u)
                * (
                    0.003 * sin(j + 2) * run
                    + 0.005 * strike
                    - 0.004 * wind
                    + 0.004 * weigh
                ),
            )


bake(rig, (88, 36, 44, 18, 64, 46), pose)
