"""Jeth Bow, kettle tender. Begin with his restored Afterward submission."""

import sys, json, bpy, bmesh
import numpy as np
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt
from random import Random

sys.path.insert(0, str(Path(__file__).parent))
from portrait import portrait, material, finish
from measured import paint, uv
from performance import X, Y, Z, V, Q, bake

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Afterward skeletal rig"]
body = bpy.data.objects["Jeth Bow"]
# Refit the Afterward tailor's pleats, sleeve rolls and shoulder seams.
# Replace the floating boots and the tiny wire-fingered ladle hand.
m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
discard = []
for v in m.verts:
    g = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    v.co *= 0.5
    if g == "Body":
        if v.co.z < 1.018:
            v.co.x *= 0.959
            v.co.y *= 1.22
            d = max(0, 1 - v.co.z / 0.74)
            v.co.z += d * (0.073 + 0.038 * sin(34 * v.co.x + 21 * v.co.y))
            v.co.x += d * 0.022 * cos(81 * v.co.z + 23 * v.co.x)
            v.co.y += d * 0.028 * sin(72 * v.co.z + 11 * v.co.x)
        if any(f.material_index == 14 for f in v.link_faces):
            discard.append(v)
    elif g.startswith("Boiler sleeve"):
        continue
    elif g.endswith(".proximal"):
        if g == "Kettle hand1.proximal":
            v.co.y -= max(0, 1.258 - v.co.z) * 0.61
    else:
        discard.append(v)
bmesh.ops.delete(m, geom=discard, context="VERTS")
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Kettle tender"].name = "Head"


def joint(name, p, parent=None):
    obj = bones.get(name) or bones.new(name)
    obj.head = V(p)
    obj.tail = obj.head + Z * 0.07
    obj.parent = bones[parent] if parent else None


joint("Root", (0, 0, 0.77))
joint("Body", (0, 0, 0.853), "Root")
joint("Smoking throat", (-0.034, 0, 1.512), "Body")
pivot = V((-0.038, -0.018, 1.743))
joint("Head", pivot - 0.097 * Z, "Smoking throat")
pot = V((0.038, -0.196, 1.199))
joint("Breathing cauldron", (0.012, -0.111, 1.038), "Body")
socket = pot + V((0.04, -0.071, 0.209))
joint("Spout", socket, "Breathing cauldron")
joint("Measure ring", (-0.172, -0.286, 0.927), "Body")
for i in range(2):
    joint(f"Cup.{i}", (-0.172 + i * 0.067, -0.293, 0.883), "Measure ring")
hands = {-1: V((-0.444, -0.116, 0.913)), 1: V((0.321, -0.322, 1.154))}
for s, k in [(-1, "left"), (1, "right")]:
    joint("Stove " + k, (s * 0.176, 0.041 * s, 0.124), "Root")
    joint("Apron." + k, (s * 0.16, 0, 0.883), "Body")
    arm = f"Boiler sleeve{s}"
    wrist = f"Kettle hand{s}"
    joint(arm + ".proximal", (s * 0.206, 0, 1.479), "Body")
    joint(arm + ".distal", (s * 0.385, -0.05, 1.291), arm + ".proximal")
    joint(wrist + ".proximal", (s * 0.389, -0.061, 1.244), arm + ".distal")
    joint(wrist + ".distal", hands[s], wrist + ".proximal")
