"""Iri North · The older cartographer.
blender -b -t 1 -P irinorth.py -- /tmp/iri_north/original.glb /tmp/iri_north/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
import hashlib
from math import exp

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "728f8853d24c2dc3b80e165871b2727b1e4b969de07209d5ad17c0776f0a15eb"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
legacy = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
assert legacy.data.bones["upper_arm.R"] and legacy.data.bones["hand.L"]
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(34709)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/unwritten-roads/iri-north-v1.png"
)
assert (
    hashlib.sha256(art.read_bytes()).hexdigest()
    == "f04e98cfabe4ff81852c409836c08ca5f9accbe900b9ececca00db6e55a06548"
)
h.front = scale = paint("Reflection cartographer", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.641


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
black = ink("Maw", (0.008, 0.003, 0.001))
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 1024, 1 - v / 1536


arm = bpy.data.armatures.new("Glasswood")
rig = h.rig = bpy.data.objects.new("Iri North", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve


def P(x, d, z):
    return X * x + F * d + Z * z


def ellipse(p, x, y, z, w, m, u, v, n=16, k=10):
    oval(p, X * x, Y * y, Z * z, m, w, n, k, uv(u, v))


def patch(u, v, x=15, y=28):
    return lambda t, r: uv(u + x * cos(tau * r) * 0.5, v - y * (t - 0.5))


def rim(fn, r, w, m, n=19, k=5):
    tube(fn, r, w, m, n, k)


def loft(p, rows, w, m, box, n=16, k=24, rough=0, exp=1):
    # height, offset along the sagittal plane and two cross-section radii
    x, y, l, d = box

    def at(t, v):
        z, o, rx, ry = profile(rows, t)
        a = tau * v
        u = sin(a)
        g = cos(a)
        frill = 1 + rough * (sin(8 * a + t * 3) + 0.43 * sin(13 * a - 5 * t))
        return (
            p
            + P(
                rx * frill * u * abs(u + 0.000001) ** (exp - 1),
                o + ry * frill * g * abs(g + 0.000001) ** (exp - 1),
                z,
            ),
            w(t) if callable(w) else w,
            uv(x + u * l * 0.5, y + d * (0.5 - t)),
        )

    grid(n, k, at, m)


def velvet(line, r, w, m, u, v, n=17, k=9):
    tube(lambda t: path(line, t), r, w, m, n, k, patch(u, v, 19, 22))


axis = P(0, -0.012, 1.101)
chest = P(0, 0.011, 1.298)
head = P(0, 0.059, 1.968)
joint("Body", axis, chest, "Root")
joint("Spine", chest, head, "Body")
joint("Head", head, head + F * 0.151, "Spine")
joint("Lock", head + P(-0.061, 0.079, 0.092), head + P(-0.096, 0.107, -0.024), "Head")
arms = {}
legs = {}
handle = P(-0.363, 0.161, 1.011)
down = P(-0.382, 0, -0.924).normalized()
side = down.cross(F).normalized()
glass = handle + down * 0.205
for s in sides:
    a = P(s * 0.229, 0.006, 1.678)
    b = P(s * 0.313, -0.007, 1.35)
    c = P(s * 0.357, 0.116, 1.087)
    arms[s] = a, b, c
    joint(f"Sleeve.{s}", a, b, "Spine")
    joint(f"Forearm.{s}", b, c, f"Sleeve.{s}")
    joint(f"Hand.{s}", c, c - Z * 0.109, f"Forearm.{s}")
    joint(f"Cuff.{s}", b, b + 0.093 * F, f"Forearm.{s}")
    a = P(0.119 * s, 0, 1.078)
    b = P(0.145 * s, 0.064, 0.542)
    c = P(0.167 * s, -0.042 - 0.044 * s, 0.11)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Body")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Foot.{s}", c, c + F * 0.137, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.037 * s, 0.093, 0.006),
        head + P(0.037 * s, 0.093, -0.006),
        "Head",
    )
    joint(f"Fall.{s}", P(0.116 * s, 0.086, 1.096), P(0.173 * s, 0.133, 0.741), "Body")
    joint(f"Tail.{s}", P(0.156 * s, -0.136, 1.082), P(0.181 * s, -0.142, 0.592), "Body")
joint("Mirror", handle, glass, "Hand.-1")
joint("Horizon", glass, glass + F * 0.081, "Mirror")
joint("Case", P(0.141, 0.147, 1.223), P(0.141, 0.147, 0.974), "Body")
joint("Watch", P(-0.146, 0.172, 1.139), P(-0.146, 0.172, 1.049), "Body")
for i in range(7):
    joint(f"Road.{i}", axis, axis + Z * 0.114, "Body")
h.sculpt()
C = group("Spine")
W = group("Head")
B = group("Body")
coat = layer("Salt leather", 0.715, 0.089)
hide = layer("Embroidered welt", 0.639, 0.164)
trouser = layer("Quilted linen", 0.812, 0.06)
suede = layer("Boot leather", 0.638, 0.063)
back = layer("Cape", 0.711, 0.043)
finger = layer("Kid gloves", 0.418, 0.137)
lining = layer("Torn lining", 0.726, 0.029)
silver = ink("Patina", (0.156, 0.143, 0.128), 0.372, 0.626)
umber = ink("Walnut", (0.047, 0.027, 0.019), 0.573)
iris = ink("Amber", (0.091, 0.042, 0.017), 0.21, 0.142, 0.053)
pearl = ink("Sclera", (0.241, 0.161, 0.107), 0.371)
gold = ink("Sanded gold", (0.407, 0.243, 0.098), 0.363, 0.726)
coal = ink("Soot", (0.018, 0.013, 0.011), 0.538)
tusk = ink("Topstitch", (0.239, 0.163, 0.094), 0.614)
skin = ink("Complexion", (0.216, 0.12, 0.073), 0.617)
flesh = ink("Rose", (0.149, 0.057, 0.043), 0.526)
mouth = ink("Lip", (0.092, 0.023, 0.017), 0.469)
hair = ink("Chestnut", (0.017, 0.012, 0.01), 0.536)
root = ink("Root", (0.007, 0.006, 0.007), 0.579)
light = ink("Gloss", (0.041, 0.031, 0.024), 0.441)
inkwell = ink("Smoky glass", (0.018, 0.016, 0.017), 0.221, 0.723)


def thread(line, r, w, m, n=13):
    arc(line, lambda t: r * (1 - 0.982 * t), w, m, n, 5)


# Coordinates in half millimetres. The zygoma, tear trough and nasal wing
# are continuous with the side of the skull. No projection crosses the temple.
def radius(z):
    return profile(
        [
            (0.5, 143, 0.7),
            (72, 121, 91),
            (114, 82, 133),
            (143, 48, 167),
            (168, 26, 186),
            (187, 8, 207),
            (193, -4, 214),
            (188, -11, 218),
            (184, -16, 219),
            (181, -19, 217),
            (163, -24, 196),
            (136, -28, 161),
            (86, -31, 109),
            (0.4, -28, 0.5),
        ],
        (z + 269) / 552,
    )


def spot(x, z, w, h):
    return exp(-((x / w) ** 2) - (z / h) ** 2)


def relief(x, z):
    s = 1 if x > 0 else -1
    x = abs(x)
    cheek = 19 * spot(x - 112, z + 68, 58, 49) - 7 * spot(x - 136, z + 124, 32, 38)
    brow = 26 * spot(x - 72, z - 42 - 2 * s, 61, 21) - 24 * spot(x - 78, z, 54, 32)
    bridge = 24 * spot(x, z - 8, 23, 65) + 33 * spot(x, z + 41, 26, 52)
    nose = (
        39 * spot(x, z + 79, 31, 32)
        + 24 * spot(x - 28, z + 86, 17, 17)
        + 16 * spot(x, z + 96, 13, 18)
    )
    chin = 13 * spot(x, z + 237, 64, 29) - 6 * spot(x, z + 239, 9, 19)
    lip = (
        22 * spot(x, z + 153, 76, 42)
        + 4 * spot(x - 11, z + 114, 7, 21)
        - 6 * spot(x, z + 194, 41, 13)
    )
    groove = 4 * spot(x - 14, z - 66, 6, 32) + 3 * spot(x - 81, z + 33, 36, 6)
    return cheek + brow + bridge + nose + chin + lip - groove


mm = 0.000478


def skull(a, z):
    w, y, d = radius(z)
    s = sin(a)
    c = cos(a)
    x = s * w
    return head + mm * P(
        x,
        y
        + c * abs(c + 0.000001) ** (-0.193) * d
        + relief(x, z) * ease((c - 0.156) / 0.632),
        z,
    )


def face(x, z, r=0):
    w, y, d = radius(z)
    return head + mm * P(x, y + d * (1 - (x / w) ** 2) ** 0.4035 + relief(x, z) + r, z)


skin_mesh = ink("Sun and shadow", (1, 1, 1), 0.781)
skin_mesh.use_nodes = True
tree = skin_mesh.node_tree
tone = tree.nodes.new("ShaderNodeVertexColor")
tone.layer_name = "Complexion"
tree.links.new(
    tone.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"]
)
colors = []


def sample(u, v):
    a = tau * (v - 0.5)
    z = -269 + 552 * u
    p = skull(a, z)
    x = abs((p - head).x / mm)
    # Keep freckling out of the lid margins and the hairline.
    light = ease((cos(a) + 0.17) / 0.85)
    warmth = spot(x - 119, z + 79, 43, 48) + 0.5 * spot(x, z + 78, 25, 34)
    shade = (
        0.739
        + 0.278 * light
        - 0.367 * spot(x - 86, z - 6, 56, 43)
        - 0.177 * spot(x, z + 108, 37, 16)
        - 0.098 * spot(x - 148, z + 136, 36, 73)
    )
    shade *= rf(0.963, 1.037)
    colors.append(
        (
            shade * (0.242 + 0.021 * warmth),
            shade * (0.137 - 0.018 * warmth),
            shade * (0.089 - 0.012 * warmth),
            1.0,
        )
    )
    return p, W, (0, 0)


grid(127, 148, sample, skin_mesh)
for s in sides:

    def aperture(u, v):
        x = (35 + 89 * u) * s
        z = -7 + 6 * u + sin(pi * u) * (-10 + 28 * v)
        return face(x, z, 3 + 12 * sin(u * pi) * (0.767 + 0.239 * sin(v * pi)))

    grid(34, 11, lambda u, v: (aperture(u, v), W, (0, 0)), pearl, s > 0)
    eye = aperture(0.485 + 0.041 * s, 0.517)
    normal = P(0.396 * s, 0.918, 0)
    width = P(0.918, -0.396 * s, 0)
    oval(
        eye + normal * 0.0004,
        width * 0.0081,
        Z * 0.0083,
        normal * 0.0018,
        black,
        W,
        28,
        14,
    )
    oval(
        eye + normal * 0.0011,
        width * 0.007,
        Z * 0.0072,
        normal * 0.0014,
        iris,
        W,
        24,
        12,
    )
    oval(
        eye + normal * 0.002, width * 0.0044, Z * 0.0048, normal * 0.001, root, W, 18, 9
    )
    bead(eye + normal * 0.003 + Z * 0.0021 - X * 0.0017, 0.00091, W, sun)
    for j in (0, 1):

        def lid(t, v):
            p = aperture(t, j)
            q = face(
                s * (35 + 89 * t),
                (p.z - head.z) / mm + (19 if j else -17) * sin(pi * t),
                -0.602,
            )
            return p.lerp(q, v) + F * mm * (3.87 * sin(v * pi) * sin(t * pi))

        grid(23, 8, lambda t, v: (lid(t, v), W, (0, 0)), skin, (s > 0) == bool(j))
        rim(
            lambda t: aperture(t, j) + F * 0.00051,
            lambda t: (0.00046 + 0.00097 * sin(t * pi)) * (1 if j else 0.522),
            W if not j else group(f"Lid.{s}"),
            root if j else flesh,
            29,
        )
    for i in range(14):
        t = 0.25 + 0.051 * i
        p = aperture(t, 1)
        thread(
            [p, p + F * 0.0021 + Z * 0.0014, p + P(0.0036 * s, 0.003, 0.003)],
            0.00052,
            W,
            hair,
            4,
        )
    for j in range(31):
        x = 24 + j * 3.391
        z = 33 + 15 * sin(j * pi / 31) + s * 3.7 + rf(-4, 5)
        thread(
            [
                face(s * x, z, 1),
                face(s * (x + 6), z + 6, 4),
                face(s * (x + 17), z + 7 - 0.18 * j, 2),
            ],
            rf(0.0012, 0.0029),
            W,
            rng.choice([hair, root, coal]),
            6,
        )
    for j in range(13):
        x = rf(61, 148)
        z = rf(-91, -39)
        bead(face(x * s, z, 0.9), rf(0.00036, 0.00093), W, umber, 6)
    oval(
        face(29 * s, -96, 4.9),
        X * 0.006 + Z * 0.0018 * s,
        Z * 0.0021,
        F * 0.0019,
        tar,
        W,
    )
    ear = head + P(0.09 * s, -0.001, -0.032)
    oval(ear, X * 0.018, F * 0.019, Z * 0.034, skin, W)
    ring(ear + X * 0.014 * s, F * 0.012 + Z * 0.004, Z * 0.028, 0.005, W, skin, 27)
    oval(ear + X * 0.014 * s, F * 0.012, X * 0.006, Z * 0.022, flesh, W)
    arc(
        [
            ear + P(0.02 * s, d, z)
            for d, z in [
                (0.002, -0.018),
                (0.009, 0.004),
                (0.003, 0.013),
                (-0.005, 0.011),
                (-0.006, -0.003),
            ]
        ],
        0.0025,
        W,
        skin,
    )
    bead(ear + P(0.018 * s, 0.003, -0.022), 0.0037, W, brass)
    ring(ear + P(0.015 * s, 0.003, -0.029), F * 0.006, Z * 0.009, 0.0015, W, gold, 17)


def lips(t, v, j):
    x = 119 * (t - 0.5)
    z = (
        -155
        - 11 * (2 * t - 1) ** 2
        + sin(pi * t) * ((16 - 3 * cos(5 * pi * (t - 0.5))) if j else -19) * v
    )
    return face(x, z, sin(pi * t) * (7.2 + 5 * sin(pi * v) - 7 * v**4))


for j in (0, 1):
    grid(
        31, 11, lambda t, v: (lips(t, v, j), W, (0, 0)), mouth if j else flesh, bool(j)
    )
rim(lambda t: lips(t, 0, 1) + F * 0.0006, 0.00057, W, tar, 31)


# Swept crown. A separate lock responds to motion without crossing the eyes.
def cap(a, t):
    c = cos(a)
    edge = max(-147, -24 + 207 * c - 19 * c * c + 18 * sin(3 * a) - 13 * sin(2 * a))
    z = 282 + (edge - 282) * t**1.513
    return skull(a, z).lerp(head, -0.083)


grid(31, 61, lambda t, v: (cap(v * tau, t), W, (0, 0)), hair, True)
for i in range(163):
    a = tau * i / 163
    drift = -0.37 + 0.36 * cos(a) + rf(-0.21, 0.18)
    line = [
        cap(a + drift * (1 - t), t).lerp(head, -rf(0.003, 0.037))
        for t in (0.222, 0.337, 0.487, 0.664, 0.823, 1)
    ]
    line.append(line[-1] + P(0.013 * sin(a), -0.019, -0.022 * rf(0.51, 1.63)))
    thread(line, rf(0.002, 0.0061), W, rng.choice([hair, coal, root, root]), 18)
    thread([p.lerp(head, -0.021) for p in line], 0.00071, W, light, 17)
for i in range(27):
    t = i / 26
    line = [
        head + P(x, d, z)
        for x, d, z in [
            (0.019 + 0.018 * t, -0.006, 0.099),
            (0.039 - 0.019 * t, 0.042, 0.128 + 0.01 * sin(6 * t)),
            (0.01 - 0.017 * t, 0.076, 0.122 + 0.01 * cos(t * 7)),
            (-0.029 - 0.038 * t, 0.096 - 0.023 * t, 0.088 + 0.012 * sin(t * 9)),
            (-0.064 - 0.031 * t, 0.087 - 0.033 * t, 0.058 + 0.016 * cos(t * 7)),
            (-0.083 - 0.018 * t, 0.072 - 0.055 * t, 0.017 + 0.013 * cos(t * 9)),
            (-0.074 - 0.026 * t, 0.092 - 0.057 * t, -0.016 - 0.059 * t),
        ]
    ]
    thread(
        line,
        rf(0.0013, 0.0049),
        group("Lock"),
        rng.choice([root, hair, coal, hair]),
        22,
    )
    thread([p + F * 0.0027 for p in line], 0.00063, group("Lock"), light, 21)
for i in range(13):
    t = i / 13
    line = [
        head + P(x, d, z)
        for x, d, z in [
            (0.035, 0.038, 0.104),
            (0.026, 0.077, 0.122),
            (0.007, 0.099, 0.108),
            (-0.017 - 0.02 * t, 0.114, 0.072),
            (-0.022 - 0.038 * t, 0.101, 0.059 + 0.017 * t),
        ]
    ]
    thread(line, 0.0017, group("Lock"), rng.choice([root, hair, coal]), 16)
loft(
    V(),
    [
        (1.651, 0, 0.116, 0.086),
        (1.733, 0.021, 0.074, 0.068),
        (1.831, 0.039, 0.061, 0.063),
        (1.932, 0.04, 0.072, 0.072),
    ],
    lambda t: h.mix("Spine", "Head", ease((t - 0.32) / 0.61)),
    skin,
    (0, 0, 0, 0),
    18,
)
for s in sides:
    for i in range(11):
        k = i / 11
        line = [
            head + P(s * x, d, z)
            for x, d, z in [
                (0.023, 0.042, 0.117),
                (0.057, 0.069, 0.098),
                (0.073 + 0.012 * k, 0.079 - 0.046 * k, 0.054),
                (0.089 + 0.004 * k, 0.049 - 0.038 * k, 0.021),
                (0.094 - 0.017 * k, 0.033 + 0.037 * k, -0.023),
                (0.087 - 0.022 * k, 0.048 + 0.047 * k, -0.091 + 0.042 * k),
            ]
        ]
        if s > 0:
            line = line[:-1]
        thread(
            line,
            rf(0.0011, 0.0028),
            W if s > 0 else group("Lock"),
            rng.choice([hair, root, hair, coal]),
            16,
        )
    for i in range(17):
        a = s * rf(2.26, 3.14)
        p = cap(a, 0.786)
        line = [
            p,
            p + P(0.016 * s, -0.014, -0.047),
            p + P(0.022 * s, -0.016, -0.071),
            p + P(0.031 * s, -0.034, -0.092),
        ]
        thread(line, rf(0.0017, 0.004), W, rng.choice([root, hair, coal]), 12)
# Folded greatcoat, asymmetric front closure and long split tails.
loft(
    V(),
    [
        (1.044, 0, 0.196, 0.149),
        (1.144, 0, 0.179, 0.157),
        (1.29, 0, 0.152, 0.129),
        (1.381, 0, 0.164, 0.138),
        (1.541, 0.018, 0.201, 0.156),
        (1.646, 0, 0.219, 0.139),
        (1.718, 0, 0.191, 0.107),
        (1.768, 0, 0.083, 0.082),
    ],
    lambda t: h.mix("Body", "Spine", ease((t - 0.152) / 0.391)),
    coat,
    (529, 463, 96, 123),
    29,
    54,
    0.039,
)


def fall(t, v, s, outer):
    a = 0.075 + 0.049 * (1 - t) + v * (pi - 0.146)
    x = sin(a) * s
    end = (
        0.394
        + 0.221 * cos(a)
        + 0.144 * (1 - v)
        - 0.139 * outer
        + 0.174 * (s < 0) * (1 - v)
    )
    if v > 0.35:
        end = max(0.304 + 0.046 * (s < 0), end) + 0.034 * cos(4 * a)
    r = (
        0.19
        + (0.123 + 0.032 * outer) * (1 - t)
        + 0.014 * sin(8 * a + 0.041 * t)
        + 0.012 * outer
    )
    return P(x * r, cos(a) * r * 0.876 - 0.016 * (1 - t), end + (1.221 - end) * t)


def falls(t, v, s):
    return (
        h.mix(f"Fall.{s}", f"Tail.{s}", ease((v - 0.331) / 0.314))
        if t < 0.673
        else h.mix(
            f"{'Fall' if v<.5 else 'Tail'}.{s}", "Body", ease((t - 0.673) / 0.327)
        )
    )


for s in sides:
    for outer in (0, 1):

        def point(t, v):
            return fall(t, v, s, outer)

        grid(
            38,
            54,
            lambda t, v: (
                point(t, v),
                falls(t, v, s),
                (
                    uv(603 + 48 * sin(v * tau * 2), 1094 - 338 * t)
                    if outer
                    else uv(559 + 34 * sin(v * tau), 1057 - 284 * t)
                ),
            ),
            back if outer else lining,
            s < 0,
        )
        for j in (0.009, 0.023):
            rim(
                lambda v: point(j, v),
                0.0022,
                lambda v: falls(j, v, s),
                tusk if outer else umber,
                65,
            )
            rim(lambda t: point(t, j), 0.002, lambda t: falls(t, j, s), tusk, 36)
        for i in range(24):
            t = i / 24
            arc(
                [point(t, 0.017) + F * 0.003, point(t + 0.018, 0.017) + F * 0.003],
                0.0011,
                falls(t, 0.017, s),
                tusk,
                3,
                4,
            )

    def lapel(t, v):
        return P(
            s * (0.051 + 0.146 * t + 0.049 * v),
            0.185 - 0.083 * t * t - 0.024 * v,
            1.421 + 0.271 * t + 0.076 * v,
        )

    grid(17, 9, lambda t, v: (lapel(t, v), C, uv(374 + 39 * v, 392 - 58 * t)), coat)
    for j in (0, 1):
        rim(lambda t: lapel(t, j), 0.003, C, silver, 21)
    for i in range(3):
        p = lapel(0.68 + 0.111 * i, 0.767)
        bead(p, 0.007, C, brass)


def collar(t, v):
    a = 0.7 + 2.442 * v
    return P(
        (0.109 + 0.071 * t) * sin(a),
        (0.097 + 0.04 * t) * cos(a),
        1.651 + t * (0.169 - 0.046 * cos(a)),
    )


for s in sides:

    def edge(t, v):
        q = collar(t, v)
        q.x *= s
        return q

    grid(
        14,
        26,
        lambda t, v: (edge(t, v), C, uv(414 + 42 * v, 295 - 29 * t)),
        hide,
        s < 0,
    )
    for j in (0, 1):
        rim(lambda t: edge(t, j), 0.003, C, silver)
        rim(lambda t: edge(j, t), 0.003, C, silver)
loft(
    P(0, 0.028, 1.683),
    [(-0.024, 0, 0.106, 0.099), (0.061, 0, 0.091, 0.096), (0.116, 0, 0.078, 0.085)],
    C,
    coat,
    (493, 259, 57, 23),
    18,
    36,
    0.026,
)
for i in range(4):
    ring(
        P(0, 0.026, 1.72 + i * 0.017),
        X * (0.098 - i * 0.006),
        F * (0.095 - 0.003 * i),
        0.003,
        C,
        coal,
        38,
    )


def strap(line, w, r, m=umber):
    def edge(t, v):
        p = path(line, t)
        d = path(line, min(1, t + 0.001)) - path(line, max(0, t - 0.001))
        return p + d.cross(F).normalized() * r * (v * 2 - 1)

    grid(23, 7, lambda t, v: (edge(t, v), w, uv(437 + 29 * v, 656 - 29 * t)), hide)
    for j in (0, 1):
        rim(lambda t: edge(t, j), 0.0023, w, m, 27)


strap(
    [
        P(-0.181, 0.124, 1.206),
        P(-0.093, 0.183, 1.381),
        P(0.047, 0.215, 1.551),
        P(0.176, 0.093, 1.754),
    ],
    C,
    0.022,
)
strap(
    [
        P(0.158, 0.124, 1.219),
        P(0.019, 0.171, 1.297),
        P(-0.116, 0.17, 1.398),
        P(-0.204, 0.103, 1.547),
    ],
    C,
    0.016,
)
for j in range(3):

    def belt(t, v):
        a = t * tau
        return P(
            0.208 * sin(a),
            0.187 * cos(a),
            1.136 + 0.046 * j + 0.036 * (v - 0.5) + (0.065 - 0.044 * j) * sin(a),
        )

    grid(
        63,
        7,
        lambda t, v: (belt(t, v), B, uv(426 + 45 * v, 632 - 22 * sin(3 * tau * t))),
        finger,
    )
    for v in (0, 1):
        rim(lambda t: belt(t, v), 0.0016, B, brass, 59)
    for i in range(18):
        bead(belt(i / 18, 0.5), 0.0039, B, bronze)


def panel(p, x, y, z, w, m):
    for s in sides:
        for u, v, d in ((x, y, z), (y, z, x), (z, x, y)):
            grid(
                3,
                3,
                lambda t, r: (p + s * d + (2 * t - 1) * u + (2 * r - 1) * v, w, (0, 0)),
                m,
                u.cross(v).dot(d) * s > 0,
            )


def bezel(p, x, y, z, w):
    panel(p, x, y, z, w, inkwell)
    for s in sides:
        arc([p + s * x + y + z, p + s * x - y + z], 0.004, w, brass)
        arc([p + x + s * y + z, p - x + s * y + z], 0.004, w, brass)
        for j in sides:
            bead(p + s * x + j * y + z, 0.006, w, gold)


for i in range(2):
    p = P(0.061 - 0.052 * i, 0.223, 1.581 - 0.104 * i)
    x = X * 0.058 + Z * 0.021
    y = Z * 0.058 - X * 0.021
    bezel(p, x, y, F * 0.008, C)
    if i == 0:
        oval(p + F * 0.01, X * 0.052, F * 0.008, Z * 0.052, inkwell, C)
        ring(p + F * 0.012, X * 0.052, Z * 0.052, 0.004, C, gold, 31)
    else:
        for s in sides:
            arc(
                [p + F * 0.011 + x + s * y, p + F * 0.011 - x - s * y],
                0.0013,
                C,
                silver,
            )
case = group("Case")
p = P(0.188, 0.181, 1.107)
panel(p, X * 0.114, Z * 0.136, F * 0.042, case, umber)
for i in range(2):
    for j in range(2):
        q = p + P((i - 0.5) * 0.102, 0.05, (j - 0.5) * 0.119)
        bezel(q, X * 0.048, Z * 0.057, F * 0.007, case)
        ring(q + X * 0.048, F * 0.009, Z * 0.011, 0.003, case, gold, 12)
for i in range(4):
    ring(
        p + P(0.045, 0.006, -0.143 - 0.018 * i),
        X * 0.01 if i % 2 else F * 0.01,
        Z * 0.016,
        0.003,
        case,
        brass,
        12,
    )
q = p + P(0.045, 0.006, -0.287)
panel(q, X * 0.029, Z * 0.079, F * 0.023, case, bronze)
for i in (-1, 0, 1):
    ring(q + Z * 0.069 * i, X * 0.041, F * 0.03, 0.003, case, gold, 17)
watch = group("Watch")
p = P(-0.146, 0.183, 1.072)
arc([p, p + Z * 0.071], 0.004, watch, brass)
oval(p, X * 0.033, F * 0.009, Z * 0.033, pearl, watch)
ring(p + F * 0.007, X * 0.033, Z * 0.033, 0.004, watch, brass)
for i in range(12):
    d = X * cos(i * pi / 6) + Z * sin(i * pi / 6)
    arc([p + F * 0.011 + d * 0.024, p + F * 0.011 + d * 0.031], 0.0013, watch, tar, 4)
arc(
    [p + P(0.021, 0.011, 0.013), p + F * 0.011, p + P(-0.009, 0.011, 0.017)],
    0.0019,
    watch,
    black,
    7,
)
# Long pen case and double keeper by the watch. Uneven metal edge around
# the polished glass picks up warm reflections against the cold leather.
p = P(-0.191, 0.152, 1.132)
for i in range(9):
    ring(
        p - Z * (0.016 * i),
        X * 0.01 if i % 2 else F * 0.01,
        Z * 0.012,
        0.0027,
        watch,
        brass,
        14,
    )
velvet([p - Z * 0.129, p - X * 0.071 - Z * 0.411], 0.017, watch, finger, 389, 721)
for i in (0, 1, 2, 7, 8):
    ring(
        p - X * 0.069 * i / 8 - Z * (0.131 + i * 0.034),
        X * 0.018,
        F * 0.019,
        0.0027,
        watch,
        brass,
        17,
    )
for i in (-1, 1):
    q = P(0.188 + 0.103 * i, 0.231, 1.107)
    for j in (-1, 1):
        panel(q + Z * 0.116 * j, X * 0.01, Z * 0.018, F * 0.012, case, bronze)
        bead(q + Z * 0.116 * j + F * 0.014, 0.005, case, gold)
    arc([q + F * 0.004 + Z * 0.106, q + F * 0.004 - Z * 0.106], 0.003, case, brass)
    arc([q + F * 0.004 + Z * 0.071, q + F * 0.004 + Z * 0.021], 0.006, case, bronze)
for i in range(5):
    p = P(-0.032 + 0.019 * i, 0.19, 1.375 + 0.041 * i)
    bead(p, 0.006, C, brass)
# Boots retain the volume of the ankle beneath the crossover lacing.
for s in sides:
    upper = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    shoe = group(f"Foot.{s}")
    a, b, c = legs[s]
    velvet(
        [a, b],
        lambda t: 0.114 - 0.04 * t + 0.006 * sin(53 * t),
        upper,
        trouser,
        447,
        942,
        36,
        29,
    )
    velvet(
        [b, c],
        lambda t: path([0.074, 0.079, 0.061, 0.049, 0.056], t) + 0.004 * sin(46 * t),
        shin,
        suede,
        635,
        1259,
        36,
        27,
    )
    ellipse(b, 0.076, 0.076, 0.08, shin, trouser, 449, 1001)
    for i in range(4):

        def lace(t):
            r = [0.081, 0.079, 0.074, 0.061][i] + 0.004 * sin(t * tau)
            return b.lerp(c, 0.115 + 0.21 * i + 0.061 * s * cos(t * tau + i)) + P(
                r * sin(t * tau), r * cos(t * tau), 0
            )

        rim(lace, 0.009, shin, umber, 32)
        rim(lambda t: lace(t) + Z * 0.007, 0.0016, shin, tusk, 31)
        panel(lace(0.241 * s), X * 0.004, Z * 0.013, F * 0.018, shin, brass)
    loft(
        c,
        [
            (-0.11, 0.052, 0.068, 0.139),
            (-0.093, 0.052, 0.074, 0.148),
            (-0.078, 0.052, 0.071, 0.148),
            (-0.049, 0.048, 0.071, 0.141),
            (-0.024, 0.027, 0.067, 0.107),
            (0.027, 0.006, 0.053, 0.059),
            (0.049, 0, 0.051, 0.056),
        ],
        shoe,
        suede,
        (429, 1421, 68, 39),
        19,
        32,
        0.017,
        0.796,
    )
    oval(c + P(0, 0.051, -0.095), X * 0.076, F * 0.149, Z * 0.015, coal, shoe, 27, 11)
    for i in range(2):
        ring(
            c + P(0, 0.05, -0.087 + i * 0.008),
            X * 0.074,
            F * 0.146,
            0.0022,
            shoe,
            tusk,
            39,
        )
    for i in range(4):
        q = c + P(0, 0.112 - 0.028 * i, -0.033 + 0.014 * i)
        arc(
            [q + P(0.059 * s, 0, -0.024), q + Z * 0.007, q + P(-0.059 * s, 0, -0.024)],
            0.003,
            shoe,
            umber,
        )
    a, b, c = arms[s]
    upper = group(f"Sleeve.{s}")
    lower = group(f"Forearm.{s}")
    cuff = group(f"Cuff.{s}")
    hand = group(f"Hand.{s}")
    ellipse(a, 0.086, 0.088, 0.087, upper, coat, 666, 396)
    sleeve = [a, a.lerp(b, 0.436), b, b.lerp(c, 0.457), c]
    tube(
        lambda t: path(sleeve, t),
        lambda t: path([0.084, 0.086, 0.068, 0.062, 0.041], t) + 0.006 * sin(63 * t),
        lambda t: h.mix(f"Sleeve.{s}", f"Forearm.{s}", ease((t - 0.388) / 0.228)),
        coat,
        42,
        27,
        patch(676, 418, 57, 103),
    )
    d = (c - b).normalized()
    x = d.cross(F).normalized()
    y = d.cross(x).normalized()

    def wrist(t, v):
        r = 0.051 + 0.019 * t + 0.003 * cos(8 * v * tau)
        return c.lerp(b, 0.058 + 0.647 * t) + r * (x * cos(v * tau) + y * sin(v * tau))

    grid(
        19,
        26,
        lambda t, v: (wrist(t, v), cuff, uv(724 + 49 * sin(tau * v), 681 - 82 * t)),
        hide,
    )
    for j in (0.011, 0.076, 0.961):
        rim(lambda t: wrist(j, t), 0.0027, cuff, silver, 29)
    for j in range(7):
        bead(wrist(0.143 + j * 0.118, 0.431), 0.004, cuff, brass)

    def guard(t, v):
        a = pi * (v - 0.5)
        return arms[s][0].lerp(b, t * 0.61) + P(
            0.106 * s * cos(a), 0.104 * sin(a), 0.073 - 0.018 * cos(a)
        )

    grid(
        19,
        24,
        lambda t, v: (guard(t, v), upper, uv(668 + 39 * sin(v * pi), 316 + 61 * t)),
        coat,
        s < 0,
    )
    for j in (0, 1):
        rim(lambda t: guard(t, j), 0.003, upper, brass)
        rim(lambda t: guard(j, t), 0.003, upper, silver)
        for i in range(6):
            bead(guard(j, 0.117 + 0.156 * i), 0.005, upper, brass)
    if s < 0:
        # Closed glove with the handle running through all four finger curls.
        oval(
            handle + P(-0.018, -0.028, 0.019),
            X * 0.041,
            F * 0.032,
            Z * 0.064,
            coal,
            hand,
        )
        for i in range(4):
            q = handle + down * (0.024 * i - 0.042)
            points = [
                q + P(-0.021, -0.031, 0.004),
                q + P(-0.032, 0.004, 0.007),
                q + P(-0.011, 0.024, 0.003),
                q + P(0.013, 0.018, -0.007),
                q + P(0.021, -0.003, -0.009),
            ]
            velvet(points, lambda t: 0.013 - 0.0035 * t, hand, finger, 273, 788, 14, 8)
            ring(
                points[1],
                X * 0.012,
                Z * 0.013,
                0.0018,
                hand,
                brass if i == 1 else umber,
                12,
            )
        velvet(
            [
                c,
                handle + P(0.021, -0.027, 0.028),
                handle + P(0.031, 0.009, 0.033),
                handle + P(0.011, 0.017, 0.011),
            ],
            0.015,
            hand,
            finger,
            278,
            791,
        )
    else:
        p = c + P(0.004, 0.013, -0.056)
        oval(p, X * 0.039, F * 0.048, Z * 0.059, coal, hand)
        for i in range(4):
            q = p + P(0, 0.023 * (i - 1.5), -0.029)
            points = [
                q,
                q + P(0.004, 0.014, -0.033),
                q + P(-0.009, 0.017, -0.066),
                q + P(-0.029, 0.016, -0.084 + 0.006 * abs(i - 1.5)),
            ]
            velvet(points, lambda t: 0.014 - 0.004 * t, hand, finger, 745, 784, 16, 9)
            for j in (1, 2):
                ring(points[j], X * 0.012, F * 0.013, 0.0015, hand, umber, 11)
        velvet(
            [
                p,
                p + P(-0.021, 0.034, 0.004),
                p + P(-0.041, 0.051, -0.021),
                p + P(-0.041, 0.051, -0.047),
            ],
            0.015,
            hand,
            finger,
            739,
            774,
        )
# Hand mirror. The lower glass carries the last horizon beyond Sable Reach.
M = group("Mirror")
H = group("Horizon")
rim(lambda t: handle + down * (0.123 * t - 0.028), 0.012, M, bronze, 13, 14)
for i in range(5):
    ring(handle + down * (0.033 * i - 0.037), X * 0.014, F * 0.014, 0.003, M, gold, 17)
arc(
    [
        handle - down * 0.017,
        handle - down * 0.041 + F * 0.008,
        handle - down * 0.04 - F * 0.017,
        handle - down * 0.003 - F * 0.029,
    ],
    0.005,
    M,
    brass,
)
panel(handle + down * 0.092, side * 0.019, F * 0.016, down * 0.02, M, brass)
oval(glass, X * 0.098, F * 0.009, Z * 0.098, inkwell, M, 48, 22)
for j in (0, 1):
    ring(glass + F * (0.006 - 0.012 * j), X * 0.099, Z * 0.099, 0.006, M, brass, 54, 9)
    ring(glass + F * (0.008 - 0.016 * j), X * 0.092, Z * 0.092, 0.0015, M, gold, 54)
for i in range(12):
    a = tau * i / 12
    p = glass + P(0.099 * sin(a), 0.011, 0.099 * cos(a))
    bead(p, 0.003, M, gold)
    arc([p + X * 0.001, p - X * 0.001], 0.0008, M, tar, 4)
sunset = ink("Sundown", (0.792, 0.581, 0.326), 0.216, 0.109, 1.331)
road = ink("Glasswood", (0.142, 0.316, 0.309), 0.186, 0.173, 0.511)
arc(
    [
        glass + P(-0.091, 0.009, -0.009),
        glass + P(0, 0.01, -0.009),
        glass + P(0.091, 0.009, -0.009),
    ],
    0.0011,
    H,
    sunset,
)
bead(glass + P(-0.032, 0.011, -0.009), 0.003, H, sunset)
for j in range(24):
    x = rf(-0.082, 0.082)
    arc(
        [glass + P(x, 0.009, -0.008), glass + P(x, 0.009, rf(-0.007, -0.003))],
        0.00067,
        H,
        silver,
        4,
    )
# Seven slices of a second road. Shrink all but the leading reflection
# before the cartographer pulls her wrist back across the strap.
dormant = len(h.verts)
for i in range(7):
    w = group(f"Road.{i}")
    r = 0.392 - 0.021 * i

    def arch(t):
        a = t * pi
        return axis + P(-r * cos(a), 0.008 * sin(a * 5), r * sin(a) - r * 0.432)

    rim(arch, lambda t: 0.011 * sin(t * pi) ** 0.477 + 0.002, w, road, 31, 8)
    rim(lambda t: arch(t) + Z * 0.01, 0.0028, w, sunset, 28)
    arc([axis - X * r, axis, axis + X * r], 0.003, w, sunset, 13)
    for j in range(15):
        p = axis + P(r * rf(-0.961, 0.961), rf(-0.032, 0.032), 0)
        q = p + P(rf(-0.014, 0.014), rf(-0.017, 0.017), rf(0.022, 0.138))
        arc([p, q], lambda t: 0.005 * (1 - 0.974 * t), w, road, 5, 4)
        bead(q, 0.003, w, sunset, 6)
    for side in (-1, 1):
        p = axis + P(side * r * 0.618, 0, -0.135)
        q = axis + P(side * r * 0.312, 0, 0)
        arc([p, q], 0.003, w, sunset, 7, 5)
# The unposed asset must also keep every reflection beneath the waistcoat.
for i in range(dormant, len(h.verts)):
    h.verts[i] = axis.lerp(h.verts[i], 0.09765625)
h.finish("Through the glasswood")
mesh = next(o.data for o in bpy.context.scene.objects if o.type == "MESH")
attr = mesh.color_attributes.new(name="Complexion", type="FLOAT_COLOR", domain="POINT")
attr.data.foreach_set(
    "color",
    [v for color in colors for v in color] + [1.0] * (4 * (len(h.verts) - len(colors))),
)
counts = (118, 44, 86, 24, 102, 78)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def weigh(*args):
        return beat("Attack", *(v / 86 for v in args))

    def size(label, x):
        bone = rig.pose.bones[label]
        bone.scale = (max(0.0001, x),) * 3
        bone.keyframe_insert("scale", frame=frame)

    breath = sin(p) * (name == "Idle")
    snort = beat("Idle", 0.187, 0.336, 0.419, 0.676)
    blink = beat("Idle", 0.221, 0.256, 0.271, 0.315) + beat(
        "Idle", 0.719, 0.757, 0.779, 0.821
    )
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    tuck = weigh(2, 16, 21, 36)
    sight = weigh(10, 28, 32, 45)
    thrust = weigh(29, 39, 45, 64)
    clang = weigh(39, 47, 49, 57)
    settle = weigh(50, 61, 66, 86)
    rattle = weigh(41, 46, 49, 57) * sin(p * 9)
    wound = beat("Hit", 0, 0.231, 0.266, 0.764)
    sag = beat("Hit", 0.293, 0.618, 0.681, 1)
    nod = beat("Victory", 0, 0.213, 0.272, 0.55)
    feast = beat("Victory", 0.137, 0.46, 0.661, 0.948)
    bark = beat("Victory", 0.356, 0.484, 0.582, 0.763)
    slump = beat("Yield", 0, 0.411)
    kneel = beat("Yield", 0.324, 0.878)
    swing = (
        0.041 * breath
        + 0.167 * step
        + 0.138 * tuck
        - 0.191 * sight
        + 0.251 * thrust
        - 0.238 * settle
        + 0.041 * rattle
        - 0.295 * wound
        + 0.146 * sag
        + 0.126 * nod
        - 0.194 * feast
        + 0.146 * slump
        - 0.108 * kneel
    )
    shift = P(
        0.033 * step
        + 0.021 * tuck
        - 0.048 * thrust
        + 0.082 * wound
        - 0.037 * feast
        + 0.053 * kneel,
        0.011 * breath
        - 0.031 * tuck
        + 0.116 * thrust
        - 0.046 * settle
        - 0.103 * wound
        - 0.039 * slump
        - 0.037 * kneel,
        -0.013 * snort
        - 0.024 * abs(step)
        - 0.052 * tuck
        - 0.061 * thrust
        - 0.028 * settle
        - 0.051 * sag
        - 0.046 * nod
        - 0.043 * slump
        - 0.041 * kneel,
    )
    turn = Q(
        Z,
        0.077 * step
        - 0.094 * tuck
        + 0.048 * thrust
        - 0.136 * wound
        + 0.132 * feast
        - 0.093 * slump,
    )
    spine = Q(
        X,
        0.023 * breath
        + 0.046 * snort
        + 0.039 * bob
        + 0.088 * tuck
        - 0.146 * sight
        + 0.228 * thrust
        - 0.038 * settle
        - 0.191 * wound
        + 0.177 * sag
        + 0.143 * nod
        - 0.154 * feast
        + 0.116 * slump
        + 0.196 * kneel,
    ) @ Q(
        Z,
        -0.168 * step
        - 0.155 * tuck
        - 0.203 * thrust
        - 0.177 * settle
        - 0.161 * wound
        + 0.203 * feast
        + 0.172 * kneel,
    )
    headq = (
        Q(
            Z,
            0.149 * breath
            - 0.212 * snort
            + 0.077 * step
            + 0.118 * tuck
            - 0.238 * sight
            + 0.109 * thrust
            + 0.19 * settle
            + 0.218 * wound
            - 0.164 * feast
            + 0.208 * kneel,
        )
        @ Q(
            X,
            0.059 * breath
            + 0.17 * snort
            + 0.044 * bob
            + 0.117 * tuck
            + 0.174 * sight
            - 0.171 * thrust
            + 0.071 * settle
            + 0.021 * rattle
            - 0.227 * wound
            + 0.262 * sag
            + 0.199 * nod
            - 0.187 * bark
            + 0.174 * slump
            + 0.152 * kneel,
        )
        @ Q(
            Y,
            0.081 * snort
            - 0.083 * step
            + 0.114 * sight
            - 0.131 * clang
            + 0.263 * wound
            - 0.134 * feast
            + 0.129 * slump,
        )
    )
    key("Root")
    key("Body", turn, shift)
    key("Spine", spine)
    key("Head", headq)
    for s in sides:
        key(
            f"Lid.{s}",
            shift=-Z * 0.009 * (blink + 0.83 * wound + 0.65 * clang + 0.87 * slump),
        )
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.421)
        stride = (
            0.114
            * (2 * ease(v) - 1 if phase < 0.421 else 1 - 2 * (phase - 0.421) / 0.579)
            * (name == "Move")
        )
        lift = (
            0.068 * sin(pi * v) * (name == "Move")
            + 0.127 * wound * (s < 0)
            + 0.086 * nod * (s > 0)
        )
        target = c + P(
            0.087 * s * kneel,
            stride - 0.099 * slump * (s < 0) - 0.099 * wound * (s < 0),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.153 * s, 1, 0)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted() @ Q(X, 0.781 * lift))
        key(
            f"Fall.{s}",
            Q(
                X,
                -0.461 * max(0, stride)
                - 0.371 * lift
                - 0.073 * thrust
                - 0.031 * slump
                - 0.019 * kneel,
            )
            @ Q(Y, -s * (0.083 * thrust + 0.097 * kneel)),
        )
        key(
            f"Tail.{s}",
            Q(X, 0.114 * swing + 0.063 * thrust + 0.062 * slump)
            @ Q(Y, -0.097 * s * abs(step)),
        )
        a, b, c = arms[s]
        if s < 0:
            u = Q(
                Y,
                0.093 * step
                + 0.193 * tuck
                + 0.063 * sight
                + 0.134 * thrust
                + 0.232 * wound
                + 0.161 * feast
                + 0.281 * kneel,
            ) @ Q(
                X,
                0.069 * breath
                + 0.143 * step
                - 0.361 * tuck
                - 1.241 * sight
                - 1.478 * thrust
                - 0.117 * settle
                + 0.31 * wound
                - 1.247 * feast
                + 0.144 * kneel,
            )
            v = Q(
                X,
                -0.051 * breath
                - 0.122 * step
                - 0.65 * tuck
                - 0.872 * sight
                + 0.016 * thrust
                + 0.152 * rattle
                - 0.425 * wound
                - 0.913 * feast
                + 0.148 * slump,
            )
            grasp = (
                Q(
                    X,
                    0.16 * breath
                    + 0.32 * step
                    - 0.86 * tuck
                    - 0.37 * sight
                    - 0.148 * thrust
                    + 0.104 * rattle
                    + 0.372 * wound
                    - 0.273 * feast
                    + 0.23 * slump,
                )
                @ Q(
                    Y,
                    -0.41 * swing
                    - 0.54 * sight
                    - 0.469 * thrust
                    + 0.245 * settle
                    - 0.592 * feast,
                )
                @ Q(
                    Z,
                    -0.11 * breath
                    + 0.2 * step
                    - 0.37 * tuck
                    + 0.44 * sight
                    - 0.512 * feast,
                )
            )
            key("Mirror")
            key(
                "Horizon",
                Q(
                    Y,
                    -0.21 * breath
                    + 0.27 * tuck
                    - 0.36 * sight
                    + 0.12 * rattle
                    - 0.54 * feast,
                ),
            )
            reflection = (
                axis
                + shift
                + turn
                @ (chest - axis + spine @ (a - chest + u @ (b - a + v @ (c - b))))
                + grasp @ (glass - c)
            )
        else:
            u = Q(
                Y,
                -0.057 * breath
                - 0.231 * step
                - 0.117 * tuck
                - 0.17 * sight
                - 0.631 * thrust
                - 0.43 * wound
                - 0.291 * feast
                - 0.321 * kneel,
            ) @ Q(
                X,
                -0.063 * breath
                - 0.231 * step
                - 0.24 * tuck
                - 0.317 * sight
                + 0.544 * thrust
                - 0.137 * settle
                - 0.194 * wound
                - 0.728 * feast
                + 0.117 * slump,
            )
            v = Q(
                X,
                0.037 * breath
                - 0.167 * snort
                + 0.076 * step
                - 0.847 * tuck
                - 0.82 * sight
                - 0.207 * thrust
                - 0.364 * wound
                - 0.473 * nod
                - 0.968 * feast
                + 0.166 * kneel,
            )
            grasp = (
                turn
                @ spine
                @ u
                @ v
                @ Q(Y, 0.692 * swing)
                @ Q(X, 0.158 * thrust - 0.313 * nod + 0.271 * slump)
            )
        key(f"Sleeve.{s}", u)
        key(f"Forearm.{s}", v)
        key(f"Hand.{s}", (turn @ spine @ u @ v).inverted() @ grasp)
        key(f"Cuff.{s}", Q(X, 0.139 * swing))
    key(
        "Watch",
        Q(X, -0.761 * swing - 0.172 * thrust - 0.144 * kneel) @ Q(Y, 0.18 * step),
    )
    key(
        "Case",
        Q(X, -0.233 * swing - 0.11 * thrust - 0.071 * slump) @ Q(Y, -0.031 * step),
    )
    key(
        "Lock",
        Q(X, 0.311 * swing - 0.072 * clang)
        @ Q(Y, 0.068 * breath + 0.098 * step - 0.138 * wound),
    )
    for i in range(7):
        amount = weigh(29 + i, 35 + 2 * i, 39 + 2 * i, 49 + 2 * i)
        sweep = weigh(29 + i, 35 + 2 * i, 49 + 2 * i, 67 + 2 * i)
        end = P(0, 1.13 + i * 0.175, 0.98 - 0.023 * (6 - i))
        point = reflection.lerp(end, sweep) + Z * 0.114 * sin(sweep * pi)
        label = f"Road.{i}"
        key(
            label,
            turn.inverted() @ Q(Y, 0.093 * sin(3 * p + i)),
            turn.inverted() @ (point - axis - shift) if amount else V(),
        )
        size(label, amount * 10.24)


bake(rig, counts, pose)
