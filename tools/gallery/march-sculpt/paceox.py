"""Pace Ox · measured burden.
blender -t 1 -b -P paceox.py -- original.glb /tmp/pace_ox/model.glb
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
assert len(old.data.vertices) == 65477
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Pace Ox"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(2477)
rf = rng.uniform
sides = (-1, 1)
bones["pelvis"].name = "Root"
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/milestone_sleeper_colony/pace-ox-v1.png"
)
h.front = scale = paint("Drovers fleece", art)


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
    return x / 800, 1 - y / 691


root = V((0, 0.053, 1.131))
neck = V((0, -0.481, 1.318))
head = V((0, -1.094, 1.539))
tail = V((0, 1.119, 1.351))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.162
joint("Neck", neck, head, "Root")
joint("Head", head, head + F * 0.284 - Z * 0.135, "Neck")
jaw = head + V((0, -0.148, -0.093))
joint("Jaw", jaw, jaw + F * 0.275 - Z * 0.124, "Head")
joint("Tail", tail, tail + Y * 0.167 - Z * 0.476, "Root")
joint("Brush", tail + Y * 0.167 - Z * 0.476, tail + Y * 0.194 - Z * 0.839, "Tail")
load = V((0, 0.431, 1.64))
joint("Pack", load, load + Y * 0.462, "Root")
lamp = V((0.557, 0.199, 1.192))
joint("Lantern", lamp, lamp - Z * 0.334, "Root")
legs = {}
eyes = {}
for s in sides:
    k = f".{s}"
    p = head + X * s * 0.191
    joint("Ear" + k, p, p + X * s * 0.173 - Z * 0.033, "Head")
    eyes[s] = head + V((s * 0.151, -0.162, 0.029))
    joint("Blink" + k, eyes[s], eyes[s] + Z * 0.027, "Head")
    for f in sides:
        label = ("Fore" if f < 0 else "Hind") + k
        a, b, c = (
            (
                V((s * 0.221, -0.489, 1.084)),
                V((s * 0.274, -0.305, 0.561)),
                V((s * 0.297, -0.637 - 0.143 * s, 0.152)),
            )
            if f < 0
            else (
                V((s * 0.223, 0.749, 0.994)),
                V((s * 0.286, 1.032, 0.533)),
                V((s * 0.285, 0.772 + 0.137 * s, 0.152)),
            )
        )
        joint(label, a, b, "Root")
        joint(label + ".Lower", b, c, label)
        joint(label + ".Foot", c, c + F * 0.119 - Z * 0.095, label + ".Lower")
        legs[label] = a, b, c, s, f
    for i in range(3):
        p = V((0.433 * s, -0.08 + 0.448 * i, 1.173))
        joint(f"Hem.{i}" + k, p, p + Y * 0.106 - Z * 0.353, "Root")
stones = []
home = root + Z * 0.173
for i in range(4):
    p = head + V(((i - 1.5) * 0.291, 0.029, 0.194 - 0.033 * abs(i - 1.5)))
    height = [0.371, 0.556, 0.595, 0.389][i]
    stones.append((p, height))
    joint(f"Mile.{i+1}", p, p + Z * height, "Head")
    joint(f"Print.{i+1}", home, home + Z * 0.036, "Root")
h.sculpt()
rooted = group("Root")
face = group("Head")
fleece = layer("Cream wool", 0.787, 0.03)
mane = layer("Rough neck", 0.743, 0.041)
hide = layer("Oiled hide", 0.566, 0.081)
rock = layer("Mile marker", 0.69, 0.131)
red = layer("Madder cloth", 0.822, 0.018)
canvas = layer("Worn felt", 0.901, 0.014)
muzzle = layer("Warm nose", 0.411, 0.04)
hoof = layer("Cloven horn", 0.539, 0.114)
flax = ink("Flax", (0.379, 0.254, 0.154), 0.781)
beige = ink("Wool tips", (0.346, 0.278, 0.214), 0.734)
rust = ink("Madder", (0.194, 0.028, 0.017), 0.751)
greige = ink("Twine", (0.142, 0.076, 0.042), 0.683)
coal = ink("Fold", (0.024, 0.015, 0.01))
moss = ink("Yellow lichen", (0.244, 0.151, 0.031))
iris = ink("Hazel", (0.098, 0.033, 0.012), 0.227)
bone = ink("Milestone numerals", (0.759, 0.61, 0.382), 0.574)
carmine = ink("Marker stripe", (0.297, 0.054, 0.031), 0.77)
flame = ink("Wick", (0.997, 0.521, 0.102), 0.57, 0.08, 2.474)
glass = ink("Travellers lamp", (0.812, 0.269, 0.039), 0.19, 0.23, 0.535, 0.572)
printink = ink("Measure", (0.934, 0.452, 0.136), 0.474, 0.113, 1.37)
dust = ink("Hoofprint", (0.378, 0.115, 0.022), 0.672, 0.041, 0.64, 0.61)


# Shaggy body with individually combed guard fibers and ochre highlights.
def lock(p, d, r, w, shade=fleece, patch=None):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    phase = rf(0, tau)
    x, y = patch or (rf(421, 467), rf(181, 251))

    def curl(t):
        return (
            p
            + d * t
            + r * (a * 0.731 * sin(t * 8 + phase) + b * 0.617 * cos(t * 9 - phase)) * t
        )

    tube(
        curl,
        lambda t: r * (1 - t) ** 0.711 * (0.773 + 0.227 * sin(t * 11 + phase)),
        w,
        shade,
        7,
        5,
        lambda t, v: uv(x + 8 * cos(tau * v), y + 39 * t + 6 * sin(v * tau)),
    )
    if rng.random() < 0.417:
        tube(
            lambda t: curl(t) + a * r * (0.703 - 0.312 * t),
            lambda t: 0.0017 * (1 - t),
            w,
            rng.choice([beige, greige, flax]),
            6,
            3,
        )


stations = [
    (-0.867, 1.139, 0.269, 0.249),
    (-0.67, 1.171, 0.414, 0.469),
    (-0.437, 1.182, 0.477, 0.527),
    (-0.15, 1.111, 0.501, 0.536),
    (0.157, 1.064, 0.462, 0.519),
    (0.493, 1.069, 0.443, 0.488),
    (0.779, 1.104, 0.439, 0.492),
    (0.988, 1.108, 0.377, 0.421),
    (1.156, 1.092, 0.202, 0.229),
    (1.198, 1.072, 0.001, 0.003),
]


def trunk(t, v):
    y, z, r, d = profile(stations, t)
    a = v * tau
    return (
        V((r * sin(a), y, z + d * cos(a))),
        rooted,
        uv(399 + 27 * sin(a), 385 + 24 * t),
    )


grid(48, 47, trunk, scale)
for i in range(263):
    t, v = rf(0.014, 0.955), rf(0, 1)
    q, w, _ = trunk(t, v)
    if q.y > -0.184 and q.z > 0.967 and q.y < 0.976:
        continue
    lock(
        q,
        V((0.053 * sin(tau * v), rf(0.041, 0.151), rf(-0.167, -0.079))),
        rf(0.019, 0.046),
        w,
        mane,
    )


def throat(t, v):
    a = tau * v
    p = neck.lerp(head, t)
    y = 0.021 * sin(8 * a + t * 7)
    return (
        p
        + V(
            (
                (0.379 - 0.181 * t + y) * sin(a),
                0.094 * cos(a),
                (0.439 - 0.229 * t + y) * cos(a),
            )
        ),
        mix("Neck", "Head", ease((t - 0.531) * 2.13)),
        uv(502 + 25 * sin(a), 282 + 77 * t),
    )


grid(28, 37, throat, mane, True)
for i in range(227):
    t, v = rf(0.013, 0.942), rf(0.001, 0.991)
    q, w, _ = throat(t, v)
    d = V((0.062 * sin(tau * v), rf(0.013, 0.137), rf(-0.192, -0.092)))
    lock(q, d, rf(0.017, 0.044), w, fleece)


# Spade-shaped poll with angular zygoma and a split muzzle.
def skull(t, v):
    y, z, r, d = profile(
        [
            (-0.441, -0.206, 0.041, 0.051),
            (-0.389, -0.192, 0.126, 0.121),
            (-0.293, -0.091, 0.124, 0.132),
            (-0.182, -0.043, 0.182, 0.206),
            (-0.061, 0.019, 0.216, 0.234),
            (0.086, 0.038, 0.193, 0.223),
            (0.19, 0.006, 0.081, 0.092),
        ],
        t,
    )
    a = tau * v
    return (
        head + V((r * sin(a), y, z + d * cos(a))),
        face,
        uv(641 + 18 * sin(a), 324 - 88 * t),
    )


grid(31, 34, skull, scale)
nose = head + V((0, -0.42, -0.204))
oval(nose, X * 0.154, F * 0.086, Z * 0.098, muzzle, face, 27, 13, uv(684, 312))
w = group("Jaw")
oval(
    jaw + V((0, -0.116, -0.144)),
    X * 0.135,
    Y * 0.19,
    Z * 0.087,
    mane,
    w,
    19,
    13,
    uv(639, 311),
)
arc(
    [
        nose
        + X * x
        + F * (0.039 + 0.032 * cos(x * 12))
        - Z * (0.079 - 0.026 * sin(x * 11) ** 2)
        for x in [-0.127, -0.076, 0, 0.076, 0.127]
    ],
    0.0063,
    w,
    coal,
    18,
)
arc(
    [nose + d for d in (F * 0.069 - Z * 0.062, F * 0.085, F * 0.071 + Z * 0.041)],
    0.0038,
    face,
    greige,
)
for s in sides:
    k = f".{s}"
    n = (F + X * s * 0.538).normalized()
    x = Z.cross(n)
    p = nose + X * s * 0.081 + F * 0.066 + Z * 0.021
    oval(p, x * 0.032, n * 0.011, Z * 0.024, coal, face, 13, 8)
    ring(p + n * 0.004, x * 0.031, (Z + X * s * 0.51) * 0.025, 0.0067, face, greige, 17)
    q = eyes[s]
    n = (X * s * 0.807 + F * 0.589).normalized()
    x = Z.cross(n)
    oval(q, x * 0.058, n * 0.031, Z * 0.042, coal, face, 23, 12)
    oval(q + n * 0.018, x * 0.041, n * 0.021, Z * 0.024, iris, face, 21, 11)
    oval(q + n * 0.033, x * 0.023, n * 0.009, Z * 0.019, pupil, face, 16, 9)
    bead(q + n * 0.041 + x * 0.008 + Z * 0.006, 0.005, face, sun)

    def lid(t, sign):
        return (
            q
            + x * (t - 0.5) * 0.084
            + Z * (sign * 0.022 * sin(pi * t) + 0.013 * (t - 0.5) * s)
            + n * (0.019 + 0.016 * sin(pi * t))
        )

    for sign in sides:
        tube(lambda t: lid(t, sign), 0.0061, face, greige, 16, 6)

    def blink(t, v):
        return (
            q + Q(x, -1.243 * t) @ (lid(v, 1) - q) + n * 0.013,
            group("Blink" + k),
            uv(634 + 18 * v, 229 + 8 * t),
        )

    grid(8, 17, blink, mane)
    for j in range(22):
        q1 = q + V((s * 0.019, rf(-0.049, 0.081), rf(0.039, 0.096)))
        lock(q1, V((s * 0.013, 0.071, -0.026)), rf(0.009, 0.019), face, mane)
    p = head + X * s * 0.271
    w = group("Ear" + k)
    oval(p, X * 0.141, Y * 0.057, Z * 0.066, mane, w, 17, 9, uv(555, 249))
    oval(p + F * 0.046, X * 0.099, Y * 0.022, Z * 0.037, greige, w)
    for j in range(16):
        lock(
            p + V((s * rf(0.02, 0.08), rf(-0.05, 0.05), rf(-0.034, 0.034))),
            X * s * 0.092 + Y * 0.03 - Z * 0.063,
            0.018,
            w,
        )
for i in range(83):
    q = head + V((rf(-0.137, 0.137), rf(-0.162, 0.073), rf(0.145, 0.186)))
    lock(
        q,
        V((rf(-0.054, 0.054), rf(-0.202, -0.109), rf(-0.103, 0.032))),
        rf(0.019, 0.034),
        face,
    )
for j in range(34):
    q = nose + V((rf(-0.059, 0.059), rf(0.035, 0.13), -0.074))
    lock(q, V((rf(-0.024, 0.024), 0.043, rf(-0.104, -0.033))), 0.013, group("Jaw"))
# Four separate sandstone blocks. Numerals are inset in a vermilion band,
# read left to right from the front, with smaller duplicate cuts on reverse.
for i, (p, height) in enumerate(stones):
    w = group(f"Mile.{i+1}")
    x = p.x
    oval(
        p - Z * 0.019, X * 0.197, Y * 0.13, Z * 0.082, rock, face, 18, 11, uv(544, 137)
    )
    for a in range(23):
        lock(
            p + V((rf(-0.128, 0.128), rf(-0.106, 0.074), -0.032)),
            V((rf(-0.036, 0.036), -0.071, -0.029)),
            rf(0.011, 0.029),
            face,
        )

    def slab(t, v):
        z, r = profile(
            [
                (-0.056, 0.061),
                (0.019, 0.111),
                (0.288, 0.113),
                (0.794, 0.109),
                (0.94, 0.106),
                (0.997, 0.092),
                (1.011, 0.006),
            ],
            t,
        )
        a = tau * v
        sn, cs = sin(a), cos(a)

        def cut(k):
            return (1 if k > 0 else -1) * abs(k) ** 0.323

        return (
            p
            + V(
                (r * cut(sn), -0.691 * r * cut(cs), height * z + 0.012 * sin(a * 3) * z)
            ),
            w,
            uv(693 + 22 * sn, 169 - 117 * z),
        )

    start = len(h.faces)
    grid(21, 22, slab, rock)
    h.flat.update(range(start, len(h.faces)))
    for sign in sides:
        center = p + Z * height * 0.641 + F * 0.079 * sign

        def rule(t, v):
            return (
                center
                + X * (v - 0.5) * 0.204
                + Z * ((t - 0.5) * 0.098 + 0.003 * cos(11 * v + 4 * i)),
                w,
                (0, 0),
            )

        grid(2, 13, rule, carmine, sign < 0)
        for j in range(i + 1):
            q = center + X * (j - i * 0.5) * 0.036 + F * sign * 0.004
            arc(
                [q - Z * 0.034 - X * 0.006, q, q + Z * 0.032 + X * 0.006],
                0.0056,
                w,
                bone,
                4,
                5,
            )
    for j in range(27):
        t = rf(0.132, 0.878)
        if 0.395 < t < 0.491:
            continue
        q = slab(t, rf(0, 1))[0]
        bead(q, rf(0.002, 0.008), w, moss, 6)
# Split feet and shaggy fetlocks.
for label, (a, b, c, s, f) in legs.items():
    top, shin, toe = [group(label + n) for n in ("", ".Lower", ".Foot")]
    oval(a, X * 0.229, Y * 0.214, Z * 0.302, mane, top, 21, 14, uv(458, 407))
    for start, end, size, w in [(a, b, 0.164, top), (b, c, 0.107, shin)]:
        tube(
            lambda t: start.lerp(end, t),
            lambda t: size * (1 - 0.389 * t + 0.052 * cos(12 * t)),
            w,
            mane,
            17,
            16,
            lambda t, v: uv(451 + 19 * cos(v * tau), 426 + 52 * t),
        )
        for j in range(33):
            t = rf(0.02, 0.915)
            angle = rf(0, tau)
            d = V((sin(angle), cos(angle), 0))
            p = start.lerp(end, t) + d * size * (1 - 0.46 * t)
            lock(p, d * 0.031 - Z * rf(0.065, 0.118), rf(0.011, 0.026), w, mane)
    oval(b, X * 0.119, Y * 0.123, Z * 0.139, mane, shin, 15, 9, uv(472, 487))
    oval(c, X * 0.086, Y * 0.102, Z * 0.094, mane, toe, 13, 9, uv(514, 552))
    for side in sides:

        def foot(t, v):
            z, r, d = profile(
                [
                    (0, 0.006, 0.057),
                    (0.001, 0.063, 0.08),
                    (0.046, 0.064, 0.079),
                    (0.099, 0.059, 0.039),
                    (0.146, 0.043, 0.011),
                    (0.163, 0.021, 0.006),
                ],
                t,
            )
            a = tau * v
            return (
                c
                + V(
                    (
                        side * (0.061 - 0.029 * t) + r * sin(a),
                        -d - 1.82 * r * cos(a),
                        max(0.0004, z) - 0.152,
                    )
                ),
                toe,
                uv(528 + 17 * sin(a), 633 - 25 * t),
            )

        grid(13, 15, foot, hoof)
        tube(lambda t: foot(0.287, t)[0], 0.004, toe, coal, 17, 5)
    for j in range(27):
        a = rf(0, tau)
        lock(
            c + X * 0.076 * cos(a) + Y * 0.081 * sin(a) + Z * 0.035,
            V((0.045 * cos(a), 0.051 * sin(a), -0.089)),
            0.017,
            toe,
            mane,
        )


# Packed bedroll, harness and red caparison. Three weighted leaves each side.
def rope(points, r, w, twists):
    for j in range(3):

        def ply(t):
            p = path(points, t)
            n = (
                path(points, min(1, t + 0.001)) - path(points, max(0, t - 0.001))
            ).normalized()
            a = X if abs(n.x) < 0.96 else Z
            d = n.cross(a).normalized()
            b = n.cross(d)
            phi = tau * (t * twists + j / 3)
            return p + r * 0.511 * (d * cos(phi) + b * sin(phi))

        tube(ply, r * 0.53, w, [greige, flax, greige][j], int(twists * 6), 5)


def clasp(c, d, x, y, w):
    tube(
        lambda t: c
        + d * (x * (sin(tau * t) * 1.5 - 0.5 * sin(tau * t) ** 3))
        + Z * (y * (cos(tau * t) * 1.5 - 0.5 * cos(tau * t) ** 3)),
        0.006,
        w,
        bronze,
        22,
        5,
    )
    arc([c - Z * y, c, c + Z * 0.013], 0.004, w, brass, 3)


for s in sides:
    k = f".{s}"

    def cover(t, v):
        y = -0.296 + 1.329 * v
        a = t * 1.606
        x = (0.522 + 0.026 * cos(18 * v)) * sin(a)
        z = 1.076 + 0.586 * cos(a) + 0.042 * cos(7 * v)
        w = rooted
        if t > 0.72:
            u = (t - 0.72) / 0.28
            z -= u * (0.219 + 0.06 * sin(21 * v) + 0.018 * cos(77 * v))
            x += 0.018 * sin(22 * v + t * 12)
            w = mix("Root", f"Hem.{min(2,int(v*3))}" + k, ease(u))
        return V((x * s, y, z)), w, uv(269 + 29 * cos(7 * v), 162 + 116 * t)

    grid(29, 59, cover, red, s < 0)
    for t in [0.286, 0.91, 0.953]:
        tube(
            lambda v: cover(t, v)[0] + X * s * 0.004,
            0.0044,
            lambda v: cover(t, v)[1],
            flax if t > 0.94 else rust,
            58,
            5,
        )
    for i in range(59):
        q, w, _ = cover(1, i / 59)
        d = V((s * rf(-0.012, 0.017), rf(-0.033, 0.04), rf(-0.119, -0.023)))
        arc(
            [q, q + d * 0.719 + X * 0.018, q + d],
            lambda t: 0.0041 * (1 - t),
            w,
            greige if i % 3 else flax,
            5,
            4,
        )
    for v in [0.044, 0.416, 0.806]:

        def harness(t, u):
            p, w, _ = cover(t, v + (u - 0.5) * 0.073)
            return (
                p + V((s * 0.028 * sin(t * 1.571), 0, 0.028 * cos(t * 1.571))),
                rooted,
                uv(353 + 12 * u, 257 + 72 * t),
            )

        grid(19, 6, harness, hide, s < 0)
        for u in [0, 1]:
            tube(lambda t: harness(t, u)[0], 0.0041, rooted, greige, 22, 5)
        clasp(harness(0.782, 0.5)[0] + X * s * 0.016, Y, 0.053, 0.049, rooted)
        for i in range(8):
            bead(harness(0.216 + 0.067 * i, 0.5)[0], 0.0064, rooted, bronze, 7)
    rope(
        [cover(t, 0.113)[0] + X * s * 0.046 for t in [0, 0.286, 0.647, 0.795, 0.991]],
        0.021,
        rooted,
        18,
    )
    rope(
        [
            V((s * x, y, z))
            for x, y, z in [
                (0.54, 0.221, 1.362),
                (0.603, 0.386, 1.025),
                (0.592, 0.668, 0.956),
                (0.549, 0.881, 1.244),
            ]
        ],
        0.023,
        rooted,
        23,
    )
    strap = [
        V((s * x, y, z))
        for x, y, z in [
            (0.446, -0.258, 1.46),
            (0.531, -0.446, 1.245),
            (0.398, -0.696, 1.064),
            (0.291, -0.827, 0.903),
            (0.024, -0.857, 0.857),
        ]
    ]
    tube(
        lambda t: path(strap, t),
        0.048,
        rooted,
        hide,
        18,
        11,
        lambda t, v: uv(378 + 11 * sin(v * tau), 286 + 31 * t),
    )
    clasp(strap[1] + X * s * 0.053, Y, 0.043, 0.048, rooted)

    # Gold-threaded pollard emblem follows the cloth surface.
    def twig(a, b):
        tube(
            lambda t: cover(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)[0]
            + X * s * 0.006,
            0.0036,
            rooted,
            flax,
            11,
            4,
        )

    twig((0.432, 0.239), (0.849, 0.239))
    for sign in sides:
        for i in range(4):
            t = 0.518 + 0.076 * i
            end = (t - 0.089, 0.239 + sign * 0.077)
            twig((t, 0.239), end)
            twig((t - 0.048, 0.239 + sign * 0.043), (t - 0.119, 0.239 + sign * 0.041))
            twig((t - 0.061, 0.239 + sign * 0.052), (t - 0.034, 0.239 + sign * 0.084))
q = load + Z * 0.083
w = group("Pack")
tube(
    lambda t: q + X * (t - 0.5) * 0.913,
    0.135,
    w,
    canvas,
    32,
    29,
    lambda t, v: uv(173 + 33 * sin(v * tau), 145 + 27 * t),
)
for s in sides:
    c = q + X * s * 0.457
    oval(c, X * 0.015, Y * 0.135, Z * 0.135, canvas, w, 23, 14, uv(173, 155))
    tube(
        lambda t: c
        + X * s * 0.017
        + (Y * sin(4 * pi * t) + Z * cos(4 * pi * t)) * (0.013 + 0.12 * t),
        0.009,
        w,
        greige,
        36,
        6,
    )
    for dx in [0.255, 0.281]:
        ring(q + X * dx * s, Y * 0.141, Z * 0.141, 0.013, w, greige)
# Suspended lantern inside an embossed bronze cage.
w = group("Lantern")
c = lamp - Z * 0.211
ring(lamp, Y * 0.042, Z * 0.044, 0.009, rooted, bronze)
arc([lamp, lamp - Z * 0.11], 0.011, w, bronze)
for z, r in [(-0.128, 0.077), (-0.096, 0.091), (0.076, 0.077), (0.114, 0.054)]:
    ring(c + Z * z, Y * r, X * r, 0.009, w, bronze)
for i in range(8):
    a = tau * i / 8
    d = X * sin(a) + Y * cos(a)
    arc(
        [
            c - Z * 0.125 + d * 0.08,
            c - Z * 0.035 + d * 0.095,
            c + Z * 0.047 + d * 0.083,
            c + Z * 0.113 + d * 0.043,
        ],
        0.0056,
        w,
        bronze,
        11,
        5,
    )
oval(c, X * 0.087, Y * 0.087, Z * 0.119, glass, w, 21, 13)
oval(c - Z * 0.034, X * 0.043, Y * 0.043, Z * 0.074, flame, w, 15, 9)
oval(c - Z * 0.118, X * 0.089, Y * 0.089, Z * 0.037, bronze, w)
oval(c + Z * 0.114, X * 0.061, Y * 0.061, Z * 0.029, bronze, w)
bead(c - Z * 0.169, 0.021, w, brass)


# Tail and split switch.
def swish(t):
    return tail + V((0.068 * sin(7 * t), 0.229 * sin(t * 2), -0.918 * t))


def hair(t):
    return mix("Tail", "Brush", ease((t - 0.331) / 0.269))


tube(
    swish,
    lambda t: 0.056 - 0.024 * t,
    hair,
    mane,
    22,
    12,
    lambda t, v: uv(87 + 7 * sin(v * tau), 298 + 117 * t),
)
for i in range(89):
    t = rf(0.523, 0.936)
    p = swish(t) + V((rf(-0.047, 0.047), rf(-0.041, 0.041), 0))
    lock(p, V((rf(-0.041, 0.041), 0.062, -0.179)), rf(0.016, 0.033), hair(t), mane)
for i in range(4):
    w = group(f"Print.{i+1}")
    mark = len(h.verts)
    for s in sides:
        c = home + X * s * 0.068

        def pad(t, v):
            a = tau * v
            return (
                c
                + t
                * (X * 0.053 * cos(a) + Y * 0.128 * sin(a) + X * s * 0.023 * sin(a)),
                w,
                (0, 0),
            )

        grid(4, 23, pad, dust, True)
        tube(lambda t: pad(1, t)[0], 0.006, w, printink, 23)
        bead(c + Y * 0.157, 0.017, w, printink)
    for j in range(mark, len(h.verts)):
        h.verts[j] = home + (h.verts[j] - home) * 0.05
for p in h.verts:
    p.z = max(0.0004, p.z)
h.finish("Fourth measure")
counts = (116, 48, 96, 25, 104, 76)


def pose(name, t, p, key, beat):
    idle = sin(p) * (name == "Idle")
    walk = name == "Move"
    sway = sin(p) * walk
    bob = sin(2 * p) * walk
    sniff = beat("Idle", 0.116, 0.309, 0.427, 0.714)

    def at(*frames):
        return beat("Attack", *(v / 96 for v in frames))

    clack = at(11, 18, 18, 25)
    cock = at(1, 13, 16, 28)
    lower = at(17, 36, 48, 66)
    rush = at(29, 47, 52, 84)
    drive = at(38, 47, 48, 57)
    lift = at(48, 59, 61, 78)
    thud = (
        at(19, 21, 21, 24)
        + at(24, 26, 26, 29)
        + at(29, 31, 31, 34)
        + at(34, 36, 36, 39)
    )
    shock = beat("Hit", 0, 0.16, 0.231, 0.52)
    pain = beat("Hit", 0.169, 0.468, 0.52, 1)
    salute = beat("Victory", 0.062, 0.276, 0.53, 0.765)
    nod = beat("Victory", 0.469, 0.641, 0.719, 0.966)
    kneel = beat("Yield", 0.049, 0.687)
    sink = beat("Yield", 0.316, 0.871)
    end = beat("Yield", 0.712, 0.961)
    blink = (
        beat("Idle", 0.181, 0.203, 0.223, 0.249)
        + beat("Idle", 0.753, 0.778, 0.802, 0.849)
        + beat("Hit", 0.041, 0.141, 0.271, 0.596)
        + end
    )
    shift = V(
        (
            0.022 * sway
            + 0.027 * idle
            + 0.036 * cock
            + 0.069 * shock
            - 0.046 * pain
            - 0.082 * sink,
            0.066 * cock
            - 0.761 * rush
            - 0.047 * drive
            + 0.113 * shock
            + 0.066 * pain
            + 0.073 * nod
            + 0.091 * kneel,
            0.018 * idle
            - 0.032 * walk
            + 0.024 * bob
            - 0.041 * cock
            - 0.064 * lower
            - 0.064 * drive
            - 0.012 * thud
            - 0.118 * shock
            - 0.052 * pain
            + 0.032 * salute
            - 0.079 * nod
            - 0.243 * kneel
            - 0.136 * sink,
        )
    )
    bodyQ = (
        Q(
            Z,
            0.031 * idle
            + 0.044 * sway
            + 0.089 * shock
            + 0.078 * pain
            - 0.133 * salute
            + 0.069 * kneel,
        )
        @ Q(Y, 0.039 * sway + 0.043 * shock - 0.073 * pain - 0.138 * sink)
        @ Q(
            X,
            0.028 * bob
            + 0.073 * lower
            + 0.035 * drive
            - 0.076 * lift
            - 0.117 * shock
            + 0.104 * pain
            - 0.065 * salute
            + 0.08 * nod
            + 0.149 * kneel,
        )
    )
    key("Root", bodyQ, shift)
    key(
        "Neck",
        Q(
            X,
            0.024 * idle
            + 0.166 * sniff
            + 0.049 * bob
            - 0.117 * cock
            + 0.316 * lower
            + 0.065 * drive
            - 0.133 * lift
            - 0.103 * shock
            + 0.185 * pain
            - 0.212 * salute
            + 0.173 * nod
            + 0.184 * kneel,
        )
        @ Q(
            Z,
            -0.21 * sniff
            + 0.06 * sway
            + 0.063 * cock
            + 0.136 * shock
            + 0.197 * salute
            - 0.062 * nod
            + 0.181 * end,
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.034 * idle
            + 0.087 * sniff
            + 0.056 * bob
            - 0.098 * cock
            + 0.71 * lower
            + 0.167 * drive
            - 0.197 * lift
            - 0.169 * shock
            + 0.122 * pain
            - 0.266 * salute
            + 0.267 * nod
            + 0.386 * sink
            + 0.138 * end,
        )
        @ Q(
            Y,
            0.058 * sway
            + 0.126 * sniff
            - 0.12 * shock
            + 0.041 * pain
            + 0.082 * nod
            - 0.127 * end,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.026 * idle
            + 0.048 * sniff
            + 0.061 * walk
            + 0.123 * cock
            + 0.17 * lift
            + 0.162 * shock
            + 0.13 * pain
            + 0.174 * salute
            + 0.072 * nod
            + 0.107 * sink,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.021 * idle
            - 0.036 * bob
            + 0.038 * thud
            - 0.128 * drive
            + 0.126 * lift
            + 0.071 * shock
            + 0.073 * nod
            + 0.13 * kneel,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            0.128 * idle
            + 0.278 * sway
            + 0.096 * thud
            + 0.471 * rush
            - 0.684 * drive
            + 0.338 * lift
            - 0.292 * shock
            + 0.163 * pain
            - 0.195 * salute
            + 0.187 * nod
            + 0.041 * end,
        )
        @ Q(Y, -0.115 - 0.106 * walk - 0.191 * shock - 0.188 * salute - 0.275 * sink),
    )
    key(
        "Tail",
        Q(
            X,
            0.044 * idle
            + 0.115 * walk
            + 0.192 * lower
            + 0.118 * shock
            + 0.244 * salute
            - 0.108 * kneel,
        )
        @ Q(
            Y,
            0.144 * idle
            + 0.21 * sway
            + 0.178 * drive
            - 0.268 * shock
            + 0.439 * nod
            + 0.365 * sink,
        ),
    )
    key(
        "Brush",
        Q(
            Y,
            0.207 * idle
            + 0.214 * sniff
            - 0.171 * sway
            + 0.149 * thud
            + 0.119 * drive
            + 0.217 * shock
            + 0.188 * salute
            - 0.221 * nod
            + 0.437 * sink,
        )
        @ Q(X, 0.141 * walk + 0.119 * lower + 0.109 * kneel),
    )
    for s in sides:
        k = f".{s}"
        key("Blink" + k, Q((X * 0.589 + Y * s * 0.807).normalized(), 1.153 * blink))
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.109 * idle
                    + 0.099 * bob
                    + 0.229 * cock
                    - 0.251 * lower
                    + 0.141 * lift
                    + 0.214 * pain
                    + 0.294 * salute
                    + 0.228 * kneel
                ),
            )
            @ Q(Z, s * (0.221 * sniff + 0.181 * thud + 0.29 * shock + 0.062 * nod)),
        )
        for i in range(3):
            key(
                f"Hem.{i}" + k,
                Q(
                    X,
                    (
                        0.17 * sway
                        + 0.031 * idle
                        + 0.147 * rush
                        + 0.117 * drive
                        - 0.182 * lift
                        + 0.073 * shock
                        + 0.123 * salute
                        + 0.271 * sink
                    )
                    * (1 - 0.159 * i),
                )
                @ Q(Y, -s * (0.081 * walk + 0.084 * drive + 0.151 * sink)),
            )
    for i, (base, hgt) in enumerate(stones):
        dx = i - 1.5
        key(
            f"Mile.{i+1}",
            Q(
                Y,
                dx
                * (
                    0.041
                    - 0.041 * clack
                    + 0.008 * bob
                    + 0.009 * idle
                    + 0.016 * shock
                    + 0.012 * salute
                ),
            ),
            X * (-dx * 0.069 * clack),
        )
        v = max(0.001, at(18 + i * 5, 21 + i * 5, 43 + i * 3, 51 + i * 3))
        label = f"Print.{i+1}"
        dest = V((-0.14 if i % 2 == 0 else 0.14, -1.28 - 0.41 * i, 0.055))
        key(
            label,
            bodyQ.inverted(),
            (
                bodyQ.inverted() @ (dest - root - shift) - (home - root)
                if v > 0.001
                else V()
            ),
        )
        bone = rig.pose.bones[label]
        bone.scale = (20 * v,) * 3
        bone.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )
    for label, (a, b, c, s, f) in legs.items():
        # Four-beat gait. Each hoof spends five eighths of a cycle bearing weight.
        u = (t + (0.5 if s > 0 else 0) + (0.25 if f < 0 else 0)) % 1
        v = u / 0.375
        travel = 0.194 * (
            (1 - 2 * ease(v) + 1.2 * v * (v - 1) * (2 * v - 1))
            if v < 1
            else (2 * (u - 0.375) / 0.625 - 1)
        )
        height = 0.119 * walk * max(0, sin(pi * v)) if v < 1 else 0
        j = 0 if s * f > 0 else 1
        start = 29 + j * 9
        back = 60 + j * 9
        forward = at(start, start + 9, back, back + 9)
        step = at(start, start + 4, start + 4, start + 9) + at(
            back, back + 5, back + 5, back + 9
        )
        height += (
            0.139 * step
            + 0.099 * salute * (s > 0 and f < 0)
            + 0.074 * shock * (s < 0 and f < 0)
        )
        target = c + V(
            (
                s * (0.086 * kneel + 0.08 * sink),
                travel * walk - 0.748 * forward + 0.139 * kneel * f,
                height,
            )
        )
        top, bottom, offset = solve(
            a,
            b,
            c,
            root + shift + bodyQ @ (a - root),
            target,
            Y + X * s * (0.314 + 0.474 * kneel),
        )
        key(label, bodyQ.inverted() @ top, bodyQ.inverted() @ offset)
        key(label + ".Lower", top.inverted() @ bottom)
        key(label + ".Foot", bottom.inverted() @ Q(X, -0.721 * height))


bake(rig, counts, pose)
