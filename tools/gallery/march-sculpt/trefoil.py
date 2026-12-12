"""Maud Trefoil · Circuit justice of the Court of Hide and Horn.
blender -t 1 -b --python-exit-code 1 -P trefoil.py -- /tmp/maud_trefoil/model.glb
"""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    grid,
    tube,
    oval,
    group,
    mix,
    path,
    profile,
    ease,
    solve,
    joint,
    material,
    paint,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
rng = random.Random(7993)
rf = rng.uniform
sides = (-1, 1)


def alloy(name, color, rough=0.44, metal=0.41):
    m = material(name, color)
    m.roughness = rough
    m.metallic = metal
    return m


def ball(c, d, w, m, n=12):
    oval(c, X * d, Y * d, Z * d, m, w, n, max(5, n // 2))


def band(c, a, b, r, w, m, n=28, k=6):
    tube(lambda u: c + a * cos(u * tau) + b * sin(u * tau), r, w, m, n, k)


def stroke(points, r, w, m, n=10, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def sheet(a, b, fn, w, m, flip=False):
    grid(a, b, lambda u, v: (fn(u, v), w, (u, v)), m, flip)


def addFur(start, direction, normal, width, w, m):
    # A shallow arched guard hair catches rim light along its ridge.
    i = len(h.verts)
    if m not in h.materials:
        h.materials.append(m)
    index = h.materials.index(m)
    a = direction.cross(normal).normalized() * width
    for p in [
        start - a,
        start + direction * 0.41 + normal * width * 0.82,
        start + a,
        start + direction,
    ]:
        h.verts.append(p)
        h.uvs.append((0, 0))
        h.weights.append(w)
    h.faces.extend(((i, i + 2, i + 1), (i, i + 1, i + 3), (i + 1, i + 2, i + 3)))
    h.indices.extend((index, index, index))


rootdir = Path(__file__).resolve().parents[3]
art = rootdir / "site/factions/pelt_court/maud_trefoil.png"
h.front = paint("Court of Hide and Horn", art)
s = bpy.context.scene
armature = bpy.data.armatures.new("The Circuit")
rig = h.rig = bpy.data.objects.new("Maud Trefoil", armature)
s.collection.objects.link(rig)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = armature.edit_bones
root = bones.new("Root")
pelvis = V((0, 0, 0.843))
belt = V((0, 0, 1.154))
head = V((0, -0.163, 1.638))
root.head = pelvis
root.tail = pelvis + Z * 0.185
joint("Spine", belt, belt + Z * 0.261, "Root")
joint("Head", head, head + F * 0.218, "Spine")
joint("Jaw", head + F * 0.089 - Z * 0.066, head + F * 0.23 - Z * 0.079, "Head")
arms = {}
legs = {}
eyes = {}
ears = {}
for side in sides:
    k = str(side)
    a = V((0.228 * side, 0.004, 1.374))
    b = V((0.334 * side, -0.052, 1.086))
    c = V((0.462, -0.246, 0.946)) if side > 0 else V((-0.274, -0.341, 1.087))
    arms[side] = (a, b, c)
    joint("Arm." + k, a, b, "Spine")
    joint("Forearm." + k, b, c, "Arm." + k)
    joint("Hand." + k, c, c + F * 0.114, "Forearm." + k)
    joint("Flounce." + k, b, b - Z * 0.33, "Arm." + k)
    a = V((side * 0.127, 0, 0.843))
    b = V((side * 0.159, -0.148, 0.464))
    c = V((side * 0.193, -0.036 - side * 0.048, 0.086))
    legs[side] = (a, b, c)
    joint("Thigh." + k, a, b, "Root")
    joint("Shin." + k, b, c, "Thigh." + k)
    joint("Foot." + k, c, c + F * 0.145, "Shin." + k)
    joint("Pleat." + k, b, b - Z * 0.392, "Root")
    eyes[side] = head + F * 0.184 + X * side * 0.093 + Z * 0.038
    ears[side] = head + X * side * 0.144 + Z * 0.135 - Y * 0.006
    joint("Blink." + k, eyes[side], eyes[side] + Z * 0.038, "Head")
    joint("Ear." + k, ears[side], ears[side] + Z * 0.048, "Head")
scroll = arms[-1][2] + F * 0.069 + X * 0.015
hinge = arms[1][2] + F * 0.067 - Z * 0.056
pan = hinge - Z * 0.278
joint("Writs", scroll, scroll + Z * 0.19, "Hand.-1")
joint("Bail", hinge + Z * 0.042, hinge, "Hand.1")
joint("Chain", hinge, pan, "Bail")
joint("Pan", pan, pan - Z * 0.061, "Chain")
joint("Drop", pan + X * 0.058 - Z * 0.066, pan + X * 0.058 - Z * 0.106, "Pan")
joint(
    "Seals",
    belt - X * 0.083 + F * 0.237,
    belt - X * 0.083 + F * 0.237 - Z * 0.188,
    "Spine",
)
joint("Train", pelvis + Y * 0.14, pelvis + Y * 0.14 - Z * 0.648, "Root")
bpy.ops.object.mode_set(mode="OBJECT")

ermine = material("Ivory stripe", (0.543, 0.463, 0.378))
pearl = material("Winter tips", (0.719, 0.626, 0.479))
ash = material("Pewter", (0.185, 0.153, 0.132))
slate = alloy("Rhinarium", (0.057, 0.044, 0.036), 0.393, 0)
velvet = material("Black guard hairs", (0.017, 0.013, 0.013))
ebony = alloy("Nostrils", (0.003, 0.002, 0.003), 0.81, 0)
coal = material("Carbon", (0.032, 0.025, 0.023))
leather = alloy("Nose", (0.023, 0.016, 0.015), 0.334, 0)
grey = material("Ash guard hairs", (0.093, 0.071, 0.061))
char = material("Root grey", (0.043, 0.035, 0.031))
sepia = material("Toast", (0.325, 0.227, 0.151))
frost = (pearl, ermine, ermine, ermine, pearl, sepia, ash)
soot = (ebony, velvet, velvet, coal, velvet, coal, grey)
greys = (ash, ash, grey, grey, coal, slate, sepia, ermine)
face = group("Head")
# Meles meles has a long taper to the rhinarium and a compact jaw.
# Depth planes run from occiput toward nose. Stripes are cut around the
# same contours as the bone structure and continue above the temples.
sections = [
    (-0.195, -0.012, 0.007, 0.008),
    (-0.162, 0.011, 0.141, 0.14),
    (-0.081, 0.016, 0.195, 0.182),
    (0.011, 0.009, 0.211, 0.192),
    (0.086, 0.002, 0.192, 0.17),
    (0.135, -0.008, 0.153, 0.136),
    (0.181, -0.022, 0.114, 0.111),
    (0.221, -0.038, 0.092, 0.094),
    (0.261, -0.049, 0.083, 0.072),
    (0.306, -0.048, 0.069, 0.052),
    (0.334, -0.047, 0.037, 0.023),
]


def cranium(t, a):
    d, z, x, r = profile(sections, t)
    return head + F * d + X * x * sin(a) + Z * (z + r * cos(a))


def temple(t):
    return 0.25 + 0.369 * ease((t - 0.086) / 0.526) - 0.21 * ease((t - 0.616) / 0.326)


def cheek(t):
    return 1.728 + 0.256 * cos(5 * t + 1.1) - 0.37 * ease((t - 0.685) / 0.275)


def patch(t, u, i):
    limits = (0, temple(t), cheek(t), 2.215 + 0.29 * t, pi)
    return limits[i] + (limits[i + 1] - limits[i]) * u


for side in sides:
    for j, m in enumerate([ermine, velvet, ermine, ash]):
        sheet(
            51,
            10 + j,
            lambda t, v: cranium(t, side * patch(t, v, j)),
            face,
            m,
            side == 1,
        )
    for j in range(2264):
        t = rf(0.083, 0.959)
        a = rf(0, pi)
        p = cranium(t, side * a)
        n = (
            (cranium(t + 0.001, side * a) - p).cross(cranium(t, side * a + 0.004) - p)
        ).normalized()
        if (p - eyes[side]).length < 0.047:
            continue
        span = rf(0.012, 0.032) * (0.532 + 1.33 * ease((0.792 - t) / 0.35))
        flick = (
            Y + X * side * (0.163 + rf(-0.32, 0.11)) - Z * (0.135 + 0.538 * a / pi)
        ).normalized()
        fall = (flick - n * flick.dot(n)).normalized()
        pale = (
            a < temple(t) + rf(-0.075, 0.075)
            or cheek(t) + rf(-0.086, 0.093) < a < 2.228 + 0.31 * t
        )
        m = rng.choice(frost if pale else soot if a < 1.94 else greys)
        addFur(
            p - n * 0.00125,
            (fall + n * rf(0.124, 0.411)) * span,
            n,
            span * rf(0.042, 0.151),
            face,
            m,
        )
# Lower jowl. A dark furrow leads back from each side of the nose.
oval(
    head + F * 0.185 - Z * 0.093,
    X * 0.091,
    Y * 0.127,
    Z * 0.063,
    ash,
    group("Jaw"),
    20,
    13,
)
oval(
    head + F * 0.247 - Z * 0.098,
    X * 0.074,
    Y * 0.075,
    Z * 0.033,
    ash,
    group("Jaw"),
    23,
    12,
)
for s in sides:
    stroke(
        [
            head + F * d + Z * z + X * x * s
            for d, x, z in [
                (0.316, 0, -0.083),
                (0.304, 0.051, -0.083),
                (0.254, 0.077, -0.086),
                (0.229, 0.084, -0.08),
                (0.208, 0.094, -0.086),
            ]
        ],
        lambda t: 0.0038 - 0.002 * t,
        face,
        ebony,
        22,
    )
    for j in range(28):
        t = rf(0.727, 0.89)
        a = rf(1.464, 2.08)
        p = cranium(t, s * a)
        ball(p, 0.0022, face, coal, 6)
        if j % 2 == 0:
            u = V((rf(0.084, 0.143) * s, rf(-0.032, 0.123), rf(-0.092, 0.046)))
            stroke(
                [p, p + u * 0.431 + Z * 0.018, p + u],
                lambda v: 0.00126 * (1 - v) + 0.00011,
                face,
                rng.choice([ash, pearl, coal]),
                7,
                4,
            )
nose = head + F * 0.325 - Z * 0.038
oval(nose, X * 0.069, Y * 0.042, Z * 0.039, leather, face, 24, 13)
for s in sides:
    p = nose + F * 0.032 + s * X * 0.035
    n = (F + X * s * 0.658 - Z * 0.133).normalized()
    u = Z.cross(n)
    oval(p, n * 0.006, u * 0.017, Z * 0.011, ebony, face, 14, 9)
    stroke(
        [
            p + u * s * -0.012 - Z * 0.007,
            p - u * s * 0.014 + Z * 0.004,
            p + u * s * 0.003 + Z * 0.012,
            p + u * s * 0.023 - Y * 0.002 + Z * 0.01,
            p + u * s * 0.03 - Y * 0.004 + Z * 0.005,
        ],
        0.00337,
        face,
        slate,
        16,
    )
    stroke(
        [nose + F * 0.042, p + Z * 0.014, nose + F * 0.026 + X * s * 0.048 + Z * 0.016],
        0.0019,
        face,
        slate,
        11,
    )
    for j in range(39):
        a = rf(-1.19, 1.19)
        b = rf(0.04, 1.04)
        ball(
            nose
            + F * 0.042 * cos(a) * cos(b)
            + X * 0.069 * s * sin(a) * cos(b)
            + Z * 0.039 * sin(b),
            0.00155,
            face,
            coal,
            5,
        )
stroke(
    [
        nose + F * 0.042,
        nose + F * 0.034 - Z * 0.021,
        nose + F * 0.012 - Z * 0.036,
        head + F * 0.316 - Z * 0.084,
    ],
    0.0023,
    face,
    ebony,
)
# The stripe forks above the eye line. A pale tuft on each side leads
# into a darker split at the back of the forehead.
for side in sides:
    for i in range(126):
        t = rf(0.272, 0.478)
        a = rf(0.079, 0.226) * side * (1.48 - t)
        p = cranium(t, a)
        addFur(p, V((0.024 * side, 0.057, 0.014)), Z, 0.0039, face, rng.choice(frost))
    for i in range(56):
        t = rf(0.194, 0.354)
        p = cranium(t, rf(0.002, 0.073) * side)
        addFur(
            p + Z * 0.003,
            V((side * 0.003, -0.066, 0.019)),
            Z,
            0.0042,
            face,
            rng.choice(greys),
        )
    k = str(side)
    c = ears[side]
    w = group("Ear." + k)
    a = V((side * 0.932, 0.202, -0.274))
    b = V((side * 0.276, 0, 0.925))
    n = V((side * 0.209, -0.978, 0.033))
    oval(c, a * 0.059, n * 0.032, b * 0.067, coal, w, 20, 12)
    oval(c + n * 0.021, a * 0.041, n * 0.016, b * 0.049, velvet, w)
    band(c + n * 0.015, a * 0.047, b * 0.058, 0.0105, w, ash, 28)
    for j in range(170):
        u = rf(-0.411, 3.771)
        d = a * cos(u) + b * sin(u)
        p = c + n * rf(0.001, 0.022) + a * 0.048 * cos(u) + b * 0.058 * sin(u)
        addFur(
            p,
            d * rf(0.013, 0.028) + b * 0.007 - n * 0.01,
            n,
            0.006,
            w,
            rng.choice(frost),
        )
# A bone about the globe rotates a crescent of upper lid over each pupil.
iris = alloy("Brown iris", (0.167, 0.062, 0.019), 0.188, 0)
eye = alloy("Pupil", (0.004, 0.002, 0.002), 0.13, 0)
light = alloy("Catchlight", (0.819, 0.847, 0.884), 0.096, 0)
for s in sides:
    p = eyes[s]
    n = (F + X * s * 0.633 + Z * 0.277).normalized()
    u = Z.cross(n).normalized()
    v = n.cross(u).normalized()
    oval(p, n * 0.0191, u * 0.026, v * 0.018, eye, face, 23, 15)
    oval(p + n * 0.0162, n * 0.0038, u * 0.012, v * 0.012, iris, face, 18, 11)
    oval(p + n * 0.0175, n * 0.0032, u * 0.0081, v * 0.0087, eye, face, 17, 10)
    ball(p + n * 0.0205 + u * 0.004 + v * 0.005, 0.00278, face, light, 8)
    ball(p + n * 0.0195 - u * 0.007 - v * 0.004, 0.00112, face, light, 7)
    for j in sides:

        def lid(t, j=j):
            return (
                p
                + u * (0.027 * cos(pi * t))
                + v * (0.0145 * j * sin(pi * t) + s * 0.006 * cos(pi * t))
                + n * 0.012 * sin(pi * t)
            )

        tube(lid, lambda t: 0.0036 + 0.0013 * sin(t * pi), face, coal, 18, 6)
        tube(lambda t: lid(t) + v * j * 0.004, 0.003, face, slate, 20)

    def blink(t, a):
        f = a * pi
        angle = 0.718 + t * 1.151
        return (
            p
            + u * 0.028 * cos(f)
            + v * 0.0216 * sin(angle) * sin(f)
            + n * 0.0223 * cos(angle) * sin(f)
            + v * s * 0.005 * cos(f)
        )

    sheet(8, 21, blink, group("Blink." + str(s)), velvet, True)
    for j in range(53):
        a = rf(0.05, 0.98)
        d = V((s * rf(0.01, 0.043), 0.02, rf(0.006, 0.022)))
        addFur(
            lid(a) + v * rf(0.003, 0.021) + n * 0.008,
            d,
            n,
            0.004,
            face,
            rng.choice(soot),
        )
    for j in range(7):
        p0 = p + u * s * rf(0.01, 0.022) + v * rf(0.016, 0.025) + n * 0.006
        stroke(
            [
                p0,
                p0 + Z * 0.017 + X * s * 0.019,
                p0 + Z * 0.021 + X * s * 0.047 + Y * 0.026,
            ],
            lambda t: 0.00105 * (1 - t) + 0.00014,
            face,
            rng.choice([ash, coal, grey]),
            7,
            4,
        )
# Close-cropped secondary coat along the bridge, lower cheek and chin.
for s in sides:
    for i in range(1141):
        t = rf(0.484, 0.887)
        a = rf(0.004, 2.123)
        p = cranium(t, s * a)
        if (p - eyes[s]).length < 0.025 or (nose - p).length < 0.053:
            continue
        u = cranium(t - 0.031, s * (a + rf(0.012, 0.123))) - p
        n = (
            (cranium(t + 0.002, s * a) - p)
            .cross(cranium(t, s * a + 0.003) - p)
            .normalized()
        )
        m = rng.choice(
            frost
            if a < temple(t) + rf(-0.115, 0.105) or a > cheek(t) + rf(-0.125, 0.096)
            else soot
        )
        addFur(
            p + n * 0.00074,
            u * rf(0.47, 1.16) + n * rf(0.001, 0.0056),
            n,
            0.00196,
            face,
            m,
        )
    for i in range(112):
        a = rf(0.018, 1.5)
        p = (
            head
            + F * (0.247 + 0.066 * cos(a))
            + X * s * 0.068 * sin(a)
            - Z * rf(0.095, 0.125)
        )
        addFur(
            p,
            Y * 0.023 + X * s * 0.008 - Z * rf(0.005, 0.013),
            -Z,
            0.0031,
            group("Jaw"),
            rng.choice(greys),
        )
# Tilt the entire portrait from the eyes to the whiskers about its nape.
tilt = Q(X, 0.236)
for i, p in enumerate(h.verts):
    h.verts[i] = head + tilt @ (p - head) * 0.861
bpy.ops.object.mode_set(mode="EDIT")
for b in rig.data.edit_bones:
    if b.name.startswith(("Ear.", "Blink.", "Jaw")):
        b.head = head + tilt @ (b.head - head) * 0.861
        b.tail = head + tilt @ (b.tail - head) * 0.861
bpy.ops.object.mode_set(mode="OBJECT")


def pigment(x, y):
    return (x / 781, 1 - y / 976)


def textile(title, roughness=0.817):
    m = h.front.copy()
    m.name = title
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
    m.node_tree.nodes["Principled BSDF"].inputs[
        "Specular IOR Level"
    ].default_value = 0.161
    return m


gown = textile("Oxblood velvet")
brocade = textile("Clover damask")
lace = textile("Pleated linen")
paper = textile("Refusal in two copies")
carry = textile("Tanned calf")
brass = alloy("Chased brass", (0.401, 0.209, 0.069), 0.389, 0.647)
polis = alloy("Polished bronze", (0.652, 0.404, 0.167), 0.273, 0.69)
wine = material("Valance", (0.074, 0.007, 0.006))
cord = material("Kid cord", (0.061, 0.024, 0.012))
wax = alloy("Seal", (0.223, 0.028, 0.014), 0.39, 0.072)
hot = alloy("Melted sealing wax", (0.354, 0.024, 0.008), 0.266, 0.032)
old = alloy("Antique silver", (0.491, 0.422, 0.318), 0.359, 0.659)
rim = alloy("Tarnish", (0.088, 0.042, 0.018))
page = material("Deckle", (0.574, 0.393, 0.224))
spine = group("Spine")
pel = group("Root")


# Each grown leaf has a crease through its centre. The same legal mark
# is chased into the brooch, the binding and the seal drops.
def clover(c, x, y, r, w, m, full=False):
    a = x.normalized()
    b = y.normalized()
    n = a.cross(b)
    for t in range(3):
        ang = (t - 1) * 1.998
        v = b * cos(ang) + a * sin(ang)
        u = n.cross(v)
        p = c + v * r * 0.56
        if full:
            oval(p, u * r * 0.323, v * r * 0.459, n * r * 0.148, m, w, 12, 6)
            stroke(
                [
                    c + n * r * 0.061,
                    p + n * r * 0.169,
                    p + v * 0.34 * r + n * r * 0.107,
                ],
                r * 0.042,
                w,
                rim,
                5,
                4,
            )
        band(
            p,
            u * r * 0.345,
            v * r * 0.453,
            r * 0.074,
            w,
            polis if m == brass else m,
            13 if full else 9,
            4,
        )
    stroke(
        [c, c - b * r * 0.533, c - b * r * 0.882 + a * r * 0.146],
        lambda t: r * (0.079 + 0.058 * t),
        w,
        m,
        4,
        5,
    )
    ball(c + n * r * 0.056, r * 0.138, w, polis, 7)


# The foot of the velvet train sweeps behind her heels. The two front
# panels follow the shins and overlap a dark, shorter underskirt.
def radial(a):
    return X * sin(a) + F * cos(a)


def fold(t, a):
    return (
        1
        + 0.043 * sin(17 * a + 0.93 * t)
        + 0.026 * cos(26 * a + 1.62 * t)
        + 0.014 * sin(39 * a + sin(t * 8))
        + 0.027 * cos(7 * a - t)
    )


def sweep(t, a):
    u = cos(a)
    z = (
        1.189
        - t * (1.071 + 0.067 * ease((0.736 - u) * 0.67))
        + 0.014 * sin(9 * a + 2.63 * t) * t
        + 0.009 * sin(16 * a - t) * t
    )
    depth = (
        0.214
        + 0.123 * t
        - 0.023 * sin(t * tau)
        + 0.126 * (max(0, -u) ** 2) * t
        + 0.236 * t**5 * max(0, -u)
    )
    return Z * z + fold(t, a) * (
        X * (0.235 + 0.172 * t**0.76 + 0.048 * t**5) * sin(a) + F * depth * u
    )


def train(t, a):
    w = ease(t * 1.48)
    if cos(a) < -0.35:
        return mix("Root", "Train", w)
    v = ease((cos(a) + 0.35) / 0.86)
    u = ease((sin(a) + 0.25) / 0.5)
    return (
        ("Root", 1 - w),
        ("Train", w * (1 - v)),
        ("Pleat.-1", w * v * (1 - u)),
        ("Pleat.1", w * v * u),
    )


def robe(t, v):
    a = tau * v
    return (
        sweep(t, a),
        train(t, a),
        pigment(329 - 100 * abs(sin(2 * a + 0.256)), 538 + 280 * t + 12 * cos(a * 9)),
    )


grid(37, 159, robe, gown, True)
grid(
    7,
    129,
    lambda t, v: (
        sweep(0.932 + 0.068 * t, v * tau) * 0.979 + Z * 0.016,
        train(1, v * tau),
        pigment(214 + 41 * sin(v * 12), 831 + t * 82),
    ),
    gown,
    False,
)
grid(
    4,
    154,
    lambda t, v: (
        sweep(0.949 + t * 0.051, v * tau) + radial(v * tau) * 0.0025,
        train(1, v * tau),
        pigment(256 + 73 * sin(v * 27), 855 + t * 37),
    ),
    gown,
    True,
)


def welt(panel, s, m, w):
    for a in [0.014, 0.986]:
        tube(lambda t: panel(t, a)[0], 0.0021, lambda t: panel(t, a)[1], m, w, 5)


for side in sides:

    def panel(t, v):
        a = side * (0.239 + 0.106 * sin(t * 3.81) + (0.55 - v) * 0.204)
        return (
            sweep(t, a) + radial(a) * 0.009,
            train(t, a),
            pigment(395 + 28 * v, 521 + 339 * t),
        )

    grid(39, 8, panel, brocade, side < 0)
    welt(panel, side, brass, 41)


# Torso, belt and mantle
def torso(t, a):
    z, x, d = profile(
        [
            (1.124, 0.238, 0.222),
            (1.211, 0.226, 0.217),
            (1.29, 0.259, 0.243),
            (1.37, 0.287, 0.225),
            (1.421, 0.231, 0.195),
            (1.484, 0.164, 0.146),
        ],
        t,
    )
    return Z * z + (X * x * sin(a) + F * d * cos(a)) * (0.61 + 0.39 * fold(t, a))


oval(Z * 1.249, X * 0.248, Y * 0.182, Z * 0.208, wine, spine, 25, 13)
grid(
    21,
    88,
    lambda t, v: (
        torso(t, tau * v),
        spine,
        pigment(349 + 31 * sin(18 * v), 339 - 78 * t),
    ),
    gown,
)
for s in sides:
    grid(
        15,
        5,
        lambda t, v: (
            torso(t, s * (0.257 + 0.198 * v)) + radial(s * (0.257 + 0.198 * v)) * 0.008,
            spine,
            pigment(394 + 29 * v, 519 + 122 * t),
        ),
        brocade,
        s < 0,
    )
# Dark pelt behind the standing collar.
p = Z * 1.519 + F * 0.045
oval(p, X * 0.182, Y * 0.171, Z * 0.149, grey, spine, 30, 18)
for i in range(1741):
    u = rf(0, tau)
    t = rf(-0.033, 1.524)
    n = radial(u)
    addFur(
        p + n * 0.179 * cos(t) + Z * 0.149 * sin(t),
        n * 0.031 - Z * rf(0.021, 0.071) + Y * 0.016,
        n,
        0.008,
        spine,
        rng.choice(greys),
    )


def ruff(t, a):
    r = 0.013 * cos(a * 48) + 0.005 * cos(a * 96)
    return (
        F * 0.063
        + radial(a) * (0.182 + 0.042 * t + r)
        + Z * (1.42 + 0.119 * t - 0.064 * cos(a) + 0.009 * sin(11 * a))
    )


grid(
    7,
    296,
    lambda t, v: (
        ruff(t, tau * v),
        spine,
        pigment(350 + 9 * sin(v * 33), 195 - 19 * t),
    ),
    lace,
)
tube(lambda u: ruff(1, tau * u), 0.0051, spine, page, 248, 5)
tube(lambda u: ruff(0.011, tau * u), 0.004, spine, page, 236, 5)


def cape(t, a):
    r = 0.007 * sin(18 * a + 4 * t) + 0.007 * cos(8 * a)
    return (
        X * (0.194 + 0.197 * t + r) * sin(a)
        + F * (0.152 + 0.131 * t + 0.036 * cos(a) + r) * cos(a)
        + Z
        * (
            1.51
            - 0.214 * t
            - 0.039 * cos(a)
            - 0.016 * sin(7 * a) ** 2 * t
            + 0.054 * t * max(0, cos(a)) ** 19
        )
    )


grid(
    17,
    134,
    lambda t, v: (
        cape(t, tau * v),
        spine,
        pigment(326 + 37 * sin(24 * v), 215 + 18 * t),
    ),
    gown,
    True,
)
grid(
    8,
    139,
    lambda t, v: (
        cape(0.704 + 0.296 * t, tau * v) + radial(v * tau) * 0.006,
        spine,
        pigment(223 + 98 * (0.5 + 0.5 * sin(v * 68)), 235 + 29 * t),
    ),
    brocade,
    True,
)
for t in [0.696, 0.969, 0.999]:
    tube(
        lambda u: cape(t, tau * u) + radial(tau * u) * 0.009,
        0.0031,
        spine,
        brass,
        157,
        6,
    )
for i in range(23):
    a = (i + 0.5) * tau / 23
    n = radial(a)
    clover(cape(0.842, a) + n * 0.013, Z.cross(n), Z + 0.42 * n, 0.018, spine, brass)
clover(cape(1, 0) + Z * 0.024 + F * 0.018, X, Z + F * 0.312, 0.048, spine, old, True)


def girdle(t, a):
    return (
        belt
        + X * 0.256 * sin(a)
        + F * 0.25 * cos(a)
        + Z * (0.077 * (t - 0.47) + 0.007 * sin(2 * a))
    )


grid(
    4,
    74,
    lambda t, v: (
        girdle(t, tau * v),
        spine,
        pigment(377 + 44 * sin(18 * v), 394 - t * 36),
    ),
    carry,
)
for t in [0.024, 0.981]:
    tube(lambda v: girdle(t, tau * v), 0.0057, spine, cord, 75)
for j in range(46):
    a = tau * j / 46
    n = radial(a)
    ball(girdle(0.5, a) + n * 0.003, 0.0052, spine, brass if j % 4 == 1 else rim, 7)
buck = belt + F * 0.255 + X * 0.013
tube(
    lambda t: buck
    + X * 0.056 * (1 if cos(t * tau) > 0 else -1) * abs(cos(t * tau)) ** 0.496
    + Z * 0.041 * (1 if sin(t * tau) > 0 else -1) * abs(sin(t * tau)) ** 0.496,
    0.0066,
    spine,
    brass,
    36,
)
tube(lambda t: buck + X * (0.004 + 0.063 * t) + F * 0.005, 0.0047, spine, polis)
seals = group("Seals")
for j, (x, d, r, m) in enumerate(
    [
        (-0.145, 0.168, 0.033, wax),
        (-0.091, 0.235, 0.027, brass),
        (-0.05, 0.184, 0.019, wax),
    ]
):
    a = x * 4
    p = girdle(0.988, a) + radial(a) * 0.011

    def strap(t, v):
        return (
            p
            + X * (v - 0.5) * 0.029
            - Z * (d + 0.052) * t
            + F * (0.057 * t + 0.078 * sin(pi * t * 0.5) ** 2),
            mix("Spine", "Seals", ease(t * 2.96)),
            pigment(368 + 12 * v, 414 + 12 * t),
        )

    grid(12, 4, strap, carry, True)
    q = strap(0.372, 0.5)[0] + F * 0.008
    ball(strap(0.213, 0.5)[0] + F * 0.005, 0.005, spine, polis, 8)
    band(q, X * 0.016, Z * 0.018, 0.0035, seals, brass, 16)
    c = strap(1, 0.5)[0] + F * 0.011 - Z * 0.004
    oval(c, X * r, F * 0.009, Z * r, m, seals, 23, 9)
    band(c + F * 0.004, X * r * 0.893, Z * r * 0.91, 0.0037, seals, m)
    clover(c + F * 0.011, X, Z, r * 0.65, seals, brass if j != 1 else rim)
# Dark boots of fur open into five splayed toes. Each claw bears a second
# strip of lighter enamel. The pads lie on a common ground plane.
for side in sides:
    k = str(side)
    a, b, c = legs[side]
    # Tailor the hidden inner lining at the calf. The knee still
    # drives each stride without a second layer poking through velvet.
    axle = (b - c).normalized()
    u = axle.orthogonal().normalized()
    oval(
        c + axle * 0.058,
        u * 0.074,
        axle.cross(u) * 0.076,
        axle * 0.109,
        char,
        group("Shin." + k),
        18,
        12,
    )
    w = group("Foot." + k)
    f = (F + X * side * 0.179).normalized()
    l = Z.cross(f)
    pad = c - Z * 0.015 + f * 0.038
    oval(pad, l * 0.103, f * 0.142, Z * 0.0706, coal, w, 21, 14)
    for i in range(5):
        j = i - 2
        d = (f + l * 0.174 * j).normalized()
        p = c + f * (0.142 - 0.006 * j * j) + l * 0.038 * j - Z * 0.045
        oval(p, d * 0.064, l * 0.029, Z * 0.04, coal, w, 11, 8)
        p += d * 0.046
        stroke(
            [
                p,
                p + d * 0.019 - Z * 0.002,
                p + d * 0.039 - Z * 0.013,
                p + d * 0.052 - Z * 0.033,
            ],
            lambda t: 0.014 * (1 - t**1.83) + 0.00063,
            w,
            sepia,
            11,
            7,
        )
        stroke(
            [p + Z * 0.014, p + d * 0.023 + Z * 0.008, p + d * 0.039 - Z * 0.005],
            lambda t: 0.0021 * (1 - t),
            w,
            pearl,
            7,
            4,
        )
    for i in range(217):
        a = rf(-1.83, 1.83)
        t = rf(0.019, 1.12)
        n = f * cos(a) + l * sin(a)
        p = (
            pad
            + (f * 0.138 * cos(a) + l * 0.104 * sin(a)) * cos(t)
            + Z * 0.068 * sin(t)
        )
        addFur(
            p,
            n * rf(0.023, 0.054) - Z * rf(0.002, 0.023),
            n + Z * 0.41,
            0.0061,
            w,
            rng.choice(soot),
        )
# Slashed sleeves and leather gauntlets. Each draped panel has an
# independent weight at the elbow so it can settle below her wrist.
for s in sides:
    a, b, c = arms[s]
    k = str(s)
    arm = group("Arm." + k)
    lower = group("Forearm." + k)
    hand = group("Hand." + k)
    axis = (c - b).normalized()
    arc = axis.cross(Z).normalized()
    vertical = axis.cross(arc)

    def sleeve(t, v):
        p = path([a - Z * 0.017, a.lerp(b, 0.486), b, b.lerp(c, 0.429)], t)
        r = 0.092 + 0.039 * sin(t * pi) + 0.012 * cos(tau * v * 11 - 5 * t)
        n = radial(v * tau)
        n = Q(arc, -ease(3 * t - 1) * 0.961) @ n
        return (
            p + n * r,
            mix("Arm." + k, "Forearm." + k, ease((t - 0.392) / 0.479)),
            pigment(288 + 32 * cos(12 * v), 612 + 69 * t),
        )

    grid(19, 39, sleeve, gown, True)
    oval(b, X * 0.107, Y * 0.11, Z * 0.119, wine, arm)
    oval(a, X * 0.088, Y * 0.102, Z * 0.066, gown, arm, 17, 9, pigment(271, 632))

    def flounce(t, v):
        along = sin(v * pi)
        n = X * s
        p = (
            (a - Z * 0.047).lerp(b.lerp(c, 0.382), v)
            + n * (0.081 + 0.027 * sin(17 * v + t * 2))
            + (Y * 0.057 + n * 0.045) * sin(pi * t)
        )
        p += t * (Y * (0.027 + 0.127 * along) - Z * (0.029 + 0.371 * along) - n * 0.047)
        return (
            p,
            mix("Arm." + k, "Flounce." + k, ease(t * 0.911 + along * 0.27)),
            pigment(238 + 63 * v, 544 + 201 * t),
        )

    grid(14, 22, flounce, gown, s > 0)
    tube(lambda t: flounce(1, t)[0], 0.0062, lambda t: flounce(1, t)[1], wine, 29, 5)

    def circular(t, v):
        return arc * cos(v * tau) + vertical * sin(v * tau)

    grid(
        5,
        92,
        lambda t, v: (
            b.lerp(c, 0.371 + 0.125 * t)
            + circular(t, v) * (0.104 + 0.008 * cos(22 * tau * v)),
            lower,
            pigment(232 + 15 * sin(25 * v), 335 + 14 * t),
        ),
        lace,
    )
    band(b.lerp(c, 0.504), arc * 0.103, vertical * 0.103, 0.006, lower, page, 45)

    def radius(t):
        return 0.09 - 0.024 * t + 0.002 * sin(18 * t)

    grid(
        14,
        31,
        lambda t, v: (
            b.lerp(c, 0.357 + 0.657 * t) + circular(t, v) * radius(t),
            lower,
            pigment(217 + 34 * cos(tau * v), 354 + 46 * t),
        ),
        carry,
    )
    for t in [0.136, 0.199, 0.851, 0.946]:
        r = radius(t)
        band(
            b.lerp(c, 0.357 + 0.657 * t),
            arc * r,
            vertical * r,
            0.004,
            lower,
            brass if t in (0.136, 0.946) else rim,
            26,
        )
    for j in range(7):
        n = circular(0.55, j / 7)
        q = b.lerp(c, 0.757) + n * 0.081
        clover(q, axis.cross(n), axis, 0.014, lower, brass)
    oval(c, axis * 0.079, arc * 0.061, vertical * 0.061, coal, hand, 15, 9)
    pad = c + F * 0.039 + X * s * 0.012
    oval(pad, X * 0.067, Y * 0.058, Z * 0.062, coal, hand, 19, 13)
    for j in range(212):
        theta = rf(-pi, pi)
        alpha = rf(-1.08, 1.38)
        n = radial(theta) * cos(alpha) + Z * sin(alpha)
        addFur(
            pad + n * 0.06,
            F * 0.021 + n * rf(0.006, 0.019) - Z * 0.013,
            n,
            0.0042,
            hand,
            rng.choice(soot),
        )
    for j in range(5):
        if s < 0:
            p = c + Z * (j - 1.5) * 0.026
            knuckle = p - X * 0.028 + F * 0.104
            tip = p + X * 0.042 + F * 0.144 + Z * 0.006
            d = X * 0.027 - F * 0.019 + Z * 0.011
            if j == 4:
                knuckle = p + X * 0.021 + F * 0.015
                tip = p + X * 0.089 + F * 0.04
                d = F * 0.022 - Z * 0.01
        else:
            p = c + X * (j - 1.5) * 0.023
            knuckle = p + F * 0.088 - Z * 0.009
            tip = p + F * 0.091 - Z * 0.058
            d = Y * 0.018 - Z * 0.021
            if j == 4:
                knuckle = p - X * 0.036 + F * 0.027
                tip = p - X * 0.072 + F * 0.051 - Z * 0.042
                d = F * 0.024 - Z * 0.011
        stroke([p, knuckle, tip], lambda t: 0.021 - 0.007 * t, hand, coal, 11, 8)
        ball(tip, 0.0151, hand, coal, 8)
        stroke(
            [tip, tip + d * 0.59 + Z * 0.004, tip + d],
            lambda t: 0.011 * (1 - t**1.58) + 0.0004,
            hand,
            sepia,
            9,
            6,
        )
# The registrar's refusals. A true spiral lets you see the thickness
# of the parchment when Maud raises the writ to the light.
w = group("Writs")
for j in sides:
    n = (Z + X * (0.317 + 0.06 * j)).normalized()
    u = Y.cross(n)
    p = scroll + u * 0.034 * j

    def pageRoll(t, v):
        a = v * tau * 2.61
        r = 0.022 + 0.011 * v
        q = (
            p
            + n * ((t - 0.487) * (0.371 - 0.022 * j) + 0.006 * sin(2 * a + j))
            + (u * cos(a) + Y * sin(a)) * r
        )
        return q, w, pigment(327 + 10 * sin(8 * v) + 12 * t, 352 - 23 * t)

    grid(5, 57, pageRoll, paper)
    for t in [0, 1]:
        tube(lambda v: pageRoll(t, v)[0], 0.00147, w, page, 59, 4)
    tube(lambda t: pageRoll(t, 1)[0], 0.0019, w, sepia, 10)
    for i in range(3):
        band(p + n * (0.069 + 0.006 * i), u * 0.034, Y * 0.034, 0.0036, w, cord, 23)
    stroke(
        [
            p + F * 0.035 + n * 0.076,
            p + F * 0.042 - Y * 0.001 + n * 0.063,
            p + F * 0.039 + n * 0.023 + u * j * 0.019,
        ],
        0.0027,
        w,
        cord,
    )
# The bail lives in her curled paw. Tension keeps both sides of the
# chain identical in length. The pan rocks about the two side lugs.
w = group("Bail")
band(hinge + Z * 0.026, X * 0.026, Z * 0.036, 0.0067, w, polis, 28, 8)
w = group("Chain")
band(hinge - Z * 0.011, Y * 0.011, Z * 0.016, 0.0045, w, brass, 16)
for side in sides:
    p = hinge - Z * 0.024
    q = pan + X * side * 0.09
    d = q - p
    h.lash(lambda t: p.lerp(q, t), w, 0.021)
    band(q, Y * 0.009, Z * 0.009, 0.0041, w, polis, 12)
w = group("Pan")
rings = [
    (-0.066, 0.002),
    (-0.062, 0.066),
    (-0.057, 0.086),
    (-0.049, 0.09),
    (-0.009, 0.093),
    (-0.004, 0.098),
    (0.003, 0.095),
    (0.01, 0.083),
    (0.021, 0.061),
    (0.026, 0.036),
    (0.033, 0.029),
    (0.037, 0.004),
]


def vessel(t, v):
    z, r = profile(rings, t)
    return pan + Z * z + radial(v * tau) * r


sheet(32, 48, vessel, w, brass)
for z, r in [
    (-0.059, 0.081),
    (-0.051, 0.091),
    (-0.011, 0.094),
    (-0.006, 0.097),
    (0.005, 0.092),
    (0.021, 0.057),
    (0.032, 0.031),
]:
    band(pan + Z * z, X * r, Y * r, 0.00358, w, polis if z != -0.006 else rim, 47)
for j in range(13):
    n = radial(j * tau / 13)
    q = pan + n * 0.093 - Z * 0.031
    clover(q, Z.cross(n), Z, 0.0149, w, polis)
    ball(pan + n * 0.054 + Z * 0.023, 0.004, w, polis, 7)
    stroke(
        [
            pan + n * 0.029 + Z * 0.033,
            pan + n * 0.053 + Z * 0.024,
            pan + n * 0.084 + Z * 0.011,
        ],
        0.0021,
        w,
        polis,
        5,
        4,
    )
tube(lambda t: pan + Z * (0.029 + 0.048 * t), lambda t: 0.013 - 0.007 * t, w, brass)
clover(pan + Z * 0.068, X, Z, 0.021, w, polis, True)
base = pan + X * 0.058 - Z * 0.066
oval(base, X * 0.016, F * 0.014, Z * 0.011, hot, w, 11, 7)
tube(
    lambda t: base - Z * 0.039 * t,
    lambda t: 0.003 + 0.005 * (1 - t) ** 2,
    group("Drop"),
    hot,
)
oval(base - Z * 0.037, X * 0.005, Y * 0.005, Z * 0.009, hot, group("Drop"), 10, 7)
h.finish("Circuit justice")
counts = {"Idle": 96, "Move": 32, "Attack": 82, "Hit": 20, "Victory": 72, "Yield": 60}


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    atk = lambda a, b, c, d: beat("Attack", a / 82, b / 82, c / 82, d / 82)
    breathe = (name == "Idle") * sin(p)
    survey = beat("Idle", 0.129, 0.314, 0.568, 0.873)
    walk = name == "Move"
    sw = walk * sin(p)
    bounce = walk * sin(p * 2)
    lift = atk(1, 15, 19, 30)
    draw = atk(6, 21, 23, 31)
    load = atk(11, 22, 23, 32)
    cast = atk(22, 38, 38, 55)
    drive = atk(18, 38, 39, 72)
    fall = atk(39, 48, 52, 66)
    back = atk(53, 67, 68, 82)
    echo = atk(59, 68, 70, 81)
    blow = beat("Hit", 0, 0.216, 0.287, 0.692)
    regain = beat("Hit", 0.257, 0.555, 0.623, 1)
    rule = beat("Victory", 0.068, 0.343, 0.696, 0.911)
    tap = beat("Victory", 0.366, 0.435, 0.457, 0.536) + beat(
        "Victory", 0.512, 0.584, 0.611, 0.698
    )
    bow = beat("Yield", 0.048, 0.601)
    slump = beat("Yield", 0.474, 0.817)
    shift = V(
        (
            0.032 * sw + 0.058 * blow - 0.067 * cast - 0.033 * rule - 0.062 * bow,
            0.03 * load - 0.564 * drive + 0.077 * blow + 0.058 * bow - 0.024 * rule,
            0.009 * breathe
            - 0.026 * walk
            - 0.018 * bounce
            - 0.066 * load
            - 0.081 * drive
            - 0.028 * back
            - 0.034 * blow
            - 0.054 * regain
            + 0.018 * rule
            - 0.24 * bow
            - 0.053 * slump,
        )
    )
    key("Root", Q(), shift)
    torso = (
        Q(
            Z,
            0.031 * breathe
            - 0.052 * survey
            + 0.118 * sw
            + 0.443 * draw
            - 0.47 * cast
            - 0.176 * fall
            + 0.058 * back
            - 0.294 * blow
            + 0.136 * regain
            + 0.326 * rule
            - 0.124 * bow
            + 0.239 * slump,
        )
        @ Q(
            X,
            -0.017 * breathe
            + 0.041 * bounce
            + 0.141 * lift
            - 0.264 * cast
            - 0.194 * fall
            + 0.053 * back
            + 0.26 * blow
            - 0.21 * regain
            + 0.059 * rule
            - 0.137 * tap
            - 0.176 * bow
            - 0.227 * slump,
        )
        @ Q(
            Y,
            -0.041 * sw
            - 0.098 * load
            + 0.12 * cast
            - 0.178 * blow
            + 0.096 * rule
            - 0.145 * bow,
        )
    )
    key("Spine", torso)
    neck = (
        Q(
            Z,
            0.261 * survey
            + 0.032 * breathe
            - 0.11 * sw
            - 0.373 * draw
            + 0.228 * cast
            - 0.156 * blow
            + 0.134 * regain
            - 0.437 * rule
            + 0.168 * bow,
        )
        @ Q(
            X,
            0.034 * breathe
            - 0.07 * survey
            - 0.06 * bounce
            - 0.061 * draw
            + 0.099 * cast
            + 0.119 * fall
            - 0.097 * back
            - 0.133 * blow
            + 0.151 * regain
            - 0.116 * rule
            + 0.193 * tap
            + 0.234 * slump,
        )
        @ Q(
            Y,
            -0.113 * survey
            + 0.063 * sw
            - 0.092 * cast
            - 0.168 * blow
            - 0.086 * rule
            + 0.147 * bow,
        )
    )
    key("Head", neck)
    key(
        "Jaw",
        Q(
            X,
            0.045 * breathe
            + 0.076 * survey
            + 0.051 * bounce
            + 0.173 * lift
            + 0.242 * cast
            + 0.231 * blow
            + 0.287 * tap
            + 0.121 * bow,
        ),
    )
    blink = (
        beat("Idle", 0.191, 0.224, 0.248, 0.281)
        + beat("Idle", 0.73, 0.761, 0.771, 0.821)
        + beat("Move", 0.4, 0.488, 0.516, 0.594)
        + atk(8, 10, 11, 14)
        + atk(45, 47, 48, 51)
        + beat("Victory", 0.301, 0.341, 0.351, 0.391)
        + beat("Victory", 0.78, 0.82, 0.831, 0.871)
        + blow
        + 0.37 * bow
        + 0.59 * slump
    )
    key(
        "Seals",
        torso.inverted()
        @ Q(
            X,
            -0.077 * breathe
            - 0.163 * bounce
            - 0.129 * load
            - 0.234 * cast
            - 0.274 * fall
            + 0.05 * back
            - 0.17 * regain
            - 0.105 * rule
            - 0.247 * bow,
        )
        @ Q(
            Y,
            0.107 * sw
            - 0.2 * draw
            + 0.229 * fall
            - 0.126 * blow
            + 0.17 * tap
            - 0.081 * slump,
        ),
    )
    for side in sides:
        k = str(side)
        n = (F + X * side * 0.633 + Z * 0.277).normalized()
        key("Blink." + k, Q(Z.cross(n).normalized(), 1.422 * blink))
        key(
            "Ear." + k,
            Q(
                Y,
                side
                * (
                    0.037 * breathe
                    + 0.137 * survey
                    - 0.096 * sw * side
                    + 0.146 * load
                    + 0.208 * cast
                    + 0.313 * blow
                    - 0.226 * tap
                    + 0.28 * slump
                ),
            )
            @ Q(
                X,
                0.166 * survey
                + 0.057 * bounce
                + 0.079 * draw
                - 0.162 * cast
                + 0.193 * fall
                - 0.176 * blow
                + 0.426 * bow,
            ),
        )
        a, b, c = arms[side]
        shoulder = belt + shift + torso @ (a - belt)
        # Writs tucked close when she swings, held vertically when she
        # gives judgment. The right wrist counterbalances the pan.
        if side < 0:
            d = (
                c
                - a
                + V(
                    (
                        -0.053 * sw
                        - 0.112 * draw
                        - 0.213 * cast
                        - 0.124 * fall
                        - 0.104 * blow
                        - 0.243 * rule
                        + 0.103 * tap
                        - 0.166 * bow,
                        -0.018 * breathe
                        - 0.091 * sw
                        + 0.059 * draw
                        + 0.167 * cast
                        + 0.071 * fall
                        + 0.044 * blow
                        + 0.054 * rule
                        - 0.149 * tap
                        + 0.114 * bow,
                        0.014 * breathe
                        - 0.037 * survey
                        + 0.031 * bounce
                        + 0.114 * draw
                        - 0.026 * cast
                        - 0.044 * fall
                        + 0.154 * blow
                        - 0.057 * regain
                        + 0.566 * rule
                        - 0.159 * tap
                        - 0.12 * bow,
                    )
                )
            )
            wrist = Q(
                Y,
                0.099 * breathe
                + 0.038 * sw
                - 0.132 * lift
                - 0.359 * cast
                - 0.266 * blow
                - 0.456 * rule
                + 0.393 * tap
                - 0.521 * bow,
            ) @ Q(
                X,
                0.063 * bounce
                - 0.097 * lift
                + 0.126 * cast
                - 0.229 * regain
                - 0.102 * rule
                - 0.588 * slump,
            )
        else:
            d = (
                c
                - a
                + V(
                    (
                        0.021 * sw
                        + 0.223 * lift
                        + 0.046 * load
                        - 0.255 * cast
                        + 0.089 * fall
                        + 0.093 * back
                        + 0.098 * blow
                        + 0.034 * rule
                        + 0.137 * bow,
                        -0.032 * survey
                        + 0.103 * sw
                        + 0.253 * draw
                        - 0.317 * cast
                        - 0.142 * fall
                        + 0.061 * blow
                        - 0.067 * regain
                        - 0.094 * rule
                        + 0.102 * bow,
                        0.014 * breathe
                        + 0.046 * bounce
                        + 0.471 * lift
                        + 0.046 * load
                        + 0.404 * cast
                        + 0.084 * fall
                        + 0.059 * back
                        + 0.148 * blow
                        - 0.051 * regain
                        + 0.067 * rule
                        + 0.055 * tap
                        + 0.153 * bow,
                    )
                )
            )
            wrist = Q(
                X,
                -0.046 * breathe
                + 0.108 * sw
                + 0.194 * draw
                - 0.308 * cast
                + 0.067 * fall
                + 0.037 * back
                + 0.158 * blow
                - 0.178 * rule
                - 0.125 * bow,
            ) @ Q(
                Y,
                0.057 * bounce
                + 0.191 * load
                - 0.173 * cast
                + 0.131 * fall
                - 0.112 * regain
                - 0.161 * rule
                + 0.089 * bow,
            )
        top, fore, extra = solve(
            a, b, c, shoulder, shoulder + d, V((side * 0.39, 0.67, -0.87))
        )
        key("Arm." + k, torso.inverted() @ top, torso.inverted() @ extra)
        key("Forearm." + k, top.inverted() @ fore)
        key("Hand." + k, fore.inverted() @ wrist)
        key(
            "Flounce." + k,
            top.inverted()
            @ Q(
                X,
                0.104 * sw * side
                + 0.176 * load
                - 0.253 * cast
                - 0.124 * fall
                - 0.053 * regain
                + 0.113 * rule
                - 0.134 * bow,
            ),
        )
        if side > 0:
            swing = (
                0.081 * breathe
                - 0.163 * survey
                + 0.459 * sw
                + 0.644 * draw
                - 1.321 * cast
                - 0.327 * fall
                + 0.389 * back
                - 0.151 * echo
                + 0.41 * blow
                - 0.303 * regain
                - 0.318 * rule
                + 0.423 * tap
                - 0.126 * slump
            )
            chain = (
                Q(Z, -0.516 * cast - 0.343 * fall)
                @ Q(
                    Y,
                    -0.133 * sw
                    - 0.284 * lift
                    - 0.061 * draw
                    - 0.211 * fall
                    - 0.176 * blow
                    - 0.083 * rule
                    - 0.179 * bow,
                )
                @ Q(X, swing)
            )
            key("Chain", wrist.inverted() @ chain)
            key(
                "Pan",
                Q(
                    X,
                    -0.71 * swing
                    + 0.216 * load
                    - 0.116 * fall
                    - 0.224 * echo
                    - 0.149 * tap,
                ),
            )
            key(
                "Drop",
                Q(
                    X,
                    -0.141 * breathe
                    - 0.189 * sw
                    - 0.311 * draw
                    + 0.474 * cast
                    - 0.326 * fall
                    + 0.128 * blow
                    - 0.153 * tap
                    - 0.146 * bow,
                ),
            )
        a, b, c = legs[side]
        phase = p + pi * (side < 0)
        step = walk * max(0, sin(phase)) ** 2
        if side > 0:
            q = ease((f - 15) / 11) if name == "Attack" else 0
            r = ease((f - 51) / 13) if name == "Attack" else 0
            forward = 0.612 * (q - r)
        else:
            q = ease((f - 25) / 10) if name == "Attack" else 0
            r = ease((f - 63) / 11) if name == "Attack" else 0
            forward = 0.309 * (q - r)
        liftFoot = 0.091 * step + 0.102 * sin(q * pi) + 0.091 * sin(r * pi)
        dest = (
            c
            + X * (0.048 * bow * side)
            + Y * (0.204 * walk * cos(phase) - forward)
            + Z * liftFoot
        )
        top, lower, extra = solve(a, b, c, a + shift, dest, F + X * side * 0.201)
        key("Thigh." + k, top, extra)
        key("Shin." + k, top.inverted() @ lower)
        key("Foot." + k, lower.inverted() @ Q(X, -1.251 * liftFoot * cos(phase)))
        key(
            "Pleat." + k,
            Q(),
            V(
                (
                    side * (0.011 * step + 0.019 * bow),
                    min(0.133, 0.812 * (dest.y - c.y - shift.y)) - 0.121 * bow,
                    -shift.z + 0.616 * liftFoot,
                )
            ),
        )
    # Countertranslate pleats against the bend to preserve hem clearance.
    key(
        "Train",
        Q(Z, 0.065 * sw - 0.121 * draw + 0.086 * fall + 0.074 * rule - 0.056 * bow),
        V(
            (
                0.039 * sw - 0.083 * cast,
                0.061 * drive + 0.037 * blow,
                -shift.z + 0.009 * walk,
            )
        ),
    )


bake(rig, tuple(counts.values()), pose)
