"""Mudbell Toad. Run on the restored Enemy stage in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material
from measured import paint, uv

src = Path(bpy.data.filepath)
rig = bpy.data.objects["Mudbell Toad"]
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 61524
rng = random.Random(1177)
b = portrait(rig)
front = paint("Mud marbling", src.parent / "march-concepts/mudbell_toad.webp")
back = paint("Silt skin", src.parent / "march-back-paintings/mudbell_toad-rear.webp")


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
    shader.inputs["Roughness"].default_value = 0.572
    shader.inputs["Specular IOR Level"].default_value = 0.247
metal = material("Oxidised bell", (0.182, 0.077, 0.026))
metal.roughness = 0.42
metal.metallic = 0.566
rim = material("Old gold", (0.352, 0.171, 0.054))
rim.metallic = 0.486
rim.roughness = 0.332
silt = material("Speckle", (0.133, 0.069, 0.034))
gland = material("Peat", (0.048, 0.026, 0.013))
gland.roughness = 0.441
lip = material("Lip", (0.196, 0.107, 0.057))
vein = material("Vessel", (0.129, 0.057, 0.047))
scar = material("Keloid", (0.227, 0.094, 0.072))
iris = material("Marsh gold", (0.363, 0.106, 0.019))
iris.roughness = 0.203
ochre = material("Ochre", (0.651, 0.268, 0.031))
ochre.roughness = 0.237
ink.roughness = 0.164
glint.use_nodes = True
p = glint.node_tree.nodes.get("Principled BSDF")
p.inputs["Emission Color"].default_value = (0.97, 0.966, 1, 1)
p.inputs["Emission Strength"].default_value = 0.833
foam = material("Water crest", (0.431, 0.667, 0.658))
foam.roughness = 0.18
foam.metallic = 0.342
foam.use_nodes = True
p = foam.node_tree.nodes.get("Principled BSDF")
p.inputs["Emission Color"].default_value = (0.137, 0.351, 0.348, 1)
p.inputs["Emission Strength"].default_value = 0.44
water = material("Marsh water", (0.074, 0.158, 0.172))
water.use_nodes = True
water.surface_render_method = "BLENDED"
p = water.node_tree.nodes.get("Principled BSDF")
p.inputs["Alpha"].default_value = 0.543
p.inputs["Roughness"].default_value = 0.154


def rod(p, q, r, m, n=6):
    tube(lambda t: p.lerp(q, t), r, m, n)


def lathe(p, d, rows, m, n=12):
    d = d.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def fn(u, v):
        z, r = section(rows, v)
        return p + d * z + r * (x * cos(u * tau) + y * sin(u * tau))

    b.grid("Relief", fn, n, len(rows) * 2, m)


root = V((0, 0.083, 0.459))
neck = V((0, -0.031, 0.761))
head = V((0, -0.184, 0.854))
pouch = V((0, -0.389, 0.591))
drop = V((0, 0, -0.461))
sides = (-1, 1)
eyes = {}
legs = {}
rings = V((0, -0.547, 0.014))
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Tail"].name = "Sacrum"


def joint(name, p, q, parent=None):
    j = bones.get(name) or bones.new(name)
    j.head = p
    j.tail = q
    j.use_connect = False
    if parent:
        j.parent = bones[parent]


joint("Root", root, root + Z * 0.115)
joint("Sacrum", V((0, 0.257, 0.392)), V((0, 0.516, 0.251)), "Root")
joint("Neck", neck, head, "Root")
joint("Head", head, head - Y * 0.247 + Z * 0.093, "Neck")
joint("Throat", pouch, pouch + Y * 0.161, "Root")
joint("Clapper", pouch - Z * 0.368, pouch + drop, "Throat")
for j in range(3):
    joint(f"Ripple.{j}", rings, rings + Y * 0.086)
for s in sides:
    k = f".{s}"
    eyes[s] = V((s * 0.181, -0.393, 1.037))
    joint("Lid" + k, eyes[s], eyes[s] + X * s * 0.059, "Head")
    joint("Iris" + k, eyes[s], eyes[s] - Y * 0.058, "Head")
    for fore in (True, False):
        label = ("Fore" if fore else "Hind") + k
        if fore:
            a = V((s * 0.267, -0.122, 0.548))
            e = V((s * 0.538, -0.091, 0.318))
            w = V((s * 0.507, -0.399, 0.074))
            h = w + V((s * 0.029, -0.119, -0.017))
        else:
            a = V((s * 0.237, 0.367, 0.419))
            e = V((s * 0.528, 0.119, 0.308))
            w = V((s * 0.423, 0.588, 0.119))
            h = w + V((s * 0.211, -0.017, -0.043))
        joint(label, a, e, "Root")
        joint(label + ".Lower", e, w, label)
        joint(label + ".Foot", w, h, label + ".Lower")
        legs[label] = (a, e, w, h, s, fore)
bpy.ops.object.mode_set(mode="OBJECT")


# Raised granular skin, warty parotoid crests and a ridge over the spine.
def nub(p, r, mat=None):
    if mat is None:
        mat = rng.choice([dark, gland, silt, horn])
    orb(p, (r, r * 0.93, r * 0.812), mat, 8 if r < 0.016 else 10)


def wart(p, n, r):
    d = n.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def dome(u, v):
        a = tau * u
        w = r * (0.081 + 0.941 * cos(pi * v * 0.5)) * (1 + 0.073 * sin(a * 4 + 2 * v))
        return p + (x * cos(a) + y * sin(a)) * w + d * r * 0.613 * v

    cloth(
        "Gland", dome, 12, 5, back, lambda u, v: (265 + 12 * sin(u * tau), 164 + 23 * v)
    )
    nub(p + d * r * 0.617, r * 0.18, gland)


def bell(p, n, r, clapper=True):
    d = n.normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    # Oxidised lips turn back into a dark concave casting.
    def throat(u, v):
        h, w = section(
            [
                (-0.4, 0.12),
                (-0.21, 0.492),
                (0.064, 0.726),
                (0.64, 0.817),
                (1.028, 0.938),
                (1.221, 1.117),
                (1.317, 1.076),
                (1.302, 0.926),
            ],
            v,
        )
        return p + r * (d * h + w * (x * cos(tau * u) + y * sin(tau * u)))

    cloth(
        "Bell wart",
        throat,
        17,
        10,
        front,
        lambda u, v: (442 + 9 * sin(u * tau), 248 + 21 * v),
    )
    lathe(p, d, [(0.84 * r, 0), (1.06 * r, 0.74 * r), (1.296 * r, 0.947 * r)], dark, 14)
    ring(p + d * 1.249 * r, x * r * 1.085, y * r * 1.085, r * 0.067, rim, 17)
    if clapper:
        rod(p + d * r * 0.934, p + d * r * 2.017, 0.093 * r, metal)
        orb(p + d * r * 2.017, (r * 0.177,) * 3, rim, 9)


b.bone = "Root"
rows = [
    (-0.342, 0.614, 0, 0),
    (-0.294, 0.611, 0.281, 0.198),
    (-0.173, 0.578, 0.369, 0.337),
    (-0.014, 0.539, 0.402, 0.421),
    (0.159, 0.487, 0.437, 0.441),
    (0.346, 0.397, 0.416, 0.352),
    (0.487, 0.356, 0.361, 0.297),
    (0.622, 0.316, 0.244, 0.219),
    (0.677, 0.314, 0, 0),
]


def barrel(u, v):
    p = shaped(rows, u, v)
    a = tau * u
    n = V((sin(a), 0, cos(a)))
    scallop = (
        0.009 * sin(a * 17 - v * 6)
        + 0.005 * cos(a * 31 + v * 18)
        + 0.003 * sin(v * 43 + a * 24)
    )
    return p + n * scallop * sin(pi * v)


body = cloth(
    "Dorsum",
    barrel,
    82,
    47,
    back,
    lambda u, v: (316 + 97 * sin(tau * u), 114 + 358 * v - 21 * cos(u * tau)),
)
for i in range(235):
    u = i * 0.618033 % 1
    v = rng.uniform(0.19, 0.894)
    n = V((sin(tau * u), 0, cos(tau * u)))
    p = barrel(u, v)
    if n.z > -0.1 and i % 4 == 0:
        wart(p, n, rng.uniform(0.022, 0.044))
    elif n.z > -0.71:
        nub(p, rng.uniform(0.006, 0.022))
for i in range(11):
    t = 0.321 + 0.052 * i
    p = barrel(0, t)
    wart(p, Z + Y * t, 0.045 - 0.013 * t)
for s in sides:
    for j in range(4):

        def cord(t):
            u = 0.04 + 0.057 * j + 0.012 * sin(12 * t + 4 * j)
            return barrel(s * u, 0.213 + 0.689 * t)

        tube(cord, lambda t: 0.005 + 0.007 * sin(pi * t), gland, 34)
        for i in range(6):
            t = 0.12 + 0.139 * i + 0.031 * sin(j * 5)
            p = cord(t)
            if i in (2, 4) and j < 3:
                d = V((s * (0.23 + 0.22 * j), 0.464, -0.682))
                bell(
                    p + V((0.026 * s, 0.026, 0.031)), d, 0.037 + 0.007 * sin(i * 7 + j)
                )
            else:
                nub(p, 0.017 + (0.011 if i % 2 else 0))
b.bone = "Sacrum"


def haunch(u, v):
    return V((0, 0.562, 0.296)) + V(
        (
            0.185 * cos(tau * u) * sin(v * pi),
            0.129 * sin(tau * u) * sin(v * pi),
            0.191 * cos(v * pi),
        )
    )


cloth(
    "Tail fold",
    haunch,
    33,
    23,
    back,
    lambda u, v: (319 + 39 * cos(tau * u), 319 + 141 * v),
)
tube(lambda t: haunch(0.25, 0.146 + t * 0.749), 0.0091, silt, 25)
for s in sides:
    for j in range(3):
        tube(
            lambda t: barrel(s * (0.276 + 0.017 * j), 0.694 + 0.241 * t),
            0.0071,
            silt,
            12,
        )
b.bone = "Neck"
orb(neck, (0.271, 0.226, 0.129), gland, 26)
# Flexible gular sac with branching capillaries. Keep the lowest clapper
# on its own pendulum so its contact can be solved exactly.
b.bone = "Throat"


def sac(u, v):
    a = tau * u
    r = sin(pi * v) * (1 + 0.006 * sin(23 * a + 4 * v) + 0.006 * cos(24 * v + 6 * a))
    return pouch + V(
        (
            0.344 * sin(a) * r,
            -0.36 * cos(a) * r,
            0.341 * cos(pi * v) - 0.068 * max(0, cos(pi * v)) ** 2,
        )
    )


cloth(
    "Vocal sac",
    sac,
    81,
    53,
    front,
    lambda u, v: (
        409 + 16 * sin(tau * u) + 7 * cos(11 * v + tau * u),
        239 - 48 * cos(pi * v) + 14 * sin(3 * tau * u),
    ),
)
for j in range(19):
    a = j / 19

    def track(t):
        return a + 0.019 * sin(t * 12 + j) + 0.003 * sin(53 * t + j * 4)

    tube(lambda t: sac(track(t), t), 0.00154, vein, 36)
    for i in range(4):
        t = 0.274 + i * 0.151 + 0.053 * sin(j + i * 7)
        d = 0.032 if i % 2 else -0.026
        tube(
            lambda f: sac(track(t) + d * f, t + 0.076 * f + 0.009 * sin(f * 7)),
            lambda f: 0.0017 * (1 - f) + 0.00036,
            silt,
            10,
        )
for i in range(96):
    p = sac(0.618033 * i % 1, 0.194 + 0.603 * rng.random())
    nub(p, rng.uniform(0.002, 0.007), silt if i % 3 else horn)
for j in range(4):
    for i in range(5):
        a = (i - 2) * 0.093 + 0.05 * (j % 2)
        p = sac(a, 0.28 + 0.145 * j + 0.017 * sin(i))
        n = (p - pouch).normalized()
        bell(p + n * 0.025, n * 0.388 - Z * 0.921, 0.025 + 0.018 * rng.random())
bell(pouch - Z * 0.352, -Z, 0.051, False)
b.bone = "Clapper"
rod(pouch - Z * 0.379, pouch + drop, 0.0057, metal)
orb(pouch + drop, (0.012,) * 3, rim, 12)
# Curved lip rims meet high in front, falling away toward the ear.
b.bone = "Head"
skull = [
    (-0.599, 0.959, 0, 0),
    (-0.566, 0.959, 0.176, 0.077),
    (-0.484, 0.952, 0.249, 0.108),
    (-0.393, 0.936, 0.302, 0.119),
    (-0.274, 0.923, 0.326, 0.133),
    (-0.167, 0.886, 0.297, 0.112),
    (-0.077, 0.857, 0.233, 0.087),
    (0.034, 0.809, 0, 0),
]


def crown(u, v):
    a = tau * u
    p = shaped(skull, u, v)
    p.z -= 0.101 * sin(a) ** 2 * sin(pi * v)
    p.z += 0.009 * cos(9 * a) * sin(pi * v)
    return p


cloth(
    "Head",
    crown,
    69,
    31,
    front,
    lambda u, v: (307 + 23 * sin(u * tau), 149 - 43 * v - 9 * cos(u * tau)),
)


def mouth(t):
    x = 2 * t - 1
    return V(
        (
            x * 0.314,
            -0.596 + 0.296 * x * x - 0.057 * sin(pi * abs(x)) ** 2,
            0.949 - 0.168 * x * x + 0.009 * cos(4 * x),
        )
    )


tube(lambda t: mouth(t) - Y * 0.017, lambda t: 0.006 + 0.004 * sin(pi * t), ink, 61)
tube(
    lambda t: mouth(t) + Z * 0.019 - Y * 0.007,
    lambda t: 0.016 + 0.004 * sin(t * pi),
    horn,
    62,
)
tube(
    lambda t: mouth(t) - Z * 0.022 - Y * 0.004,
    lambda t: 0.016 + 0.009 * sin(pi * t),
    lip,
    62,
)


def lipface(u, v):
    p = mouth(u)
    x = 2 * u - 1
    return p + V(
        (
            0.011 * x * sin(pi * v),
            0.146 * v - 0.009 * sin(pi * v),
            0.012 + 0.074 * v + 0.019 * sin(pi * v),
        )
    )


cloth(
    "Muzzle",
    lipface,
    66,
    13,
    front,
    lambda u, v: (390 + 49 * (2 * u - 1), 124 - 19 * v),
)


def chin(u, v):
    p = mouth(u)
    return p + V(
        (0.008 * (2 * u - 1) * sin(pi * v), 0.024 + 0.126 * v * v, -0.028 - 0.117 * v)
    )


cloth("Jowl", chin, 48, 12, front, lambda u, v: (411 + 22 * (u - 0.5), 147 + 51 * v))
for s in sides:
    k = f".{s}"
    b.bone = "Head"
    p = V((s * 0.087, -0.547, 1.031))
    n = V((s * 0.192, -0.658, 0.725)).normalized()
    x = Z.cross(n).normalized()
    z = n.cross(x)
    orb(p, (0.029, 0.021, 0.012), gland, 15, (x, z, n))
    ring(p + n * 0.009, x * 0.023, z * 0.016, 0.0042, horn, 17)
    orb(p + n * 0.01, (0.016, 0.009, 0.006), ink, 11, (x, z, n))
    p = V((s * 0.298, -0.263, 0.896))

    def tympanum(u, v):
        return p + V(
            (
                s * 0.027 * sin(tau * u) * sin(v * pi),
                0.091 * cos(tau * u) * sin(v * pi),
                0.078 * cos(pi * v),
            )
        )

    cloth(
        "Tympanum",
        tympanum,
        23,
        12,
        front,
        lambda u, v: (315 + 11 * cos(tau * u), 146 + 44 * v),
    )
    ring(p + X * 0.015 * s, Y * 0.071, Z * 0.062, 0.0052, gland, 27)
    for i in range(32):
        u = rng.uniform(0.096, 0.289) * s
        v = rng.uniform(0.351, 0.77)
        nub(crown(u, v), rng.uniform(0.007, 0.017))
    tube(
        lambda t: V(
            (
                s * (0.208 + 0.098 * sin(pi * t)),
                0.013 - 0.421 * t,
                0.866 + 0.063 * t + 0.044 * sin(t * 4),
            )
        ),
        0.018,
        gland,
        26,
    )
    n = V((s * 0.501, -0.819, 0.262)).normalized()
    x = Z.cross(n).normalized()
    z = n.cross(x)
    axes = x, z, n
    c = eyes[s]

    def hood(u, v):
        a = tau * u
        r = sin(pi * v)
        return (
            c
            + n * (0.113 * cos(pi * v) - 0.039)
            + r * (x * 0.109 * sin(a) + z * 0.119 * cos(a))
        )

    cloth(
        "Raised orbit",
        hood,
        36,
        19,
        front,
        lambda u, v: (274 + 17 * sin(u * tau), 147 + 54 * v - 22 * cos(u * tau)),
    )
    ring(c + n * 0.053, x * 0.079, z * 0.078, 0.0131, gland)
    ring(c + n * 0.062, x * 0.072, z * 0.07, 0.0058, horn)
    for i in range(11):
        a = (i - 5) * 0.281
        nub(c + n * 0.039 + x * 0.084 * sin(a) + z * 0.096 * cos(a), 0.011)
    for i in range(10):
        a = i * tau / 10
        wart(
            c + n * 0.011 + z * 0.106 * cos(a) + x * 0.097 * sin(a),
            x * sin(a) + z * cos(a),
            0.012 + 0.007 * sin(i * 3) ** 2,
        )
    b.bone = "Iris" + k
    orb(c + n * 0.045, (0.072, 0.07, 0.047), ink, 26, axes)
    orb(c + n * 0.06, (0.066, 0.065, 0.037), iris, 28, axes)
    for i in range(42):
        a = tau * i / 42
        d = x * cos(a) + z * sin(a)

        def stripe(t):
            r = 0.023 + 0.039 * t
            return c + d * r + n * (0.061 + 0.037 * max(0, 1 - (r / 0.066) ** 2) ** 0.5)

        tube(
            stripe,
            lambda t: 0.00039 + 0.00184 * sin(pi * t),
            ochre if i % 3 else gland,
            6,
        )
    orb(c + n * 0.094, (0.052, 0.019, 0.012), ink, 29, axes)
    for side in sides:
        tube(
            lambda t: c
            + n * 0.098
            + x * ((t - 0.5) * 0.099)
            + z * (side * 0.022 * sin(pi * t)),
            0.0013,
            ochre,
            15,
        )
    orb(c + n * 0.105 + z * 0.014 - x * 0.014, (0.006, 0.006, 0.002), glint, 10, axes)
    orb(c + n * 0.107 + z * 0.008 + x * 0.014, (0.0028, 0.0028, 0.0019), glint, 9, axes)
    b.bone = "Lid" + k

    def lid(u, v):
        a = (u - 0.5) * pi
        t = 0.704 + 0.899 * v
        return (
            c
            + n * (0.044 + 0.074 * cos(t) * cos(a))
            + x * 0.083 * sin(a)
            + z * 0.094 * sin(t) * cos(a)
        )

    cloth("Blink", lid, 28, 12, front, lambda u, v: (275 + 42 * u, 138 - 11 * v))
    tube(lambda t: lid(t, 0), 0.0042, gland, 19)
# Fore and hind limbs have distinct mass distributions. The two rear
# thighs fold well outside the spine, leaving their seams readable.
for label, (a, e, w, h, s, fore) in legs.items():

    def widths(j):
        return (
            ((0.119, 0.101, 0.114), (0.112, 0.062, 0.104), (0.063, 0.041, 0.047))[j]
            if fore
            else ((0.181, 0.134, 0.189), (0.146, 0.103, 0.152), (0.098, 0.053, 0.071))[
                j
            ]
        )

    for j, (p, q) in enumerate(((a, e), (e, w), (w, h))):
        b.bone = label + ("", ".Lower", ".Foot")[j]
        along = (q - p).normalized()
        x = Z.cross(along).normalized()
        y = along.cross(x)
        r0, r1, middle = widths(j)

        def leg(u, v):
            a = tau * u
            r = r0 + (r1 - r0) * v + (middle - (r1 + r0) * 0.5) * sin(pi * v)
            r *= 1 + 0.029 * sin(13 * a + 5 * v) + 0.012 * sin(4 * a + 21 * v)
            b = V((s * 0.013, 0, 0.017)) * sin(pi * v)
            return p.lerp(q, v) + b + r * (x * cos(a) + y * 0.94 * sin(a))

        def knee(u, v):
            t = pi * v
            return q + r1 * (
                sin(t) * (X * cos(tau * u) + Y * sin(tau * u)) + Z * cos(t)
            )

        cloth(
            "Muscle",
            leg,
            29,
            17,
            back,
            lambda u, v: (
                163 + 34 * sin(tau * u) + 2 * j,
                379 + 95 * v - 11 * j - 12 * cos(tau * u),
            ),
        )
        cloth(
            "Joint",
            knee,
            22,
            11,
            front,
            lambda u, v: (207 + 24 * sin(tau * u), 338 + 52 * v),
        )
        for i in range(15 if j < 2 else 5):
            u = 0.618033 * i % 1
            v = 0.13 + 0.739 * rng.random()
            c = leg(u, v)
            d = (c - p.lerp(q, v)).normalized()
            if c.z > 0.089:
                if i % 8 == 0:
                    wart(c, d, 0.18 * r0)
                else:
                    nub(c, rng.uniform(0.032, 0.132) * r0)
        if not fore and not j and s < 0:
            # A long healed mark crosses one hind thigh in the rear painting.
            tube(
                lambda t: leg(
                    0.639 + 0.112 * t + 0.009 * sin(17 * t), 0.109 + 0.66 * t
                ),
                0.009,
                vein,
            )
            tube(
                lambda t: leg(
                    0.647 + 0.112 * t + 0.009 * sin(17 * t), 0.109 + 0.66 * t
                ),
                0.007,
                scar,
            )
    b.bone = label + ".Foot"
    toes = []
    for j in range(4 if fore else 5):
        u = j / 3 if fore else j / 4
        a = (-0.968 + 1.926 * u) if fore else (-0.46 + 1.931 * u)
        d = V((s * sin(a), -cos(a), 0))
        l = (0.128 if fore else 0.139) + 0.074 * sin(pi * u)

        def toe(t, d=d, l=l, j=j):
            p = h - Z * (h.z - 0.045)
            return (
                p
                + d * l * t
                + V(
                    (
                        s * 0.012 * sin(2 * pi * t + j) * t,
                        0.017 * sin(pi * t),
                        -0.029 * t + 0.003 * sin(pi * t * 2),
                    )
                )
            )

        toes.append(toe)
        tube(toe, lambda t: 0.026 - 0.014 * t + 0.0026 * sin(17 * t), gland, 21)
        for k in range(4):
            t = 0.164 + 0.21 * k
            orb(
                toe(t),
                (0.026 - 0.01 * t, 0.022 - 0.007 * t, 0.023 - 0.008 * t),
                silt,
                10,
            )
        orb(toe(1), (0.018, 0.021, 0.0158), horn, 12)
        tube(lambda t: toe(t) + Z * (0.023 - 0.012 * t), 0.0028, lip, 11)
    for d1, d2 in zip(toes, toes[1:]):

        def web(u, v):
            extent = v * (0.62 - 0.224 * sin(pi * u))
            return d1(extent).lerp(d2(extent), u) - Z * 0.008

        cloth("Web", web, 9, 8, back, lambda u, v: (531 + 24 * u, 521 + 18 * v))
# Three broken concentric waves. The crests keep their position in the
# world when the throat lifts away from the water.
for j in range(3):
    b.bone = f"Ripple.{j}"
    for i in range(11):
        a = (i + j * 0.343) / 11
        span = (0.61 + 0.31 * rng.random()) / 11

        def wave(t):
            b = (a + t * span) * tau
            return (
                rings
                + 0.01 * (X * cos(b) + Y * sin(b)) * (1 + 0.012 * sin(14 * b + j))
                + 0.001 * Z * sin(12 * b)
            )

        tube(wave, lambda t: 0.00009 + 0.000121 * sin(t * pi), water, 12)
        tube(lambda t: wave(0.071 + 0.783 * t) + Z * 0.00017, 0.000053, foam, 8)
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "MESH" and obj.find_armature() == rig:
        obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body.name = "Chiming glands"
counts = dict(Idle=96, Move=32, Attack=74, Hit=18, Victory=72, Yield=54)


def pose(name, t, p, key, beat):
    frame = round(t * counts[name])

    def atk(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    idle = name == "Idle"
    walk = name == "Move"
    inhale = sin(p) * idle
    step = sin(p) * walk
    gulp = atk(0, 5, 7, 14)
    swell = atk(6, 29, 35, 48)
    impact = atk(26, 34, 34, 40)
    shock = atk(34, 38, 40, 49)
    quake = sin((frame - 34) * 1.663) * atk(34, 37, 41, 55)
    recover = atk(42, 51, 55, 71)
    hit = beat("Hit", 0, 0.171, 0.203, 0.653)
    recoil = beat("Hit", 0.172, 0.466, 0.594, 1)
    rise = beat("Victory", 0, 0.426)
    song = sin(3 * p) * beat("Victory", 0.132, 0.423, 0.841, 0.977)
    rest = beat("Yield", 0.048, 0.721)
    sink = beat("Yield", 0.263, 0.918)
    shift = V(
        (
            0.009 * inhale
            + 0.047 * step
            + 0.011 * gulp
            - 0.018 * swell
            + 0.012 * quake
            + 0.033 * hit
            - 0.027 * recoil
            - 0.044 * rise
            + 0.026 * rest,
            -0.008 * inhale
            - 0.021 * step**2
            + 0.038 * gulp
            - 0.074 * swell
            + 0.056 * shock
            + 0.017 * recover
            + 0.044 * hit
            + 0.031 * rise
            - 0.041 * rest,
            0.011 * inhale
            + 0.031 * step**2
            + 0.019 * gulp
            + 0.043 * swell
            - 0.046 * impact
            + 0.017 * shock
            + 0.009 * quake
            - 0.018 * recoil
            + 0.046 * rise
            - 0.014 * rest,
        )
    )
    pitch = (
        0.015 * inhale
        + 0.042 * step**2
        - 0.053 * gulp
        - 0.108 * swell
        + 0.038 * impact
        - 0.059 * shock
        - 0.017 * recover
        - 0.062 * hit
        + 0.053 * recoil
        - 0.086 * rise
        + 0.038 * song
        + 0.056 * rest
    )
    spin = (
        Q(
            Z,
            0.021 * inhale
            + 0.148 * step
            + 0.067 * gulp
            - 0.039 * swell
            + 0.017 * quake
            + 0.148 * hit
            - 0.076 * recoil
            + 0.098 * rise
            - 0.133 * rest,
        )
        @ Q(X, pitch)
        @ Q(Y, 0.059 * step + 0.061 * hit + 0.036 * rise - 0.057 * rest)
    )
    key("Root", spin, shift)
    key(
        "Sacrum",
        Q(
            X,
            0.022 * inhale
            + 0.051 * step
            + 0.077 * swell
            + 0.085 * hit
            + 0.09 * rise
            + 0.118 * rest,
        ),
    )
    key(
        "Neck",
        Q(
            X,
            -0.031 * inhale
            + 0.025 * step
            - 0.089 * gulp
            - 0.152 * swell
            + 0.049 * impact
            + 0.031 * quake
            + 0.132 * hit
            - 0.147 * rise
            + 0.119 * rest,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.156 * inhale
            - 0.137 * step
            + 0.074 * gulp
            + 0.026 * quake
            - 0.224 * hit
            + 0.149 * rise
            - 0.175 * rest,
        )
        @ Q(
            X,
            -0.037 * inhale
            + 0.044 * step
            + 0.103 * gulp
            - 0.071 * swell
            + 0.091 * impact
            + 0.131 * shock
            - 0.042 * quake
            - 0.149 * hit
            + 0.235 * recoil
            - 0.079 * rise
            - 0.068 * song
            + 0.184 * sink,
        ),
    )
    # Keep the throat upright during inflation. Solve the center from the
    # lowest moving clapper so it first touches the water at frame 34.
    size = (
        1
        + 0.057 * inhale
        + 0.021 * step
        - 0.074 * gulp
        + 0.243 * swell
        + 0.033 * impact
        - 0.118 * shock
        + 0.019 * quake
        - 0.082 * recover
        - 0.149 * hit
        + 0.089 * rise
        + 0.095 * song
        - 0.163 * rest
    )
    swing = Q(
        X,
        0.07 * inhale
        + 0.193 * step
        - 0.181 * gulp
        + 0.083 * swell
        - 0.083 * impact
        + 0.34 * shock
        + 0.129 * quake
        - 0.374 * hit
        + 0.24 * song
        + 0.117 * rest,
    )
    offset = -Z * 0.368 + swing @ (-Z * 0.093)
    slack = (
        0.118
        + 0.023 * inhale
        + 0.024 * step**2
        + 0.058 * gulp
        - 0.068 * swell
        - 0.05 * impact
        + 0.131 * shock
        + 0.059 * recover
        + 0.042 * hit
        + 0.088 * rise
        - 0.031 * song
        + 0.009 * rest
    )
    center = V(
        (
            shift.x - 0.03 * step,
            -0.389 + shift.y - 0.084 * swell + 0.024 * quake - 0.016 * rise,
            slack + (0.012 - offset.z) * size,
        )
    )
    key(
        "Throat",
        spin.inverted(),
        spin.inverted() @ (center - root - shift) + root - pouch,
    )
    key("Clapper", swing)
    control = rig.pose.bones["Throat"]
    control.scale = V((size,) * 3)
    control.keyframe_insert("scale", frame=frame)
    for j in range(3):
        label = f"Ripple.{j}"
        x = (
            min(1, max(0, (frame - 34 - 2 * j) / (13 + 2 * j)))
            if name == "Attack"
            else 0
        )
        active = atk(34 + 2 * j, 36 + 2 * j, 45 + 4 * j, 47 + 4 * j)
        radius = 1.662 * (1 - (1 - x) ** 1.63)
        # Hide the concentric arcs under the toe line when the wave dies.
        key(label, Q(Z, x * (0.139 + 0.063 * j)), V((-0.018, 0, -0.012 * (1 - active))))
        control = rig.pose.bones[label]
        control.scale = V((max(0.0001, radius * 100),) * 2 + (1 + 9 * active,))
        if not active:
            control.scale = V((0.0001,) * 3)
        control.keyframe_insert("scale", frame=frame)
    for s in sides:
        k = f".{s}"
        blink = (
            beat("Idle", 0.414, 0.449, 0.468, 0.517)
            + beat("Move", 0.237, 0.307, 0.341, 0.407)
            + atk(30, 34, 36, 41)
            + hit
            + beat("Victory", 0.636, 0.679, 0.701, 0.758)
            + sink
        )
        n = V((s * 0.501, -0.819, 0.262)).normalized()
        key("Lid" + k, Q(Z.cross(n).normalized(), blink * 1.078))
        key(
            "Iris" + k,
            Q(
                Z,
                0.146 * inhale
                - 0.088 * step
                + 0.188 * gulp
                - 0.218 * hit
                + 0.091 * rise,
            )
            @ Q(X, 0.081 * inhale + 0.174 * swell + 0.133 * rest),
        )
    for label, (a, e, w, h, s, fore) in legs.items():
        phase = (
            p + (0.17 if fore else -0.23) + (pi if s * (1 if fore else -1) < 0 else 0)
        )
        stride = max(0, sin(phase)) ** 2 * walk
        target = w + V((s * 0.019 * stride, 0.123 * cos(phase) * walk, 0.096 * stride))
        start = root + shift + spin @ (a - root)
        u = e - a
        v = w - e
        axis = target - start
        unit = axis.normalized()
        slip = unit * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slip
        bias = V((s * 0.58, 0.779, 0.053)) if fore else V((s * 0.41, -0.781, 0.13))
        normal = (bias - unit * unit.dot(bias)).normalized()
        along = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        bend = unit * along + normal * max(0, u.length_squared - along * along) ** 0.5
        upper = u.rotation_difference(bend)
        lower = v.rotation_difference(axis - bend)
        key(label, spin.inverted() @ upper, spin.inverted() @ slip)
        key(label + ".Lower", upper.inverted() @ lower)
        key(label + ".Foot", lower.inverted() @ Q(X, 0.171 * stride))


bake(rig, tuple(counts.values()), pose)