joint("Ladle", hands[-1], "Kettle hand-1.distal")
for i in range(12):
    joint(f"Steam.{i}", socket, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
b = portrait(rig)
rng = Random(731)
front = paint("Kettle house", folder / "march-concepts/jeth_bow.webp")
back = paint("Apron reverse", folder / "march-back-paintings/jeth_bow-rear.webp")
leather = material("Tallow rubbed", (0.052, 0.023, 0.014))
hemp = material("Raw flecked flax", (0.211, 0.121, 0.063))
scarlet = material("Madder", (0.148, 0.021, 0.024))
brass = material("Burnished lip", (0.264, 0.129, 0.05))
brass.metallic = 0.65
iron = material("Scored iron", (0.073, 0.042, 0.031))
iron.metallic = 0.52
ink = material("Interior", (0.009, 0.004, 0.003))
flesh = material("Weathered clay", (0.24, 0.119, 0.084))


def cloth(name, fn, n, m, mat, dye):
    obj = b.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (lambda x, y: (x / 627, 1 - y / 627))(
            *dye((i % (n + 1)) / n, (i // (n + 1)) / m)
        ),
    )
    return obj


def profile(name, pos, rows, mat, dye=None, n=30, turn=Q()):
    def surf(u, v):
        z, w, d, y = rows[round(v * (len(rows) - 1))]
        return pos + turn @ V((w * sin(tau * u), y - d * cos(tau * u), z))

    if dye:
        return cloth(name, surf, n, len(rows) - 1, mat, dye)
    return b.grid(name, surf, n, len(rows) - 1, mat)


def globe(name, p, r, mat, n=16, turn=Q()):
    def point(u, v):
        t = pi * (v - 0.5)
        return p + turn @ V(
            (r[0] * sin(tau * u) * cos(t), -r[1] * cos(tau * u) * cos(t), r[2] * sin(t))
        )

    b.grid(name, point, n, n // 2, mat)


def spin(name, p, pairs, mat, n=24, turn=Q()):
    profile(name, p, [(z, r, r, 0) for z, r in pairs], mat, None, n, turn)


def band(name, p, w, d, r, mat, turn=Q()):
    b.tube(
        name,
        lambda u: p + turn @ V((w * sin(tau * u), -d * cos(tau * u), 0)),
        lambda u: r,
        mat,
        40,
    )


def line(a, c, r, mat):
    b.tube("Binding", lambda u: a.lerp(c, u), lambda u: r, mat, 5)


# Stitched boots and gathered work trousers.
for s, k in [(-1, "left"), (1, "right")]:
    b.bone = "Stove " + k
    p = V((s * 0.176, 0.041 * s, 0))
    q = Q(Z, 0.241 * s)
    profile(
        "Cook's shoe",
        p,
        [
            (0, 0, 0, -0.073),
            (0, 0.077, 0.16, -0.073),
            (0.026, 0.082, 0.166, -0.073),
            (0.048, 0.08, 0.166, -0.073),
            (0.071, 0.079, 0.158, -0.071),
            (0.094, 0.073, 0.122, -0.048),
            (0.139, 0.065, 0.079, -0.005),
            (0.178, 0.064, 0.077, 0),
            (0.208, 0.078, 0.081, 0),
            (0.239, 0.073, 0.08, 0),
            (0.28, 0.076, 0.081, 0),
        ],
        back,
        lambda u, v: (305 + s * 71 + 23 * sin(tau * u), 592 - v * 63),
        36,
        q,
    )
    band("Sole welt", p + q @ V((0, -0.073, 0.024)), 0.079, 0.164, 0.005, leather, q)
    for j in range(5):
        h = 0.099 + j * 0.024
        for side in (-1, 1):

            def lace(t):
                a = side * (t - 0.5) * 1.608
                return p + q @ V(
                    (
                        0.073 * sin(a),
                        -(0.079 + 0.054 * exp(-j * 2)) * cos(a),
                        h + 0.027 * t,
                    )
                )

            b.tube("Criss-cross tie", lace, lambda t: 0.0038, leather, 13)
            globe("Eyelet", lace(0), (0.006, 0.006, 0.006), iron, 10)
    profile(
        "Canvas breeches",
        p,
        [
            (0.207, 0.07, 0.072, 0),
            (0.219, 0.101, 0.107, 0),
            (0.241, 0.113, 0.131, 0),
            (0.255, 0.107, 0.123, -0.009),
            (0.276, 0.123, 0.131, -0.012),
            (0.332, 0.131, 0.146, -0.017),
            (0.49, 0.145, 0.153, 0),
            (0.76, 0.131, 0.15, 0),
        ],
        front,
        lambda u, v: (253 + 106 * (s > 0) + 19 * sin(tau * u), 522 - 67 * v),
    )
    b.bone = "Apron." + k

    def apron(u, v):
        a = (u if s > 0 else 1 - u) * 1.61
        wave = (
            0.018 * sin(28 * a - v * 3)
            + 0.008 * cos(57 * a + 5 * v)
            + 0.006 * cos(11 * v + 23 * a)
        )
        d = 0.367 - 0.077 * v + 0.009 * cos(9 * a)
        hem = (
            0.431
            + 0.081 * sin(2.3 * a)
            + 0.04 * sin(8 * a)
            + 0.013 * cos(49 * a)
            + 0.007 * sin(137 * a)
        )
        return V(
            (
                s * (d + 0.043 + wave) * sin(a),
                -(d * 0.918 + wave) * cos(a),
                hem + (0.964 - hem) * v,
            )
        )

    obj = cloth(
        "Split apron",
        apron,
        64,
        31,
        front,
        lambda u, v: (305 + 212 * apron(u, v).x, 441 - 123 * v),
    )
    gr = obj.vertex_groups.new(name="Body")
    for vert in obj.data.vertices:
        w = min(1, max(0, (vert.co.z - 0.575) * 3.5))
        gr.add([vert.index], w, "REPLACE")
        obj.vertex_groups[b.bone].add([vert.index], 1 - w, "REPLACE")
    for i in range(42):
        base = apron(i / 42, 0)
        line(
            base,
            base - Z * rng.uniform(0.006, 0.067) + X * rng.uniform(-0.014, 0.014),
            0.00145,
            hemp,
        )
b.bone = "Body"
profile(
    "Smock",
    V(),
    [
        (0.847, 0.28, 0.238, 0),
        (1.107, 0.324, 0.246, -0.013),
        (1.247, 0.335, 0.227, 0),
        (1.395, 0.29, 0.202, 0),
        (1.477, 0.272, 0.174, 0.007),
        (1.529, 0.203, 0.124, 0),
        (1.57, 0.116, 0.11, 0),
    ],
    back,
    lambda u, v: (287 + 32 * sin(tau * u), 226 - 114 * v),
    52,
)
for s in (-1, 1):

    def cross(t):
        return V(
            (s * (-0.227 + 0.413 * t), 0.155 + 0.092 * sin(t * pi), 0.933 + 0.596 * t)
        )

    cloth(
        "Brace",
        lambda u, v: cross(v) + X * (u - 0.5) * 0.043,
        4,
        30,
        back,
        lambda u, v: (312 + 12 * u, 214 - 74 * v),
    )
    for edge in (-1, 1):
        b.tube(
            "Rolled edge",
            lambda t: cross(t) + X * 0.021 * edge,
            lambda t: 0.003,
            leather,
        )
    for h in (0.17, 0.54, 0.879):
        globe("Button", cross(h) + 0.004 * Y, (0.011, 0.008, 0.011), brass)
for j in range(2):

    def sash(u, v):
        a = tau * u
        return V(
            (
                (0.329 + 0.008 * sin(9 * v)) * sin(a),
                -(0.311 + 0.011 * sin(12 * v)) * cos(a),
                0.878
                + 0.069 * j
                + 0.092 * v
                + 0.031 * sin(a + j * 0.83)
                + 0.009 * sin(5 * a),
            )
        )

    cloth(
        "Kitchen sash",
        sash,
        72,
        17,
        back,
        lambda u, v: (359 + 23 * sin(17 * u), 266 - 15 * v),
    )
    b.tube("Selvedge", lambda t: sash(t, 1), lambda t: 0.004, leather, 64)
# Pad the belt beneath the low edge of the vessel.
profile(
    "Padded lining",
    V(),
    [
        (0.833, 0.311, 0.272, -0.01),
        (0.912, 0.329, 0.306, -0.017),
        (1.017, 0.318, 0.26, 0),
        (1.115, 0.306, 0.241, 0),
    ],
    front,
    lambda u, v: (235 + 12 * sin(6 * u), 319 - 50 * v),
    48,
)


def swathe(u, v):
    a = (u - 0.5) * 2.816
    t = sin(u * pi)
    return V(
        (
            (0.354 + 0.011 * sin(17 * v + 9 * u)) * sin(a),
            -(0.328 + 0.078 * t + 0.014 * sin(18 * v + 4 * u)) * cos(a),
            0.943 - 0.147 * t**3 + 0.073 * v + 0.076 * t * v + 0.011 * sin(37 * u),
        )
    )


cloth(
    "Madder swathe",
    swathe,
    58,
    21,
    back,
    lambda u, v: (391 + 12 * cos(19 * u + 3 * v), 287 - 68 * v),
)
b.tube("Seam", lambda t: swathe(t, 0.019), lambda t: 0.004, scarlet, 48)


# Torn wine-coloured cloth hung from the left shoulder down the back.
def rag(u, v):
    a = pi * 0.93 * v**2
    return V(
        (
            -0.264
            + 0.065 * sin(a)
            + (u - 0.5) * (0.126 + 0.08 * v)
            + 0.012 * cos(25 * u + v),
            0.156 + 0.125 * v + 0.023 * sin(24 * u + 3 * v) - 0.281 * v**5,
            0.446
            + 0.038 * sin(14 * u)
            + 0.017 * sin(61 * u)
            + (1.132 - 0.044 * sin(14 * u)) * v,
        )
    )


cloth("Scald cloth", rag, 48, 55, back, lambda u, v: (395 + 17 * u, 307 - 167 * v))
for i in range(9):
    p = rag(i / 9, 0)
    line(p, p - V((0.007, 0, 0.04 + 0.022 * cos(i))), 0.002, scarlet)
# Knot, torn end and crosswise stitching on the apron tie.
anchor = V((-0.203, -0.331, 0.905))
globe("Knot", anchor, (0.066, 0.061, 0.043), leather)
for i in range(4):
    band("Tie", anchor + X * (i - 0.5) * 0.012, 0.051, 0.055, 0.005, hemp, Q(Y, 1.18))


def flap(u, v):
    return anchor + V(
        (
            0.141 * (u - 0.5) - 0.094 * v,
            -0.043 + 0.076 * v + 0.017 * sin(23 * u + 5 * v),
            -0.331 * v + 0.023 * sin(9 * u) + 0.008 * sin(51 * u),
        )
    )


cloth("Linen end", flap, 35, 16, front, lambda u, v: (244 + 18 * u, 324 + 85 * v))
for i in range(17):
    p = flap(i / 17, 1)
    line(p, p - Z * rng.uniform(0.017, 0.061), 0.0016, hemp)


def shoulder(u, v):
    a = (v - 0.54) * pi
    return V(
        (
            -0.222 + 0.19 * (u - 0.5) + 0.018 * sin(11 * v),
            0.183 * sin(a),
            1.357 + (0.247 + 0.018 * sin(u * 21 + 4 * v)) * cos(a) - 0.051 * v,
        )
    )


cloth(
    "Kitchen towel", shoulder, 25, 32, back, lambda u, v: (391 + 16 * u, 301 - 161 * v)
)


# A pair of measuring cups, dished out and suspended from a common shackle.
def cup(pos, r, turn):
    spin(
        "Hammered bowl",
        pos,
        [
            (z * r, w * r)
            for z, w in (
                (-0.92, 0),
                (-0.89, 0.6),
                (-0.79, 0.78),
                (-0.42, 0.9),
                (0, 1),
                (0.025, 0.95),
                (-0.42, 0.841),
                (-0.79, 0.63),
                (-0.81, 0),
            )
        ],
        iron,
        32,
        turn,
    )
    band("Brass lip", pos, r, r, 0.003, brass, turn)


b.bone = "Measure ring"
p = V((-0.172, -0.397, 0.912))
band("Suspension", p, 0.027, 0.033, 0.005, brass, Q(X, pi / 2))
for i in range(2):
    b.bone = f"Cup.{i}"
    anchor = p + X * (i - 0.5) * 0.039
    tip = anchor + V((0.059 * i, -0.016, -0.226 - 0.086 * i))
    line(anchor, tip, 0.008, iron)
    band("Loop", anchor, 0.014, 0.021, 0.004, brass, Q(X, pi / 2))
    cup(tip, 0.046 + 0.013 * i, Q(X, 1.08) @ Q(Y, 0.32))

# Round hands, spatulate nails and a rigid ladle held in the crook of the fist.
for s in (-1, 1):
    b.bone = f"Kettle hand{s}.distal"
    p = hands[s]
    if s == -1:
        globe("Wrist", p + Z * 0.051, (0.056, 0.054, 0.071), flesh, 20)
        band("Linen tie", p + Z * 0.073, 0.054, 0.055, 0.007, leather)
    else:
        band(
            "Wrist binding",
            p + V((0.031, 0.051, 0.022)),
            0.056,
            0.061,
            0.006,
            leather,
            Q(X, -1.23) @ Q(Y, 0.39),
        )
    globe("Palm", p, (0.049, 0.044, 0.062), flesh, 22)
    if s == 1:
        line(p + V((0.056, 0.083, 0.036)), p, 0.049, flesh)
    for j in range(4):

        def finger(t):
            if s < 0:
                a = -1.24 + 3.64 * t
                return p + V(
                    (
                        -0.029 + 0.037 * sin(a),
                        -0.019 - 0.035 * cos(a),
                        0.034 - 0.023 * j - 0.012 * t,
                    )
                )
            return p + V(
                (
                    -0.029 * t - 0.006 * j - 0.026 * t * t,
                    -0.016 - 0.102 * t + 0.003 * j,
                    0.031 - 0.025 * j - 0.035 * t - 0.026 * t * t,
                )
            )

        b.tube("Finger", finger, lambda t: 0.014 - 0.004 * t, flesh, 17)
        globe(
            "Nail",
            finger(0.92) + V((0.007, -0.005, 0.003)),
            (0.008, 0.006, 0.009),
            hemp,
            12,
        )
    b.tube(
        "Thumb",
        lambda t: p
        + V((s * (-0.063 * t), -0.047 * sin(pi * t * 0.85), 0.004 + 0.031 * t)),
        lambda t: 0.023 - 0.008 * t,
        flesh,
        16,
    )
# Rolled cuffs by the broadest part of the forearm.
for s in (-1, 1):
    b.bone = f"Boiler sleeve{s}.distal"
    for j in range(3):
        band(
            "Sleeve roll",
            V((s * 0.389, -0.052 - 0.012 * j, 1.272 - 0.016 * j)),
            0.086,
            0.084,
            0.012,
            hemp if j != 1 else leather,
            Q(X, -0.45 if s == 1 else -0.172) @ Q(Y, -s * 0.147),
        )
b.bone = "Ladle"
p = hands[-1] + V((-0.031, -0.015, 0))
q = Q(Y, 0.139)
tip = p + q @ (-0.757 * Z)
profile(
    "Hazel stem",
    p,
    [
        (-0.784, 0.018, 0.018, 0),
        (-0.699, 0.017, 0.017, 0),
        (-0.038, 0.019, 0.019, 0),
        (0.063, 0.021, 0.021, 0),
        (0.086, 0.018, 0.018, 0),
        (0.09, 0, 0, 0),
    ],
    front,
    lambda u, v: (134 + 2 * sin(tau * u) + 28 * v, 533 - 213 * v),
    20,
    q,
)
cup(tip, 0.096, q)
for h in (-0.074, -0.068):
    band("Ladle base", tip + q @ (h * Z), 0.078, 0.078, 0.003, brass, q)
for z in (-0.661, -0.614, 0.071):
    band("Ferrule", p + q @ (Z * z), 0.021, 0.021, 0.004, brass, q)

# Jeth's body swells asymmetrically around the ceramic. Sample intact black
# glaze patches, then seat an independent, branching fracture graph on it.
b.bone = "Breathing cauldron"
glaze = paint("Black tenmoku", folder / "march-concepts/jeth_bow.webp")
shader = glaze.node_tree.nodes.get("Principled BSDF")
shader.inputs["Metallic"].default_value = 0.34
shader.inputs["Roughness"].default_value = 0.428


def hull(a, h):
    contour = cos(h) * (
        1
        + 0.053 * sin(3 * a + 2 * h)
        + 0.025 * sin(6 * a - 3 * h)
        + 0.009 * cos(14 * a + 8 * h)
    )
    return pot + V(
        (
            0.31 * contour * sin(a) - 0.054 * sin(h),
            -0.282 * contour * cos(a),
            0.279 * sin(h) - 0.021 * sin(a) * cos(h),
        )
    )


cloth(
    "Black breathing vessel",
    lambda u, v: hull(tau * u, pi * (v - 0.5)),
    104,
    56,
    glaze,
    lambda u, v: (
        326 + 49 * sin(tau * u) * sin(pi * v),
        227 - 37 * sin(pi * (v - 0.5)),
    ),
)
gold = material("Gilded seam", (0.568, 0.294, 0.082))
gold.metallic = 0.67
gold.roughness = 0.34
clay = material("Exposed porcelain", (0.597, 0.42, 0.251))
# Irregular polygons follow the surface even on the downturned cheek.
for row in range(5):
    if not row:
        nodes = {}
        for r in range(6):
            for j in range(8):
                nodes[r, j] = (
                    -1.95 + 0.558 * j + 0.197 * (r % 2) + rng.uniform(-0.155, 0.155),
                    -1.093 + 0.432 * r + rng.uniform(-0.108, 0.108),
                )
    for col in range(7):
        for j in range(2):
            if not j and rng.random() < 0.32:
                continue
            a, h = nodes[row, col]
            c, k = nodes[row + j, col + 1 - j]
            thickness = rng.uniform(0.00052, 0.00157)
            if abs(a) < 0.94 and row in (2, 3):
                thickness *= 1.25
            seed = rng.random() * 19

            def crack(t):
                wobble = (
                    0.024 * sin(t * 17 + seed)
                    + 0.014 * cos(t * 43 - seed)
                    + 0.008 * sin(85 * t)
                ) * sin(t * pi)
                return hull(a + (c - a) * t + wobble, h + (k - h) * t + 0.86 * wobble)

            b.tube(
                "Glaze fault",
                crack,
                lambda t: thickness * (1 + 0.27 * sin(t * 33)),
                clay if seed < 2 else gold,
                19,
            )
            if row in (1, 2, 3):
                b.tube(
                    "Crackle",
                    lambda t: hull(a + 0.133 * t + 0.022 * sin(17 * t), h - 0.138 * t),
                    lambda t: 0.00095 * (1 - t),
                    brass,
                    7,
                )

# The socket is fused to the pot. Only the narrowing flue can pivot.
axis = Q(X, 0.448) @ Q(Y, 0.183)
spin(
    "Collar",
    socket,
    [(-0.022, 0.101), (0.043, 0.087), (0.068, 0.069), (0.08, 0.051)],
    iron,
    40,
    axis,
)
for z, r in ((0.043, 0.092), (0.065, 0.074)):
    band("Seal", socket + axis @ (z * Z), r, r, 0.004, brass, axis)
b.bone = "Spout"
profile(
    "Breathing spout",
    socket,
    [
        (0.028, 0.063, 0.063, 0),
        (0.082, 0.052, 0.052, 0),
        (0.153, 0.033, 0.033, 0),
        (0.224, 0.028, 0.028, 0),
        (0.26, 0.035, 0.035, 0),
        (0.266, 0.033, 0.033, 0),
        (0.266, 0.026, 0.026, 0),
        (0.199, 0.022, 0.022, 0),
        (0.123, 0.029, 0.029, 0),
    ],
    glaze,
    lambda u, v: (339 + 18 * sin(tau * u), 242 - 57 * v),
    38,
    axis,
)
spin("Chimney shadow", socket, [(0.187, 0), (0.187, 0.026)], ink, 36, axis)
for z, r in ((0.086, 0.052), (0.239, 0.032), (0.263, 0.036)):
    band("Flue band", socket + axis @ (z * Z), r, r, 0.0045, brass, axis)
for i in range(6):
    a = i * tau / 6
    p = socket + axis @ V((0.061 * sin(a), 0.061 * cos(a), 0.063))
    globe("Rivet", p, (0.009, 0.009, 0.009), brass, 10)

# Restore the portrait in its own eye-line basis. Both depth and roll are
# large in this study because the tender looks up through a veil of steam.
b.bone = "Smoking throat"
profile(
    "Throat",
    V((-0.036, 0, 0)),
    [
        (1.441, 0.14, 0.131, 0),
        (1.513, 0.134, 0.126, -0.009),
        (1.565, 0.103, 0.098, -0.009),
        (1.612, 0.087, 0.081, -0.012),
        (1.681, 0.096, 0.094, -0.013),
        (1.735, 0.083, 0.078, -0.018),
    ],
    front,
    lambda u, v: (311 + 7 * sin(tau * u), 79 - 22 * v),
)
for s in (-1, 1):
    b.tube(
        "Neck tendon",
        lambda t: V(
            (-0.032 + s * (0.049 + 0.021 * t), -0.085 + 0.06 * t, 1.534 + 0.142 * t)
        ),
        lambda t: 0.004 + 0.003 * sin(pi * t),
        flesh,
        19,
    )

    def collar(u, v):
        a = s * pi * (u if s > 0 else 1 - u)
        return V(
            (
                -0.036 + (0.15 - 0.022 * v) * sin(a),
                -(0.15 - 0.024 * v) * cos(a),
                1.467
                + 0.057 * v
                + (0.049 + 0.028 * v) * (1 - cos(a))
                + 0.006 * sin(21 * a + v),
            )
        )

    cloth(
        "Folded linen",
        collar,
        48,
        9,
        back,
        lambda u, v: (310 + 26 * sin(4 * u), 176 - 36 * v),
    )
    b.tube("Pleat", lambda t: collar(t, 0.967), lambda t: 0.005, hemp, 42)
b.bone = "Head"
with bpy.data.libraries.load(str(folder / "alma_tern.blend")) as (src, dst):
    dst.objects = ["Measured portrait facial musculature"]
template = dst.objects[0]
faces = [tuple(f.vertices) for f in template.data.polygons if max(f.vertices) < 468]
bpy.data.objects.remove(template, do_unlink=True)
lm = [
    V(p)
    for p in json.loads(
        (folder / "march-source-final/jeth_bow/face-landmarks.json").read_text()
    )[:468]
]
center = (lm[33] + lm[263]) * 0.5
right = (lm[263] - lm[33]).normalized()
forward = right.cross(center - lm[152]).normalized()
up = forward.cross(right)
turn = Q(X, -0.242) @ Q(Z, 0.075)


def local(x, y, z):
    return pivot + turn @ V((x, y, z))


def point(p):
    d = (p - center) * 1.932
    return local(d.dot(right), -0.089 - d.dot(forward), 0.017 + d.dot(up))


vs = list(map(point, lm))
mesh = bpy.data.meshes.new("Measured tender")
mesh.from_pydata(vs, [], faces)
mesh.materials.append(front)
face = bpy.data.objects.new("Jeth", mesh)
bpy.context.collection.objects.link(face)
face.parent = rig
face.vertex_groups.new(name="Head").add(list(range(468)), 1, "REPLACE")
face.modifiers.new("Portrait", "ARMATURE").object = rig
for f in mesh.polygons:
    f.use_smooth = True
uv(face, lambda i: (lm[i].x, 1 - lm[i].y))
# The upward glance in the concept leaves the inner lid almost flush
# with the cheek. Bring both corneas proud of the fitted surface.
for i in (33, 133, 263, 362):
    mesh.vertices[i].co -= turn @ (Y * (0.006 if i in (33, 133) else 0.0032))
b.eyes(mesh, gaze=0.48, opening=0.0045)
rim = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]


def temple(u, v):
    a = (u - 0.5) * pi
    p = vs[rim[round(u * 14)]]
    return p.lerp(local(0.088 * sin(a), 0.021, 0.011 + 0.084 * cos(a)), v) + turn @ V(
        (0.005 * sin(a), -0.008, 0.012 * cos(a))
    ) * sin(v * pi)


def brow_color(u, v):
    a = lm[rim[round(14 * u)]]
    return (a.x * 627 * (1 - v) + (276 + 7 * u) * v, a.y * 627 * (1 - v) + 21 * v)


cloth("Continuous forehead", temple, 14, 11, front, brow_color)

beard = material("Pepper beard", (0.076, 0.04, 0.026))
gray = material("Strands of silver", (0.211, 0.149, 0.099))
lip = material("Wind burn", (0.219, 0.092, 0.059))
for i, j in ((33, 133), (362, 263)):
    a, c = vs[i], vs[j]

    def brow(t):
        return a.lerp(c, t) + turn @ V(
            (0, -0.013 - 0.002 * sin(pi * t), 0.009 + 0.009 * sin(pi * t))
        )

    b.tube("Brow", brow, lambda t: 0.0007 + 0.0032 * sin(pi * t), beard, 19)
    for k in range(5):
        b.tube(
            "Tuft",
            lambda t: brow(0.11 + 0.15 * k + 0.125 * t) - Y * 0.003 + Z * 0.003 * t,
            lambda t: 0.00054 * (1 - t),
            gray,
            6,
        )
    b.tube(
        "Lid crease",
        lambda t: a.lerp(c, t)
        + turn @ V((0, -0.006 - 0.003 * sin(pi * t), -0.01 * sin(pi * t))),
        lambda t: 0.0014 * sin(pi * t),
        lip,
        20,
    )
globe(
    "Mouth shadow",
    (vs[13] + vs[14]) * 0.5 + 0.002 * Y,
    (0.019, 0.003, 0.004),
    ink,
    20,
    turn,
)
for s in (-1, 1):
    globe(
        "Nostril",
        vs[2] + turn @ V((0.008 * s, -0.003, 0.002)),
        (0.0041, 0.002, 0.0023),
        ink,
        16,
        turn,
    )
profile(
    "Crown",
    pivot,
    [
        (-0.102, 0.06, 0.058, 0.008),
        (-0.066, 0.089, 0.076, 0.012),
        (-0.021, 0.09, 0.083, 0.012),
        (0.025, 0.089, 0.079, 0.006),
        (0.059, 0.072, 0.069, 0.009),
        (0.078, 0.054, 0.051, 0.008),
        (0.09, 0.029, 0.033, 0.008),
        (0.094, 0, 0, 0.006),
    ],
    front,
    lambda u, v: (277 + 7 * sin(6 * u), 47 - 29 * v),
    42,
    turn,
)
jaw = [
    127,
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
    356,
]


def jowl(u, v):
    p = vs[jaw[round(u * 22)]]
    a = (u - 0.5) * pi
    end = local(0.082 * sin(a), 0.028 - 0.037 * cos(a), -0.089 + 0.061 * abs(sin(a)))
    return p.lerp(end, v) - Z * (0.014 * sin(pi * v))


cloth(
    "Lower cheek", jowl, 22, 9, front, lambda u, v: (296 + 7 * sin(4 * u), 48 + 14 * v)
)
for i in range(95):
    root = jowl(0.105 + 0.79 * rng.random(), rng.uniform(0, 0.24))
    b.tube(
        "Stubble",
        lambda t: root + V((0.002 * sin(pi * t), -0.003 * t, -0.006 * t)),
        lambda t: 0.0014 * (1 - t),
        beard if i % 4 else gray,
        5,
    )
for s in (-1, 1):
    p = local(s * 0.086, -0.005, -0.024)
    globe("Ear", p, (0.019, 0.023, 0.034), flesh)
    globe("Concha", p + V((0.011 * s, -0.01, 0)), (0.009, 0.014, 0.019), lip)
    band(
        "Helix",
        p + V((0.014 * s, -0.012, 0)),
        0.026,
        0.016,
        0.004,
        flesh,
        Q(Z, -s * 0.66) @ Q(Y, pi / 2),
    )
# Keep the crown bare, while the side locks kink and spring up behind it.
for i in range(95):
    a = 1.354 + 3.575 * i / 95
    h = rng.uniform(0.021, 0.086)
    l = rng.uniform(0.085, 0.154)
    r = rng.uniform(0.074, 0.098)

    def curl(t):
        v = a + 0.091 * sin(15 * t + i) + 0.018 * sin(26 * t - i)
        radius = r + 0.018 * sin(pi * t) + 0.01 * cos(19 * t + i) - 0.019 * (1 - t) ** 6
        return local(
            radius * sin(v),
            -radius * cos(v) + 0.026 * t,
            h - l * t + 0.009 * sin(17 * t + i),
        )

    b.tube(
        "Ringlet",
        curl,
        lambda t: (0.0039 if i % 4 else 0.0016) * (1 - t**3) + 0.0007,
        beard if i % 4 else gray,
        23,
    )

# Twelve translucent, crumpled envelopes open as they leave the flue.
# Their flattened ends and diminishing diameter dissolve into new puffs.
# A periodic alpha field keeps the turbulent edges soft on the exported
# GLB while allowing full 3D rotation around the plume.
v, u = np.mgrid[0:128, 0:128] / 127
swirl = np.sin(18 * v + 4 * np.cos(2 * tau * u))
noise = np.zeros_like(u)
for j in (1, 2, 4, 8, 16):
    noise += np.cos(tau * u * j + swirl) * np.sin(5 * j * v + 2 * swirl) / j**0.52
alpha = np.clip((0.198 + 0.111 * noise) * np.sin(pi * v) ** 1.36, 0, 0.355)
rgba = np.ones((128, 128, 4), dtype=np.float32)
rgba[:, :, 3] = alpha
pattern = bpy.data.images.new("Condensation", 128, 128, alpha=True)
pattern.pixels.foreach_set(rgba.ravel())
pattern.file_format = "PNG"
pattern.pack()
mat = material("Vapour", (0.663, 0.576, 0.491))
mat.use_nodes = True
mat.surface_render_method = "BLENDED"
tree = mat.node_tree
shader = tree.nodes.get("Principled BSDF")
shader.inputs["Specular IOR Level"].default_value = 0.024
shader.inputs["Roughness"].default_value = 0.984
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pattern
tree.links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])
mist = mat
for i in range(12):
    b.bone = f"Steam.{i}"

    def cloud(u, v):
        a = tau * u
        r = sin(pi * v) * (
            0.048
            + 0.006 * sin(4 * a + 9 * v)
            + 0.004 * cos(17 * v + i)
            + 0.006 * sin(2 * a + 11 * v + i)
        )
        return socket + V(
            (
                r * sin(a) + 0.017 * sin(6 * v + i),
                r * cos(a) + 0.015 * cos(8 * v + i),
                0.194 * (v - 0.5),
            )
        )

    obj = b.grid("Steam", cloud, 17, 14, mist)
    uv(obj, lambda j: ((j % 18) / 17, (j // 18) / 14))
finish(body, rig, None)

counts = dict(Idle=100, Move=34, Attack=62, Hit=18, Victory=68, Yield=50)


def pose(name, t, p, key, beat):
    breath = sin(p) if name == "Idle" else 0
    step = sin(p) if name == "Move" else 0
    inhale = beat("Attack", 0, 0.29, 0.363, 0.556)
    vent = beat("Attack", 0.351, 0.547, 0.626, 0.883)
    rattle = beat("Attack", 0.513, 0.592, 0.664, 0.839) * sin(6 * p)
    recover = beat("Attack", 0.675, 0.842, 0.9, 1)
    blow = beat("Hit", 0, 0.202, 0.29, 0.768)
    after = beat("Hit", 0.206, 0.489, 0.562, 1)
    offer = beat("Victory", 0.043, 0.402, 0.607, 0.923)
    wait = beat("Victory", 0.375, 0.783)
    glance = beat("Yield", 0, 0.25, 0.314, 0.558)
    wilt = beat("Yield", 0.21, 0.779)
    settle = beat("Yield", 0.54, 0.841)
    pitch = (
        0.016 * breath
        + 0.026 * step**2
        - 0.174 * inhale
        + 0.471 * vent
        - 0.081 * recover
        - 0.164 * blow
        + 0.14 * after
        - 0.083 * offer
        + 0.135 * wait
        + 0.277 * wilt
    )
    roll = (
        0.038 * step
        - 0.067 * inhale
        + 0.087 * blow
        - 0.087 * after
        + 0.057 * offer
        + 0.076 * wilt
    )
    twist = (
        0.047 * step
        - 0.098 * inhale
        + 0.043 * vent
        + 0.194 * blow
        - 0.178 * offer
        + 0.147 * glance
    )
    chest = Q(X, pitch) @ Q(Y, roll) @ Q(Z, twist)
    shift = Z * (
        0.008 * breath - 0.026 * step**2 - 0.051 * vent - 0.014 * blow - 0.073 * wilt
    )
    key("Body", chest, shift)
    key(
        "Smoking throat",
        Q(
            X,
            -0.057 * breath
            - 0.199 * inhale
            - 0.125 * vent
            + 0.189 * recover
            - 0.163 * blow
            + 0.31 * wilt,
        )
        @ Q(Z, 0.089 * step - 0.087 * offer + 0.27 * glance),
    )
    key(
        "Head",
        Q(
            X,
            -0.051 * breath
            - 0.155 * inhale
            + 0.105 * vent
            - 0.181 * blow
            + 0.142 * after
            - 0.218 * offer
            + 0.196 * wait
            + 0.099 * settle
            + 0.053 * step,
        )
        @ Q(
            Z,
            0.184 * breath
            + 0.33 * after
            - 0.57 * offer
            + 0.294 * wait
            + 0.218 * glance,
        )
        @ Q(Y, -0.149 * inhale + 0.119 * wilt + 0.051 * rattle),
    )
    potq = Q(
        X,
        -0.047 * breath
        - 0.071 * inhale
        + 0.284 * vent
        + 0.041 * rattle
        - 0.141 * blow
        + 0.102 * wait
        + 0.17 * wilt,
    )
    draw = -Y * (
        0.022 * breath
        + 0.052 * inhale
        - 0.01 * vent
        - 0.017 * blow
        + 0.014 * offer
        - 0.018 * settle
    )
    key("Breathing cauldron", potq, draw)
    flue = Q(
        X,
        -0.061 * breath
        - 0.106 * inhale
        + 0.296 * vent
        + 0.084 * rattle
        - 0.187 * blow
        + 0.216 * after
        - 0.127 * offer
        + 0.271 * wilt,
    ) @ Q(Y, -0.189 * vent + 0.136 * step - 0.083 * wait)
    key("Spout", flue)
    for s, k in [(-1, "left"), (1, "right")]:
        key(
            "Stove " + k,
            Q(),
            Y * (s * 0.149 * step)
            + Z * (0.081 * max(0, s * cos(p)) ** 2 if name == "Move" else 0),
        )
        key(
            "Apron." + k,
            Q(X, -pitch * 0.92 - 0.21 * s * step + 0.07 * after - 0.093 * recover)
            @ Q(Y, -s * (0.046 * vent + 0.083 * blow + 0.043 * offer + 0.073 * wilt)),
        )
    key(
        "Measure ring",
        Q(
            X,
            -pitch
            - 0.24 * inhale
            + 0.58 * vent
            - 0.343 * recover
            + 0.239 * blow
            + 0.12 * step
            + 0.116 * wilt,
        )
        @ Q(Y, 0.128 * step + 0.183 * after - 0.273 * offer),
    )
    for i in range(2):
        key(
            f"Cup.{i}",
            Q(
                Y,
                (-1) ** i
                * (
                    0.078 * breath
                    + 0.119 * step
                    + 0.179 * inhale
                    + 0.216 * rattle
                    + 0.142 * blow
                    + 0.154 * offer
                    + 0.067 * settle
                ),
            )
            @ Q(X, 0.159 * after - 0.24 * vent + 0.251 * recover + 0.176 * wait),
        )
    # While the right arm steadies the crock, the other arm lifts a long
    # handled cup. Counterturn at the wrist under its suspended weight.
    left = Q(
        X,
        -0.181 * step
        - 0.628 * inhale
        - 0.436 * vent
        - 0.331 * blow
        - 0.964 * offer
        - 0.31 * wilt,
    ) @ Q(
        Y, 0.292 * inhale + 0.734 * vent + 0.269 * after + 0.286 * offer + 0.267 * wilt
    )
    elbow = Q(
        X,
        -0.52 * inhale
        - 0.274 * vent
        - 0.331 * blow
        - 0.59 * offer
        - 0.326 * wilt
        - 0.08 * breath
        - 0.101 * step,
    )
    key("Boiler sleeve-1.proximal", left)
    key("Boiler sleeve-1.distal")
    key("Kettle hand-1.proximal", elbow)
    swing = (
        0.316 * step
        + 1.12 * inhale
        - 0.779 * vent
        + 0.394 * recover
        + 0.581 * blow
        - 0.361 * after
        + 1.413 * offer
        - 0.237 * wait
        + 0.703 * wilt
    )
    key(
        "Kettle hand-1.distal",
        (chest @ left @ elbow).inverted()
        @ Q(Y, 0.223 * vent + 0.186 * blow + 0.28 * offer + 0.228 * wilt)
        @ Q(X, swing),
    )
    key("Ladle")
    key(
        "Boiler sleeve1.proximal",
        Q(
            X,
            -0.071 * breath
            - 0.184 * inhale
            - 0.263 * vent
            + 0.21 * blow
            - 0.031 * step
            + 0.33 * wait
            + 0.376 * settle,
        )
        @ Q(
            Y,
            -0.131 * inhale - 0.285 * vent - 0.27 * blow - 0.16 * offer - 0.218 * wilt,
        ),
    )
    key("Boiler sleeve1.distal")
    key(
        "Kettle hand1.proximal",
        Q(
            X,
            0.023 * breath
            - 0.196 * vent
            - 0.145 * after
            - 0.244 * offer
            + 0.429 * wilt,
        ),
    )
    key(
        "Kettle hand1.distal",
        Q(
            Z,
            -0.051 * breath
            - 0.106 * inhale
            + 0.333 * vent
            - 0.208 * blow
            + 0.382 * wait
            - 0.173 * glance,
        )
        @ Q(Y, -0.138 * step + 0.211 * settle),
    )
    # Work out the nozzle pose in world space. Each puff rises at its own
    # speed and the venting plume rolls over as its velocity falls away.
    bodypivot = V((0, 0, 0.853))
    potpivot = V((0.012, -0.111, 1.038))
    nozzle = (
        bodypivot
        + shift
        + chest @ (potpivot - bodypivot + draw + potq @ (socket - potpivot))
    )
    axisq = chest @ potq @ flue @ axis
    nozzle += axisq @ (Z * 0.267)
    jet = beat("Attack", 0.407, 0.581, 0.641, 0.781)
    for i in range(12):
        k = f"Steam.{i}"
        u = (t * (3 if name == "Idle" else 2) + i / 12) % 1
        phase = i * 0.941 + 6 * u
        duration = 0.331 * u
        motion = axisq @ (Z * duration * (1 - u * 0.84)) + Z * (0.226 * u * u)
        motion += (
            V((0.026 * sin(phase), 0.022 * cos(phase), 0.018 * sin(3 * phase))) * u
        )
        puff = (
            sin(pi * u) ** 0.72
            * (0.59 + 0.519 * u)
            * (
                0.653
                + 0.346 * breath
                - 0.531 * inhale
                + 0.213 * blow
                + 0.229 * offer
                - 0.611 * settle
            )
        )
        if jet:
            h = (i + 0.48) / 12
            flow = axisq @ (Z * h * 0.918) + V(
                (0.111 * h * sin(phase), 0, 0.125 * h * h + 0.049 * h * cos(phase))
            )
            motion = motion.lerp(flow, jet)
            puff = puff * (1 - jet) + jet * (1.12 + 2.9 * h**1.3)
        key(k, Q(Y, 0.512 * sin(phase)) @ Q(X, jet * 1.43), nozzle + motion - socket)
        control = rig.pose.bones[k]
        control.scale = V((1, 1, 1)) * max(0.0001, puff)
        control.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, counts.values(), pose)
