"""Nara Shale, the Salt Slab Singer. Fitted on her studio skeleton."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 31086
rig = body.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Salt slab singer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(8472)
front = paint("Salt", folder / "march-concepts/nara_shale.webp")
rear = paint("Marsh", folder / "march-back-paintings/nara_shale-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.212, 0.102, 0.066))
rose = material("Nail beds", (0.284, 0.152, 0.106))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.023 * k, 0.016 * k, 0.012 * k))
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
indigo = material("Indigo", (0.018, 0.024, 0.048))
hip = pt(0, 0, 0.978)
pivot = pt(0.002, 0.019, 1.705)
tin = material("Pewter", (0.29, 0.247, 0.216))
tin.metallic = 0.683

cream = material("Parchment", (0.472, 0.327, 0.185))
ink = material("India ink", (0.009, 0.013, 0.021))
gilt = material("Star gold", (0.644, 0.391, 0.131))
gilt.metallic = 0.586
gilt.roughness = 0.321
sable = material("Agate", (0.029, 0.048, 0.087))
silver = [
    material("Pewter" + str(i), (0.117 * k, 0.091 * k, 0.071 * k))
    for i, k in enumerate([0.5, 1, 1.47, 2])
]


arms = {
    "-1": (
        pt(-0.184, 0.011, 1.466),
        pt(-0.361, 0.143, 1.228),
        pt(-0.385, 0.239, 1.461),
        pt(-0.422, 0.258, 1.534),
    ),
    "1": (
        pt(0.183, 0.021, 1.466),
        pt(0.409, 0.089, 1.241),
        pt(0.574, 0.261, 1.298),
        pt(0.615, 0.283, 1.346),
    ),
}
handles = {"-1": X, "1": Z}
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

    axis = handles[s]
    for j, d in enumerate(digits):
        p = h + axis * (0.031 - 0.021 * j)
        place(d + "." + s, p, p + X * sign * 0.043, "Hand." + s)
    place(
        "Thumb." + s,
        h + pt(0.009 * sign, 0, 0.016),
        h + pt(-0.026 * sign, 0.026, 0.029),
        "Hand." + s,
    )
    top = hip + X * 0.096 * sign
    foot = pt(sign * 0.149, -sign * 0.046, 0.121)
    knee = top.lerp(foot, 0.501) + toward * 0.082
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.136, -0.08), "Shin." + s)
    legs[s] = (top, knee, foot)


hand = arms["-1"][3]
shard = arms["1"][3] + pt(0.052, -0.034, 0.082)
rail = pt(-0.981, 0.054, 0.167).normalized()
pins = [hand + rail * (0.037 + 0.062 * j) - Z * 0.013 for j in range(4)]
lengths = [0.194, 0.147, 0.237, 0.158]
place("Implement", hand, hand + rail * 0.284, "Hand.-1")
place("Fragment", shard, shard + Z * 0.141, "Hand.1")
for j, a in enumerate(pins):
    place(f"Chime.{j}", a, a - Z * lengths[j], "Implement")
    place(
        f"Clapper.{j}",
        a - Z * lengths[j] * 0.649,
        a - Z * (lengths[j] + 0.018),
        f"Chime.{j}",
    )
place("Scrip", pt(-0.143, 0.143, 1.089), pt(-0.186, 0.187, 0.841), "Root")
place("Pennant", pt(-0.143, -0.069, 1.551), pt(-0.341, -0.33, 1.154), "Spine")
place("Streamer", pt(-0.341, -0.33, 1.154), pt(-0.634, -0.471, 0.644), "Pennant")
place("Tabard", pt(0.044, 0.201, 1.093), pt(0.074, 0.267, 0.388), "Root")
for j in range(8):
    a = tau * j / 8
    p = pt(0.191 * sin(a), -0.174 * cos(a), 1.082)
    place(f"Rear drape.{j}", p, p - Z * 0.611, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
# The face wrap defeated the automatic landmark detector. The visible
# temple, outer and inner sockets and bridge are plotted at 660 px.
# Infer the shadowed half around the axis of the bridge.
brush.bone = "Head"
view = Q(Z, 0.383) @ Q(Y, -0.088) @ Q(X, -0.171)
R, F, H = view @ X, view @ toward, view @ Z


def head(x, y, z):
    return pivot + R * x + F * y + H * z


rows = [
    (0.121, 0.018, 0.031, 0, 344, 29, 351, 28),
    (0.097, 0.054, 0.064, 0.001, 340, 35, 354, 33),
    (0.071, 0.072, 0.077, 0.002, 337, 42, 357, 37),
    (0.047, 0.081, 0.086, 0.006, 335, 49, 359, 43),
    (0.033, 0.082, 0.083, 0.011, 334, 53, 361, 46),
    (0.019, 0.082, 0.079, 0.015, 334, 56, 362, 49),
    (0.009, 0.083, 0.082, 0.019, 333, 59, 363, 52),
    (-0.004, 0.081, 0.087, 0.026, 331, 62, 365, 55),
    (-0.018, 0.078, 0.085, 0.029, 331, 64, 366, 57),
    (-0.036, 0.071, 0.081, 0.016, 328, 67, 368, 62),
    (-0.068, 0.057, 0.079, 0.003, 326, 74, 363, 71),
    (-0.094, 0.037, 0.069, 0, 327, 83, 358, 80),
]


def face(u, v):
    z, w, d, n, *_ = at(v, rows)
    a = (u - 0.5) * pi
    x = w * sin(a)
    y = d * cos(a) + n * exp(-((x / 0.014) ** 2))
    y -= 0.005 * exp(-(((z - 0.019) / 0.011) ** 2) - ((abs(x) - 0.034) / 0.016) ** 2)
    y += 0.007 * exp(-(((z + 0.012) / 0.019) ** 2) - ((abs(x) - 0.049) / 0.021) ** 2)
    return head(x, y, z)


def portrait_uv(u, v):
    z, w, d, n, x, y, x2, y2 = at(v, rows)
    a = abs((u - 0.5) * pi)
    f = 0.855 * sin(a) + 0.145 * (1 - cos(a))
    return x2 + (x - x2) * f, y2 + (y - y2) * f


patch("Bridge and cheeks", face, 96, 66, front, portrait_uv)
oval(head(0, -0.019, 0.009), R * 0.079, F * 0.081, H * 0.088, skin, 32)
for s in (-1, 1):
    ear = head(0.082 * s, 0.001, -0.015)
    oval(ear, 0.014 * R, 0.018 * F, 0.026 * H, skin)
    oval(ear + 0.016 * F, 0.008 * R, 0.003 * F, 0.016 * H, shadow)
    ring(ear + 0.013 * F, 0.012 * R, 0.021 * H, 0.0031, skin)
    ring(ear - 0.027 * H, 0.013 * R, 0.019 * H, 0.0025, brass)

    def brow(t):
        return (
            face(
                0.5 + s * (0.059 + 0.209 * t),
                (3.411 - 0.583 * sin(pi * t) + 0.424 * t) / 11,
            )
            + F * 0.003
        )

    for i in range(7):
        tube(
            lambda t: brow(t)
            + H * (0.00084 * i - 0.003 + 0.0015 * sin(t * 9 + i * 0.45))
            + R * 0.0005 * i * s * t,
            lambda t: 0.00152 * max(0, sin(pi * t)) ** 0.62 + 0.00019,
            wisps[i % 3],
            18,
        )
lash = bpy.data.materials["Lash charcoal"]
iris = bpy.data.materials["Hazel"]
light = bpy.data.materials["Catchlight"]
white = bpy.data.materials["Warm sclera"]
white.diffuse_color = (0.388, 0.291, 0.222, 1)
gaze = 0.557
opening = 0.00436
for s in (-1, 1):
    a, b = [face(0.5 + 0.139 * s + k, 5 / 11) + F * 0.0033 for k in (-0.059, 0.059)]
    dx = (b - a).normalized()
    n = dx.cross(H).normalized()
    dz = n.cross(dx)
    w = (b - a).length

    def cornea(u, v):
        arc = sin(pi * u)
        return (
            a.lerp(b, u)
            + n * (0.00031 + 0.004 * arc * (1 - 0.279 * v * v))
            + dz * arc * (0.00023 + 0.001 * s * (u - 0.5) + v * opening)
        )

    brush.grid("Cornea", lambda t, v: cornea(t, 2 * v - 1), 36, 12, white)
    for r, d, mat in [
        (0.00645, 0.00016, lash),
        (0.00577, 0.00029, iris),
        (0.00344, 0.00045, lash),
        (0.00079, 0.00067, light),
    ]:

        def disk(u, v):
            x = gaze + (r * v * cos(tau * u) - (0.00172 if mat == light else 0)) / w
            z = r * v * sin(tau * u) + (0.00233 if mat == light else 0.00077)
            return cornea(x, min(1, max(-1, z / (opening * sin(pi * x))))) + n * d

        brush.grid("Amber iris", disk, 34, 11, mat)
    for h in (-1, 1):
        tube(
            lambda t: cornea(t, h) + dz * h * 0.00085,
            lambda t: 0.00041 + 0.00114 * sin(pi * t),
            skin,
            31,
        )
    tube(
        lambda t: cornea(t, 1) + n * 0.0011,
        lambda t: 0.00029 + 0.00068 * sin(pi * t),
        lash,
        31,
    )
    tube(
        lambda t: cornea(t, 1) + dz * 0.003 + n * 0.0003,
        lambda t: 0.00017 + 0.00024 * sin(pi * t),
        shadow,
        27,
    )
    for sign in (-1, 1):
        brush.grid(
            "Lid fold",
            lambda u, v: cornea(u, sign) - n * 0.005 * v + dz * sign * 0.0054 * v,
            31,
            9,
            skin,
        )
# An inner turn sits beneath the shingled veil.
oval(head(0, 0.006, -0.078), R * 0.093, F * 0.102, H * 0.074, reed[1], 35)

# Swathed from chin to bridge. The separate courses turn below
# both cheekbones and leave the eyes fully visible in profile.
for j in range(4):

    def veil(u, v):
        a = tau * u
        r = (
            0.101
            + 0.009 * j
            + 0.007 * sin(2 * a + 4 * v + j)
            + 0.004 * cos(a * 9 - v * 6)
            + 0.005 * sin(pi * v)
        )
        return head(
            (r - 0.008) * sin(a),
            r * cos(a) + 0.015,
            -0.008
            - 0.035 * j
            - 0.074 * v
            - 0.032 * sin(a * 0.5) ** 2
            + 0.008 * sin(a * 3 + j * 1.857)
            + 0.006 * cos(a),
        )

    patch(
        "Madder veil",
        veil,
        79,
        13,
        front,
        lambda u, v: (342 + 17 * sin(tau * u), 72 + 6 * v + 8 * j - 7 * sin(tau * u)),
    )
    tube(lambda u: veil(u, 0.037), 0.0022, reed[3], 79)
    if j == 1:
        for i in range(18):
            tube(
                lambda t: veil(-0.192 + 0.021 * (i + 0.74 * t), 0.057), 0.0011, straw, 5
            )
oval(head(0, -0.017, 0.029), R * 0.086, F * 0.081, H * 0.111, wisps[1], 36)
# A looped braid at the nape; the russet cloth crosses behind the
# ears, so the bun and scalloped edges remain visible from the back.
oval(head(0, -0.051, 0.021), R * 0.083, F * 0.084, H * 0.112, reed[1], 42)
center = head(-0.006, -0.133, 0.016)
oval(center, R * 0.083, F * 0.076, H * 0.089, wisps[0], 39)
for i in range(81):
    a = i * tau / 81
    phase = rng.random() * tau

    def braid(t):
        b = 0.216 + pi * 0.847 * t
        q = a + 1.326 * t + 0.167 * sin(9 * t + phase)
        r = 0.081 + 0.008 * sin(14 * t + a) + 0.005 * sin(t * 22 + phase)
        return center + r * (sin(q) * sin(b) * R + cos(b) * F + cos(q) * sin(b) * H)

    tube(braid, lambda t: 0.0048 + 0.001 * sin(8 * t), rng.choice(wisps), 23)
for j in range(3):

    def kerchief(u, v):
        a = tau * u
        r = 0.105 + 0.012 * sin(v * pi) + 0.006 * sin(9 * a + 6 * v) + 0.003 * j
        return head(
            r * sin(a),
            0.063 - 0.047 * j - 0.077 * v - 0.047 * (1 - cos(a)) + 0.009 * cos(a * 3),
            0.027 + (r + 0.006) * cos(a),
        )

    patch(
        "Knotted band",
        kerchief,
        63,
        17,
        front,
        lambda u, v: (305 + 11 * sin(tau * u), 47 + 11 * j + 9 * v),
    )
    tube(lambda t: kerchief(t, 0.013), 0.003, reed[2], 65)
for s in (-1, 1):
    for j in range(24):
        a = rng.random() * tau
        d = rng.uniform(0.132, 0.184)

        def curl(t):
            u = t * 10 + a
            return head(
                s * (0.018 + 0.068 * sin(1.717 * t) + 0.009 * sin(u)),
                0.079 + 0.017 * cos(u) - 0.026 * t - 0.00091 * j,
                0.134 - d * t + 0.017 * sin(11 * t + 0.281 * j),
            )

        tube(curl, lambda t: 0.0036 - 0.0028 * t, rng.choice(wisps), 26)
    for j in range(7):
        a = rng.random() * tau
        tube(
            lambda t: center
            + R * s * (0.071 + 0.04 * t + 0.011 * sin(21 * t + a))
            + F * (-0.034 - 0.068 * t + 0.022 * cos(16 * t + a))
            + H * (0.012 - 0.148 * t + 0.022 * sin(19 * t + a)),
            lambda t: 0.0035 - 0.0029 * t,
            rng.choice(wisps),
            32,
        )
brush.bone = "Spine"
patch(
    "Throat",
    arc(
        pt(0, 0.019, 1.508),
        pt(0.005, 0.024, 1.703),
        lambda t, v: 0.062 + 0.004 * sin(4 * tau * v + 3 * t) - 0.011 * sin(t * pi),
    ),
    31,
    31,
    front,
    lambda t, v: (320 + 5 * sin(tau * v), 101 - 17 * t),
)


def bodice(u, v):
    a = tau * u
    w, d, z = at(
        v,
        [
            (0.223, 0.181, 1.056),
            (0.178, 0.149, 1.193),
            (0.225, 0.199, 1.338),
            (0.243, 0.191, 1.427),
            (0.227, 0.126, 1.511),
            (0.064, 0.069, 1.559),
        ],
    )
    r = 0.004 * cos(14 * a + 12 * v) + 0.003 * sin(9 * a - 17 * v)
    return pt((0.881 * w + r) * cos(a), (0.843 * d + r) * sin(a), z)


patch(
    "Waxed linen",
    bodice,
    67,
    34,
    rear,
    lambda u, v: (342 + 34 * cos(tau * u), 212 - 72 * v),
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


def shawl(u, v):
    a = u * tau
    r = (
        0.112
        + 0.157 * v
        + 0.019 * sin(a + 7 * v)
        + 0.012 * sin(17 * v - 3 * a)
        + 0.009 * sin(13 * a)
    )
    return pt(
        r * sin(a) - 0.018 * v,
        r * cos(a) * (0.922 - 0.253 * v),
        1.615
        - 0.104 * v
        - 0.059 * cos(a - 0.418)
        - 0.049 * cos(a * 2) * v
        + 0.027 * sin(a * 5 + 8 * v),
    )


patch(
    "Shoulder mantle",
    shawl,
    94,
    36,
    rear,
    lambda u, v: (309 + 19 * sin(tau * u), 124 + 33 * v),
)
for v in (0.026, 0.367, 0.79, 0.979):
    tube(lambda u: shawl(u, v), 0.0032, straw, 82)
tufts(lambda u: shawl(u, 0.995), 73, 0.0016, [oak, straw, cream])


# The sun-bleached cape has two joints and an irregular fork in the
# tail. Share the row at the bend between the two related weights.
def cape(u, v):
    r = 0.271 + 0.149 * v
    return pt(
        -0.151 - 0.253 * v - 0.227 * v * v + r * (u - 0.5) + 0.034 * sin(8 * v + u),
        -0.11 - 0.496 * v - 0.036 * cos(7 * u + 9 * v) - 0.028 * sin(13 * u - 7 * v),
        1.528
        - v
        * (0.898 + 0.079 * sin(11 * u) + 0.186 * abs(2 * u - 1) + 0.024 * sin(65 * u)),
    )


brush.bone = "Pennant"
panel = patch(
    "Singer's train", cape, 68, 42, rear, lambda u, v: (283 + 29 * u, 174 + 172 * v)
)


def split(obj, frac):
    tail = obj.vertex_groups.new(name="Streamer")
    for point in obj.data.vertices:
        weight = smooth((frac(point.index) - 0.254) / 0.364)
        tail.add([point.index], weight, "REPLACE")
        obj.vertex_groups["Pennant"].add([point.index], 1 - weight, "REPLACE")


split(panel, lambda i: (i // 69) / 42)
for k in range(6):
    u = 0.084 + 0.164 * k
    tube(lambda t: cape(u, t * 0.249), 0.003, reed[2], 14)
brush.bone = "Streamer"
tufts(lambda u: cape(u, 1), 68, 0.0031, [oak, red, reed[3]])
for k in range(4):
    u = 0.172 + 0.21 * k
    tube(lambda t: cape(u, 0.697 + 0.293 * t), 0.0028, reed[3], 18)
    p = cape(u, 0.741) - toward * 0.006
    ring(p, 0.031 * X, 0.036 * Z, 0.0028, straw)
    ring(p, 0.011 * X, 0.014 * Z, 0.0021, straw)
    tube(
        lambda t: cape(u, 0.969) + pt(0.012 * sin(9 * t), -0.013 * t, -0.097 * t),
        0.0032,
        oak,
    )
brush.bone = "Spine"
for s in (-1, 1):

    def strap(u, v):
        a = 0.5 - 0.25 * s + 0.226 * (u - 0.5) + 0.024 * (v - 0.5)
        return bodice(a, 0.121 + 0.734 * u) + toward * s * 0.012

    patch("Sash", strap, 34, 7, rear, lambda u, v: (375 + 4 * v, 184 + 28 * u))
    for v in (0.11, 0.88):
        tube(lambda u: strap(u, v), 0.0026, reed[3], 34)
    for i in range(10):
        bead(strap(0.09 * i + 0.066, 0.5), 0.0038, brass)
for j in range(3):
    ring(pt(0.016, 0.169, 1.434 - 0.04 * j), X * 0.019, Z * 0.026, 0.003, brass)
brush.bone = "Root"
oval(hip, 0.184 * X, 0.167 * Y, 0.146 * Z, reed[2], 23)
# Offset three cut layers so an opening never runs through to daylight.
for i in range(8):
    brush.bone = f"Rear drape.{i}"
    for j in range(3):

        def linen(u, v):
            a = tau * (i + 1.183 * (u - 0.5) - 0.21 * j - 0.315 * v) / 8
            r = (
                0.173
                + 0.011 * j
                + 0.155 * v
                + 0.014 * cos(13 * a + 3 * v)
                + 0.009 * cos(27 * a - 6 * v)
            )
            drop = (
                0.763
                - 0.048 * j
                + 0.043 * sin(5 * a + j)
                + 0.039 * cos(7 * a)
                + 0.013 * sin(71 * a)
                + 0.007 * cos(119 * a)
            )
            return pt(
                r * sin(a), -0.948 * r * cos(a), 1.112 - v * drop - 0.017 * cos(a * 2)
            )

        x, z = [(301, 411), (377, 363), (341, 251)][j]
        patch("Bias cloth", linen, 37, 22, rear, lambda u, v: (x + 24 * u, z + 68 * v))
        tufts(lambda u: linen(u, 1), 14, 0.0017, [straw, reed[2], reed[3]])
        if j == 2:
            tube(lambda t: linen(0.041, t), 0.0021, oak, 31)
            repair(lambda t: linen(0.432 + 0.17 * t, 0.617 + 0.164 * t), 6, X, straw)
brush.bone = "Tabard"


def apr(u, v):
    a = 0.139 + 0.679 * (u - 0.5) - 0.914 * v
    r = 0.218 + 0.196 * v + 0.014 * sin(u * 13 + 5 * v)
    return pt(r * sin(a), r * cos(a), 1.128 - v * (0.684 + 0.051 * cos(29 * u)))


patch(
    "Russet crossfall",
    apr,
    36,
    38,
    front,
    lambda u, v: (321 - 48 * v + 11 * u, 294 + 109 * v),
)
for u in (0.037, 0.978):
    tube(lambda t: apr(u, t), 0.0041, reed[2], 41)
tufts(lambda u: apr(u, 1), 31, 0.0028, [oak, red, straw])
for i in range(6):
    p = apr(0.447, 0.147 + 0.116 * i) + toward * 0.009
    ring(p, 0.017 * X, 0.021 * Z, 0.0023, brass)
    bead(p, 0.007, straw)
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(0.201 * cos(a), 0.199 * sin(a), 1.057 + 0.086 * v + 0.011 * cos(3 * a))


patch(
    "Double hide",
    belt,
    69,
    11,
    rear,
    lambda u, v: (350 + 32 * cos(tau * u), 221 + 14 * v),
)
for v in (0.021, 0.973):
    tube(lambda u: belt(u, v), 0.0046, oak, 65)
for i in range(35):
    bead(belt(i / 35, 0.5), 0.0041, brass)
for s in (-1, 1):
    buckle = pt(0.013, 0.201 * s, 1.104 - 0.013 * s)
    corners = [
        buckle + pt(x, 0, z)
        for x, z in [
            (-0.029, -0.026),
            (-0.029, 0.026),
            (0.029, 0.026),
            (0.029, -0.026),
            (-0.029, -0.026),
        ]
    ]
    tube(lambda t: V(at(t, corners)), 0.0052, brass, 28)
    tube(lambda t: buckle + pt(0.036 * t, s * 0.006 * t, 0), 0.0032, gilt)
brush.bone = "Scrip"
for i in range(2):
    p = pt(-0.146 - 0.042 * i, 0.153 + 0.066 * i, 0.827 - 0.179 * i)
    base = pt(-0.119 - 0.032 * i, 0.156, 1.114)
    for j in range(11 + i * 7):
        q = base.lerp(p, j / (11 + i * 7))
        ring(q, 0.012 * (X if j % 2 else Y), 0.022 * Z, 0.0027, brass)

    def bag(u, v):
        a = tau * u
        r = 0.059 * max(0, sin(pi * v)) ** 0.579 + 0.004 * sin(a * 9 + 5 * v)
        return p + pt(r * cos(a), r * sin(a), 0.061 * cos(pi * v))

    patch(
        "Listening weight",
        bag,
        29,
        17,
        front,
        lambda u, v: (299 + 11 * cos(tau * u), 292 + 24 * v),
    )
    for u in range(5):
        tube(lambda t: bag(u * 0.2, t), 0.0027, reed[1])
    for v in (0.149, 0.7):
        tube(lambda u: bag(u, v), 0.0032, brass, 29)
# Fold the two-joint train into the armature's main mesh.
bpy.ops.object.select_all(action="DESELECT")
panel.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
for s, (a, k, h) in legs.items():
    brush.bone = "Thigh." + s
    oval(k.lerp(a, 0.5), 0.067 * X, 0.067 * Y, 0.273 * Z, reed[1], 16)

    def trousers(u, v):
        q = u * tau
        r = 0.064 + 0.014 * v + 0.006 * sin(5 * q + v * 7) + 0.007 * sin(31 * v + 8 * q)
        return k.lerp(a, v) + pt(r * cos(q), r * sin(q), -0.046)

    patch(
        "Leather breeks",
        trousers,
        38,
        26,
        rear,
        lambda u, v: (268 + 19 * sin(tau * u), 519 - 58 * v),
    )

    # Close the gathered cloth under each kneecap. The cut is visible
    # when she drops to take a sample.
    def tucked(u, v):
        a = tau * u
        return trousers(u, 0).lerp(k - Z * 0.129, v) + pt(
            0.012 * cos(a), 0.012 * sin(a), -0.024
        ) * sin(pi * v)

    patch(
        "Roll",
        tucked,
        38,
        12,
        rear,
        lambda u, v: (276 + 18 * sin(tau * u), 514 - 28 * v),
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
    patch(
        "Gaiters",
        arc(h, k, lambda u, v: 0.051 + 0.008 * u + 0.007 * cos(24 * u + 3 * tau * v)),
        33,
        32,
        front,
        lambda u, v: (239 + 9 * cos(v * tau), 562 - 36 * u),
    )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.058 + 0.003 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.0043, reed[2], 60)
    brush.bone = "Foot." + s
    sole = h - Z * h.z

    def shoe(t, v):
        a = t * tau
        z, width, length, shift = at(
            v,
            [
                (0, 0.066, 0.126, 0.052),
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
        lambda u, v: (237 + 12 * sin(tau * u), 622 - 66 * v),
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

# Loose pointed sleeves with an open hem. The arm continues inside
# for the exposed last span to the hammered bracelets.
for s, (a, e, w, h) in arms.items():
    brush.bone = "Arm." + s
    sign = int(s)
    oval(a, 0.076 * X, 0.079 * Y, 0.083 * Z, straw)

    def blouse(u, v):
        r = (
            0.071
            + 0.036 * v
            + 0.01 * sin(8 * u * tau + 7 * v)
            + 0.008 * sin(13 * u * tau - 5 * v)
        )
        return a.lerp(e, v) + pt(r * cos(tau * u), r * sin(tau * u), 0.029 - 0.073 * v)

    patch(
        "Shirtsleeve",
        blouse,
        48,
        31,
        front,
        lambda u, v: (282 + 9 * sin(tau * u), 150 + 41 * v),
    )

    def free(u, v):
        return blouse(u, 0.842 + 0.176 * v) + pt(
            0.042 * sign * v,
            0.021 * sin(5 * tau * u) * v,
            -(0.137 + 0.089 * sin(tau * u) + 0.017 * sin(tau * 7 * u)) * v,
        )

    patch(
        "Open hanging hem",
        free,
        48,
        16,
        front,
        lambda u, v: (284 + 8 * sin(tau * u), 204 + 21 * v),
    )
    tube(lambda u: free(u, 0.961), 0.0046, straw, 47)
    tufts(lambda u: free(u, 1), 24, 0.0013, [oak, cream, straw])
    brush.bone = "Forearm." + s
    oval(e, 0.052 * X, 0.049 * Y, 0.048 * Z, skin, 19)
    forearm = arc(
        e,
        w,
        lambda t, v: 0.044
        + 0.005 * sin(5 * t)
        - 0.009 * t
        + 0.0017 * sin(tau * 4 * v + 5 * t),
        Y,
    )
    patch(
        "Sunburnt arm",
        forearm,
        19,
        29,
        front,
        lambda t, v: (265 - 27 * t + 3 * sin(tau * v), 219 - 54 * t),
    )
    for j in range(6):
        tube(
            lambda t: forearm(0.681 + 0.053 * j + 0.024 * sin(tau * t + j), t),
            0.0044,
            [reed[1], tin, brass, oak, gilt, reed[2]][j],
            27,
        )
    brush.bone = "Hand." + s
    oval(w, X * 0.034, Y * 0.033, Z * 0.033, skin, 15)
    if sign < 0:
        oval(w.lerp(h, 0.588), X * 0.031, Y * 0.025, Z * 0.057, skin, 21)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s

            def finger(t):
                a = 3.967 * t - 0.676
                return (
                    hand
                    + rail * (0.033 - 0.021 * j + 0.013 * sin(4 * t + j))
                    + pt(
                        0.014 * (1 - t), 0.026 * sin(a), 0.03 * cos(a) - 0.012 * (1 - t)
                    )
                )

            tube(finger, lambda t: 0.0115 - 0.0031 * t + 0.0009 * cos(t * 13), skin, 19)
            for t in (0.33, 0.62, 1):
                bead(finger(t), 0.0112 - 0.0024 * t, skin)
            oval(finger(0.917) + toward * 0.009, 0.006 * X, 0.002 * Y, 0.008 * Z, rose)
        brush.bone = "Thumb.-1"

        def thumb(t):
            return w.lerp(hand, t) + pt(
                -0.065 * t, -0.026 * sin(t * pi), 0.012 * sin(t * pi)
            )

    else:
        oval(w.lerp(h, 0.876), X * 0.053, Y * 0.029, Z * 0.059, skin, 19)
        for j, d in enumerate(digits):
            brush.bone = d + "." + s

            def finger(t):
                return h + pt(
                    -0.016 + 0.018 * j + 0.049 * t + 0.009 * t * cos(j) + 0.008 * j * t,
                    0.008 + 0.011 * sin(t * pi) + 0.008 * t + 0.003 * cos(4 * t + j),
                    -0.009
                    - 0.006 * j
                    + 0.116 * t
                    - 0.013 * j * t
                    + 0.012 * sin(t * 4 + j),
                )

            tube(finger, lambda t: 0.0113 - 0.0036 * t + 0.001 * cos(t * 11), skin, 21)
            for t in (0.289, 0.641, 1):
                bead(finger(t), 0.0117 - 0.0031 * t, skin)
            oval(finger(0.928) + toward * 0.009, 0.006 * X, 0.002 * Y, 0.007 * Z, rose)
            tube(
                lambda t: w.lerp(finger(0.122), t) + toward * 0.023 * sin(pi * t),
                0.0031,
                skin,
                14,
            )
        brush.bone = "Thumb.1"

        def thumb(t):
            a = t * 2.991
            return h + pt(
                -0.014 - 0.039 * sin(a) + 0.038 * t, -0.05 * (1 - cos(a)), 0.073 * t
            )

    tube(thumb, lambda t: 0.016 - 0.006 * t, skin, 18)
    bead(thumb(1), 0.011, skin)
# A salt tablet broken from the tall seam. Rough chipped edge loops
# around a vein crossing both broad faces.
brush.bone = "Fragment"


def stone(u, v):
    a = u * tau
    x = 0.063 * (1 if cos(a) > 0 else -1) * abs(cos(a)) ** 0.431
    z = 0.095 * (1 if sin(a) > 0 else -1) * abs(sin(a)) ** 0.489
    return shard + pt(
        x + 0.019 * sin(a) + 0.006 * sin(11 * a) + 0.003 * cos(v * 7 + 13 * a),
        0.044 * (2 * v - 1),
        z + 0.007 * cos(17 * a + v),
    )


patch(
    "Salt fracture",
    stone,
    62,
    11,
    front,
    lambda u, v: (579 + 8 * v, 215 + 64 * sin(tau * u)),
)
for side in (-1, 1):

    def slab(u, v):
        return stone(u, (1 + side) / 2).lerp(
            shard + toward * 0.044 * side, v
        ) + toward * side * (
            0.003 * cos(tau * 13 * u + 7 * v) * (1 - v) + 0.005 * sin(pi * v)
        )

    def crystal(u, v):
        d = slab(u, v) - shard
        return (526 + d.x * 342, 262 - d.z * 562)

    patch("Rose crystal", slab, 62, 22, front, crystal)
    for k in range(3):

        def split(t):
            return shard + pt(
                0.025 * (k - 1) + 0.015 * cos(t * 9 + k), side * 0.048, 0.08 - 0.16 * t
            )

        tube(split, lambda t: 0.0014 + 0.0011 * sin(19 * t + k), oak, 22)
        for j in range(5):
            a = split(0.14 + 0.169 * j)
            tube(
                lambda t: a
                + pt((0.014 * t + 0.004 * sin(t * 8)) * (-1) ** j, 0, 0.021 * t),
                lambda t: 0.0016 - 0.0015 * t,
                reed[1],
                8,
            )
brush.bone = "Implement"
for i in range(2):
    base = hand + Z * (0.011 - 0.032 * i)
    tube(lambda t: base + rail * (0.334 * t - 0.066), 0.0132, oak, 31)
    for j in range(5):
        q = base + rail * (0.077 * j - 0.049)
        ring(q, Y * 0.0149, Z * 0.0149, 0.0035, brass, 17)
        ring(q + rail * 0.008, Y * 0.0147, Z * 0.0147, 0.0024, reed[1], 17)
for p in pins:
    tube(lambda t: p + Z * (0.034 - 0.061 * t), 0.006, iron, 6)
# Each of the bells has a distinct length, crown and clapper.
for j, p in enumerate(pins):
    length = lengths[j]
    width = [0.027, 0.022, 0.034, 0.025][j]
    brush.bone = f"Chime.{j}"
    for i in range(5):
        ring(
            p - Z * (0.019 + 0.061 * i) * length * 3.67,
            X * 0.008 if i % 2 else Y * 0.008,
            Z * 0.011,
            0.0024,
            iron,
            15,
        )
    tube(lambda t: p - Z * t * length * 0.46, 0.0033, brass)

    def bell(u, v):
        a = tau * u
        h, r = at(
            v,
            [
                (0.292, 0.12),
                (0.361, 0.451),
                (0.407, 0.478),
                (0.434, 0.391),
                (0.814, 0.686),
                (0.92, 0.899),
                (0.968, 1),
                (1, 0.984),
                (0.982, 0.839),
                (0.741, 0.507),
                (0.426, 0.24),
            ],
        )
        return p + pt(width * r * cos(a), width * r * sin(a), -h * length)

    brush.grid("Bell bronze", bell, 27, 31, brass)
    for v in (0.136, 0.238, 0.499, 0.638):
        tube(lambda u: bell(u, v), 0.0022, gilt if v < 0.44 else iron, 31)
    for k in range(7):
        bead(bell(k / 7, 0.471), 0.0026, gilt)
    brush.bone = f"Clapper.{j}"
    tube(lambda t: p - Z * length * (0.633 + 0.386 * t), 0.0031, iron)
    bead(p - Z * length * 1.027, 0.009, brass)
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = float(name == "Move")
    stride = walk * sin(p)
    stepdown = walk * sin(p) ** 2
    breath = float(name == "Idle") * sin(p * 2)
    # Test a note, bring the tablet to the ear and listen to it fade.
    note = beat("Idle", 0.037, 0.174, 0.19, 0.308)
    hear = beat("Idle", 0.161, 0.404, 0.614, 0.92)
    answer = beat("Idle", 0.532, 0.65, 0.731, 0.991)
    # She leans toward the hollow, sweeps out to clear the cape, then
    # turns her wrist sharply on the fourth beat. The bells follow.
    listen = beat("Attack", 0.014, 0.132, 0.166, 0.311)
    spread = beat("Attack", 0.117, 0.311, 0.353, 0.487)
    plant = beat("Attack", 0.232, 0.474, 0.704, 0.953)
    step = beat("Attack", 0.232, 0.351, 0.38, 0.474) + beat(
        "Attack", 0.704, 0.801, 0.82, 0.953
    )
    cast = beat("Attack", 0.327, 0.494, 0.52, 0.749)
    impact = beat("Attack", 0.392, 32 / 62, 32 / 62, 0.693)
    sweep = beat("Attack", 0.524, 0.664, 0.69, 0.849)
    return_arm = beat("Attack", 0.701, 0.836, 0.872, 1)
    shock = beat("Hit", 0, 0.137, 0.187, 0.536)
    tuck = beat("Hit", 0.124, 0.354, 0.47, 0.897)
    recover = beat("Hit", 0.419, 0.646, 0.71, 1)
    # Ring out two notes, followed by a held chord and a raised tablet.
    salute = beat("Victory", 0.054, 0.273, 0.443, 0.689)
    dance = beat("Victory", 0.095, 0.224, 0.604, 0.812) * sin(3 * p)
    raise_slab = beat("Victory", 0.36, 0.731)
    nod = beat("Victory", 0.62, 0.791, 0.844, 0.937)
    quiet = beat("Yield", 0, 0.337)
    drop = beat("Yield", 0.136, 0.488, 0.514, 0.867)
    sink = beat("Yield", 0.19, 0.721)
    bow = beat("Yield", 0.571, 0.934)
    shift = pt(
        0.044 * stride
        + 0.037 * hear
        - 0.026 * answer
        + 0.029 * listen
        - 0.093 * spread
        + 0.048 * cast
        + 0.026 * plant
        + 0.081 * sweep
        - 0.047 * return_arm
        - 0.113 * shock
        + 0.037 * recover
        - 0.072 * salute
        + 0.032 * dance
        + 0.076 * raise_slab
        - 0.067 * drop
        + 0.026 * sink,
        0.021 * stepdown
        - 0.028 * hear
        + 0.036 * listen
        - 0.059 * spread
        + 0.161 * impact
        + 0.097 * plant
        + 0.063 * sweep
        - 0.089 * shock
        + 0.042 * tuck
        - 0.049 * salute
        + 0.029 * nod
        + 0.03 * drop
        - 0.072 * sink,
        0.008 * breath
        - 0.032 * stepdown
        - 0.023 * note
        - 0.029 * hear
        + 0.013 * answer
        - 0.047 * listen
        - 0.096 * spread
        - 0.052 * plant
        - 0.028 * cast
        - 0.081 * sweep
        - 0.046 * return_arm
        - 0.071 * tuck
        - 0.024 * salute
        + 0.017 * raise_slab
        - 0.051 * nod
        - 0.07 * drop
        - 0.178 * sink
        - 0.014 * bow,
    )
    key("Root", Q(), shift)
    yaw = (
        0.16 * stride
        - 0.118 * note
        - 0.183 * hear
        + 0.176 * answer
        - 0.117 * listen
        - 0.429 * spread
        + 0.327 * cast
        + 0.513 * sweep
        - 0.198 * return_arm
        + 0.301 * shock
        - 0.196 * recover
        + 0.297 * salute
        + 0.107 * dance
        - 0.321 * raise_slab
        - 0.117 * drop
        + 0.146 * sink
    )
    pitch = (
        0.031 * breath
        + 0.062 * stepdown
        - 0.067 * hear
        + 0.094 * answer
        + 0.11 * listen
        + 0.162 * spread
        + 0.222 * cast
        + 0.278 * sweep
        + 0.093 * return_arm
        - 0.259 * shock
        + 0.33 * tuck
        - 0.169 * salute
        - 0.097 * raise_slab
        + 0.192 * nod
        + 0.14 * quiet
        + 0.157 * drop
        + 0.116 * sink
        + 0.237 * bow
    )
    lean = (
        0.078 * stride
        - 0.071 * note
        + 0.141 * hear
        - 0.078 * answer
        + 0.138 * listen
        - 0.186 * spread
        - 0.078 * cast
        + 0.212 * sweep
        - 0.247 * shock
        + 0.146 * recover
        - 0.191 * salute
        + 0.048 * dance
        + 0.174 * raise_slab
        - 0.113 * nod
        - 0.143 * drop
        + 0.115 * bow
    )
    key("Spine", Q(Z, yaw) @ Q(X, pitch) @ Q(Y, lean))
    key(
        "Head",
        Q(
            Z,
            -0.814 * yaw
            - 0.54 * note
            + 0.123 * hear
            - 0.71 * answer
            + 0.12 * listen
            - 0.533 * spread
            - 0.355 * cast
            - 0.116 * sweep
            + 0.134 * shock
            - 0.216 * recover
            - 0.735 * salute
            + 0.193 * raise_slab
            - 0.329 * quiet
            - 0.117 * bow,
        )
        @ Q(
            X,
            -0.717 * pitch
            + 0.018 * breath
            + 0.176 * note
            - 0.081 * hear
            + 0.281 * answer
            + 0.13 * listen
            + 0.076 * spread
            + 0.186 * sweep
            + 0.244 * tuck
            - 0.091 * salute
            - 0.198 * raise_slab
            + 0.231 * nod
            + 0.264 * quiet
            + 0.213 * bow,
        )
        @ Q(
            Y,
            -0.624 * lean
            + 0.171 * hear
            - 0.119 * answer
            + 0.114 * listen
            - 0.173 * shock
            - 0.117 * salute
            + 0.179 * bow,
        ),
    )
    drift = (
        0.033 * breath
        + 0.174 * stride
        - 0.09 * note
        + 0.122 * hear
        - 0.117 * answer
        - 0.231 * spread
        + 0.274 * impact
        - 0.291 * sweep
        + 0.177 * return_arm
        + 0.273 * shock
        - 0.24 * recover
        + 0.183 * salute
        + 0.084 * dance
        - 0.148 * raise_slab
        + 0.099 * nod
        + 0.143 * drop
        - 0.107 * bow
    )
    # Gather the skirt above both knees as weight moves forward.
    gather = (
        0.328 * spread
        + 0.127 * cast
        + 0.102 * plant
        + 0.09 * sweep
        + 0.108 * stepdown
        + 0.111 * tuck
        + 0.091 * drop
        + 0.071 * sink
    )
    for j in range(8):
        a = tau * j / 8
        key(
            f"Rear drape.{j}",
            Q(
                X,
                0.139 * stride * sin(a)
                + 0.341 * drift
                - 0.118 * plant
                - 0.146 * impact
                - 0.113 * sweep
                - 0.113 * recover
                - 0.21 * sink
                + 0.202 * cos(a) * sink
                - gather * (0.281 - 0.749 * cos(a)),
            )
            @ Q(
                Y,
                -0.049 * stride
                - sin(a)
                * (
                    0.078 * stepdown
                    + 0.157 * spread
                    + 0.16 * plant
                    + 0.119 * tuck
                    + 0.119 * salute
                    + 0.214 * sink
                ),
            ),
        )
    key(
        "Tabard",
        Q(
            X,
            0.37 * drift
            - gather
            - 0.152 * stepdown
            - 0.19 * plant
            - 0.186 * impact
            - 0.123 * sweep
            - 0.139 * recover
            - 0.32 * sink,
        )
        @ Q(
            Y,
            0.11 * stride
            + 0.103 * spread
            + 0.114 * impact
            - 0.161 * sweep
            + 0.064 * salute
            - 0.116 * drop,
        ),
    )
    key(
        "Scrip",
        Q(
            X,
            0.713 * drift
            - 0.141 * stepdown
            - 0.146 * plant
            - 0.104 * impact
            - 0.158 * recover
            - 0.396 * sink,
        )
        @ Q(
            Y,
            -0.067 * stride
            + 0.132 * impact
            - 0.09 * sweep
            - 0.116 * shock
            - 0.142 * drop,
        ),
    )
    key(
        "Pennant",
        Q(
            X,
            -pitch
            + 0.269 * drift
            + 0.113 * stepdown
            + 0.157 * cast
            + 0.141 * recover
            + 0.078 * sink,
        )
        @ Q(Z, -0.57 * yaw - 0.08 * stride + 0.061 * bow),
    )
    key(
        "Streamer",
        Q(
            X,
            0.137 * walk * cos(p)
            - 0.13 * breath
            + 0.147 * spread
            - 0.224 * impact
            + 0.316 * sweep
            - 0.084 * return_arm
            - 0.079 * tuck
            + 0.167 * recover
            + 0.146 * dance
            + 0.177 * nod
            + 0.113 * drop
            - 0.029 * sink,
        )
        @ Q(Y, 0.217 * drift - 0.086 * drop - 0.107 * sink),
    )
    for s, (a, k, h) in legs.items():
        phase = stride * int(s)
        dest = (
            h
            + pt(0, -int(s) * 0.131 * cos(p) * walk, 0.093 * max(0, phase) ** 2)
            + (pt(0.022 * plant, 0.344 * plant, 0.069 * step) if s == "-1" else V())
            - shift
        )
        # Keep both links at their cut length as she bends to listen.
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
        if s == "1":
            target = w + pt(
                0.023 * stride
                - 0.337 * hear
                - 0.144 * answer
                - 0.251 * listen
                - 0.254 * spread
                + 0.022 * cast
                - 0.119 * sweep
                - 0.192 * return_arm
                - 0.138 * shock
                - 0.263 * tuck
                - 0.168 * recover
                - 0.177 * salute
                - 0.256 * raise_slab
                - 0.044 * nod
                - 0.123 * quiet
                + 0.131 * drop
                - 0.023 * sink,
                -0.121 * stride
                + 0.016 * breath
                - 0.079 * hear
                + 0.095 * answer
                - 0.037 * listen
                + 0.203 * spread
                - 0.161 * cast
                + 0.042 * sweep
                + 0.158 * return_arm
                + 0.143 * shock
                + 0.206 * tuck
                + 0.067 * recover
                + 0.172 * salute
                + 0.091 * raise_slab
                - 0.091 * quiet
                + 0.154 * drop
                + 0.121 * sink,
                0.041 * stride
                + 0.021 * breath
                + 0.353 * hear
                + 0.101 * answer
                + 0.307 * listen
                + 0.101 * spread
                - 0.044 * cast
                + 0.033 * sweep
                + 0.081 * return_arm
                + 0.16 * shock
                + 0.078 * tuck
                - 0.107 * recover
                - 0.118 * salute
                + 0.398 * raise_slab
                - 0.022 * nod
                - 0.194 * quiet
                + 0.108 * drop
                - 0.057 * sink,
            )
            wrist = (
                Q(
                    Z,
                    -0.179 * stride
                    - 0.799 * hear
                    - 0.291 * answer
                    - 0.578 * listen
                    - 0.116 * spread
                    + 0.221 * cast
                    - 0.133 * sweep
                    - 0.114 * tuck
                    - 0.104 * salute
                    - 0.314 * raise_slab
                    - 0.117 * quiet,
                )
                @ Q(
                    X,
                    0.148 * stride
                    - 0.168 * hear
                    + 0.159 * answer
                    - 0.117 * listen
                    + 0.197 * spread
                    - 0.157 * shock
                    + 0.149 * tuck
                    - 0.147 * salute
                    - 0.131 * raise_slab
                    + 0.241 * quiet,
                )
                @ Q(
                    Y,
                    0.113 * stride
                    - 0.143 * hear
                    - 0.124 * listen
                    + 0.194 * spread
                    + 0.147 * cast
                    + 0.161 * recover
                    - 0.239 * raise_slab
                    + 0.417 * quiet,
                )
            )
            guide = pt(0.703, -0.171, -0.692)
        else:
            target = w + pt(
                -0.079 * stride
                - 0.107 * note
                - 0.121 * hear
                + 0.131 * answer
                - 0.133 * listen
                - 0.224 * spread
                + 0.272 * cast
                + 0.291 * sweep
                - 0.164 * return_arm
                - 0.181 * shock
                + 0.077 * tuck
                - 0.193 * recover
                + 0.063 * salute
                + 0.076 * dance
                - 0.131 * raise_slab
                - 0.119 * quiet
                + 0.106 * drop
                + 0.089 * sink,
                0.12 * stride
                + 0.092 * note
                - 0.066 * hear
                + 0.173 * answer
                - 0.051 * listen
                - 0.132 * spread
                + 0.391 * cast
                + 0.323 * sweep
                + 0.129 * return_arm
                + 0.057 * shock
                + 0.198 * tuck
                + 0.104 * recover
                + 0.093 * salute
                + 0.069 * dance
                + 0.044 * raise_slab
                - 0.017 * quiet
                + 0.109 * drop
                + 0.078 * sink,
                -0.048 * stride
                + 0.028 * breath
                + 0.158 * note
                - 0.193 * hear
                + 0.107 * answer
                - 0.171 * listen
                + 0.084 * spread
                - 0.173 * cast
                - 0.279 * sweep
                - 0.139 * return_arm
                + 0.122 * shock
                - 0.254 * tuck
                - 0.157 * recover
                + 0.297 * salute
                + 0.085 * dance
                - 0.188 * raise_slab
                - 0.43 * quiet
                + 0.156 * drop
                - 0.097 * sink,
            )
            wrist = (
                Q(
                    Z,
                    -0.171 * stride
                    + 0.264 * note
                    + 0.099 * hear
                    + 0.39 * answer
                    + 0.098 * listen
                    - 0.449 * spread
                    + 0.813 * cast
                    + 1.02 * sweep
                    + 0.227 * return_arm
                    - 0.307 * shock
                    + 0.536 * tuck
                    - 0.128 * recover
                    + 0.091 * salute
                    + 0.431 * dance
                    + 0.222 * raise_slab
                    + 0.179 * quiet,
                )
                @ Q(
                    X,
                    -pitch
                    + 0.156 * stride
                    - 0.174 * note
                    + 0.163 * hear
                    - 0.123 * answer
                    + 0.157 * spread
                    - 0.391 * impact
                    - 0.341 * sweep
                    + 0.204 * return_arm
                    + 0.21 * shock
                    - 0.129 * tuck
                    - 0.136 * salute
                    - 0.133 * raise_slab
                    + 0.194 * quiet,
                )
                @ Q(
                    Y,
                    -lean
                    + 0.329 * note
                    - 0.197 * hear
                    + 0.179 * answer
                    - 0.147 * listen
                    + 0.343 * spread
                    - 0.172 * cast
                    - 0.313 * sweep
                    + 0.117 * shock
                    + 0.178 * salute
                    + 0.41 * dance
                    - 0.238 * raise_slab
                    - 0.47 * quiet,
                )
            )
            guide = pt(-0.659, -0.191, -0.541 - 0.213 * salute)
        axis = (target - a).normalized()
        distance = min((target - a).length, (e - a).length + (w - e).length - 0.0005)
        target = a + distance * axis
        length = (
            (e - a).length_squared - (w - e).length_squared + distance * distance
        ) / (2 * distance)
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
            lower.inverted() @ wrist,
            lower.inverted() @ (target - joint) - (w - e),
        )
        curl = (
            0.027 * breath
            + 0.043 * stride
            + 0.148 * note
            - 0.077 * hear
            + 0.084 * spread
            + 0.091 * impact
            + 0.132 * shock
            + 0.114 * recover
            - 0.11 * salute
            + 0.093 * nod
            - 0.098 * bow
        )
        for j, d in enumerate(digits):
            key(d + "." + s, Q(handles[s], curl * (0.392 + 0.061 * j)))
        key("Thumb." + s, Q(X, -0.53 * curl))
    key("Fragment")
    key("Implement")
    for j, L in enumerate(lengths):
        lag = 0.016 * j
        swing = beat("Attack", 0.426 + lag, 0.546 + lag, 0.562 + lag, 0.734 + lag)
        ringout = beat("Attack", 0.618 + lag, 0.756 + lag, 0.776 + lag, 0.948 + lag)
        r = (
            0.077 * breath
            + 0.24 * stride
            - 0.162 * walk * cos(p)
            + 0.344 * note
            - 0.193 * hear
            + 0.223 * answer
            - 0.178 * spread
            + 0.129 * cast
            - 0.416 * swing
            + 0.292 * ringout
            - 0.294 * shock
            + 0.223 * tuck
            - 0.237 * recover
            + 0.238 * salute
            - 0.211 * dance
            + 0.194 * nod
            - 0.253 * drop
            + 0.116 * bow
        )
        key(
            f"Chime.{j}",
            Q(X, r * (1.03 - 0.084 * j))
            @ Q(Y, 0.419 * drift + 0.116 * hear + 0.074 * dance - 0.089 * quiet),
        )
        key(
            f"Clapper.{j}",
            Q(X, -0.381 * r + 0.04 * stride)
            @ Q(Y, -0.223 * drift + 0.138 * note + 0.112 * dance - 0.104 * swing),
        )


bake(rig, (104, 36, 62, 19, 78, 56), pose)
