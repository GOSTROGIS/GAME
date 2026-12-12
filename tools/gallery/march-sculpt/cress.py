"""Restore the rag buyer's weighing basket and rig the balance in Blender 4.3."""

from pathlib import Path
import bpy, bmesh, sys, random
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import fit_face, paint, uv

file = Path(bpy.data.filepath)
assert file.stem == "cato_cress"
body = bpy.data.objects["geometry_0"]
rig = body.find_armature()
assert len(body.data.vertices) == 27806
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
# Retain the rough patched lower coat, breeches and boots from the studio.
# The fused basket and upper body have no opening behind the upper arm.
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if v.co.z > 0.884
        or (v.co.z > 0.81 and v.co.x > 0.27)
        or (v.co.z > 0.821 and v.co.x < -0.15)
    ],
    context="VERTS",
)
bm.to_mesh(body.data)
bm.free()
body.data.update()
b = portrait(rig)
rng = random.Random(761)
tau = pi * 2
concept = paint("Striped coat", file.parent / "march-concepts/cato_cress.webp")
reverse = paint(
    "Reverse patches", file.parent / "march-back-paintings/cato_cress-rear.webp"
)
umber = material("Lining", (0.052, 0.027, 0.019))
rust = material("Madder", (0.184, 0.046, 0.026))
twill = material("Biscuit twill", (0.243, 0.157, 0.083))
brass = material("Burnished brass", (0.374, 0.21, 0.075))
brass.metallic = 0.84
brass.roughness = 0.41
bronze = material("Aged bronze", (0.12, 0.06, 0.026))
bronze.metallic = 0.72
reed = [
    material("Willow " + str(i), (0.179 * k, 0.087 * k, 0.037 * k))
    for i, k in enumerate([0.53, 0.8, 1, 1.26])
]
curls = [
    material("Ash brown " + str(i), (0.086 * k, 0.048 * k, 0.031 * k))
    for i, k in enumerate([0.42, 0.73, 1, 1.61, 2.13])
]
skin = material("Knuckles", (0.271, 0.121, 0.076))
nail = material("Horn", (0.372, 0.195, 0.139))
hip = V((0.041, 0.008, 0.886))
pivot = V((0.094, 0.021, 1.608))
rim = V((-0.308, -0.197, 1.164))
ring = V((-0.471, -0.312, 1.014))
lower_ring = ring - Z * 0.177
pan = lower_ring - Z * 0.217
arms = [
    (V((-0.118, 0.006, 1.395)), V((-0.363, -0.035, 1.272)), V((-0.483, -0.25, 1.131))),
    (V((0.243, 0.051, 1.384)), V((0.324, 0.075, 1.106)), V((0.354, -0.04, 0.889))),
]
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, a, c, parent=None):
    ob = bones.get(name) or bones.new(name)
    ob.head = a
    ob.tail = c
    if parent:
        ob.parent = bones[parent]


joint("Root", hip - 0.155 * Z, hip)
joint("Spine", hip, pivot - 0.093 * Z)
joint("Head", pivot - 0.093 * Z, pivot + 0.094 * Z)
for i, (a, e, h) in enumerate(arms):
    s = str(i * 2 - 1)
    joint("Arm." + s, a, e)
    joint("Forearm." + s, e, h)
    joint("Hand." + s, h, h - 0.119 * Z)
    ankle = V((0.138, 0.14, 0.136) if i else (-0.156, -0.062, 0.128))
    top = hip + X * 0.108 * (i * 2 - 1)
    knee = top.lerp(ankle, 0.545) - Y * 0.129
    legs[s] = (top, knee, ankle)
    joint("Thigh." + s, top, knee)
    joint("Shin." + s, knee, ankle)
    joint("Foot." + s, ankle, ankle - 0.122 * Y - 0.067 * Z)
joint("Implement", arms[1][2], arms[1][2] - 0.112 * Z)
joint("Wicker", arms[0][2], rim, "Hand.-1")
joint("Scale", ring, lower_ring, "Hand.-1")
joint("Pan", lower_ring, pan, "Scale")
for i in range(5):
    p = V((0.065 + (i - 2) * 0.129, 0.136, 1.367))
    joint("Rear drape." + str(i), p, p - Z * 0.914)
bpy.ops.object.mode_set(mode="OBJECT")


def ease(v):
    t = min(1, max(0, v))
    return t * t * (3 - 2 * t)


