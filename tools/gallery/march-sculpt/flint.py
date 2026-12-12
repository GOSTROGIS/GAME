"""Noam Flint. Rebuild the charcoal seller on the restored studio rig in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 47235
rig = body.find_armature()
# The painted study merges both hands into the torso and has no separate head
# behind the printed profile. Reuse its hierarchy and bind new surfaces.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Hod carrier")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(7584)
front = paint("Flint portrait", folder / "march-concepts/noam_flint.webp")
rear = paint("Torn layers", folder / "march-back-paintings/noam_flint-rear.webp")
ash = material("Charcoal dust", (0.018, 0.013, 0.012))
soot = material("Char", (0.006, 0.005, 0.007))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.228, 0.111, 0.069))
rose = material("Nail beds", (0.311, 0.183, 0.117))
shadow = material("Furrows", (0.073, 0.029, 0.017))
silver = [
    material("Silver " + str(i), (0.335 * k, 0.276 * k, 0.226 * k))
    for i, k in enumerate((0.31, 0.76, 1, 1.66))
]
reed = [
    material("Wicker " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
coal = [
    material("Broken charcoal " + str(i), (0.013 * k, 0.012 * k, 0.015 * k))
    for i, k in enumerate((0.31, 0.67, 1.55, 2.71))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0.50, -0.8660254, 0))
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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 627,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 627,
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


hip = pt(0, 0, 0.89)
pivot = pt(0.021, 0.298, 1.49)
grip = pt(0.319, 0.479, 1.122)
strap = pt(-0.156, 0.293, 1.219)
hod = pt(0, -0.26, 0.972)
arms = [
    (
        pt(-0.202, 0.144, 1.338),
        pt(-0.306, 0.073, 1.036),
        strap - pt(0.014, 0.073, 0.027),
        strap,
    ),
    (
        pt(0.212, 0.14, 1.327),
        pt(0.30, 0.146, 1.012),
        grip - pt(0.01, 0.074, 0.026),
        grip,
    ),
]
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
place("Spine", hip, pt(0, 0.114, 1.343), "Root")
place("Head", pivot - pt(0, 0.069, 0.106), pivot + Z * 0.1, "Spine")
place("Hod", hod, hod + pt(0, 0.105, 0.602), "Spine")
for i, (a, e, w, h) in enumerate(arms):
    s = str(i * 2 - 1)
    place("Arm." + s, a, e, "Spine")
    place("Forearm." + s, e, w, "Arm." + s)
    place("Hand." + s, w, h, "Forearm." + s)
    top = pt((i * 2 - 1) * 0.113, 0, 0.89)
    foot = pt((i * 2 - 1) * 0.133, 0.096 if not i else -0.116, 0.119)
    knee = top.lerp(foot, 0.49) + pt(0, 0.14, 0)
    place("Thigh." + s, top, knee, "Root")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place("Foot." + s, foot, foot + pt(0, 0.128, -0.076), "Shin." + s)
    legs[s] = (top, knee, foot)
place("Implement", grip, grip + pt(0.044, 0.086, -1.102), "Hand.1")
for i in range(5):
    p = pt((i - 2) * 0.093, -0.09, 0.90)
    place("Rear drape." + str(i), p, p - Z * 0.52, "Root")
bpy.ops.object.mode_set(mode="OBJECT")

# The studio had no face landmarks for this sitter. Each row follows a
# section from the temple to the centreline in the 627 px portrait.
# z, half width, depth, nose projection, edge xy, centre xy.
rows = [
    (0.107, 0.089, 0.093, 0, 405, 97, 459, 85),
    (0.078, 0.098, 0.103, 0, 401, 101, 459, 94),
    (0.054, 0.103, 0.112, 0.003, 400, 106, 457, 101),
    (0.04, 0.104, 0.118, 0.006, 400, 109, 455, 108),
    (0.027, 0.104, 0.109, 0.015, 401, 112, 453, 113),
    (0.017, 0.105, 0.105, 0.024, 401, 115, 452, 117),
    (0.008, 0.104, 0.108, 0.031, 402, 118, 452, 121),
    (-0.006, 0.105, 0.113, 0.042, 402, 122, 453, 126),
    (-0.021, 0.103, 0.112, 0.05, 403, 126, 453, 132),
    (-0.031, 0.101, 0.11, 0.043, 403, 129, 450, 138),
    (-0.041, 0.098, 0.108, 0.012, 403, 132, 448, 140),
    (-0.055, 0.094, 0.111, 0, 404, 136, 445, 144),
    (-0.065, 0.09, 0.115, 0, 405, 139, 444, 147),
    (-0.072, 0.087, 0.111, 0, 406, 141, 444, 149),
    (-0.079, 0.082, 0.113, 0, 407, 143, 444, 151),
    (-0.093, 0.074, 0.108, 0, 410, 145, 443, 155),
    (-0.11, 0.056, 0.109, 0, 415, 149, 442, 161),
    (-0.122, 0.035, 0.094, 0, 423, 154, 440, 164),
    (-0.127, 0.009, 0.061, 0, 433, 158, 436, 163),
]
brush.bone = "Head"
R = V((0.811, 0.585, 0)).normalized()
F = V((R.y, -R.x, 0))
turn = Q(R, 0.119)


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
oval(head(0, -0.021, 0.012), 0.104 * R, 0.107 * F, 0.126 * Z, shadow, 32)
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
    lambda u, v: (410 + 21 * u, 140 + 12 * v),
)
ink = material("Smoky lash", (0.018, 0.008, 0.004))
ivory = material("Amber sclera", (0.314, 0.236, 0.169))
for s in (-1, 1):
    ear = head(0.1 * s, 0.006, 0.002)
    oval(ear, 0.019 * R, 0.019 * F, 0.036 * Z, skin)
    ring(ear + 0.012 * F, 0.015 * R, 0.029 * Z, 0.0039, skin, 18)
    oval(ear + 0.016 * F, 0.009 * R, 0.005 * F, 0.015 * Z, shadow)

    def eye(t, h=0):
        return (
            face(0.5 + s * (0.069 + 0.105 * t), 5 / 18)
            + F * (0.001 + 0.004 * sin(pi * t))
            + Z * (0.003 * (t - 0.5) + h * 0.0045 * sin(t * pi))
        )

    brush.grid("Sunken eye", lambda u, v: eye(u, 2 * v - 1), 22, 6, ivory)
    pupil = eye(0.47) + F * 0.002
    oval(pupil, R * 0.0057, F * 0.002, Z * 0.005, ink)
    bead(pupil + F * 0.002 + Z * 0.002, 0.0012, silver[-1])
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
                + F * (0.005 + 0.015 * t)
                + R * s * 0.031 * t * t
                + Z * (0.008 * sin(pi * t) - 0.017 * t * t + spread * (0.5 + t))
            )

        tube(eyebrow, lambda t: 0.0022 * (1 - t**1.8) + 0.0001, rng.choice(silver), 10)
    # White cheek wisps and stubble over the painted beard.
    for j in range(30):
        p = face(0.5 + s * rng.uniform(0.24, 0.388), rng.uniform(0.056, 0.22))
        length = rng.uniform(0.043, 0.091)
        tube(
            lambda t: p
            + R * s * (0.012 * sin(4 * t) + 0.02 * t)
            - Z * t * length
            - F * t * 0.017,
            lambda t: 0.0026 * (1 - t) + 0.0003,
            rng.choice(silver),
            10,
        )
    for j in range(21):
        p = face(0.5 + s * rng.uniform(0.016, 0.28), rng.uniform(0.836, 0.958))
        tube(
            lambda t: p + F * 0.004 - Z * t * 0.019 + R * s * 0.003 * sin(4 * t),
            lambda t: 0.0014 * (1 - t) + 0.0002,
            rng.choice(silver),
            6,
        )
    p = face(0.5 + s * 0.053, 9 / 18)
    oval(p, R * 0.009, F * 0.003, Z * 0.003, shadow)
tube(
    lambda u: face(0.366 + 0.268 * u, 13 / 18) + F * 0.002,
    lambda u: 0.0003 + 0.0015 * sin(pi * u),
    shadow,
    22,
)


# A bent wool cap and a stitched rolled edge.
def hat(u, v):
    a = tau * u
    z = 0.068 + 0.126 * v - 0.033 * v**4
    radius = at(v, [(0.121,), (0.119,), (0.112,), (0.103,), (0.096,), (0.068,), (0,)])[
        0
    ] + 0.003 * sin(13 * a + 4 * v) * (1 - v)
    return head(
        radius * sin(a) - 0.017 * v,
        1.25 * radius * cos(a) - 0.026 - 0.079 * v * v,
        z + (0.009 * cos(a) + 0.006 * sin(3 * a + 5 * v)) * (1 - v),
    )


patch(
    "Dented felt",
    hat,
    64,
    28,
    front,
    lambda u, v: (423 + (24 - 11 * v) * sin(tau * u), 76 - 16 * v),
)


def cuff(t, v):
    a = tau * t
    r = 0.116 + 0.009 * sin(pi * v) + 0.002 * cos(29 * a + v)
    return head(
        r * sin(a),
        1.24 * r * cos(a) - 0.026,
        0.051 + 0.056 * v + 0.017 * cos(a) + 0.009 * sin(3 * a + 0.22),
    )


patch(
    "Rolled brim",
    cuff,
    90,
    10,
    front,
    lambda u, v: (425 + 32 * sin(tau * u), 83 - 14 * v),
)
for j in range(44):
    t = j / 44
    tube(
        lambda u: cuff(t + 0.005 * u, 0.072 + u * 0.2) + pt(0, 0.001, 0),
        0.001,
        straw,
        4,
    )

# Grey wisps under the far side of the brim soften the transition at the ears.
for i in range(75):
    a = rng.uniform(1.19, 5.11)
    length = rng.uniform(0.053, 0.123)
    off = rng.uniform(-0.105, 0.105)

    def nape(t):
        angle = a + off * t + 0.035 * sin(7 * t + 4 * a)
        return head(
            (0.112 + 0.019 * t * t) * sin(angle),
            (0.118 + 0.038 * t * t) * cos(angle) - 0.017,
            0.068 - length * t + 0.003 * sin(12 * t),
        )

    tube(nape, lambda t: 0.0025 * (1 - t) + 0.00022, rng.choice(silver), 9)
for j in range(3):

    def roll(u, v):
        a = tau * u
        t = 0.22 + 0.19 * j + 0.25 * v + 0.034 * cos(4 * a + j)
        return (
            hat(u, t)
            + R * 0.007 * sin(a) * sin(pi * v)
            + F * 0.011 * cos(a) * sin(pi * v)
        )

    patch(
        "Felt ridge",
        roll,
        48,
        6,
        front,
        lambda u, v: (420 + 17 * sin(tau * u), 76 - 4 * j - 5 * v),
    )

# Add a fraying stitched seam down the side of the cap.
for side in (0.22, 0.78):
    for j in range(9):
        tube(
            lambda u: hat(side + 0.002 * u, 0.11 + 0.085 * j + 0.057 * u)
            + R * (0.009 if side < 0.5 else -0.009),
            0.0012,
            oak,
            4,
        )

# The hood, leather yoke and the hanging torn layers turn independently.
brush.bone = "Spine"


def coat(u, v):
    a = tau * u
    z, w, d, offset = at(
        v,
        [
            (1.443, 0.068, 0.075, 0.198),
            (1.399, 0.189, 0.133, 0.142),
            (1.309, 0.238, 0.173, 0.108),
            (1.168, 0.22, 0.175, 0.088),
            (0.937, 0.19, 0.184, 0.016),
            (0.791, 0.227, 0.18, 0.008),
        ],
    )
    wrinkle = 0.013 * sin(14 * a - 4 * v) + 0.007 * cos(24 * a + v)
    return pt(
        (w + wrinkle) * sin(a),
        offset + (d + wrinkle) * cos(a),
        z + 0.017 * cos(7 * a) * v,
    )


patch(
    "Padded jerkin",
    coat,
    68,
    36,
    rear,
    lambda u, v: (288 + 80 * sin(tau * u), 134 + 202 * v),
)
oval(pt(0, 0.219, 1.391), right * 0.095, toward * 0.146, Z * 0.123, shadow)
for i in range(4):

    def collar(u, v):
        a = tau * u
        r = 0.143 + 0.011 * sin(pi * v) + 0.011 * i + 0.005 * cos(9 * a + 1.5 * i)
        return pt(
            r * sin(a),
            0.203 + r * cos(a),
            1.409
            - 0.036 * i
            + 0.062 * v
            - 0.094 * cos(a)
            + 0.005 * sin(8 * a + v)
            + 0.019 * sin(2 * a + i),
        )

    patch(
        "Rucked cowl",
        collar,
        58,
        8,
        front,
        lambda u, v: (381 + 8 * sin(tau * u), 155 + 7 * i - 9 * v),
    )
    tube(lambda t: collar(t, 0.95), 0.0032, reed[1], 54)

# Rebuild the gaps between the two long drapes over the bent knees.
for layer in range(3):
    for section in range(6):
        brush.bone = "Root" if section in (0, 5) else "Rear drape." + str(section - 1)
        holes = [rng.uniform(0.002, 0.057) for i in range(31)]

        def cloth(u, v):
            a = tau * ((section + u * 1.14 - 0.07) / 6) + 0.045 * sin(5 * v + section)
            if section == 0:
                a += v * 0.45
            if section == 5:
                a -= v * 0.35
            t = u * 30
            i = min(29, int(t))
            fray = holes[i] + (t - i) * (holes[i + 1] - holes[i])
            r = (
                0.198
                + 0.017 * layer
                + (0.088 - 0.017 * layer) * v
                + 0.012 * sin(19 * a - 3 * v)
                + 0.008 * cos(8 * a + v)
            )
            z = (
                1.014
                - (
                    0.593
                    - 0.085 * layer
                    + 0.071 * cos(a + section * 0.08)
                    - 0.092 * cos(a) ** 2
                    - 0.064 * cos(a)
                )
                * v
            )
            z -= 0.043 * sin(5 * a + v) * v + fray * v**9
            return pt(
                r * sin(a), 0.029 + 0.87 * r * cos(a) + 0.096 * v * max(0, cos(a)), z
            )

        patch(
            "Frayed hem",
            cloth,
            30,
            23,
            rear,
            lambda u, v: (237 + 74 * layer + 54 * u, 221 + (245 - 47 * layer) * v),
        )
        for j in range(7):
            t = rng.uniform(0.05, 0.95)
            p = cloth(t, 1)
            length = rng.uniform(0.012, 0.048)
            tube(
                lambda u: p - Z * length * u + right * 0.003 * sin(u * 8),
                lambda u: 0.0017 * (1 - u) + 0.0004,
                rng.choice(reed),
                5,
            )

# Bind a twisted belt beneath the front edge of the overcoat and carry
# the marked charcoal sack on the near hip.
brush.bone = "Root"


def belt(u, v):
    a = tau * u
    return pt(
        0.248 * sin(a),
        0.026 + 0.249 * cos(a),
        0.954 + 0.056 * v - 0.018 * cos(a) + 0.009 * sin(5 * a),
    )


patch("Battered hide", belt, 64, 6, front, lambda u, v: (326 + 14 * v, 238 + 33 * u))
for v in (0, 1):
    tube(lambda t: belt(t, v), 0.0043, reed[1], 55)
ring(belt(0.02, 0.5), right * 0.032, Z * 0.031, 0.005, iron)
for j in range(3):
    p = belt(0.93 + j * 0.02, 0.5)
    tube(
        lambda u: p
        + pt(
            0.014 * sin(8 * u + j), 0.018 + 0.013 * cos(u * 8), -(0.1 + j * 0.058) * u
        ),
        0.007,
        reed[3],
    )
    bead(p, 0.008, iron)
pouch = pt(-0.23, 0.157, 0.825)


def sack(u, v):
    a = tau * u
    r = at(v, [(0.025,), (0.081,), (0.09,), (0.085,), (0.071,), (0.035,), (0.043,)])[
        0
    ] + 0.004 * cos(13 * a + v)
    return pouch + pt(r * sin(a), r * cos(a), 0.208 * v - 0.089)


patch(
    "Borrowed fuel",
    sack,
    40,
    18,
    rear,
    lambda u, v: (305 + 23 * sin(u * tau), 415 - 67 * v),
)
for i in range(2):
    tube(lambda t: sack(t, 0.837 + 0.036 * i), 0.004, oak, 26)
chalk = material("White thumbprint", (0.56, 0.477, 0.373))
for i in range(6):
    tube(
        lambda t: sack(
            0.896 + (0.015 + 0.004 * i) * sin(tau * t),
            0.44 + (0.035 + 0.014 * i) * cos(tau * t),
        )
        + pt(-0.001, 0.002, 0),
        0.00125,
        chalk,
        24,
    )


def arc(a, b, r, mat, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


for i, (a, e, w, h) in enumerate(arms):
    s = str(2 * i - 1)
    brush.bone = "Arm." + s

    def sleeve(t, v):
        return (
            0.073
            + 0.018 * sin(t * pi)
            + 0.012 * sin(t * 7 + v * 7 * tau)
            + 0.011 * sin(t * 15 + v * tau)
            + 0.006 * t
        )

    shape = arc(a + Z * 0.026, e - (e - a).normalized() * 0.014, sleeve, front)
    patch(
        "Threadbare sleeve",
        shape,
        27,
        40,
        front,
        lambda u, v: (323 - 66 * u + 15 * sin(tau * v), 124 + 79 * u),
    )
    oval(a, right * 0.088, toward * 0.088, Z * 0.076, ash)
    oval(e, right * 0.083, toward * 0.076, Z * 0.086, oak)
    brush.bone = "Forearm." + s
    shape = arc(
        e - (w - e).normalized() * 0.037,
        w + pt(0, 0.026, 0),
        lambda t, v: 0.089
        - 0.033 * t
        + 0.01 * cos(t * 13 + v * tau)
        + 0.008 * sin(v * tau * 8 - t),
        front,
    )
    patch(
        "Flint's cuff",
        shape,
        32,
        38,
        front,
        lambda u, v: (265 + 62 * u, 223 - 26 * u + 18 * cos(tau * v)),
    )
    for t in (0.088, 0.733, 0.867):
        tube(lambda v: shape(t, v), 0.0048, reed[2], 32)
    brush.bone = "Hand." + s
    palm = h - toward * 0.035 + right * (0.022 if i else -0.022)
    oval(w, right * 0.046, toward * 0.056, Z * 0.042, skin)
    oval(palm, right * 0.039, toward * 0.043, Z * 0.058, skin)
    # Grip the walking stick on the left and the wicker strap on the right.
    for j in range(4):

        def digit(t):
            angle = -1.54 + 4.32 * t
            r = 0.036 + 0.003 * sin(5 * t)
            return h + pt(
                (1 if i else -1) * r * cos(angle),
                r * sin(angle),
                0.035 - 0.023 * j - 0.008 * t + 0.003 * cos(5 * t),
            )

        tube(digit, lambda t: 0.0139 - 0.0038 * t, skin, 16)
        bead(digit(0.426), 0.014, skin)
        oval(
            digit(0.924) + toward * 0.009,
            right * 0.007,
            toward * 0.003,
            Z * 0.006,
            rose,
        )
        for sep in (0.354, 0.563):
            tube(
                lambda t: digit(sep)
                + pt((1 if i else -1) * 0.01, 0.009, 0.009 - 0.018 * t),
                0.00068,
                shadow,
                5,
            )

    def thumb(t):
        return palm.lerp(h + pt((1 if i else -1) * 0.015, 0.034, 0.016), t) + Z * (
            0.062 * sin(pi * t)
        )

    tube(thumb, lambda t: 0.018 - 0.005 * t, skin, 20)
    oval(thumb(0.9) + toward * 0.011, right * 0.008, toward * 0.003, Z * 0.008, rose)

brush.bone = "Implement"
ferrule = grip + pt(0.044, 0.086, -1.102)


def staff(t):
    return ferrule.lerp(grip + Z * 0.111, t) + pt(
        0.005 * sin(14 * t), 0.006 * sin(9 * t), 0
    )


def bark(t, v):
    r = 0.019 + 0.003 * cos(9 * t + 27 * v) + 0.004 * t + 0.006 * t**19
    return staff(t) + pt(r * cos(tau * v), r * sin(tau * v), 0)


patch(
    "Knotted staff",
    bark,
    75,
    22,
    front,
    lambda t, v: (504 - 31 * t + 4 * sin(tau * v), 543 - 350 * t),
)
oval(staff(0), right * 0.022, toward * 0.022, Z * 0.017, iron)
oval(staff(1), right * 0.029, toward * 0.028, Z * 0.009, straw)
for t in (0.024, 0.039, 0.807, 0.818, 0.829, 0.962, 0.971):
    ring(
        staff(t),
        right * (0.024 if t < 0.77 else 0.028),
        toward * (0.024 if t < 0.77 else 0.028),
        0.004,
        iron if t < 0.1 else oak,
        18,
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
            rear,
        ),
        28,
        26,
        rear,
        lambda u, v: (284 + 29 * sin(v * tau), 309 + 140 * u),
    )
    brush.bone = "Shin." + s
    # A folded knee pad backs the hollow trouser cuff on the deepest bow.
    oval(k, right * 0.094, toward * 0.105, Z * 0.112, reed[1], 18)
    patch(
        "Puttee",
        arc(h, k, lambda u, v: 0.059 + 0.027 * u + 0.004 * cos(v * tau * 4), front),
        27,
        24,
        front,
        lambda u, v: (329 - 15 * u + 14 * cos(v * tau), 499 - 74 * u),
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
            lambda u, v: (326 + 11 * sin(u * tau), 493 - 5 * j - 9 * v),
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
        lambda u, v: (351 + 33 * sin(tau * u) - 21 * v, 555 - 42 * v),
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

# Alternating over-under osiers, doubled posts and a plaited lip. The load
# remains rigid while the basket settles on the back after each step.
brush.bone = "Hod"


def basket(t, h, offset=0):
    a = tau * t
    r = 0.191 + 0.097 * h + 0.006 * sin(a * 5 + h * 6) + offset
    return hod + pt(
        r * cos(a), r * 0.728 * sin(a) + h * 0.102, 0.627 * h + 0.009 * sin(a * 3)
    )


patch(
    "Deep willow",
    lambda t, v: basket(t, v, -0.009),
    64,
    22,
    rear,
    lambda u, v: (381 + 58 * cos(tau * u), 208 - 119 * v),
)
for j in range(24):
    tube(lambda h: basket(j / 24, h), 0.0069, reed[1 + j % 3], 22)
    if j % 4 == 0:
        tube(lambda h: basket((j + 0.20) / 24, h, 0.006), 0.0054, reed[3], 23)
for j in range(34):

    def weft(t):
        return basket(
            t, 0.017 + 0.0284 * j, 0.009 * cos(12 * tau * t + j * pi)
        ) + Z * 0.003 * sin(5 * tau * t + j * 0.29)

    tube(weft, 0.0078, reed[rng.choice([1, 2, 2, 3, 4])], 96)
for h in (0, 0.333, 0.675, 1):
    for j in range(2):

        def braid(t):
            a = t * tau * 29 + pi * j
            return basket(t, h, 0.01 + 0.006 * cos(a)) + Z * 0.007 * sin(a)

        tube(braid, 0.009, reed[2 + j], 154)
oval(hod, right * 0.193, toward * 0.137, Z * 0.024, ash, 20)
oval(
    basket(0, 1) - right * 0.288 - Z * 0.04,
    right * 0.277,
    toward * 0.193,
    Z * 0.131,
    soot,
    18,
)
for j in range(46):
    a = tau * j * 0.381966
    d = 0.223 * sqrt((j + 0.5) / 46)
    p = hod + pt(
        d * cos(a),
        0.1 + 0.66 * d * sin(a),
        0.722 - 0.39 * d + rng.uniform(-0.036, 0.032),
    )
    q = Q(right, rng.uniform(-1, 1)) @ Q(toward, rng.uniform(-1, 1)) @ Q(Z, a)
    r = rng.uniform(0.029, 0.057)
    height = rng.uniform(0.04, 0.101)

    def lump(u, v):
        w = sin(pi * v) ** 0.3
        return p + q @ V(
            (r * cos(u * tau) * w, r * 0.78 * sin(tau * u) * w, height * (2 * v - 1))
        )

    char = brush.grid("Charred billets", lump, 6, 5, rng.choice(coal))
    for f in char.data.polygons:
        f.use_smooth = False
    for k in range(2):
        tube(
            lambda t: lump(0.12 + 0.39 * k + 0.01 * sin(9 * t), 0.2 + 0.71 * t),
            0.0016,
            coal[3],
            6,
        )

for s in (-1, 1):
    # An end-to-end cord runs beneath the load.
    tube(lambda u: basket(0.75 + s * (0.084 + 0.029 * u), u, 0.026), 0.011, straw, 26)
    p = basket(0.75 + s * 0.084, 0, 0.025)
    ring(p, right * 0.03, Z * 0.023, 0.008, oak, 19)
    brush.bone = "Spine"
    route = [
        pt(0.18 * s, -0.194, 1.531),
        pt(0.192 * s, 0.01, 1.459),
        pt(0.162 * s, 0.169, 1.411),
        pt(0.159 * s, 0.263, 1.332),
        pt(0.156 * s, 0.293, 1.219),
        pt(0.164 * s, 0.238, 1.077),
        pt(0.189 * s, 0.112, 0.94),
        pt(0.19 * s, -0.09, 0.988),
    ]

    def sling(t, v):
        return V(at(t, route)) + right * (v - 0.5) * 0.052

    patch(
        "Hod strap",
        sling,
        35,
        5,
        front,
        lambda t, v: (319 + 29 * sin(pi * t) + 9 * v, 107 + 162 * t),
    )
    for v in (0, 1):
        tube(lambda u: sling(u, v), 0.0038, oak, 35)
    ring(sling(0.808, 0.5), right * 0.027, Z * 0.027, 0.005, iron)
    brush.bone = "Hod"
finish(body, rig, None)
print("Noam", len(body.data.vertices), "vertices", flush=True)


# Feet remain planted during the charge. The staff's lower tip rises
# independently of the back bend, then finds the paving before recovery.
def pose(name, t, p, key, beat):
    walk = name == "Move"
    idle = sin(p) if name == "Idle" else 0
    draw = beat("Attack", 0.02, 0.24, 0.283, 0.494)
    lunge = beat("Attack", 0.285, 0.519, 0.566, 0.828)
    settle = beat("Attack", 0.546, 0.726, 0.75, 1)
    hurt = beat("Hit", 0, 0.196, 0.27, 0.855)
    stagger = beat("Hit", 0.235, 0.421, 0.48, 1)
    lift = beat("Victory", 0.016, 0.336, 0.461, 0.746)
    nod = beat("Victory", 0.47, 0.657, 0.692, 0.882)
    pride = beat("Victory", 0.565, 0.87)
    bow = beat("Yield", 0.055, 0.904)
    shift = pt(
        0.028 * sin(p) * walk,
        0.012 * idle + 0.079 * lunge - 0.041 * hurt,
        0.007 * idle
        - 0.013 * cos(2 * p) * walk
        - 0.044 * lunge
        - 0.026 * settle
        - 0.053 * hurt
        - 0.107 * bow
        + 0.024 * pride,
    )
    key("Root", Q(), shift)
    spine = Q(
        right,
        0.028 * idle
        - 0.129 * draw
        + 0.24 * lunge
        - 0.174 * hurt
        + 0.13 * stagger
        + 0.33 * bow
        - 0.139 * pride
        - 0.111 * lift
        + 0.031 * sin(2 * p) * walk,
    ) @ Q(
        Z,
        0.044 * idle
        + 0.081 * sin(p) * walk
        + 0.242 * draw
        - 0.333 * lunge
        + 0.171 * hurt
        - 0.121 * pride,
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            right,
            0.044 * idle
            - 0.083 * draw
            - 0.169 * lunge
            + 0.063 * settle
            - 0.146 * hurt
            + 0.23 * bow
            + 0.183 * nod
            - 0.096 * pride,
        )
        @ Q(
            Z,
            0.09 * idle
            - 0.188 * draw
            + 0.151 * lunge
            - 0.164 * hurt
            - 0.35 * lift
            + 0.16 * pride,
        ),
    )
    key(
        "Hod",
        Q(
            right,
            0.026 * idle
            + 0.05 * walk * sin(2 * p - 0.65)
            - 0.052 * draw
            + 0.032 * lunge
            + 0.109 * settle
            - 0.096 * stagger
            + 0.072 * bow
            + 0.034 * nod,
        ),
    )
    for i in range(5):
        key(
            "Rear drape." + str(i),
            Q(
                right,
                0.035 * idle
                + 0.13 * sin(p + i * 0.3) * walk
                - 0.122 * lunge
                + 0.054 * settle
                + 0.17 * bow,
            ),
        )
    for s, (a, k, h) in legs.items():
        phase = sin(p) * int(s) if walk else 0
        dest = (
            h
            + pt(0, 0.123 * int(s) * cos(p) * walk, 0.083 * max(0, phase) ** 2)
            - shift
        )
        # Knee flex tracks the difference in hip height without moving the sole.
        knee = k.lerp((a + dest) * 0.5, 0.32) + toward * (
            0.037 + 0.054 * max(0, phase) + 0.038 * lunge + 0.125 * bow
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
    a, e, w, h = arms[1]
    shoulder = Q(
        right,
        0.32 * draw
        - 0.786 * lunge
        - 0.28 * hurt
        + 0.081 * bow
        - 0.62 * lift
        - 0.11 * pride
        + 0.125 * walk * cos(p),
    ) @ Q(toward, 0.13 * draw - 0.22 * lunge + 0.163 * hurt)
    elbow = Q(
        right,
        -0.664 * draw
        + 0.42 * lunge
        - 0.32 * hurt
        - 0.495 * lift
        - 0.17 * pride
        - 0.41 * bow
        + 0.083 * idle,
    )
    key("Arm.1", shoulder)
    swing = Q(
        right,
        -0.144 * draw
        - 0.966 * lunge
        - 0.268 * settle
        - 0.27 * hurt
        - 0.184 * lift
        - 0.221 * bow
        + 0.077 * walk * sin(p),
    ) @ Q(toward, -0.252 * draw + 0.235 * lunge + 0.367 * hurt - 0.072 * lift)
    # Lift through the elbow if the tip approaches the floor. Keeping the
    # wrist on the forearm avoids stretching the hand away from the cuff.
    for _ in range(8):
        world = hip + shift + spine @ (a - hip + shoulder @ (e - a + elbow @ (w - e)))
        tip = world + swing @ (ferrule - w)
        if tip.z >= 0.018:
            break
        elbow = Q(right, -(0.019 - tip.z) * 3.82) @ elbow
    key("Forearm.1", elbow)
    hand = (spine @ shoulder @ elbow).inverted() @ swing
    key("Hand.1", hand)
    key("Implement")


bake(rig, (92, 34, 48, 19, 64, 48), pose)
