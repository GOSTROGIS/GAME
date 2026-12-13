"""Joric Loam · Soot testimony.
blender -b -t 1 -P joric.py -- /tmp/joric_loam/model.glb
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
rng = random.Random(1731)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/pelt_court/joric_loam.png"
h.front = scale = paint("Chimney witness", art)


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


arm = bpy.data.armatures.new("House for a name")
rig = h.rig = bpy.data.objects.new("Joric Loam", arm)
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


axis = P(0, 0, 0.922)
chest = P(0, 0, 1.128)
head = P(0, 0.038, 1.789)
joint("Pelvis", axis, chest, "Root")
joint("Chest", chest, head, "Pelvis")
joint("Head", head, head + Z * 0.119, "Chest")
joint("Bill", head + P(0, 0.078, -0.021), head + P(0, 0.222, -0.019), "Head")
legs = {}
arms = {}
fingers = {}
pivot = P(0.244, 0.427, 1.352)
shaft = P(0.228, 0.071, 0.971).normalized()
right = P(0.971, 0, -0.228).normalized()
hinge = shaft.cross(right).normalized()
base = pivot - 0.176 * shaft
pins = [
    base,
    base + 0.505 * shaft,
    base + 0.039 * right + 0.012 * shaft,
    base + 0.078 * right + 0.509 * shaft,
]
for s in sides:
    a = P(s * 0.212, 0, 1.481)
    b = P(s * 0.289, 0.049, 1.154)
    c = P(0.341, 0.365, 1.317) if s > 0 else P(-0.198, 0.276, 1.072)
    arms[s] = a, b, c
    grip = pivot if s > 0 else c + P(0.043, 0.039, -0.084)
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, grip, f"Forearm.{s}")
    joint(f"Grip.{s}", grip, grip + 0.116 * Z, f"Hand.{s}")
    for i in range(5):
        z = 0.058 - 0.032 * i
        if s > 0:
            line = (
                [
                    P(0.131, -0.019, z),
                    P(0.103, 0.027, z),
                    P(0.057, 0.042, z + 0.006),
                    P(-0.006, 0.034, z),
                    P(-0.03, 0.011, z - 0.003),
                ]
                if i < 4
                else [
                    P(0.076, -0.065, 0.002),
                    P(0.009, -0.046, 0.033),
                    P(-0.024, -0.028, 0.045),
                    P(-0.036, -0.011, 0.022),
                ]
            )
            line = [pivot + q + right * z * 0.227 for q in line]
        else:
            line = (
                [
                    P(-z, -0.017, 0.017),
                    P(-z + 0.012, 0.013, -0.025),
                    P(-z + 0.031, 0.018, -0.064),
                    P(-z + 0.064, 0.003, -0.096),
                    P(-z + 0.073, -0.016, -0.114),
                ]
                if i < 4
                else [
                    P(0.038, -0.009, 0.041),
                    P(0.074, 0.019, 0.029),
                    P(0.081, 0.029, -0.013),
                    P(0.089, 0.004, -0.054),
                ]
            )
            line = [grip + q for q in line]
        fingers[s, i] = line
        joint(f"Digit.{s}.{i}", line[0], line[1], f"Hand.{s}")
    a = P(0.109 * s, 0, 0.908)
    b = P(0.139 * s, 0.106, 0.537)
    c = P(0.131 * s, -0.036 - 0.063 * s, 0.096)
    legs[s] = a, b, c
    joint(f"Thigh.{s}", a, b, "Pelvis")
    joint(f"Shin.{s}", b, c, f"Thigh.{s}")
    joint(f"Foot.{s}", c, c + F * 0.128, f"Shin.{s}")
    joint(
        f"Lid.{s}",
        head + P(0.077 * s, 0.065, 0.041),
        head + P(0.077 * s, 0.065, 0.017),
        "Head",
    )
    joint(
        f"Ruff.{s}",
        arms[s][0] + Z * 0.042,
        arms[s][0] + P(0.135 * s, 0, -0.147),
        "Chest",
    )
    joint(f"Cuff.{s}", arms[s][1], arms[s][1] + F * 0.091, f"Forearm.{s}")
for i in range(3):
    joint(f"Brush.{i}", pins[i], pins[i + 1], "Grip.1" if not i else f"Brush.{i-1}")
joint("Soot", pins[3], pins[3] + shaft * 0.091, "Brush.2")
for i in range(9):
    joint(f"Cinder.{i}", axis, axis + Z * 0.074, "Pelvis")
for i in range(8):
    a = tau * i / 8
    p = P(0.189 * sin(a), 0.17 * cos(a), 1.152)
    joint(f"Coat.{i}", p, p - Z * 0.724, "Pelvis")
joint("Sash", P(0.101, 0.179, 1.154), P(0.119, 0.217, 0.878), "Pelvis")
joint("Fray", P(0.119, 0.217, 0.878), P(0.153, 0.269, 0.681), "Sash")
h.sculpt()
C = group("Chest")
W = group("Head")
B = group("Pelvis")
bill = layer("Iron beak", 0.281, 0.197)
grey = layer("Chimney slate", 0.493, 0.088)
linen = layer("Stove cloth", 0.812, 0.047)
inkblue = layer("Sweep coat", 0.678, 0.03)
saffron = layer("Saffron sash", 0.56, 0.039)
hide = layer("Work hide", 0.454, 0.107)
edge = ink("Smoked flax", (0.238, 0.144, 0.066), 0.742)
ochre = ink("Dyed flax", (0.412, 0.205, 0.018), 0.743)
umber = ink("Shaft", (0.092, 0.063, 0.051), 0.558)
jet = ink("Pitch", (0.014, 0.014, 0.017), 0.46)
steel = ink("Fired iron", (0.061, 0.046, 0.032), 0.336, 0.684)
iris = ink("Chimney sky", (0.374, 0.682, 0.955), 0.199, 0.279, 0.731)
pale = ink("Frost rim", (0.665, 0.771, 0.938), 0.196, 0.289, 0.378)
spark = ink("Ember", (0.974, 0.221, 0.037), 0.378, 0.157, 1.53)


def feather(p, d, wid, out, w, src=(245, 292), n=7, k=6, rib=False):
    across = out.cross(d).normalized()

    def plumage(t, v):
        u = 2 * v - 1
        return (
            p
            + d * (t - 0.11 * abs(u) * sin(pi * t))
            + across * (wid * u * path([0.26, 0.774, 1, 0.917, 0.713, 0.009], t))
            + out * wid * ((1 - abs(u)) * 0.418 + 0.21 * sin(4 * t))
        )

    grid(
        n,
        k,
        lambda t, v: (
            plumage(t, v),
            w,
            uv(src[0] + 13 * (v - 0.5), src[1] + 14 * (t - 0.5)),
        ),
        grey,
        True,
    )
    if rib:
        rim(lambda t: plumage(t * 0.923, 0.5), 0.0012, w, umber, n, 4)
        for j in sides:
            for i in range(4):
                rim(
                    lambda t: plumage(
                        0.192 + 0.126 * i + 0.16 * t, 0.5 + 0.414 * t * j
                    ),
                    0.0007,
                    w,
                    umber,
                    4,
                    3,
                )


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


# Jackdaw neck, swept ear coverts and heavy dark beak
def throat(t):
    return h.mix("Chest", "Head", ease((t - 0.201) * 1.482))


loft(
    V(),
    [
        (1.406, 0, 0.149, 0.138),
        (1.491, 0, 0.157, 0.134),
        (1.573, 0.008, 0.129, 0.108),
        (1.658, 0.017, 0.103, 0.102),
        (1.736, 0.026, 0.106, 0.093),
        (1.801, 0.034, 0.089, 0.081),
    ],
    throat,
    grey,
    (213, 119, 55, 46),
    24,
    31,
    0.017,
)
loft(
    head,
    [
        (-0.131, -0.01, 0.05, 0.066),
        (-0.081, 0.003, 0.093, 0.102),
        (-0.026, 0.016, 0.11, 0.119),
        (0.047, 0.007, 0.105, 0.12),
        (0.087, 0.003, 0.086, 0.094),
        (0.119, 0, 0.046, 0.063),
        (0.128, -0.012, 0.013, 0.011),
    ],
    W,
    grey,
    (221, 84, 54, 68),
    22,
    31,
    0.006,
)
for i in range(102):
    z = rf(1.541, 1.714)
    a = rf(-2.13, 2.13)
    out = P(sin(a), cos(a), 0)
    t = (z - 1.406) / 0.396
    feather(
        Z * z + F * 0.016 + out * (0.123 - 0.029 * t),
        -Z * rf(0.051, 0.094) + out * 0.031,
        rf(0.012, 0.023),
        out,
        throat(t),
        (216, 116),
        6,
        5,
        i % 15 == 3,
    )
for s in sides:
    out = P(0.774 * s, 0.633, 0)
    tangent = P(-0.633 * s, 0.774, 0)
    eye = head + P(0.081 * s, 0.079, 0.032)
    for i in range(31):
        p = eye + tangent * rf(-0.048, 0.029) + Z * rf(-0.093, -0.016)
        feather(
            p - out * 0.014,
            -tangent * 0.062 - Z * rf(0.037, 0.067) + out * 0.007,
            0.014,
            out,
            W,
            (209, 99),
            6,
            5,
        )
    oval(eye - out * 0.006, tangent * 0.047, Z * 0.043, out * 0.023, jet, W)
    oval(eye, tangent * 0.029, Z * 0.026, out * 0.019, black, W, 19, 14)
    oval(eye + out * 0.015, tangent * 0.018, Z * 0.017, out * 0.009, iris, W, 21, 16)
    ring(eye + out * 0.023, tangent * 0.014, Z * 0.014, 0.0013, W, pale)
    oval(eye + out * 0.024, tangent * 0.009, Z * 0.01, out * 0.003, black, W)
    bead(eye + out * 0.028 + Z * 0.006 + tangent * 0.004, 0.0033, W, sun)
    for j in sides:

        def lid(t, j=j):
            u = 2 * t - 1
            return (
                eye
                + tangent * u * 0.033
                + Z * (j * 0.021 * (1 - u * u) - 0.007 * u)
                + out * (0.021 - 0.013 * u * u)
            )

        rim(lid, 0.004, W if j < 0 else group(f"Lid.{s}"), jet)
        tube(
            lambda t: lid(t) + Z * 0.008 * j,
            lambda t: 0.002 + 0.008 * sin(t * pi),
            W,
            grey,
            17,
            8,
            patch(232, 49, 17, 11),
        )
        rim(lambda t: lid(t) + Z * j * 0.013 - out * 0.002, 0.0015, W, umber)
    for i in range(11):
        feather(
            lid(0.337 + 0.059 * i) + Z * 0.006,
            -tangent * 0.056 + Z * 0.009 + out * 0.016,
            0.013,
            out,
            W,
            (223, 49),
        )
    for i in range(18):
        a = rf(0.23, 1.66)
        out = P(s * sin(a), cos(a), 0)
        feather(
            head + out * 0.074 + Z * rf(0.057, 0.093),
            P(0.027 * s, -0.077, 0.008),
            0.019,
            out,
            W,
            (220, 44),
        )


def beak(t, v, j):
    d, z, r, k = profile(
        [
            (0.082, -0.013, 0.056, 0.044),
            (0.114, -0.008, 0.059, 0.039),
            (0.146, -0.004, 0.05, 0.037),
            (0.181, -0.001, 0.038, 0.029),
            (0.217, 0.001, 0.023, 0.016),
            (0.232, -0.003, 0.011, 0.009),
            (0.241, -0.016, 0.001, 0.001),
        ],
        t,
    )
    if j < 0:
        taper = 0.947
    else:
        taper = 1
    return head + P(
        -r * cos(pi * v),
        d * taper,
        z + j * (0.003 + k * (0.67 if j < 0 else 1) * sin(pi * v) ** 0.784),
    )


for j in sides:
    w = W if j > 0 else group("Bill")
    grid(
        31,
        26,
        lambda t, v: (beak(t, v, j), w, uv(235 + 33 * t, 67 - j * sin(pi * v) * 6)),
        bill,
        j > 0,
    )
    grid(
        19,
        5,
        lambda t, v: (beak(t, 0, j).lerp(beak(t, 1, j), v), w, (0, 0)),
        black,
        j < 0,
    )
    for i in (0, 1):
        rim(lambda t: beak(t, i, j), 0.0021, w, umber)
        rim(lambda t: beak(t, 0.073 + i * 0.854, j), 0.0016, w, jet)
        for m in range(3):
            rim(
                lambda t: beak(
                    0.064 + 0.688 * t, 0.125 + 0.041 * m + i * (0.75 - 0.082 * m), j
                ),
                0.0007,
                w,
                steel,
            )
for s in sides:
    p = beak(0.284, 0.5 + s * 0.252, 1)
    normal = P(0.656 * s, 0.274, 0.705).normalized()
    axis1 = P(0, 0.017, -0.004)
    axis2 = normal.cross(axis1).normalized() * 0.006
    oval(p, axis1, axis2, normal * 0.004, black, W)
    ring(p, axis1, axis2, 0.0019, W, jet)
    for j in range(7):
        feather(
            beak(0.056, 0.5 + s * (0.066 + 0.041 * j), 1),
            P(0.01 * s, 0.048 - j * 0.005, -0.005),
            0.008,
            normal,
            W,
            (245, 49),
        )


# Feather hood arches above the eyes and falls into a separate segmented mantle
def cap(t, v):
    a = (v - 0.5) * 3.786
    r = 0.149
    return head + P(
        r * sin(a),
        0.141 - 0.311 * t - 0.132 * (1 - cos(a)) * (1 - t),
        0.006 + r * cos(a) - 0.179 * t**3 - 0.026 * (1 - t) ** 4,
    )


grid(24, 39, lambda t, v: (cap(t, v), W, uv(159 + 61 * v, 51 + 47 * t)), grey)
tube(lambda t: cap(0, t), 0.004, W, grey, 48, 6, patch(195, 54))
for i in range(5):
    for j in range(19):
        u = 0.026 + i * 0.186
        v = (j + 0.451 + i % 2 * 0.294) / 19
        a = (v - 0.5) * 3.786
        out = P(sin(a), 0, cos(a))
        feather(
            cap(u, v) + out * 0.004,
            (cap(u + 0.214, v) - cap(u, v)) * 1.294 + out * 0.018,
            0.025,
            out,
            W,
            (170 + rf(0, 21), 57 + rf(-13, 26)),
            7,
            6,
            (j + i) % 6 == 0,
        )


# Stitched waistcoat beneath a travel coat
def trunk(t):
    return h.mix("Pelvis", "Chest", ease((t - 0.121) * 3.72))


loft(
    V(),
    [
        (0.801, 0, 0.156, 0.148),
        (0.922, 0, 0.198, 0.159),
        (1.059, 0, 0.181, 0.154),
        (1.161, 0, 0.176, 0.155),
        (1.275, 0, 0.187, 0.154),
        (1.381, 0.003, 0.216, 0.163),
        (1.473, 0.008, 0.233, 0.143),
        (1.522, 0, 0.191, 0.132),
        (1.588, 0, 0.114, 0.108),
    ],
    trunk,
    linen,
    (212, 245, 53, 56),
    31,
    37,
    0.039,
)
for j in range(4):
    belt = P(0.018, 0.163, 1.212 + 0.061 * j)
    ring(belt, X * 0.014, Z * 0.014, 0.0027, C, bronze)
    oval(belt, X * 0.012, Y * 0.006, Z * 0.012, steel, C)
    bead(belt + F * 0.006, 0.004, C, brass)
for s in sides:
    for j in range(5):
        a = tau * j / 5
        tube(
            lambda t: P(
                s * (0.017 + 0.105 * t + 0.006 * sin(13 * t + a)),
                0.147 - 0.041 * t + 0.005 * cos(13 * t + a),
                1.512 + 0.139 * t,
            ),
            0.008,
            C,
            linen,
            24,
            7,
            patch(203, 157),
        )
    oval(
        P(s * 0.016, 0.156, 1.514),
        X * 0.021,
        Y * 0.019,
        Z * 0.032,
        linen,
        C,
        16,
        11,
        uv(204, 159),
    )
    tube(
        lambda t: P(s * (0.014 + 0.03 * sin(5 * t)), 0.174, 1.512 - 0.094 * t),
        lambda t: 0.014 * (1 - 0.919 * t),
        C,
        linen,
        17,
        8,
        patch(191, 169),
    )
    for j in range(7):
        arc(
            [
                P(0.026 * s, 0.171, 1.432),
                P(rf(0.017, 0.048) * s, 0.176, rf(1.388, 1.414)),
            ],
            0.001,
            C,
            edge,
            4,
            4,
        )


def coat(t, v):
    a = 0.328 + v * (tau - 0.656)
    r = path([0.207, 0.213, 0.228, 0.243, 0.201], t)
    return P(r * sin(a), r * 0.826 * cos(a), 1.092 + t * 0.475 - 0.077 * t * cos(a))


grid(
    23,
    37,
    lambda t, v: (
        coat(t, v),
        trunk(0.423 + 0.577 * t),
        uv(263 + 24 * sin(tau * v), 285 - 106 * t),
    ),
    inkblue,
)
for s in sides:
    v = (s + 1) * 0.5
    tube(lambda t: coat(t, v), 0.009, C, hide, 22, 7, patch(174, 233))
    for i in range(5):
        p = coat(0.059 + 0.169 * i, v) + P(-s * 0.024, 0.003, 0)
        ring(p, X * 0.012, Z * 0.012, 0.002, C, brass)
        oval(p, X * 0.011, Y * 0.004, Z * 0.011, bronze, C)
    for j in range(4):
        for i in range(11):
            a = pi * (i + 0.013 + j % 2 * 0.458) / 11
            out = P(s * sin(a), cos(a), 0)
            p = (
                P(0.156 * s, 0, 1.576)
                + out * (0.039 + 0.044 * j)
                - Z * (0.051 * j + 0.029 * cos(a))
            )
            feather(
                p,
                out * rf(0.072, 0.114) + P(s * 0.027, 0, -0.103 - 0.013 * j),
                rf(0.024, 0.041),
                out,
                group(f"Ruff.{s}"),
                (273 + rf(-12, 23), 152 + rf(-13, 14)),
                7,
                6,
                i % 5 == 0,
            )
for i in range(59):
    a = rf(-1.381, 1.381)
    t = rf(0, 1)
    out = P(sin(a), -cos(a), 0)
    feather(
        P(0.156 * sin(a), -0.117 * cos(a), 1.572 - 0.209 * t),
        P(0.048 * sin(a), -0.089, -0.164),
        0.047,
        out,
        C,
        (286, 158),
        7,
        6,
        i % 6 == 1,
    )
strap = [
    P(0.171, 0.122, 1.563),
    P(0.063, 0.184, 1.436),
    P(-0.043, 0.194, 1.292),
    P(-0.133, 0.131, 1.131),
    P(-0.19, -0.052, 1.064),
    P(0.049, -0.173, 1.259),
    P(0.164, -0.128, 1.509),
    P(0.171, 0.122, 1.563),
]
grid(
    43,
    4,
    lambda t, v: (
        path(strap, t) + P(0.032 * (v - 0.5), 0, -0.032 * (v - 0.5)),
        C,
        uv(212 + 11 * v, 216 + 32 * t),
    ),
    hide,
    True,
)
for j in sides:
    rim(lambda t: path(strap, t) + P(0.016 * j, 0, -0.016 * j), 0.002, C, edge, 41)
ring(P(0.019, 0.194, 1.376), P(0.016, 0, -0.016), P(0.019, 0, 0.019), 0.004, C, brass)


# Eight independently driven coat panels and a frayed sash
def panel(t, v):
    a = 0.119 + 0.119 * t + v * (tau - 0.238 - 0.238 * t)
    r = (
        path([0.191, 0.237, 0.264, 0.287, 0.317, 0.341], t)
        + 0.021 * sin(12 * a + 4 * t)
        + 0.009 * cos(17 * a - 7 * t)
    )
    return P(
        r * sin(a),
        r * 0.832 * cos(a) - 0.011 * t,
        1.169
        - t * (0.761 - 0.092 * cos(a) + 0.071 * sin(7 * a + 1))
        + 0.036 * sin(79 * a) * t**9
        + 0.021 * cos(36 * a) * t**9,
    )


def panelw(t, v):
    n = v * 8
    a = int(n)
    return h.mix(f"Coat.{a%8}", f"Coat.{(a+1)%8}", n - a)


grid(
    33,
    131,
    lambda t, v: (
        panel(t, v),
        panelw(t, v),
        uv(129 + 41 * (1 + sin(tau * v)), 329 + t * 212),
    ),
    inkblue,
    True,
)
for side in (0, 1):
    rim(lambda t: panel(t, side), 0.006, lambda t: panelw(t, side), umber, 48)
    for i in range(4):
        t = 0.154 + i * 0.216
        p = panel(t, side * 0.967 + 0.016) + F * 0.008
        ring(p, X * 0.014, Z * 0.014, 0.003, panelw(t, side), bronze)
        bead(p, 0.007, panelw(t, side), brass)
for i in range(119):
    v = rf(0, 1)
    p = panel(1, v)
    arc(
        [p, p + P(rf(-0.013, 0.013), rf(-0.011, 0.011), rf(-0.042, -0.009))],
        0.0018,
        panelw(1, v),
        edge,
        4,
        3,
    )
for u, v in ((0.719, 0.931), (0.347, 0.172), (0.563, 0.463)):

    def darn(t, r):
        a = v + 0.056 * (r - 0.5)
        return (
            panel(u + 0.149 * (t - 0.5), a) + P(sin(tau * a), cos(tau * a), 0) * 0.014
        )

    w = panelw(u, v)
    grid(
        9, 12, lambda t, r: (darn(t, r), w, uv(158 + 27 * r, 486 + 49 * t)), linen, True
    )
    for j in range(12):
        for k in (0, 1):
            arc(
                [darn(j / 12, k), darn(j / 12, k + 0.071 * (1 - 2 * k))],
                0.0014,
                w,
                edge,
                3,
                4,
            )
for i in range(7):
    tube(
        lambda t: P(
            0.205 * sin(t * tau),
            0.179 * cos(t * tau),
            1.14
            + 0.013 * i
            + 0.009 * sin(7 * tau * t + i * 0.57)
            + 0.008 * cos(tau * t * 2),
        ),
        0.014,
        B,
        saffron,
        61,
        8,
        patch(226, 281, 35, 21),
    )
knot = P(0.105, 0.179, 1.167)
for i in range(5):
    ring(
        knot + X * (i - 2) * 0.016,
        P(0.009, 0.038, 0),
        P(0.018, 0, 0.054),
        0.011,
        B,
        ochre if i % 2 else brass,
    )


def sash(t, v):
    return knot + P(
        (v - 0.5) * (0.078 + 0.029 * t) + 0.042 * t + 0.013 * cos(9 * t),
        0.015 + 0.11 * t + 0.009 * cos(17 * v + 7 * t),
        -0.514 * t + 0.037 * sin(7 * v) * t + 0.023 * cos(39 * v) * t**7,
    )


def sashw(t):
    return h.mix("Sash", "Fray", ease((t - 0.46) * 4.71))


grid(
    37,
    23,
    lambda t, v: (sash(t, v), sashw(t), uv(259 + 24 * v, 312 + 151 * t)),
    saffron,
    True,
)
for j in (0, 1):
    rim(lambda t: sash(t, j), 0.003, sashw, ochre, 33)
for i in range(29):
    p = sash(1, rf(0, 1))
    arc(
        [p, p + P(rf(-0.012, 0.012), 0.006, rf(-0.048, -0.016))],
        0.0018,
        group("Fray"),
        ochre,
        4,
        3,
    )
for s in sides:
    a, b, c = legs[s]
    T = group(f"Thigh.{s}")
    S = group(f"Shin.{s}")
    H = group(f"Foot.{s}")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: path([0.101, 0.116, 0.113, 0.109, 0.104], t),
        T,
        linen,
        14,
        16,
        patch(169, 578, 25, 37),
    )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path(
            [
                0.106,
                0.119,
                0.122,
                0.092,
                0.101,
                0.067,
                0.052,
                0.032,
                0.028,
                0.023,
                0.018,
            ],
            t,
        ),
        S,
        linen,
        24,
        16,
        patch(156, 599, 23, 47),
    )
    for j in range(7):
        p = b.lerp(c, 0.298 + j * 0.047)
        r = 0.101 - j * 0.009
        tube(
            lambda t: p
            + P(
                sin(t * tau) * r, cos(t * tau) * r, 0.014 * cos(t * tau * 3 + 0.462 * j)
            ),
            0.011,
            S,
            linen,
            26,
            6,
            patch(159, 601),
        )
    for j in range(16):
        p = b.lerp(c, 0.614 + j * 0.023)
        r = 0.044 - 0.00149 * j
        ring(p, X * r, Y * r, 0.0024, S, umber, 16, 4)
    ellipse(c - Z * 0.021, 0.031, 0.044, 0.039, H, hide, 172, 701)
    for j in (-1, 0, 1, 2):
        target = (
            P(0.102 * j, 0.184 - 0.032 * abs(j), -0.074)
            if j < 2
            else P(0.031 * s, -0.094, -0.061)
        )
        line = [
            c - Z * 0.028,
            c + target * 0.446 - Z * 0.031,
            c + target * 0.72 - Z * 0.015,
            c + target,
        ]
        tube(
            lambda t: path(line, t),
            lambda t: 0.019 - 0.01 * t,
            H,
            hide,
            19,
            10,
            patch(168, 717),
        )
        end = line[-1]
        arc(
            [
                end,
                end + P(target.x * 0.133, target.y * 0.104, 0),
                end + P(target.x * 0.214, target.y * 0.182, -0.022),
            ],
            lambda t: 0.01 * (1 - 0.952 * t),
            H,
            jet,
            11,
            7,
        )
        forward = target.normalized()
        side = forward.cross(Z).normalized()
        up = side.cross(forward)
        for i in range(10):
            t = 0.161 + 0.074 * i
            r = 0.021 - 0.01 * t
            rim(
                lambda v: path(line, t) + r * (side * cos(pi * v) + up * sin(pi * v)),
                0.0016,
                H,
                umber,
                7,
                4,
            )
    idx = [i for i, q in enumerate(h.weights) if q == H]
    height = min(h.verts[i].z for i in idx)
    for i in idx:
        h.verts[i].z -= height
# Narrow talons and worn cuffs
for s in sides:
    a, b, c = arms[s]
    A = group(f"Arm.{s}")
    R = group(f"Forearm.{s}")
    D = group(f"Hand.{s}")
    K = group(f"Cuff.{s}")
    tube(
        lambda t: a.lerp(b, t),
        lambda t: path([0.081, 0.104, 0.091, 0.108, 0.097, 0.086], t),
        A,
        inkblue,
        19,
        16,
        patch(160, 253, 42, 65),
    )
    for j in range(5):
        p = a.lerp(b, 0.472 + j * 0.108)
        tube(
            lambda t: p
            + P(
                0.101 * sin(t * tau),
                0.101 * cos(t * tau),
                0.014 * cos(t * tau * 3 + 0.462 * j),
            ),
            0.009,
            A,
            inkblue,
            26,
            6,
            patch(164, 238),
        )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: path([0.084, 0.095, 0.086, 0.079, 0.049], t),
        R,
        inkblue,
        17,
        19,
        patch(141, 302, 33, 59),
    )
    along = (c - b).normalized()
    side = along.cross(Z).normalized()
    up = side.cross(along).normalized()

    def cuff(t, v):
        a = tau * v
        r = 0.091 + 0.014 * t + 0.006 * sin(a * 6 + 2 * t)
        return (
            b.lerp(c, 0.431 + 0.467 * t)
            + r * (side * sin(a) + up * cos(a))
            + along * 0.009 * sin(12 * a) * t
        )

    grid(
        15,
        31,
        lambda t, v: (cuff(t, v), K, uv(113 + 31 * t, 321 + 14 * sin(tau * v))),
        linen,
    )
    for j in range(3):
        rim(lambda t: cuff(0.048 + 0.452 * j, t), 0.003, K, edge, 41)
    for j in range(31):
        p = cuff(1, j / 31)
        arc([p, p + along * rf(0.009, 0.034)], 0.0017, K, edge, 4, 4)
    ellipse(c, 0.057, 0.061, 0.061, D, hide, 316, 253)
    hand = c + P(-0.021, 0.036, 0.017) if s > 0 else c + P(0.031, 0.029, -0.037)
    ellipse(hand, 0.069, 0.051, 0.075, D, hide, 321, 247)
    for i in range(5):
        line = fingers[s, i]
        w = group(f"Digit.{s}.{i}")
        tube(
            lambda t: path(line, t),
            lambda t: path([0.021, 0.018, 0.019, 0.014, 0.016, 0.011, 0.006], t),
            w,
            hide,
            17,
            9,
            patch(319, 228, 29, 26),
        )
        tip = line[-1]
        d = (tip - line[-2]).normalized()
        arc(
            [line[-2].lerp(tip, 0.361) + F * 0.009, tip + F * 0.008, tip + d * 0.021],
            lambda t: 0.009 * (1 - 0.926 * t),
            w,
            jet,
            8,
            6,
        )
        for j in range(6):
            p = path(line, 0.251 + j * 0.081)
            direction = (path(line, 0.251 + j * 0.081 + 0.034) - p).normalized()
            tangent = direction.cross(F).normalized()
            n = tangent.cross(direction)
            rim(
                lambda t: p + 0.018 * (tangent * cos(pi * t) + n * sin(pi * t)),
                0.0014,
                w,
                umber,
                6,
                4,
            )
# Three offset ash rails with round pins and raised brass saddles
for i in range(3):
    w = group(f"Brush.{i}")
    p, q = pins[i : i + 2]
    rod = (q - p).normalized()
    a = rod.cross(hinge).normalized()
    tube(
        lambda t: p.lerp(q, t),
        lambda t: 0.016 + 0.002 * sin(t * pi),
        w,
        hide,
        13,
        12,
        patch(321, 184, 15, 75),
    )
    for j in range(3):
        v = tau * j / 3
        d = a * cos(v) + hinge * sin(v)
        arc([p + d * 0.016, q + d * 0.016], 0.0017, w, bronze)
    for j in (0, 1):
        for k in range(4):
            d = 0.032 + 0.021 * k
            ring(
                p.lerp(q, d if not j else 1 - d),
                a * 0.018,
                hinge * 0.018,
                0.003,
                w,
                brass if k == 0 else steel,
                14,
            )
    oval(p, hinge * 0.022, right * 0.024, shaft * 0.024, steel, w)
    for j in sides:
        ring(p + hinge * 0.021 * j, right * 0.014, shaft * 0.014, 0.003, w, brass, 14)
        bead(p + hinge * 0.023 * j, 0.009, w, bronze)
sweep = group("Soot")
core = pins[3]
bead(core, 0.042, sweep, steel)
for i in range(3):
    ring(
        core + shaft * (i - 1) * 0.011,
        right * 0.036,
        hinge * 0.036,
        0.004,
        sweep,
        brass,
    )
for i in range(227):
    a = i * tau * 0.618
    radius = rf(0.113, 0.166)
    tilt = rf(-0.094, 0.11)
    out = right * cos(a) + hinge * sin(a)
    p = core + out * 0.026
    q = core + out * radius + shaft * tilt
    arc(
        [p, p.lerp(q, 0.456) + shaft * 0.007, q],
        lambda t: 0.0038 * (1 - 0.771 * t),
        sweep,
        jet if i % 4 else umber,
        5,
        4,
    )
    if i % 13 == 0:
        bead(q, 0.0034, sweep, bronze, 6)
for i in range(9):
    w = group(f"Cinder.{i}")
    for j in range(7):
        p = axis + P(rf(-0.063, 0.062), rf(-0.069, 0.063), rf(-0.076, 0.076))
        oval(p, 0.018 * X, 0.012 * Y, 0.019 * Z, jet, w, 7, 4)
        arc(
            [p + F * 0.009, p + P(0.039, 0.009, 0.029)],
            lambda t: 0.004 * (1 - t * 0.932),
            w,
            spark,
            4,
            4,
        )
# Overlapping nape and scapular rows conceal the shoulder seam when he bows
for i in range(5):
    for j in range(15):
        a = (j - 7 + i % 2 * 0.5) * 0.196
        out = P(sin(a), -cos(a), 0)
        p = Z * (1.74 - 0.047 * i) + out * (0.094 + i * 0.015)
        feather(
            p,
            out * 0.077 - Z * rf(0.123, 0.181),
            rf(0.022, 0.039),
            out,
            throat(0.923 - 0.124 * i),
            (185 + rf(-10, 10), 56 + rf(-9, 9)),
            7,
            6,
            j % 6 == 1,
        )
for s in sides:
    for i in range(16):
        a = (i - 8) * 0.129
        out = P(s * cos(a), sin(a), 0)
        feather(
            P(0.102 * s, 0, 1.581) + out * 0.016,
            out * 0.15 - Z * (0.078 + 0.062 * a),
            0.039,
            (out + Z).normalized(),
            C,
            (266, 154),
            7,
            6,
        )
h.finish("Chimney testimony")
counts = (112, 38, 92, 23, 95, 78)
rod1 = pins[2] - pins[1]
rod2 = pins[3] - pins[2]
open1 = rod1.rotation_difference(shaft)
open2 = rod2.rotation_difference(rod1)


def pose(name, t, p, key, beat):
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def brush(*args):
        return beat("Attack", *(v / 92 for v in args))

    breathe = sin(p) * (name == "Idle")
    hear = beat("Idle", 0.187, 0.391, 0.492, 0.713)
    blink = beat("Idle", 0.249, 0.283, 0.292, 0.332) + beat(
        "Idle", 0.7, 0.744, 0.753, 0.791
    )
    step = sin(p) * (name == "Move")
    bob = sin(2 * p) * (name == "Move")
    crouch = brush(0, 18, 26, 42)
    cock = brush(9, 29, 35, 49)
    unwrap = brush(19, 36, 59, 74)
    sweep = brush(32, 47, 50, 64)
    across = brush(49, 59, 64, 81)
    draw = brush(61, 75, 78, 92)
    shock = beat("Hit", 0, 0.24, 0.276, 0.747)
    duck = beat("Hit", 0.31, 0.562, 0.691, 1)
    salute = beat("Victory", 0, 0.241, 0.29, 0.581)
    high = beat("Victory", 0.156, 0.42, 0.674, 0.949)
    call = beat("Victory", 0.28, 0.41, 0.561, 0.792)
    knee = beat("Yield", 0, 0.491)
    bow = beat("Yield", 0.417, 0.831)
    sway = (
        0.062 * breathe
        + 0.116 * step
        - 0.151 * crouch
        + 0.182 * cock
        - 0.178 * sweep
        + 0.278 * across
        - 0.086 * draw
        + 0.243 * shock
        - 0.242 * duck
        - 0.112 * salute
        + 0.169 * high
        + 0.112 * knee
    )
    shift = P(
        0.034 * step
        - 0.023 * crouch
        + 0.063 * cock
        - 0.055 * across
        + 0.043 * shock
        + 0.041 * salute
        - 0.092 * knee,
        0.013 * breathe
        - 0.051 * crouch
        + 0.226 * sweep
        + 0.088 * across
        - 0.043 * draw
        - 0.082 * shock
        - 0.067 * knee,
        -0.019 * abs(step)
        - 0.072 * crouch
        - 0.048 * sweep
        - 0.036 * across
        - 0.031 * draw
        - 0.056 * duck
        - 0.044 * salute
        - 0.093 * knee
        - 0.073 * bow,
    )
    turn = Q(
        Z,
        0.083 * step
        + 0.148 * cock
        - 0.092 * sweep
        - 0.213 * across
        + 0.196 * shock
        - 0.093 * salute
        + 0.081 * knee,
    )
    spine = Q(
        X,
        0.024 * breathe
        + 0.041 * bob
        + 0.059 * hear
        + 0.161 * crouch
        - 0.176 * cock
        + 0.182 * sweep
        + 0.114 * across
        - 0.126 * draw
        - 0.195 * shock
        + 0.24 * duck
        + 0.152 * salute
        - 0.136 * high
        + 0.112 * knee
        + 0.289 * bow,
    ) @ Q(
        Z,
        -0.171 * step
        + 0.104 * hear
        + 0.236 * cock
        - 0.327 * sweep
        - 0.388 * across
        + 0.193 * draw
        + 0.213 * shock
        - 0.221 * high
        - 0.167 * bow,
    )
    nod = (
        Q(
            Z,
            0.157 * breathe
            + 0.384 * hear
            + 0.094 * step
            - 0.33 * cock
            + 0.272 * sweep
            + 0.328 * across
            - 0.128 * draw
            + 0.114 * shock
            + 0.184 * high
            - 0.267 * knee,
        )
        @ Q(
            X,
            0.068 * breathe
            + 0.074 * bob
            + 0.117 * hear
            + 0.166 * crouch
            - 0.098 * cock
            - 0.139 * sweep
            + 0.19 * across
            + 0.106 * draw
            - 0.174 * shock
            + 0.218 * duck
            + 0.193 * salute
            - 0.189 * call
            + 0.236 * knee
            + 0.117 * bow,
        )
        @ Q(
            Y,
            0.193 * hear
            - 0.092 * step
            + 0.148 * shock
            - 0.131 * duck
            + 0.131 * high
            + 0.172 * bow,
        )
    )
    key("Root")
    key("Pelvis", turn, shift)
    key("Chest", spine)
    key("Head", nod)
    key(
        "Bill",
        Q(
            X,
            0.051 * breathe
            + 0.042 * hear
            + 0.061 * bob
            + 0.148 * unwrap
            + 0.173 * shock
            + 0.309 * call * (1 + 0.61 * sin(8 * p))
            + 0.063 * knee,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            -0.08 * abs(step)
            - 0.11 * sweep
            - 0.142 * across
            - 0.121 * duck
            - 0.263 * knee
            + 0.027 * breathe,
        )
        @ Q(Y, sway),
    )
    key("Fray", Q(X, -sway * 0.601) @ Q(Y, sway * 0.946))
    for i in range(8):
        a = tau * i / 8
        flare = (
            0.022 * breathe
            + 0.124 * step * sin(a)
            + 0.048 * bob * cos(a)
            + 0.066 * cock
            + 0.107 * sweep
            + 0.124 * across
            + 0.062 * shock
            + 0.043 * high
            + 0.096 * knee
            + 0.086 * bow
        )
        key(
            f"Coat.{i}",
            Q(
                X,
                -cos(a) * flare
                - 0.083 * step
                - 0.132 * sweep
                + 0.17 * shock
                - 0.109 * knee,
            )
            @ Q(Y, -sin(a) * flare + 0.143 * across - 0.064 * duck),
        )
    for s in sides:
        key(
            f"Ruff.{s}",
            Q(
                X,
                0.033 * breathe
                + 0.117 * step * s
                + 0.223 * cock
                - 0.294 * sweep
                - 0.153 * across
                + 0.19 * shock
                + 0.153 * salute
                - 0.16 * knee,
            )
            @ Q(Y, -s * (0.121 * unwrap + 0.148 * shock + 0.182 * high)),
        )
        key(
            f"Lid.{s}",
            shift=-Z * 0.029 * (blink + 0.88 * shock + 0.62 * salute + 0.832 * bow),
        )
        a, b, c = legs[s]
        phase = (t + 0.5 * (s < 0)) % 1
        v = min(1, phase / 0.411)
        stride = (
            0.147
            * (2 * ease(v) - 1 if phase < 0.411 else 1 - 2 * (phase - 0.411) / 0.589)
            * (name == "Move")
        )
        lift = (
            0.121 * sin(pi * v) * (name == "Move")
            + 0.103 * shock * (s < 0)
            + 0.087 * salute * (s > 0)
        )
        target = c + P(
            0.069 * s * knee,
            stride - 0.142 * knee * (s < 0) - 0.092 * shock * (s < 0),
            lift,
        )
        u, v, slide = solve(
            a, b, c, axis + shift + turn @ (a - axis), target, P(0.107 * s, 1, 0)
        )
        key(f"Thigh.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted() @ Q(X, 0.587 * lift))
        a, b, c = arms[s]
        if s > 0:
            # Unfold to the outer side and rotate the whole tool through the sweep
            q = (
                Q(
                    Z,
                    0.049 * breathe
                    + 0.138 * cock
                    - 0.678 * across
                    + 0.148 * shock
                    - 0.358 * brush(41, 49, 51, 61),
                )
                @ Q(
                    Y,
                    0.047 * step
                    + 0.481 * cock
                    - 0.262 * sweep
                    - 0.583 * across
                    + 0.116 * high
                    + 0.189 * knee,
                )
                @ Q(
                    X,
                    0.083 * breathe
                    + 0.121 * step
                    - 0.129 * crouch
                    + 0.599 * cock
                    + 1.612 * sweep
                    + 1.239 * across
                    + 0.241 * draw
                    - 0.34 * shock
                    - 0.155 * high
                    + 0.719 * bow,
                )
            )
            shoulder = axis + shift + turn @ (chest - axis + spine @ (a - chest))
            desired = c + P(
                0.036 * breathe
                + 0.033 * step
                + 0.193 * cock
                - 0.11744 * sweep
                - 0.342 * across
                + 0.054 * draw
                + 0.093 * shock
                + 0.112 * high
                + 0.136 * knee,
                0.041 * breathe
                + 0.077 * step
                - 0.088 * crouch
                + 0.083 * cock
                + 0.4886 * sweep
                + 0.135 * across
                - 0.061 * draw
                - 0.149 * shock
                + 0.051 * high
                + 0.029 * knee,
                0.023 * breathe
                + 0.052 * bob
                - 0.056 * crouch
                + 0.115 * cock
                - 0.00706 * sweep
                - 0.137 * across
                - 0.069 * draw
                + 0.152 * shock
                + 0.277 * high
                - 0.192 * knee
                - 0.284 * bow,
            )
            u, v, slide = solve(a, b, c, shoulder, desired, b - a)
            key(f"Arm.{s}", (turn @ spine).inverted() @ u)
            key(f"Forearm.{s}", u.inverted() @ v)
            key(f"Hand.{s}", v.inverted() @ q)
            q1 = Q().slerp(open1, unwrap)
            q2 = Q().slerp(open2, brush(27, 43, 56, 68))
            if name == "Attack" and frame == 49:
                contact = desired - slide + q @ (pins[1] - c + q1 @ (rod1 + q2 @ rod2))
                assert (contact - P(0, 2.17, 1.16)).length < 0.0001
        else:
            u = Q(
                Y,
                0.061 * breathe
                + 0.132 * hear
                + 0.14 * cock
                + 0.471 * sweep
                + 0.393 * across
                + 0.331 * shock
                + 0.143 * high
                + 0.257 * knee,
            ) @ Q(
                X,
                0.045 * breathe
                - 0.31 * step
                - 0.373 * cock
                + 0.773 * sweep
                + 0.837 * across
                - 0.381 * shock
                - 0.166 * salute
                + 0.129 * bow,
            )
            v = Q(
                X,
                -0.093 * breathe
                - 0.218 * hear
                + 0.074 * step
                - 0.194 * crouch
                - 0.151 * unwrap
                - 0.206 * sweep
                - 0.116 * across
                - 0.354 * shock
                - 0.913 * salute
                - 0.346 * high
                + 0.481 * bow,
            )
            key(f"Arm.{s}", u)
            key(f"Forearm.{s}", v)
            key(
                f"Hand.{s}",
                Q(Y, sway * 0.61) @ Q(X, 0.163 * shock - 0.188 * high + 0.15 * bow),
            )
        key(f"Cuff.{s}", Q(X, sway * 0.134))
        key(f"Grip.{s}")
        for i in range(5):
            key(f"Digit.{s}.{i}", Q(Y, (0.092 if s > 0 else 1) * sway * (1 + i * 0.13)))
    key("Brush.0")
    key("Brush.1", q1)
    key("Brush.2", q2)
    key(
        "Soot",
        Q(
            shaft,
            0.317 * breathe
            + 0.46 * step
            + 0.328 * shock
            + 1.72 * high
            + 3.4 * unwrap
            + 1.26 * across,
        ),
    )
    for i in range(9):
        label = f"Cinder.{i}"
        size = brush(45 + i % 3, 49 + i % 3, 52 + i % 3, 63 + i % 3)
        d = max(0, min(1, (frame - 49) / 16))
        point = P(
            (i - 4) * 0.129 - 0.57 * d,
            2.169 - 0.024 * abs(i - 4) + 0.173 * d,
            1.164 + 0.099 * sin(i * 4) + d * (0.451 * sin(i * 1.66) - 0.174),
        )
        key(
            label,
            turn.inverted() @ Q(Y, (d * 6 + i) * size),
            turn.inverted() @ (point - axis - shift) if size else V(),
        )
        bone = rig.pose.bones[label]
        bone.scale = (max(0.0001, size),) * 3
        bone.keyframe_insert("scale", frame=frame)


bake(rig, counts, pose)