def sphere(p, r, mat, n=14):
    return b.grid(
        "Form",
        lambda u, v: p
        + V(
            (
                r[0] * cos(tau * u) * sin(pi * v),
                r[1] * sin(tau * u) * sin(pi * v),
                r[2] * cos(pi * v),
            )
        ),
        n,
        n // 2,
        mat,
    )


def tube(fn, r, mat, n=22):
    b.tube("Cord", fn, r if callable(r) else lambda t: r, mat, n)


def loop(p, x, z, r, mat, n=28):
    tube(lambda u: p + x * cos(u * tau) + z * sin(u * tau), r, mat, n)


def cloth(fn, n, m, mat, texture):
    obj = b.grid("Woven panel", fn, n, m, mat)
    uv(obj, lambda i: texture((i % (n + 1)) / n, (i // (n + 1)) / m))
    return obj


def bind(v, weights):
    for i in [g.group for g in v.groups]:
        body.vertex_groups[i].remove([v.index])
    for name, w in weights.items():
        if w > 0:
            group = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            group.add([v.index], w, "REPLACE")


sole = {
    s: min(v.co.z for v in body.data.vertices if (v.co.x < 0) == (s == "-1"))
    for s in legs
}
for v in body.data.vertices:
    x, y, z = v.co
    s = "-1" if x < 0 else "1"
    foot = legs[s][2]
    boot = ease((0.228 - z) / 0.099)
    shin = ease((0.374 - z) / 0.167) * max(
        boot, ease((0.199 - abs(x - foot.x)) / 0.094)
    )
    v.co.z -= sole[s] * shin
    if y > 0:
        v.co.y *= 1 - 0.44 * ease((z - 0.25) / 0.324)
    if x > 0.22:
        v.co.x -= 0.49 * (x - 0.22) * ease((z - 0.25) / 0.22)
    bind(
        v, {"Foot." + s: boot * shin, "Shin." + s: (1 - boot) * shin, "Root": 1 - shin}
    )

# Fit this sitter's eyelids, creased cheeks and asymmetric raised chin.
b.bone = "Head"
local, right, front, up, face, shadow = fit_face(
    file.parent,
    file.stem,
    rig,
    b,
    concept,
    pivot,
    0.259,
    0.22,
    2.04,
    False,
    0.494,
    0.0035,
)
sphere(local(0, -0.016, 0.019), (0.078, 0.079, 0.109), curls[0], 24)
# Finish the forehead above the portrait boundary, tucked under the hairline.
forehead = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]
import json

lm = json.loads(
    (file.parent / "march-source-final/cato_cress/face-landmarks.json").read_text()
)


def hairline(t, v):
    k = forehead[round(t * (len(forehead) - 1))]
    arc = (t - 0.5) * pi
    return face[k].lerp(
        local(
            0.079 * sin(arc), 0.083 * cos(arc) - 0.014, 0.107 - 0.038 * abs(sin(arc))
        ),
        v,
    ) + front * 0.007 * sin(pi * v)


cloth(
    hairline,
    len(forehead) - 1,
    12,
    concept,
    lambda u, v: (
        lm[forehead[round(u * (len(forehead) - 1))]][0],
        1 - lm[forehead[round(u * (len(forehead) - 1))]][1] + 0.013 * v,
    ),
)
sphere(local(0, 0.003, -0.02), (0.065, 0.061, 0.074), shadow, 22)
for side in [-1, 1]:
    sphere(local(0.076 * side, 0.014, 0.004), (0.013, 0.02, 0.031), skin)
    for i in range(9):
        a = face[70 if side < 0 else 300]
        c = face[107 if side < 0 else 336]
        tube(
            lambda t: a.lerp(c, t)
            + front * 0.003
            + Z * (0.004 * sin(pi * t) + 0.0005 * i),
            lambda t: 0.001 * (1 - 0.55 * t),
            rng.choice(curls[:3]),
            10,
        )
# Individual grey streaks climb through the hairline and tumble at the nape.
for i in range(86):
    a = i * tau / 86
    phase = rng.uniform(0, tau)
    length = 1.68 - 0.969 * cos(a) + rng.uniform(0.022, 0.534)

    def lock(u):
        theta = (
            a
            + 0.133 * sin(12 * u + phase)
            + 0.213 * u
            + 0.037 * cos(21 * u + 2 * phase)
        )
        phi = u * length
        radius = 0.099 + 0.011 * sin(15 * u + phase) + 0.009 * cos(7 * a)
        return local(
            radius * sin(theta) * sin(phi),
            0.101 * cos(theta) * sin(phi) - 0.018 + 0.004 * cos(26 * u + phase),
            0.119 * cos(phi) + 0.026 + 0.012 * cos(18 * u + phase),
        )

    tube(lock, lambda t: 0.0079 * (1 - 0.827 * t**3), rng.choice(curls[:4]), 41)
    if i % 2 == 0:
        tube(
            lambda t: lock(t) + V((0.007 * sin(a), -0.007 * cos(a), 0.007)),
            lambda t: 0.0023 * (1 - 0.89 * t),
            rng.choice(curls),
            38,
        )
for side in [-1, 1]:
    for j in range(18):
        a = side * (1.01 + 0.083 * j)
        phi = rng.uniform(0, tau)
        tube(
            lambda t: local(
                (0.085 + 0.018 * t) * sin(a) + 0.012 * cos(phi + 13 * t),
                0.088 * cos(a) - 0.019 + 0.011 * sin(phi + 13 * t),
                0.076 - 0.139 * t + 0.009 * cos(phi + 11 * t),
            ),
            lambda t: 0.0052 * (1 - 0.88 * t),
            rng.choice(curls),
            32,
        )
# Light stubble breaks the edge under the sitter's chin.
jaw = [
    234,
    93,
    132,
    58,
    172,
    136,
    150,
    149,
    176,
    148,
    152,
    377,
    400,
    378,
    379,
    365,
    397,
    288,
    361,
    323,
    454,
]
for i in range(108):
    u = i / 108 * (len(jaw) - 1)
    j = int(u)
    p = face[jaw[j]].lerp(face[jaw[j + 1]], u - j) + front * rng.uniform(-0.005, 0.004)
    length = rng.uniform(0.007, 0.022)
    tube(
        lambda t: p
        + Z * (0.004 - length * t)
        + right * 0.0017 * sin(5 * t + i)
        - front * 0.004 * t,
        lambda t: 0.00165 * (1 - 0.89 * t),
        rng.choice(curls[1:]),
        6,
    )
b.bone = "Spine"
sphere(pivot - Z * 0.141, (0.061, 0.067, 0.134), shadow)


# Coat front and back use independent registration to the two paintings.
def chest(u, v):
    a = (u - 0.5) * tau
    taper = 0.84 + 0.16 * sin(pi * v) - 0.175 * ease((v - 0.8) / 0.2)
    return V(
        (
            0.046 + 0.035 * v + (0.224 + 0.005 * sin(12 * a - 3 * v)) * taper * sin(a),
            0.015 + 0.024 * v - (0.204 + 0.009 * sin(9 * a + v)) * taper * cos(a),
            0.745 + 0.695 * v + 0.02 * cos(a) * v,
        )
    )


cloth(
    chest,
    80,
    39,
    concept,
    lambda u, v: (0.554 + 0.091 * sin((u - 0.5) * tau), 0.428 + 0.352 * v),
)
for j in range(4):

    def scarf(u, v):
        a = u * tau
        return pivot + V(
            (
                (0.116 - 0.012 * j + 0.019 * cos(tau * v)) * sin(a),
                -(0.126 - 0.009 * j + 0.016 * cos(tau * v)) * cos(a),
                -0.194
                + 0.027 * j
                + 0.019 * sin(tau * v)
                + 0.021 * sin(2 * a + 0.8 * j)
                - 0.022 * cos(a),
            )
        )

    cloth(
        scarf,
        56,
        12,
        concept,
        lambda u, v: (0.549 + 0.043 * sin(tau * u), 0.81 + 0.013 * cos(tau * v)),
    )
for side in [-1, 1]:

    def lapel(t, v):
        center = chest(
            0.5 + side * (0.014 + 0.087 * v + 0.016 * sin(v * 3.7)), 0.12 + 0.846 * v
        )
        return center + V(
            (
                side * (t - 0.5) * (0.055 + 0.041 * v),
                -0.018 - 0.035 * sin(pi * t),
                -0.018 * t,
            )
        )

    cloth(
        lapel,
        12,
        45,
        concept,
        lambda t, v: (
            0.549 + side * (0.019 + 0.057 * v + 0.033 * (t - 0.5)),
            0.48 + 0.307 * v,
        ),
    )
    tube(lambda t: lapel(0.01, t), 0.004, umber, 40)
    tube(lambda t: lapel(0.98, t), 0.003, reed[2], 40)
# A folded collar carries the striped cloth all the way into the neck.
for side in (-1, 1):

    def collar(u, v):
        a = u * 2.26 + 0.16
        return pivot + V(
            (
                side * (0.084 + 0.085 * v) * sin(a),
                -(0.106 + 0.048 * v) * cos(a),
                -0.142 - 0.063 * v + 0.018 * sin(a) - 0.061 * cos(a) * v,
            )
        )

    cloth(
        collar,
        32,
        16,
        reverse,
        lambda u, v: (0.486 + 0.044 * side * (1 - u), 0.88 - 0.042 * v),
    )
    tube(lambda t: collar(t, 1), 0.004, umber, 34)


# A weathered leather belt and small oval keeper gather the coat.
def belt(t, v):
    a = (t - 0.5) * pi * 1.25
    return V(
        (
            0.055 + 0.226 * sin(a),
            0.013 - 0.214 * cos(a),
            0.978 + 0.047 * v + 0.011 * sin(2 * a),
        )
    )


cloth(belt, 48, 6, reverse, lambda t, v: (0.499 + 0.014 * v, 0.587 + 0.037 * t))
for i in (0, 1):
    tube(lambda t: belt(t, i), 0.0034, umber, 46)
loop(belt(0.549, 0.49) - Y * 0.009, X * 0.034, Z * 0.03, 0.005, brass)
tube(lambda t: belt(0.549, 0.49) - Y * 0.014 + X * 0.032 * t, 0.003, bronze, 7)
for i in range(5):
    p = chest(0.499, 0.19 + 0.12 * i) - Y * 0.011
    sphere(p, (0.012, 0.007, 0.012), bronze)
    loop(p - Y * 0.005, X * 0.008, Z * 0.008, 0.0017, brass, 12)


# Uneven trailing panels overlap the two front tails and start at the shoulders.
def cloak(u, v):
    a = (u - 0.5) * (4.14 + 0.474 * v)
    w = (
        0.209 + 0.097 * v + 0.032 * sin(pi * v * 2.6) + 0.014 * cos(13 * a + 5 * v)
    ) * (0.66 + 0.34 * ease(v / 0.135))
    z = (
        1.462
        - 1.099 * v
        + 0.018 * cos(a * 8 + v)
        + (0.05 * sin(12 * a) + 0.021 * cos(33 * a)) * v**5
    )
    return V(
        (
            0.074 - 0.053 * v + w * sin(a),
            0.031 + (0.191 + 0.076 * v + 0.013 * sin(15 * a + 7 * v)) * cos(a),
            z,
        )
    )


coat = cloth(
    cloak, 106, 63, reverse, lambda u, v: (0.497 - 0.33 * (u - 0.5), 0.864 - 0.677 * v)
)
for x in [0.023, 0.041, 0.113, 0.182, 0.812, 0.907, 0.962]:
    # Distressed vertical seams emphasize the stripes at combat distance.
    tube(
        lambda t: cloak(x, 0.063 + 0.884 * t) + Y * 0.002,
        0.0028,
        rust if x < 0.5 else reed[1],
        55,
    )
for side in (0, 1):
    for j in range(3):
        tube(
            lambda t: cloak(0.009 * j if not side else 1 - 0.009 * j, t),
            0.005 if j else 0.008,
            reed[j],
            46,
        )
for j in range(2):
    tube(lambda t: cloak(t, 0.994 - 0.007 * j), 0.004, umber if j else twill, 110)
for i in range(49):
    u = rng.uniform(0.01, 0.99)
    p = cloak(u, 1)
    length = rng.uniform(0.011, 0.046)
    tube(
        lambda t: p + V((0.003 * sin(7 * t), 0.002 * cos(5 * t), -t * length)),
        lambda t: 0.002 * (1 - 0.8 * t),
        rng.choice([twill, umber, rust]),
        6,
    )
for i in range(35):
    v = 0.038 + i * 0.017
    tube(
        lambda t: cloak(0.455 + 0.006 * t, v + 0.006 * t) + Y * 0.007, 0.0016, twill, 4
    )


# The back strap crosses from the right shoulder to the bag side.
def strap(t, v):
    return cloak(0.633 - 0.439 * v + (t - 0.5) * 0.029, 0.039 + 0.401 * v) + Y * 0.014


cloth(
    strap,
    9,
    45,
    reverse,
    lambda t, v: (0.566 - 0.17 * v + 0.018 * (t - 0.5), 0.838 - 0.222 * v),
)
for i in [0, 1]:
    tube(lambda t: strap(i, t), 0.003, umber, 36)
for t in [0.148, 0.211]:
    tube(lambda u: strap(u, t) + Y * 0.004, 0.004, brass, 8)


# Striped front tail with two torn patches and exposed cross stitching.
def tail(u, v):
    return V(
        (
            -0.147 + 0.216 * u - 0.073 * v + 0.014 * sin(4 * v + 7 * u),
            -0.184
            - 0.138 * v
            - 0.026 * sin(4 * pi * u + 0.96 * v)
            - 0.052 * sin(pi * v),
            0.986
            - 0.597 * v
            + 0.022 * sin(29 * u) * v**4
            + 0.015 * sin(5 * u + 0.9 * v),
        )
    )


cloth(
    tail,
    42,
    39,
    concept,
    lambda u, v: (0.436 + 0.077 * u - 0.069 * v, 0.585 - 0.348 * v),
)
for j in [0, 1]:
    tube(lambda t: tail(j, t), 0.005, umber, 36)
for u0, v0, du, dv in [(0.36, 0.127, 0.471, 0.218), (0.144, 0.524, 0.51, 0.154)]:

    def patch(u, v):
        return tail(u0 + u * du, v0 + v * dv) - Y * 0.009

    cloth(patch, 25, 16, reverse, lambda u, v: (0.433 + 0.072 * u, 0.629 - 0.068 * v))
    for i in range(9):
        tube(
            lambda t: patch(i / 9 + 0.036 * t, 0.02 + 0.029 * t) - Y * 0.003,
            0.0018,
            twill,
            4,
        )
# Wrapped striped sleeves with copper binding at the cuffs.
for idx, (a, e, h) in enumerate(arms):
    s = str(2 * idx - 1)
    b.bone = "Arm." + s
    sphere(e, (0.081, 0.075, 0.075), umber)

    def cap(u, v):
        angle = u * tau
        rad = sin(pi * v) * (0.096 + 0.006 * cos(7 * angle + v))
        return a + V((rad * cos(angle), rad * sin(angle), 0.082 * cos(pi * v)))

    cloth(
        cap,
        36,
        19,
        reverse,
        lambda u, v: (0.613 + 0.024 * cos(u * tau), 0.816 - 0.046 * v),
    )
    tube(lambda t: cap(t, 0.556), 0.003, umber, 32)
    for i in range(2):
        loop(a - Z * (0.027 + i * 0.009), X * 0.093, Y * 0.089, 0.003, reed[i + 1])
    for start, end, r0, r1, bone in [
        (a, e, 0.088, 0.076, "Arm."),
        (e, h, 0.08, 0.049, "Forearm."),
    ]:
        b.bone = bone + s
        axis = (end - start).normalized()
        x = axis.cross(Y).normalized()
        y = x.cross(axis)

        def sleeve(u, v):
            angle = tau * u
            radius = (r0 + (r1 - r0) * v) * (
                1 + 0.051 * sin(8 * angle + 2 * v) + 0.05 * cos(24 * v + sin(angle * 3))
            )
            return start.lerp(end, v) + radius * (x * cos(angle) + y * sin(angle))

        cloth(
            sleeve,
            42,
            26,
            reverse,
            lambda u, v: (
                0.61 + 0.03 * sin(tau * u) + 0.073 * v,
                0.817 - 0.099 * v - 0.021 * sin(tau * u),
            ),
        )
        for v in ([0.713, 0.759, 0.956, 0.989] if bone == "Forearm." else [0.06, 0.95]):
            tube(
                lambda u: sleeve(u, v),
                0.004 if v < 0.95 else 0.006,
                reed[1] if v < 0.95 else umber,
                34,
            )
        for v in (0, 1):
            b.grid(
                "Folded edge",
                lambda t, u: sleeve(t, v).lerp(start.lerp(end, v), u),
                32,
                5,
                umber,
            )
    b.bone = "Hand." + s
    sphere(h - 0.044 * Z, (0.041, 0.042, 0.059), skin)
    for i in range(4):
        start = h + V(((i - 1.5) * 0.018, -0.026, -0.054))

        def finger(t):
            return start + V(
                (
                    (i - 1.5) * 0.003 * t,
                    -0.009 * sin(t * pi) + (0.052 if not idx else 0.023) * t**2,
                    -(0.086 - 0.008 * abs(i - 1.6)) * sin(1.88 * t),
                )
            )

        tube(finger, lambda t: 0.0108 * (1 - 0.24 * t), skin, 16)
        sphere(finger(1), (0.008, 0.008, 0.009), skin, 10)
        sphere(finger(0.724) - Y * 0.007, (0.005, 0.002, 0.007), nail, 8)
    tube(
        lambda t: h
        + V(
            (
                (1 if not idx else -1) * (0.021 + 0.031 * sin(2.1 * t)),
                -0.021 - 0.015 * sin(pi * t),
                -0.025 - 0.061 * t,
            )
        ),
        lambda t: 0.015 * (1 - 0.49 * t),
        skin,
        14,
    )

# Open willow basket with alternating under-and-over weft and bundled rim.
b.bone = "Wicker"


def basket(u, v, r=0):
    a = tau * u
    return rim + V(
        (
            (0.153 + 0.052 * v + r) * cos(a),
            (0.124 + 0.043 * v + r) * sin(a),
            -0.238 * (1 - v) + 0.009 * cos(a + 0.41),
        )
    )


b.grid("Dark basket lining", lambda u, v: basket(u, v, -0.007), 40, 16, reed[0])
b.grid(
    "Basket base", lambda u, v: basket(u, 0).lerp(rim - Z * 0.238, v), 40, 6, reed[0]
)
for i in range(30):
    tube(lambda t: basket(i / 30, t), 0.0059, rng.choice(reed), 12)
for j in range(18):
    tube(
        lambda t: basket(
            t,
            (j + 0.5 + 0.26 * sin(tau * t * 3 + j)) / 18,
            0.006 * cos(15 * tau * t + j * pi),
        ),
        0.0068,
        rng.choice(reed),
        112,
    )
for i in range(3):
    phase = tau * i / 3
    tube(
        lambda t: basket(
            t, 1 + 0.026 * cos(31 * tau * t + phase), 0.006 * sin(31 * tau * t + phase)
        ),
        0.0061,
        reed[i + 1],
        144,
    )
# Salvaged cloth rests in the mouth with its own folds and rolled edges.
for i in range(6):
    a = tau * i / 6
    p = rim + X * 0.091 * cos(a) + Y * 0.068 * sin(a)

    def rag(u, v):
        theta = tau * u
        rad = sin(pi * v) * (0.079 + 0.014 * sin(6 * theta + 3 * v))
        return p + V(
            (
                rad * cos(theta),
                rad * sin(theta),
                0.063 * cos(pi * v) + 0.012 * sin(theta * 5 + 2 * v) * sin(pi * v),
            )
        )

    cloth(
        rag,
        36,
        17,
        concept,
        lambda u, v: (
            0.338 + 0.038 * i + 0.025 * cos(tau * u),
            0.679 + 0.018 * sin(pi * v) + 0.017 * sin(tau * u),
        ),
    )
    tube(lambda t: rag(t, 0.368), 0.0038, [rust, umber, twill][i % 3], 42)
# The high loop bends back behind the elbow. A lower ring sits in the hand.
for j in range(2):
    tube(
        lambda t: rim
        + V((0.193 * cos(t * pi), 0.052 + 0.007 * j, 0.174 * sin(t * pi) + 0.006 * j)),
        0.008,
        reed[2 - j],
        42,
    )
loop(ring + 0.032 * Z, X * 0.038, Z * 0.044, 0.006, bronze)
tube(
    lambda t: ring + Z * 0.038 + V((0.011 + 0.026 * t, 0.018 * t, 0.102 * t)),
    0.007,
    reed[0],
    16,
)
b.bone = "Scale"
for i in range(7):
    p = ring - Z * (0.012 + i * 0.024)
    a = pi * i / 2 + 0.48
    loop(
        p,
        (X * cos(a) + Y * sin(a)) * 0.011,
        Z * 0.019,
        0.0038,
        brass if i % 2 else bronze,
        18,
    )
loop(lower_ring, X * 0.024, Z * 0.024, 0.0048, bronze)
b.bone = "Pan"
for i in range(3):
    a = tau * i / 3 + 0.214
    radial = X * cos(a) + Y * sin(a)
    p = pan + radial * 0.081
    axis = (p - lower_ring).normalized()
    for j in range(11):
        x = (
            axis.cross(radial).normalized()
            if j % 2
            else axis.cross(Z).normalized().cross(axis)
        )
        loop(
            lower_ring.lerp(p, j / 10),
            x * 0.0059,
            axis * 0.014,
            0.0021,
            brass if j % 3 else bronze,
            14,
        )


def dish(u, v):
    angle = tau * u
    return pan + V(
        (
            0.081 * cos(angle) * sin(v * pi / 2),
            0.081 * sin(angle) * sin(v * pi / 2),
            -0.076 * cos(v * pi / 2),
        )
    )


b.grid("Brass weighing pan", dish, 42, 16, bronze)
for z, r in [(0, 0.082), (-0.009, 0.08), (-0.053, 0.059), (-0.072, 0.025)]:
    loop(pan + Z * z, X * r, Y * r, 0.0037, brass, 36)
sphere(pan - 0.087 * Z, (0.012, 0.012, 0.02), brass)
for i in range(6):
    sphere(
        pan + V((0.042 * cos(i * tau / 6), 0.042 * sin(i * tau / 6), -0.012)),
        (0.022, 0.028, 0.028),
        reed[i % 4],
    )
first_new = len(body.data.vertices)
finish(body, rig, None)
# Hand-created garment panels close around the scan. The lined hem and piping
# receive matching blend weights across the five original drape pivots.
for v in body.data.vertices:
    if v.index < first_new:
        continue
    if not any(g.group == body.vertex_groups["Spine"].index for g in v.groups):
        continue
    x, y, z = v.co
    k = ease((z - 0.771) / 0.255)
    d = ease((1.38 - z) / 0.824) * ease((y + 0.17) / 0.227)
    a = min(4, max(0, 2 + (x - 0.053) * 6))
    j = min(3, int(a))
    f = a - j
    bind(
        v,
        {
            "Root": (1 - k) * (1 - d),
            "Spine": k * (1 - d),
            f"Rear drape.{j}": d * (1 - f),
            f"Rear drape.{j+1}": d * f,
        },
    )


def pose(name, t, p, key, beat):
    walking = name == "Move"
    stride = sin(p) * walking
    rest = sin(p) * (name == "Idle")
    wind = beat("Attack", 0, 0.273, 0.294, 0.479)
    step = beat("Attack", 0.196, 0.446, 0.634, 0.977)
    swing = beat("Attack", 0.268, 0.463, 0.509, 0.833)
    follow = beat("Attack", 0.461, 0.619, 0.651, 0.962)
    flinch = beat("Hit", 0, 0.186, 0.21, 0.823)
    recoil = beat("Hit", 0.171, 0.422, 0.467, 1)
    check = beat("Victory", 0.053, 0.371, 0.466, 0.769)
    nod = beat("Victory", 0.487, 0.657, 0.68, 0.905)
    pride = beat("Victory", 0.371, 0.825)
    fold = beat("Yield", 0.096, 0.838)
    sway = 0.049 * stride - 0.044 * step + 0.054 * flinch
    shift = (
        X * sway
        + Y * (0.074 * wind - 0.163 * swing + 0.073 * flinch)
        + Z
        * (
            0.008 * rest
            - 0.022 * stride**2
            - 0.038 * wind
            - 0.024 * flinch
            - 0.101 * fold
            + 0.012 * pride
        )
    )
    twist = (
        0.054 * stride
        + 0.024 * rest
        - 0.312 * wind
        + 0.426 * swing
        + 0.211 * flinch
        + 0.142 * check
        - 0.112 * pride
    )
    bow = (
        0.012 * rest
        - 0.095 * wind
        + 0.167 * swing
        - 0.122 * flinch
        + 0.209 * fold
        - 0.057 * pride
    )
    spine = Q(X, bow) @ Q(Z, twist) @ Q(Y, 0.055 * recoil - 0.047 * swing)
    head = Q(
        X,
        0.033 * rest
        + 0.147 * wind
        - 0.068 * swing
        - 0.111 * flinch
        + 0.298 * check
        + 0.182 * nod
        - 0.064 * pride
        + 0.217 * fold,
    ) @ Q(Z, -0.68 * twist + 0.15 * rest - 0.317 * check + 0.108 * recoil)
    key("Root", Q(), shift)
    key("Spine", spine)
    key("Head", head)
    upper = Q(
        X,
        0.141 * wind
        - 0.379 * swing
        - 0.221 * check
        + 0.134 * flinch
        + 0.066 * stride
        - 0.088 * fold,
    ) @ Q(Y, 0.139 * wind + 0.169 * swing + 0.112 * check)
    lower = Q(
        X, -0.175 * wind - 0.142 * swing - 0.257 * check + 0.161 * fold - 0.065 * rest
    ) @ Q(Z, -0.115 * wind + 0.172 * swing)
    hand = Q(X, 0.019 * stride - 0.057 * recoil + 0.118 * check)
    arm = spine @ upper @ lower @ hand
    key("Arm.-1", upper)
    key("Forearm.-1", lower)
    key("Hand.-1", hand)
    key(
        "Wicker",
        arm.inverted()
        @ Q(
            X,
            0.074 * wind
            - 0.087 * swing
            + 0.052 * follow
            - 0.044 * check
            + 0.075 * fold
            + 0.045 * stride,
        )
        @ Q(Z, 0.61 * twist),
    )
    key(
        "Arm.1",
        Q(
            X,
            0.218 * stride
            - 0.472 * wind
            + 0.44 * swing
            + 0.363 * flinch
            - 0.185 * pride
            - 0.21 * fold,
        )
        @ Q(Y, -0.173 * swing - 0.127 * wind),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.212 * wind
            - 0.471 * check
            - 0.257 * step
            - 0.275 * recoil
            - 0.32 * pride,
        ),
    )
    key("Hand.1", Q(Z, 0.165 * stride + 0.281 * check - 0.267 * flinch))
    pendulum = (
        0.144 * rest
        + 0.315 * stride
        + 0.47 * wind
        + 0.422 * swing
        - 1.229 * follow
        + 0.394 * flinch
        - 0.524 * recoil
        + 0.136 * check
        - 0.199 * nod
        - 0.274 * fold
    )
    key(
        "Scale",
        arm.inverted()
        @ Q(X, pendulum)
        @ Q(Y, 0.194 * swing + 0.201 * wind - 0.147 * flinch + 0.128 * stride),
    )
    lag = beat("Attack", 0.523, 0.696, 0.741, 0.987)
    key(
        "Pan",
        Q(
            X,
            -0.176 * wind
            + 0.233 * swing
            - 0.413 * lag
            + 0.12 * stride
            - 0.184 * flinch
            + 0.216 * recoil
            - 0.131 * check
            + 0.142 * fold,
        ),
    )
    for i in range(5):
        key(
            f"Rear drape.{i}",
            spine.inverted()
            @ Q(
                X,
                0.053 * sin(p + i * 0.35) * walking
                + 0.046 * swing
                - 0.056 * flinch
                + 0.039 * fold,
            )
            @ Q(Z, 0.14 * twist - 0.043 * wind),
        )
    for s, (a, k, h) in legs.items():
        side = int(s)
        lead = step if side < 0 else 0
        lift = 0.069 * max(0, side * stride) ** 2 + 0.206 * lead * (1 - lead)
        target = (
            h
            + Y * (0.125 * side * cos(p) * walking - 0.173 * lead)
            + Z * lift
            - shift
            - a
        )
        unit = target.normalized()
        thigh = k - a
        calf = h - k
        extension = unit * max(0, target.length - thigh.length - calf.length + 0.0001)
        target -= extension
        plane = (thigh - unit * thigh.dot(unit)).normalized()
        reach = (thigh.length_squared - calf.length_squared + target.length_squared) / (
            2 * target.length
        )
        knee = (
            unit * reach + plane * max(0, thigh.length_squared - reach * reach) ** 0.5
        )
        arot = thigh.rotation_difference(knee)
        krot = calf.rotation_difference(target - knee)
        key("Thigh." + s, arot, extension)
        key("Shin." + s, arot.inverted() @ krot)
        key("Foot." + s, krot.inverted())


bake(rig, (82, 28, 48, 17, 56, 44), pose)
