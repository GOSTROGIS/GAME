"""Font Bearer · the basin that overflows, Drowned Parish.
blender -t 1 -b -P font.py -- original.glb /tmp/font_bearer/model.glb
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

old = bpy.data.objects["Painted drowned vestment fittings"]
assert old.find_armature().data.bones.get("font")
rig = h.rig = old.find_armature()
for o in list(bpy.context.scene.objects):
    if o.type == "MESH":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = rig
rig.name = "Font Bearer"
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for bone in list(bones):
    if bone.name != "pelvis":
        bones.remove(bone)
F = -Y
rng = random.Random(1887)
rf = rng.uniform
sides = (-1, 1)
root = V((0, 0.025, 1.082))
bones["pelvis"].name = "Root"
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.124
chest = V((0, 0.034, 1.247))
bowl = V((0, 0, 2.021))
neck = bowl + F * 0.018 - Z * 0.059
head = V((-0.012, -0.103, 2.242))
halo = V((0, 0.029, 2.238))
joint("Spine", chest, chest + Z * 0.48, "Root")
joint("Font", bowl - Z * 0.142, bowl, "Spine")
joint("Water", bowl, bowl + Z * 0.085, "Font")
joint("Neck", neck, head, "Font")
joint("Head", head, head + Z * 0.112, "Neck")
joint("Halo", halo, halo + Z * 0.107, "Font")
arms = {}
legs = {}
trains = {}
for s in sides:
    k = f".{s}"
    a, b, c = arms[s] = (
        V((s * 0.284, 0.013, 1.782)),
        V((s * 0.438, -0.04, 1.42 + 0.038 * s)),
        V((s * 0.507, -0.428, 1.231 - 0.032 * s)),
    )
    joint("Arm" + k, a, b, "Spine")
    joint("Forearm" + k, b, c, "Arm" + k)
    joint("Hand" + k, c, c + F * 0.119, "Forearm" + k)
    joint("Fingers" + k, c + F * 0.107, c + F * 0.235, "Hand" + k)
    joint("Cuff" + k, b, b - Z * 0.274, "Forearm" + k)
    p, q, r = legs[s] = (
        V((0.119 * s, 0.032, 1.078)),
        V((0.112 * s, -0.109 * s - 0.043, 0.662)),
        V((0.094 * s, -0.147 * s, 0.118)),
    )
    joint("Thigh" + k, p, q, "Root")
    joint("Shin" + k, q, r, "Thigh" + k)
    joint("Foot" + k, r, r + F * 0.163, "Shin" + k)
for j in range(12):
    a = j * tau / 12
    # Split train, leaving the forward shin and toes exposed.
    for row in range(2):
        p = (
            V((0.236 * sin(a), -0.163 * cos(a), 1.298))
            if not row
            else V((0.326 * sin(a), -0.208 * cos(a) + 0.088, 0.764))
        )
        joint(
            f"Train.{j}.{row}", p, p - Z * 0.214, "Root" if not row else f"Train.{j}.0"
        )
for i in range(14):
    p = V((0.096 * cos(tau * i / 14), -0.32, 2))
    joint(f"Stream.{i}", p, p + F * 0.071, "Root")
for i in range(3):
    joint(f"Pool.{i}", V((0, -1.8, 0.021)), V((0, -1.8, 0.101)), "Root")
h.sculpt()
master = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/drowned-parish/font-bearer-v1.png"
)
h.front = feathers = paint("Drowned parish", master)


def tex(x, y):
    return x / 512, 1 - y / 768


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


robe = layer("Sunken brocade", 0.623, 0.116)
skin = layer("Marbled skin", 0.372, 0.07)
body = layer("Silt in the joints", 0.446, 0.118)
bone = layer("Ministry ribs", 0.438, 0.473)
deep = pbr("Depth", (0.009, 0.013, 0.016))
tin = pbr("Pewter", (0.084, 0.081, 0.073), 0.383, 0.464)
ash = pbr("Calcite", (0.192, 0.179, 0.156), 0.441)
jade = pbr("Verdigris", (0.034, 0.076, 0.069), 0.381, 0.287)
brass = pbr("Faded brass", (0.256, 0.152, 0.066), 0.392, 0.647)
gold = pbr("Gilt thread", (0.499, 0.324, 0.143), 0.327, 0.608)
tarnish = pbr("Black bronze", (0.071, 0.042, 0.022), 0.492, 0.451)
black = pbr("Fissure", (0.008, 0.006, 0.007))
silver = pbr("Droplet", (0.288, 0.374, 0.414), 0.278, 0.647)
shine = pbr("Scale glint", (0.546, 0.693, 0.821), 0.135, 0.391)


def film(title, tint, alpha, emission):
    m = pbr(title, tint)
    m.use_nodes = True
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = 0.167
    node.inputs["Base Color"].default_value = (*tint, 1)
    node.inputs["Alpha"].default_value = alpha
    node.inputs["Emission Strength"].default_value = emission
    node.inputs["Emission Color"].default_value = (*tint, 1)
    m.surface_render_method = "BLENDED"
    return m


glass = film("Air in water", (0.153, 0.247, 0.316), 0.213, 0.131)
water = film("Compline", (0.048, 0.119, 0.149), 0.406, 0.181)
spark = film("Bubble spark", (0.596, 0.838, 0.974), 0.941, 0.654)
shaft = film("Silver benediction", (0.239, 0.454, 0.574), 0.785, 0.292)
torso = group("Spine")
hip = group("Root")
face = group("Head")


def arc(points, r, w, m, n=11, k=6):
    tube(lambda t: path(points, t), r, w, m, n, k)


def ring(c, a, b, r, w, m, n=22, k=6):
    tube(lambda v: c + a * cos(v * tau) + b * sin(v * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def stream(p, l, w):
    arc(
        [p, p - Z * l * 0.37 + X * 0.002, p - Z * l],
        lambda t: 0.0018 * (1 - t) ** 0.7 + 0.00037,
        w,
        water,
        9,
        4,
    )
    for i in range(3):
        q = p - Z * l * rf(0.14, 0.97)
        r = rf(0.0018, 0.0047)
        oval(q, X * r, Y * r, Z * r * 1.61, glass, w, 6, 4)
        bead(q + F * r * 0.79, r * 0.41, w, shine, 6)
    oval(p - Z * l, X * 0.0031, Y * 0.0031, Z * 0.0062, silver, w, 7, 5)


# A curved, eyeless mineral mask. Pitting, branching enamel cracks, a high
# reflected brow and a narrow lower face preserve the blank painting.
def mask(t, v):
    a = tau * v
    z, r, d, offset = profile(
        [
            (-0.137, 0.004, 0.014, -0.044),
            (-0.119, 0.044, 0.061, -0.037),
            (-0.077, 0.071, 0.093, -0.027),
            (-0.009, 0.091, 0.107, -0.011),
            (0.037, 0.086, 0.104, 0.002),
            (0.079, 0.062, 0.071, 0.004),
            (0.112, 0.0001, 0.0001, 0.009),
        ],
        t,
    )
    return (
        head + V((r * sin(a), offset - d * cos(a), z)),
        face,
        tex(224 + 20 * sin(a), 102 - 44 * t - 4 * cos(a)),
    )


grid(38, 37, mask, skin)
for i in range(18):
    t = rf(0.12, 0.861)
    a = rf(-0.5, 0.5)
    for j in range(4):
        p = mask(t, a)[0]
        t = max(0.12, min(0.914, t + rf(-0.076, 0.081)))
        a += rf(-0.053, 0.051)
        q = mask(t, a)[0]
        arc(
            [p, p.lerp(q, 0.57) + Z * 0.0016, q],
            0.00082,
            face,
            black if j < 3 else brass,
            4,
            3,
        )
    bead(q, rf(0.0009, 0.0027), face, ash, 6)
for i in range(26):
    p = mask(rf(0.068, 0.837), rf(-0.43, 0.43))[0]
    bead(p, rf(0.0016, 0.0034), face, tin, 6)
# Three independent circlets behind the head carry votive spines and beads.
w = group("Halo")
for i, r in enumerate([0.162, 0.189, 0.211]):
    ring(
        halo + Y * 0.009 * i,
        X * r,
        Z * r,
        0.004 + 0.001 * i,
        w,
        [brass, tarnish, gold][i],
        61,
        6,
    )
for i in range(35):
    a = tau * i / 35
    n = X * cos(a) + Z * sin(a)
    v = Y.cross(n)
    p = halo + n * 0.19
    d = rf(0.026, 0.056)
    arc(
        [p - n * 0.029, p + v * 0.017 + Y * 0.011, p + n * d + v * 0.036 + Y * 0.013],
        lambda t: 0.0046 * (1 - t) + 0.00065,
        w,
        brass,
        9,
        5,
    )
    bead(p, 0.006, w, jade)
    bead(p + n * 0.022 + Y * 0.014, 0.0048, w, shine if i % 4 == 0 else gold)
    if abs(cos(a)) > 0.817 and i % 2:
        stream(p, rf(0.081, 0.254), w)
# Wet neck roots break the surface of the water, with a narrow return
# joining the submerged front of the mask and the tufts behind the head.
tube(
    lambda u: neck.lerp(head, u),
    lambda t: 0.045 + 0.081 * (1 - t) ** 2,
    group("Neck"),
    body,
    34,
    26,
    lambda u, v: tex(237 + 9 * sin(v * tau), 143 - 37 * u),
)
for j in range(23):
    a = tau * j / 23
    d = X * sin(a) + Y * cos(a)

    def sinew(t):
        return (
            neck.lerp(head, t)
            + d * (0.029 + 0.023 * (1 - t) + 0.143 * (1 - t) ** 4)
            + Y * 0.074 * (1 - t) ** 2
            + X * 0.005 * sin(13 * t + j)
        )

    tube(
        sinew,
        lambda t: 0.014 - 0.0091 * t + sin(11 * t + j) * 0.003,
        group("Neck"),
        body,
        19,
        7,
        lambda u, v: tex(233 + 8 * u, 119 + 11 * v),
    )
    if j % 3 == 0:
        stream(sinew(0.69), 0.104, group("Neck"))
for j in range(4):
    # Four fine courses of engraved pewter disappear into the dark nape.
    def engraved(t):
        return mask(0.438 + 0.133 * j + 0.088 * cos(t * tau + 0.431 * j), t)[0]

    tube(engraved, 0.00139, face, tin if j % 2 else tarnish, 63, 5)
cup = group("Font")
liquid = group("Water")


def rim(t, z=0, r=0):
    a = tau * t
    return bowl + X * (0.479 + r) * sin(a) + F * (0.378 + r) * cos(a) + Z * z


# Elliptical stone with a returned rim, cut grooves and a full dark
# underside. Raised bronze straps pick up the weight behind the ribs.
courses = [
    (-0.28, -0.212),
    (-0.236, -0.119),
    (-0.176, -0.09),
    (-0.143, -0.055),
    (-0.11, -0.048),
    (-0.095, -0.034),
    (-0.091, -0.015),
    (-0.079, -0.012),
    (-0.071, -0.024),
    (-0.052, -0.011),
    (-0.046, 0.003),
    (-0.021, 0.005),
    (-0.016, -0.004),
    (-0.006, -0.004),
    (0.004, 0.004),
    (0.031, 0.004),
    (0.036, -0.003),
    (0.037, -0.042),
    (0.026, -0.051),
    (-0.071, -0.056),
    (-0.124, -0.121),
    (-0.134, -0.23),
]


def masonry(u, v):
    z, r = profile(courses, u)
    return (
        rim(v, z, r),
        cup,
        tex(
            227 + 83 * sin(4 * v * tau) + 16 * sin(13 * v),
            208 - 28 * u + 4 * sin(tau * v),
        ),
    )


grid(77, 116, masonry, bone)
for z, r in [
    (-0.091, -0.019),
    (-0.066, -0.022),
    (-0.044, 0.003),
    (0.035, 0),
    (0.032, -0.049),
]:
    tube(lambda t: rim(t, z, r), 0.0033, cup, tarnish if z < 0 else brass, 104, 6)
for i in range(57):
    u = i / 57

    def jointline(t):
        return rim(u + 0.0012 * sin(7 * t + i), 0.038 - 0.003 * sin(t * pi), -0.044 * t)

    tube(jointline, 0.0018, cup, deep, 7, 4)
    bead(rim(u, -0.034, 0.005), 0.0051, cup, brass if i % 5 else ash, 7)
    if i % 4 == 1:
        arc(
            [rim(u, -0.068, -0.021), rim(u, -0.164, -0.052), rim(u, -0.24, -0.107)],
            0.012,
            cup,
            tarnish,
        )
    if i % 3 == 0:
        stream(rim(u, 0.029, 0.003), rf(0.129, 0.357), cup)


# The reflected surface has a continuous porcelain bottom and a
# semitransparent rippling layer above the submerged neck.
def surface(t, v, rise=0.0):
    a = tau * v
    x = sin(a) * 0.436 * t
    y = -cos(a) * 0.333 * t
    p = bowl + V(
        (
            x,
            y,
            -0.011
            + rise
            + 0.0034 * sin(t * 51 + 1.7 * sin(4 * a))
            + 0.0014 * cos(t * 23 - a),
        )
    )
    return p, liquid, tex(271 + 83 * sin(a) * t, 141 + 16 * cos(a) * t - 9 * sin(a) * t)


grid(41, 84, surface, body)
grid(29, 84, lambda t, v: surface(t, v, 0.005), water)
for i in range(38):
    u = rf(0.37, 0.964)
    a = rf(0, 1)
    length = rf(0.023, 0.144)
    tube(
        lambda t: surface(u, a + length * t, 0.009)[0],
        lambda t: 0.00191 * sin(pi * t),
        liquid,
        shine,
        13,
        4,
    )
for i in range(93):
    p = surface(rf(0.41, 0.963), rf(0.01, 0.99), 0.009)[0]
    bead(p, rf(0.0019, 0.0071), liquid, spark if i % 5 == 0 else glass, 7)


# A pinched column recedes below the bowl. Back ribs wrap a separate,
# studded spine. Front clasps stop short of one another at the sternum.
def thorax(u, v):
    a = v * tau
    z, r, d = profile(
        [
            (1.07, 0.157, 0.14),
            (1.24, 0.176, 0.176),
            (1.52, 0.204, 0.199),
            (1.76, 0.259, 0.222),
            (1.844, 0.328, 0.233),
        ],
        u,
    )
    p = V((sin(a) * r, -cos(a) * d, z))
    return p, torso, tex(214 + 13 * sin(a), 391 - 156 * u)


grid(31, 60, thorax, body)
for j in range(9):
    u = 0.079 + 0.101 * j
    p = thorax(u, 0.5)[0]
    oval(
        p + Y * 0.008,
        X * 0.045,
        Y * 0.036,
        Z * 0.041,
        bone,
        torso,
        16,
        9,
        tex(187, 309),
    )
    ring(p + Y * 0.022, X * 0.019, Z * 0.022, 0.0033, torso, tin)
    for s in sides:

        def rib(t):
            v = s * (0.493 - 0.463 * t)
            p = thorax(u + (0.051 + sin(j * 3) * 0.011) * sin(pi * t), v)[0]
            return p + (X * sin(v * tau) - Y * cos(v * tau)) * (
                0.014 + 0.04 * sin(pi * t)
            )

        tube(
            rib,
            lambda t: 0.019 + 0.008 * sin(pi * t),
            torso,
            bone,
            29,
            9,
            lambda t, v: tex(186 + 11 * cos(v * tau), 370 - j * 19 + 6 * sin(v * tau)),
        )
        tube(
            lambda t: rib(t) + Z * 0.016,
            lambda t: 0.0036 * sin(pi * t),
            torso,
            brass,
            27,
            5,
        )
        bead(rib(1), 0.0191, torso, tin, 8)
        for i in range(7):
            t = 0.105 + 0.14 * i
            bead(rib(t) - Y * 0.018, 0.0053, torso, brass, 7)
for j in range(5):
    tube(
        lambda t: thorax(t, 0.005 * (j - 2) + 0.008 * sin(17 * t + 2 * j))[0]
        - Y * 0.018,
        lambda t: 0.012 * (1 - 0.52 * t),
        torso,
        jade if j % 2 else tin,
        32,
        6,
    )
# The constant leak down the breast prefigures the large spill.
for j in range(7):

    def leak(t):
        return V(
            (
                0.004 * j - 0.012 + 0.008 * sin(8 * t + j),
                -0.383 + 0.148 * t - 0.017 * sin(7 * t + j),
                2.038 - 0.913 * t,
            )
        )

    tube(leak, 0.0036, torso, shaft if j == 2 else water, 27, 5)
    for i in range(6):
        bead(leak(rf(0.03, 0.938)), 0.0048, torso, shine if i == 3 else glass, 6)
for s in sides:
    k = f".{s}"
    a, b, c = arms[s]
    p, q, r = legs[s]
    w1, w2, w3 = [group(tag + k) for tag in ["Arm", "Forearm", "Hand"]]

    def bonepart(start, end, w, size):
        d = end - start
        n = d.cross(X).normalized()
        x = n.cross(d.normalized())
        oval(
            start.lerp(end, 0.5),
            x * size,
            n * size,
            d * 0.586,
            body,
            w,
            19,
            11,
            tex(336, 382),
        )
        for sign in sides:
            tube(
                lambda t: start.lerp(end, t) + (n * sign * 0.681 + x * 0.637) * size,
                lambda t: size * (0.141 + 0.279 * sin(pi * t)),
                w,
                tin,
                14,
                7,
            )
        for t in [0.083, 0.911]:
            ring(start.lerp(end, t), x * size * 0.927, n * size * 0.939, 0.0047, w, tin)

    bonepart(a, b, w1, 0.041)
    bonepart(b, c, w2, 0.039)
    bead(b, 0.047, w2, tin)
    palm = c + F * 0.078
    oval(palm, X * 0.074, F * 0.102, Z * 0.041, skin, w3, 18, 12, tex(65, 378))
    oval(c + F * 0.011, X * 0.046, Y * 0.056, Z * 0.043, tin, w3, 19, 13)
    for j in range(4):
        tube(
            lambda t: c
            + X * s * (0.008 + 0.025 * t) * (j - 1.5)
            + F * (0.017 + 0.107 * t)
            + Z * (0.034 + 0.005 * sin(pi * t)),
            0.0047,
            w3,
            tin,
            11,
            5,
        )
    ring(c, X * 0.046, Z * 0.043, 0.006, w3, brass)
    for i in range(5):
        thumb = i == 0
        x = i - 2.5
        d = (
            X * s * (-0.45 if thumb else -0.22 + x * 0.407)
            + F * (0.297 if thumb else 0.83)
            + Z * (1 if thumb else -0.51 - 0.064 * x)
        ).normalized()
        start = (
            palm
            + X * s * (-0.057 if thumb else x * 0.033)
            + F * (0.007 if thumb else 0.067)
        )
        w = w3 if thumb else group("Fingers" + k)
        arc([c, palm + X * x * s * 0.021 + Z * 0.033, start], 0.007, w3, tin)
        length = 0.19 - 0.028 * abs(x - 0.011) if not thumb else 0.129
        positions = [
            start,
            start + d * length * 0.471,
            start + d * length * 0.811 + Z * 0.011,
            start + d * length + Z * (0.017 if not thumb else 0.015),
        ]
        for j, (u, v) in enumerate(zip(positions, positions[1:])):
            r0 = 0.0143 - 0.002 * j
            tube(
                lambda t: u.lerp(v, t),
                lambda t: r0 * (1 - 0.163 * sin(pi * t)),
                w,
                skin,
                6,
                8,
                lambda t, v: tex(65 + 4 * t, 378 + 5 * v),
            )
            bead(u, r0 * 1.138, w, tin)
            if j == 1:
                n = (v - u).normalized()
                v1 = n.cross(X).normalized()
                ring(
                    u + n * 0.006,
                    v1 * r0 * 1.08,
                    n.cross(v1) * r0 * 1.08,
                    0.0027,
                    w,
                    gold,
                    11,
                    4,
                )
        tip = positions[-1]
        direction = (tip - positions[-2]).normalized()
        side = direction.cross(Y).normalized()
        across = direction.cross(side)
        ring(tip, side * 0.012, across * 0.012, 0.0026, w, brass, 12, 5)
        bead(tip, 0.009, w, tin)
        tube(
            lambda t: tip + direction * 0.021 * t,
            lambda t: 0.0086 - 0.007 * t,
            w,
            ash,
            6,
            8,
        )
        stream(tip, 0.083 + rf(0.007, 0.132), w)
    # Paired tibial cords disappear into the ankle and fan across the
    # instep to each of five articulated-looking, grounded toe pads.
    thigh, shin, ankle = [group(tag + k) for tag in ["Thigh", "Shin", "Foot"]]
    bonepart(p, q, thigh, 0.071)
    bonepart(q, r, shin, 0.051)
    oval(
        q.lerp(r, 0.294) + Y * 0.007,
        X * 0.063,
        Y * 0.071,
        (q - r) * 0.296,
        body,
        shin,
        24,
        19,
        tex(236, 571),
    )
    bead(q, 0.063, shin, tin)
    oval(
        q + F * 0.044,
        X * 0.039,
        Y * 0.024,
        Z * 0.048,
        skin,
        shin,
        16,
        10,
        tex(232, 548),
    )
    oval(
        r + F * 0.043 - Z * 0.052,
        X * 0.063,
        F * 0.13,
        Z * 0.066,
        skin,
        ankle,
        21,
        14,
        tex(234, 710),
    )
    oval(
        r + F * 0.12 - Z * 0.075,
        X * 0.078,
        F * 0.103,
        Z * 0.042,
        skin,
        ankle,
        21,
        12,
        tex(224, 723),
    )
    for j in range(5):
        x = (j - 2) * s
        front = r + F * (0.231 - 0.009 * j) + X * (0.031 * x) - Z * 0.098
        oval(
            front,
            X * (0.0191 - 0.00125 * j),
            F * 0.046,
            Z * 0.020,
            skin,
            ankle,
            15,
            10,
            tex(230, 735),
        )
        oval(
            front + F * 0.028 + Z * 0.013,
            X * 0.0117,
            F * 0.015,
            Z * 0.005,
            tin,
            ankle,
            12,
            7,
        )
        arc(
            [
                r + F * 0.016 + X * 0.014 * x + Z * 0.028,
                r + F * 0.102 + X * 0.022 * x - Z * 0.014,
                front + Z * 0.013,
            ],
            lambda t: 0.007 - 0.003 * t,
            ankle,
            tin,
            12,
            5,
        )
        tube(
            lambda t: q.lerp(r, t) + F * (0.035 + 0.005 * sin(pi * t)) + X * 0.014 * x,
            lambda t: 0.008 * (1 - 0.46 * t),
            shin,
            tin,
            11,
            6,
        )
    # Weighted sleeves have a separate ragged fall at each elbow. Keep
    # the forearm clear for access to cuffs, well behind the palm.
    for part, start, stop, mount in [(0, a, b, w1), (1, b, c, w2)]:
        n = (stop - start).normalized()
        d = n.cross(X).normalized()
        side = n.cross(d)

        def mantle(t, v):
            u = t * 1.08 - 0.049
            angle = tau * v
            rr = (
                (0.117 - 0.037 * t if not part else 0.09 - 0.04 * t)
                + 0.008 * cos(61 * v + 7 * t)
                + 0.008 * sin(38 * t - 4 * v)
            )
            return start.lerp(stop, u) + rr * (d * cos(angle) + side * sin(angle))

        grid(
            28,
            33,
            lambda u, v: (
                mantle(u, v),
                mount,
                tex(327 + 8 * cos(v * tau), 307 + 46 * u),
            ),
            robe,
        )
        grid(
            5, 33, lambda t, v: (mantle(1, v).lerp(stop, t), mount, tex(181, 262)), deep
        )
        for row in range(6):
            u = 0.143 * row + 0.101
            tube(
                lambda v: mantle(u + 0.01 * sin(v * tau * 2), v),
                0.0031,
                mount,
                brass if row in (0, 5) else jade,
                31,
                4,
            )
    sash = group("Cuff" + k)

    def cuff(u, v):
        return (
            b
            + X * s * (0.061 * sin(v * tau * 5 + u * 3) + 0.053 * u)
            + Y * ((v - 0.5) * 0.325 + u * 0.186)
            - Z * (u * (0.714 + 0.13 * cos(11 * v) + 0.02 * sin(47 * v)))
        )

    grid(
        19,
        33,
        lambda u, v: (cuff(u, v), sash, tex(368 + 8 * sin(7 * v), 385 + 79 * u)),
        robe,
    )
    for i in range(6):
        tube(
            lambda t: cuff(t, i / 5),
            lambda t: 0.006 - 0.003 * t,
            sash,
            brass if i in (0, 5) else deep,
            18,
            5,
        )
# Strips open up behind the spine. Subdivide the longest streamers into
# two moving sections to lag the first movement of the trunk.
for j in range(12):
    a = j * tau / 12
    backward = 1 - cos(a)
    length = 0.625 + 0.199 * backward + 0.19 * abs(sin(a))
    if j in (1, 11):
        length = 0.936
    if j == 0:
        length = 0.714

    def drape(u, v):
        open_angle = a + (v - 0.5) * 0.677 + sin(pi * u + 0.7 * j) * 0.19 + 0.259 * u
        lateral = sin(open_angle)
        spread = (
            0.179
            + 0.021 * cos(23 * v + 4 * u)
            + 0.016 * sin(42 * v - 12 * u)
            + 0.02 * sin(19 * u + a)
            + 0.079 * u
            + 0.126 * u**3
        )
        x = spread * lateral + 0.26 * u * u * sin(a) * sin(pi * 0.76 * u)
        y = -spread * cos(open_angle) + (0.137 + 0.242 * backward) * u**3
        z = max(
            0.161,
            1.344
            - u
            * (
                length
                + 0.091 * cos(5 * v + j)
                + 0.035 * sin(34 * v)
                + 0.016 * cos(11 * a)
            ),
        )
        return V((x, y, z))

    def trainweight(t):
        return mix(f"Train.{j}.0", f"Train.{j}.1", ease((t - 0.29) / 0.434))

    grid(
        44,
        26,
        lambda u, v: (
            drape(u, v),
            trainweight(u),
            tex(154 + 11 * sin(tau * v + 4 * u), 374 + 129 * u + 15 * cos(4 * v)),
        ),
        robe,
    )
    for edge in [0, 0.069, 0.966]:
        tube(
            lambda t: drape(t, edge),
            lambda t: 0.0055 - 0.0039 * t,
            trainweight,
            tarnish if not edge else brass,
            44,
            5,
        )
    for v in [0.13, 0.31, 0.59, 0.72, 0.99]:
        p = drape(0.979, v)
        arc(
            [p, p + Y * 0.046 - Z * 0.042, p + Y * rf(0.061, 0.114) - Z * 0.081],
            lambda t: 0.0039 * (1 - t),
            trainweight(1),
            deep,
            7,
            4,
        )
    if j % 6:
        # Raised shoulder gores bridge the hollow between mantle and cup.
        def cope(u, v):
            a = (j + (v - 0.5) * 1.27) * tau / 12
            r = (
                0.193
                + 0.19 * (1 - u) ** 3
                + 0.025 * sin(24 * v + u * 6)
                + 0.025 * cos(12 * v + u * 4)
            )
            return V((r * 1.04 * sin(a), -r * cos(a), 1.854 - 0.642 * u - 0.074 * v))

        grid(
            23,
            23,
            lambda u, v: (
                cope(u, v),
                mix("Spine", "Root", ease((u - 0.67) / 0.32)),
                tex(302 + 13 * sin(9 * v), 254 + 125 * u),
            ),
            robe,
        )
        for k in (0, 0.046, 0.941, 1):
            tube(
                lambda t: cope(t, k),
                0.0048,
                lambda t: mix("Spine", "Root", ease((t - 0.67) / 0.32)),
                brass if k == 0 else tarnish,
                23,
                4,
            )
        if j in (2, 3, 4, 8, 9, 10):

            def tail(u, v):
                side = 1 if j < 6 else -1
                y = 0.04 + 0.71 * u + 0.177 * sin(3 * u + j)
                return V(
                    (
                        side
                        * (
                            0.21
                            + 0.452 * u
                            + 0.043 * sin(8 * u + j)
                            + 0.16 * v * (1 - u)
                        ),
                        y,
                        0.389 * (1 - u)
                        + 1.204
                        - 0.032 * j
                        - 0.12 * v * (1 - u)
                        - 0.586 * u
                        + 0.046 * cos(13 * u + j),
                    )
                )

            grid(
                33,
                6,
                lambda t, v: (
                    tail(t, v),
                    trainweight(t),
                    tex(327 + 9 * cos(tau * v), 306 + 79 * t),
                ),
                robe,
            )
            tube(lambda t: tail(t, 0), 0.0031, trainweight, brass, 31, 4)
# The twin embroidered falls cross beneath the pointed rib cage. Both
# leave a narrow opening which shows the forward knee as she steps.
for s in sides:

    def hem(u, v):
        return V(
            (
                s * (0.171 - 0.19 * sin(pi * u) + 0.146 * u**3 + 0.121 * (v - 0.5)),
                -0.197
                - 0.047 * sin(u * 7)
                - 0.027 * v
                + 0.009 * cos(11 * v)
                + 0.104 * u**3,
                1.337 - u * (1.062 + 0.099 * v - 0.14 * (1 - s) * 0.5),
            )
        )

    def hw(t):
        return mix("Train.0.0", "Train.0.1", ease((t - 0.36) / 0.34))

    grid(
        43, 13, lambda t, v: (hem(t, v), hw(t), tex(159 + 13 * v, 340 + 106 * t)), robe
    )
    for v in (0.02, 0.085, 0.98):
        tube(lambda t: hem(t, v), lambda t: 0.0046 - 0.003 * t, hw, brass, 41, 4)
    for j in range(24):
        t = 0.028 + j * 0.036
        bead(hem(t, 0.086) - Y * 0.004, 0.0041, hw(t), gold, 6)


# Interpolate fourteen water anchors into a continuous falling sheet. Each
# filament uses the same arc length, with a small offset from the surface.
def stream_base(t):
    i = min(12, int(t * 13))
    return h.rig.data.bones[f"Stream.{i}"].head_local.lerp(
        h.rig.data.bones[f"Stream.{i+1}"].head_local, 13 * t - i
    )


def stream_weight(t):
    i = min(12, int(13 * t))
    return mix(f"Stream.{i}", f"Stream.{i+1}", 13 * t - i)


def fall(t, v):
    width = 0.104 + 0.028 * cos(28 * t) + 0.11 * t**4
    return stream_base(t) + V(
        (
            width * (2 * v - 1),
            0.022 * cos(26 * v - 18 * t),
            0.029 * sin(31 * v + 17 * t),
        )
    )


grid(62, 33, lambda t, v: (fall(t, v), stream_weight(t), (t, v)), water)
for k in range(11):

    def drip(t):
        return fall(t, 0.037 + 0.09 * k + 0.023 * sin(33 * t + k)) + Z * 0.008

    tube(
        drip,
        lambda t: 0.007 + 0.003 * cos(32 * t + k),
        stream_weight,
        shaft if k % 4 else spark,
        53,
        6,
    )
    for j in range(8):
        t = rf(0.06, 0.967)
        p = drip(t) + V((rf(-0.049, 0.049), rf(-0.06, 0.05), rf(-0.05, 0.07)))
        bead(p, rf(0.004, 0.017), stream_weight(t), shine, 7)
for j in range(3):
    w = group(f"Pool.{j}")
    center = V((0, -1.8, 0.021))
    if j == 0:
        grid(
            13,
            64,
            lambda t, v: (
                center
                + V(
                    (
                        0.635 * t * sin(v * tau),
                        0.635 * t * cos(v * tau),
                        0.004 * sin(24 * t),
                    )
                ),
                w,
                (t, v),
            ),
            water,
        )
        for i in range(64):
            a = tau * i / 64
            vec = X * cos(a) + Y * sin(a)
            height = rf(0.074, 0.451)
            depth = rf(0.143, 0.47)
            tip = center + vec * depth + Z * height
            arc(
                [
                    center + vec * 0.067,
                    center + vec * depth * 0.535 + Z * height * 0.748,
                    tip,
                ],
                lambda t: 0.017 * (1 - t) + 0.002,
                w,
                shaft if i % 3 else spark,
                8,
                4,
            )
            bead(tip, 0.007, w, spark)
            bead(tip + vec * 0.03 + Z * 0.051, 0.013, w, glass)
    ring(
        center + Z * 0.01,
        X * 0.623,
        Y * 0.623,
        0.0121,
        w,
        shaft if j == 0 else spark,
        89,
        6,
    )
    for i in range(13):
        a = i * tau / 13
        tube(
            lambda t: center
            + V(
                (
                    0.64 * sin(a + 0.29 * t),
                    0.64 * cos(a + 0.29 * t),
                    0.018 + 0.025 * sin(t * pi),
                )
            ),
            lambda t: 0.0073 * sin(pi * t),
            w,
            shine,
            9,
            4,
        )
h.finish("The overflowing font")
counts = dict(Idle=106, Move=42, Attack=82, Hit=20, Victory=84, Yield=63)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = float(name == "Idle")
    breath = idle * sin(p)
    hear = beat("Idle", 0.11, 0.32, 0.46, 0.81)
    move = float(name == "Move")
    step = move * sin(p)
    sway = move * cos(p)
    bow = beat("Attack", 0.012, 0.126, 0.151, 0.28)
    offer = beat("Attack", 0.115, 0.31, 0.344, 0.515)
    spill = beat("Attack", 0.311, 0.482, 0.602, 0.793)
    lift = beat("Attack", 0.617, 0.765, 0.814, 0.992)
    pain = beat("Hit", 0.006, 0.174, 0.227, 0.691)
    blink = beat("Hit", 0.188, 0.469, 0.558, 0.993)
    grace = beat("Victory", 0.014, 0.334, 0.723, 0.993)
    preach = beat("Victory", 0.127, 0.275, 0.364, 0.505) + beat(
        "Victory", 0.492, 0.619, 0.688, 0.839
    )
    kneel = beat("Yield", 0.046, 0.973)
    fold = beat("Yield", 0.372, 0.95)
    shift = V(
        (
            0.009 * breath + 0.039 * sway + 0.033 * offer - 0.048 * pain + 0.026 * fold,
            -0.033 * bow - 0.161 * spill + 0.054 * pain + 0.062 * kneel,
            -0.024 * step**2
            - 0.057 * bow
            - 0.076 * spill
            + 0.039 * offer
            - 0.184 * kneel,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.019 * breath
        + 0.052 * move
        + 0.091 * bow
        - 0.184 * offer
        + 0.41 * spill
        - 0.114 * lift
        - 0.213 * pain
        + 0.081 * blink
        - 0.096 * grace
        + 0.419 * fold
    )
    lean = 0.039 * breath + 0.051 * sway - 0.117 * offer + 0.113 * pain + 0.164 * fold
    turn = (
        0.087 * hear
        - 0.107 * step
        - 0.247 * offer
        + 0.158 * lift
        + 0.24 * pain
        - 0.181 * preach
        - 0.241 * kneel
    )
    spine = Q(Z, turn) @ Q(Y, lean) @ Q(X, pitch)
    key("Spine", spine)
    key(
        "Font",
        Q(
            X,
            0.009 * breath
            + 0.026 * step
            + 0.152 * spill
            - 0.094 * lift
            + 0.076 * pain
            + 0.126 * fold,
        ),
    )
    fontq = spine @ Q(
        X,
        0.009 * breath
        + 0.026 * step
        + 0.152 * spill
        - 0.094 * lift
        + 0.076 * pain
        + 0.126 * fold,
    )
    key(
        "Water",
        Q(
            Z,
            0.182 * breath
            + 0.131 * step
            - 0.372 * offer
            + 0.601 * spill
            + 0.257 * pain
            - 0.162 * fold,
        )
        @ Q(Y, 0.008 * idle * sin(3 * p) + 0.016 * sway + 0.017 * lift),
    )
    key("Neck", Q(X, -pitch * 0.36 + 0.051 * breath - 0.095 * grace + 0.237 * fold))
    key(
        "Head",
        Q(
            Z,
            0.27 * hear
            - 0.169 * sway
            + 0.164 * offer
            - 0.137 * spill
            + 0.226 * pain
            - 0.173 * grace
            + 0.167 * kneel,
        )
        @ Q(
            X,
            0.058 * breath
            - 0.156 * hear
            - 0.187 * offer
            + 0.101 * spill
            + 0.251 * blink
            - 0.174 * preach
            + 0.193 * fold,
        ),
    )
    key(
        "Halo",
        Q(
            Z,
            0.227 * breath
            + 0.119 * step
            - 0.326 * bow
            + 0.473 * spill
            + 0.23 * pain
            - 0.239 * grace,
        )
        @ Q(
            Y,
            0.079 * idle * sin(2 * p)
            + 0.138 * sway
            + 0.257 * offer
            - 0.271 * lift
            + 0.147 * blink
            - 0.19 * kneel,
        ),
    )
    for s in sides:
        k = f".{s}"
        a, b, c = arms[s]
        upper = Q(
            X,
            -0.087 * breath
            + 0.232 * s * step
            - 0.264 * offer
            - 0.471 * spill
            + 0.253 * pain
            - 0.762 * grace
            + 0.142 * kneel,
        ) @ Q(
            Y,
            -s
            * (
                0.068 * hear
                - 0.315 * bow
                + 0.481 * offer
                + 0.17 * spill
                + 0.326 * blink
                + 0.344 * grace
                - 0.18 * kneel
            ),
        )
        lower = Q(
            Z,
            s
            * (
                0.138 * breath
                - 0.121 * s * step
                - 0.29 * bow
                + 0.117 * offer
                - 0.418 * spill
                + 0.314 * pain
                + 0.28 * preach
                - 0.283 * fold
            ),
        ) @ Q(
            X,
            -0.084 * breath
            + 0.233 * s * step
            - 0.659 * offer
            + 0.273 * spill
            - 0.376 * lift
            - 0.383 * blink
            - 0.437 * grace
            + 0.127 * kneel,
        )
        key("Arm" + k, upper)
        key("Forearm" + k, lower)
        key(
            "Hand" + k,
            Q(
                X,
                -0.066 * breath
                + 0.131 * s * step
                - 0.324 * offer
                + 0.441 * spill
                + 0.214 * pain
                - 0.341 * preach
                + 0.351 * kneel,
            )
            @ Q(
                Y,
                s
                * (
                    0.067 * hear
                    + 0.174 * step
                    + 0.271 * offer
                    - 0.372 * spill
                    - 0.28 * grace
                ),
            ),
        )
        key(
            "Fingers" + k,
            Q(
                X,
                0.159 * breath
                + 0.273 * step * s
                - 0.251 * bow
                + 0.462 * offer
                - 0.258 * spill
                + 0.377 * blink
                + 0.633 * preach
                + 0.487 * kneel,
            ),
        )
        key(
            "Cuff" + k,
            (spine @ upper @ lower).inverted()
            @ Q(
                X,
                0.122 * step * s
                + 0.183 * bow
                - 0.284 * spill
                + 0.212 * pain
                + 0.258 * grace
                - 0.114 * kneel,
            ),
        )
        start, knee, ankle = legs[s]
        rise = move * max(0, s * cos(p)) ** 2
        lead = beat("Attack", 0.053, 0.135, 0.211, 0.279) + beat(
            "Attack", 0.66, 0.723, 0.812, 0.89
        )
        stride = beat("Attack", 0.073, 0.241, 0.697, 0.864)
        delta = V(
            (
                0.021 * s * rise + 0.026 * s * kneel,
                -0.164 * s * step - 0.178 * stride * (s > 0) + 0.082 * kneel * (s < 0),
                0.119 * rise + 0.093 * lead * (s > 0),
            )
        )
        top, lo, extra = solve(
            start, knee, ankle, start + shift, ankle + delta, F + X * 0.219 * s
        )
        key("Thigh" + k, top, extra)
        key("Shin" + k, top.inverted() @ lo)
        key("Foot" + k, lo.inverted() @ Q(Z, 0.079 * s * rise))
    for j in range(12):
        a = tau * j / 12
        for row in range(2):
            wave = sin(p - 0.45 * row + a)
            s = sin(a)
            flow = (
                wave * (0.036 * idle + 0.149 * move)
                + 0.131 * bow
                + 0.09 * spill
                + 0.072 * lift
                + 0.142 * pain
                - 0.119 * blink
                + 0.195 * grace
                + 0.226 * fold
            )
            rot = (
                Q(X, flow * (0.4 + 0.49 * row))
                @ Q(
                    Y,
                    s
                    * (
                        0.041 * breath
                        + 0.093 * sway
                        + 0.115 * spill
                        + 0.171 * grace
                        + 0.168 * fold
                    ),
                )
                @ Q(Z, 0.068 * wave + 0.097 * offer - 0.071 * spill)
            )
            key(f"Train.{j}.{row}", rot, -shift * 0.84 if row == 0 else V())

    def ramp(a, b):
        return ease((f - a) / (b - a)) if name == "Attack" else 0

    def effect(n, point, size):
        bone = rig.pose.bones[n]
        key(n, Q(), point - shift - bone.bone.head_local)
        bone.scale = tuple(max(0.0001, k) for k in size)
        bone.keyframe_insert("scale", frame=f)

    pivot = bowl - Z * 0.142
    lip = chest + shift + spine @ (pivot - chest) + fontq @ (rim(0, 0.026) - pivot)
    land = V((0, -1.8, 0.067))
    lead = ramp(29, 49) * (1 - ramp(65, 76))
    retreat = ramp(49, 61)
    wet = ramp(28, 34) - ramp(55, 61)
    for i in range(14):
        u = i / 13
        t = lead * (retreat + (1 - retreat) * u)
        position = lip.lerp(land, t) + Z * (1.22 * t * (1 - t))
        position.x += 0.084 * sin(13 * t) * sin(pi * t)
        size = wet * (0.62 + 0.38 * sin(pi * u))
        effect(f"Stream.{i}", position, (size, size, size))
    for j in range(3):
        begin = 45 + 4 * j
        strength = ramp(begin, begin + 4) - ramp(begin + 7, begin + 14)
        radius = ramp(begin, begin + (4 if not j else 9))
        if j:
            radius *= 0.68 + 0.17 * j
        span = radius * strength
        effect(f"Pool.{j}", V((0, -1.8, 0.021)), (span, span, strength))


bake(rig, counts.values(), pose)
