"""Kilnwhistle Runner. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Kilnwhistle Runner"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 27773
rng = random.Random(16351)
b = portrait(rig)
front = paint(
    "Smoke stained coat", src.parent / "march-concepts/kilnwhistle_runner.webp"
)
back = paint(
    "Ash hock", src.parent / "march-back-paintings/kilnwhistle_runner-rear.webp"
)


def tube(fn, r, m, n=18):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, m, n)


def ring(p, x, y, r, m, n=32):
    tube(lambda u: p + x * cos(tau * u) + y * sin(tau * u), r, m, n)


def orb(p, r, m, n=16, axes=(X, Y, Z)):
    x, y, z = axes
    return b.grid(
        "Volume",
        lambda t, u: p
        + sin(pi * u) * (x * r[0] * cos(tau * t) + y * r[1] * sin(tau * t))
        + z * r[2] * cos(pi * u),
        n,
        n // 2,
        m,
    )


def cloth(name, fn, n, k, m, pixel):
    obj = b.grid(name, fn, n, k, m)

    def tex(i):
        x, y = pixel((i % (n + 1)) / n, (i // (n + 1)) / k)
        return (x / 627, 1 - y / 627)

    uv(obj, tex)
    return obj


for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
dark = material("Umber", (0.036, 0.022, 0.016))
ink = material("Pupil", (0.004, 0.003, 0.002))

glint = material("Sky reflection", (0.95, 0.93, 0.873))
horn = material("Mottled horn", (0.232, 0.164, 0.102))


def section(rows, t):
    n = len(rows) - 1
    i = max(0, min(n - 1, int(t * n)))
    a, p, q, c = [rows[max(0, min(n, h))] for h in (i - 1, i, i + 1, i + 2)]
    w = t * n - i
    return [
        y
        + 0.5
        * w
        * (z - x + w * (2 * x - 5 * y + 4 * z - h + w * (3 * y - x - 3 * z + h)))
        for x, y, z, h in zip(a, p, q, c)
    ]


def shaped(rows, u, v):
    y, z, width, height = section(rows, v)
    a = u * tau
    return V((sin(a) * width, y, cos(a) * height + z))


for m in (front, back):
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.743
    shader.inputs["Specular IOR Level"].default_value = 0.174


def glow(name, rgb, energy):
    m = material(name, rgb)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Specular IOR Level"].default_value = 0.147
    shader.inputs["Emission Color"].default_value = (*rgb, 1)
    shader.inputs["Emission Strength"].default_value = energy
    return m


coal = material("Carbon", (0.012, 0.006, 0.005))
hide = material("Leather", (0.065, 0.021, 0.015))
hair = material("Oxide", (0.093, 0.036, 0.017))
ink.roughness = 0.19


def smooth(v):
    t = max(0, min(1, v))
    return t * t * (3 - 2 * t)


ash = material("Cinder grey", (0.103, 0.083, 0.076))
oat = material("Dry burr", (0.411, 0.309, 0.249))
birch = material("Pale guard hair", (0.611, 0.514, 0.435))
chalk = material("Unfired china", (0.534, 0.447, 0.386))
ivory = material("Fang", (0.681, 0.535, 0.423))
gold = material("Glaze", (0.437, 0.239, 0.071))
gold.metallic = 0.686
gold.roughness = 0.429
rose = material("Tongue", (0.243, 0.067, 0.055))
sable = material("Wet nose", (0.032, 0.021, 0.019))
sable.roughness = 0.27
amber = glow("Honey iris", (0.341, 0.123, 0.016), 0.24)
light = glow("Hot air", (0.941, 0.327, 0.052), 1.123)
palette = [horn, horn, ash, oat, oat, birch]
root = V((0, -0.107, 1.10))
neck = V((0, -0.462, 1.262))
head = V((0, -0.704, 1.753))
tail = V((0, 0.682, 1.167))
hinge = V((0, -0.791, 1.754))
sides = (-1, 1)
legs = {}
eyes = {}
ears = {}
tubes = {}
switch = [tail, V((0, 0.908, 0.908)), V((0, 1.105, 0.731)), V((0, 1.169, 0.499))]
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, q, parent=None):
    j = bones.get(name) or bones.new(name)
    j.use_connect = False
    j.head = p
    j.tail = q
    if parent:
        j.parent = bones[parent]


joint("Root", root, root + Z * 0.239)
joint("Neck", neck, head, "Root")
joint("Head", head, head - Y * 0.369 + Z * 0.169, "Neck")
joint("Jaw", hinge, hinge - Y * 0.271 + Z * 0.101, "Head")
for i, name in enumerate(["Tail", "Brush", "Tip"]):
    joint(name, switch[i], switch[i + 1], ["Root", "Tail", "Brush"][i])
for s in sides:
    k = f".{s}"
    eyes[s] = V((s * 0.077, -0.839, 1.884))
    ears[s] = V((s * 0.081, -0.695, 1.824))
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.045, "Head")
    joint("Ear" + k, ears[s], ears[s] + V((s * 0.119, 0.132, -0.173)), "Head")
    joint("Fringe" + k, neck + X * s * 0.101, head + X * s * 0.071, "Neck")
    for i in range(4):
        p = V((0.037 * s, -0.316 + 0.144 * i, 1.393 - 0.042 * i))
        tag = f"Pipe.{s}.{i}"
        joint(tag, p, p - Z * 0.211, "Root")
        joint("Reed." + tag, p - X * s * 0.032, p + X * s * 0.076, tag)
        tubes[tag] = s, i
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a = V((s * 0.142, -0.451, 1.175))
            e = V((s * 0.168, -0.299, 0.791))
            w = V((s * 0.161, -0.406, 0.342))
            foot = V((s * 0.176, -0.422, 0.081))
        else:
            a = V((s * 0.133, 0.521, 1.134))
            e = V((s * 0.153, 0.449, 0.763))
            w = V((s * 0.184, 0.874, 0.39))
            foot = V((s * 0.203, 0.784, 0.083))
        joint(label, a, e, "Root")
        joint(label + ".Lower", e, w, label)
        joint(label + ".Hock", w, foot, label + ".Lower")
        joint(label + ".Foot", foot, foot - Y * 0.127 - Z * 0.051, label + ".Hock")
        legs[label] = a, e, w, foot, s, f
bpy.ops.object.mode_set(mode="OBJECT")


# A curved lock with a darker root and thin, kinked hair tips.
def lock(p, vector, width, m=None, n=6):
    x = vector.orthogonal().normalized()
    y = vector.normalized().cross(x)
    wave = rng.uniform(-0.141, 0.141) * vector.length
    bend = rng.uniform(-0.219, 0.219) * vector.length

    def tuft(t, u):
        q = p + vector * t + x * (wave * sin(t * 4.21) * t) + y * (bend * sin(t * pi))
        return q + width * (x * cos(tau * u) + y * 0.61 * sin(tau * u)) * (
            (1 - t) ** 1.346 + 0.021
        )

    b.grid("Bristle", tuft, n, 4, m or rng.choice(palette))


rows = [
    (-0.688, 1.241, 0.006, 0.006),
    (-0.604, 1.202, 0.134, 0.196),
    (-0.457, 1.155, 0.212, 0.311),
    (-0.311, 1.099, 0.196, 0.306),
    (-0.166, 1.078, 0.19, 0.281),
    (-0.013, 1.091, 0.168, 0.228),
    (0.131, 1.125, 0.143, 0.164),
    (0.277, 1.164, 0.112, 0.133),
    (0.432, 1.144, 0.164, 0.161),
    (0.542, 1.111, 0.191, 0.187),
    (0.661, 1.104, 0.135, 0.151),
    (0.741, 1.099, 0.002, 0.003),
]


def trunk(u, v):
    p = shaped(rows, u, v)
    p.x *= 1 + 0.019 * sin(tau * u * 11 + 17 * v)
    p.z += 0.006 * cos(u * tau * 7 + 37 * v)
    return p


def coat(u, v):
    p = trunk(u, v)
    if p.y > -0.412:
        return (241 - 51 * p.y, 235 - 61 * (p.z - 1.098) + 18 * p.x)
    return (427 + 87 * (p.y + 0.46), 251 - 87 * (p.z - 1.16) + 27 * p.x)


b.bone = "Root"
body = cloth("Deep chest", trunk, 53, 49, front, coat)
for i in range(271):
    u = rng.uniform(-0.124, 0.124)
    v = rng.uniform(0.121, 0.962)
    p = trunk(u, v)
    lock(
        p,
        V((u * 0.312, rng.uniform(0.071, 0.164), rng.uniform(0.009, 0.056))),
        rng.uniform(0.003, 0.017),
    )
for s in sides:
    for i in range(87):
        p = trunk(
            s * rng.uniform(0.091, 0.452),
            rng.choice([rng.uniform(0.071, 0.216), rng.uniform(0.691, 0.942)]),
        )
        lock(
            p,
            V(
                (
                    s * rng.uniform(0.007, 0.044),
                    rng.uniform(0.036, 0.081),
                    rng.uniform(-0.098, -0.044),
                )
            ),
            rng.uniform(0.004, 0.014),
        )
# Four graduated, curved flutes on each flank. Cut a continuous ceramic
# barrel around the animal, then recess each mouth in a glazed brass neck.
for tag, (s, i) in tubes.items():
    b.bone = tag
    y, z, r, h = rows[i + 3]
    a0 = [1.842, 1.957, 1.787, 1.631][i]
    radius = 0.044 - 0.0032 * i

    def rail(a):
        return V(
            (
                s * (r + 0.026) * sin(a),
                y - 0.057 * cos(a) + 0.024 * sin(2 * a),
                z + (h + 0.024) * cos(a) + 0.053 * max(0, -cos(a)) ** 6,
            )
        )

    def axes(a):
        n = V((s * sin(a), 0, cos(a))).normalized()
        along = (rail(a + 0.001) - rail(a - 0.001)).normalized()
        x = n.cross(along).normalized() * s
        n = along.cross(x) * s
        return n, x, along

    def pipe(u, t):
        a = 0.138 + 2.976 * t
        n, x, d = axes(a)
        w = radius * (1 + 0.081 * sin(3 * a) + 0.033 * cos(9 * a + u * tau))
        return rail(a) + x * (w * 1.163 * cos(tau * u)) + n * (w * 0.762 * sin(tau * u))

    def glaze(u, t):
        return (
            375 + 5 * cos(tau * u) + 0.71 * cos(t * 13),
            227 + 31 * t + 6 * sin(tau * u),
        )

    cloth("Crazed porcelain", pipe, 21, 49, front, glaze)
    # Firing lines and hairline faults break the highlight down the bore.
    for j in range(2):
        tube(lambda t: pipe(0.08 + 0.349 * j, t), 0.0022, gold, 39)
    for j in range(8):
        a = rng.uniform(0.104, 0.89)
        u = rng.uniform(0.124, 0.388)
        tube(
            lambda t: pipe(
                u + 0.077 * t + 0.006 * sin(t * 22), a + 0.037 * t + 0.004 * cos(11 * t)
            ),
            0.00127,
            ash,
            9,
        )
    for a in [0.081, 0.106, 0.864, 0.892]:
        tube(lambda u: pipe(u, a), 0.0037, gold if a in (0.081, 0.892) else chalk, 24)
    # Fluted sockets join the sternum and the upper saddle.
    for t0 in (0.038, 0.914):
        n, x, d = axes(0.138 + 2.976 * t0)
        c = rail(0.138 + 2.976 * t0)
        orb(c, (radius * 1.288, radius * 1.244, radius * 0.966), ash, 17, (x, d, n))
        for j in range(9):
            u = rng.uniform(0.096, 0.451)
            p0 = pipe(u, t0)
            lock(
                p0,
                V((s * 0.017, rng.uniform(0.011, 0.051), rng.uniform(-0.061, 0.021))),
                rng.uniform(0.003, 0.008),
            )
    n, x, d = axes(a0)
    mouth = rail(a0) + n * radius * 0.954

    def cuff(u, t):
        return (
            mouth
            + n * radius * (-0.716 + 1.01 * t)
            + (x * cos(tau * u) + d * 1.246 * sin(tau * u))
            * radius
            * (1.142 - 0.166 * sin(pi * t))
        )

    cloth(
        "Ferrule",
        cuff,
        29,
        9,
        back,
        lambda u, t: (274 + 5 * cos(tau * u), 242 + 16 * t),
    )
    tube(lambda u: cuff(u, 1), 0.0039, gold, 26)
    tube(lambda u: cuff(u, 0.412), 0.00192, horn, 23)

    def aperture(u, v):
        radial = (x * 1.053 * cos(tau * u) + d * 1.292 * sin(tau * u)) * (1 - v)
        return mouth + radius * (radial + n * (0.264 - 0.174 * smooth(v * 1.98)))

    b.grid("Sound hole", aperture, 29, 9, ink)
    ring(
        mouth + n * radius * 0.223,
        x * radius * 0.881,
        d * radius * 1.099,
        0.0036,
        horn,
        27,
    )
    b.bone = "Reed." + tag
    orb(
        mouth - n * radius * 0.018,
        (radius * 0.688, radius * 0.884, radius * 0.081),
        light,
        19,
        (x, d, n),
    )
    tubes[tag] = s, i, n, radius
# Coarse light hair catches on the throat and darkens at the ear roots.
b.bone = "Neck"
collar = [
    (-0.382, 1.168, 0.061, 0.071),
    (-0.496, 1.257, 0.163, 0.179),
    (-0.545, 1.382, 0.171, 0.181),
    (-0.588, 1.521, 0.121, 0.124),
    (-0.645, 1.634, 0.097, 0.112),
    (-0.693, 1.727, 0.114, 0.112),
    (-0.731, 1.799, 0.092, 0.103),
    (-0.776, 1.839, 0.006, 0.006),
]


def throat(u, t):
    y, z, r, w = section(collar, t)
    a = tau * u
    return V((r * sin(a), y + w * cos(a), z + 0.399 * w * cos(a)))


cloth(
    "Throat",
    throat,
    31,
    31,
    front,
    lambda u, t: (457 + 15 * cos(u * tau), 194 - 91 * t + 13 * sin(tau * u)),
)
for s in sides:
    b.bone = f"Fringe.{s}"
    for i in range(173):
        u = s * rng.uniform(0.01, 0.49)
        t = rng.uniform(0.084, 0.911)
        v = throat(u, t)
        lock(
            v,
            V(
                (
                    s * rng.uniform(0.014, 0.059),
                    0.052 * cos(u * tau) + rng.uniform(0.011, 0.051),
                    rng.uniform(-0.122, -0.04),
                )
            ),
            rng.uniform(0.004, 0.017),
        )
# Narrow sloping sighthound skull, separate lips and a cleft nose.
b.bone = "Head"
skull = [
    (-1.115, 1.967, 0.006, 0.009),
    (-1.067, 1.952, 0.048, 0.053),
    (-0.973, 1.923, 0.055, 0.059),
    (-0.883, 1.886, 0.071, 0.074),
    (-0.815, 1.856, 0.106, 0.109),
    (-0.739, 1.826, 0.128, 0.131),
    (-0.674, 1.805, 0.111, 0.116),
    (-0.619, 1.776, 0.072, 0.079),
    (-0.577, 1.771, 0.001, 0.001),
]


def face(u, v):
    p = shaped(skull, u, v)
    p.x *= 1 - 0.174 * exp(
        -(((p.y + 0.846) / 0.033) ** 2) - ((p.z - 1.886) / 0.029) ** 2
    )
    p.z += 0.008 * cos(u * tau * 2) * sin(pi * v) - 0.01 * sin(u * tau * 3) ** 2 * sin(
        v * pi * 2
    )
    return p


def skin(u, v):
    p = face(u, v)
    return (478 - 89 * (p.y + 0.816), 78 - 165 * (p.z - 1.831) + 31 * p.x)


cloth("Mask", face, 59, 41, front, skin)
jaw = [
    (-1.074, 1.902, 0.006, 0.005),
    (-1.05, 1.894, 0.034, 0.022),
    (-0.991, 1.861, 0.046, 0.029),
    (-0.905, 1.823, 0.053, 0.036),
    (-0.813, 1.778, 0.079, 0.051),
    (-0.737, 1.766, 0.064, 0.048),
    (-0.674, 1.766, 0.012, 0.014),
]


def lip(t):
    return V(
        (
            (0.039 + 0.034 * t * t) * (0.59 + 0.41 * smooth(t / 0.21)),
            -1.084 + 0.267 * t,
            1.91 - 0.102 * t - 0.012 * sin(pi * t),
        )
    )


for s in sides:

    def corner(t):
        p = lip(t)
        p.x *= s
        return p

    tube(corner, lambda t: 0.004 + 0.006 * sin(pi * t), dark, 28)

    def muzzle(u, v):
        p = corner(u)
        return p + V((-s * 0.014 * v, 0, 0.031 * v))

    cloth(
        "Whisker pad",
        muzzle,
        29,
        6,
        front,
        lambda u, t: (533 - 18 * u, 45 + 5 * u - 8 * t),
    )
    for i in range(8):
        v = 0.091 + 0.088 * i
        p = corner(v) - s * X * 0.011
        length = 0.028 if i == 2 else 0.014
        tube(
            lambda t: p - V((s * 0.003 * t, 0.006 * sin(pi * t), length * t)),
            lambda t: 0.0063 * (1 - t) + 0.0008,
            ivory,
            9,
        )
    for i in range(17):
        u = rng.uniform(0.123, 0.568)
        p = muzzle(u, rng.uniform(0.13, 0.737))
        orb(p, (0.003, 0.002, 0.002), ash, 6)
        if i % 3 == 0:
            tube(
                lambda t: p + V((s * 0.059 * t, -0.021 * t, -0.017 * t * t)),
                lambda t: 0.0012 * (1 - t) + 0.00015,
                birch,
                9,
            )
b.bone = "Jaw"
cloth(
    "Lower jaw",
    lambda u, t: shaped(jaw, u, t),
    34,
    26,
    front,
    lambda u, t: (541 - 62 * t, 52 + 27 * t - 4 * cos(tau * u)),
)
tube(
    lambda t: V((0, -1.033 + 0.217 * t, 1.915 - 0.094 * t)),
    lambda t: 0.024 + 0.013 * t,
    hide,
    25,
)
for s in sides:

    def gum(t):
        p = lip(t)
        p.x *= s * 0.893
        return p + V((0, 0.019, -0.018))

    tube(gum, 0.0064, hide, 23)
    for i in range(6):
        p = gum(0.019 + 0.107 * i)
        tube(
            lambda t: p + Z * (0.017 * t) + Y * 0.007 * t,
            lambda t: 0.0049 * (1 - t) + 0.0006,
            ivory,
            9,
        )
tube(
    lambda t: V((0, -1.049 + 0.209 * t, 1.909 - 0.096 * t)),
    lambda t: 0.016 + 0.017 * t,
    rose,
    25,
)
b.bone = "Head"
snout = V((0, -1.099, 1.988))
orb(snout, (0.048, 0.037, 0.033), sable, 23)
tube(lambda t: snout + V((0, -0.037 + 0.018 * t, -0.038 * t)), 0.0026, ink, 14)
for s in sides:
    x = V((s * 0.827, 0.534, -0.156)).normalized()
    n = V((s * 0.551, -0.814, 0.328)).normalized()
    z = n.cross(x) * s
    c = snout + n * 0.039
    ring(c, x * 0.014, z * 0.009, 0.0036, dark, 17)
    orb(c + n * 0.002, (0.013, 0.01, 0.0036), ink, 16, (x, z, n))
    tube(
        lambda t: c
        - s * 0.003 * X * t
        + x * 0.014 * cos(t * pi)
        + z * 0.01 * sin(t * pi),
        lambda t: 0.0018 * sin(pi * t) + 0.0006,
        ash,
        13,
    )
    k = f".{s}"
    c = eyes[s]
    x = V((s * 0.788, -0.604, 0.167)).normalized()
    y = Z.cross(x).normalized()
    z = x.cross(y)
    orb(c, (0.017, 0.032, 0.021), dark, 19, (x, y, z))
    for i in range(3):

        def rim(t):
            return (
                c
                + x * (0.016 - 0.003 * i)
                + y * (0.031 + 0.003 * i) * cos(pi * t)
                + z
                * (
                    (0.009 + 0.009 * i) * sin(pi * t)
                    + s * 0.007 * cos(pi * t)
                    + 0.003 * i
                )
            )

        tube(rim, lambda t: 0.0021 + 0.005 * sin(pi * t), [coal, horn, oat][i], 19)
    tube(
        lambda t: c + x * 0.015 + y * 0.027 * cos(t * pi) - z * 0.014 * sin(t * pi),
        0.0036,
        horn,
        17,
    )
    b.bone = "Eye" + k
    orb(c + x * 0.012, (0.012, 0.023, 0.016), sable, 18, (x, y, z))
    orb(c + x * 0.02, (0.007, 0.011, 0.011), amber, 17, (x, y, z))
    orb(c + x * 0.025, (0.004, 0.007, 0.008), ink, 15, (x, y, z))
    orb(c + x * 0.029 - y * 0.003 + z * 0.003, (0.002, 0.002, 0.002), glint, 8)
    b.bone = "Ear" + k

    def ear(u, t):
        a = 2 * u - 1
        w = (1 - t) ** 0.714 * (0.069 + 0.043 * sin(t * pi))
        return ears[s] + V(
            (
                s * (0.129 * t + 0.023 * sin(pi * t) + a * 0.67 * w),
                0.176 * t - 0.084 * t * t - w * a,
                0.052 * sin(1.316 * pi * t) - 0.148 * t * t + 0.374 * w * (1 - a * a),
            )
        )

    cloth("Folded ear", ear, 17, 24, front, lambda u, t: (428 + 13 * u, 71 + 32 * t))
    for a in (0, 1):
        tube(lambda t: ear(a, min(1, t)), lambda t: 0.0081 * (1 - t) + 0.0008, ash, 21)
    tube(lambda t: ear(0.41, min(1, t)), lambda t: 0.0077 * (1 - t) + 0.0006, hair, 16)
    for i in range(57):
        p = ear(rng.random(), rng.random())
        lock(
            p,
            V((s * 0.035, 0.031, rng.uniform(-0.047, -0.017))),
            rng.uniform(0.002, 0.009),
        )
    b.bone = "Head"
    for i in range(64):
        u = s * rng.uniform(0.154, 0.289)
        v = rng.uniform(0.076, 0.359)
        p = face(u, v)
        lock(
            p,
            V(
                (
                    s * rng.uniform(0.002, 0.007),
                    rng.uniform(0.017, 0.029),
                    rng.uniform(-0.009, 0.005),
                )
            ),
            rng.uniform(0.002, 0.004),
            rng.choice([oat, horn, birch]),
            4,
        )
    for i in range(84):
        u = s * rng.uniform(0.016, 0.444)
        v = rng.uniform(0.478, 0.852)
        p = face(u, v)
        lock(
            p,
            V((s * 0.018, rng.uniform(0.027, 0.077), rng.uniform(-0.041, 0.021))),
            rng.uniform(0.003, 0.014),
        )
# Tendons run behind the narrow shin. The paw and the distal hock each
# receive their own joint so every toe can stay on a common support plane.
for label, (a, e, w, foot, s, f) in legs.items():
    radii = (0.121, 0.061, 0.031, 0.038) if f < 0 else (0.141, 0.087, 0.039, 0.038)
    for j, (p, q) in enumerate([(a, e), (e, w), (w, foot)]):
        b.bone = label + ["", ".Lower", ".Hock"][j]
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)
        r0, r1 = radii[j : j + 2]

        def muscle(u, t):
            angle = tau * u
            flex = 0.028 if j == 0 else 0.007 if j == 1 and f > 0 else 0.003
            r = r0 * (1 - t) + r1 * t + flex * sin(t * pi * 1.216)
            r += 0.0027 * cos(6 * angle + 0.81 * t) - 0.011 * j * 0.5 * sin(t * pi)
            return p.lerp(q, t) + r * (
                x * cos(angle) * 0.832 + y * sin(angle) * (1.13 + 0.16 * cos(t * 3.34))
            )

        def legcoat(u, t):
            if j == 0:
                return (324 + 23 * sin(tau * u), 234 + 111 * t + 14 * cos(tau * u))
            return (
                324 + 9 * sin(tau * u),
                362 + 73 * (j - 1) + 73 * t + 11 * cos(tau * u),
            )

        cloth("Shank", muscle, 24, 23, back, legcoat)
        for point, r in ((p, r0), (q, r1)):

            def hinge_cap(u, t):
                return point + r * V(
                    (
                        0.866 * sin(t * pi) * cos(u * tau),
                        1.061 * sin(t * pi) * sin(u * tau),
                        1.069 * cos(t * pi),
                    )
                )

            def cap_uv(u, v):
                normal = (hinge_cap(u, v) - point) / r
                return (
                    194 + 19 * normal.y + 6 * normal.x,
                    273 + 11 * j - 22 * normal.z + 7 * normal.x,
                )

            cloth("Joint", hinge_cap, 22, 12, front, cap_uv)
            if point == p and j == 0:
                for i in range(93):
                    u = rng.random()
                    t = rng.uniform(0.163, 0.627)
                    h = hinge_cap(u, t)
                    lock(
                        h,
                        V(
                            (
                                s * 0.019,
                                rng.uniform(0.012, 0.076),
                                rng.uniform(-0.102, -0.044),
                            )
                        ),
                        rng.uniform(0.006, 0.018),
                        n=5,
                    )

        if j:
            tube(lambda t: muscle(0.731, t), 0.0057, ash, 18)
        if j == 0:
            for i in range(91):
                u = rng.random()
                t = rng.uniform(0.05, 0.86)
                p0 = muscle(u, t)
                n = (p0 - p.lerp(q, t)).normalized()
                lock(
                    p0,
                    d * rng.uniform(0.072, 0.124) + n * 0.027 + Y * 0.024,
                    rng.uniform(0.004, 0.014),
                )
        for i in range([63, 29, 12][j]):
            u = rng.random()
            t = rng.random() * 0.932
            h = muscle(u, t)
            v = (h - p.lerp(q, t)).normalized()
            length = [0.072, 0.061, 0.033][j] * rng.uniform(0.551, 1.312)
            lock(
                h,
                (d + v * 0.376 + Y * 0.19) * length,
                length * 0.123,
                rng.choice(palette if j == 0 else [horn, ash, dark]),
            )
    b.bone = label + ".Foot"

    def ankle(u, t):
        p = foot + V(
            (
                0.049 * cos(tau * u) * sin(t * pi),
                -0.028 + 0.073 * sin(tau * u) * sin(pi * t),
                0.066 * cos(pi * t) - 0.016,
            )
        )
        p.z = max(0.0002, p.z)
        return p

    cloth(
        "Pad", ankle, 23, 19, front, lambda u, t: (391 + 8 * sin(tau * u), 495 + 17 * t)
    )
    for k in (-1.5, -0.5, 0.5, 1.5):
        p = foot + V((k * 0.029, -0.111 + abs(k) * 0.014, -foot.z + 0.038))

        def toe(u, t):
            a = tau * u
            q = p + V(
                (
                    0.0183 * cos(a) * sin(t * pi),
                    0.048 * sin(a) * sin(t * pi),
                    0.044 * cos(t * pi),
                )
            )
            q.z = max(0.0002, q.z)
            return q

        cloth(
            "Digit",
            toe,
            14,
            11,
            back,
            lambda u, t: (322 + 7 * cos(tau * u), 533 + 19 * t),
        )
        tube(
            lambda t: p
            + V((k * 0.004 * t, -0.032 - 0.031 * t, -0.011 * t - 0.012 * t * t)),
            lambda t: 0.009 * (1 - t) + 0.0011,
            dark,
            12,
        )
    tube(
        lambda t: foot + V((s * 0.039, 0, 0.039)) + Y * 0.037 * t - Z * 0.026 * t,
        lambda t: 0.0081 * (1 - t) + 0.0006,
        horn,
        11,
    )

# The brush arcs behind the hocks and retains its momentum on braking.
for i, name in enumerate(("Tail", "Brush", "Tip")):
    b.bone = name

    def brush(t):
        return V(section(switch, (i + t) / 3))

    tube(brush, lambda t: 0.041 - 0.012 * (i + t), ash, 22)
    for j in range(127):
        t = rng.random()
        p = brush(t)
        a = rng.uniform(0, tau)
        d = (brush(t + 0.01) - brush(t - 0.01)).normalized()
        y = d.cross(X)
        r = rng.uniform(0.036, 0.094) * (1 - 0.159 * (i + t))
        lock(
            p,
            d * rng.uniform(0.088, 0.248) + r * (X * sin(a) + y * cos(a)) - Z * 0.036,
            rng.uniform(0.008, 0.024) * (1 - 0.128 * i),
            n=8,
        )
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Ash and fired clay"
counts = dict(Idle=96, Move=24, Attack=88, Hit=19, Victory=90, Yield=64)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])

    def rush(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    idle = name == "Idle"
    run = name == "Move"
    breath = idle * sin(p)
    trot = run * sin(p)
    listen = beat("Idle", 0.17, 0.31, 0.404, 0.699)
    sniff = beat("Idle", 0.459, 0.63, 0.641, 0.926)
    wind = rush(0, 7, 8, 18)
    dip = rush(6, 19, 26, 38)
    surge = rush(15, 38, 48, 77)
    thrust = rush(27, 38, 40, 53)
    snap = rush(35, 39, 40, 48)
    recover = rush(41, 52, 59, 78)
    cycle = rush(10, 17, 30, 38) + rush(47, 52, 72, 81)
    bound = sin((frame - 14) * pi / 4) * cycle
    recoil = beat("Hit", 0, 0.171, 0.196, 0.511)
    duck = beat("Hit", 0.098, 0.439, 0.456, 0.993)
    raise_head = beat("Victory", 0.074, 0.441)
    bay = beat("Victory", 0.168, 0.378, 0.612, 0.849)
    quaver = sin(13 * p) * bay
    kneel = beat("Yield", 0, 0.496)
    sink = beat("Yield", 0.196, 0.914)
    sigh = beat("Yield", 0.431, 0.624, 0.723, 1)
    shift = V(
        (
            0.027 * trot
            + 0.026 * listen
            - 0.035 * dip
            + 0.016 * thrust
            + 0.044 * recoil
            - 0.029 * duck
            + 0.035 * bay
            - 0.055 * sink,
            0.014 * breath
            + 0.063 * wind
            - 1.279 * surge
            - 0.053 * thrust
            + 0.067 * recoil
            + 0.054 * duck
            - 0.029 * bay
            + 0.061 * kneel,
            0.009 * breath
            + 0.026 * trot * trot
            - 0.068 * dip
            + 0.027 * bound
            - 0.043 * thrust
            - 0.064 * recoil
            - 0.134 * duck
            + 0.013 * bay
            - 0.183 * kneel
            - 0.194 * sink
            + 0.032 * sigh,
        )
    )
    pitch = (
        0.014 * breath
        + 0.022 * trot
        + 0.021 * bound
        + 0.073 * dip
        + 0.078 * thrust
        - 0.052 * recoil
        + 0.055 * duck
        - 0.024 * bay
        + 0.081 * kneel
        - 0.039 * sink
    )
    spin = (
        Q(
            Z,
            0.032 * trot
            + 0.032 * listen
            - 0.033 * dip
            + 0.044 * thrust
            - 0.109 * recoil
            + 0.074 * duck
            - 0.088 * sink,
        )
        @ Q(X, pitch)
        @ Q(Y, 0.034 * trot + 0.046 * wind + 0.072 * recoil - 0.092 * sink)
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.018 * breath
            + 0.076 * listen
            + 0.139 * sniff
            + 0.041 * trot
            + 0.023 * bound
            - 0.121 * wind
            + 0.519 * dip
            + 0.678 * thrust
            + 0.214 * recover
            - 0.256 * recoil
            + 0.407 * duck
            - 0.139 * raise_head
            + 0.031 * quaver
            + 0.436 * kneel
            + 0.113 * sink
            + 0.084 * sigh,
        )
        @ Q(
            Z,
            -0.218 * listen
            + 0.119 * sniff
            - 0.037 * trot
            - 0.097 * dip
            - 0.056 * thrust
            + 0.176 * recoil
            - 0.171 * duck
            + 0.097 * bay
            + 0.248 * sink,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.028 * breath
            - 0.159 * listen
            + 0.174 * sniff
            + 0.069 * trot
            - 0.132 * wind
            + 0.271 * dip
            + 0.198 * thrust
            + 0.121 * snap
            + 0.22 * recover
            - 0.117 * recoil
            + 0.286 * duck
            - 0.168 * raise_head
            - 0.073 * bay
            + 0.019 * quaver
            + 0.23 * kneel
            + 0.126 * sink,
        )
        @ Q(
            Z,
            -0.176 * listen
            + 0.117 * sniff
            + 0.076 * dip
            + 0.092 * recover
            + 0.176 * recoil
            - 0.146 * duck
            + 0.094 * bay
            + 0.174 * sink,
        )
        @ Q(
            Y,
            0.164 * listen
            + 0.041 * trot
            + 0.063 * dip
            - 0.117 * thrust
            + 0.274 * recoil
            - 0.117 * duck
            - 0.122 * bay
            + 0.163 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.041
            + 0.031 * breath
            + 0.071 * listen
            - 0.029 * sniff
            + 0.064 * trot * trot
            + 0.139 * wind
            + 0.083 * dip
            + 0.283 * thrust
            - 0.261 * snap
            + 0.121 * recover
            + 0.211 * recoil
            + 0.062 * duck
            + 0.357 * bay
            + 0.041 * quaver
            - 0.034 * kneel,
        ),
    )
    for i, label in enumerate(("Tail", "Brush", "Tip")):
        delay = i * 0.569
        sway = sin(2 * p - delay) * idle + sin(p - delay) * run
        wag = sin(3 * p - delay) * bay
        key(
            label,
            Q(
                X,
                0.086 * sway
                + 0.081 * listen
                + 0.151 * dip
                + 0.289 * surge
                - 0.161 * recover
                + 0.126 * bound
                - 0.116 * recoil
                + 0.192 * raise_head
                + 0.246 * sink,
            )
            @ Q(
                Y,
                0.223 * sway
                - 0.196 * dip
                + 0.177 * thrust
                + 0.171 * recover
                + 0.314 * recoil
                + 0.291 * wag
                - 0.327 * sink,
            ),
        )
    for s in sides:
        k = f".{s}"
        twitch = beat(
            "Idle",
            0.354 + 0.07 * s,
            0.391 + 0.07 * s,
            0.409 + 0.07 * s,
            0.502 + 0.07 * s,
        )
        key(
            "Eye" + k,
            Q(
                Z,
                -0.199 * listen
                + 0.106 * sniff
                + 0.082 * dip
                - 0.141 * thrust
                + 0.193 * recoil
                - 0.081 * bay
                + 0.118 * sink,
            ),
        )
        key(
            "Ear" + k,
            Q(
                X,
                0.109 * breath
                + 0.223 * trot
                + 0.311 * twitch
                + 0.261 * listen
                + 0.284 * dip
                + 0.313 * thrust
                - 0.112 * recover
                + 0.168 * bound
                + 0.291 * recoil
                - 0.119 * duck
                + 0.259 * bay
                - 0.124 * sink,
            )
            @ Q(
                Y,
                s
                * (
                    0.157 * twitch
                    + 0.191 * listen
                    + 0.211 * dip
                    + 0.131 * recoil
                    - 0.114 * bay
                    + 0.172 * sink
                ),
            ),
        )
        key(
            "Fringe" + k,
            Q(
                X,
                0.083 * breath
                + 0.081 * trot
                + 0.062 * listen
                - 0.094 * dip
                + 0.097 * thrust
                + 0.066 * bound
                + 0.167 * recoil
                - 0.116 * bay
                + 0.073 * sink,
            ),
        )
    for tag, (s, i, n, radius) in tubes.items():
        cue = [7, 13, 18, 22][i]
        note = rush(cue - 2, cue, cue + 4, cue + 8)
        hiss = rush(cue - 4, cue, 28, 38)
        sing = beat(
            "Victory",
            0.21 + i * 0.036,
            0.265 + i * 0.036,
            0.575 + i * 0.027,
            0.641 + i * 0.018,
        )
        key(
            tag,
            Q(
                Y,
                -s
                * (
                    0.024 * breath
                    + 0.022 * trot
                    + 0.038 * wind
                    + 0.056 * hiss
                    + 0.039 * note
                    + 0.014 * bound
                    - 0.026 * recoil
                    + 0.063 * sing
                    + 0.012 * quaver
                    - 0.025 * sink
                ),
            ),
            X * s * (0.006 * breath + 0.008 * trot + 0.011 * hiss + 0.009 * sing),
        )
        key(
            "Reed." + tag,
            Q(),
            n * radius * (0.344 * note + 0.343 * sing + 0.018 * breath),
        )
    # Paw trajectories are in stage space. The hock pitches relative to the
    # planted pads before solving thigh and shin against the resulting target.
    for label, (a, e, w, foot, s, f) in legs.items():
        phase = p + (pi if s * f < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * run
        advance = lift = 0
        if name == "Attack":
            for i in range(3):
                start = 11 + 8 * i + (4 if s * f < 0 else 0)
                end = 46 + 10 * i + (5 if s * f > 0 else 0)
                q1 = smooth((frame - start) / 4)
                q2 = smooth((frame - end) / 5)
                advance += 1.279 / 3 * (q1 - q2)
                lift += sin(pi * q1) + sin(pi * q2)
        target = foot + V(
            (
                s * 0.017 * stride,
                0.179 * cos(phase) * run - advance,
                0.123 * stride + 0.136 * lift,
            )
        )
        start = root + shift + spin @ (a - root)
        distal = foot - w
        bend_angle = (
            (0.401 if f < 0 else 0.289) * (stride + lift)
            + 0.49 * (target.y - start.y - (foot - a).y)
            + (0.354 if f < 0 else 0.291) * sink
        )
        hock = Q(X, bend_angle)
        goal = target - hock @ distal
        axis = goal - start
        u = e - a
        v = w - e
        unit = axis.normalized()
        slide = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        bias = V((s * (0.128 + 0.46 * sink), -f, 0.086))
        normal = (bias - unit * unit.dot(bias)).normalized()
        along = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = unit * along + normal * max(0, u.length_squared - along * along) ** 0.5
        top = u.rotation_difference(bend)
        low = v.rotation_difference(axis - bend)
        key(label, spin.inverted() @ top, spin.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ low)
        key(label + ".Hock", low.inverted() @ hock)
        key(label + ".Foot", hock.inverted() @ Q(X, 0.291 * stride + 0.316 * lift))


bake(rig, tuple(counts.values()), pose)
