"""Paten Tortoise · Cera Loom's reliquary, Anchored Quarantine.
blender -t 1 -b -P patentortoise.py -- paten-tortoise.glb /tmp/paten_tortoise/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
src, destination = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert src.resolve() != destination.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
import harbor_mesh as h
from harbor_mesh import (
    grid,
    oval,
    tube,
    group,
    mix,
    joint,
    profile,
    material,
    paint,
    path,
    ease,
    solve,
)
from performance import bake, X, Y, Z, Q, V

old = bpy.data.objects["Paten Tortoise"]
assert len(old.data.vertices) == 9450
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Paten Tortoise"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "Body":
        bones.remove(bone)
F = -Y
rng = random.Random(6781)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.091, 0.635))
bones["Body"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
head = V((0, -1.094, 1.152))
jaw = head + V((0, -0.012, -0.099))
beak = head + V((0, -0.303, 0.073))
tail = root + V((0, 0.749, -0.147))
spine = [
    root + V((0, -0.682, -0.048)),
    V((0, -0.862, 0.717)),
    V((0, -0.948, 0.952)),
    head,
]
for i, (p, q) in enumerate(zip(spine, spine[1:])):
    joint(f"Neck.{i}", p, q, "Root" if i == 0 else f"Neck.{i-1}")
joint("Head", head, beak, "Neck.2")
joint("Jaw", jaw, jaw + F * 0.204, "Head")
joint("Tail", tail, tail + Y * 0.262 - Z * 0.17, "Root")
eyes = {}
legs = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.156, -0.097, 0.069))
    joint("Blink" + k, eyes[s], eyes[s] + Z * 0.047, "Head")
    for front in [True, False]:
        a = V((s * 0.407, -0.445 if front else 0.526, 0.605))
        b = V((s * (0.764 if front else 0.673), -0.497 if front else 0.791, 0.421))
        c = V(
            (
                s * (0.741 if front else 0.728),
                (-0.713 if front else 0.683) - 0.053 * s,
                0.123,
            )
        )
        label = ("Front" if front else "Rear") + k
        legs[label] = (a, b, c, s, front)
        joint(label, a, b, "Root")
        joint(label + ".Shin", b, c, label)
        joint(label + ".Foot", c, c + F * 0.215 - Z * 0.056, label + ".Shin")
joint("Carapace", root, root + Z * 0.192, "Root")
# Position each paten on the scalloped ledge tangent to its scute.
plates = {}


def mount(label, p, r, normal):
    joint(label, p, p + normal * 0.08, "Carapace")
    plates[label] = p, r, normal.normalized()


loaf = V((0, -0.162, 1.303))
mount("Offering", loaf, 0.255, Z)
mount("Seeds", V((0, 0.361, 1.279)), 0.212, Z + Y * 0.068)
for i in range(9):
    a = i * tau / 9
    n = X * sin(a) + F * cos(a)
    p = V((0.461 * sin(a), 0.094 - 0.666 * cos(a), 1.172 + 0.021 * cos(3 * a)))
    mount(f"Dish.{i}", p, 0.174 + 0.021 * sin(7 * a), Z + n * 0.277)
for i in range(14):
    a = (i + 0.5) * tau / 14
    n = X * sin(a) + F * cos(a)
    p = V((0.697 * sin(a), 0.111 - 0.866 * cos(a), 0.991 + 0.023 * sin(5 * a)))
    mount(f"Rim.{i}", p, 0.134 + 0.013 * cos(5 * a), Z + n * 0.363)
for side in sides:
    k = f".{side}"
    p = loaf + X * 0.078 * side + Z * 0.064
    joint("Crust" + k, p, p + Z * 0.111, "Offering")
    joint("Aroma" + k, loaf + Z * 0.165, loaf + Z * 0.351, "Offering")
    slab = f"Rim.{10 if side<0 else 3}"
    p = plates[slab][0] + X * side * 0.159 + Z * 0.067
    joint("Linen" + k, p, p - Z * 0.163, slab)
    joint("Hem" + k, p - Z * 0.163, p - Z * 0.362, "Linen" + k)
    medal = f"Rim.{12 if side<0 else 1}"
    p = plates[medal][0] + X * side * 0.136 + F * 0.181 + Z * 0.062
    joint("Pearl" + k, p, p - Z * 0.409, medal)
bpy.ops.object.mode_set(mode="OBJECT")
master = (
    Path(__file__).resolve().parents[3]
    / "site/infirmary/procession/paten_tortoise.webp"
)
base = h.front = paint("Amber shell", master)


def tex(x, y):
    return x / 690, 1 - y / 690


def art(title, r, m, s=0.24):
    mat = base.copy()
    mat.name = title
    n = mat.node_tree.nodes["Principled BSDF"]
    n.inputs["Roughness"].default_value = r
    n.inputs["Metallic"].default_value = m
    n.inputs["Specular IOR Level"].default_value = s
    return mat


def shade(title, rgb, r=0.623, m=0):
    mat = material(title, rgb)
    mat.roughness = r
    mat.metallic = m
    return mat


hide = art("Knobbled hide", 0.684, 0.011, 0.188)
faceMat = art("Worn beak", 0.51, 0.066)
scaleMat = art("Honey scutes", 0.642, 0.095)
linen = art("Old christening linen", 0.819, 0.021)
patina = art("Nacre paten", 0.455, 0.528)
crust = art("Torn crust", 0.761, 0.014)
ash = shade("Shadow", (0.041, 0.028, 0.022))
crease = shade("Crevice", (0.022, 0.013, 0.009))
horn = shade("Horn", (0.131, 0.079, 0.041))
stone = shade("Clay", (0.092, 0.061, 0.038))
biscuit = shade("Cinnamon", (0.214, 0.126, 0.059))
nail = shade("Claw", (0.234, 0.173, 0.121), 0.429)
edge = shade("Parchment", (0.463, 0.328, 0.182))
gold = shade("Filigree", (0.484, 0.304, 0.131), 0.392, 0.663)
bright = shade("Worn edge", (0.762, 0.529, 0.232), 0.297, 0.607)
brass = shade("Cup", (0.221, 0.109, 0.039), 0.428, 0.636)
rust = shade("Tarnished rim", (0.111, 0.064, 0.027), 0.513, 0.411)
umber = shade("Dark plait", (0.075, 0.029, 0.012))
red = shade("Twine", (0.167, 0.033, 0.019))
white = shade("Pearl", (0.688, 0.583, 0.447), 0.226, 0.16)
eye = shade("Iris", (0.182, 0.098, 0.024), 0.172)
iris = shade("Outer iris", (0.048, 0.024, 0.008), 0.214)
black = shade("Pupil", (0.003, 0.002, 0.002), 0.123)
light = shade("Eye light", (0.944, 0.826, 0.715), 0.111)
crumb = shade("Soft bread", (0.672, 0.45, 0.207))


def vapour(name, rgb, alpha, emission):
    m = material(name, rgb)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emission
    b.inputs["Specular IOR Level"].default_value = 0.066
    m.surface_render_method = "BLENDED"
    return m


warm = vapour("Bread steam", (0.693, 0.511, 0.322), 0.13, 0.326)
mist = vapour("White vapour", (0.754, 0.644, 0.464), 0.069, 0.314)
ember = vapour("Crust light", (0.768, 0.438, 0.155), 0.919, 0.507)
body = group("Root")
car = group("Carapace")
face = group("Head")
chin = group("Jaw")


def line(points, r, w, m, n=12, k=5):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=24, k=6):
    tube(lambda t: p + x * sin(tau * t) + y * cos(tau * t), r, w, m, n, k)


def bead(p, r, w, m, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(n // 2, 4))


def around(a):
    return X * sin(a) + F * cos(a)


def ridge(p, x, y, n, w, m, patch=(371, 469), detail=False):
    # An asymmetric scute with a high centre and a rolled, chipped lip.
    phase = rf(0, tau)

    def rim(v):
        a = tau * v
        u = 0.974 + 0.077 * cos(5 * a + phase) + 0.029 * sin(3 * a)
        return (x * cos(a) + y * sin(a)) * u

    def cap(t, v):
        return (
            p + rim(v) * t + n * (1 - t**2.954),
            w,
            tex(patch[0] + t * 14 * cos(v * tau), patch[1] + t * 11 * sin(v * tau)),
        )

    grid(4 if detail else 3, 10 if detail else 7, cap, m, x.cross(y).dot(n) > 0)
    if detail:
        tube(lambda t: cap(0.857, t)[0], 0.00276, w, gold, 17, 4)


# Rounded keel and protective shell skirt. The dorsal scutes form closed
# rings below the ceremonial dishes, with a lower row of polished flanges.
oval(
    root - Z * 0.135, X * 0.692, Y * 0.834, Z * 0.252, hide, body, 33, 19, tex(229, 454)
)
for i in range(6):
    t = i / 5
    p = root - Z * (0.144 + 0.212 * t)
    ring(
        p,
        X * (0.683 - 0.31 * t * t),
        Y * (0.822 - 0.342 * t * t),
        0.017,
        body,
        ash if i % 2 else stone,
        47,
    )
for i in range(42):
    a = tau * i / 42
    p = root + X * 0.644 * sin(a) + F * 0.792 * cos(a) - Z * 0.114
    q = around(a)
    ridge(p, Z.cross(q) * 0.081, Z * 0.109, q * 0.048, body, hide, (224, 449))


def dome(t, v):
    a = tau * v
    n = around(a)
    u = sin(t * pi * 0.537)
    p = V(
        (
            0.821 * sin(a) * u,
            0.09 - 0.978 * cos(a) * u,
            0.682 + 0.486 * cos(t * pi * 0.498) ** 1.13,
        )
    )
    return p + n * 0.004 * sin(17 * a), car, tex(307 + 38 * cos(4 * a), 321 + 42 * t)


grid(28, 83, dome, base, True)
for depth in [0.78, 0.88, 0.932, 0.965, 0.993]:
    tube(
        lambda t: dome(depth, t)[0],
        0.021 if depth == 0.965 else 0.018,
        car,
        rust if depth < 0.951 else brass,
        79,
        7,
    )
for i in range(23):
    a = tau * i / 23
    n = around(a)
    x = Z.cross(n)
    p = V((0.773 * sin(a), 0.097 - 0.912 * cos(a), 0.774 + 0.014 * sin(a * 6)))
    ridge(
        p,
        x * 0.164,
        n * 0.213 - Z * 0.084,
        (Z + n * 0.513) * 0.044,
        car,
        scaleMat,
        (317, 366),
        True,
    )
    ridge(
        p + Z * 0.094 - n * 0.029,
        x * 0.158,
        n * 0.164 - Z * 0.107,
        (Z + n * 0.59) * 0.048,
        car,
        scaleMat,
        (376, 336),
    )
    for j in sides:
        bead(p + x * j * 0.103 + n * 0.054 + Z * 0.014, 0.011, car, bright)


# Each paten has a deep metal underside, a shallow pearl inset and a
# separate gilt bead. Wire stays pass under the everted rim.
def dish(label, p, r, n):
    w = group(label)
    x = Y.cross(n).normalized()
    y = n.cross(x)

    def lip(t, v):
        a = tau * v
        s, z = profile(
            [
                (0.008, -0.146),
                (0.39, -0.121),
                (0.758, -0.009),
                (0.956, 0.19),
                (1, 0.34),
                (0.983, 0.371),
                (0.91, 0.229),
                (0.727, 0.069),
                (0.376, -0.016),
                (0.012, -0.019),
            ],
            t,
        )
        return (
            p + (x * cos(a) + y * sin(a)) * r * s + n * r * z,
            w,
            tex(315 + 26 * sin(a), 253 + 16 * cos(a) - 11 * t),
        )

    grid(14, 29, lip, patina)
    for z, s, d, m in [
        (0.011, 0.784, 0.014, rust),
        (0.306, 0.994, 0.017, gold),
        (0.36, 0.996, 0.019, bright),
    ]:
        ring(p + n * r * z, x * r * s, y * r * s, d * r, w, m, 37, 4)
    oval(
        p - n * r * 0.251, x * r * 0.496, y * r * 0.496, n * r * 0.294, brass, w, 13, 7
    )
    for j in range(4):
        a = j * pi / 2 + 0.133
        u = x * cos(a) + y * sin(a)
        v = n.cross(u)
        anchor = p + u * r * 0.77 - n * r * 0.589
        line(
            [
                anchor,
                p + u * r - n * r * 0.014,
                p + u * r * 1.021 + n * r * 0.352,
                p + u * r * 0.916 + n * r * 0.384,
                p + u * r * 0.867 + n * r * 0.187,
            ],
            0.0039,
            w,
            gold,
            12,
            4,
        )
        bead(p + u * r + n * r * 0.348, 0.007, w, gold)


for name, (p, r, n) in plates.items():
    dish(name, p, r, n)
# A rough, torn country loaf, with the light porous faces exposed.
for side in sides:
    k = f".{side}"
    w = group("Crust" + k)
    c = loaf + X * side * 0.034 + Z * 0.091

    def bread(t, v):
        a = tau * v
        u = t * pi * 0.5
        p = c + X * side * (
            0.122 * sin(u) + 0.0047 * sin(13 * a) + 0.0064 * cos(a * 5 + 9 * t)
        )
        p += (
            (Y * 0.132 * cos(a) + Z * 0.109 * sin(a))
            * cos(u)
            * (0.973 + 0.033 * cos(7 * a + 9 * t))
        )
        return (
            p,
            w,
            tex(
                (397 if side > 0 else 346) + 17 * side * t + 6 * cos(a),
                157 - 14 * sin(a),
            ),
        )

    grid(11, 36, bread, crust, side < 0)
    grid(
        9,
        36,
        lambda t, v: (
            c.lerp(bread(0, v)[0], t) + X * 0.006 * side * sin(22 * t) * cos(v * 59),
            w,
            (t, v),
        ),
        crumb,
        side < 0,
    )
    for i in range(92):
        r = rf(0.22, 0.987)
        p = c.lerp(bread(0, rf(0, 1))[0], r) - X * rf(0.001, 0.006) * side
        bead(
            p, rf(0.002, 0.011), w, rng.choice([crumb, biscuit, ember, crumb, edge]), 6
        )
    for i in range(8):
        u = 0.043 + i * 0.108
        tube(
            lambda v: bread(0.131 + 0.451 * v, u + 0.021 * sin(v * 4))[0],
            lambda t: 0.001 + 0.0029 * sin(pi * t),
            w,
            edge,
            9,
            4,
        )
    # The thin vapours share the bread's warmth but bend independently.
    for i in range(4):

        def steam(t, v):
            a = t * 8.431 + 1.2 * i + 0.63 * side
            p = (
                loaf
                + Z * (0.125 + 0.324 * t - 0.029 * i * t)
                + X * (0.011 * side + 0.031 * t * sin(a))
                + Y * (0.061 * t + 0.024 * cos(a * 1.33))
            )
            width = 0.027 * sin(pi * t) ** 0.774
            return (
                p + (X * cos(a * 0.526) + Y * sin(a * 0.526)) * width * (v - 0.5) * 2,
                group("Aroma" + k),
                (t, v),
            )

        grid(26, 3, steam, warm if i == 1 else mist)


# Some dishes keep small things people brought to a bedside.
def cup(p, r, w):
    def point(t, v):
        a = tau * v
        x, z = profile(
            [
                (0.028, 0),
                (0.659, 0.011),
                (0.557, 0.24),
                (0.981, 1.51),
                (0.997, 1.733),
                (0.914, 1.771),
                (0.793, 1.31),
                (0.229, 0.306),
                (0.011, 0.31),
            ],
            t,
        )
        return p + around(a) * r * x + Z * r * z, w, tex(401 + 21 * v, 244 - 19 * t)

    grid(12, 22, point, patina)
    for z, x in [(1.771, 0.969), (0.032, 0.661), (0.314, 0.603)]:
        ring(p + Z * z * r, X * r * x, Y * r * x, 0.0032, w, gold)


for label in ["Dish.0", "Dish.2", "Rim.8", "Dish.7"]:
    cup(plates[label][0], 0.061 if label.startswith("Dish") else 0.046, group(label))
# A carved pony with a gilt saddle and four carved legs.
w = group("Dish.6")
p = plates["Dish.6"][0] + Z * 0.112
oval(p, X * 0.039, Y * 0.079, Z * 0.044, biscuit, w, 16, 9)
line(
    [
        p + F * 0.042,
        p + F * 0.072 + Z * 0.073,
        p + F * 0.111 + Z * 0.082,
        p + F * 0.14 + Z * 0.064,
    ],
    lambda t: 0.031 - 0.013 * t,
    w,
    biscuit,
    13,
    9,
)
line(
    [p + Y * 0.056, p + Y * 0.104 + Z * 0.011, p + Y * 0.13 - Z * 0.066],
    0.009,
    w,
    umber,
    11,
)
for side in sides:
    for j in sides:
        q = p + X * side * 0.025 + Y * j * 0.051
        line(
            [q, q + Y * j * 0.009 - Z * 0.059, q + Y * j * 0.021 - Z * 0.108],
            lambda t: 0.014 - 0.005 * t,
            w,
            biscuit,
            7,
        )
    bead(p + X * 0.022 * side + F * 0.107 + Z * 0.088, 0.004, w, black)
    line(
        [
            p + F * 0.079 + X * side * 0.019 + Z * 0.083,
            p + F * 0.067 + X * side * 0.021 + Z * 0.117,
        ],
        lambda t: 0.008 * (1 - t) + 0.0009,
        w,
        biscuit,
        4,
    )
    line(
        [
            p + X * 0.036 * side - Z * 0.016,
            p + X * 0.031 * side + Z * 0.029,
            p + Z * 0.041,
        ],
        0.007,
        w,
        gold,
    )
# Coils of hair, tied at their narrowest point with a red ribbon.
for label in ("Dish.1", "Dish.8", "Rim.5"):
    w = group(label)
    p = plates[label][0] + Z * 0.024
    for j in range(13):
        q = p + V((rf(-0.021, 0.021), rf(-0.011, 0.011), rf(0.0, 0.034)))
        ring(
            q,
            X * rf(0.057, 0.103),
            Y * rf(0.034, 0.067),
            0.0067,
            w,
            rng.choice([brass, umber, stone]),
            23,
            4,
        )
    ring(p + Y * 0.052 + Z * 0.021, Y * 0.029, Z * 0.029, 0.007, w, red, 14)
    line(
        [
            p + Y * 0.051,
            p + Y * 0.083 + X * 0.074,
            p + Y * 0.111 + X * 0.084 + Z * 0.021,
        ],
        0.005,
        w,
        red,
    )
# Dried sprays with tiny seed pods and an open locket.
for label in ("Seeds", "Dish.3", "Dish.5", "Rim.4", "Rim.11"):
    p = plates[label][0]
    w = group(label)
    for i in range(7):
        end = p + V((rf(-0.113, 0.113), rf(-0.102, 0.102), rf(0.099, 0.199)))
        line([p, end.lerp(p, 0.49) + Y * 0.02, end], 0.0024, w, rust, 7, 4)
        for j in range(3):
            d = around(j * tau / 3 + i)
            q = end - Z * 0.027 + d * 0.023
            line([end - Z * 0.064, q], 0.0016, w, brass, 3, 4)
            bead(q, rf(0.006, 0.011), w, rng.choice([brass, edge, stone]), 6)
        bead(end, 0.008, w, edge)
for side in sides:
    k = f".{side}"
    label = f"Rim.{10 if side<0 else 3}"
    p = plates[label][0]

    # A worn, double-layer hem droops over the dish lip.
    def cloth(t, v):
        r = V(
            (
                side * (0.032 + 0.253 * ease(t / 0.442)),
                0.187 * (v - 0.5),
                0.109 - 0.54 * ease((t - 0.298) / 0.702),
            )
        )
        r += V(
            (
                side * 0.012 * cos(33 * v + t * 4),
                0.009 * sin(t * 5 + v * 7),
                0.012 * sin(21 * v + t * 4) + 0.031 * t**6 * sin(v * 47),
            )
        )
        a = ease((t - 0.22) / 0.237)
        b = ease((t - 0.51) / 0.34)
        w = ((label, 1 - a), ("Linen" + k, a * (1 - b)), ("Hem" + k, a * b))
        return p + r, w, tex(105 + 52 * v, 284 + 117 * t)

    grid(26, 38, cloth, linen)
    oval(
        p + Z * 0.037,
        X * 0.105,
        Y * 0.091,
        Z * 0.058,
        linen,
        group(label),
        19,
        11,
        tex(159, 303),
    )
    for v in (0.051, 0.943):
        tube(lambda t: cloth(t, v)[0], 0.0026, lambda t: cloth(t, v)[1], edge, 24, 5)
    for i in range(24):
        v = i / 24
        q, w, _ = cloth(1, v)
        line(
            [q, q - Z * rf(0.011, 0.061) + Y * rf(-0.008, 0.008)],
            0.00193,
            w,
            edge,
            3,
            4,
        )
    label = f"Rim.{12 if side<0 else 1}"
    p = plates[label][0]
    n = (F + X * side).normalized()
    x = Z.cross(n)
    u = (Z + 0.682 * n).normalized()
    w = group(label)
    c = p + Z * 0.061
    oval(c, x * 0.052, u * 0.059, n * 0.012, white, w, 19, 9)
    ring(c + n * 0.01, x * 0.052, u * 0.059, 0.0051, w, gold)
    line([c + u * 0.032 + n * 0.013, c - u * 0.032 + n * 0.013], 0.0039, w, gold)
    line([c + x * 0.021 + n * 0.013, c - x * 0.021 + n * 0.013], 0.0039, w, gold)
    q = p + X * side * 0.136 + F * 0.181 + Z * 0.062
    w = group("Pearl" + k)
    line([c, q], 0.011, group(label), brass)
    for i in range(17):
        r = q - Z * 0.021 * i
        ring(
            r,
            Z * 0.016,
            X * 0.008 if i % 2 else Y * 0.008,
            0.0027,
            w,
            brass if i % 2 else gold,
            10,
            4,
        )
    bead(q - Z * 0.354, 0.014, w, gold)
    bead(q - Z * 0.379, 0.024, w, white, 13)


# Neck bands roll over a hanging dewlap as the three cervical links
# draw into the saddle between the two front patens.
def skin(t, v):
    u = t * 3
    j = min(int(u), 2)
    keys = ["Root", "Neck.0", "Neck.1", "Neck.2", "Head"]
    w = mix(keys[j + 1], keys[j + 2], ease((u - j - 0.339) / 0.771))
    tangent = (
        path(spine, min(1, t + 0.001)) - path(spine, max(0, t - 0.001))
    ).normalized()
    r = 0.224 - 0.086 * t + 0.0053 * cos(tau * (13 * t + 0.063 * sin(19 * v)))
    angle = tau * v
    n = X * sin(angle) + X.cross(tangent) * cos(angle)
    p = path(spine, t) + n * r - Z * 0.062 * (1 - cos(angle)) * 0.5 * sin(pi * t)
    return p, w, tex(477 + 31 * sin(angle), 359 - 113 * t + 11 * cos(angle))


grid(76, 37, skin, hide)
for i in range(12):
    t = 0.074 + 0.068 * i
    tube(
        lambda v: skin(t + 0.019 * sin(v * 6 * pi), v)[0],
        0.0049,
        skin(t, 0)[1],
        horn if i % 3 == 0 else stone,
        32,
        4,
    )
for s in sides:
    for i in range(8):
        p, w, _ = skin(0.156 + i * 0.091, s * 0.26)
        ridge(
            p,
            Y * 0.038 + Z * 0.06,
            F * 0.039 + Z * 0.016,
            X * s * 0.027,
            w,
            scaleMat,
            (486, 293),
            True,
        )
    for j in range(4):
        tube(
            lambda t: skin(
                0.057 + t * 0.873, s * (0.462 - j * 0.034) + 0.011 * sin(14 * t + j)
            )[0],
            lambda t: 0.006 + 0.004 * sin(pi * t),
            lambda t: skin(0.057 + t * 0.873, 0.5)[1],
            horn if j % 2 else stone,
            22,
            5,
        )
# Curved brow, hooked maxilla and a separate keratin chin.
sections = [
    (-0.173, 0.009, 0.093, 0.106),
    (-0.084, 0.011, 0.162, 0.151),
    (0.004, 0.017, 0.176, 0.153),
    (0.102, 0.026, 0.163, 0.127),
    (0.182, 0.043, 0.145, 0.107),
    (0.236, 0.073, 0.127, 0.088),
    (0.282, 0.09, 0.087, 0.067),
    (0.306, 0.069, 0.045, 0.036),
    (0.315, 0.045, 0.001, 0.001),
]


def skull(t, v):
    a = tau * v
    d, z, w, r = profile(sections, t)
    return (
        head + V((w * sin(a), -d, z + r * cos(a))),
        face,
        tex(545 + 72 * t - 9 * sin(a), 224 - 41 * t - 12 * cos(a)),
    )


grid(39, 34, skull, faceMat, True)


def mandible(t, v):
    a = tau * v
    d, z, w, r = profile(
        [
            (-0.047, -0.029, 0.116, 0.083),
            (0.056, -0.013, 0.155, 0.079),
            (0.145, 0.012, 0.144, 0.069),
            (0.219, 0.059, 0.112, 0.055),
            (0.264, 0.085, 0.042, 0.024),
            (0.275, 0.091, 0.001, 0.001),
        ],
        t,
    )
    return (
        jaw + V((w * sin(a), -d, z + r * cos(a))),
        chin,
        tex(562 + 55 * t - 5 * sin(a), 248 - 33 * t - 8 * cos(a)),
    )


grid(31, 29, mandible, faceMat, True)
for s in sides:
    lip = [
        head + V((x * s, -d, z))
        for x, d, z in [
            (0.147, 0.05, -0.059),
            (0.153, 0.117, -0.042),
            (0.142, 0.162, -0.014),
            (0.121, 0.212, 0.006),
            (0.104, 0.242, 0.023),
            (0.054, 0.286, 0.031),
            (0.012, 0.305, 0.029),
        ]
    ]
    line(lip, 0.0068, face, crease, 26)
    line([p + Z * 0.006 + X * s * 0.002 for p in lip], 0.0048, face, horn, 26)
    nostril = head + V((s * 0.053, -0.293, 0.129))
    n = (F + X * 0.37 * s + Z * 0.362).normalized()
    x = Z.cross(n).normalized()
    y = n.cross(x)
    oval(nostril, x * 0.012, y * 0.017, n * 0.012, crease, face, 12, 7)
    ring(nostril + n * 0.009, x * 0.014, y * 0.018, 0.0032, face, horn, 15, 5)
    p = eyes[s]
    n = (X * s + F * 0.513 + Z * 0.305).normalized()
    u = Z.cross(n).normalized()
    v = n.cross(u).normalized()
    oval(p, n * 0.035, u * 0.054, v * 0.052, crease, face, 19, 12)
    oval(p + n * 0.018, n * 0.023, u * 0.043, v * 0.041, iris, face, 18, 10)
    oval(p + n * 0.026, n * 0.016, u * 0.031, v * 0.028, eye, face, 21, 12)
    oval(p + n * 0.033, n * 0.013, u * 0.021, v * 0.022, black, face, 19, 12)
    bead(p + n * 0.045 + u * 0.009 + v * 0.012, 0.0047, face, light)
    ring(p + n * 0.013, u * 0.048, v * 0.044, 0.0066, face, biscuit)
    for j in range(8):
        a = tau * j / 8
        q = p + (u * cos(a) + v * sin(a)) * 0.055 + n * 0.009
        ridge(
            q,
            (u * sin(a) - v * cos(a)) * 0.023,
            (u * cos(a) + v * sin(a)) * 0.015,
            n * 0.012,
            face,
            faceMat,
            (559, 188),
        )
    line(
        [
            p + n * 0.019 - u * 0.076 + v * 0.021,
            p + n * 0.025 - u * 0.038 + v * 0.047,
            p + n * 0.019 + v * 0.049,
            p + n * 0.011 + u * 0.057 + v * 0.016,
        ],
        lambda t: 0.0071 + 0.006 * sin(pi * t),
        face,
        horn,
        14,
        6,
    )

    def lid(t, z):
        a = z * pi
        b = 0.72 + t * 1.167
        return (
            p + u * 0.052 * cos(a) + (n * cos(b) + v * sin(b)) * 0.047 * sin(a),
            group("Blink." + str(s)),
            tex(569 + 8 * cos(a), 173 + 8 * t),
        )

    grid(8, 21, lid, faceMat, True)
    for i in range(8):
        t = 0.102 + i * 0.061
        for j in range(4):
            u = 0.13 + j * 0.047 + 0.009 * sin(9 * i)
            q = skull(t, u * s)[0]
            if (q - p).length < 0.075:
                continue
            n = X * s * sin(tau * u) + Z * cos(tau * u)
            ridge(
                q, Y * 0.022, Y.cross(n) * 0.021, n * 0.011, face, faceMat, (554, 198)
            )
    for j in range(10):
        t = 0.208 + j * 0.067
        q = mandible(t, (0.283 + 0.006 * sin(j * 3.6)) * s)[0]
        ridge(
            q,
            Y * 0.019 + Z * 0.013,
            Z * 0.012,
            X * s * 0.0049,
            chin,
            faceMat,
            (572, 221),
        )
for i in range(9):
    p = skull(0.157 + 0.083 * i, 0)[0]
    ridge(p, X * 0.043, Y * 0.024, Z * 0.011, face, scaleMat, (581, 176))
# Four pillars flare to distinct splayed toes. The segmented outer
# shin has an overlapping fan of nacre scales to match the flanges.
for label, (a, b, c, s, front) in legs.items():
    upper = group(label)
    lower = group(label + ".Shin")
    foot = group(label + ".Foot")
    for i, (p, q, w) in enumerate([(a, b, upper), (b, c, lower)]):
        along = (q - p).normalized()
        n = along.cross(X).normalized()
        x = n.cross(along)

        def limb(t, v):
            theta = tau * v
            normal = x * cos(theta) + n * sin(theta)
            size = (
                (0.194 - 0.037 * t)
                if not i
                else (0.153 - 0.019 * sin(pi * t) - 0.062 * ease((t - 0.649) / 0.351))
            ) + 0.006 * cos(32 * t + sin(theta * 4))
            return (
                p.lerp(q, t) + normal * size,
                w,
                tex((372 if front else 84) + 28 * sin(theta), 401 + 75 * t + 74 * i),
            )

        grid(28, 21, limb, hide)
        for k in range(4):
            t = 0.066 + k * (0.213 if i else 0.242)
            for j in range(9):
                v = (j + 0.5 * (k % 2)) / 9
                d = x * cos(v * tau) + n * sin(v * tau)
                r = limb(t, v)[0]
                ridge(
                    r,
                    d.cross(along) * 0.057,
                    along * 0.062,
                    d * 0.022,
                    w,
                    hide,
                    (333, 541),
                )
        for t in [0.146, 0.891, 0.967]:
            tube(lambda v: limb(t, v)[0], 0.0073, w, horn, 23, 4)
    oval(a, X * 0.19, Y * 0.185, Z * 0.191, hide, upper, 14, 10, tex(368, 482))
    oval(b, X * 0.154, Y * 0.172, Z * 0.159, hide, lower, 17, 11, tex(336, 482))
    for j in range(3):
        t = 0.12 + j * 0.251
        for k in range(3):
            phi = s * (0.32 + k * 0.657)
            d = around(phi)
            p = b.lerp(c, t) + d * 0.131
            ridge(
                p,
                Z.cross(d) * 0.064,
                Z * 0.088 + d * 0.012,
                d * 0.043,
                lower,
                scaleMat,
                (336, 472),
                True,
            )
    aim = (F + X * 0.351 * s).normalized()
    side = Z.cross(aim)
    center = c + aim * 0.041
    oval(
        center, side * 0.169, aim * 0.19, Z * 0.1226, hide, foot, 24, 14, tex(349, 608)
    )
    for j in range(4):
        i = j - 1.5
        d = (aim + side * 0.236 * i).normalized()
        p = c + aim * (0.161 - 0.021 * i * i) + side * 0.067 * i
        p.z = 0.061
        oval(p, side * 0.056, d * 0.084, Z * 0.0605, hide, foot, 15, 8, tex(359, 612))
        q = p + d * 0.046 + Z * 0.01
        line(
            [
                q,
                q + d * 0.042 - Z * 0.005,
                q + d * 0.081 - Z * 0.033,
                q + d * 0.103 - Z * 0.067,
            ],
            lambda t: 0.034 * (1 - t**1.441) + 0.001,
            foot,
            nail,
            16,
            9,
        )
        line(
            [q + Z * 0.033, q + d * 0.043 + Z * 0.02, q + d * 0.081 - Z * 0.022],
            lambda t: 0.0034 * (1 - t),
            foot,
            edge,
            8,
            4,
        )
        ridge(
            p + Z * 0.048, side * 0.041, d * 0.033, Z * 0.018, foot, faceMat, (351, 593)
        )
for p in h.verts:
    p.z = max(0.0004, p.z)
tube(
    lambda t: tail + Y * 0.287 * t - Z * 0.206 * t * t,
    lambda t: 0.086 * (1 - t) ** 0.775,
    group("Tail"),
    hide,
    17,
    12,
    lambda t, v: tex(121 + 18 * cos(tau * v), 491 + 16 * t),
)
h.finish("Custodian of lost offerings")
counts = {"Idle": 108, "Move": 44, "Attack": 92, "Hit": 22, "Victory": 82, "Yield": 66}


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    atk = lambda a, b, c, d: beat("Attack", a / 92, b / 92, c / 92, d / 92)
    idle = name == "Idle"
    move = name == "Move"
    breath = idle * sin(p)
    stare = beat("Idle", 0.184, 0.381, 0.619, 0.857)
    sample = beat("Idle", 0.29, 0.436, 0.593, 0.764)
    sway = move * sin(p)
    bob = move * sin(p * 2)
    settle = atk(3, 18, 24, 37)
    warn = atk(8, 22, 27, 39)
    coil = atk(16, 30, 32, 43)
    openBeak = atk(24, 38, 42, 47)
    drive = atk(23, 47, 49, 83)
    snap = atk(32, 47, 47, 60)
    jolt = atk(44, 49, 50, 56)
    rebound = atk(48, 58, 60, 69)
    collect = atk(57, 68, 70, 84)
    shudder = atk(17, 23, 29, 37) * sin(p * 13) + atk(47, 49, 52, 61) * sin(p * 17)
    hit = beat("Hit", 0, 0.126, 0.174, 0.575)
    brace = beat("Hit", 0.163, 0.391, 0.518, 1)
    exalt = beat("Victory", 0.051, 0.364, 0.634, 0.924)
    thanks = beat("Victory", 0.174, 0.327, 0.421, 0.672)
    answer = beat("Victory", 0.484, 0.639, 0.691, 0.861)
    sink = beat("Yield", 0.043, 0.611)
    close = beat("Yield", 0.391, 0.858)
    shift = V(
        (
            0.036 * sway
            - 0.034 * settle
            + 0.026 * coil
            + 0.013 * rebound
            + 0.067 * hit
            - 0.03 * brace
            + 0.028 * exalt * sin(2 * p)
            + 0.021 * sink,
            0.006 * breath
            + 0.052 * settle
            - 0.524 * drive
            + 0.036 * rebound
            + 0.069 * hit
            - 0.031 * exalt
            + 0.063 * sink,
            0.013 * breath
            - 0.02 * move
            + 0.021 * bob
            - 0.086 * settle
            - 0.034 * coil
            - 0.061 * drive
            - 0.027 * jolt
            + 0.032 * rebound
            - 0.029 * collect
            + 0.013 * hit
            - 0.098 * brace
            + 0.032 * exalt
            - 0.198 * sink
            - 0.029 * close,
        )
    )
    yaw = (
        0.032 * stare
        + 0.069 * sway
        - 0.073 * settle
        + 0.111 * coil
        - 0.077 * rebound
        + 0.041 * collect
        - 0.158 * hit
        + 0.053 * brace
        + 0.119 * thanks
        - 0.174 * answer
        + 0.118 * close
    )
    pitch = (
        0.012 * breath
        + 0.018 * bob
        + 0.067 * settle
        - 0.058 * coil
        + 0.067 * snap
        - 0.076 * rebound
        + 0.046 * collect
        - 0.103 * hit
        + 0.079 * brace
        - 0.068 * exalt
        + 0.047 * close
    )
    roll = (
        -0.041 * sway
        - 0.049 * warn
        + 0.013 * rebound
        - 0.079 * hit
        + 0.049 * thanks
        - 0.052 * answer
        + 0.031 * close
    )
    rootQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    key("Root", rootQ, shift)
    # The first two joints coil in opposite directions to draw the head
    # under the front lip. All three release into one low snapping arc.
    angles = [
        0.026 * breath
        + 0.084 * stare
        + 0.061 * bob
        - 0.359 * settle
        - 0.206 * coil
        + 0.361 * snap
        - 0.108 * rebound
        + 0.174 * collect
        - 0.279 * hit
        - 0.216 * brace
        - 0.388 * exalt
        - 0.433 * sink,
        -0.054 * breath
        - 0.071 * sample
        - 0.054 * bob
        + 0.277 * settle
        + 0.503 * coil
        + 1.113 * snap
        + 0.421 * rebound
        - 0.163 * collect
        - 0.414 * hit
        + 0.193 * brace
        - 0.258 * thanks
        + 0.142 * answer
        + 0.523 * sink
        + 0.418 * close,
        0.102 * breath
        + 0.144 * stare
        + 0.116 * bob
        + 0.173 * settle
        + 0.59 * coil
        + 0.816 * snap
        - 0.226 * rebound
        + 0.146 * collect
        + 0.136 * hit
        + 0.662 * brace
        - 0.119 * exalt
        + 0.196 * answer
        + 0.606 * sink
        + 0.362 * close,
        -0.081 * breath
        + 0.193 * sample
        - 0.137 * bob
        + 0.151 * settle
        - 0.311 * warn
        + 0.279 * coil
        + 0.283 * snap
        + 0.019 * jolt
        - 0.189 * rebound
        + 0.138 * collect
        + 0.213 * hit
        + 0.372 * brace
        - 0.226 * exalt
        + 0.223 * answer
        + 0.373 * sink
        + 0.153 * close,
    ]
    glance = (
        0.487 * stare
        - 0.22 * sway
        + 0.362 * settle
        - 0.326 * coil
        + 0.276 * rebound
        - 0.116 * collect
        + 0.285 * hit
        - 0.184 * brace
        + 0.639 * thanks
        - 0.51 * answer
        - 0.331 * close
    )
    prev = rootQ
    for i, a in enumerate(angles):
        blend = (i + 1) * 0.25
        q = (
            Q(Z, yaw * (1 - blend) + glance * blend)
            @ Q(X, a)
            @ Q(
                Y,
                roll * (1 - blend)
                + blend
                * (
                    0.133 * sample
                    - 0.11 * sway
                    + 0.156 * warn
                    - 0.138 * rebound
                    - 0.166 * hit
                    + 0.172 * thanks
                    - 0.214 * answer
                    + 0.222 * close
                ),
            )
        )
        key(f"Neck.{i}" if i < 3 else "Head", prev.inverted() @ q)
        prev = q
    key(
        "Jaw",
        Q(
            X,
            0.037 * breath
            + 0.075 * sample
            + 0.064 * bob
            + 0.163 * settle
            + 0.518 * openBeak
            - 0.041 * snap
            + 0.173 * rebound
            + 0.234 * hit
            + 0.179 * thanks
            + 0.099 * answer
            + 0.078 * sink,
        ),
    )
    blink = (
        beat("Idle", 0.152, 0.182, 0.218, 0.253)
        + beat("Idle", 0.629, 0.662, 0.708, 0.753)
        + beat("Move", 0.18, 0.259, 0.301, 0.369)
        + atk(11, 14, 17, 22)
        + atk(46, 48, 50, 54)
        + hit
        + beat("Victory", 0.319, 0.383, 0.424, 0.467)
        + close
    )
    key(
        "Tail",
        Q(
            X,
            0.076 * breath
            + 0.078 * bob
            - 0.128 * settle
            + 0.223 * snap
            - 0.131 * rebound
            + 0.09 * collect
            + 0.269 * hit
            + 0.244 * exalt
            + 0.214 * sink,
        )
        @ Q(
            Z,
            -0.197 * stare
            - 0.246 * sway
            + 0.473 * coil
            - 0.226 * snap
            - 0.316 * hit
            - 0.325 * thanks
            + 0.496 * answer
            + 0.21 * close,
        ),
    )
    key(
        "Carapace",
        Q(
            X,
            0.009 * breath
            - 0.014 * bob
            + 0.033 * warn
            - 0.04 * snap
            + 0.034 * rebound
            + 0.039 * hit
            - 0.043 * brace
            - 0.034 * exalt
            - 0.033 * sink,
        )
        @ Q(
            Y, 0.019 * sway - 0.038 * warn + 0.031 * coil - 0.024 * hit + 0.026 * answer
        ),
    )
    for j, label in enumerate(plates):
        phase = j * 2.56
        tilt = (
            0.136 * warn
            + 0.047 * shudder
            + 0.078 * jolt
            - 0.052 * rebound
            + 0.038 * collect
            + 0.109 * hit
            - 0.043 * brace
            + 0.056 * exalt
            - 0.033 * sink
        )
        key(
            label,
            Q(
                X,
                0.017 * breath * sin(phase)
                + 0.029 * move * sin(2 * p + phase)
                + tilt * cos(phase),
            )
            @ Q(Y, 0.017 * sway + tilt * sin(phase)),
        )
    for side in sides:
        k = f".{side}"
        n = (X * side + F * 0.513 + Z * 0.305).normalized()
        key("Blink" + k, Q(Z.cross(n).normalized(), 1.341 * blink))
        key(
            "Pearl" + k,
            Q(
                X,
                0.147 * breath
                + 0.363 * sway * side
                - 0.244 * warn
                + 0.197 * coil
                + 0.351 * snap
                - 0.314 * rebound
                + 0.231 * collect
                + 0.294 * hit
                - 0.328 * brace
                + 0.244 * exalt * sin(p * 3)
                + 0.398 * sink
                + 0.186 * close,
            )
            @ Q(
                Y,
                -side
                * (
                    0.059 * stare
                    + 0.174 * bob
                    + 0.216 * warn
                    - 0.068 * coil
                    - 0.147 * jolt
                    + 0.345 * hit
                    + 0.296 * answer
                    + 0.441 * close
                ),
            ),
        )
        key(
            "Linen" + k,
            Q(
                X,
                0.053 * breath
                - 0.16 * sway
                + 0.173 * warn
                - 0.193 * coil
                + 0.262 * jolt
                - 0.194 * rebound
                + 0.304 * hit
                - 0.268 * brace
                + 0.184 * answer
                + 0.119 * sink,
            )
            @ Q(
                Y,
                -side
                * (
                    0.076 * bob
                    + 0.211 * warn
                    + 0.211 * snap
                    + 0.154 * brace
                    + 0.16 * exalt
                    + 0.217 * sink
                ),
            ),
        )
        key(
            "Hem" + k,
            Q(
                X,
                0.081 * breath
                - 0.136 * bob
                + 0.163 * coil
                - 0.194 * jolt
                + 0.137 * rebound
                - 0.252 * hit
                + 0.197 * brace
                + 0.223 * answer
                + 0.236 * sink,
            )
            @ Q(
                Y,
                side
                * (
                    0.074 * sway
                    - 0.142 * settle
                    - 0.372 * jolt
                    + 0.147 * collect
                    + 0.186 * hit
                    - 0.171 * thanks
                    - 0.227 * close
                ),
            ),
        )
        key(
            "Crust" + k,
            Q(
                Y,
                side
                * (
                    0.017 * breath
                    + 0.061 * bob
                    + 0.181 * warn
                    + 0.059 * coil
                    + 0.143 * jolt
                    + 0.109 * hit
                    + 0.219 * exalt
                    - 0.076 * close
                ),
            ),
        )
        key(
            "Aroma" + k,
            Q(
                Y,
                0.163 * sin(p + side * 0.8)
                + 0.081 * sin(p * 2 + side)
                + 0.29 * warn * side
                + 0.346 * hit
                - 0.317 * brace
                - 0.148 * thanks
                + 0.207 * answer,
            )
            @ Q(
                X,
                -0.119 * sin(2 * p + side)
                + 0.151 * sway
                + 0.257 * coil
                + 0.389 * snap
                - 0.237 * rebound
                + 0.29 * hit
                - 0.119 * answer
                + 0.137 * close,
            ),
        )
    for label, (a, b, c, s, front) in legs.items():
        # Walk in four staggered contacts. In battle each pair of
        # diagonal feet braces while the opposite pair takes the load.
        phase = (t + (0.5 if s > 0 else 0) + (0.25 if front else 0)) % 1
        swing = min(1, phase / 0.24)
        stance = max(0, (phase - 0.24) / 0.76)
        slide = move * 0.32 * (ease(swing) - stance - 0.5)
        high = move * sin(pi * swing) ** 2
        left = s if front else -s
        stride = 0
        lift = 0
        if name == "Attack":
            for j in range(2):
                p1 = 18 + (left < 0) * 7 + 14 * j
                p2 = 51 + (left > 0) * 9 + 18 * j
                step = ease((f - p1) / 7)
                retreat = ease((f - p2) / 9)
                stride += 0.25 * (step - retreat)
                lift += 0.118 * sin(pi * step) + 0.093 * sin(pi * retreat)
        moveFoot = lift + 0.086 * high
        target = c + F * (stride + slide) + Z * moveFoot + X * s * 0.11 * moveFoot
        hip = root + shift + rootQ @ (a - root)
        pole = X * s + Y * (0.68 if front else 0.35)
        top, lower, offset = solve(a, b, c, hip, target, pole)
        key(label, rootQ.inverted() @ top, rootQ.inverted() @ offset)
        key(label + ".Shin", top.inverted() @ lower)
        key(
            label + ".Foot",
            lower.inverted()
            @ Q(X, -0.129 * high - 0.926 * lift)
            @ Q(Z, 0.061 * high * s),
        )


bake(rig, tuple(counts.values()), pose)
