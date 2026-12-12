"""Ebin Yoke. Rebuild the litter bearer on the restored studio rig in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 56935
rig = body.find_armature()
# The study merges both hands into the pole and has no separate head
# behind the printed profile. Reuse its hierarchy and bind new surfaces.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Litter bearer")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(7584)
front = paint("Ebin portrait", folder / "march-concepts/ebin_yoke.webp")
rear = paint("Torn layers", folder / "march-back-paintings/ebin_yoke-rear.webp")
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
toward = V((0.70710678, -0.70710678, 0))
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


hip = pt(0, 0, 0.856)
pivot = pt(0.012, 0.442, 1.37)
saddle = pt(0, 0.058, 1.293)
staff = pt(0, 0.357, 0.671)
arms = []
for s in (-1, 1):
    h = staff + right * (s * 0.379)
    arms.append(
        (
            pt(0.214 * s, 0.192, 1.247),
            pt(0.329 * s, 0.108, 0.977),
            h + pt(-s * 0.009, -0.042, 0.087),
            h,
        )
    )
legs = {}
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
place("Spine", hip, pt(0, 0.184, 1.31), "Root")
place("Head", pivot - pt(0, 0.107, 0.026), pivot + Z * 0.1, "Spine")
place("Scapular cradle", saddle, saddle + Z * 0.24, "Spine")
place("Porter staff", staff, staff + right * 0.31, "Spine")
for i, (a, e, w, h) in enumerate(arms):
    side = i * 2 - 1
    s = str(side)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    top = pt(side * 0.111, 0, 0.856)
    foot = pt(side * 0.215, 0.077 if not i else -0.095, 0.119)
    knee = top.lerp(foot, 0.5) + pt(0, 0.159, 0)
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.128, -0.076), "Shin." + s)
    legs[s] = top, knee, foot
    ring_centre = staff + right * (side * 0.524)
    place("Loop." + s, ring_centre, ring_centre - Z * 0.277, "Porter staff")
    pivot_loop = staff + right * (side * 0.292)
    place("Rein." + s, pivot_loop, pivot_loop - Z * 0.173, "Porter staff")
    for j, digit in enumerate(("Thumb", "Index", "Middle", "Ring", "Little")):
        base = h + pt(side * (j - 2.5) * 0.025, 0.029, 0.03)
        place(digit + "." + s, base, base - Z * 0.062, "Hand." + s)
for i in range(7):
    p = pt((i - 3) * 0.058, -0.091, 0.878)
    place("Rear drape." + str(i), p, p - Z * 0.482, "Root")
lantern = pt(-0.246, -0.116, 1.027)
place("Lantern", lantern, lantern - Z * 0.238, "Spine")
bpy.ops.object.mode_set(mode="OBJECT")

# 660 px painted profile. The mesh had no usable eye landmarks,
# so loft temple-to-nose sections through the sitter's own landmarks.
rows = [
    (0.139, 0.018, 0.017, 0, 495, 85, 501, 86),
    (0.124, 0.06, 0.066, 0, 480, 91, 516, 97),
    (0.087, 0.093, 0.104, 0.001, 475, 101, 523, 116),
    (0.046, 0.102, 0.119, 0.008, 470, 107, 520, 139),
    (0.028, 0.103, 0.111, 0.012, 469, 110, 517, 144),
    (0.017, 0.104, 0.104, 0.023, 469, 114, 515, 149),
    (0.005, 0.103, 0.106, 0.032, 469, 119, 513, 152),
    (-0.008, 0.102, 0.109, 0.041, 469, 122, 510, 156),
    (-0.023, 0.099, 0.11, 0.054, 469, 126, 506, 162),
    (-0.032, 0.097, 0.105, 0.056, 469, 129, 503, 165),
    (-0.041, 0.094, 0.102, 0.022, 469, 131, 498, 163),
    (-0.053, 0.093, 0.109, 0.005, 470, 134, 495, 165),
    (-0.061, 0.089, 0.117, 0, 470, 136, 493, 166),
    (-0.068, 0.087, 0.112, 0, 471, 138, 491, 167),
    (-0.078, 0.083, 0.113, 0, 471, 141, 490, 168),
    (-0.089, 0.073, 0.106, 0, 472, 145, 488, 169),
    (-0.106, 0.058, 0.111, 0, 473, 150, 486, 172),
    (-0.119, 0.036, 0.094, 0, 475, 156, 483, 172),
    (-0.126, 0.012, 0.063, 0, 477, 164, 481, 172),
]
brush.bone = "Head"
R = Q(Z, 0.097) @ right
F = Q(Z, 0.097) @ toward
turn = Q(R, 0.457)


def head(x, y, z):
    return pivot + turn @ (x * R + y * F + Z * z)


def face(u, v):
    z, w, d, n, *_ = at(v, rows)
    a = (u - 0.5) * pi
    x = w * sin(a)
    y = d * cos(a) + n * exp(-((x / 0.019) ** 2))
    y += 0.014 * exp(-((abs(x) - 0.058) ** 2 / 0.00067 + (z + 0.012) ** 2 / 0.0004))
    y -= 0.01 * exp(-((abs(x) - 0.042) ** 2 / 0.00055 + (z - 0.017) ** 2 / 0.000119))
    y += 0.004 * exp(-((x / 0.021) ** 2 + (z + 0.103) ** 2 / 0.000235))
    return head(x, y, z)


def faceUV(u, v):
    z, w, d, n, x1, y1, x2, y2 = at(v, rows)
    a = abs((u - 0.5) * pi)
    f = min(1, 0.69 * sin(a) + 0.31 * (1 - cos(a)))
    return x2 + (x1 - x2) * f, y2 + (y1 - y2) * f


patch("Furrowed cheeks and hooked nose", face, 104, 72, front, faceUV)
oval(head(0, -0.021, 0.012), 0.099 * R, 0.103 * F, 0.117 * Z, shadow, 32)
# Blend the lower jaw back into the nape.
patch(
    "Jaw return",
    lambda u, v: face(u, 0.72 + 0.26 * (1 - abs(2 * u - 1))).lerp(
        head(0.083 * sin((u - 0.5) * pi), -0.016, -0.084), v
    )
    - Z * 0.014 * sin(v * pi),
    40,
    10,
    front,
    lambda u, v: (471 + 9 * u, 136 + 17 * v),
)
ink = material("Smoky lash", (0.018, 0.008, 0.004))
ivory = material("Amber sclera", (0.392, 0.314, 0.224))
for s in (-1, 1):
    ear = head(0.1 * s, 0.006, 0.002)
    oval(ear, 0.019 * R, 0.019 * F, 0.036 * Z, skin)
    ring(ear + 0.012 * F, 0.015 * R, 0.029 * Z, 0.0039, skin, 18)
    oval(ear + 0.016 * F, 0.009 * R, 0.005 * F, 0.015 * Z, shadow)

    def eye(t, h=0):
        return (
            face(0.5 + s * (0.069 + 0.105 * t), 5 / 18)
            + F * (0.001 + 0.004 * sin(pi * t))
            + Z * (0.003 * (t - 0.5) + h * 0.0053 * sin(t * pi))
        )

    brush.grid("Sunken eye", lambda u, v: eye(u, 2 * v - 1), 22, 6, ivory)
    pupil = eye(0.47) + F * 0.002
    oval(pupil, R * 0.0057, F * 0.002, Z * 0.005, ink)
    bead(
        pupil + F * 0.002 + Z * 0.002, 0.00145, material("Glimmer", (0.88, 0.78, 0.69))
    )
    for side in (-1, 1):
        tube(
            lambda t: eye(t, side) + Z * side * 0.0013,
            lambda t: 0.0006 + 0.002 * sin(pi * t),
            shadow,
            18,
        )
    for j in range(22):
        spread = rng.uniform(-0.009, 0.009)

        def eyebrow(t):
            return (
                face(0.5 + s * (0.041 + 0.203 * t), 3.0 / 18)
                + F * (0.002 + 0.003 * t)
                + R * s * 0.012 * t * t
                + Z * (0.008 * sin(pi * t) - 0.017 * t * t + spread * (0.5 + t))
            )

        tube(eyebrow, lambda t: 0.0022 * (1 - t**1.8) + 0.0001, rng.choice(wisps), 10)
    p = face(0.5 + s * 0.053, 9 / 18)
    oval(p, R * 0.009, F * 0.003, Z * 0.003, shadow)
tube(
    lambda u: face(0.366 + 0.268 * u, 13 / 18) + F * 0.002,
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


# A receding crown. The last fine locks follow gravity after clearing
# the skull, with the ears left visible between them.
def scalp(u, v):
    a = tau * u
    b = v * (1.57 - 0.68 * cos(a))
    return head(
        0.108 * sin(b) * sin(a), 0.127 * sin(b) * cos(a) - 0.017, 0.137 * cos(b) + 0.007
    )


patch(
    "Scalp",
    scalp,
    56,
    23,
    front,
    lambda u, v: (496 + 15 * sin(u * tau) * v, 96 + 9 * cos(u * tau) + 10 * v),
)
for s in (-1, 1):
    for j in range(59):
        start = rng.uniform(0.13, 0.46)
        length = rng.uniform(0.072, 0.182)
        offset = rng.random() * tau

        def lock(t):
            curl = sin(offset + t * 10)
            m = min(1, t * 1.7)
            return (
                scalp(
                    s * (start + 0.034 * sin(5 * t) + 0.012 * curl), 0.143 + 0.783 * m
                )
                + R * s * (0.02 * sin(t * pi) + 0.009 * curl)
                + Z * (0.009 * sin(5 * t) - length * max(0, t - 0.47) * 1.81)
                + F * (0.007 * sin(t * 13) - 0.013 * t)
            )

        tube(lock, lambda t: 0.0003 + 0.0036 * (1 - t), rng.choice(wisps), 17)
    for j in range(6):
        start = rng.uniform(0.098, 0.154)
        length = rng.uniform(0.123, 0.219)

        def wisp(t):
            return (
                scalp(s * (start + 0.013 * sin(6 * t + j)), 0.198 + min(0.764, 1.9 * t))
                + F * (0.042 * sin(pi * t) + 0.011 * sin(16 * t + j) + 0.031 * t)
                + R * (0.005 * sin(21 * t + j))
                - Z * length * max(0, t - 0.35)
            )

        tube(wisp, lambda t: 0.002 * (1 - t) + 0.0001, rng.choice(wisps), 19)
for i in range(3):
    tube(
        lambda t: face(0.309 + 0.382 * t, 0.12 + 0.014 * i + 0.016 * sin(pi * t))
        + 0.0004 * F,
        0.00078,
        shadow,
        24,
    )

brush.bone = "Spine"
patch(
    "Nape",
    arc(pt(0, 0.173, 1.227), pivot, lambda t, v: 0.091 - 0.009 * t),
    20,
    34,
    front,
    lambda t, v: (442 + 14 * t + 6 * sin(tau * v), 119 + 17 * t),
)


def smock(u, v):
    a = u * tau
    z, y, x, d = at(
        v,
        [
            (0.828, 0, 0.223, 0.15),
            (0.94, 0.002, 0.232, 0.184),
            (1.024, 0.036, 0.213, 0.174),
            (1.109, 0.068, 0.214, 0.178),
            (1.205, 0.132, 0.256, 0.193),
            (1.267, 0.156, 0.232, 0.142),
            (1.295, 0.149, 0.142, 0.101),
        ],
    )
    fold = 0.011 * cos(16 * a + 4 * v) + 0.008 * cos(9 * a - 11 * v)
    return pt((x + fold) * cos(a), y + (d + fold) * sin(a), z + 0.006 * sin(a * 7))


patch(
    "Cowl", smock, 88, 38, rear, lambda u, v: (286 + 45 * sin(u * tau), 284 - 111 * v)
)
for s in (-1, 1):
    # Double harness crossings on the chest and back. Rivets at joins.
    for f in (-1, 1):

        def strap(t, v=0.5):
            angle = f * 0.25 + s * (0.149 * (2 * t - 1) + 0.046 * (v - 0.5))
            return smock(angle, 0.214 + 0.686 * t) + pt(
                0, f * (0.011 + 0.008 * sin(pi * v) + 0.008 * (s == 1)), 0
            )

        patch("Sling", strap, 43, 9, front, lambda t, v: (268 + 10 * v, 229 + 76 * t))
        for v in (0, 1):
            tube(lambda t: strap(t, v), 0.003, reed[4], 42)
        for t in (0.09, 0.81):
            bead(strap(t) + toward * f * 0.002, 0.009, iron)
        if s == 1:
            ring(strap(0.5) + toward * f * 0.013, 0.031 * right, 0.031 * Z, 0.005, iron)
    # Blood-red tatters at the shoulder, behind the upper arm
    for j in range(3):
        p = pt(s * (0.17 + 0.012 * j), 0.249, 1.219)
        patch(
            "Sash",
            lambda u, v: p
            + pt(
                0.027 * (2 * v - 1) + 0.011 * sin(u * 8 + j),
                0.032 * cos(9 * u + j),
                -u * (0.231 + 0.047 * j) + 0.018 * sin(25 * v) * u**5,
            ),
            24,
            12,
            front,
            lambda u, v: (270 + 10 * v, 260 + 60 * u),
        )

# The empty cradle is one continuous concave skin. The rim is taller
# fore and aft, forming fused scalloped shoulder blades in profile.
brush.bone = "Scapular cradle"


def shell(u, v):
    a = tau * u
    l = sin(a)
    cusp = abs(l) ** 6
    w, z, k = at(
        v,
        [
            (0, 1.364, 0),
            (0.29, 1.369, 0.04),
            (0.58, 1.389, 0.16),
            (0.76, 1.423, 0.56),
            (0.843, 1.441, 0.91),
            (0.936, 1.445, 1),
            (1, 1.417, 0.93),
            (1.023, 1.36, 0.71),
            (0.978, 1.305, 0.42),
            (0.887, 1.265, 0.24),
            (0.643, 1.201, 0.09),
            (0.11, 1.195, 0),
        ],
    )
    ripple = (
        0.015 * sin(13 * a + v * 13)
        + 0.019 * cos(19 * a - 11 * v)
        + 0.011 * sin(32 * a + 24 * v)
    )
    r = w * (1 + ripple)
    return pt(
        0.307 * r * cos(a),
        0.049 + 0.301 * r * l,
        z
        + k * (0.158 * cusp + 0.007 * cos(a * 7) + 0.007 * sin(a * 16))
        + 0.003 * w * sin(22 * a + 9 * v)
        - 0.111 * max(0, -l) ** 5 * smooth(4 * v - 2.7),
    )


def edge(u, v):
    return shell(u, (v + 5) / 11)


patch(
    "Unoccupied hollow",
    lambda u, v: shell(u, v * 5 / 11),
    128,
    28,
    front,
    lambda u, v: (
        355 + 65 * sin(tau * u) * v,
        100 + 9 * v * cos(u * tau) - 18 * v**4 * sin(u * tau) ** 6,
    ),
)
patch(
    "Scapulae",
    lambda u, v: edge(u, 6 * v),
    128,
    36,
    rear,
    lambda u, v: (
        333 + 76 * cos(u * tau) * (1 - 0.86 * v**4),
        80 + 74 * v - 49 * (sin(tau * u) ** 6) * (1 - v),
    ),
)
tendon = material("Tendon", (0.252, 0.146, 0.108))
vein = material("Old bruise", (0.088, 0.033, 0.032))
for s in (-1, 1):
    for f in (-1, 1):
        for j in range(5):

            def cord(t):
                a = (
                    (0.205 - 0.011 * j) * (1 - t)
                    + 0.021 * j * t
                    + 0.006 * sin(t * 13 + j)
                )
                u = (0.5 if s < 0 else 0) + s * f * a
                return edge(u, t * (3.76 - 0.17 * j) + 0.13 * j)

            tube(
                cord,
                lambda t: 0.001 + 0.005 * sin(pi * t),
                tendon if j % 3 == 0 else vein,
                27,
            )
        for j in range(3):
            a = edge((0.5 if s < 0 else 0) + s * f * (0.08 + 0.017 * j), 2)
            b = pt(s * (0.171 + 0.012 * j), 0.058 + f * 0.104, 1.074)
            tube(
                lambda t: a.lerp(b, t)
                + pt(0.021 * s * sin(pi * t), 0.019 * f * sin(pi * t), 0),
                lambda t: 0.008 + 0.015 * (1 - t),
                shadow if j == 1 else skin,
                17,
            )
for j in (0, 0.44):
    tube(lambda t: edge(t, j), 0.006, tendon if not j else skin, 105)

# Layer the split skirts in separate lengths and stagger their motion.
brush.bone = "Root"


def skirt(a, t, offset=0):
    r = (
        0.207
        + 0.083 * t
        + offset
        + 0.016 * cos(a * 16 + 3 * t)
        + 0.008 * cos(a * 9 - 6 * t)
    )
    return pt(
        r * cos(a), 0.061 * t + (0.85 * r + 0.025 * t) * sin(a), 0.958 - 0.611 * t
    )


patch(
    "Undercoat",
    lambda u, v: skirt(tau * u, v * 0.85),
    96,
    27,
    rear,
    lambda u, v: (327 + 24 * sin(u * tau), 277 + 148 * v),
)
for i in range(14):
    a = (i - 3) * pi / 7
    brush.bone = "Rear drape." + str(6 - i) if i < 7 else "Root"
    for j in range(2):
        length = rng.uniform(0.84, 1) if j == 0 else rng.uniform(0.49, 0.849)

        def flap(u, v):
            t = v * (
                length
                + 0.016 * sin(13 * u)
                + 0.031 * cos(7 * u + i)
                + 0.015 * cos(27 * u)
            )
            return skirt(
                a + 0.534 * (u - 0.5) + 0.037 * sin(5 * t + j),
                t,
                0.016 + 0.019 * j + 0.006 * sin(22 * u + 9 * t) + 0.004 * cos(13 * u),
            )

        tex = (
            [(246, 406), (286, 360), (343, 361)]
            if not j
            else [(237, 312), (256, 254), (326, 324)]
        )
        x, y = tex[i % 3]
        patch("Torn linen", flap, 24, 20, rear, lambda u, v: (x + 29 * u, y + 55 * v))
        for k in range(5):
            p = flap(rng.random(), 1)
            drop = rng.uniform(0.011, 0.046)
            tube(
                lambda t: p + pt(0.006 * sin(t * 6), 0.004 * sin(t * 8), -drop * t),
                lambda t: 0.0032 * (1 - t) + 0.0003,
                rng.choice(reed),
                6,
            )
brush.bone = "Root"
patch(
    "Sash lining",
    lambda u, v: pt(
        (0.247 - 0.022 * v) * cos(tau * u),
        (0.201 - 0.021 * v) * sin(tau * u),
        0.891 + 0.091 * v,
    ),
    61,
    8,
    rear,
    lambda u, v: (259 + 21 * sin(u * tau), 239 + 25 * v),
)


def belt(u, v):
    a = u * tau
    return pt(0.256 * cos(a), 0.207 * sin(a), 0.926 + 0.06 * v + 0.018 * cos(a + 1))


patch("Hide belt", belt, 63, 8, rear, lambda u, v: (243 + 39 * u, 219 + 9 * v))
for v in (0, 1):
    tube(lambda t: belt(t, v), 0.0045, reed[4], 55)
for u in (0.25, 0.75):
    p = belt(u, 0.5)
    ring(p, right * 0.047, Z * 0.034, 0.007, iron)
    tube(lambda t: p + right * (t - 0.5) * 0.101, 0.005, iron)
# Little unlit lamp clipped to one side of the yoke
brush.bone = "Spine"
tube(lambda t: lantern.lerp(pt(-0.171, -0.032, 0.935), t), 0.023, reed[2])
brush.bone = "Lantern"
ring(lantern - Z * 0.025, right * 0.023, Z * 0.032, 0.005, iron)


def cage(u, v):
    r, z = at(
        v,
        [
            (0, 0.045),
            (0.013, 0.058),
            (0.05, 0.086),
            (0.038, 0.097),
            (0.038, 0.183),
            (0.052, 0.205),
            (0.047, 0.216),
            (0, 0.219),
        ],
    )
    return lantern + pt(r * cos(tau * u), r * sin(tau * u), -z)


patch(
    "Lantern", cage, 27, 21, rear, lambda u, v: (365 + 11 * sin(u * tau), 255 + 73 * v)
)
for v in (2 / 7, 0.51, 5 / 7):
    tube(lambda t: cage(t, v), 0.004, iron, 22)
for j in range(5):
    tube(lambda t: cage(j / 5, t * 0.428 + 0.286), 0.003, iron)

for i, (a, e, w, h) in enumerate(arms):
    side = 2 * i - 1
    s = str(side)
    brush.bone = "Arm." + s

    def sleeve(t, v):
        return (
            0.09
            + 0.016 * sin(pi * t)
            + 0.011 * sin(t * 8 + v * tau * 8)
            + 0.007 * sin(t * 19 + v * tau * 2)
        )

    shape = arc(a + Z * 0.039, e - Z * 0.042, sleeve)
    patch(
        "Sacking",
        shape,
        28,
        51,
        front,
        lambda u, v: (
            368 - 43 * u + 22 * sin(tau * v) + 2 * sin(21 * u),
            159 + 93 * u + 6 * sin(tau * v),
        ),
    )
    for j in (0, 1):

        def seam(t):
            return shape(0.816 + 0.12 * j + 0.035 * cos(5 * tau * t), t)

        tube(seam, 0.0035, reed[3], 48)
    oval(a, right * 0.098, toward * 0.09, Z * 0.079, reed[2])
    oval(e, right * 0.079, toward * 0.072, Z * 0.07, reed[2])
    for j in range(17):
        p = shape(0.996, rng.random())
        tube(
            lambda t: p + pt(0.004 * cos(8 * t), 0, -0.024 * t),
            0.002,
            rng.choice(reed),
            5,
        )
    brush.bone = "Forearm." + s
    shape = arc(
        e,
        w - Z * 0.01,
        lambda t, v: 0.046
        - 0.018 * t
        + 0.007 * sin(t * 6)
        + 0.003 * cos(v * tau * 4 + t * 3),
    )
    patch(
        "Forearm",
        shape,
        27,
        32,
        front,
        lambda t, v: (319 - 3 * t + 8 * sin(tau * v), 266 + 76 * t),
    )
    for j in range(4):
        tube(
            lambda t: shape(t, 0.19 * j + 0.012 * sin(11 * t)),
            lambda t: 0.002 * sin(pi * t),
            shadow,
            22,
        )
    brush.bone = "Hand." + s
    oval(w, 0.03 * right, 0.035 * toward, 0.043 * Z, skin)
    oval(h + pt(0, -0.017, 0.043), 0.056 * right, 0.042 * toward, 0.039 * Z, skin, 18)
    for j, digit in enumerate(("Index", "Middle", "Ring", "Little")):
        brush.bone = digit + "." + s
        x = (j - 1.5) * 0.026 * side

        def finger(t):
            y, z = at(
                t,
                [
                    (-0.023, 0.062),
                    (0.017, 0.055),
                    (0.039, 0.029),
                    (0.04, -0.016),
                    (0.021, -0.038),
                    (-0.012, -0.036),
                ],
            )
            return h + pt(x, y, z - 0.006 * (j == 3))

        tube(finger, lambda t: 0.014 - 0.003 * t, skin, 16)
        for t in (0.232, 0.576, 0.924):
            bead(finger(t), 0.013, skin)
        oval(
            finger(0.76) + pt(0, 0.006, -0.009),
            0.008 * right,
            0.01 * toward,
            0.004 * Z,
            rose,
        )
        tube(
            lambda t: (w + pt(0.47 * x, 0.005, 0.014)).lerp(finger(0.22), t)
            + pt(0, 0.021, 0.009 * sin(pi * t)),
            0.003,
            rose,
            9,
        )
    brush.bone = "Thumb." + s
    tube(
        lambda t: h
        + pt(-side * (0.035 + 0.021 * t), -0.041 + 0.04 * t * t, 0.055 - 0.089 * t),
        0.018,
        skin,
    )
    bead(h + pt(-side * 0.056, -0.001, -0.034), 0.016, skin)
brush.bone = "Porter staff"


def pole(t, v):
    r = 0.029 + 0.001 * cos(8 * v * tau + t * 6) + 0.002 * sin(t * 24)
    return staff + pt(
        (t - 0.5) * 1.215,
        r * cos(tau * v),
        r * sin(tau * v) + 0.005 * sin(5 * pi * t) * cos(pi * t * 1.68),
    )


patch(
    "Carrier pole",
    pole,
    69,
    29,
    front,
    lambda u, v: (187 + 66 * u, 394 - 9 * u + 7 * cos(tau * v)),
)
for s in (-1, 1):
    bead(staff + right * 0.605 * s, 0.028, oak)
    for j in range(7):
        p = staff + right * s * (0.452 + 0.009 * j)
        ring(p, 0.033 * toward, 0.032 * Z, 0.006, reed[4] if j % 3 else straw, 18)
    for x in (0.292, 0.524, 0.557):
        ring(staff + right * x * s, 0.035 * toward, 0.035 * Z, 0.013, reed[1])
    ring(staff + pt(0.524 * s, 0.036, -0.042), 0.023 * right, 0.024 * Z, 0.004, iron)
    for j in range(2):
        brush.bone = ("Loop." if j else "Rein.") + str(s)

        def sling(t, v):
            return staff + pt(
                s
                * ((0.524 if j else 0.292) + 0.013 * (2 * v - 1) + 0.013 * sin(pi * t)),
                0.046 * cos(pi * t) + 0.026 * sin(pi * t * 2),
                -0.015 - (0.235 if j else 0.157) * sin(pi * t),
            )

        patch("Bridle", sling, 32, 6, rear, lambda t, v: (117 + 12 * v, 372 + 58 * t))
        for v in (0, 1):
            tube(lambda t: sling(t, v), 0.0025, reed[3], 29)
    p = sling(0.5, 0.5)
    ring(p, 0.017 * right, 0.025 * Z, 0.004, iron)
    for j in range(6):
        length = rng.uniform(0.079, 0.161)
        tube(
            lambda t: p
            + pt(0.019 * t * sin(6 * t + j), 0.027 * t * cos(5 * t + j), -length * t),
            lambda t: 0.007 * (1 - t) + 0.001,
            rng.choice(reed),
            11,
        )
    brush.bone = "Porter staff"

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
        lambda u, v: (284 + 29 * sin(v * tau), 309 + 140 * u),
    )
    # Threadbare split aprons lift with each knee. Their red undersides
    # appear when Ebin catches the yoke or drops his weight.
    for j in range(2):

        def apron(u, v):
            b = (u - 0.5) * 2.93
            t = (1.186 - 0.217 * j) * v + 0.032 * v**4 * (
                cos(31 * u) + 0.51 * sin(63 * u)
            )
            r = (
                0.121
                + 0.017 * j
                + 0.014 * sin(u * 16 + t * 5)
                + 0.006 * sin(29 * u + 4 * t)
            )
            return a.lerp(k, min(1, t)) + pt(
                r * sin(b) + int(s) * 0.019, 0.026 + r * cos(b), -0.391 * max(0, t - 1)
            )

        patch(
            "Knee flap",
            apron,
            34,
            26,
            front,
            lambda u, v: (
                (312 + 68 * u, 391 + 61 * v) if not j else (342 + 47 * u, 317 + 78 * v)
            ),
        )
        for m in range(10):
            p = apron(rng.random(), 1)
            tube(
                lambda t: p + pt(0.003 * sin(11 * t), 0, -t * 0.023), 0.0017, reed[3], 6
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
        lambda u, v: (226 + 37 * u + 14 * cos(v * tau), 575 - 74 * u),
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
            lambda u, v: (229 + 4 * j + 11 * sin(u * tau), 568 - 7 * j - 9 * v),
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
        lambda u, v: (241 + 23 * sin(tau * u) - 13 * v, 617 - 42 * v),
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


# Bending through the hips raises the empty saddle at the rear.
# During the thrust he twists a shoulder through and catches the
# rebound at the elbows before the webbing swings back under the pole.
def pose(name, t, p, key, beat):
    walking = name == "Move"
    step = sin(p) * walking
    bob = sin(p * 2) * walking
    rock = sin(p) * (name == "Idle")
    breath = sin(p * 2) * (name == "Idle")
    gather = beat("Attack", 0.024, 0.249, 0.293, 0.458)
    push = beat("Attack", 0.296, 0.516, 0.544, 0.808)
    catch = beat("Attack", 0.551, 0.717, 0.748, 0.986)
    shock = beat("Hit", 0, 0.22, 0.27, 0.72)
    stagger = beat("Hit", 0.224, 0.533, 0.594, 1)
    raise_up = beat("Victory", 0.033, 0.429, 0.57, 0.884)
    glance = beat("Victory", 0.266, 0.535, 0.609, 0.847)
    settle = beat("Victory", 0.63, 0.925)
    bow = beat("Yield", 0.121, 0.899)
    falter = beat("Yield", 0, 0.197, 0.239, 0.484)
    shift = pt(
        0.029 * step - 0.023 * gather + 0.022 * push + 0.031 * stagger,
        -0.047 * gather + 0.084 * push - 0.068 * shock + 0.017 * rock,
        -0.016 * bob
        + 0.006 * breath
        - 0.038 * gather
        - 0.042 * push
        - 0.026 * catch
        - 0.054 * stagger
        - 0.122 * bow
        + 0.017 * raise_up,
    )
    key("Root", Q(), shift)
    spine = Q(
        right,
        0.037 * rock
        + 0.041 * bob
        - 0.164 * gather
        + 0.173 * push
        - 0.074 * catch
        - 0.233 * shock
        + 0.179 * stagger
        - 0.324 * raise_up
        + 0.061 * settle
        - 0.103 * falter
        + 0.218 * bow,
    ) @ Q(
        Z,
        0.074 * step
        + 0.314 * gather
        - 0.338 * push
        + 0.123 * shock
        + 0.157 * glance
        - 0.09 * bow,
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            right,
            0.057 * breath
            - 0.214 * gather
            - 0.291 * push
            + 0.117 * catch
            - 0.237 * shock
            + 0.227 * stagger
            - 0.208 * raise_up
            + 0.221 * settle
            + 0.239 * bow,
        )
        @ Q(
            Z,
            -0.135 * rock
            - 0.263 * gather
            + 0.19 * push
            - 0.281 * shock
            + 0.429 * glance
            - 0.31 * bow
            + 0.079 * step,
        ),
    )
    key(
        "Scapular cradle",
        Q(
            right,
            0.152 * rock
            + 0.061 * bob
            + 0.124 * gather
            - 0.166 * push
            + 0.219 * catch
            + 0.174 * shock
            - 0.193 * stagger
            + 0.22 * raise_up
            - 0.133 * settle
            + 0.145 * falter
            - 0.196 * bow,
        )
        @ Q(
            toward,
            0.058 * breath
            + 0.073 * step
            - 0.096 * gather
            + 0.151 * push
            + 0.212 * stagger
            - 0.174 * glance
            + 0.089 * bow,
        ),
    )
    key(
        "Lantern",
        spine.inverted()
        @ Q(
            right,
            0.142 * step
            + 0.043 * breath
            - 0.303 * gather
            + 0.368 * push
            - 0.425 * catch
            + 0.399 * shock
            - 0.328 * stagger
            + 0.236 * raise_up
            - 0.233 * bow,
        ),
    )
    for i in range(7):
        key(
            "Rear drape." + str(i),
            Q(
                right,
                0.036 * rock
                + 0.122 * sin(p + i * 0.36) * walking
                + 0.143 * gather
                - 0.171 * push
                + 0.081 * catch
                + 0.193 * shock
                - 0.135 * stagger
                + 0.193 * bow,
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = step * int(s)
        dest = (
            h
            + pt(0, -0.137 * int(s) * cos(p) * walking, 0.097 * max(0, phase) ** 2)
            - shift
        )
        knee = k.lerp((a + dest) * 0.5, 0.36) + toward * (
            0.057 + 0.066 * max(0, phase) + 0.038 * push + 0.119 * bow + 0.026 * stagger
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

    advance = pt(
        0.016 * step - 0.042 * gather + 0.033 * push,
        0.017 * rock
        + 0.022 * bob
        - 0.082 * gather
        + 0.336 * push
        + 0.083 * catch
        + 0.067 * shock
        - 0.029 * stagger
        + 0.193 * raise_up
        + 0.083 * falter
        + 0.065 * bow,
        0.015 * breath
        + 0.032 * bob
        + 0.236 * gather
        + 0.453 * push
        + 0.139 * catch
        + 0.187 * shock
        + 0.046 * stagger
        + 0.314 * raise_up
        + 0.093 * falter
        + 0.054 * bow,
    )
    swing = (
        Q(Z, 0.092 * gather - 0.078 * push + 0.038 * step)
        @ Q(
            toward,
            0.039 * rock
            + 0.041 * step
            + 0.218 * gather
            - 0.107 * push
            + 0.127 * catch
            + 0.283 * shock
            - 0.087 * stagger
            + 0.119 * raise_up
            - 0.048 * bow,
        )
        @ Q(right, -0.321 * gather - 0.436 * push - 0.178 * shock - 0.392 * raise_up)
    )
    key("Porter staff", swing, advance)
    for i, (a, e, w, h) in enumerate(arms):
        s = str(i * 2 - 1)
        key(
            "Rein." + s,
            (spine @ swing).inverted()
            @ Q(
                right,
                0.124 * step
                + 0.054 * breath
                + 0.217 * gather
                - 0.428 * push
                + 0.349 * catch
                + 0.325 * shock
                - 0.185 * stagger
                - 0.237 * raise_up
                + 0.224 * glance
                + 0.113 * bow,
            ),
        )
        key(
            "Loop." + s,
            (spine @ swing).inverted()
            @ Q(
                right,
                0.117 * step
                + 0.046 * breath
                + 0.303 * gather
                - 0.547 * push
                + 0.683 * catch
                + 0.445 * shock
                - 0.398 * stagger
                - 0.313 * raise_up
                + 0.244 * glance
                + 0.142 * bow,
            ),
        )
        # Solve in spine space. Keep both hands rigid to the pole as
        # the elbows open, including under a changing shoulder pitch.
        target = staff + advance + swing @ (w - staff)
        axis = (target - a).normalized()
        d = (target - a).length
        along = ((e - a).length_squared - (w - e).length_squared + d * d) / (2 * d)
        pole = pt(0.482 * int(s), -1, -0.453)
        bend = (pole - axis * axis.dot(pole)).normalized()
        joint = (
            a
            + along * axis
            + bend * sqrt(max(0.0001, (e - a).length_squared - along**2))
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


bake(rig, (96, 38, 46, 20, 68, 54), pose)
