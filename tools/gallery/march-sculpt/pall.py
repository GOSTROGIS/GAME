"""Pall Courser · the road home.
blender -t 1 -b -P pall.py -- original.glb /tmp/pall_courser/model.glb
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

old = bpy.data.objects["Pall Courser"]
assert len(old.data.vertices) == 24463
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pall Courser"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "Body":
        bones.remove(bone)
F = -Y
rng = random.Random(2477)
rf = rng.uniform
sides = (-1, 1)
bones["Body"].name = "Root"
art = (
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/pall_courser.webp"
)
h.front = scale = paint("Pearl coat", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.394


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
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
eye = ink("Amber eye", (0.724, 0.313, 0.023), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(x, y):
    return x / 820, 1 - y / 546


root = V((0, 0.038, 1.347))
neck = V((0, -0.479, 1.559))
head = V((0, -1.031, 2.337))
tail = V((0, 0.988, 1.582))
halo = head + Y * 0.119 + Z * 0.048
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.122
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.26 - Z * 0.26, "Neck")
joint("Jaw", head + F * 0.037 - Z * 0.117, head + F * 0.34 - Z * 0.398, "Head")
joint("Halo", halo, halo + Z * 0.229, "Head")
joint("Tail", tail, tail + Y * 0.367 - Z * 0.433, "Root")
joint("Brush", tail + Y * 0.367 - Z * 0.433, tail + Y * 0.71 - Z * 1.096, "Tail")
joint("Switch", tail + Y * 0.71 - Z * 1.096, tail + Y * 0.922 - Z * 1.337, "Brush")
legs = {}
eyes = {}
lamps = {}
for s in sides:
    k = f".{s}"
    p = head + X * s * 0.078
    joint("Ear" + k, p, p + X * s * 0.055 + Z * 0.187, "Head")
    eyes[s] = head + V((s * 0.128, -0.121, -0.032))
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a = V((s * 0.187, -0.527, 1.263))
            b, c = (
                (V((s * 0.219, -1.167, 1.012)), V((s * 0.235, -1.057, 0.471)))
                if s < 0
                else (V((s * 0.204, -0.783, 0.699)), V((s * 0.207, -0.457, 0.166)))
            )
        else:
            a, b, c = (
                V((s * 0.194, 0.648, 1.277)),
                V((s * 0.232, 1.056 + 0.072 * s, 0.588)),
                V((s * 0.211, 0.723 - 0.201 * s, 0.166)),
            )
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, c + F * 0.083 - Z * 0.119, label + ".Lower")
        legs[label] = a, b, c, s, f
    for i in range(3):
        q = V((s * 0.347, -0.512 + 0.553 * i, 1.582))
        joint(f"Gauze.{i}" + k, q, q + Y * 0.456 - Z * 0.462, "Root")
    for i in range(2):
        n = f"Censer.{i}" + k
        p = V((s * 0.382, -0.223 + 0.61 * i, 1.466))
        lamps[n] = p, 0.571 - 0.103 * i, 0.071
        joint(n, p, p - Z * 0.289, "Root")
    p = head + X * 0.152 * s + Y * 0.146
    joint("Mane" + k, p, p + Y * 0.49 - Z * 0.151, "Neck")
    joint("Stream" + k, p + Y * 0.49 - Z * 0.151, p + Y * 1.118 - Z * 0.334, "Mane" + k)
lamps["Thurible"] = V((0, -0.896, 1.513)), 0.241, 0.113
joint("Thurible", lamps["Thurible"][0], lamps["Thurible"][0] - Z * 0.223, "Root")
home = root + Z * 0.127
joint("Print", home, home + Y * 0.057, "Root")
h.sculpt()
rooted = group("Root")
face = group("Head")
mane = layer("Ash mane", 0.74, 0.042)
bone = layer("Nasal bone", 0.451, 0.067)
cloth = layer("Pall", 0.828, 0.037)
raw = layer("Bruise", 0.387, 0.113)
gold = layer("Chased gold", 0.281, 0.542)
cover = ink("Gauze", (0.61, 0.473, 0.296), 0.796, 0.081, 0, 0.433)
haze = ink("Smoke", (0.586, 0.539, 0.477), 0.72, 0.048, 0.167, 0.314)
wick = ink("Prayer light", (0.953, 0.637, 0.244), 0.414, 0.131, 1.301)
silk = ink("Spider silk", (0.427, 0.338, 0.227), 0.646)
flax = ink("Flax", (0.644, 0.527, 0.361), 0.721)
willow = ink("Umber", (0.113, 0.067, 0.036), 0.66)
shadow = ink("Rift", (0.043, 0.013, 0.012))
crest = ink("Blister", (0.183, 0.084, 0.061), 0.285, 0.188)
pearl = ink("Ivory hoof", (0.785, 0.613, 0.354), 0.31, 0.128, 0.122)
ridge = ink("Rib", (0.57, 0.406, 0.236), 0.446)
iris = ink("Wine eye", (0.083, 0.027, 0.016), 0.176)


def lock(pts, r, w, m=mane):
    phase = rf(0, tau)

    def strand(t):
        return (
            path(pts, t)
            + X * 0.022 * sin(7 * t + phase) * t
            + Z * 0.029 * sin(t * 11 + phase) * t
        )

    tube(
        strand,
        lambda t: r * (0.951 + 0.18 * sin(t * 9 + phase)) * (1 - t) ** 0.8,
        w,
        m,
        10,
        5,
        lambda t, v: uv(493 + 25 * cos(v * tau), 97 + 54 * t),
    )
    if rf(0, 1) > 0.261:
        tube(
            lambda t: strand(t) + X * r * (0.65 - 0.511 * t),
            lambda t: 0.0013 * (1 - t),
            w,
            rng.choice((flax, silk, willow)),
            10,
            3,
        )


# Barrel and long arched crest.
stations = [
    (-0.931, 1.301, 0.009, 0.017),
    (-0.785, 1.337, 0.246, 0.294),
    (-0.504, 1.354, 0.349, 0.421),
    (-0.117, 1.299, 0.365, 0.386),
    (0.195, 1.321, 0.328, 0.339),
    (0.473, 1.333, 0.297, 0.306),
    (0.689, 1.366, 0.356, 0.351),
    (0.871, 1.349, 0.293, 0.314),
    (1.033, 1.332, 0.134, 0.184),
    (1.071, 1.346, 0.017, 0.038),
]


def trunk(t, v):
    y, z, r, d = profile(stations, t)
    a = v * tau
    return (
        V((r * sin(a), y, z + d * cos(a))),
        rooted,
        uv(427 - 81 * t, 212 - 21 * cos(a)),
    )


grid(44, 42, trunk, scale)
bend = [
    (-0.493, 1.331, 0.329, 0.388),
    (-0.617, 1.637, 0.284, 0.286),
    (-0.694, 1.876, 0.229, 0.249),
    (-0.757, 2.138, 0.149, 0.186),
    (-0.908, 2.305, 0.142, 0.143),
    (-1.031, 2.337, 0.093, 0.097),
]


def crestline(t, v):
    y, z, r, d = profile(bend, t)
    a = v * tau
    n = Y * cos(t * pi * 0.465) + Z * sin(t * pi * 0.465)
    return (
        V((r * sin(a), y, z)) + n * d * cos(a),
        mix("Root", "Neck", ease((t - 0.04) * 2)),
        uv(542 + 14 * sin(a) + 41 * t, 171 - 113 * t),
    )


grid(34, 32, crestline, scale, True)
for s in sides:
    for i in range(4):
        a = 0.164 + 0.035 * i
        tube(
            lambda t: crestline(0.152 + t * 0.712, s * a)[0],
            lambda t: 0.024 * sin(pi * t) ** 0.681,
            lambda t: crestline(0.152 + t * 0.712, s * a)[1],
            raw,
            21,
            8,
            lambda t, v: uv(549 + 14 * sin(tau * v), 162 - 92 * t),
        )
    for i in range(33):
        u = rf(0.263, 0.85)
        q, w, _ = crestline(u, rf(0.111, 0.261) * s)
        r = rf(0.009, 0.046)
        oval(q, X * r, Y * r * 0.98, Z * r * 1.164, raw, w, 9, 6, uv(562, 81))
        bead(q + X * s * r * 0.81 + Z * r * 0.321, 0.147 * r, w, ridge)


# Gilded horse skull with defined orbit, inlaid eyes, nasal slit and a
# separate lower mandible. The cheek arch spans the gap beside the teeth.
def skull(t, v):
    y, z, r, d = profile(
        [
            (0.097, 0.018, 0.046, 0.061),
            (-0.059, -0.046, 0.139, 0.128),
            (-0.156, -0.056, 0.12, 0.122),
            (-0.284, -0.152, 0.086, 0.075),
            (-0.372, -0.316, 0.061, 0.063),
            (-0.416, -0.407, 0.034, 0.044),
            (-0.423, -0.478, 0.003, 0.004),
        ],
        t,
    )
    n = (Y * (-0.27 - 0.63 * t) + Z * (0.9 - 0.529 * t)).normalized()
    return (
        head + V((r * sin(tau * v), y, z)) + n * d * cos(tau * v),
        face,
        uv(609 + t * 39 + 8 * sin(tau * v), 59 + 75 * t),
    )


grid(38, 28, skull, bone, True)
jaw = group("Jaw")
for s in sides:
    k = f".{s}"
    q = eyes[s]
    n = (X * 0.817 * s + F * 0.575).normalized()
    x = (X * 0.575 - F * 0.817 * s).normalized()
    oval(q, x * 0.064, n * 0.038, Z * 0.063, shadow, face, 19)
    oval(q + n * 0.019, x * 0.039, n * 0.039, Z * 0.041, iris, face, 20)
    ring(q + n * 0.05, x * 0.021, Z * 0.021, 0.003, face, bronze)
    oval(q + n * 0.053, x * 0.019, n * 0.007, Z * 0.017, pupil, face)
    bead(q + n * 0.058 - x * 0.011 + Z * 0.014, 0.007, face, sun)
    for d in sides:
        tube(
            lambda t: q
            + x * 0.124 * (t - 0.5)
            + Z * d * 0.057 * sin(t * pi)
            + n * (0.025 + 0.021 * sin(t * pi)),
            lambda t: 0.011 + 0.006 * sin(t * pi),
            face,
            bone,
            14,
            7,
            lambda t, v: uv(611 + 19 * t, 58 + 9 * cos(tau * v)),
        )
    cheek = [
        head + X * s * 0.121 - Y * 0.011 - Z * 0.045,
        head + V((s * 0.153, -0.067, -0.109)),
        head + V((s * 0.119, -0.196, -0.161)),
        head + V((s * 0.07, -0.312, -0.275)),
    ]
    tube(
        lambda t: path(cheek, t),
        lambda t: 0.031 - 0.016 * t,
        face,
        bone,
        13,
        9,
        lambda t, v: uv(611 + 34 * t, 76 + 31 * t + 7 * sin(v * tau)),
    )
    arc([cheek[1], cheek[2] - X * 0.018 * s, cheek[-1]], 0.006, face, ridge)
    p = head + V((s * 0.057, -0.378, -0.331))
    axis = (F * 0.366 - Z * 0.93).normalized()
    n = (X * 0.922 * s + F * 0.348 + Z * 0.144).normalized()
    d = n.cross(axis)
    oval(p, d * 0.025, n * 0.018, axis * 0.061, black, face, 16)
    ring(p + n * 0.007, d * 0.026, axis * 0.062, 0.007, face, ridge)
    pts = [
        cheek[0],
        head + V((s * 0.097, -0.079, -0.162)),
        head + V((s * 0.071, -0.213, -0.249)),
        head + V((s * 0.037, -0.355, -0.399)),
        head + V((s * 0.006, -0.421, -0.459)),
    ]
    tube(
        lambda t: path(pts, t),
        lambda t: 0.043 * (1 - t) ** 0.74 + 0.005,
        jaw,
        bone,
        18,
        8,
        lambda t, v: uv(624 + 7 * cos(tau * v), 105 + 23 * t),
    )
    for i in range(7):
        p = path(pts, 0.449 + i * 0.054)
        d = 0.013 - 0.001 * i
        oval(p + Z * 0.027, X * d, Y * d, Z * 0.021, pearl, jaw, 7, 4)
    ew = group("Ear" + k)
    p = head + X * s * 0.081 + Z * 0.031
    a = X * s * 0.031 + Y * 0.025 + Z * 0.173
    tube(
        lambda t: p + t * a,
        lambda t: 0.043 * sin(pi * t) ** 0.731,
        ew,
        bone,
        13,
        9,
        lambda t, v: uv(611 + 9 * sin(tau * v), 77 - 36 * t),
    )
    oval(p + a * 0.51 + F * 0.028, X * 0.021, Y * 0.011, a * 0.316, willow, ew)
    for j in range(18):
        d = head + V((s * rf(0, 0.104), rf(-0.112, 0.045), 0.048))
        lock(
            [
                d,
                d + F * 0.087 + Z * 0.037,
                d + F * rf(0.124, 0.184) - Z * rf(0.043, 0.116),
            ],
            rf(0.009, 0.023),
            face,
        )
    for j in range(4):
        p = cheek[1] + Y * 0.031 * j
        arc(
            [p, p - Z * 0.079 + Y * 0.029, p - Z * rf(0.133, 0.226) + Y * 0.036],
            0.002,
            face,
            brass,
        )
# Nimbate crown set behind both ears.
hw = group("Halo")
axis = (Y - 0.286 * Z).normalized()
up = X.cross(axis)
for r in (0.28, 0.31, 0.328):
    ring(halo, X * r, up * r, 0.009 if r == 0.31 else 0.004, hw, brass, 58)
for i in range(28):
    d = Q(axis, tau * i / 28) @ up
    q = halo + d * 0.305
    bead(q, 0.014, hw, bronze)
    bead(q - axis * 0.011, 0.006, hw, wick, 7)
    if i % 2 == 0:
        tube(
            lambda t: q + d * (0.137 * t - 0.045),
            lambda t: 0.013 * (1 - t) ** 0.672,
            hw,
            brass,
            7,
            6,
        )
        ring(q + d * 0.05, d.cross(axis) * 0.017, d * 0.031, 0.003, hw, brass, 10, 4)
# Shoulder and hock tendons taper into polished ivory.
for label, (a, b, c, s, f) in legs.items():
    top = group(label)
    mid = group(label + ".Lower")
    hoof = group(label + ".Foot")
    d = b - a
    y = d.normalized().cross(X)
    p = a + X * 0.018 * s
    oval(
        p,
        X * 0.174,
        Y * 0.243,
        Z * 0.322,
        scale,
        mix("Root", label, 0.449),
        22,
        16,
        uv(521 if f < 0 else 303, 204),
    )
    for j in range(18):
        v = rf(-0.11, 0.119)
        q = p + X * s * (0.149 - 0.044 * abs(v) / 0.119) + Y * v + Z * rf(-0.126, 0.131)
        r = rf(0.014, 0.051)
        oval(
            q,
            X * r,
            Y * r * 0.91,
            Z * r * 1.41,
            raw,
            mix("Root", label, 0.42),
            10,
            7,
            uv(271, 236),
        )
        bead(
            q + X * s * 0.907 * r + Z * r * 0.404,
            r * 0.194,
            mix("Root", label, 0.42),
            ridge,
            7,
        )

    def chamber(t):
        return a + t * d + y * (0.063 * sin(pi * t) if f < 0 else -0.143 * sin(pi * t))

    tube(
        chamber,
        lambda t: h.smooth([0.179, 0.164, 0.119, 0.086, 0.066, 0.061], t * 5),
        lambda t: mix("Root", label, 0.369 + 0.631 * ease(t * 2)),
        scale,
        21,
        16,
        lambda t, v: uv(
            (501 if f < 0 else 292) - 23 * t + 18 * cos(v * tau), 222 + 61 * t
        ),
    )
    for j in range(4):
        tube(
            lambda t: chamber(t)
            + X * s * (0.12 - 0.097 * t)
            + y * (j - 1.5) * (0.071 - 0.045 * t),
            lambda t: 0.053 * (1 - t) + 0.016,
            top,
            scale,
            13,
            8,
            lambda t, v: uv(286 - 38 * t + 11 * sin(tau * v), 222 + 69 * t),
        )
    oval(
        b,
        X * 0.071,
        Y * 0.078,
        Z * 0.074,
        bone,
        mix(label, label + ".Lower", 0.51),
        14,
        8,
        uv(566, 272),
    )
    if f > 0:
        # Stifle sweeps forward of the rear hock.
        pts = [a, a + F * 0.142 - Z * 0.242, b + F * 0.099 + Z * 0.071, b]
        tube(
            lambda t: path(pts, t),
            lambda t: 0.141 - 0.109 * t,
            top,
            scale,
            14,
            12,
            lambda t, v: uv(276 + 19 * cos(v * tau), 202 + 78 * t),
        )
    tube(
        lambda t: b.lerp(c, t),
        lambda t: h.smooth([0.063, 0.042, 0.039, 0.042, 0.059], t * 4),
        mid,
        scale,
        16,
        11,
        lambda t, v: uv(552 + 13 * cos(tau * v), 224 + 36 * t),
    )
    for j in sides:
        tube(
            lambda t: b.lerp(c, t) + Y * j * 0.032,
            lambda t: 0.012 + 0.014 * (t - 0.5) ** 2,
            mid,
            bone,
            12,
            7,
            lambda t, v: uv(538 + 12 * cos(v * tau), 233 + 24 * t),
        )
    oval(c, X * 0.057, Y * 0.067, Z * 0.076, bone, hoof, 13, 8, uv(473, 413))
    tube(
        lambda t: c + F * 0.065 * t - Z * 0.098 * t,
        0.051,
        hoof,
        bone,
        7,
        10,
        lambda t, v: uv(477 + 14 * cos(v * tau), 399 + 24 * t),
    )

    def shoe(t, v):
        y, z, r, d = profile(
            [
                (-0.021, -0.06, 0.038, 0.045),
                (-0.041, -0.087, 0.065, 0.077),
                (-0.074, -0.151, 0.081, 0.104),
                (-0.079, -0.164, 0.082, 0.106),
                (-0.079, -0.1655, 0.074, 0.096),
                (-0.079, -0.1655, 0.001, 0.001),
            ],
            t,
        )
        return (
            c + V((r * sin(v * tau), y + d * cos(v * tau), max(-0.1655, z))),
            hoof,
            (0, 0),
        )

    grid(16, 19, shoe, pearl)
    for j in (0.297, 0.464):
        tube(lambda t: shoe(j, t)[0], 0.003, hoof, brass, 18, 5)
    for i in range(12):
        p = c + V((s * rf(0.013, 0.046), rf(0.021, 0.059), rf(0.016, 0.081)))
        lock(
            [
                p,
                p + Y * 0.066 - Z * 0.021,
                p + Y * rf(0.116, 0.213) - Z * rf(0.032, 0.117),
            ],
            rf(0.006, 0.016),
            hoof,
        )


# A ragged shroud. The weft is interrupted at each gap between
# trailing bands, with glints of thread where the warp has frayed.
def crossbar(fn, x, y, w):
    tube(lambda t: fn(x, y + 0.191 * t - 0.086), 0.018, w, brass, 13, 6)
    tube(lambda t: fn(x + 0.1 * t - 0.05, y - 0.029), 0.024, w, brass, 9, 6)


for s in sides:
    k = f".{s}"
    for i in range(3):
        label = f"Gauze.{i}" + k

        def band(t, v):
            x, y, z = profile(
                [
                    (0.171, -0.638, 1.952),
                    (0.371, -0.524, 1.608),
                    (0.453, -0.345, 1.318),
                    (0.486, -0.104, 0.981),
                    (0.522, 0.199, 0.722),
                ],
                t,
            )
            if i > 0:
                y, z = profile(
                    [
                        [
                            (-0.851, 2.226),
                            (-0.573, 1.909),
                            (-0.214, 1.633),
                            (0.194, 1.539),
                            (0.727, 1.596),
                        ],
                        [
                            (0.322, 1.594),
                            (0.714, 1.733),
                            (1.064, 1.568),
                            (1.288, 1.403),
                            (1.653, 1.242),
                        ],
                    ][i - 1],
                    t,
                )
                x = 0.128 + 0.279 * sin(pi * t * 0.631)
            z += v * 0.283 if i else 0
            y += v * 0.315 if not i else 0
            return V(
                (
                    s
                    * (
                        x
                        + 0.025 * cos(16 * v + 6 * t)
                        + 0.034 * t * sin(13 * t + 4 * v)
                    ),
                    y,
                    z + 0.039 * cos(t * 11 + v * 2),
                )
            )

        def weight(t):
            return mix("Neck" if i < 2 else "Root", label, ease((t - 0.037) * 1.89))

        for j in range(9):
            u = j / 9 - 0.5
            l = rf(0.692, 1.134)

            def strip(t, v):
                b = u + v / 9
                a = t * (l + 0.039 * sin(v * pi))
                return band(a, b), weight(a), uv(439 + 26 * b, 173 + 23 * t)

            grid(24, 3, strip, cloth if j % 3 else cover, s < 0 if i else s > 0)
            for f in range(2):
                a = u + f * 0.046
                tube(
                    lambda t: band(t * l, a) + X * s * 0.004,
                    lambda t: 0.0047 * (1 - t * 0.614),
                    lambda t: weight(l * t),
                    flax if f else silk,
                    20,
                    4,
                )
            p = band(l, u)
            lock(
                [p, p + Y * 0.073 - Z * 0.048, p + Y * 0.167 - Z * 0.143],
                0.005,
                group(label),
            )
        if i == 0:
            for j in (0.283, 0.601):
                crossbar(
                    lambda x, y: band(y, x * 4) + X * s * 0.028, 0, j, group(label)
                )
        else:
            tube(
                lambda t: band(t * 0.817, 0.29) + X * s * 0.014,
                0.009,
                lambda t: weight(0.817 * t),
                brass,
                18,
                6,
            )

    # Folded translucent mane fans with long, free-edged locks over the neck.
    def hair(t):
        return mix("Mane" + k, "Stream" + k, ease((t - 0.246) * 2.75))

    for j in range(55):
        q = head + V((s * rf(0.053, 0.159), rf(0.011, 0.243), rf(-0.126, 0.095)))
        pts = [
            q,
            q + Y * 0.248 + Z * rf(0.061, 0.143),
            q + Y * 0.557 + X * s * 0.095 - Z * rf(0.09, 0.337),
            q + Y * rf(0.719, 1.561) + X * s * 0.163 + Z * rf(-0.879, -0.134),
        ]
        lock(pts, rf(0.009, 0.038), hair)
    for j in range(7):
        points = [
            head + V((s * 0.104, 0.116, -0.136)),
            V((s * 0.183, -0.471, 2.327 + 0.022 * j)),
            V((s * 0.244, -0.049, 1.789 + 0.073 * j)),
            V((s * 0.254, 0.35, 1.852 + 0.069 * j)),
            V((s * 0.339, 0.607 + 0.061 * j, 1.813 + 0.073 * j)),
            V((s * 0.273, 0.928 + 0.059 * j, 1.777 + 0.053 * j)),
        ]
        limit = [0.797, 0.907, 0.672, 0.812, 1, 0.96, 0.913][j]

        def sail(t, v):
            u = t * limit
            width = 0.076 * (1 + 0.5 * sin(14 * u + j)) * (1 - t**3)
            return (
                path(points, u)
                + Z
                * (
                    (v - 0.5) * width
                    + 0.061 * cos(j * 3 + 14 * u)
                    + 0.063 * sin(7 * u + 3 * j)
                )
                + X * s * 0.041 * cos(24 * u + 2 * v),
                hair(t),
                (0, 0),
            )

        grid(33, 4, sail, cover, s > 0)
        tube(lambda t: sail(t, 1)[0], lambda t: 0.004 * (1 - t * t), hair, brass, 29, 4)
        for i in range(6):
            q = rf(0.371, 0.876)
            p = sail(q, 0.34)[0]
            lock(
                [
                    p,
                    p + Y * 0.073 - Z * 0.024,
                    p + Y * rf(0.121, 0.269) - Z * rf(0.011, 0.181),
                ],
                rf(0.003, 0.008),
                hair(q),
            )
for i in range(78):
    q = tail + V((rf(-0.117, 0.117), rf(-0.061, 0.032), rf(-0.082, 0.039)))
    pts = [
        q,
        q + Y * 0.332 - Z * 0.201,
        q + Y * 0.384 - Z * 0.579,
        q + Y * 0.751 - Z * 0.981,
        q + Y * 0.787 - Z * 1.206,
        q + Y * rf(0.903, 1.191) - Z * rf(1.318, 1.428),
    ]

    def switch(t):
        return (
            mix("Tail", "Brush", ease((t - 0.226) * 4.2))
            if t < 0.566
            else mix("Brush", "Switch", ease((t - 0.571) * 4.2))
        )

    lock(pts, rf(0.012, 0.049), switch)
# Rolled brass breast collar and five individually suspended censers.
for j in range(2):

    def harness(t):
        a = tau * t
        return V(
            (
                0.329 * sin(a),
                -0.692 + 0.243 * cos(a) - 0.027 * j,
                1.673 + 0.148 * cos(a) + 0.108 * j,
            )
        )

    tube(
        harness,
        0.034,
        group("Neck"),
        gold,
        44,
        9,
        lambda t, v: uv(537 + 13 * cos(tau * v), 151 + 12 * sin(tau * t)),
    )
    for i in range(39):
        bead(harness(i / 39), 0.041 if i % 4 == 0 else 0.028, group("Neck"), bronze, 7)
for n, (p, d, r) in lamps.items():
    w = group(n)
    center = p - Z * d
    for i in range(round(d / 0.042)):
        x = Q(Z, 0.5 * pi * (i % 2)) @ X
        ring(p - Z * i * 0.042, x * 0.013, Z * 0.032, 0.004, w, brass, 10, 4)
    oval(center, X * r, Y * r, Z * r * 0.938, gold, w, 17, 11, uv(588, 241))
    for i in range(3):
        ring(center + Z * r * (i - 1) * 0.42, X * r, Y * r, 0.076 * r, w, brass)
    for j in range(10):
        v = Q(Z, tau * j / 10) @ X
        bead(center + v * r, r * 0.074, w, wick, 7)
        arc(
            [
                center - Z * r,
                center + v * r * 0.866 - Z * r * 0.492,
                center + v * r,
                center + v * r * 0.866 + Z * r * 0.492,
                center + Z * r,
            ],
            0.004,
            w,
            bronze,
            12,
            4,
        )
    for j in sides:
        tube(
            lambda t: center + Z * j * r * (1 + t * 0.573),
            lambda t: r * 0.346 * (1 - t) + 0.002,
            w,
            brass,
            7,
            6,
        )
    if n == "Thurible":
        for i in range(3):
            tube(
                lambda t: center
                + Z * (0.079 + 0.429 * t)
                + F * (0.22 * t + 0.051 * sin(10 * t + i))
                + X * 0.04 * sin(9 * t + i),
                lambda t: 0.024 * sin(pi * t),
                w,
                haze,
                18,
                7,
            )
# A luminous shoe left on the road at impact.
pw = group("Print")
for j in range(3):
    r = (0.123 + j * 0.023) * 0.05
    tube(
        lambda t: home
        + X * r * sin((t - 0.5) * 4.627)
        + F * r * 1.287 * cos((t - 0.5) * 4.627),
        0.00046,
        pw,
        wick,
        24,
        5,
    )
for i in range(13):
    a = rf(0, tau)
    bead(home + X * 0.012 * sin(a) + Y * 0.012 * cos(a), 0.00029, pw, wick, 6)
h.finish("Vesper’s procession")
counts = (108, 32, 90, 23, 96, 82)


def pose(name, t, p, key, beat):
    def at(*f):
        return beat("Attack", *(i / 90 for i in f))

    air = sin(p) * (name == "Idle")
    sniff = beat("Idle", 0.106, 0.328, 0.447, 0.731)
    walk = name == "Move"
    sway = sin(p) * walk
    bob = sin(2 * p) * walk
    rear = at(3, 21, 24, 36)
    reach = at(20, 34, 39, 50)
    step = at(16, 40, 49, 81)
    strike = at(32, 42, 45, 61)
    recoil = at(45, 57, 61, 78)
    mark = at(40, 42, 65, 81)
    pain = beat("Hit", 0, 0.188, 0.22, 0.572)
    recoilhit = beat("Hit", 0.171, 0.493, 0.574, 1)
    salute = beat("Victory", 0.083, 0.344, 0.507, 0.719)
    bow = beat("Victory", 0.487, 0.736, 0.813, 0.964)
    kneel = beat("Yield", 0.074, 0.571)
    sink = beat("Yield", 0.386, 0.753)
    fade = beat("Yield", 0.694, 0.961)
    shift = V(
        (
            0.023 * air
            + 0.038 * sway
            + 0.043 * rear
            + 0.056 * strike
            - 0.108 * pain
            - 0.093 * sink,
            0.081 * rear
            - 0.944 * step
            + 0.135 * pain
            + 0.066 * recoilhit
            + 0.066 * salute
            + 0.147 * kneel,
            0.023 * air
            - 0.052 * walk
            + 0.048 * bob
            + 0.071 * rear
            - 0.122 * step
            - 0.149 * strike
            + 0.069 * recoil
            - 0.061 * pain
            - 0.118 * recoilhit
            + 0.047 * salute
            - 0.078 * bow
            - 0.257 * kneel
            - 0.166 * sink,
        )
    )
    bq = (
        Q(
            Z,
            0.027 * air
            + 0.039 * sway
            + 0.075 * rear
            - 0.054 * strike
            + 0.122 * pain
            - 0.078 * recoilhit
            - 0.114 * salute
            + 0.117 * fade,
        )
        @ Q(
            Y,
            0.048 * sway - 0.047 * rear + 0.043 * strike - 0.066 * pain + 0.168 * sink,
        )
        @ Q(
            X,
            0.041 * bob
            - 0.236 * rear
            + 0.122 * strike
            - 0.076 * recoil
            - 0.116 * pain
            + 0.118 * recoilhit
            - 0.196 * salute
            + 0.124 * bow
            + 0.173 * kneel,
        )
    )
    key("Root", bq, shift)
    key(
        "Neck",
        Q(
            Z,
            0.241 * sniff
            + 0.036 * sway
            - 0.146 * rear
            + 0.073 * recoil
            - 0.154 * pain
            + 0.269 * salute
            + 0.193 * fade,
        )
        @ Q(
            X,
            0.034 * air
            + 0.142 * sniff
            + 0.071 * bob
            - 0.136 * rear
            + 0.062 * reach
            - 0.121 * strike
            - 0.088 * recoil
            - 0.167 * pain
            + 0.219 * recoilhit
            - 0.137 * salute
            + 0.251 * bow
            + 0.37 * kneel
            + 0.211 * sink,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.061 * air
            + 0.177 * sniff
            + 0.087 * bob
            - 0.08 * rear
            - 0.24 * reach
            + 0.194 * strike
            - 0.173 * recoil
            - 0.116 * pain
            + 0.227 * recoilhit
            - 0.209 * salute
            + 0.278 * bow
            + 0.387 * sink
            + 0.176 * fade,
        )
        @ Q(
            Y, 0.043 * sway + 0.16 * sniff + 0.083 * rear - 0.127 * pain - 0.144 * fade
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.093 * sniff
            + 0.057 * walk
            + 0.17 * rear
            + 0.238 * reach
            + 0.061 * recoil
            + 0.229 * pain
            + 0.119 * recoilhit
            + 0.301 * salute
            + 0.153 * sink,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.144 * air
            + 0.141 * sway
            + 0.183 * rear
            + 0.264 * strike
            - 0.077 * recoil
            + 0.343 * pain
            - 0.223 * salute
            + 0.366 * fade,
        ),
    )
    for s in sides:
        k = f".{s}"
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.081 * air
                    + 0.163 * sniff
                    + 0.134 * bob
                    + 0.211 * rear
                    + 0.489 * strike
                    + 0.17 * recoil
                    + 0.49 * pain
                    - 0.105 * salute
                    + 0.582 * fade
                ),
            ),
        )
        for i in range(3):
            key(
                f"Gauze.{i}" + k,
                Q(
                    X,
                    0.077 * air
                    + 0.227 * sway * s
                    + 0.162 * walk
                    + 0.181 * rear
                    + 0.19 * step
                    - 0.197 * strike
                    + 0.279 * recoil
                    - 0.181 * pain
                    + 0.164 * salute
                    + 0.084 * bow
                    + 0.169 * sink,
                )
                @ Q(
                    Y,
                    s
                    * (
                        0.04 * air
                        - 0.131 * walk
                        - 0.171 * step
                        - 0.277 * pain
                        - 0.211 * fade
                    ),
                ),
            )
        key(
            "Mane" + k,
            Q(
                X,
                0.099 * air
                + 0.154 * sway
                + 0.176 * walk
                + 0.219 * rear
                + 0.116 * reach
                - 0.174 * strike
                + 0.116 * recoil
                - 0.236 * pain
                + 0.194 * salute
                + 0.137 * bow
                - 0.211 * kneel,
            )
            @ Q(
                Z,
                s
                * (
                    0.061 * air
                    + 0.117 * walk
                    + 0.196 * step
                    + 0.146 * pain
                    + 0.174 * salute
                ),
            ),
        )
        key(
            "Stream" + k,
            Q(
                X,
                0.119 * air
                + 0.241 * bob
                + 0.074 * rear
                + 0.079 * step
                + 0.116 * recoil
                + 0.083 * pain
                - 0.13 * salute
                - 0.211 * bow
                - 0.216 * sink,
            ),
        )
    key(
        "Tail",
        Q(
            X,
            0.047 * air
            + 0.129 * air * air
            + 0.19 * walk
            - 0.079 * sway
            + 0.297 * rear
            + 0.195 * step
            + 0.139 * strike
            + 0.181 * pain
            + 0.206 * salute
            + 0.117 * bow
            + 0.25 * kneel
            + 0.24 * sink,
        )
        @ Q(
            Y,
            0.193 * air
            + 0.123 * sniff
            + 0.139 * sway
            - 0.111 * rear
            + 0.146 * recoil
            + 0.276 * pain
            - 0.344 * salute
            + 0.274 * fade,
        ),
    )
    key(
        "Brush",
        Q(
            X,
            0.038 * air
            + 0.158 * bob
            + 0.136 * walk
            + 0.104 * rear
            + 0.075 * reach
            + 0.114 * strike
            + 0.116 * recoil
            + 0.177 * recoilhit
            + 0.144 * salute
            + 0.093 * bow
            + 0.091 * sink,
        )
        @ Q(
            Y,
            0.177 * sniff
            + 0.163 * sway
            + 0.101 * reach
            - 0.093 * pain
            + 0.184 * salute
            + 0.266 * sink,
        ),
    )
    key(
        "Switch",
        Q(
            X,
            0.071 * air
            + 0.076 * sway
            + 0.119 * walk
            + 0.074 * step
            + 0.15 * recoil
            + 0.134 * pain
            + 0.113 * salute
            + 0.135 * fade,
        ),
    )
    for i, n in enumerate(lamps):
        key(
            n,
            Q(
                X,
                (
                    0.106 * air
                    + 0.13 * sniff
                    + 0.363 * sway
                    + 0.441 * reach
                    - 0.676 * strike
                    + 0.399 * recoil
                    - 0.312 * pain
                    + 0.188 * recoilhit
                    + 0.383 * salute
                    - 0.179 * bow
                    + 0.197 * kneel
                )
                * (1 - 0.083 * i),
            )
            @ Q(
                Y,
                0.061 * bob
                + 0.119 * rear
                + 0.143 * step
                - 0.163 * recoilhit
                - 0.183 * salute
                + 0.11 * fade,
            ),
        )
    key(
        "Print",
        bq.inverted(),
        (
            bq.inverted() @ (V((0, -2.14, 0.061)) - root - shift) - (home - root)
            if mark > 0.001
            else V((0, 0, 0))
        ),
    )
    markbone = rig.pose.bones["Print"]
    markbone.scale = (20 * max(0.001, mark),) * 3
    markbone.keyframe_insert(
        "scale",
        frame=round(
            t
            * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
        ),
    )
    for label, (a, b, c, s, f) in legs.items():
        lead = s < 0 and f < 0
        j = 0 if s * f > 0 else 1
        target = c.copy()
        pitch = 0
        normal = F if f < 0 else Y
        if walk:
            u = (t + 0.5 * j) % 1
            v = min(1, u / 0.448)
            height = 0.346 * sin(pi * v)
            travel = 0.279 * ((1 - 2 * ease(v)) if v < 1 else (u - 0.448) / 0.276 - 1)
            target = V((s * 0.227, 0.658 * f + travel, 0.166 + height))
            pitch = 1.71 * height
        elif lead:
            target += V(
                (
                    0.087 * rear,
                    -0.116 * air
                    + 0.087 * sniff
                    - 0.069 * rear
                    + 0.113 * pain
                    - 0.173 * salute
                    + 0.056 * bow,
                    0.077 * air
                    + 0.068 * sniff
                    + 0.519 * rear
                    + 0.184 * pain
                    + 0.459 * salute
                    + 0.084 * bow,
                )
            )
            target = target.lerp(V((-0.087, -1.911, 0.887)), reach)
            target = target.lerp(V((0, -2.062, 0.166)), at(34, 42, 48, 71))
            target += V((0, -0.082 * recoil, 0.142 * recoil))
            target = target.lerp(V((-0.448, -0.916, 0.166)), kneel)
            pitch = (
                (
                    0.466
                    + 0.244 * air
                    + 0.371 * rear
                    + 0.428 * salute
                    + 0.114 * recoilhit
                )
                * (1 - strike)
                * (1 - kneel)
            )
        else:
            start = 14 + j * 11
            back = 50 + j * 14
            go = at(start, start + 11, back, back + 14)
            lift = at(start, start + 6, start + 6, start + 11) + at(
                back, back + 7, back + 7, back + 14
            )
            height = 0.189 * lift + (0.349 * rear + 0.225 * salute if f < 0 else 0)
            target += V((s * 0.187 * kneel, -0.931 * go + 0.158 * kneel * f, height))
            pitch = 1.414 * height
        top, bottom, slide = solve(
            a,
            b,
            c,
            root + shift + bq @ (a - root),
            target,
            normal + X * s * (0.177 + 0.29 * kneel),
        )
        key(label, bq.inverted() @ top, bq.inverted() @ slide)
        key(label + ".Lower", top.inverted() @ bottom)
        key(label + ".Foot", bottom.inverted() @ Q(X, pitch))


bake(rig, counts, pose)
