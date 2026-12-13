"""Pail Newt · key of the drowned bucket, Wellward Brood.
blender -t 1 -b -P pailnewt.py -- original.glb /tmp/pail_newt/model.glb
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

old = bpy.data.objects["geometry_0"]
assert old.find_armature().data.bones.get("bucket")
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pail Newt"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(8147)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.01, 0.586))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.114
bucket = V((0, 0.089, 0.648))
pivot = V((0, 0.096, 0.792))
handle = pivot + Z * 0.806
neck = V((0, -0.448, 0.543))
head = V((0, -0.77, 0.702))
jaw = V((0, -0.86, 0.673))
joint("Bucket", bucket, bucket + Z * 0.156, "Root")
joint("Handle", pivot, handle, "Bucket")
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.389, "Neck")
joint("Jaw", jaw, jaw + F * 0.293, "Head")
joint("Throat", neck, neck - Z * 0.233, "Neck")
joint("Blink", head, head + Z * 0.109, "Head")
tailpoints = [
    V(p)
    for p in [
        (0, 0.461, 0.529),
        (-0.041, 0.753, 0.521),
        (-0.133, 1.024, 0.657),
        (-0.207, 1.13, 0.932),
        (-0.223, 1.034, 1.168),
        (-0.233, 0.797, 1.295),
        (-0.229, 0.519, 1.364),
        (-0.201, 0.284, 1.418),
        (-0.179, 0.103, 1.511),
    ]
]
for i in range(8):
    joint(f"Tail.{i}", tailpoints[i], tailpoints[i + 1], "Root")
start = V((-0.178, 0.088, 1.563))
end = V((-0.033, -0.538, 1.709))
bow = V((0, -0.672, 1.693))
tooth = V((0, -1.148, 1.452))
joint("Coil", start, start + F * 0.11, "Handle")
joint("Key", end, tooth, "Handle")
joint("Bit", tooth, tooth + F * 0.066, "Key")
legs = {}
gills = {}
for s in sides:
    k = f".{s}"
    for j, z in enumerate([0.711, 0.748, 0.782]):
        p = gills[s, j] = V((s * (0.211 - 0.012 * j), -0.827 + 0.019 * j, z))
        joint(f"Gill.{s}.{j}", p, p + Y * 0.178, "Head")
    for sign, name in [(1, "Front"), (-1, "Back")]:
        key = name + k
        if sign == 1:
            a, b, c = legs[key] = (
                V((s * 0.29, -0.488, 0.491)),
                V((s * 0.603, -0.352, 0.313)),
                V((s * 0.627, -0.627, 0.079)),
            )
        else:
            a, b, c = legs[key] = (
                V((s * 0.31, 0.647, 0.438)),
                V((s * 0.617, 0.489, 0.296)),
                V((s * 0.704, 0.804, 0.073)),
            )
        joint("Upper" + key, a, b, "Root")
        joint("Lower" + key, b, c, "Upper" + key)
        joint("Palm" + key, c, c + X * (s * 0.094), "Lower" + key)
        joint("Toes" + key, c + X * (s * 0.09), c + X * (s * 0.191), "Palm" + key)
h.sculpt()
source = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/wellward_brood/pail-newt-v1.png"
)
h.front = skin = paint("Riverstone", source)


def shader(title, rough=0.612, metal=0.0):
    m = skin.copy()
    m.name = title
    sh = m.node_tree.nodes["Principled BSDF"]
    sh.inputs["Roughness"].default_value = rough
    sh.inputs["Metallic"].default_value = metal
    return m


def mat(title, rgb, rough=0.59, metal=0):
    m = material(title, rgb)
    m.metallic = metal
    m.roughness = rough
    return m


def tex(x, y):
    return x / 512, 1 - y / 341.3333


def sphere(c, r, w, m, n=11):
    oval(c, r * X, r * Y, r * Z, m, w, n, max(4, n // 2))


def ring(c, u, v, r, w, m, n=32, k=6):
    tube(lambda t: c + u * cos(t * tau) + v * sin(t * tau), r, w, m, n, k)


def arc(points, r, w, m, n=12, k=6, uv=None):
    tube(lambda t: path(points, t), r, w, m, n, k, uv)


def peak(x, c, r):
    return exp(-(((x - c) / r) ** 2))


def reptile(t, v):
    return tex(268 + 11 * cos(v * tau), 212 + 18 * t)


skin.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.486
mottle = mat("Mottle", (0.039, 0.023, 0.018), 0.361)
pearl = shader("Pearl", 0.32, 0.148)
papilla = mat("Papilla", (0.216, 0.129, 0.064), 0.354)
throat = shader("Throat", 0.434, 0.076)
rose = mat("Rose gill", (0.231, 0.042, 0.017), 0.351)
coral = mat("Fronds", (0.442, 0.09, 0.052), 0.478)
eye = mat("Lacquer eye", (0.038, 0.014, 0.003), 0.21, 0.17)
pupil = mat("Pupil", (0.004, 0.002, 0.001), 0.137, 0.06)
iris = mat("Iris", (0.327, 0.127, 0.021), 0.283, 0.24)
glint = mat("Glint", (0.951, 0.822, 0.669), 0.218)
lip = mat("Lip", (0.216, 0.101, 0.041), 0.379)
mouth = mat("Mouth", (0.069, 0.015, 0.011), 0.56)
brass = mat("Brass", (0.421, 0.24, 0.092), 0.362, 0.687)
bronze = mat("Key", (0.226, 0.116, 0.037), 0.471, 0.591)
wire = shader("Handle", 0.506, 0.492)
staves = shader("Pail", 0.84, 0.031)
wood = mat("Heartwood", (0.107, 0.065, 0.032), 0.862)
endgrain = mat("Stave ends", (0.194, 0.124, 0.064), 0.81)
hoop = shader("Hoop", 0.552, 0.301)
rivet = mat("Rivet", (0.092, 0.057, 0.039), 0.452, 0.683)
rust = mat("Rust", (0.152, 0.051, 0.018), 0.627, 0.337)
w = group("Head")


def skull(t, v):
    d, z, xr, zr = profile(
        [
            (0.658, 0.621, 0.126, 0.087),
            (0.754, 0.68, 0.198, 0.127),
            (0.824, 0.735, 0.223, 0.145),
            (0.934, 0.765, 0.226, 0.154),
            (1.019, 0.781, 0.191, 0.152),
            (1.118, 0.788, 0.142, 0.119),
            (1.185, 0.799, 0.091, 0.067),
            (1.212, 0.804, 0.00005, 0.00005),
        ],
        t,
    )
    a = tau * v
    x = xr * sin(a)
    f = 0.015 * peak(d, 0.971, 0.068) * peak(abs(x), 0.177, 0.055)
    p = V((x, -d, z + zr * cos(a) + f))
    if cos(a) < 0:
        p.z = max(p.z, 0.634 + 0.16 * (d - 0.66))
    return p


def hide(t, v):
    p = skull(t, v)
    return (
        p,
        w,
        tex(
            272 + 15 * sin(v * tau) + 6 * sin(4 * t),
            210 + 18 * t + 4 * cos(3 * tau * v),
        ),
    )


grid(51, 76, hide, skin, True)
oval(
    V((0, -1.177, 0.804)),
    X * 0.077,
    F * 0.039,
    Z * 0.038,
    skin,
    w,
    21,
    13,
    tex(271, 214),
)
for j in range(161):
    t = rf(0.144, 0.936)
    v = rf(-0.34, 0.34)
    p = skull(t, v)
    if abs(abs(p.x) - 0.184) < 0.036 and abs(p.y + 0.971) < 0.077:
        continue
    r = rf(0.0018, 0.0055)
    sphere(p, r, w, mottle if j % 3 else papilla, 7)
# Two lateral polished eyes with a lacquer-cornea highlight and a
# separate mobile blinking lid. The mouth continues beneath the cheek.
for s in sides:
    axis = V((0.682 * s, -0.707, 0.186)).normalized()
    up = (Z - axis * axis.z).normalized()
    side = axis.cross(up)
    c = V((0.171 * s, -1.021, 0.844))
    oval(c, side * 0.067, axis * 0.047, up * 0.059, eye, w, 26, 16)
    ring(c - axis * 0.001, side * 0.066, up * 0.056, 0.012, w, lip, 39)
    ring(c + axis * 0.007, side * 0.062, up * 0.052, 0.007, w, mottle, 41)
    oval(c + axis * 0.034, side * 0.048, axis * 0.015, up * 0.04, iris, w, 27, 14)
    for i in range(51):
        a = tau * i / 51
        u = side * cos(a) + up * sin(a) * 0.84
        arc(
            [c + axis * 0.048 + u * 0.029, c + axis * 0.043 + u * 0.042],
            0.0016,
            w,
            brass if i % 2 else lip,
            3,
            4,
        )
    oval(c + axis * 0.049, side * 0.037, axis * 0.009, up * 0.024, pupil, w, 23, 14)
    sphere(c + axis * 0.059 + up * 0.013 - side * 0.014 * s, 0.007, w, glint)
    sphere(c + axis * 0.057 - up * 0.004 + side * 0.026 * s, 0.0028, w, glint)
    tube(
        lambda t: c + side * (0.068 * cos(t * pi)) + up * (0.049 * sin(t * pi)),
        lambda t: 0.017 * sin(t * pi),
        group("Blink"),
        skin,
        29,
        9,
        lambda t, v: tex(374 + t * 22, 172 + 3 * cos(tau * v)),
    )
    p = V((0.09 * s, -1.169, 0.841))
    oval(p, X * 0.013, Y * 0.014, Z * 0.008, pupil, w)
    ring(p - Z * 0.002, X * 0.017, Y * 0.019, 0.003, w, lip, 16)

    def seam(t):
        return V(
            (
                s * (0.22 * (1 - t) ** 0.557),
                -0.82 - 0.372 * t,
                0.694 + 0.071 * t + 0.005 * cos(7 * t),
            )
        )

    tube(seam, lambda t: 0.011 + 0.003 * cos(12 * t), w, mouth, 37, 8)
    tube(lambda t: seam(t) + Z * 0.009, 0.009, w, lip, 41, 8)
    tube(lambda t: seam(t) - Z * 0.011, 0.011, group("Jaw"), lip, 41, 9)
# The flexible gular sac and the pale inner lip.
oval(
    V((0, -1.021, 0.718)),
    X * 0.181,
    F * 0.179,
    Z * 0.061,
    pearl,
    group("Jaw"),
    39,
    19,
    tex(289, 256),
)
oval(
    V((0, -0.935, 0.711)), X * 0.181, F * 0.236, Z * 0.047, mouth, group("Jaw"), 29, 17
)
oval(
    V((0, -0.746, 0.609)),
    X * 0.207,
    F * 0.265,
    Z * 0.122,
    pearl,
    group("Throat"),
    38,
    21,
    tex(291, 252),
)
for s in sides:
    for j in range(3):
        p = gills[s, j]
        g = group(f"Gill.{s}.{j}")
        tip = p + V((s * (0.192 - 0.027 * j), 0.164 + 0.023 * j, -0.059 + 0.155 * j))
        branch = [
            p - X * 0.034 * s,
            p + V((s * 0.083, 0.019, 0.006 + 0.026 * j)),
            tip - V((s * 0.054, 0.07, 0.064 * j)),
            tip,
        ]

        def stalk(t):
            return path(branch, t)

        tube(stalk, lambda t: 0.022 * (1 - t) ** 0.91 + 0.0018, g, rose, 24, 10)
        for k in range(23):
            t = 0.078 + 0.0396 * k
            q = stalk(t)
            for sign in sides:
                branchTip = (
                    q
                    + V(
                        (
                            s * rf(0.014, 0.052),
                            rf(0.019, 0.059) - sign * 0.027 * j,
                            sign * rf(0.041, 0.072),
                        )
                    )
                    * sin(pi * t) ** 0.613
                )
                arc(
                    [q, q.lerp(branchTip, 0.575) - Z * 0.005, branchTip],
                    lambda t: 0.0052 * (1 - t) ** 0.68 + 0.00043,
                    g,
                    coral if (k + j) % 4 else rose,
                    7,
                    5,
                )
                if k % 2 == 0:
                    arc(
                        [
                            q.lerp(branchTip, 0.55),
                            branchTip + Z * 0.018 * sign + Y * 0.013,
                        ],
                        lambda t: 0.0023 * (1 - t) + 0.00015,
                        g,
                        coral,
                        5,
                        4,
                    )
        sphere(p, 0.03, g, rose)
# Twenty-seven staves in two thicknesses, with individual broken ends.
w = group("Bucket")
count = 27
for j in range(count):
    a = tau * j / count
    starty = 0.608 + rf(-0.025, 0.014)
    edge = -0.41 + rf(-0.074, 0.114) + 0.175 * max(0, -cos(a))
    if j in (4, 5, 20, 21):
        edge += 0.179
    if j in (1, 25):
        edge -= 0.092
    step = tau / count
    splinters = [rf(-0.064, 0.043) for i in range(11)]

    def board(t, v, z=0):
        q = a + (v - 0.5) * step * 0.966
        y = starty + (edge - starty) * t + t**9 * splinters[round(v * 10)]
        r = 0.471 + 0.063 * t + 0.007 * sin(9 * v + j) + rfixed + z
        return V((r * sin(q), y, 0.653 + r * cos(q)))

    rfixed = rf(-0.009, 0.009)

    def outer(t, v):
        return (
            board(t, v),
            w,
            tex(158 + 54 * t + 8 * sin(a), 138 + 14 * v + 11 * cos(a)),
        )

    grid(18, 10, outer, staves, True)
    grid(11, 10, lambda t, v: (board(t, v, -0.039), w, (t, v)), wood)
    for q in (0, 1):
        grid(3, 10, lambda t, v: (board(q, v, -0.039 * t), w, (t, v)), endgrain, q == 1)
        grid(18, 2, lambda t, v: (board(t, q, -0.039 * v), w, (t, v)), wood, q == 1)
    for i in range(3):
        v = 0.183 + 0.313 * i
        line = 0.321 + i * 0.213
        tube(
            lambda t: board(line + t * 0.23, v + 0.035 * sin(2 * t + j), 0.0003),
            lambda t: 0.0017 * sin(t * pi),
            w,
            wood,
            11,
            4,
        )
for j, y in enumerate((0.096, 0.507)):
    r = 0.535 - j * 0.027

    def point(t, v, offset=0):
        a = t * tau
        return V(
            (
                (r + offset) * sin(a),
                y + 0.146 * (0.5 - v),
                0.653 + (r + offset) * cos(a),
            )
        )

    grid(
        13,
        96,
        lambda v, t: (
            point(t, v),
            w,
            tex(159 + 14 * v + 8 * sin(t * tau), 207 + 25 * cos(5 * t * tau)),
        ),
        hoop,
        True,
    )
    for d in (0, 1):
        tube(lambda t: point(t, d), 0.012, w, rivet, 97, 8)
    for i in range(count):
        p = point((i + 0.5) / count, 0.51, 0.002)
        sphere(p, 0.021, w, rust)
        sphere(point((i + 0.5) / count, 0.51, 0.013), 0.015, w, rivet)
for s in sides:
    p = pivot + X * s * 0.534
    tube(lambda t: p + X * s * 0.133 * t, 0.037, w, rivet, 7, 11)
    ring(p + X * s * 0.028, Y * 0.062, Z * 0.062, 0.022, w, rust)
    ring(p + X * s * 0.112, Y * 0.061, Z * 0.061, 0.023, w, rivet)
w = group("Handle")


def crook(t):
    return pivot + V((-0.646 * cos(pi * t), 0, 0.806 * sin(pi * t)))


tube(
    crook,
    0.043,
    w,
    wire,
    87,
    17,
    lambda t, v: tex(136 + 4 * cos(tau * v) + 4 * sin(t * 6), 92 + 43 * t),
)
for y in (-0.039, 0.039):
    tube(lambda t: crook(t) + Y * y, 0.006, w, rust, 62, 6)
for t in (0, 1):
    ring(crook(t), Y * 0.07, Z * 0.07, 0.021, w, rivet)
    sphere(crook(t), 0.054, w, rivet, 15)
for i in range(29):
    t = (i + 0.5) / 29
    sphere(crook(t) + F * 0.041, 0.0058, w, rust, 7)
# Last wooden hoop closes the gap at the tail without capping the hole.
w = group("Bucket")
for r in (0.38, 0.42, 0.449):
    ring(V((0, 0.59, 0.651)), X * r, Z * r, 0.024, w, wood, 71, 8)


# The first eight vertebrae trail freely behind the pail. The final
# curl is rigid to the handle and the key forms the very tip.
def axial(t):
    i = min(int(t * 8), 7)
    return mix(f"Tail.{i}", f"Tail.{i+1}" if i < 7 else "Coil", 8 * t - i)


def body_tail(t):
    return path(tailpoints, t)


def radius(t):
    return 0.171 - 0.108 * t + 0.015 * sin(t * 9)


tube(
    body_tail,
    radius,
    axial,
    skin,
    95,
    36,
    lambda t, v: tex(74 + 12 * cos(v * tau), 146 + 43 * t),
)
for i in range(202):
    t = rf(0.122, 0.949)
    a = rf(0, tau)
    axis = (body_tail(t + 0.001) - body_tail(t - 0.001)).normalized()
    u = axis.cross(X).normalized()
    p = body_tail(t) + (axis.cross(u) * cos(a) + u * sin(a)) * radius(t)
    sphere(p, rf(0.003, 0.014), axial(t), mottle if i % 4 else papilla, 6)
w = group("Coil")


def wrap(t):
    a = t * tau * 1.573 + pi
    return handle + V(
        (-0.171 - 0.104 * sin(pi * t), -0.114 * sin(a), 0.131 * cos(a) - 0.027)
    )


tube(
    wrap,
    lambda t: 0.069 - 0.014 * t,
    w,
    skin,
    67,
    21,
    lambda t, v: tex(159 + 16 * cos(t * tau), 43 + 6 * cos(v * tau)),
)
arc([tailpoints[-1], wrap(0), wrap(0.04)], 0.071, w, skin, 11, 16, reptile)
arc(
    [wrap(1), V((-0.115, -0.161, 1.688)), end],
    lambda t: 0.049 - 0.015 * t,
    w,
    wire,
    32,
    14,
    lambda t, v: tex(213 + 46 * t, 32 + 2 * cos(v * tau)),
)
# Quatrefoil cut all the way through, with coined borders on each face.
w = group("Key")


def lobe(t):
    a = t * tau
    r = 0.101 + 0.021 * cos(4 * a) - 0.004 * cos(8 * a)
    return bow + V((0, r * cos(a), r * sin(a)))


tube(lobe, 0.022, w, bronze, 94, 13)
for s in sides:
    tube(lambda t: lobe(t) + X * s * 0.021, 0.0049, w, brass, 92, 6)
    for j in range(24):
        sphere(lobe(j / 24) + X * s * 0.021, 0.0054, w, brass, 7)
arc([end, lobe(0)], 0.032, w, bronze, 7, 11)
for j in range(3):
    ring(
        end + V((-0.021 + 0.011 * j, 0.068 - j * 0.023, 0.004)),
        X * 0.042,
        Z * 0.042,
        0.007,
        w,
        brass,
    )
shaft = V((0, -1.169, 1.535))
tube(lambda t: lobe(0.5).lerp(shaft, t), 0.023, w, bronze, 13, 11)


def block(center, sizes, g, m):
    u, v, r = sizes
    for axis, a, b in [
        (X * u, Y * v, Z * r),
        (Y * v, Z * r, X * u),
        (Z * r, X * u, Y * v),
    ]:
        for s in sides:
            h.flat.add(len(h.faces))
            grid(
                1,
                1,
                lambda t, f: (
                    center + axis * s + a * (2 * f - 1) + b * (2 * t - 1),
                    g,
                    (t, f),
                ),
                m,
                s < 0,
            )


for j in range(3):
    p = lobe(0.5).lerp(shaft, 0.451 + j * 0.238)
    hgt = [0.097, 0.063, 0.109][j]
    c = p - Z * (hgt * 0.429)
    weight = group("Bit") if j == 2 else w
    block(c, (0.019, 0.024, hgt * 0.54), weight, bronze)
    block(c - Z * hgt * 0.47, (0.021, 0.027, 0.009), weight, brass)
    for s in sides:
        tube(
            lambda t: c + X * s * 0.019 + Z * ((t - 0.5) * hgt * 0.74),
            0.004,
            weight,
            brass,
            4,
            5,
        )
for t in (0.019, 0.076, 0.145, 0.97):
    p = lobe(0.5).lerp(shaft, t)
    ring(p, X * 0.026, Z * 0.027, 0.006, w, brass)


def hull(t, v):
    a = v * tau
    y, z, xr, zr = profile(
        [
            (0.78, 0.537, 0.032, 0.029),
            (0.667, 0.537, 0.254, 0.198),
            (0.566, 0.61, 0.383, 0.321),
            (0.316, 0.604, 0.415, 0.389),
            (0, 0.592, 0.431, 0.392),
            (-0.273, 0.576, 0.427, 0.364),
            (-0.453, 0.526, 0.384, 0.317),
            (-0.578, 0.52, 0.312, 0.304),
            (-0.671, 0.578, 0.262, 0.256),
            (-0.782, 0.642, 0.223, 0.222),
            (-0.885, 0.687, 0.098, 0.071),
        ],
        t,
    )
    p = V((xr * sin(a), y, z + zr * cos(a)))
    return p


def hide_weight(t, v):
    n = ease((t - 0.507) * 3.4)
    g = peak(v, 0.5, 0.129) * peak(t, 0.727, 0.152) * 0.88
    return (("Root", (1 - g) * (1 - n)), ("Neck", (1 - g) * n), ("Throat", g))


for k in range(4):

    def skinpoint(t, v):
        u = (k + v) / 4
        p = hull(t, u)
        center = (293, 252) if k in (1, 2) else (267, 218)
        return (
            p,
            hide_weight(t, u),
            tex(center[0] + 14 * sin(7 * t + 2 * v), center[1] + 7 * sin(4 * v + t)),
        )

    grid(56, 22, skinpoint, pearl if k in (1, 2) else skin, True)
for i in range(108):
    t = rf(0.63, 0.953)
    v = rf(0.315, 0.686)
    p = hull(t, v)
    r = rf(0.004, 0.012)
    oval(p, X * r, Y * r, Z * r * 0.64, throat, hide_weight(t, v), 8, 5, tex(299, 251))
for s in sides:
    for j in range(5):
        w = mix("Neck", "Throat", j / 7)
        arc(
            [
                V((s * 0.239, -0.677 - 0.012 * j, 0.657 - j * 0.011)),
                V((s * 0.223, -0.751 + 0.013 * j, 0.572 - 0.018 * j)),
                V((s * 0.183, -0.752 + 0.021 * j, 0.478 - 0.015 * j)),
            ],
            lambda t: 0.001 + 0.008 * sin(pi * t),
            w,
            throat,
            17,
            7,
            lambda t, v: tex(322 + 11 * t, 224 + 7 * cos(tau * v)),
        )
for name, (a, b, c) in legs.items():
    s = 1 if name.endswith(".1") else -1
    fore = name.startswith("Front")
    upper = "Upper" + name
    lower = "Lower" + name
    palm = "Palm" + name
    toes = "Toes" + name
    u = group(upper)
    v = group(lower)
    w = group(palm)

    def knee(t):
        return path(
            [a - X * s * 0.066, a.lerp(b, 0.52) + Z * (0.036 if fore else 0.028), b], t
        )

    tube(
        knee,
        lambda t: 0.128 - 0.049 * t + 0.021 * sin(pi * t),
        u,
        skin,
        23,
        16,
        lambda t, v: tex(258 + 17 * t, 253 + 8 * sin(v * tau)),
    )
    oval(b, X * 0.084, Y * 0.086, Z * 0.089, skin, u, 19, 11, tex(247, 256))

    def ankle(t):
        return path([b, b.lerp(c, 0.515) - Z * 0.008 + X * 0.019 * s, c], t)

    tube(
        ankle,
        lambda t: 0.076 - 0.028 * t + 0.006 * cos(5 * t),
        v,
        skin,
        24,
        17,
        lambda t, v: tex(
            242 + 23 * t + 5 * cos(tau * v), 261 + 26 * t + 4 * sin(tau * v)
        ),
    )
    for j in range(19):
        t = rf(0.12, 0.864)
        p = ankle(t) + X * s * (0.068 - 0.033 * t)
        sphere(p, rf(0.003, 0.007), v, mottle, 7)
    oval(c, X * 0.059, Y * 0.059, Z * 0.049, throat, w, 19, 12, tex(268, 294))
    direction = V((s * 0.485, -0.875 if fore else 0.63, 0)).normalized()
    tangent = Z.cross(direction)
    q = c + direction * 0.052
    q.z = 0.042
    oval(q, X * 0.089, Y * 0.079, Z * 0.042, skin, w, 24, 12, tex(271, 296))
    count = 4 if fore else 5
    for j in range(count):
        index = j / (count - 1) - 0.5
        angle = index * 2.441
        reach = 0.228 - 0.292 * index**2
        tip = q + Q(Z, angle) @ direction * reach
        tip.z = 0.019
        mid = q.lerp(tip, 0.631) + tangent * (0.028 * index) + Z * 0.004

        def finger(t):
            return path([q, mid, tip], t)

        def toe_bind(t):
            return mix(palm, toes, ease(3 * t))

        tube(
            finger,
            lambda t: 0.032 - 0.019 * t + 0.004 * cos(t * 12),
            toe_bind,
            throat,
            18,
            10,
            lambda t, v: tex(273 + 14 * t, 304 + 3 * cos(tau * v)),
        )
        oval(
            mid,
            X * 0.026,
            Y * 0.025,
            Z * 0.018,
            skin,
            group(toes),
            12,
            7,
            tex(273, 304),
        )
        oval(
            tip,
            X * 0.023,
            Y * 0.023,
            Z * 0.019,
            throat,
            group(toes),
            14,
            8,
            tex(281, 309),
        )
        sphere(tip + Z * 0.018, 0.004, group(toes), pearl, 7)
h.finish("Keeper of the well")
counts = dict(Idle=102, Move=42, Attack=69, Hit=18, Victory=77, Yield=57)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    breath = idle * sin(p)
    hear = beat("Idle", 0.084, 0.292, 0.456, 0.775)
    wink = beat("Idle", 0.508, 0.546, 0.567, 0.612)
    move = float(name == "Move")
    stride = move * sin(p)
    sway = move * cos(p)
    cock = beat("Attack", 0.014, 0.241, 0.318, 0.489)
    rattle = beat("Attack", 0.171, 0.307, 0.345, 0.419)
    fling = beat("Attack", 0.313, 0.537, 0.561, 0.756)
    returnarc = beat("Attack", 0.566, 0.704, 0.75, 0.953)
    slow = beat("Attack", 0.727, 0.859, 0.888, 0.993)
    hit = beat("Hit", 0, 0.22, 0.276, 0.731)
    wince = beat("Hit", 0.127, 0.378, 0.493, 0.997)
    preen = beat("Victory", 0.043, 0.264, 0.692, 0.994)
    sing = beat("Victory", 0.214, 0.39, 0.41, 0.527) + beat(
        "Victory", 0.44, 0.594, 0.647, 0.783
    )
    bow = beat("Victory", 0.552, 0.782, 0.866, 0.997)
    buckle = beat("Yield", 0.021, 0.349, 0.396, 0.673)
    yieldpose = beat("Yield", 0.216, 0.979)
    sink = beat("Yield", 0.064, 0.853)
    shift = V(
        (
            0.008 * breath
            + 0.028 * sway
            - 0.038 * cock
            + 0.029 * returnarc
            + 0.046 * hit
            - 0.027 * preen
            + 0.059 * yieldpose,
            -0.031 * hear
            - 0.017 * stride
            + 0.052 * cock
            - 0.176 * fling
            + 0.058 * returnarc
            + 0.072 * hit
            - 0.041 * preen
            + 0.049 * sink,
            0.008 * breath
            + 0.014 * stride**2
            - 0.024 * cock
            - 0.018 * fling
            + 0.015 * returnarc
            - 0.046 * wince
            + 0.042 * preen
            - 0.025 * bow
            + 0.019 * buckle
            - 0.079 * sink,
        )
    )
    key("Root", Q(), shift)
    roll = (
        0.029 * breath
        + 0.083 * sway
        + 0.118 * hear
        - 0.139 * cock
        + 0.121 * rattle
        + 0.089 * returnarc
        - 0.211 * hit
        + 0.129 * preen
        - 0.175 * bow
        + 0.297 * yieldpose
    )
    barrel = Q(Y, roll) @ Q(
        X,
        0.017 * breath
        + 0.043 * stride
        - 0.071 * cock
        + 0.058 * fling
        - 0.091 * hit
        - 0.074 * preen
        + 0.084 * bow
        + 0.059 * sink,
    )
    key("Bucket", barrel)
    # The arch turns around both fixed eyes in the cooper's hoop.
    swing = (
        0.052 * breath
        + 0.114 * stride
        - 0.091 * hear
        - 0.548 * cock
        + 0.095 * rattle
        + 0.447 * fling
        - 0.289 * returnarc
        + 0.137 * slow
        - 0.284 * hit
        + 0.131 * wince
        - 0.194 * preen
        + 0.366 * sing
        + 0.17 * bow
        - 0.187 * buckle
        + 0.451 * yieldpose
    )
    handleq = Q(X, swing)
    key("Handle", handleq)
    key(
        "Coil",
        Q(
            X,
            0.043 * breath
            + 0.092 * stride
            - 0.074 * cock
            + 0.081 * fling
            - 0.12 * hit
            + 0.08 * sing
            - 0.092 * sink,
        ),
    )
    key("Key", Q())
    key("Bit", Q())
    nod = (
        0.053 * breath
        + 0.103 * stride
        - 0.16 * hear
        - 0.198 * cock
        + 0.253 * fling
        - 0.071 * returnarc
        - 0.218 * hit
        + 0.199 * wince
        - 0.289 * preen
        + 0.104 * sing
        + 0.198 * bow
        - 0.118 * buckle
        + 0.267 * yieldpose
    )
    neckq = Q(
        Z,
        0.049 * breath
        - 0.144 * sway
        + 0.214 * hear
        + 0.071 * cock
        - 0.054 * fling
        + 0.192 * hit
        - 0.187 * preen
        + 0.181 * bow
        + 0.232 * yieldpose,
    ) @ Q(X, nod)
    key("Neck", neckq)
    key(
        "Head",
        Q(
            Z,
            0.127 * hear
            - 0.056 * stride
            - 0.18 * cock
            + 0.118 * fling
            - 0.182 * hit
            + 0.126 * sing
            - 0.19 * bow
            + 0.18 * yieldpose,
        )
        @ Q(
            Y,
            0.036 * breath
            + 0.121 * hear
            - 0.143 * sway
            - 0.162 * cock
            + 0.164 * returnarc
            - 0.19 * hit
            + 0.151 * sing
            - 0.257 * sink,
        )
        @ Q(X, -nod * 0.47 + 0.183 * wince + 0.069 * sink),
    )
    key(
        "Jaw",
        Q(
            X,
            0.017 * (1 + breath) * idle
            + 0.037 * move
            + 0.163 * cock
            + 0.083 * fling
            + 0.286 * hit
            + 0.367 * sing
            + 0.147 * buckle
            + 0.057 * yieldpose,
        ),
    )
    key(
        "Throat",
        Q(
            X,
            0.071 * breath
            + 0.064 * stride
            + 0.084 * hear
            + 0.161 * cock
            - 0.11 * fling
            - 0.106 * hit
            + 0.197 * sing
            - 0.077 * yieldpose,
        ),
        Z
        * (
            0.016 * breath
            + 0.019 * stride
            - 0.027 * cock
            + 0.039 * hit
            - 0.036 * sing
            + 0.038 * sink
        ),
    )
    key("Blink", Q(), -Z * (0.031 * wink + 0.042 * hit + 0.029 * fling + 0.032 * sink))
    for s in sides:
        for j in range(3):
            wave = idle * sin(p * 2 + j * 0.49) + move * sin(p + j * 0.7)
            key(
                f"Gill.{s}.{j}",
                Q(
                    Z,
                    s
                    * (
                        0.082 * wave
                        + 0.167 * hear
                        + 0.312 * cock
                        - 0.36 * fling
                        + 0.178 * returnarc
                        - 0.298 * hit
                        + 0.273 * sing
                        - 0.343 * yieldpose
                    ),
                )
                @ Q(
                    X,
                    0.083 * wave
                    + 0.141 * hear
                    + 0.167 * preen
                    + 0.068 * bow
                    - 0.216 * sink,
                ),
            )
    # A diagonal pair stays planted while the other pair advances.
    for n, (a, b, c) in legs.items():
        s = 1 if n.endswith(".1") else -1
        fore = 1 if n.startswith("Front") else -1
        high = move * max(0, s * fore * cos(p)) ** 2
        pace = beat("Attack", 0.318, 0.441, 0.688, 0.877) + beat(
            "Victory", 0.062, 0.311, 0.514, 0.834
        )
        plant = beat("Attack", 0.324, 0.389, 0.414, 0.491) + beat(
            "Attack", 0.627, 0.693, 0.734, 0.812
        )
        tap = beat("Victory", 0.16, 0.249, 0.29, 0.358) + beat(
            "Victory", 0.519, 0.652, 0.696, 0.776
        )
        if fore == 1:
            high += plant + tap
        toe = V(
            (
                s * (0.03 * high + 0.071 * sink),
                -0.122 * s * fore * stride
                - (0.162 * pace if fore > 0 else 0)
                + 0.024 * sink,
                0.095 * high,
            )
        )
        top, low, extra = solve(a, b, c, a + shift, c + toe, Y * fore + X * 0.421 * s)
        key("Upper" + n, top, extra)
        key("Lower" + n, top.inverted() @ low)
        key("Palm" + n, low.inverted() @ Q(Z, s * 0.114 * high))
        key("Toes" + n, Q(X, -0.144 * high))
    # The tail must reach its loop over the top of the arch without
    # stretching individual links or leaving its root. Iterate in the
    # handle's moving frame, then back out toward the anchored coil.
    goal = bucket + barrel @ (pivot - bucket + handleq @ (tailpoints[-1] - pivot))
    points = [q.copy() for q in tailpoints]
    length = [(b - a).length for a, b in zip(points, points[1:])]
    for i in range(1, 8):
        points[i] += (
            X
            * sin(pi * i / 8)
            * (
                0.054 * idle * sin(p - i * 0.57)
                + 0.086 * move * sin(p - i * 0.53)
                + 0.131 * cock
                - 0.236 * fling
                + 0.231 * hit
                - 0.159 * sing
                + 0.063 * sink
            )
        )
    for _ in range(16):
        points[-1] = goal.copy()
        for j in range(7, -1, -1):
            points[j] = (
                points[j + 1] + (points[j] - points[j + 1]).normalized() * length[j]
            )
        points[0] = tailpoints[0].copy()
        for j in range(8):
            points[j + 1] = (
                points[j] + (points[j + 1] - points[j]).normalized() * length[j]
            )
    for j in range(8):
        q = (tailpoints[j + 1] - tailpoints[j]).rotation_difference(
            points[j + 1] - points[j]
        )
        key(f"Tail.{j}", q, points[j] - tailpoints[j])


bake(rig, counts.values(), pose)
