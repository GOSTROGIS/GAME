"""Gilt Lamprey · Iria Lens, Ablution.
blender -t 1 -b -P giltlamprey.py -- gilt-lamprey.glb /tmp/gilt_lamprey/model.glb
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

old = bpy.data.objects["Gilt Lamprey"]
assert len(old.data.vertices) == 7450
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Gilt Lamprey"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "Body":
        bones.remove(bone)
F = -Y
rng = random.Random(8197)
rf = rng.uniform
sides = (-1, 1)
root = V((-0.294, 0.681, 0.195))
bones["Body"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.15
# Parallel transport down the S bend avoids flipping the fins as she coils.
line = [
    V(p)
    for p in [
        (-0.28, -0.511, 0.131),
        (0.127, -0.431, 0.094),
        (0.536, -0.447, 0.108),
        (0.892, -0.224, 0.141),
        (1.016, 0.111, 0.174),
        (0.829, 0.493, 0.181),
        (0.532, 0.647, 0.19),
        (0.103, 0.677, 0.193),
        tuple(root),
        (-0.726, 0.531, 0.231),
        (-0.964, 0.193, 0.408),
        (-0.937, -0.193, 0.623),
        (-0.692, -0.361, 0.923),
        (-0.327, -0.318, 1.129),
        (-0.054, -0.244, 1.233),
        (0.176, -0.282, 1.381),
    ]
]


def radius(t):
    return h.smooth(
        [
            0.009,
            0.042,
            0.082,
            0.118,
            0.136,
            0.161,
            0.176,
            0.198,
            0.212,
            0.218,
            0.226,
            0.218,
            0.192,
            0.155,
            0.129,
            0.188,
        ],
        t,
    )


stride = 2
hip = stride * 8
tip = stride * 15
rest = [h.smooth(line, i / stride) for i in range(tip + 1)]


def tag(i):
    return f"Spine.{i}" if i < tip else "Head"


for i, p in enumerate(rest):
    joint(tag(i), p, rest[i + 1] if i < tip else p + F * 0.217, "Root")
head = rest[-1]
axis = (F - X * 0.181 - Z * 0.191).normalized()
R = Z.cross(axis).normalized()
U = axis.cross(R).normalized()


def P(x, y, z):
    return head + R * x + axis * y + U * z


def around(a):
    return R * cos(a) + U * sin(a)


mouth = P(0, 0.093, 0)
joint("Sucker", mouth, mouth + axis * 0.131, "Head")
for i in range(18):
    a = i * tau / 18
    p = mouth + around(a) * 0.166
    joint(f"Hook.{i}", p, p + axis * 0.113, "Sucker")
latch = P(0.702, -0.22, 0.008)
joint("Tether", latch, latch - Z * 0.145, "Head")
joint("Scallop", latch - Z * 0.311, latch - Z * 0.47, "Tether")
for s in sides:
    p = latch + R * 0.03 * s + axis * 0.053
    parent = "Head"
    for i in range(4):
        q = p + Z * (-0.135 * i)
        n = f"Linen{s}.{i}"
        joint(n, q, q - Z * 0.137, parent)
        parent = n
h.sculpt()
master = (
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/gilt_lamprey.webp"
)
h.front = feathers = paint("Mother of pearl", master)


def tex(x, y):
    return x / 887, 1 - y / 887


def layer(title, r=0.669, m=0.0):
    mat = feathers.copy()
    mat.name = title
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = r
    node.inputs["Metallic"].default_value = m
    return mat


def pbr(title, color, r=0.66, m=0):
    a = material(title, color)
    a.roughness = r
    a.metallic = m
    return a


hide = layer("Wet hide", 0.322, 0.052)
fin = layer("Nacre fin", 0.371, 0.083)
vessel = layer("Hammered chalice", 0.37, 0.673)
cusp = pbr("Conch enamel", (0.526, 0.321, 0.176), 0.281, 0.089)
lip = layer("Rosette", 0.287)
band = layer("Sanctuary linen", 0.84)
shell = layer("Pilgrim shell", 0.459)
rust = pbr("Old solder", (0.109, 0.055, 0.017), 0.438, 0.655)
gold = pbr("Gilded edge", (0.518, 0.271, 0.076), 0.276, 0.779)
shine = pbr("Gold pool", (0.692, 0.479, 0.222), 0.263, 0.692)
dark = pbr("Cavity", (0.022, 0.006, 0.004))
inside = pbr("Aubergine", (0.069, 0.018, 0.014), 0.281)
fold = pbr("Wet folds", (0.173, 0.059, 0.036), 0.261)
wet = pbr("Capillary", (0.268, 0.112, 0.076), 0.249)
scar = pbr("Seal pits", (0.091, 0.031, 0.017))
scarline = pbr("Seal rays", (0.391, 0.221, 0.157))
nacre = pbr("Pearl ridge", (0.474, 0.36, 0.246), 0.329, 0.209)
floss = pbr("Floss", (0.284, 0.218, 0.163))
red = pbr("Vermilion cross", (0.204, 0.037, 0.023))
fac = group("Head")
oral = group("Sucker")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def weight(t):
    t = max(0, min(t * stride, tip))
    i = min(tip - 1, int(t))
    return mix(tag(i), tag(i + 1), t - i)


def tangent(t):
    return (
        h.smooth(line, min(t + 0.005, 15)) - h.smooth(line, max(t - 0.005, 0))
    ).normalized()


frames = []
for i in range(241):
    t = i / 16
    d = tangent(t)
    if i == 0:
        up = Z
    else:
        up = prev.rotation_difference(d) @ up
    right = up.cross(d).normalized()
    up = d.cross(right).normalized()
    frames.append(up)
    prev = d


def normal(t, a):
    d = tangent(t)
    up = h.smooth(frames, 16 * t)
    return up * cos(a) + d.cross(up) * sin(a)


def body(t, a, extra=0):
    q = h.smooth(line, t)
    r = radius(t)
    w = (
        0.018 * sin(29 * t + 1.33 * cos(5 * a))
        + 0.011 * sin(71 * t - 8 * a)
        + 0.009 * sin(16 * a + 23 * t)
    )
    return q + normal(t, a) * (r * (1 + w) + extra)


def sleeve(u, v):
    t = u * 15
    a = tau * v
    return (
        body(t, a),
        weight(t),
        tex(
            229 + 42 * cos(a) + 39 * sin(0.953 * t),
            440 + 75 * cos(t * 1.214) + 18 * sin(a),
        ),
    )


grid(281, 37, sleeve, hide)
# Gold traces the joins between opaline plates, splitting and mending
# around each of the seven little seals along the outer bend.
for i in range(8):
    a = i * tau / 8
    for j in range(8):
        k = j * 1.772 + 0.641

        def seam(t):
            u = k + 1.811 * t
            b = (
                a
                + 0.204 * sin(2 * u)
                + 0.137 * sin(9 * u + i)
                + 0.019 * sin(54 * u)
                + 0.104 * sin(7 * a + 3 * u)
            )
            return body(u, b, 0.0017)

        tube(
            seam,
            rf(0.0012, 0.0027),
            lambda t: weight(k + 1.811 * t),
            gold if j % 3 else rust,
            39,
            4,
        )
        if (i + j) % 3 == 0:
            continue

        def branch(t):
            u = k + 0.851 + 0.546 * t
            b = (
                a
                + 0.204 * sin(2 * u)
                + 0.137 * sin(9 * u + i)
                + 0.019 * sin(54 * u)
                + 0.104 * sin(7 * a + 3 * u)
                + 0.748 * t
            )
            return body(u, b, 0.0016)

        tube(branch, 0.00197, lambda t: weight(k + 0.851 + 0.546 * t), gold, 17, 4)
for i in range(7):
    t = 9.96 + 0.526 * i
    d = tangent(t)
    n0 = (F - X * 0.419 + Z * 0.237).normalized()
    n = (n0 - d * n0.dot(d)).normalized()
    v = d.cross(n)
    q = h.smooth(line, t) + n * radius(t)
    w = weight(t)
    r = 0.053 + 0.004 * sin(i)
    oval(q, d * r, v * r, n * 0.014, scar, w, 23, 10)
    ring(q, d * r, v * r, 0.0064, w, wet)
    ring(q + n * 0.008, d * r * 0.916, v * r * 0.916, 0.0031, w, scarline)
    for j in range(8):
        b = tau * j / 8
        k = d * sin(b) + v * cos(b)
        oval(
            q + n * 0.013 + k * r * 0.546,
            k * r * 0.382,
            n.cross(k) * 0.0038,
            n * 0.003,
            scarline,
            w,
            8,
            4,
        )
    bead(q + n * 0.011, 0.011, w, dark)
    tube(
        lambda a: body(t + 0.083 * sin(a * tau * 2), a * tau, 0.0012),
        0.0022,
        w,
        wet,
        38,
        4,
    )
# Folding dorsal and ventral finlets, each ribbed and scalloped like torn
# gold leaf. The lower edge is kept clear of the ground contact strip.
for start, end, a, size in [
    (0.031, 4.221, 0.24, 0.201),
    (3.976, 7.381, 0.006, 0.193),
    (7.431, 9.256, 0.08, 0.076),
    (9.412, 12.361, 1.676, 0.242),
    (12.293, 14.73, 1.714, 0.156),
    (0.21, 4.172, 1.46, 0.162),
    (3.862, 6.893, -1.14, 0.136),
    (0.317, 3.767, -1.549, 0.129),
]:
    count = 4 if end - start > 2.7 else 3

    def sail(t, v):
        u = start + (end - start) * t
        l = (
            size
            * (0.071 + sin(pi * t) ** 0.577)
            * (0.663 + 0.337 * abs(sin(count * pi * t)) ** 0.372)
        )
        p = body(u, a + v * 0.214 * sin(11 * t), -0.018 + v * l)
        p -= tangent(u) * size * 0.799 * v * v
        p += normal(u, a + pi / 2) * (
            0.012 * sin(55 * t) * v + 0.053 * sin(11 * t) * v * v
        )
        return (
            p,
            weight(u),
            tex(422 + 74 * sin(5 * t) + 18 * v, 537 + 29 * v - 12 * cos(t * 5)),
        )

    grid(81, 9, sail, fin)
    for v in (0.22, 1):
        tube(
            lambda t: sail(t, v)[0],
            0.0046 if v == 1 else 0.0026,
            lambda t: sail(t, v)[1],
            gold,
            78,
            5,
        )
    for j in range(14):
        t = 0.031 + j * 0.071
        tube(
            lambda v: sail(t, v)[0],
            0.0027,
            sail(t, 0)[1],
            nacre if j % 4 else gold,
            8,
            4,
        )
# The cup sits inverted behind the sucker. Its back is open at the rim,
# with an inner wall, foot, flared lip and the seven old seals chased in relief.
section = [
    (0.169, 0.0001),
    (0.126, 0.196),
    (0.053, 0.287),
    (0.038, 0.411),
    (0.022, 0.453),
    (-0.046, 0.449),
    (-0.119, 0.408),
    (-0.449, 0.437),
    (-0.642, 0.462),
    (-0.714, 0.478),
    (-0.736, 0.463),
    (-0.719, 0.448),
    (-0.639, 0.431),
    (-0.269, 0.397),
    (-0.114, 0.346),
    (-0.101, 0.01),
]


def metalwall(t, v):
    y, r = profile(section, t)
    a = tau * v
    q = head + axis * y + around(a) * (r * (1 + 0.006 * cos(a * 13 + 21 * t)))
    return q, fac, tex(579 + 68 * sin(a * 2) - 83 * y, 73 + 39 * y + 26 * cos(4 * a))


grid(87, 68, metalwall, vessel)
oval(head - axis * 0.094, R * 0.362, U * 0.362, axis * 0.041, rust, fac, 45, 11)
for z, r, th, m in [
    (0.042, 0.443, 0.019, gold),
    (0.051, 0.412, 0.007, shine),
    (-0.032, 0.45, 0.008, rust),
    (-0.097, 0.422, 0.009, gold),
    (-0.124, 0.415, 0.006, shine),
    (-0.655, 0.467, 0.01, rust),
    (-0.681, 0.474, 0.008, shine),
    (-0.715, 0.477, 0.019, gold),
    (-0.715, 0.45, 0.008, shine),
    (-0.143, 0.41, 0.005, rust),
]:
    ring(head + axis * z, R * r, U * r, th, fac, m, 64, 7)
for i in range(21):
    a = tau * i / 21
    v = around(a)
    k = around(a + pi / 2)
    arc(
        [
            P(0, 0.123, 0) + v * 0.195,
            P(0, 0.089, 0) + v * 0.264,
            P(0, 0.061, 0) + v * 0.311,
            P(0, 0.041, 0) + v * 0.402,
        ],
        0.0044,
        fac,
        gold,
    )
    bead(P(0, 0.054, 0) + v * 0.389, 0.009, fac, shine)
    for j in range(2):
        ring(
            P(0, -0.392, 0) + v * 0.432,
            axis * 0.194,
            k * (0.059 + 0.003 * j) + axis * 0.133 * (-1) ** j,
            0.0036,
            fac,
            rust,
        )
    bead(P(0, -0.645, 0) + v * 0.457, 0.012, fac, shine)
    if i % 3:
        continue
    q = P(0, -0.406, 0) + v * 0.442
    oval(q, axis * 0.087, k * 0.067, v * 0.016, rust, fac, 21, 8)
    ring(q + v * 0.012, axis * 0.082, k * 0.065, 0.0052, fac, gold)
    for j in range(7):
        b = j * tau / 7
        d = k * cos(b) + axis * sin(b)
        oval(
            q + d * 0.043 + v * 0.016,
            d * 0.027,
            d.cross(v) * 0.012,
            v * 0.007,
            gold,
            fac,
            9,
            5,
        )
    bead(q + v * 0.021, 0.021, fac, nacre)
# A single side handle, asymmetric as in the painting. The lower curve
# carries the shell, brass chain, tassel and the ragged red cross.
handle = [
    P(0.396, -0.082, 0),
    P(0.591, -0.076, 0.009),
    latch,
    P(0.732, -0.472, 0.019),
    P(0.611, -0.642, 0.026),
    P(0.415, -0.621, 0.032),
]
arc(handle, lambda t: 0.043 + 0.008 * cos(4 * pi * t), fac, vessel, 49, 12)
for j in range(3):
    a = j * tau / 3
    arc(
        [p + U * 0.046 * cos(a) + R * 0.026 * sin(a) for p in handle],
        0.0049,
        fac,
        gold,
        44,
        5,
    )
for p in [handle[0], handle[-1]]:
    oval(p, R * 0.069, axis * 0.085, U * 0.093, rust, fac)
    ring(p + R * 0.048, U * 0.072, axis * 0.068, 0.0083, fac, gold)
for j in range(8):
    a = tau * j / 8
    ring(
        latch + (axis * 0.023 + R * 0.012) * cos(a) + Z * 0.021 * sin(a),
        U * 0.073,
        R * 0.069,
        0.007,
        fac,
        floss,
        21,
        5,
    )


# Mouth. The funnel descends behind two ranks of recurved teeth. Each
# socket folds around its hook as the throat pushes through the cup.
def funnel(t, v):
    y, r = profile(
        [
            (-0.037, 0.001),
            (0.011, 0.053),
            (0.044, 0.091),
            (0.097, 0.153),
            (0.151, 0.203),
            (0.147, 0.237),
            (0.108, 0.251),
            (0.046, 0.264),
        ],
        t,
    )
    a = tau * v
    return (
        head + axis * y + around(a) * r * (1 + 0.017 * cos(18 * a)),
        oral,
        tex(497 + 56 * cos(a), 246 + 31 * sin(a)),
    )


grid(48, 74, funnel, lip)
oval(P(0, 0.038, 0), R * 0.093, U * 0.093, axis * 0.034, dark, oral, 28, 14)
for i in range(18):
    a = tau * i / 18
    n = around(a)
    v = around(a + pi / 2)
    w = group(f"Hook.{i}")
    oval(P(0, 0.139, 0) + n * 0.208, n * 0.032, v * 0.041, axis * 0.041, fold, oral)
    ring(P(0, 0.153, 0) + n * 0.204, n * 0.03, v * 0.038, 0.0034, oral, wet, 16, 5)
    arc(
        [
            P(0, 0.072, 0) + n * 0.145,
            P(0, 0.151, 0) + n * 0.185,
            P(0, 0.197, 0) + n * 0.181,
        ],
        lambda t: 0.042 - 0.017 * t,
        w,
        lip,
        11,
        9,
    )
    for j in range(2):
        p = mouth + n * (0.18 - 0.058 * j) + axis * (0.067 - 0.071 * j)
        hgt = rf(0.128, 0.164) - 0.049 * j
        reach = rf(0.064, 0.093) - 0.029 * j

        def tooth(t):
            return (
                p
                + axis * hgt * t
                - n * reach * t**2.32
                + v * (0.009 * sin(t * pi) + 0.014 * j)
            )

        tube(
            tooth,
            lambda t: (0.027 - 0.008 * j) * (1 - 0.989 * t**1.493),
            w if j == 0 else oral,
            cusp,
            19,
            10,
            lambda t, v: tex(479 + 13 * t + 5 * cos(tau * v), 234 + 14 * sin(tau * v)),
        )
        tube(
            lambda t: tooth(t) + v * (0.026 - 0.008 * j) * (1 - t**1.493),
            lambda t: 0.0027 * (1 - t),
            w if j == 0 else oral,
            nacre,
            11,
            4,
        )
    for j in range(3):
        k = around(a + 0.172 + 0.039 * j)
        arc(
            [
                head + k * 0.204 + axis * 0.129,
                head + k * 0.227 + axis * 0.158,
                head + k * 0.244 + axis * 0.124,
            ],
            0.004,
            oral,
            wet,
        )
for i in range(7):
    q = latch - Z * (0.021 + 0.045 * i) + axis * 0.039
    ring(
        q,
        Z * 0.029,
        (R if i % 2 else axis) * 0.021,
        0.0061,
        group("Tether"),
        gold,
        17,
        6,
    )
anchor = latch - Z * 0.311 + axis * 0.039
charm = group("Scallop")


def fan(t, v):
    a = 1.763 * (v - 0.5)
    out = 0.231 * t * (0.965 + 0.035 * cos(v * 20 * pi))
    p = (
        anchor
        + (R * sin(a) - Z * cos(a)) * out
        + axis * t * (0.021 + 0.049 * sin(pi * t) + 0.008 * cos(v * 20 * pi))
    )
    return p, charm, tex(773 + 31 * t * sin(a), 376 + 47 * t * cos(a))


grid(28, 61, fan, shell)
for j in range(11):
    tube(lambda t: fan(t, j / 10)[0], 0.0044, charm, nacre, 13, 4)
tube(lambda v: fan(1, v)[0], 0.0042, charm, shine, 54, 4)
bead(anchor, 0.029, charm, gold)
for s in sides:

    def fabric(t, v):
        i = max(0, min(2, int(t * 4 - 0.5)))
        a = v * 2 - 1
        length = 0.536 + 0.05 * s + 0.046 * sin(26 * v) + 0.028 * sin(83 * v)
        p = (
            latch
            + axis * (0.026 - 0.087 * t + 0.023 * cos(v * 16 + 4 * t))
            + R * (s * (0.055 + 0.164 * t) + 0.101 * a + 0.031 * sin(t * 5) * s)
            - Z * length * t
        )
        w = mix(f"Linen{s}.{i}", f"Linen{s}.{i+1}", ease(t * 4 - i - 0.5))
        return p, w, tex(706 + 13 * a, 324 + 76 * t)

    grid(39, 43, fabric, band)
    for j in range(15):
        p, w, _ = fabric(1, j / 15)
        arc(
            [
                p,
                p - Z * 0.021 + X * 0.006,
                p - Z * rf(0.041, 0.107) + X * rf(-0.029, 0.029),
            ],
            rf(0.0008, 0.0019),
            w,
            floss,
            6,
            3,
        )
    for j in range(4):
        a = j * pi * 0.5

        def sign(t, v):
            d = 0.046 + 0.271 * t
            width = (v - 0.5) * (0.056 + 0.192 * t * t)
            p, w, _ = fabric(
                0.511 + 0.511 * (d * cos(a) - width * sin(a)),
                0.5 + d * sin(a) + width * cos(a),
            )
            return p + axis * 0.003, w, (0.5, 0.5)

        grid(11, 5, sign, red)
for q in h.verts:
    q.z = max(0.0004, q.z)
h.finish("Discharge seal of Iria Lens")
counts = {"Idle": 96, "Move": 42, "Attack": 82, "Hit": 22, "Victory": 76, "Yield": 64}


# Keep the hind bend on the paving. Follow the spine through a straightening
# arc, preserving link lengths all the way from the tail tip to the cup.
pivot = 9 * stride
lengths = [(b - a).length for a, b in zip(rest, rest[1:])]


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def attack(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    idle = name == "Idle"
    move = name == "Move"
    breathe = idle * sin(p)
    rove = beat("Idle", 0.123, 0.326, 0.433, 0.667)
    sip = beat("Idle", 0.264, 0.386, 0.484, 0.593) + beat(
        "Idle", 0.644, 0.769, 0.832, 0.917
    )
    wave = move * sin(p)
    buck = move * sin(p * 2)
    dip = attack(1, 12, 14, 26)
    wind = attack(10, 23, 26, 37)
    rush = attack(24, 41, 41, 74)
    splay = attack(19, 31, 37, 44)
    snap = attack(37, 41, 41, 46)
    catch = attack(41, 45, 48, 59)
    pull = attack(46, 56, 58, 68)
    release = attack(57, 67, 69, 81)
    hit = beat("Hit", 0, 0.141, 0.192, 0.518)
    settle = beat("Hit", 0.164, 0.435, 0.523, 0.996)
    tilt = beat("Victory", 0.013, 0.264, 0.727, 0.994)
    call = beat("Victory", 0.166, 0.31, 0.364, 0.512) + beat(
        "Victory", 0.433, 0.589, 0.643, 0.776
    )
    collapse = beat("Yield", 0.016, 0.614)
    restCup = beat("Yield", 0.387, 0.968)
    key("Root")
    base = rest[pivot] + V(
        (
            0.036 * wave + 0.081 * rush + 0.087 * hit - 0.046 * collapse,
            0.068 * wind
            - 0.543 * rush
            - 0.091 * pull
            + 0.041 * settle
            - 0.114 * collapse,
            0,
        )
    )
    # Roll the compression wave along the grounded length. Work from the
    # fulcrum backwards so no bend can stretch at full extension.
    tail = [base]
    for i in reversed(range(pivot)):
        u = (pivot - i) / pivot
        turn = (
            0.048 * idle * sin(p - 6 * u)
            + 0.299 * move * sin(2 * p - 8 * u)
            + 0.061 * wave
            + 0.081 * dip
            - 0.216 * wind * sin(7 * u)
            + 0.201 * rush * cos(6 * u)
            - 0.073 * pull
            + 0.176 * hit
            - 0.147 * settle
            + 0.137 * tilt * sin(p * 3 - 5 * u)
            - 0.284 * collapse * sin(3 * u)
            + 0.216 * restCup
        )
        tail.append(tail[-1] + Q(Z, turn) @ (rest[i] - rest[i + 1]))
    strike = [base] + [
        V(q)
        for q in [
            (-0.749, -0.432, 0.417),
            (-0.738, -0.814, 0.657),
            (-0.545, -1.089, 0.928),
            (-0.257, -1.396, 0.991),
            (-0.074, -1.632, 0.936),
            (0, -1.898, 0.911),
        ]
    ]
    fallen = [base] + [
        V(q)
        for q in [
            (-1.097, 0.214, 0.342),
            (-1.126, -0.249, 0.381),
            (-0.912, -0.581, 0.397),
            (-0.524, -0.694, 0.508),
            (-0.214, -0.742, 0.615),
            (0.052, -0.836, 0.651),
        ]
    ]
    chain = []
    for i in range(tip - pivot + 1):
        u = i / (tip - pivot)
        sinuous = move * sin(2 * p - 2.451 * u)
        shift = V(
            (
                0.044 * breathe
                + 0.157 * rove
                + 0.131 * sinuous
                - 0.147 * dip
                + 0.193 * wind
                - 0.132 * pull
                + 0.094 * release
                + 0.226 * hit
                - 0.173 * settle
                + 0.232 * call
                - 0.116 * tilt,
                0.043 * idle * sin(p + 1.422 * u)
                + 0.079 * buck
                - 0.073 * dip
                + 0.231 * wind
                - 0.149 * pull
                + 0.13 * release
                + 0.21 * hit
                - 0.082 * settle
                + 0.053 * tilt,
                0.044 * breathe
                - 0.053 * rove
                + 0.048 * wave
                - 0.261 * dip
                + 0.133 * wind
                + 0.139 * pull
                - 0.157 * release
                + 0.091 * hit
                - 0.212 * settle
                + 0.214 * tilt
                + 0.046 * call,
            )
        )
        q = rest[pivot + i] + shift * ease(u)
        q = q.lerp(h.smooth(strike, i / stride), rush)
        q = q.lerp(h.smooth(fallen, i / stride), collapse)
        chain.append(q)
    target = chain[-1]
    for _ in range(18):
        chain[-1] = target
        for i in reversed(range(len(chain) - 1)):
            chain[i] = (
                chain[i + 1]
                + (chain[i] - chain[i + 1]).normalized() * lengths[pivot + i]
            )
        chain[0] = base
        for i in range(len(chain) - 1):
            chain[i + 1] = (
                chain[i] + (chain[i + 1] - chain[i]).normalized() * lengths[pivot + i]
            )
    nodes = list(reversed(tail)) + chain[1:]
    yaw = (
        0.089 * breathe
        + 0.422 * rove
        - 0.193 * wave
        - 0.284 * dip
        + 0.437 * wind
        + 0.17907 * rush
        - 0.184 * catch
        + 0.274 * pull
        - 0.252 * release
        + 0.42 * hit
        - 0.212 * settle
        + 0.57 * call
        - 0.305 * tilt
        - 0.289 * collapse
        + 0.129 * restCup
    )
    pitch = (
        -0.069 * breathe
        + 0.088 * sip
        + 0.081 * buck
        + 0.183 * dip
        - 0.39 * wind
        - 0.176 * rush
        - 0.056 * snap
        + 0.117 * catch
        - 0.236 * pull
        + 0.117 * release
        - 0.296 * hit
        + 0.164 * settle
        - 0.461 * tilt
        - 0.228 * call
        + 0.083 * collapse
        - 0.151 * restCup
    )
    roll = (
        0.104 * breathe
        - 0.197 * rove
        + 0.151 * buck
        + 0.235 * dip
        - 0.32 * wind
        + 0.238 * catch
        - 0.196 * pull
        + 0.221 * release
        - 0.451 * hit
        + 0.216 * settle
        + 0.254 * call
        + 0.253 * tilt
        - 0.871 * collapse
        - 0.342 * restCup
    )
    headQ = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, roll)
    for i, q in enumerate(nodes):
        a = max(0, i - 1)
        b = min(tip, i + 1)
        before = rest[b] - rest[a]
        now = nodes[b] - nodes[a]
        turn = (
            before.rotation_difference(now)
            if i > pivot
            else Q(Z, -before.xy.angle_signed(now.xy))
        )
        key(tag(i), headQ if i == tip else turn, q - rest[i])
    feed = (
        0.047 * sip
        + 0.028 * buck
        + 0.029 * dip
        - 0.024 * wind
        + 0.041 * splay
        + 0.11 * snap
        + 0.053 * catch
        - 0.023 * pull
        + 0.018 * release
        - 0.031 * hit
        + 0.026 * settle
        + 0.096 * call
        - 0.042 * collapse
    )
    key(
        "Sucker",
        Q(
            axis,
            0.038 * breathe
            + 0.081 * sip
            + 0.071 * buck
            + 0.102 * wind
            - 0.163 * snap
            + 0.21 * catch
            - 0.128 * pull
            - 0.162 * hit
            + 0.169 * call,
        ),
        axis * feed,
    )
    for i in range(18):
        a = i * tau / 18
        hinge = axis.cross(around(a)).normalized()
        openHook = (
            0.087 * idle * sin(2 * p + 3 * a)
            + 0.254 * sip
            + 0.113 * move * sin(2 * p - 2 * a)
            - 0.227 * dip
            - 0.163 * wind
            + 0.557 * splay
            + 0.249 * snap
            - 0.446 * catch
            - 0.149 * pull
            + 0.274 * release
            - 0.336 * hit
            + 0.171 * settle
            + 0.368 * call
            - 0.286 * collapse
        )
        key(f"Hook.{i}", Q(hinge, openHook))
    # The scallop has a heavier, delayed return than the torn strips.
    swing = (
        0.081 * breathe
        + 0.171 * sip
        + 0.253 * wave
        - 0.237 * dip
        + 0.231 * wind
        + 0.399 * rush
        - 0.522 * catch
        + 0.361 * pull
        - 0.299 * release
        - 0.43 * hit
        + 0.214 * settle
        + 0.282 * tilt
        - 0.336 * call
        - 0.491 * collapse
    )
    side = (
        0.059 * rove
        - 0.139 * buck
        - 0.18 * wind
        + 0.216 * catch
        - 0.367 * pull
        + 0.242 * hit
        - 0.267 * settle
        + 0.149 * call
        - 0.467 * collapse
    )
    key("Tether", headQ.inverted() @ Q(X, swing) @ Q(Y, side))
    key(
        "Scallop",
        Q(
            X,
            0.11 * breathe
            - 0.141 * wave
            - 0.173 * wind
            + 0.183 * snap
            + 0.214 * pull
            - 0.298 * hit
            + 0.219 * call
            + 0.059 * collapse,
        )
        @ Q(
            Z,
            0.189 * rove
            + 0.346 * buck
            - 0.527 * catch
            - 0.431 * release
            + 0.562 * settle
            + 0.584 * call
            + 0.521 * restCup,
        ),
    )
    for s in sides:
        prev = headQ
        for i in range(4):
            phi = p - 0.379 * i + 0.17 * s
            q = (
                Q(
                    X,
                    0.683 * swing
                    + 0.086 * idle * sin(phi)
                    + 0.191 * move * sin(2 * phi)
                    + 0.112 * rush * sin(6 * phi)
                    + 0.337 * snap
                    - 0.189 * pull
                    + 0.242 * hit
                    + 0.126 * call
                    - 0.219 * restCup,
                )
                @ Q(
                    Y,
                    0.572 * side
                    + 0.063 * idle * cos(phi)
                    - 0.074 * s
                    + 0.117 * buck
                    - 0.062 * dip
                    + 0.316 * pull
                    - 0.129 * hit
                    + 0.263 * call
                    + 0.209 * collapse,
                )
                @ Q(
                    Z,
                    yaw * 0.63
                    + 0.129 * idle * sin(phi)
                    + 0.139 * wave
                    - 0.156 * catch
                    + 0.234 * settle
                    - 0.321 * collapse,
                )
            )
            key(f"Linen{s}.{i}", prev.inverted() @ q)
            prev = q


bake(rig, tuple(counts.values()), pose)
