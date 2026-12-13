"""Griff Thatcham · Moon loaf.
blender -b -t 1 -P griff.py -- /tmp/griff_thatcham/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos

sys.path.insert(0, str(Path(__file__).parent))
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
rng = random.Random(1741)
rf = rng.uniform
art = (
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/griff_thatcham.png"
)
h.front = scale = paint("Bread weigher", art)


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
    return u / 510, 1 - v / 765


arm = bpy.data.armatures.new("Midnight measure")
rig = h.rig = bpy.data.objects.new("Griff Thatcham", arm)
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


axis = P(0, 0, 0.911)
chest = P(0, 0, 1.143)
head = P(0, 0.046, 1.697)
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, head, "Pelvis")
joint("Head", head, head + Z * 0.127, "Chest")
joint("Jaw", head + P(0, 0.061, -0.044), head + P(0, 0.181, -0.083), "Head")
arms = {}
legs = {}
fingers = {}
scalehook = P(-0.122, 0.486, 1.333)
beam = scalehook - Z * 0.126
for s in sides:
    a = P(s * 0.314, 0, 1.399)
    b = P(s * 0.41, 0.09, 1.131)
    c = P(-0.231, 0.397, 1.315) if s < 0 else P(0.311, 0.341, 0.966)
    arms[s] = a, b, c
    grip = scalehook if s < 0 else c + P(-0.027, 0.051, -0.064)
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, grip, f"Forearm.{s}")
    joint(f"Grip.{s}", grip, grip + F * 0.078, f"Hand.{s}")
    joint(f"Cuff.{s}", b, b + 0.093 * F, f"Forearm.{s}")
    for i in range(5):
        z = 0.054 - 0.031 * i
        if s < 0:
            line = (
                [
                    P(-0.111, -0.024, z),
                    P(-0.072, 0.019, z + 0.008),
                    P(-0.047, 0.046, z),
                    P(-0.008, 0.042, z - 0.013),
                    P(0.011, 0.019, z - 0.017),
                ]
                if i < 4
                else [
                    P(-0.047, -0.081, 0.019),
                    P(-0.014, -0.04, 0.048),
                    P(0.009, -0.008, 0.046),
                    P(0.017, 0.012, 0.029),
                ]
            )
        else:
            line = (
                [
                    P(z, 0.002, 0.017),
                    P(z, 0.021, -0.035),
                    P(z, 0.014, -0.073),
                    P(z, -0.021, -0.081),
                    P(z, -0.046, -0.056),
                ]
                if i < 4
                else [
                    P(-0.048, -0.031, 0.031),
                    P(-0.076, -0.014, 0.004),
                    P(-0.061, 0.019, -0.029),
                    P(-0.014, 0.027, -0.035),
                ]
            )
        line = [grip + v for v in line]
        fingers[s, i] = line
        joint(f"Digit.{s}.{i}", line[0], line[1], f"Hand.{s}")
    a = P(0.146 * s, 0, 0.894)
    b = P(0.17 * s, 0.107, 0.521)
    c = P(0.182 * s, -0.043 - 0.069 * s, 0.126)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Boot.{s}", c, c + F * 0.137, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.081 * s, 0.132, 0.064),
        head + P(0.081 * s, 0.132, 0.034),
        "Head",
    )
    joint(
        f"Ear.{s}",
        head + P(0.129 * s, -0.002, 0.119),
        head + P(0.201 * s, 0.053, 0.076),
        "Head",
    )
    joint(f"Stock.{s}", P(0.014 * s, 0.194, 1.512), P(0.081 * s, 0.234, 1.409), "Chest")
    joint(f"Skirt.{s}", P(0.123 * s, 0.124, 1.03), P(0.179 * s, 0.141, 0.702), "Pelvis")
    for j in sides:
        q = arms[s][1].lerp(arms[s][2], 0.39) + P(
            s * (0.105 + 0.019 * j), 0.017 * j, -0.068 + 0.018 * j
        )
        joint(f"Weight.{s}.{j}", q, q - 0.143 * Z, f"Cuff.{s}")
joint("Handle", scalehook, beam, "Grip.-1")
joint("Yoke", beam, beam + X * 0.093, "Handle")
for s in sides:
    p = beam + X * s * 0.108
    joint(f"Pan.{s}", p, p - Z * 0.167, "Yoke")
    joint(f"Measure.{s}", axis, axis + Z * 0.128, "Pelvis")
    for j in range(6):
        joint(f"Crumb.{s}.{j}", axis, axis + Z * 0.067, "Pelvis")
h.sculpt()
C = group("Chest")
W = group("Head")
B = group("Pelvis")
J = group("Jaw")
patchwork = layer("Brindle", 0.691, 0.048)
pale = layer("Cream fur", 0.683, 0.052)
coat = layer("Damask", 0.697, 0.065)
boot = layer("Kid leather", 0.439, 0.124)
hose = layer("Worsted", 0.91, 0.011)
stock = layer("Blue stock", 0.682, 0.031)
silver = ink("Lead", (0.109, 0.102, 0.092), 0.348, 0.672)
edge = ink("Tarnish", (0.289, 0.141, 0.04), 0.549, 0.346)
umber = ink("Nose leather", (0.079, 0.041, 0.024), 0.39)
jowl = ink("Inner lip", (0.192, 0.077, 0.046), 0.497)
iris = ink("Brown eye", (0.267, 0.119, 0.034), 0.273, 0.212, 0.248)
ivory = ink("Incisor", (0.81, 0.657, 0.472), 0.252, 0.083)
gold = ink("Gilt", (0.589, 0.306, 0.056), 0.287, 0.791)
glaze = ink("Moon loaf", (0.711, 0.369, 0.093), 0.299, 0.313, 0.442)
light = ink("Moonlight", (0.566, 0.687, 0.883), 0.26, 0.259, 0.881)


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


# Bulldog skull and characteristic off-centre blaze, sculpted around the nasal roll
loft(
    head,
    [
        (-0.14, 0.009, 0.076, 0.097),
        (-0.121, 0.023, 0.134, 0.122),
        (-0.076, 0.033, 0.155, 0.13),
        (-0.028, 0.019, 0.164, 0.135),
        (0.021, 0.009, 0.169, 0.134),
        (0.077, 0, 0.161, 0.126),
        (0.118, -0.007, 0.142, 0.122),
        (0.162, -0.014, 0.113, 0.089),
        (0.178, -0.021, 0.061, 0.047),
        (0.181, -0.022, 0.002, 0.002),
    ],
    W,
    patchwork,
    (236, 89, 97, 97),
    33,
    41,
    0.014,
    0.811,
)


def blaze(t, v):
    q = v - 0.5
    return head + P(
        0.009 * sin(t * 4) + q * (0.043 + 0.024 * cos(7 * t)),
        path([0.137, 0.131, 0.128, 0.113, 0.082, 0.045, -0.017], t) - q * q * 0.017,
        path([0.023, 0.066, 0.107, 0.139, 0.161, 0.176, 0.185], t)
        + 0.002 * sin(24 * v),
    )


grid(21, 17, lambda t, v: (blaze(t, v), W, uv(255 + 17 * v, 65 - 27 * t)), pale)
for s in sides:
    rim(lambda t: blaze(t, 0.5 + s * 0.488), 0.003, W, edge, 29)
    out = P(0.527 * s, 0.849, 0)
    tangent = P(-0.849 * s, 0.527, 0)
    eye = head + P(0.089 * s, 0.113, 0.049)
    oval(eye - out * 0.006, tangent * 0.044, Z * 0.038, out * 0.023, umber, W, 18, 11)
    oval(eye, tangent * 0.031, Z * 0.02, out * 0.019, black, W, 19, 13)
    oval(eye + out * 0.016, tangent * 0.016, Z * 0.015, out * 0.005, iris, W, 21, 12)
    oval(eye + out * 0.021, tangent * 0.011, Z * 0.012, out * 0.002, black, W, 19, 12)
    bead(eye + out * 0.023 + Z * 0.006 + tangent * 0.005, 0.0032, W, sun)
    for j in sides:

        def lid(t, j=j):
            x = t * 2 - 1
            return (
                eye
                + tangent * 0.033 * x
                + Z * (j * 0.017 * (1 - x * x) - 0.005 * x)
                + out * (0.018 - 0.01 * x * x)
            )

        rim(lid, 0.003, W if j < 0 else group(f"Lid.{s}"), umber, 18)
        tube(
            lambda t: lid(t) + Z * 0.011 * j,
            lambda t: 0.003 + 0.009 * sin(pi * t),
            W,
            patchwork,
            17,
            9,
            patch(227, 68),
        )
        rim(lambda t: lid(t) + Z * 0.015 * j, 0.0013, W, umber, 17)
    for i in range(3):
        line = [
            eye + tangent * x + out * d + Z * (z + 0.021 * i + 0.003 * cos(42 * x + i))
            for x, d, z in [
                (-0.068, -0.048, 0.006),
                (-0.049, -0.011, 0.022),
                (-0.011, 0.009, 0.039),
                (0.029, 0.011, 0.026),
                (0.062, -0.028, 0.014),
            ]
        ]
        velvet(
            line,
            lambda t: 0.017 + 0.009 * sin(t * pi) - 0.004 * i,
            W,
            patchwork,
            224 + 6 * i,
            61 - i * 5,
        )
        rim(
            lambda t: path(line, t) + out * (0.023 - 0.005 * i) - Z * 0.011,
            0.0021,
            W,
            umber,
        )
    for i in range(4):
        line = [
            head
            + P(
                (x - 0.002 * i) * s,
                d - 0.004 * sin(2 * i),
                z - (0.021 + 0.009 * sin(24 * x + i)) * i,
            )
            for x, d, z in [
                (0.142, 0.022, 0.067),
                (0.153, 0.061, 0.041),
                (0.139, 0.099, 0.017),
                (0.117, 0.136, 0.011),
                (0.086, 0.148, 0.006),
            ]
        ]
        velvet(line, lambda t: 0.011 + 0.006 * sin(t * pi), W, patchwork, 217, 94)
        rim(lambda t: path(line, t) + out * 0.019 - Z * 0.012, 0.0018, W, edge)
    # Folded rose ears
    E = group(f"Ear.{s}")

    def ear(t, v):
        width = 0.037 * sin(t * pi) + 0.015
        return head + P(
            s * (0.115 + 0.092 * t + 0.018 * sin(v * pi) + 0.014 * cos(t * 4)),
            0.02 + 0.034 * t + 0.023 * cos(v * pi),
            0.119 + 0.021 * sin(t * pi) - 0.083 * t * t + (v - 0.5) * width * 2,
        )

    grid(
        19,
        11,
        lambda t, v: (ear(t, v), E, uv(174 + 18 * v, 33 + t * 41)),
        patchwork,
        s < 0,
    )
    for j in (0, 1):
        tube(lambda t: ear(t, j), 0.006, E, patchwork, 19, 7, patch(185, 49))
    velvet(
        [
            head + P(0.111 * s, 0.031, 0.132),
            head + P(0.151 * s, 0.046, 0.154),
            head + P(0.191 * s, 0.053, 0.139),
            head + P(0.204 * s, 0.05, 0.068),
        ],
        lambda t: 0.024 - 0.015 * t,
        E,
        patchwork,
        179,
        47,
    )
    ellipse(
        head + P(0.155 * s, 0.03, 0.098), 0.056, 0.042, 0.049, E, patchwork, 183, 57
    )
    # Double jowl, slung low against a wide underbite
    muzzle = head + P(0.057 * s, 0.157, -0.037)
    loft(
        muzzle,
        [
            (-0.071, 0, 0.015, 0.016),
            (-0.057, 0.003, 0.038, 0.041),
            (-0.026, 0.006, 0.05, 0.053),
            (0.011, 0.011, 0.051, 0.052),
            (0.049, 0.006, 0.044, 0.041),
            (0.071, 0, 0.029, 0.033),
            (0.079, 0, 0.009, 0.014),
        ],
        W,
        pale,
        (259, 108, 25, 37),
        21,
        24,
        0.028,
    )
    line = [
        head + P(s * x, d, z)
        for x, d, z in [
            (0.014, 0.163, 0.077),
            (0.054, 0.177, 0.054),
            (0.077, 0.172, 0.019),
            (0.096, 0.152, -0.028),
            (0.102, 0.142, -0.071),
            (0.086, 0.139, -0.098),
        ]
    ]
    velvet(line, lambda t: 0.017 + 0.009 * sin(pi * t), W, pale, 251, 98)
    rim(lambda t: path(line, t) + out * 0.023, 0.002, W, umber, 23)
    for i in range(18):
        x = rf(-0.034, 0.037)
        z = rf(-0.023, 0.034)
        p = muzzle + P(x, 0.063 - 0.011 * (abs(x) / 0.034 + abs(z) / 0.034) ** 2, z)
        bead(p, 0.0026, W, umber, 6)
        if i % 3 == 0:
            arc(
                [p, p + P(s * 0.036, 0.017, -0.003), p + P(s * 0.053, 0.024, -0.011)],
                lambda t: 0.0011 * (1 - 0.93 * t),
                W,
                ivory,
                5,
                4,
            )
    lip = [
        head + P(s * x, d, z)
        for x, d, z in [
            (0, 0.221, -0.031),
            (0.023, 0.221, -0.027),
            (0.061, 0.218, -0.042),
            (0.096, 0.184, -0.098),
            (0.112, 0.131, -0.099),
        ]
    ]
    arc(lip, 0.007, W, umber, 23, 8)
    arc([p - Z * 0.008 for p in lip], 0.008, J, black, 23, 7)
    arc([p - Z * 0.017 for p in lip], 0.006, J, jowl, 23, 7)
    for i in range(3):
        velvet(
            [
                head + P(0.148 * s, 0.051, -0.041 - 0.018 * i),
                head + P(0.117 * s, 0.11, -0.083 - 0.018 * i),
                head + P(0.056 * s, 0.132, -0.116 - 0.018 * i),
                head + P(0.006 * s, 0.127, -0.118 - 0.018 * i),
            ],
            0.024,
            W,
            patchwork,
            238,
            112,
        )
nose = head + P(0, 0.196, 0.019)
ellipse(nose, 0.064, 0.037, 0.038, W, umber, 271, 71, 28, 17)
arc(
    [
        nose + P(0, 0.034, 0.022),
        nose + P(0, 0.037, 0.001),
        nose + P(0, 0.033, -0.036),
        nose + P(0, 0.024, -0.049),
    ],
    0.0025,
    W,
    tar,
)
for s in sides:
    p = nose + P(s * 0.031, 0.031, 0.002)
    oval(p, X * 0.017, Y * 0.007, Z * 0.012, black, W, 17, 9)
    arc(
        [
            p + P(s * x, d, z)
            for x, d, z in [
                (-0.017, 0.003, -0.009),
                (-0.019, 0.005, 0.006),
                (-0.008, 0.004, 0.015),
                (0.007, 0.003, 0.013),
                (0.017, 0, 0.001),
                (0.014, -0.004, -0.004),
            ]
        ],
        0.004,
        W,
        umber,
        19,
        7,
    )
    for i in range(16):
        x = rf(0.005, 0.046)
        z = rf(0.011, 0.021)
        bead(nose + P(s * x, 0.035 - 0.001 * (x / 0.011) ** 2, z), 0.0016, W, edge, 6)
velvet(
    [
        head
        + P(
            x,
            0.149 + 0.031 * (1 - (x / 0.069) ** 2),
            0.044 + 0.022 * (1 - (x / 0.069) ** 2),
        )
        for x in (-0.069, -0.044, -0.029, 0, 0.026, 0.051, 0.069)
    ],
    0.019,
    W,
    pale,
    248,
    99,
)
ellipse(head + P(0, 0.156, -0.087), 0.094, 0.064, 0.059, J, pale, 281, 124, 24, 16)
velvet(
    [
        head + P(x, 0.219 - 0.033 * (x / 0.069) ** 2, -0.068 - 0.013 * (x / 0.069) ** 2)
        for x in (-0.069, -0.044, -0.029, 0, 0.026, 0.051, 0.069)
    ],
    0.009,
    J,
    jowl,
    285,
    117,
)
arc(
    [
        head + P(0.042, 0.219, -0.064),
        head + P(0.039, 0.228, -0.042),
        head + P(0.033, 0.226, -0.017),
    ],
    lambda t: 0.013 * (1 - 0.906 * t * t),
    J,
    ivory,
    14,
    11,
)


# Closed doublet and a loose blue stock tucked under the chin
def blend(t):
    return h.mix("Pelvis", "Chest", ease((t - 0.28) * 2.27))


loft(
    V(),
    [
        (0.739, 0.024, 0.156, 0.151),
        (0.812, 0.026, 0.231, 0.194),
        (0.949, 0.031, 0.262, 0.203),
        (1.068, 0.034, 0.267, 0.211),
        (1.156, 0.039, 0.279, 0.214),
        (1.274, 0.029, 0.269, 0.202),
        (1.366, 0.017, 0.279, 0.196),
        (1.438, 0, 0.274, 0.172),
        (1.503, 0, 0.207, 0.149),
        (1.564, 0, 0.131, 0.114),
    ],
    blend,
    coat,
    (275, 255, 43, 43),
    36,
    47,
    0.009,
)
loft(
    V(),
    [
        (1.447, 0, 0.151, 0.119),
        (1.515, 0, 0.174, 0.128),
        (1.611, 0.008, 0.148, 0.126),
        (1.682, 0.024, 0.138, 0.122),
    ],
    C,
    patchwork,
    (222, 121, 49, 49),
    14,
    27,
    0.016,
)
for i in range(7):

    def fold(t):
        a = tau * t
        return P(
            (0.184 + 0.023 * sin(i * 0.611)) * sin(a),
            (0.171 + 0.011 * cos(i * 0.788)) * cos(a),
            1.486 + i * 0.017 + 0.016 * cos(a * 4 + i * 0.667) - 0.037 * cos(a),
        )

    tube(fold, 0.019, C, stock, 44, 9, patch(206, 144, 31, 19))
    rim(lambda t: fold(t) + Z * 0.016, 0.002, C, umber, 39, 4)
for s in sides:
    knot = P(s * 0.014, 0.194, 1.512)
    ellipse(knot, 0.043, 0.031, 0.041, C, stock, 257, 174)

    def scarf(t, v):
        return knot + P(
            s * (0.083 * t + 0.076 * (v - 0.5)),
            0.021 + 0.017 * sin(11 * v + 3 * t) + 0.041 * t,
            -0.137 * t - 0.041 * sin(v * pi) * t + 0.01 * cos(8 * v + t),
        )

    w = group(f"Stock.{s}")
    grid(
        19,
        21,
        lambda t, v: (scarf(t, v), w, uv(247 + 32 * v, 175 + t * 27)),
        stock,
        s > 0,
    )
    rim(lambda t: scarf(1, t), 0.003, w, edge, 36)
    for i in range(19):
        p = scarf(1, i / 19)
        arc([p, p + P(-0.004, 0.003, rf(-0.019, -0.008))], 0.001, w, edge, 3, 4)
    for i in range(3):
        tube(
            lambda t: knot
            + P(0.021 * s * cos(t * pi), 0.032 * sin(t * pi), 0.022 * (i - 1)),
            0.003,
            C,
            stock,
            14,
            6,
            patch(232, 153),
        )


def seam(t):
    return P(
        0.071 + 0.019 * sin(3 * t),
        path([0.235, 0.249, 0.249, 0.226, 0.206, 0.181, 0.166], t),
        1.022 + 0.438 * t,
    )


tube(seam, 0.009, lambda t: blend(0.301 + 0.531 * t), boot, 28, 7, patch(316, 297))
for i in range(8):
    t = (i + 0.432) / 8
    p = seam(t) + F * 0.009
    w = blend(0.301 + 0.531 * t)
    oval(p, X * 0.014, Y * 0.009, Z * 0.014, bronze, w)
    ring(p + F * 0.006, X * 0.012, Z * 0.012, 0.002, w, brass, 14)
    bead(p + F * 0.011, 0.004, w, gold, 7)
for s in sides:
    w = group(f"Skirt.{s}")

    def flap(t, v):
        a = pi * v + 0.044 * t
        return P(
            s * (0.289 + 0.078 * t) * sin(a),
            0.024 + (0.232 + 0.053 * t) * cos(a),
            1.049 - t * (0.224 + 0.029 * cos(11 * a) - 0.029 * sin(3 * a)),
        )

    grid(
        16,
        56,
        lambda t, v: (flap(t, v), w, uv(169 + 56 * cos(v * pi), 357 + t * 55)),
        coat,
        s > 0,
    )
    for i in range(6):
        tube(lambda t: flap(t, i / 6), 0.005, w, boot, 18, 6, patch(213, 411))
        rim(lambda t: flap(t, i / 6 + 0.009), 0.0016, w, edge)
    tube(lambda t: flap(1, t), 0.006, w, boot, 79, 6, patch(231, 401))
    rim(lambda t: flap(0.955, t), 0.0015, w, edge, 83)
loft(
    V(),
    [
        (0.993, 0.031, 0.269, 0.221),
        (1.001, 0.031, 0.289, 0.231),
        (1.028, 0.031, 0.286, 0.229),
        (1.042, 0.031, 0.271, 0.219),
    ],
    B,
    boot,
    (269, 363, 59, 13),
    8,
    41,
    0.003,
)
for z in (0.997, 1.037):
    ring(P(0, 0.031, z), X * 0.289, Y * 0.231, 0.003, B, edge, 49)
for i in range(24):
    a = tau * i / 24
    bead(P(0.288 * sin(a), 0.031 + 0.231 * cos(a), 1.016), 0.003, B, brass, 6)
p = P(0.064, 0.266, 1.018)
arc(
    [
        p + P(x, 0, z)
        for x, z in [
            (-0.041, 0),
            (-0.036, -0.027),
            (0.035, -0.027),
            (0.041, 0),
            (0.036, 0.026),
            (-0.035, 0.026),
            (-0.041, 0),
        ]
    ],
    0.005,
    B,
    brass,
    29,
    7,
)
arc([p - X * 0.014, p + X * 0.047 + F * 0.006], 0.004, B, gold)
# Puffed slashed breeches, hose and buckle shoes
for s in sides:
    a, b, c = legs[s]
    T = group(f"Thigh.{s}")
    S = group(f"Shin.{s}")
    H = group(f"Boot.{s}")

    def breeches(t, v):
        angle = tau * v
        r = path([0.124, 0.151, 0.174, 0.167, 0.142, 0.087], t)
        roll = r * (
            1 + 0.091 * sin(10 * angle + 2 * t) + 0.031 * cos(7 * angle - 3 * t)
        )
        return a.lerp(b, t) + P(
            roll * sin(angle), roll * cos(angle), 0.014 * sin(angle * 3 + 5 * t)
        )

    for i in range(10):
        grid(
            19,
            8,
            lambda t, v: (
                breeches(t, (i + v) / 10),
                T,
                uv((156 if i % 3 else 172) + 16 * v, 462 + t * 58),
            ),
            coat if i % 3 else hose,
            True,
        )
        tube(lambda t: breeches(t, i / 10), 0.004, T, boot, 22, 6, patch(133, 487))
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.086, 0.084, 0.074, 0.071, 0.061, 0.052, 0.047], t),
        S,
        hose,
        24,
        23,
        patch(155, 632, 53, 44),
    )
    for j in range(7):
        p = b.lerp(c, j * 0.016)
        tube(
            lambda t: p
            + P(
                0.085 * sin(t * tau),
                0.085 * cos(t * tau),
                0.013 * sin(t * tau * 3 + j * 0.91),
            ),
            0.009,
            S,
            coat,
            24,
            6,
            patch(162, 535),
        )
    for j in range(5):
        p = c.lerp(b, 0.047 * j)
        ring(p, X * (0.052 + 0.002 * j), Y * (0.052 + 0.002 * j), 0.003, S, edge, 17, 4)
    for j in range(2):
        ring(
            b + X * s * 0.081,
            X * 0.022,
            P(0, 0.029, j * 0.032 - 0.016),
            0.006,
            S,
            bronze,
        )
        velvet(
            [
                b + X * s * 0.083,
                b + P(0.123 * s, 0.019, -0.044),
                b + P(0.137 * s, -0.007, -0.108),
            ],
            0.008,
            S,
            coat,
            127,
            546,
        )
    loft(
        c,
        [
            (-0.126, 0.071, 0.076, 0.157),
            (-0.121, 0.071, 0.081, 0.159),
            (-0.109, 0.071, 0.081, 0.157),
            (-0.103, 0.071, 0.072, 0.145),
            (-0.092, 0.071, 0.076, 0.156),
        ],
        H,
        umber,
        (1, 1, 0, 0),
        11,
        22,
        0,
        0.729,
    )
    loft(
        c,
        [
            (-0.096, 0.072, 0.077, 0.155),
            (-0.081, 0.073, 0.077, 0.154),
            (-0.061, 0.062, 0.077, 0.148),
            (-0.049, 0.052, 0.074, 0.122),
            (-0.033, 0.032, 0.071, 0.09),
            (-0.002, 0.006, 0.066, 0.066),
            (0.012, 0, 0.062, 0.062),
            (0.021, 0, 0.057, 0.056),
        ],
        H,
        boot,
        (155, 694, 49, 52),
        23,
        24,
        0.008,
        0.747,
    )
    for i in range(3):
        tube(
            lambda t: c
            + P(
                0.069 * cos(t * pi),
                0.019 + 0.007 * i + 0.122 * sin(t * pi),
                -0.054 + 0.027 * sin(t * pi) + 0.008 * i,
            ),
            0.006,
            H,
            boot,
            19,
            6,
            patch(149, 684),
        )
    p = c + P(0, 0.138, -0.015)
    arc(
        [
            p + P(x, -z * 0.761, z)
            for x, z in [
                (-0.029, 0),
                (-0.027, -0.017),
                (0.028, -0.017),
                (0.029, 0),
                (0.027, 0.017),
                (-0.028, 0.017),
                (-0.029, 0),
            ]
        ],
        0.004,
        H,
        brass,
        23,
        7,
    )
    arc([p - X * 0.024, p + X * 0.026 + F * 0.003], 0.0026, H, gold)
# Stitched sleeves, dangling lead measures and soft, blunt nails
for s in sides:
    a, b, c = arms[s]
    A = group(f"Arm.{s}")
    L = group(f"Forearm.{s}")
    K = group(f"Cuff.{s}")
    D = group(f"Hand.{s}")
    ellipse(a, 0.113, 0.113, 0.103, A, coat, 122, 215)
    ellipse(b, 0.096, 0.087, 0.098, A, coat, 127, 246)

    def sleeve(t, v):
        u = v * tau + 0.366 * t
        r = path([0.038, 0.111, 0.148, 0.141, 0.121, 0.092, 0.097], t) * (
            1 + 0.112 * sin(u * 11) + 0.043 * sin(u * 6 + t * 3)
        )
        return (a + Z * 0.094).lerp(b, t) + P(
            r * sin(u), r * cos(u), 0.014 * sin(6 * u)
        )

    grid(
        27,
        66,
        lambda t, v: (sleeve(t, v), A, uv(106 + 41 * sin(v * tau), 189 + t * 64)),
        coat,
        True,
    )
    for i in range(11):
        tube(lambda t: sleeve(t, i / 11), 0.005, A, boot, 29, 6, patch(117, 227))
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.077, 0.105, 0.093, 0.086, 0.077, 0.057], t),
        L,
        coat,
        16,
        17,
        patch(129, 273, 33, 41),
    )
    along = (c - b).normalized()
    x = along.cross(Z).normalized()
    y = x.cross(along).normalized()

    def cuff(t, v):
        a = tau * v
        r = 0.114 - 0.024 * t + 0.003 * sin(11 * a)
        return b.lerp(c, 0.299 + 0.507 * t) + r * (x * sin(a) + y * cos(a))

    grid(
        13,
        29,
        lambda t, v: (cuff(t, v), K, uv(126 + 28 * sin(v * tau), 278 + t * 35)),
        coat,
    )
    for j in (0, 1):
        tube(lambda t: cuff(j, t), 0.005, K, boot, 43, 6, patch(139, 307))
        rim(lambda t: cuff(0.033 + j * 0.934, t), 0.002, K, edge, 43)
    for i in range(16):
        p = cuff(0.782, i / 16)
        bead(p, 0.009, K, brass, 7)
        bead(p + along * 0.006, 0.006, K, bronze, 6)

    def frill(t, v):
        a = tau * v
        r = 0.081 + 0.011 * sin(a * 18) + t * 0.019
        return (
            b.lerp(c, 0.766 + 0.196 * t)
            + r * (x * sin(a) + y * cos(a))
            + 0.012 * along * sin(9 * a)
        )

    grid(
        9,
        72,
        lambda t, v: (frill(t, v), K, uv(169 + 6 * sin(v * tau), 273 + t * 23)),
        pale,
    )
    rim(lambda t: frill(1, t), 0.004, K, ivory, 89)
    ellipse(c, 0.066, 0.064, 0.07, D, pale, 212, 241)
    ellipse(
        c + (P(0.031, 0.037, 0.019) if s < 0 else P(-0.021, 0.024, -0.043)),
        0.074,
        0.068,
        0.076,
        D,
        pale,
        207,
        249,
    )
    for i in range(5):
        w = group(f"Digit.{s}.{i}")
        line = fingers[s, i]
        velvet(
            line,
            lambda t: path([0.022, 0.019, 0.022, 0.017, 0.019, 0.017, 0.006], t),
            w,
            pale,
            213,
            233 + i * 6,
            19,
            11,
        )
        normal = F if s < 0 else -Z
        d = (line[-1] - line[-3]).normalized()
        oval(
            path(line, 0.823) + normal * 0.014,
            d * 0.014,
            normal.cross(d) * 0.012,
            normal * 0.006,
            boot,
            w,
            12,
            7,
            uv(226, 249),
        )
        for j in range(3):
            p = path(line, 0.467 + j * 0.049)
            side = Z if s < 0 else X
            arc(
                [
                    p + normal * 0.012 + side * 0.012,
                    p + normal * 0.019,
                    p + normal * 0.012 - side * 0.012,
                ],
                0.001,
                w,
                edge,
                6,
                4,
            )
    for j in sides:
        w = group(f"Weight.{s}.{j}")
        p = b.lerp(c, 0.39) + P(s * (0.105 + 0.019 * j), 0.017 * j, -0.068 + 0.018 * j)
        for i in range(7):
            ring(
                p - i * 0.014 * Z,
                X * 0.007 if i % 2 else Y * 0.007,
                Z * 0.01,
                0.002,
                w,
                brass,
                11,
                4,
            )
        loft(
            p,
            [
                (-0.157, 0, 0.002, 0.002),
                (-0.156, 0, 0.026, 0.026),
                (-0.148, 0, 0.027, 0.027),
                (-0.106, 0, 0.016, 0.016),
                (-0.099, 0, 0.014, 0.014),
                (-0.096, 0, 0.002, 0.002),
            ],
            w,
            silver,
            (1, 1, 0, 0),
            14,
            16,
            0.007,
        )
        for z in (-0.152, -0.145, -0.103):
            r = 0.017 if z > -0.136 else 0.027
            ring(p + Z * z, X * r, Y * r, 0.002, w, bronze, 17)
# Beam scales plumb to gravity through the wrist gesture
ring(scalehook, X * 0.031, Z * 0.035, 0.005, group("Handle"), brass, 29)
arc([scalehook - Z * 0.031, beam - Z * 0.024], 0.005, group("Handle"), brass)
for i in range(5):
    bead(beam + Z * (0.013 + i * 0.016), 0.008, group("Handle"), gold)
arc([beam - X * 0.108, beam + X * 0.108], 0.004, group("Yoke"), brass, 12, 8)
bead(beam, 0.011, group("Yoke"), bronze)


def saucer(p, w, r, m, l):
    loft(
        p,
        [
            (r * z, 0, r * d, r * d)
            for z, d in [
                (-0.419, 0.051),
                (-0.404, 0.396),
                (-0.327, 0.72),
                (-0.194, 0.916),
                (-0.046, 0.991),
                (0, 1),
                (-0.038, 0.918),
                (-0.216, 0.734),
                (-0.297, 0.426),
                (-0.317, 0.01),
            ]
        ],
        w,
        m,
        (0, 0, 0, 0),
        18,
        27,
    )
    ring(p, X * r, Y * r, 0.044 * r, w, l, 34)
    ring(p - Z * r * 0.403, X * r * 0.361, Y * r * 0.361, r * 0.028, w, l)
    for j in range(14):
        a = tau * j / 14
        bead(p + P(r * sin(a), r * cos(a), -0.071 * r), r * 0.042, w, l, 6)


for s in sides:
    p = beam + X * s * 0.108
    w = group(f"Pan.{s}")
    ring(p, X * 0.011, Z * 0.011, 0.003, w, brass, 16)
    q = p - Z * 0.154
    saucer(q, w, 0.063, brass, gold)
    for i in range(3):
        a = tau * i / 3 + 0.413
        end = q + P(0.062 * sin(a), 0.062 * cos(a), 0)
        arc([p - Z * 0.011, end], 0.0018, w, gold)
        ring(end, X * 0.005, Z * 0.006, 0.0015, w, brass, 11, 4)
    w = group(f"Measure.{s}")
    saucer(axis, w, 0.0685, glaze, light)
    for i in range(6):
        w = group(f"Crumb.{s}.{i}")
        for j in range(4):
            p = axis + P(rf(-0.067, 0.067), rf(-0.061, 0.061), rf(-0.071, 0.071))
            bead(p, rf(0.007, 0.017), w, glaze, 7)
            arc([p, p + Z * 0.048], lambda t: 0.006 * (1 - 0.96 * t), w, light, 5, 4)
h.finish("Griff at the guild door")
counts = (108, 36, 82, 24, 87, 71)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def weigh(*args):
        return beat("Attack", *(v / 82 for v in args))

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
    tuck = weigh(1, 16, 19, 34)
    raisebeam = weigh(9, 27, 30, 44)
    thrust = weigh(25, 38, 43, 59)
    clang = weigh(33, 43, 45, 57)
    settle = weigh(46, 58, 62, 82)
    rattle = weigh(39, 46, 52, 64) * sin(9 * p)
    wound = beat("Hit", 0, 0.231, 0.266, 0.764)
    sag = beat("Hit", 0.293, 0.618, 0.681, 1)
    nod = beat("Victory", 0, 0.213, 0.272, 0.55)
    feast = beat("Victory", 0.137, 0.46, 0.661, 0.948)
    bark = beat("Victory", 0.356, 0.484, 0.582, 0.763)
    slump = beat("Yield", 0, 0.411)
    kneel = beat("Yield", 0.324, 0.878)
    swing = (
        0.079 * breath
        + 0.167 * step
        + 0.138 * tuck
        - 0.191 * raisebeam
        + 0.251 * thrust
        - 0.238 * settle
        + 0.041 * rattle
        - 0.295 * wound
        + 0.146 * sag
        + 0.126 * nod
        - 0.194 * feast
        + 0.146 * slump
        - 0.135 * kneel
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
        + 0.112 * thrust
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
        - 0.084 * slump
        - 0.152 * kneel,
    )
    turn = Q(
        Z,
        0.077 * step
        - 0.094 * tuck
        + 0.149 * thrust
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
        - 0.146 * raisebeam
        + 0.174 * thrust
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
        + 0.231 * thrust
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
            - 0.238 * raisebeam
            - 0.264 * thrust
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
            + 0.174 * raisebeam
            - 0.119 * thrust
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
            + 0.114 * raisebeam
            - 0.131 * clang
            + 0.263 * wound
            - 0.134 * feast
            + 0.129 * slump,
        )
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", spine)
    key("Head", headq)
    key(
        "Jaw",
        Q(
            X,
            0.033 * breath
            + 0.073 * snort
            + 0.042 * bob
            + 0.134 * clang
            + 0.159 * wound
            + 0.314 * bark * (1 + 0.591 * sin(10 * p))
            + 0.073 * slump,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(X, swing * 0.561)
            @ Q(
                Y,
                s
                * (
                    0.086 * snort
                    + 0.14 * bob
                    + 0.292 * clang
                    - 0.168 * settle
                    + 0.239 * wound
                    + 0.267 * bark
                    - 0.117 * kneel
                ),
            ),
        )
        key(
            f"Lid.{s}",
            shift=-Z * 0.021 * (blink + 0.83 * wound + 0.65 * clang + 0.87 * slump),
        )
        key(
            f"Stock.{s}",
            Q(X, -swing * 0.941 - 0.218 * thrust - 0.183 * kneel)
            @ Q(Y, s * 0.811 * swing),
        )
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.421)
        stride = (
            0.129
            * (2 * ease(v) - 1 if phase < 0.421 else 1 - 2 * (phase - 0.421) / 0.579)
            * (name == "Move")
        )
        lift = (
            0.097 * sin(pi * v) * (name == "Move")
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
        key(f"Boot.{s}", v.inverted() @ Q(X, 0.781 * lift))
        key(
            f"Skirt.{s}",
            Q(
                X,
                -0.711 * max(0, stride)
                - 0.771 * lift
                - 0.114 * thrust
                - 0.339 * slump
                - 0.193 * kneel,
            )
            @ Q(Y, -s * (0.083 * thrust + 0.177 * kneel)),
        )
        a, b, c = arms[s]
        if s < 0:
            # Separate palm twist from the pendulum rotation of the scales
            u = Q(
                Y,
                0.039 * breath
                + 0.177 * step
                + 0.217 * raisebeam
                - 0.123 * thrust
                + 0.246 * wound
                + 0.184 * feast
                + 0.271 * kneel,
            ) @ Q(
                X,
                0.061 * breath
                - 0.127 * snort
                - 0.172 * step
                + 0.32 * tuck
                - 0.692 * raisebeam
                - 0.841 * thrust
                + 0.197 * settle
                + 0.151 * wound
                - 0.871 * feast
                + 0.223 * kneel,
            )
            v = Q(
                X,
                -0.055 * breath
                + 0.101 * step
                - 0.358 * tuck
                - 0.144 * raisebeam
                + 0.815 * thrust
                + 0.061 * rattle
                - 0.247 * wound
                - 0.163 * feast
                + 0.748 * slump
                + 0.313 * kneel,
            )
            hand = Q(
                X,
                0.061 * breath
                + 0.049 * step
                - 0.093 * raisebeam
                + 0.17 * thrust
                + 0.08 * rattle
                + 0.239 * wound
                - 0.19 * feast
                + 0.674 * kneel,
            ) @ Q(
                Y, 0.041 * breath + 0.206 * raisebeam - 0.194 * thrust + 0.112 * feast
            )
            handle = Q(
                X, 0.742 * swing + 0.104 * raisebeam - 0.266 * thrust - 0.207 * slump
            ) @ Q(Y, 0.073 * step + 0.096 * wound)
            tilt = Q(
                Y,
                0.102 * breath
                + 0.147 * step
                + 0.274 * tuck
                - 0.26 * raisebeam
                + 0.139 * thrust
                + 0.123 * rattle
                + 0.263 * wound
                - 0.178 * feast
                + 0.241 * kneel,
            )
            hook = (
                axis
                + shift
                + turn
                @ (chest - axis + spine @ (a - chest + u @ (b - a + v @ (c - b))))
                + hand @ (scalehook - c)
            )
        else:
            u = Q(
                Y,
                -0.074 * breath
                - 0.281 * step
                - 0.312 * tuck
                - 0.572 * thrust
                - 0.49 * wound
                - 0.192 * feast
                - 0.426 * kneel,
            ) @ Q(
                X,
                0.051 * breath
                + 0.218 * step
                - 0.239 * tuck
                + 0.817 * thrust
                - 0.217 * settle
                - 0.381 * wound
                - 0.162 * nod
                + 0.116 * slump,
            )
            v = Q(
                X,
                0.052 * breath
                - 0.373 * snort
                - 0.166 * step
                - 0.771 * tuck
                - 0.522 * raisebeam
                - 0.326 * thrust
                - 0.591 * wound
                - 0.918 * nod
                - 0.48 * feast
                + 0.247 * kneel,
            )
            hand = (
                turn
                @ spine
                @ u
                @ v
                @ Q(Y, 0.721 * swing)
                @ Q(X, -0.311 * nod + 0.231 * slump)
            )
        key(f"Arm.{s}", u)
        key(f"Forearm.{s}", v)
        key(f"Hand.{s}", (turn @ spine @ u @ v).inverted() @ hand)
        key(f"Grip.{s}")
        cuff = Q(X, swing * 0.137)
        key(f"Cuff.{s}", cuff)
        for j in sides:
            key(
                f"Weight.{s}.{j}",
                (turn @ spine @ u @ v @ cuff).inverted()
                @ Q(X, -swing * (1.03 + 0.146 * j) + 0.18 * rattle)
                @ Q(Y, -s * (0.271 + 0.863 * abs(swing)) + 0.066 * j),
            )
        for i in range(5):
            key(
                f"Digit.{s}.{i}", Q(Y, (0.122 if s < 0 else 1) * swing * (1 + i * 0.12))
            )
        if s < 0:
            key("Handle", hand.inverted() @ handle)
            key("Yoke", tilt)
    for s in sides:
        sway = Q(X, 0.814 * swing - 0.177 * thrust - 0.127 * slump) @ Q(
            Y, 0.047 * s * breath + 0.087 * step - 0.108 * raisebeam + 0.126 * rattle
        )
        key(f"Pan.{s}", (handle @ tilt).inverted() @ sway)
        saucer = (
            hook
            + handle @ (beam - scalehook + tilt @ (X * s * 0.108))
            - sway @ Z * 0.154
        )
        label = f"Measure.{s}"
        show = weigh(25, 36, 46, 57)
        advance = weigh(25, 42, 46, 57)
        closing = weigh(37, 43, 44, 53)
        point = saucer.lerp(
            P(s * (0.693 - 0.682 * closing), 2.02, 1.04), advance
        ) + Z * (0.243 * sin(pi * advance))
        key(
            label,
            turn.inverted() @ Q(Y, -s * advance * 1.571),
            turn.inverted() @ (point - axis - shift) if show else V(),
        )
        size(label, 4 * show)
        for i in range(6):
            label = f"Crumb.{s}.{i}"
            show = weigh(42 + i % 2, 45 + i % 2, 49 + i % 2, 59 + i % 4)
            amt = max(0, min(1, (frame - 42) / 19))
            point = P(
                s * (0.037 + amt * (0.286 + 0.052 * i)),
                2.02 + 0.312 * amt * cos(i * 3),
                1.04 + amt * 0.741 * sin(i * 3.55) + 0.141 * sin(amt * pi),
            )
            key(
                label,
                turn.inverted() @ Q(Y, i * amt * show),
                turn.inverted() @ (point - axis - shift) if show else V(),
            )
            size(label, show)


bake(rig, counts, pose)
