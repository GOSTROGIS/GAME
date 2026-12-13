"""The Long Father, Confessor of Empty Rooms. Blender 4.3, -- model.glb.

Two independent split muzzle plates reveal a human smile. The long
elbows support the weight of the cope, while the scarlet tackle pays
out from each joint to follow the swinging iron halo.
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
rig = bpy.data.objects.new("Father", bpy.data.armatures.new("Empty rooms"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Archdeacon", bpy.data.meshes.new("Confessor"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Absolution", "ARMATURE").object = rig
brush = portrait(rig)
rng = random.Random(42094)
toward = -Y
right = X
front = paint(
    "Changeling",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/the_long_father.png",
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
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 600,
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


skin = pigment("Rosy", (0.243, 0.126, 0.077), 0.622)
crease = pigment("Furrow", (0.123, 0.043, 0.026))
lips = pigment("Vermilion", (0.137, 0.037, 0.027))
ivory = pigment("Old ivory", (0.314, 0.209, 0.128))
deep = pigment("Abyss", (0.0017, 0.0011, 0.0007))
iris = pigment("Topaz", (0.26, 0.103, 0.026), 0.214)
shine = pigment("Tear", (0.536, 0.437, 0.301), 0.211)
horn = pigment("Ram", (0.027, 0.016, 0.011), 0.532)
hooves = pigment("Hoof", (0.044, 0.023, 0.014), 0.441)
iron = pigment("Wrought", (0.041, 0.032, 0.027), 0.33, 0.726)
gold = pigment("Filigree", (0.331, 0.167, 0.046), 0.411, 0.608)
brass = pigment("Lacquer", (0.139, 0.061, 0.019), 0.426, 0.616)
cloth = pigment("Habit", (0.017, 0.011, 0.008))
red = pigment("Carmine", (0.243, 0.016, 0.004))
scarlet = pigment("Cord", (0.161, 0.011, 0.003))
copper = pigment("Blood", (0.36, 0.063, 0.017))
brocade = pigment("Chasuble", (0.073, 0.012, 0.006))
thread = pigment("Orphrey", (0.216, 0.117, 0.046))
leather = pigment("Hide", (0.052, 0.023, 0.013))
fur = [
    pigment("Seal brown " + str(i), (0.039 * k, 0.021 * k, 0.012 * k))
    for i, k in enumerate([0.146, 0.237, 0.453, 0.781, 1.137, 1.779])
]
beard = [
    pigment("Tobacco " + str(i), (0.121 * k, 0.068 * k, 0.041 * k))
    for i, k in enumerate([0.213, 0.419, 0.721, 1, 1.55, 2.39])
]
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


hip = pt(0, 0, 1.738)
neck = pt(0, 0.023, 3.131)
crown = pt(0, 0.086, 3.494)
ring_center = pt(0, 0.641, 1.529)
place("Root", hip - 0.117 * Z, hip)
place("Spine", hip, neck, "Root")
place("Head", neck, crown, "Spine")
place("Chin", crown + pt(0, 0.105, -0.069), crown + pt(0, 0.144, -0.153), "Head")
place("Beard", crown + pt(0, 0.121, -0.117), crown + pt(0, 0.218, -0.37), "Chin")
place("Halo", ring_center, ring_center - Z * 0.263, "Root")
place("Collar", neck, neck - 0.329 * Z, "Spine")
for j in range(2):
    p = pt(0.031 * j, 0.287, 2.986 - 0.486 * j)
    place(f"Keys.{j}", p, p - Z * 0.294, "Spine")
legs = {}
arms = {}
for i in (-1, 1):
    s = str(i)
    brow = crown + pt(i * 0.101, 0.091, 0.024)
    place("Muzzle." + s, brow, brow + pt(i * 0.027, 0.097, -0.29), "Head")
    place("Lid." + s, brow, brow - Z * 0.045, "Head")
    place(
        "Ear." + s, crown + X * 0.148 * i, crown + pt(0.301 * i, 0.011, -0.113), "Head"
    )
    a = pt(0.437 * i, 0.009, 2.764)
    h = pt(0.682 * i, 0.242, 1.936)
    e = pt(0.977 * i, 0.071, 0.109)
    arms[s] = a, h, e
    place("Arm." + s, a, h, "Spine")
    place("Hand." + s, h, e, "Arm." + s)
    place("Bobbin." + s, h, h + X * i * 0.076, "Hand." + s)
    place("Hook." + s, e, e + toward * 0.181 - Z * 0.091, "Hand." + s)
    for j in range(4):
        link = h.lerp(ring_center + pt(0.249 * i, 0, 0.112), j / 3)
        place(f"Line.{s}.{j}", link, link + X * 0.041 * i, "Root")
    b = hip + pt(0.157 * i, 0, 0)
    k = pt(0.193 * i, 0.111, 0.973)
    f = pt(0.219 * i, -0.008, 0.154)
    legs[s] = b, k, f
    place("Thigh." + s, b, k, "Root")
    place("Shin." + s, k, f, "Thigh." + s)
    place("Hoof." + s, f, f + toward * 0.126 - Z * 0.126, "Shin." + s)
    stole = pt(0.209 * i, 0.236, 2.971)
    place("Stole." + s, stole, stole - 0.91 * Z, "Spine")
    place("Orphrey." + s, stole - 0.91 * Z, stole - 2.337 * Z, "Stole." + s)
for j in range(7):
    angle = (j + 0.5) * tau / 7
    p = hip + pt(0.206 * sin(angle), 0.239 * cos(angle), 0.401)
    place(f"Hem.{j}", p, p - Z * 1.868, "Root")
bpy.ops.object.mode_set(mode="OBJECT")


def ridge(fn, r, mat, n=17):
    tube(fn, lambda t: r * (0.157 + 0.843 * sin(pi * t)), mat, n)


def tough(fn, r, mat=horn, n=21):
    tube(fn, lambda t: r * (1 - 0.954 * t), mat, n)


# The short, human lower face sits inside the two mandibular
# flaps. The old man's teeth close against his smiling lip.
brush.bone = "Head"


def weather(x, z, c, h, w, d):
    return exp(-(((x - c) / w) ** 2) - ((z - h) / d) ** 2)


def human(u, v):
    a = tau * u
    width, depth, y, z = at(
        v,
        [
            (0.004, 0.004, 0.094, -0.19),
            (0.061, 0.058, 0.093, -0.173),
            (0.082, 0.079, 0.084, -0.149),
            (0.093, 0.087, 0.078, -0.117),
            (0.106, 0.093, 0.071, -0.071),
            (0.108, 0.087, 0.061, -0.027),
            (0.094, 0.067, 0.038, 0.051),
        ],
    )
    x = width * sin(a)
    r = abs(x)
    smile = -0.093 + 0.018 * (x / 0.068) ** 2
    fold = (
        0.028 * weather(r, z, 0, -0.149, 0.044, 0.017)
        + 0.024 * weather(r, z, 0, -0.047, 0.029, 0.018)
        + 0.016 * weather(r, z, 0.062, -0.056, 0.033, 0.024)
        - 0.009 * weather(r, z, 0.043 - z * 0.144, -0.079, 0.009, 0.026)
        - 0.008 * weather(x, z, 0, smile, 0.046, 0.006)
    )
    return crown + pt(x, y + depth * cos(a) + max(0, cos(a)) * fold, z)


patch(
    "Inside the mask",
    human,
    83,
    61,
    front,
    lambda u, v: (318 + 5 * sin(tau * u), 106 - 7 * v),
)
for i in (-1, 1):
    nostril = crown + pt(0.018 * i, 0.174, -0.047)
    oval(nostril, X * 0.016, Y * 0.012, Z * 0.011, skin, 16)
    oval(
        nostril + pt(0.001 * i, 0.009, -0.004),
        X * 0.007,
        Y * 0.004,
        Z * 0.004,
        lips,
        13,
    )
    for j in range(4):
        ridge(
            lambda t: crown
            + pt(
                i * (0.02 + 0.033 * t + 0.005 * j),
                0.177 - 0.032 * t - 0.004 * j,
                -0.054 - 0.064 * t + 0.004 * j,
            ),
            0.0011,
            crease,
            13,
        )
        ridge(
            lambda t: crown
            + pt(
                i * (0.005 + 0.052 * t),
                0.177 - 0.019 * t - 0.002 * j,
                -0.127 + 0.011 * t - 0.007 * j,
            ),
            0.0011,
            crease,
            14,
        )


def smile(t):
    x = (t - 0.5) * 0.132
    return crown + pt(x, 0.171 - 5.067 * x * x, -0.091 + 2.779 * x * x)


oval(crown + pt(0, 0.162, -0.092), X * 0.053, Y * 0.013, Z * 0.011, deep, 24)
tube(
    lambda t: smile(t) + Z * (0.011 * sin(pi * t) + 0.002 * cos(6 * pi * t)),
    lambda t: 0.0018 + 0.0046 * sin(pi * t),
    lips,
    34,
)
for j in range(8):
    t = 0.174 + j * 0.093
    p = smile(t) + pt(0, 0.005, 0.003 + 0.0014 * cos(2 * j))
    oval(
        p,
        X * 0.0057,
        Y * 0.005,
        Z * (0.006 + 0.0012 * sin(j)),
        ivory if j % 3 else thread,
        12,
    )
brush.bone = "Chin"
tube(
    lambda t: smile(t) - Z * (0.009 * sin(pi * t)),
    lambda t: 0.0017 + 0.0054 * sin(pi * t),
    lips,
    31,
)
oval(crown + pt(0, 0.155, -0.143), X * 0.042, Y * 0.023, Z * 0.024, skin, 23)
for j in range(9):
    ridge(
        lambda t: crown
        + pt(
            (t - 0.5) * 0.063,
            0.179 - 0.014 * (t - 0.5) ** 2 - 0.001 * abs(j - 4),
            -0.157 + 0.003 * j + 0.002 * sin(13 * t + j),
        ),
        0.00087,
        crease if j % 3 else skin,
        16,
    )
brush.bone = "Beard"
for j in range(122):
    dx = rng.uniform(-0.064, 0.064)
    z = rng.uniform(0.153, 0.307) - abs(dx)
    y = rng.uniform(0.119, 0.169)

    def lock(t):
        return crown + pt(
            dx * (1 - 0.693 * t) + 0.008 * sin(17 * t + j),
            y + 0.074 * t + 0.011 * cos(11 * t + j),
            -0.149 - z * t,
        )

    tough(lock, rng.uniform(0.0013, 0.0051), rng.choice(beard), 16)
brush.bone = "Head"


def skull(u, v):
    gap = 0.857 * (1 - smooth((v - 0.481) / 0.19))
    a = gap + u * (tau - 2 * gap)
    r, d, y, z = at(
        v,
        [
            (0.171, 0.17, -0.053, -0.414),
            (0.19, 0.162, -0.041, -0.231),
            (0.181, 0.178, -0.034, -0.111),
            (0.169, 0.203, -0.031, 0.019),
            (0.176, 0.161, -0.021, 0.088),
            (0.094, 0.083, -0.029, 0.148),
            (0, 0, -0.037, 0.167),
        ],
    )
    return crown + pt(r * sin(a), y + d * cos(a), z)


patch("Ram", skull, 97, 62, front, lambda u, v: (271 + 5 * sin(tau * u), 88 - 31 * v))


def nasal(u, v):
    a = tau * u
    w, y, r, z = at(
        v,
        [
            (0.053, 0.124, 0.081, -0.002),
            (0.066, 0.121, 0.092, 0.024),
            (0.085, 0.11, 0.068, 0.047),
            (0.098, 0.079, 0.074, 0.067),
            (0.106, 0.046, 0.079, 0.092),
            (0.074, 0.026, 0.058, 0.123),
            (0.049, 0.011, 0.026, 0.143),
        ],
    )
    return crown + pt(w * sin(a), y + r * cos(a), z)


patch("Brow", nasal, 42, 23, front, lambda u, v: (276 + 4 * sin(tau * u), 88 - 31 * v))
for j in range(84):
    u = rng.uniform(-0.247, 0.249)
    v = rng.uniform(0.393, 0.961)
    tough(
        lambda t: nasal(u + 0.029 * t * sin(j), v - 0.293 * t)
        + pt(0.002 * t, 0.003 * sin(pi * t), 0),
        0.0017,
        rng.choice(fur),
        8,
    )
for i in (-1, 1):
    s = str(i)
    # A live golden eye in each orbital fold. The pupil is a
    # horizontal slit even when the lids blink in sequence.
    brush.bone = "Head"
    focus = crown + pt(0.097 * i, 0.15, 0.057)

    def lid(u, v):
        a = tau * u
        return focus + pt(
            i * (0.026 + 0.039 * v) * cos(a),
            0.011
            + 0.014 * sin(pi * v)
            - 0.044 * v
            - 0.029 * v * cos(a)
            - 0.016 * cos(a) ** 2,
            (0.012 + 0.035 * v) * sin(a) - 0.004 * cos(a),
        )

    brush.grid("Orbit", lid, 51, 16, fur[2])
    for j in range(46):
        u, v = rng.random(), rng.uniform(0.291, 0.87)
        tough(
            lambda t: lid(u + 0.037 * t, v - 0.136 * t)
            + pt(0.013 * i * t, 0.011 * sin(pi * t), 0.0011 * t),
            0.0021,
            rng.choice(fur[1:5]),
            8,
        )
    oval(focus, X * 0.031, Y * 0.012, Z * 0.019, deep, 17)
    oval(focus + toward * 0.008, X * 0.015, Y * 0.006, Z * 0.011, iris, 19)
    oval(focus + toward * 0.014, X * 0.009, Y * 0.004, Z * 0.0041, deep, 16)
    bead(focus + pt(0.003, 0.017, 0.003), 0.0016, shine)
    tube(lambda t: lid(t, 0), 0.0034, fur[2], 42)
    for j in range(4):
        ridge(lambda t: lid(0.539 + 0.414 * t, 0.096 + 0.149 * j), 0.0026, fur[j + 1])
    brush.bone = "Lid." + s
    ridge(lambda t: lid(0.027 + 0.44 * t, 0.071), 0.0051, fur[3])
    brush.bone = "Ear." + s

    def ear(u, v):
        return crown + pt(
            i * (0.125 + 0.251 * v),
            0.011 + 0.049 * cos(u * pi * 2) - 0.031 * v,
            -0.026
            - 0.183 * v
            + (0.063 + 0.009 * sin(u * 11)) * sin(pi * v) ** 0.74 * cos(pi * u),
        )

    patch("Ear", ear, 22, 23, front, lambda u, v: (245 + 21 * u, 79 + 14 * v))
    for u in (0, 0.982):
        ridge(lambda t: ear(u, min(1, max(0, t))), 0.0064, fur[3])
    brush.bone = "Muzzle." + s

    def muzzle(u, v):
        width, depth, y, z, gap = at(
            v,
            [
                (0.158, 0.103, 0.141, -0.292, 0.096),
                (0.171, 0.116, 0.163, -0.216, 0.079),
                (0.176, 0.135, 0.183, -0.141, 0.072),
                (0.167, 0.139, 0.189, -0.079, 0.066),
                (0.141, 0.139, 0.224, -0.034, 0.029),
                (0.11, 0.11, 0.214, 0.024, 0.002),
                (0.091, 0.071, 0.157, 0.071, 0),
            ],
        )
        return crown + pt(
            i * (gap + (width - gap) * sin(pi * 0.5 * u)),
            y - depth * (1 - cos(pi * u * 0.5)) + 0.011 * cos(u * 25) * sin(pi * v),
            z + 0.057 * u * (1 - v),
        )

    patch(
        "Parted lip",
        muzzle,
        43,
        41,
        front,
        lambda u, v: (276 + 4 * sin(8 * u) + 3 * cos(7 * v), 98 - 31 * v),
    )
    brush.grid(
        "Lip lining",
        lambda u, v: muzzle(0, u).lerp(
            crown + pt(i * 0.117, 0.097, -0.246 + 0.281 * u), v
        ),
        31,
        9,
        fur[2],
    )
    tube(lambda t: muzzle(0.019, t), 0.0056, fur[4], 38)
    for j in range(145):
        u = rng.uniform(0.011, 0.967)
        v = rng.uniform(0.063, 0.941)
        length = rng.uniform(0.019, 0.049)
        tough(
            lambda t: muzzle(u, v)
            + pt(i * (0.022 * t + 0.012 * sin(4 * t)), 0.013 * sin(3 * t), -length * t),
            0.0029,
            rng.choice(fur),
            7,
        )
    nostril = muzzle(0.281, 0.671)
    oval(nostril, 0.019 * X, 0.013 * Y, 0.012 * Z, deep, 13)
    brush.bone = "Head"
    rows = [
        pt(0.117, 0.019, 0.049),
        pt(0.283, -0.009, 0.152),
        pt(0.467, -0.043, 0.152),
        pt(0.577, 0.044, 0.031),
        pt(0.569, 0.133, -0.143),
        pt(0.503, 0.177, -0.279),
        pt(0.394, 0.17, -0.287),
        pt(0.336, 0.129, -0.207),
        pt(0.391, 0.097, -0.177),
    ]

    def curl(t):
        p = wave(rows, t)
        return crown + V((p.x * i, p.y, p.z))

    def radius(t):
        return (0.098 - 0.095 * max(0, t) ** 1.69) * (
            1 + 0.071 * cos(tau * 28 * t) + 0.033 * sin(71 * t)
        )

    tube(curl, radius, horn, 136)
    for j in range(28):
        t = 0.014 + 0.0346 * j
        a = (curl(t + 0.006) - curl(t - 0.006)).normalized()
        b = a.cross(Y).normalized() * radius(t)
        ring(curl(t), b, a.cross(b), 0.0062 - 0.0052 * t, fur[2 + j % 3], 23)


def scraps(fn, n, length, mat):
    for j in range(n):
        u = rng.random()
        d = 0.016 + rng.random() * length
        tough(
            lambda t: fn(u + 0.004 * t)
            + pt(0.011 * sin(7 * t + j), 0.007 * sin(5 * t + j), -d * t),
            rng.uniform(0.002, 0.006),
            mat,
            6,
        )


def embroidery(fn, num):
    for edge in (0.051, 0.927):
        tube(lambda t: fn(edge, t), 0.0037, thread, 32)
        tube(lambda t: fn(edge + 0.019, t), 0.0018, gold, 29)
    for i in range(num):
        for side in (-1, 1):
            tube(
                lambda t: fn(
                    0.5 + 0.317 * side * sin(pi * t), (0.014 + 0.96 * (i + t)) / num
                ),
                0.0017,
                thread,
                24,
            )
            for j in range(4):

                def sprig(t):
                    return fn(
                        0.5 + side * (0.11 + 0.149 * t + 0.066 * sin(5 * t + j)),
                        (i + 0.133 + 0.163 * j + 0.177 * t) / num,
                    )

                ridge(sprig, 0.0023, thread, 12)
        tube(lambda t: fn(0.501, (0.103 + 0.741 * t + i) / num), 0.0057, thread, 14)
        tube(lambda t: fn(0.291 + 0.417 * t, (0.299 + i) / num), 0.0057, thread, 9)
        for u in (-1, 1):
            tube(
                lambda t: fn(
                    0.5 + u * (0.057 + 0.077 * t), (0.479 - 0.131 * t + i) / num
                ),
                0.0034,
                gold,
                7,
            )
        bead(fn(0.5, (0.299 + i) / num), 0.0094, gold)


for s, (a, k, f) in legs.items():
    side = int(s)
    brush.bone = "Thigh." + s
    tube(lambda t: a.lerp(k, t), lambda t: 0.132 - 0.061 * t, cloth, 14)
    brush.bone = "Shin." + s
    calf = arc(k, f, lambda u, v: 0.044 + 0.037 * (1 - u) + 0.01 * sin(9 * u), X)
    patch(
        "Hooved leg",
        calf,
        36,
        29,
        front,
        lambda u, v: (242 + 6 * cos(tau * v), 789 + 32 * u),
    )
    brush.bone = "Hoof." + s
    oval(f, 0.051 * X, 0.064 * Y, 0.071 * Z, leather, 17)
    for i in (-1, 1):

        def hoof(u, v):
            a = u * tau
            x, d, y, z = at(
                v,
                [
                    (0.009, 0.019, 0.044, 0),
                    (0.033, 0.097, 0.057, 0),
                    (0.035, 0.093, 0.061, 0.031),
                    (0.031, 0.079, 0.043, 0.067),
                    (0.028, 0.051, 0.019, 0.104),
                    (0.018, 0.036, 0.003, 0.136),
                ],
            )
            return f + Q(Z, side * 0.137 + i * 0.07) @ pt(
                (0.031 - 0.011 * v) * i + x * sin(a), y + d * cos(a), z - f.z
            )

        patch(
            "Cloven",
            hoof,
            27,
            20,
            front,
            lambda u, v: (240 + 3 * sin(tau * u), 849 - 17 * v),
        )
        tube(lambda u: hoof(u, 0.242), 0.0029, hooves, 21)
        for j in range(7):
            tube(lambda t: hoof(j / 7, 0.31 + 0.41 * t), 0.0014, fur[1 + j % 3], 8)
    for i in range(38):
        q = i * tau / 38
        tough(
            lambda t: f
            + pt(0.059 * sin(q + 0.027 * t), 0.071 * cos(q), 0.073 - 0.137 * t),
            0.0051,
            fur[i % 5],
            9,
        )
    oval(k, 0.077 * X, 0.09 * Y, 0.091 * Z, leather)
# Seven heavy panels over a second, bleached layer. Their hems
# bunch individually as his knees give way.
for j in range(7):
    brush.bone = f"Hem.{j}"
    for k in (0, 1):

        def cassock(u, v):
            a = (j + u * 1.18 - 0.09) * tau / 7
            r = (
                0.279
                + 0.351 * max(0, v) ** 1.67
                + 0.036 * cos(17 * a + 4 * v)
                + 0.021 * sin(37 * a - 5 * v)
            )
            height = (
                0.109 + 0.041 * sin(a * 9) + 0.046 * cos(7 * a) + 0.014 * cos(34 * a)
            )
            if k:
                r -= 0.077 + 0.029 * cos(11 * a)
                height += 0.017
            else:
                r += 0.027
                height += 0.237 * max(0, cos(a)) ** 4 + 0.081 * sin(9 * a)
            return pt(
                r * sin(a),
                r * 0.827 * cos(a) - 0.081 * v,
                2.211 * (1 - v) + (0.105 + height) * v,
            )

        patch(
            "Lining" if k else "Panel",
            cassock,
            29,
            52,
            front,
            lambda u, v: (
                (254 + 8 * sin(u * 5), 639 + 99 * v)
                if k
                else (203 + 17 * u, 523 + 169 * v)
            ),
        )
        scraps(lambda t: cassock(t, 1), 39, 0.109, thread if k else cloth)
        if not k:
            tube(lambda t: cassock(0.031, t), 0.0043, leather, 27)
            tube(lambda t: cassock(0.978, t), 0.0043, thread, 29)
            for v in (0.873, 0.911):
                tube(lambda t: cassock(t, v + 0.013 * cos(t * 21)), 0.0039, thread, 21)
brush.bone = "Spine"


def coat(u, v):
    a = tau * u
    r, d, y, z = at(
        v,
        [
            (0.285, 0.257, -0.037, 1.861),
            (0.349, 0.301, -0.039, 2.071),
            (0.317, 0.281, -0.027, 2.327),
            (0.373, 0.271, -0.019, 2.656),
            (0.437, 0.286, -0.037, 2.819),
            (0.222, 0.216, -0.031, 3.071),
            (0.17, 0.171, -0.027, 3.224),
        ],
    )
    r += 0.024 * cos(23 * a + v)
    return pt(r * sin(a), y + d * cos(a) + 0.013 * sin(23 * a + 3 * v), z)


patch(
    "Surplice",
    coat,
    92,
    41,
    front,
    lambda u, v: (223 + 11 * sin(tau * u), 411 - 106 * v),
)
for j in range(14):
    p = coat(0.002, 0.079 + 0.058 * j)
    bead(p, 0.016, brass)
for side in (-1, 1):
    for i in range(4):
        tube(
            lambda t: coat(
                0.5 + side * (0.032 + 0.019 * i + 0.047 * sin(pi * t)),
                0.114 + 0.633 * t,
            ),
            0.0031,
            thread if i % 2 else leather,
            26,
        )
for i in range(3):
    tube(
        lambda t: coat(0.372 + 0.256 * t, 0.49 - 0.247 * sin(pi * t) + 0.026 * i),
        0.0041,
        leather if i % 2 else brass,
        24,
    )
for j in range(3):
    tube(
        lambda t: coat(t, 0.078 + 0.026 * j + 0.016 * cos(tau * t)),
        0.011,
        leather if j else thread,
        61,
    )
# Dull gold crosses run down both sides of the split stole. Each
# lower half hinges at the waist so the tails can turn outwards.
for side in (-1, 1):
    s = str(side)

    def stole(u, v):
        a = side * (0.101 + 0.261 * u + 0.071 * v + 0.061 * v * sin(4 * v))
        d = (
            0.104
            + 0.19 * smooth(v / 0.314)
            + 0.186 * v * v
            + 0.027 * (1 - u)
            + 0.012 * cos(13 * u + 6 * v)
        )
        return pt(a, d, 3.033 - (2.431 + 0.096 * cos(4 * u) + 0.027 * cos(18 * u)) * v)

    for k in (0, 1):
        brush.bone = ("Stole." if k == 0 else "Orphrey.") + s

        def segment(u, v):
            return stole(u, 0.393 * v if k == 0 else 0.361 + 0.639 * v)

        patch(
            "Madder",
            segment,
            23,
            41,
            front,
            lambda u, v: (261 + 23 * u, 333 + 79 * v + 19 * k),
        )
        embroidery(segment, 2 if k == 0 else 3)
        if k:
            scraps(lambda t: segment(t, 1), 48, 0.183, brocade)
    brush.bone = "Arm." + s
    a, h, e = arms[s]
    sleeve = arc(
        a + Z * 0.06,
        a.lerp(h, 0.379),
        lambda u, v: 0.147
        + 0.034 * u
        + 0.014 * sin(9 * tau * v + 3 * u)
        + 0.006 * cos(17 * u),
        X,
    )
    patch(
        "Chalice sleeve",
        sleeve,
        36,
        62,
        front,
        lambda u, v: (179 + 12 * sin(tau * v), 191 + 34 * u),
    )
    for v in (0.859, 0.916, 0.991):
        tube(lambda t: sleeve(v, t), 0.0046, thread, 62)
    for i in range(11):
        tube(
            lambda t: sleeve(0.813 + 0.06 * sin(t * pi), (t + i) / 11),
            0.0024,
            thread,
            9,
        )
    scraps(lambda t: sleeve(0.99, t), 41, 0.076, cloth)
brush.bone = "Collar"


def collar(u, v):
    a = tau * u
    r = 0.246 + 0.361 * v + 0.017 * cos(a * 13 - 2 * v)
    d = 0.226 + 0.169 * v + 0.016 * cos(a * 13)
    return pt(
        r * sin(a),
        -0.043 + d * cos(a),
        3.247
        - 0.448 * v
        + 0.124 * abs(sin(a))
        - 0.044 * cos(13 * a) * v
        - 0.131 * max(0, cos(a)) ** 6,
    )


patch(
    "Van Dyke",
    collar,
    159,
    38,
    front,
    lambda u, v: (229 + 19 * sin(tau * u * 3), 162 + 19 * v),
)
for v in (0.031, 0.087, 0.927, 0.979):
    tube(lambda t: collar(t, v), 0.0043, thread if v < 0.96 else gold, 151)
for j in range(13):

    def tab(u, v):
        return collar((j + u - 0.5) / 13, 0.123 + 0.774 * v)

    embroidery(tab, 1)
    for i in range(6):
        bead(tab(0.194 + 0.117 * i, 0.893), 0.0047, gold)
for j in range(2):
    brush.bone = "Keys." + str(j)
    p = rig.data.bones[brush.bone].head_local + toward * (0.041 if j == 0 else 0.047)
    ring(p, 0.049 * X, 0.053 * Z, 0.0084, brass, 27)
    for k in range(3):
        root = p + pt(0.032 * (k - 1), 0.01 * k, -0.063 + 0.013 * sin(k))
        ring(root, X * 0.014, Z * 0.023, 0.0046, gold, 14)
        length = 0.126 + 0.04 * cos(k * 4 + j)
        tube(lambda t: root - t * Z * length, 0.0079, brass, 8)
        for i in range(2):
            tube(
                lambda t: root + pt(0.024 * t, 0, -length + 0.017 * i), 0.0051, gold, 5
            )
        bead(root - length * Z, 0.011, iron)
    # The neck chain drapes from two points on the collar.
    for side in (-1, 1):

        def chain(t):
            return p + pt(side * 0.18 * t, -0.183 * t, 0.049 + 0.129 * t**2)

        tube(chain, 0.0042, brass, 24)
        for i in range(12):
            bead(chain(i / 12), 0.0052, gold)
# The iron wheel moves independently. Both ends of each bridle
# stay attached when it swings and the strands remain braided.
brush.bone = "Halo"


def halo(t):
    return ring_center + pt(0.276 * sin(tau * t), 0, 0.276 * cos(tau * t))


def hoop(u, v):
    a = v * tau
    ray = pt(sin(a), 0, cos(a))
    return halo(v) + ray * 0.024 * cos(u * tau) + toward * 0.019 * sin(u * tau)


patch(
    "Iron",
    hoop,
    21,
    113,
    front,
    lambda u, v: (311 + 11 * cos(tau * u), 456 + 4 * cos(tau * v)),
)
for u in (0.041, 0.404, 0.557, 0.966):
    tube(lambda t: hoop(u, t), 0.0031, brass, 93)
for j in range(16):
    a = tau * j / 16
    ray = pt(sin(a), 0, cos(a))
    p = halo(j / 16)
    ring(p, 0.025 * ray, 0.024 * Y, 0.0047, iron, 16)
    length = 0.137 if j == 8 else 0.072 if j % 4 == 0 else 0.039
    tough(lambda t: p + ray * length * t, 0.016, iron, 13)
    tough(lambda t: p - ray * 0.047 * t, 0.0091, brass, 9)
    bead(p + toward * 0.024, 0.0063, gold)
pieces = []
for s, (a, h, e) in arms.items():
    side = int(s)
    pin = ring_center + pt(0.249 * side, 0, 0.112)
    ring(pin, 0.041 * X, 0.037 * Z, 0.0091, iron, 19)
    ring(pin, 0.023 * X, 0.021 * Z, 0.0073, brass, 17)
    brush.bone = "Arm." + s
    upper = arc(
        a,
        h,
        lambda t, v: 0.086
        + 0.031 * cos(8 * t)
        - 0.028 * t
        + 0.008 * cos(11 * v * tau + 2 * t),
        X,
    )
    patch(
        "Old wood",
        upper,
        51,
        49,
        front,
        lambda u, v: (180 - 36 * u + 5 * sin(tau * v), 277 + 97 * u),
    )
    brush.bone = "Hand." + s
    forearm = arc(
        h,
        e,
        lambda t, v: 0.059
        + 0.026 * cos(8 * t)
        - 0.009 * t
        + 0.009 * sin(tau * 8 * v + 3 * t),
        X,
    )
    patch(
        "Long elbow",
        forearm,
        79,
        52,
        front,
        lambda u, v: (142 - 71 * u + 6 * sin(tau * v), 439 + 363 * u),
    )
    oval(h, 0.083 * X, 0.071 * Y, 0.103 * Z, leather, 19)
    for bodypart, name, n in ((upper, "Arm.", 5), (forearm, "Hand.", 13)):
        brush.bone = name + s
        for j in range(18):

            def grain(t):
                return bodypart(
                    t, j / 18 + 0.021 * cos(3 * t + j) + 0.006 * sin(31 * t + j)
                )

            ridge(grain, 0.0047, fur[j % 6], 27)
        for j in range(n):
            u = (j + 0.31) / n
            d = pt(
                side * (0.087 if j % 3 else -0.047),
                -0.064 * sin(6 * j),
                0.129 - 0.061 * sin(4 * j),
            )
            joint = bodypart(u, 0.093 * j)
            tough(
                lambda t: joint
                + d * t
                + pt(0.014 * sin(pi * t), 0, 0.046 * sin(pi * t)),
                0.023,
                hooves,
                13,
            )
            for k in range(3):
                bead(
                    joint + pt(0.003 * k, 0.013 * k, -0.009 * k),
                    0.016 - 0.003 * k,
                    fur[2 + k],
                )
    brush.bone = "Hook." + s

    def knuckle(u, v):
        r, y, offset, z = at(
            v,
            [
                (0.014, 0.031, 0.027, 0),
                (0.091, 0.107, 0.043, 0),
                (0.099, 0.117, 0.036, 0.048),
                (0.094, 0.104, 0.013, 0.087),
                (0.074, 0.083, 0, 0.131),
                (0.053, 0.057, 0, 0.169),
                (0.027, 0.031, 0, 0.204),
            ],
        )
        a = tau * u
        return e + pt(
            (r + 0.01 * cos(6 * a)) * sin(a),
            offset + y * cos(a) + 0.014 * cos(a * 4),
            z - e.z,
        )

    patch(
        "Scraper",
        knuckle,
        39,
        35,
        front,
        lambda u, v: (83 + 23 * sin(tau * u), 832 - 62 * v),
    )
    for j in range(5):
        x = 0.041 * (j - 2)
        start = e + pt(x, 0.061, -0.073)
        oval(start, 0.029 * X, 0.063 * Y, 0.034 * Z, leather, 11)
        tough(
            lambda t: start
            + pt(side * 0.014 * t, 0.091 * t, -0.022 * t + 0.031 * t * t),
            0.021,
            hooves,
            16,
        )
    # The ridged bobbin turns with the load-bearing support.
    brush.bone = "Bobbin." + s
    for j in range(7):

        def wrap(t):
            a = tau * t
            return h + pt(
                0.094 * cos(a), 0.097 * sin(a), 0.013 * j + 0.009 * cos(a + j) - 0.025
            )

        tube(wrap, 0.009, scarlet if j % 2 else red, 33)
        tube(lambda t: wrap(t) + Z * 0.0049, 0.0023, copper, 34)
    for j in range(4):

        def finger(t):
            return h + pt(
                -side * (0.083 + 0.026 * sin(pi * t)),
                0.076 * cos(4 * t),
                -0.051 + 0.019 * j + 0.041 * t,
            )

        tube(finger, lambda t: 0.016 - 0.009 * t, fur[4], 14)
    # Four skinning stations give the lines a shallow catenary in
    # repose and preserve the fine over-under strands in motion.
    brush.bone = "Line." + s + ".0"
    d = (pin - h).normalized()
    x = d.cross(Y).normalized()
    y = x.cross(d)
    for k in (-1, 1):
        for j in range(3):

            def bridle(u, v):
                theta = tau * (13 * u + j / 3)
                return (
                    h.lerp(pin, u)
                    + y * (k * 0.016 + 0.006 * sin(theta))
                    + x * 0.006 * cos(theta)
                    + 0.0048 * (x * cos(v * tau) + y * sin(v * tau))
                )

            o = brush.grid("Scarlet", bridle, 117, 6, [red, scarlet, copper][j])
            groups = [o.vertex_groups[0]] + [
                o.vertex_groups.new(name=f"Line.{s}.{j}") for j in (1, 2, 3)
            ]
            for i in range(118):
                row = list(range(i, 118 * 7, 118))
                groups[0].remove(row)
                n = min(2, i // 39)
                v = i / 39 - n
                if v < 1:
                    groups[n].add(row, 1 - v, "REPLACE")
                if v > 0:
                    groups[n + 1].add(row, v, "REPLACE")
            pieces.append(o)
    brush.bone = "Halo"
bpy.ops.object.select_all(action="DESELECT")
for obj in pieces + [body]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
finish(body, rig, None)
low = {f"Hem.{j}": [] for j in range(7)}
low.update({f"Orphrey.{s}": [] for s in arms})
for v in body.data.vertices:
    if not v.groups:
        continue
    n = body.vertex_groups[v.groups[0].group].name
    # Compress the last span of worn fibres as they approach the
    # paving, including in the unposed armature.
    if n.startswith("Hem.") and v.co.z < 0.421:
        v.co.z = 0.024 + 0.397 * max(0, (v.co.z + 0.076) / 0.497)
    if n in low and v.co.z < 1.021:
        low[n].append(v.co.copy() - rig.data.bones[n].head_local)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    stride = walk * sin(p)
    breath = idle * sin(2 * p)
    # Listen for doors opening along the gallery. One soft smile,
    # a glance behind him and a delayed oscillation in the tackle.
    left = beat("Idle", 0.019, 0.163, 0.243, 0.374)
    right = beat("Idle", 0.174, 0.347, 0.467, 0.614)
    smile = beat("Idle", 0.316, 0.509, 0.696, 0.823)
    turn = beat("Idle", 0.601, 0.787, 0.854, 0.976)
    blink = beat("Idle", 0.207, 0.228, 0.239, 0.263) + beat(
        "Idle", 0.694, 0.716, 0.723, 0.746
    )
    # Scrape the elbows forward as the wheel swings back. Spread
    # the lips to show the old man, then snap the wheel forward.
    check = beat("Attack", 0.008, 0.121, 0.154, 0.297)
    gather = beat("Attack", 0.091, 0.219, 0.26, 0.381)
    open_mouth = beat("Attack", 0.164, 0.341, 0.562, 0.819)
    scratch = beat("Attack", 0.203, 0.357, 0.691, 0.924)
    cast = beat("Attack", 0.312, 47 / 92, 0.513, 0.734)
    pull = beat("Attack", 0.414, 0.562, 0.615, 0.747)
    swayback = beat("Attack", 0.567, 0.731, 0.787, 0.909)
    quiet = beat("Attack", 0.764, 0.849, 0.912, 0.993)
    flinch = beat("Hit", 0, 0.143, 0.217, 0.384)
    rattle = beat("Hit", 0.131, 0.337, 0.448, 0.713)
    retract = beat("Hit", 0.377, 0.627, 0.76, 0.983)
    # Set the keys to ringing. Raise the wheel in benediction,
    # hiding the human mouth behind the goat's muzzle.
    welcome = beat("Victory", 0.019, 0.304, 0.523, 0.713)
    jingle = beat("Victory", 0.123, 0.391, 0.49, 0.623) * sin(7 * p)
    lift = beat("Victory", 0.213, 0.497, 0.659, 0.872)
    blessing = beat("Victory", 0.496, 0.704, 0.773, 0.917)
    close = beat("Victory", 0.743, 0.954)
    # Splay both supports and kneel. The halo drops, rocks on its
    # long lower thorn, then tips flat with the cords slack.
    stagger = beat("Yield", 0.013, 0.183, 0.296, 0.468)
    buckle = beat("Yield", 0.17, 0.587)
    kneel = beat("Yield", 0.446, 0.847)
    tip = beat("Yield", 0.611, 0.941)
    roll = beat("Yield", 0.576, 0.689, 0.73, 0.873)
    sway = (
        0.073 * breath
        + 0.13 * stride
        - 0.167 * left
        + 0.19 * right
        - 0.073 * smile
        + 0.183 * turn
        - 0.139 * check
        + 0.204 * gather
        - 0.157 * scratch
        + 0.091 * cast
        + 0.179 * pull
        - 0.173 * swayback
        + 0.117 * quiet
        + 0.297 * flinch
        - 0.193 * rattle
        + 0.163 * retract
        - 0.143 * welcome
        + 0.071 * jingle
        + 0.161 * lift
        - 0.177 * blessing
        + 0.113 * close
        - 0.263 * stagger
        + 0.193 * buckle
        - 0.109 * kneel
    )
    yaw = (
        0.391 * sway
        + 0.084 * stride
        - 0.224 * left
        + 0.166 * right
        - 0.139 * smile
        + 0.287 * turn
        + 0.212 * check
        - 0.273 * gather
        + 0.193 * scratch
        - 0.121 * cast
        + 0.206 * pull
        - 0.263 * swayback
        + 0.139 * quiet
        + 0.217 * flinch
        - 0.224 * rattle
        + 0.19 * retract
        + 0.143 * welcome
        - 0.131 * lift
        + 0.149 * blessing
        - 0.139 * close
        + 0.311 * stagger
        - 0.241 * buckle
        + 0.171 * kneel
    )
    pitch = (
        0.027 * breath
        + 0.043 * walk
        + 0.076 * left
        - 0.063 * right
        + 0.099 * smile
        - 0.091 * turn
        + 0.101 * check
        - 0.123 * gather
        + 0.073 * scratch
        + 0.151 * cast
        + 0.05 * pull
        - 0.104 * swayback
        + 0.091 * quiet
        - 0.151 * flinch
        + 0.163 * rattle
        + 0.089 * retract
        + 0.129 * welcome
        + 0.054 * jingle
        - 0.147 * lift
        + 0.166 * blessing
        - 0.087 * close
        + 0.129 * stagger
        + 0.176 * buckle
        + 0.19 * kneel
    )
    spine = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, 0.334 * sway)
    shift = pt(
        0.376 * sway,
        0.039 * stride**2
        + 0.037 * left
        - 0.031 * right
        + 0.054 * smile
        - 0.046 * turn
        + 0.057 * check
        - 0.073 * gather
        + 0.126 * scratch
        + 0.133 * cast
        + 0.06 * pull
        - 0.083 * swayback
        + 0.031 * quiet
        - 0.079 * flinch
        + 0.071 * rattle
        + 0.064 * retract
        + 0.087 * welcome
        - 0.067 * lift
        + 0.08 * blessing
        - 0.063 * close
        + 0.079 * stagger
        - 0.073 * buckle
        + 0.121 * kneel,
        -0.077 * walk
        + 0.036 * stride**2
        + 0.019 * breath
        - 0.046 * left
        - 0.049 * right
        - 0.066 * smile
        - 0.037 * turn
        - 0.06 * check
        - 0.101 * gather
        - 0.086 * scratch
        - 0.091 * cast
        - 0.064 * pull
        - 0.073 * swayback
        - 0.041 * quiet
        - 0.04 * flinch
        - 0.099 * rattle
        - 0.07 * retract
        - 0.062 * welcome
        + 0.017 * jingle
        + 0.03 * lift
        - 0.084 * blessing
        - 0.019 * close
        - 0.141 * stagger
        - 0.463 * buckle
        - 0.39 * kneel,
    )

    def support(a, b, c, end):
        radius = (b - a).length + (c - b).length - 0.001
        limit = (
            end.z
            - a.z
            + sqrt(max(0.001, radius**2 - (end - a - shift).xy.length_squared))
        )
        excess = shift.z - limit
        if excess > 0.031:
            shift.z = limit
        elif excess > -0.031:
            shift.z -= (excess + 0.031) ** 2 / 0.124

    contacts = {}
    scrapes = {}
    for s, (a, k, f) in legs.items():
        side = int(s)
        phase = p + pi * (side < 0)
        step = walk * max(0, sin(phase)) ** 2
        plant = beat("Attack", 0.227, 0.359, 0.664, 0.854) if side > 0 else 0
        lift_foot = (
            beat("Attack", 0.227, 0.279, 0.314, 0.359)
            + beat("Attack", 0.664, 0.723, 0.776, 0.854)
            if side > 0
            else 0
        )
        foot = f + pt(
            0.039 * side * step,
            -0.237 * walk * cos(phase) + 0.249 * plant,
            0.139 * step + 0.113 * lift_foot,
        )
        support(a, k, f, foot)
        contacts[s] = foot
        a, h, e = arms[s]
        final = e + pt(
            side
            * (
                0.056 * stride**2
                + 0.091 * gather
                + 0.167 * scratch
                - 0.073 * pull
                + 0.109 * rattle
                + 0.096 * lift
                + 0.211 * buckle
                + 0.233 * kneel
            ),
            0.194 * walk * cos(phase)
            + 0.017 * breath
            - 0.047 * side * left
            + 0.073 * side * right
            + 0.069 * smile
            - 0.061 * turn
            - 0.153 * gather
            + 0.609 * scratch
            + 0.081 * cast
            + 0.097 * side * pull
            - 0.113 * swayback
            + 0.119 * side * flinch
            - 0.129 * rattle
            + 0.129 * retract
            + 0.194 * welcome
            - 0.117 * lift
            + 0.148 * blessing
            - 0.047 * close
            + 0.109 * side * stagger
            - 0.176 * buckle
            + 0.214 * kneel,
            0,
        )
        shoulder = hip + spine @ (a - hip)
        support(shoulder, shoulder + spine @ (h - a), shoulder + spine @ (e - a), final)
        scrapes[s] = final
    key("Root", Q(), shift)
    key("Spine", spine)
    head = (
        Q(
            Z,
            -0.431 * yaw
            + 0.081 * stride
            - 0.459 * left
            + 0.497 * right
            - 0.117 * smile
            + 0.641 * turn
            - 0.266 * check
            + 0.236 * gather
            - 0.21 * scratch
            + 0.119 * cast
            - 0.271 * pull
            + 0.241 * swayback
            - 0.447 * flinch
            + 0.266 * rattle
            - 0.319 * retract
            + 0.363 * welcome
            - 0.294 * lift
            + 0.249 * blessing
            - 0.131 * close
            - 0.394 * stagger
            + 0.29 * buckle
            - 0.217 * kneel,
        )
        @ Q(
            X,
            -0.39 * pitch
            + 0.107 * walk
            + 0.103 * left
            - 0.041 * right
            + 0.179 * smile
            - 0.166 * turn
            + 0.26 * check
            - 0.271 * gather
            - 0.116 * open_mouth
            + 0.314 * cast
            - 0.231 * pull
            + 0.219 * swayback
            - 0.287 * flinch
            + 0.144 * rattle
            + 0.143 * retract
            + 0.226 * welcome
            - 0.219 * lift
            + 0.221 * blessing
            + 0.16 * close
            - 0.283 * stagger
            + 0.361 * buckle
            + 0.281 * kneel,
        )
        @ Q(
            Y,
            -0.714 * sway
            + 0.129 * left
            - 0.097 * right
            + 0.117 * smile
            + 0.094 * open_mouth
            - 0.176 * cast
            + 0.207 * flinch
            + 0.097 * blessing
            - 0.18 * tip,
        )
    )
    key("Head", head)
    reveal = (
        0.081 * breath
        + 0.166 * smile
        - 0.046 * turn
        - 0.073 * check
        + 0.063 * gather
        + 0.307 * open_mouth
        - 0.127 * flinch
        + 0.171 * rattle
        - 0.071 * retract
        + 0.216 * welcome
        + 0.139 * lift
        - 0.116 * close
        + 0.163 * stagger
        - 0.093 * buckle
        + 0.174 * kneel
    )
    key("Chin", Q(X, -0.427 * reveal), Z * (-0.049 * reveal))
    drift = (
        -0.146 * stride
        + 0.091 * breath
        + 0.134 * left
        - 0.121 * right
        + 0.146 * smile
        - 0.151 * turn
        + 0.21 * check
        - 0.211 * gather
        + 0.134 * scratch
        + 0.281 * cast
        - 0.239 * pull
        + 0.211 * swayback
        - 0.363 * flinch
        + 0.277 * rattle
        - 0.221 * retract
        + 0.144 * welcome
        + 0.226 * jingle
        - 0.176 * lift
        + 0.191 * blessing
        - 0.161 * close
        + 0.243 * stagger
        - 0.19 * buckle
        + 0.219 * kneel
    )
    key("Beard", Q(X, -0.121 - 0.21 * pitch - 0.46 * drift) @ Q(Y, -0.423 * sway))
    key("Collar", Q(Z, -0.316 * yaw) @ Q(Y, -0.113 * sway))
    for j in range(2):
        key(
            f"Keys.{j}",
            Q(X, -0.064 - 0.07 * pitch - 0.192 * drift - 0.241 * kneel)
            @ Q(Y, (0.719 + 0.314 * j) * sway + 0.161 * jingle),
        )

    # Solve both knees and both long arms with an analytic two-link
    # chain. The four contact bones remain level on the ground.
    def chain(a, k, f, dest, pole):
        axis = (dest - a).normalized()
        perp = (pole - axis * pole.dot(axis)).normalized()
        span = (dest - a).length
        along = ((k - a).length_squared - (f - k).length_squared + span**2) / (2 * span)
        joint = (
            a
            + axis * along
            + perp * sqrt(max(0.00001, (k - a).length_squared - along**2))
        )
        return (
            joint,
            (k - a).rotation_difference(joint - a),
            (f - k).rotation_difference(dest - joint),
        )

    hands = {}
    for s, (a, k, f) in legs.items():
        side = int(s)
        dest = contacts[s] - shift
        joint, up, lower = chain(a, k, f, dest, toward + X * 0.177 * side)
        key("Thigh." + s, up)
        key("Shin." + s, up.inverted() @ lower)
        key("Hoof." + s, lower.inverted())
        key(
            "Lid." + s,
            Q(X, 0.273 * blink + 0.146 * flinch + 0.207 * tip),
            Z * (-0.013 * blink - 0.009 * flinch - 0.011 * tip),
        )
        key(
            "Ear." + s,
            Q(Y, side * (0.713 * drift + 0.176 * flinch + 0.107 * stagger))
            @ Q(
                Z, side * (0.179 * smile - 0.163 * left + 0.174 * right + 0.113 * cast)
            ),
        )
        key(
            "Muzzle." + s,
            Q(Y, -side * reveal) @ Q(Z, side * 0.137 * reveal),
            X * side * 0.019 * reveal,
        )
        a, h, e = arms[s]
        dest = hip + spine.inverted() @ (scrapes[s] - hip - shift)
        joint, up, lower = chain(
            a, h, e, dest, toward + X * side * (0.267 + 0.31 * buckle + 0.163 * kneel)
        )
        key("Arm." + s, up)
        key("Hand." + s, up.inverted() @ lower)
        key("Bobbin." + s)
        key("Hook." + s, (spine @ lower).inverted())
        hands[s] = hip + shift + spine @ (joint - hip)
    for j in range(7):
        n = f"Hem.{j}"
        a = tau * (j + 0.5) / 7
        # The front hem throws out ahead of a step. Behind him
        # the same folds trail onto the floor as his knees descend.
        flare = (
            0.031
            + 0.091 * walk
            + 0.146 * scratch
            + 0.089 * cast
            + 0.103 * rattle
            + 0.124 * welcome
            + 0.343 * buckle
            + 0.377 * kneel
        )
        q = Q(X, -flare * cos(a) + 0.096 * drift + 0.117 * stride * sin(a)) @ Q(
            Y, -flare * sin(a) - 0.133 * sway
        )
        row = q.inverted() @ Z
        low_z = (
            rig.data.bones[n].head_local.z + shift.z + min(row.dot(v) for v in low[n])
        )
        key(n, q, Z * max(0, 0.012 - low_z))
    for s in arms:
        side = int(s)
        n = "Stole." + s
        m = "Orphrey." + s
        q = Q(X, -0.091 - 0.17 * drift - 0.117 * buckle - 0.197 * kneel) @ Q(
            Y, -side * (0.017 + 0.073 * walk + 0.123 * scratch + 0.101 * buckle)
        )
        key(n, q)
        rot = spine @ q
        upper = rig.data.bones[n].head_local
        base = rig.data.bones[m].head_local
        pivot = hip + shift + spine @ (upper - hip) + rot @ (base - upper)
        lower = Q(X, -0.017 - 0.213 * drift - 0.278 * buckle - 0.19 * kneel) @ Q(
            Y, side * (-0.091 * walk - 0.133 * scratch - 0.147 * buckle)
        )

        # A long stole falls forward over the knees. At the end of
        # the bow swing the lower end out, keeping its seam sewn.
        def lift_panel(angle):
            return Q(X, -angle) @ rot @ lower

        def clearance(angle):
            row = lift_panel(angle).inverted() @ Z
            return pivot.z + min(row.dot(v) for v in low[m])

        angle = 0
        if clearance(0) < 0.021:
            lo, hi = 0, 1.479
            for _ in range(10):
                mid = (lo + hi) * 0.5
                if clearance(mid) > 0.024:
                    hi = mid
                else:
                    lo = mid
            angle = hi
        key(m, rot.inverted() @ lift_panel(angle))
    wheel = (
        ring_center
        + shift
        + pt(
            0.237 * stride
            + 0.146 * left
            - 0.237 * right
            + 0.096 * smile
            + 0.206 * turn
            - 0.177 * check
            + 0.23 * gather
            - 0.141 * scratch
            + 0.183 * pull
            - 0.166 * swayback
            + 0.123 * quiet
            + 0.217 * flinch
            - 0.261 * rattle
            + 0.14 * retract
            + 0.257 * welcome
            + 0.091 * jingle
            - 0.113 * lift
            - 0.181 * blessing
            + 0.164 * close
            + 0.31 * stagger
            - 0.077 * buckle
            + 0.126 * kneel,
            0.091
            + 0.139 * stride**2
            + 0.17 * left
            + 0.039 * right
            + 0.231 * smile
            + 0.084 * turn
            + 0.217 * check
            - 0.046 * gather
            + 0.409 * scratch
            + 0.189 * pull
            + 0.13 * swayback
            + 0.07 * quiet
            + 0.236 * flinch
            + 0.319 * rattle
            + 0.171 * retract
            + 0.187 * welcome
            + 0.043 * jingle
            + 0.479 * lift
            + 0.191 * blessing
            + 0.16 * close
            + 0.231 * stagger
            + 0.361 * buckle
            + 0.463 * kneel,
            0.093 * stride**2
            + 0.073 * left
            + 0.117 * right
            - 0.071 * smile
            + 0.136 * turn
            - 0.139 * check
            + 0.227 * gather
            - 0.077 * scratch
            + 0.043 * pull
            - 0.104 * swayback
            + 0.103 * quiet
            + 0.164 * flinch
            - 0.239 * rattle
            + 0.206 * retract
            + 0.106 * welcome
            + 0.119 * jingle
            + 0.921 * lift
            - 0.166 * blessing
            + 0.17 * close
            - 0.261 * stagger
            - 0.304 * buckle
            - 0.133 * kneel
            + 0.091 * roll,
        )
    )
    spin = (
        Q(
            Z,
            -0.37 * yaw
            + 0.093 * stride
            + 0.116 * right
            + 0.213 * gather
            - 0.331 * rattle
            + 0.381 * lift
            + 0.194 * stagger,
        )
        @ Q(
            Y,
            -1.46 * sway
            + 0.243 * left
            - 0.29 * right
            + 0.417 * turn
            - 0.337 * gather
            + 0.441 * scratch
            - 0.387 * pull
            + 0.517 * flinch
            - 0.299 * rattle
            + 0.421 * jingle
            + 0.34 * blessing
            - 0.317 * stagger
            + 0.23 * roll,
        )
        @ Q(
            X,
            -0.346 * drift
            + 0.116 * smile
            - 0.271 * check
            + 0.263 * gather
            - 0.374 * scratch
            + 0.391 * pull
            - 0.313 * rattle
            - 0.473 * lift
            + 0.461 * roll,
        )
    )
    wheel = wheel.lerp(pt(0, 1.918, 1.329), cast)
    spin = spin.slerp(Q(X, -1.227), cast)
    spin = spin.slerp(Q(X, -1.571), tip)
    wheel.z = max(
        wheel.z, 0.053 + 0.414 * abs((spin @ Z).z) + 0.354 * abs((spin @ X).z)
    )
    wheel.z = wheel.z * (1 - tip) + tip * (
        0.051 + 0.418 * abs((spin @ Z).z) + 0.351 * abs((spin @ X).z)
    )
    key("Halo", spin, wheel - ring_center - shift)
    for s, (a, h, e) in arms.items():
        local = pt(0.249 * int(s), 0, 0.112)
        pin = wheel + spin @ local
        end = hands[s]
        d = (ring_center + local - h).rotation_difference(pin - end)
        for j in range(4):
            u = j / 3
            rest = h.lerp(ring_center + local, u)
            droop = (
                0.021
                + 0.041 * smile
                + 0.016 * stride**2
                + 0.047 * gather
                + 0.042 * pull
                + 0.061 * rattle
                + 0.037 * lift
                + 0.067 * stagger
                + 0.126 * tip
            )
            position = end.lerp(pin, u) - Z * (droop * (1 - cast) * sin(pi * u))
            key(f"Line.{s}.{j}", d, position - rest - shift)


bake(rig, (136, 52, 92, 23, 108, 86), pose)
