"""Sap-Mirror Lynx · Stranger Under Glass. Model and keyframe in Blender 4.3.
blender -b -t 1 --python-exit-code 1 -P sapmirror.py -- /tmp/sapmirror_lynx/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import sin, cos, tau, pi

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    material,
    paint,
    oval,
    path,
    grid,
    group,
    mix,
    ease,
    joint,
    solve,
    profile,
)
from performance import bake, X, Y, Z, V, Q

rng = random.Random(1019)
rf = rng.uniform
F = -Y
sides = (-1, 1)
art = (
    Path(__file__).resolve().parents[3]
    / "assets/bestiary/forms/glasswood/sapmirror-lynx-v4.png"
)
bark = h.front = paint("Vitreous bark", art)


def polish(m, rough=0.41, metal=0.22, glow=0):
    if m.use_nodes:
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"].inputs
        bs["Specular IOR Level"].default_value = 0.169
        bs["Roughness"].default_value = rough
        bs["Metallic"].default_value = metal
        if glow:
            tree.links.new(bs["Base Color"].links[0].from_socket, bs["Emission Color"])
            bs["Emission Strength"].default_value = glow
    else:
        m.roughness = rough
        m.metallic = metal
    return m


polish(bark, 0.532, 0.183)
resin = polish(bark.copy(), 0.382, 0.041, 1.392)
resin.name = "Living amber"
ebony = polish(material("Obsidian centre", (0.005, 0.003, 0.005)), 0.156, 0.41)
sable = polish(material("Charred knots", (0.022, 0.012, 0.019)), 0.375, 0.41)
rootwood = polish(material("Barkwood", (0.052, 0.033, 0.036)))
copper = polish(material("Leaf vein", (0.247, 0.094, 0.033)), 0.369, 0.58)
edge = polish(material("Rind", (0.123, 0.078, 0.069)), 0.352, 0.63)
honey = polish(material("Gold thread", (0.599, 0.249, 0.062)), 0.312, 0.54)
pearl = polish(material("Sap pearl", (0.79, 0.633, 0.388)), 0.239, 0.18)
light = material("Candle eye", (1, 0.426, 0.036))
light.use_nodes = True
bs = light.node_tree.nodes["Principled BSDF"].inputs
bs["Emission Color"].default_value = (1, 0.327, 0.009, 1)
bs["Emission Strength"].default_value = 2.1
bs["Roughness"].default_value = 0.228


def P(x, d, z):
    return x * X + d * F + Z * z


def A(u, v, x=0):
    return P(x, (410 - u) / 260, (548 - v) / 260)


def uv(u, v):
    return u / 870, 1 - v / 580


def patch(u=226, v=249, r=23):
    return lambda t, a: uv(u + r * (a - 0.5), v + r * (t - 0.5))


def tube(line, r, w, m, n, k, tex=None):
    # Spend sections on the silhouette, reserving fewer spans for
    # filaments that are thinner than a pixel at combat distance.
    if n > 16:
        n = max(16, round(n * 0.728))
    if k <= 6 and n >= 5:
        k = max(4, k - 1)
    if n <= 10 and k <= 5:
        n = max(4, n - 2)
    h.tube(line, r, w, m, n, k, tex)


def arc(line, r, w, m, n=10, k=6, tex=None):
    tube(lambda t: path(line, t), r, w, m, n, k, tex)


def bead(c, r, w, m):
    oval(c, r * X, r * Y, r * Z, m, w, 6, 4)


def barb(p, d, r, w, m=rootwood):
    normal = d.orthogonal().normalized()
    b = d.normalized().cross(normal)

    def thorn(t, v):
        pos = p + t * d + 1.34 * r * (Y * 0.28 - Z) * sin(pi * t)
        pos += r * (1 - t**0.736) * (normal * cos(v * tau) + 0.674 * b * sin(v * tau))
        return pos, w, uv(219 + 18 * v, 243 + 28 * t)

    i = len(h.faces)
    grid(4, 5, thorn, m)
    h.flat.update(range(i, len(h.faces)))


rig = h.rig = bpy.data.objects.new(
    "Sap-Mirror Lynx", bpy.data.armatures.new("The stranger under glass")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
root = bones.new("Root")
root.head = A(406, 287)
root.tail = A(311, 287)
neck = A(232, 246)
head = A(151, 226)
joint("Undertow", A(434, 299), A(491, 299), "Root")
joint("Neck", neck, head, "Root")
joint("Head", head, A(68, 318), "Neck")
sails = [(270, 215, 441, 88), (387, 233, 629, 151), (566, 276, 808, 222)]
for i, (u, v, x, y) in enumerate(sails):
    joint(f"Sail.{i}", A(u, v), A(x, y), "Root")
legs = {}
for s in sides:
    joint(f"Mirror.{s}", A(531, 294, s * 0.151), A(531, 294, s * 0.223), "Root")
    joint(f"Plume.{s}", A(133, 215, s * 0.072), A(223, 66, s * 0.159), "Head")
    for front in [True, False]:
        name = ("Fore" if front else "Hind") + f".{s}"
        if front:
            a = A(218, 262, s * 0.166)
            b = A(250, 374, s * 0.203)
            c = A(162 + 16 * s, 463, s * 0.246)
            paw = P(s * 0.263, 1.094 - 0.146 * s, 0.073)
        else:
            a = A(587, 293, s * 0.134)
            b = A(563, 383, s * 0.168)
            c = A(702 - 13 * s, 428, s * 0.207)
            paw = P(s * 0.241, -1.167 + 0.122 * s, 0.073)
        joint(name, a, b, "Root")
        joint(name + ".Lower", b, c, name)
        joint(name + ".Hock", c, paw, name + ".Lower")
        joint(name + ".Paw", paw, paw + F * 0.18, name + ".Hock")
        legs[name] = (front, s, a, b, c, paw)
h.sculpt()
base = group("Root")
skull = group("Head")
# Closed glass blister. The concave waist and the swells at chest and hips
# follow the painting. Both sides carry the full painted captive.
flank = [
    (230, 266, 279, 0.014),
    (249, 234, 302, 0.151),
    (279, 216, 322, 0.219),
    (322, 211, 338, 0.247),
    (381, 228, 351, 0.237),
    (434, 246, 351, 0.21),
    (483, 254, 345, 0.178),
    (535, 262, 329, 0.146),
    (563, 272, 305, 0.091),
    (577, 281, 289, 0.012),
]


def shell(t, a):
    u, top, bot, w = profile(flank, t)
    v = (top + bot) * 0.5 - 0.5 * (bot - top) * cos(a)
    return A(u, v, w * sin(a))


def glass(t, v):
    p = shell(t, tau * v)
    u = 410 + 260 * p.y
    y = 548 - 260 * p.z
    # Refraction is skinned through the volume, on both flanks. The
    # amber rim stays still as the silhouette surges toward the hind leg.
    bank = ease((u - 289) / 118) * ease((542 - u) / 73)
    swell = ease((abs(sin(tau * v)) - 0.556) / 0.423)
    return p, mix("Root", "Undertow", bank * swell), uv(u, y)


grid(83, 64, glass, resin)
# A bark lip cradles each edge. Layers run longitudinally so that
# specular highlights can trace the entire amber chamber in motion.
for k in [0, pi]:
    for j in range(-5, 6):

        def lip(t):
            a = k + j * 0.112 + 0.034 * sin(t * 23 + j * 1.1)
            return shell(t, a) + (Z * cos(a) + X * sin(a)) * (
                0.011 + 0.007 * cos(j + t * 35)
            )

        tube(
            lip,
            lambda t: (0.034 - 0.0048 * abs(j)) * (1 + 0.149 * cos(43 * t + j)),
            base,
            bark if abs(j) < 4 else (sable if abs(j) == 4 else edge),
            36,
            8,
            patch(225, 244, 29),
        )
        if abs(j) == 5:
            for i in range(24):
                t = (i + rf(0.1, 0.9)) / 24
                p = lip(t)
                bead(p, 0.007, base, copper if i % 3 else honey)
                q = shell(t, k + j * rf(0.122, 0.165))
                arc([p, p.lerp(q, 0.57) + Z * 0.006, q], 0.0026, base, copper, 5, 4)
        if j in [-1, 1]:
            for i in range(21):
                p = lip((i + 0.37) / 21)
                barb(
                    p,
                    P(0.016 * j, -rf(0.049, 0.089), cos(k) * rf(0.039, 0.079)),
                    0.018,
                    base,
                    rng.choice([rootwood, bark, edge]),
                )


# Armoured neck and pelvic socket
def coat(t, v):
    u, y, rz, rx = profile(
        [
            (119, 216, 21, 0.089),
            (151, 225, 36, 0.111),
            (176, 243, 54, 0.133),
            (195, 249, 62, 0.157),
            (215, 257, 56, 0.181),
            (238, 267, 54, 0.179),
            (260, 268, 41, 0.145),
            (287, 270, 25, 0.066),
            (304, 279, 12, 0.016),
        ],
        t,
    )
    a = tau * v
    p = A(u, y - rz * cos(a), rx * sin(a))
    w = (
        mix("Head", "Neck", ease(t * 4.6))
        if t < 0.33
        else mix("Neck", "Root", ease((t - 0.33) * 3.9))
    )
    return p, w, uv(211 + 23 * sin(a), 221 + 46 * t)


grid(39, 32, coat, bark)
for i in range(24):
    v = i / 24

    def line(t):
        return coat(t * 0.688 + 0.039, v + 0.011 * sin(t * 11))[0]

    def w(t):
        return coat(t * 0.688 + 0.039, v)[1]

    tube(
        line,
        lambda t: 0.008 + 0.011 * sin(t * pi) ** 2,
        w,
        edge if i % 4 == 0 else bark,
        23,
        7,
        patch(),
    )
    for j in range(5):
        t = (j + 0.61) / 5
        p = line(t)
        n = (p - coat(t * 0.688 + 0.039, v + 0.5)[0]).normalized()
        barb(p, Y * rf(0.059, 0.114) + rf(0.044, 0.101) * n, 0.024, w(t), bark)
oval(A(574, 291), X * 0.161, Y * 0.219, Z * 0.159, bark, base, 33, 23, uv(595, 313))
# The reaching hand is the only place where the sap breaks the surface.
for s in sides:
    w = group(f"Mirror.{s}")
    point = A(531, 294, s * 0.151)
    bead(point, 0.012, w, light)
    for i in range(7):
        d = Y * cos(tau * i / 7) + Z * sin(tau * i / 7)
        p = point + rf(0.019, 0.047) * d
        bead(p, 0.0037 + 0.002 * sin(6 * i), w, honey if i % 2 else light)
        arc([point, point.lerp(p, 0.66) + 0.004 * s * X, p], 0.0014, w, copper, 6, 4)


# Fin webs are open geometry between two tapering scythes, with branching
# arterioles and hanging sap drops in the larger spaces.
def sail(top, bottom, w, width, count, pluck):
    def point(t, v):
        p = path(top, t).lerp(path(bottom, t), v)
        return p + X * (0.011 * sin(pi * v) * sin(9 * t))

    for j, side in enumerate([top, bottom]):

        def leading(t):
            return path(side, t)

        tube(
            leading,
            lambda t: width * (1 - t**1.29) * (0.96 + 0.117 * cos(44 * t)),
            w,
            bark,
            40,
            11,
            patch(),
        )
        for s in sides:
            for i, m in enumerate([edge, copper, sable]):

                def raised(t):
                    return leading(t) + width * (1 - t**1.29) * (
                        X * s * (0.91 - 0.116 * i) + Z * (0.59 * i - 0.552)
                    )

                tube(
                    raised,
                    lambda t: width * (0.213 - 0.036 * i) * (1 - t**1.414),
                    w,
                    m,
                    37,
                    5,
                )
            for i in range(1, count):
                t = i / count
                p = leading(t)
                barb(
                    p,
                    P(
                        s * width * 0.66,
                        -0.061,
                        (-0.044 if j else 0.043) * (1 - 0.7 * t),
                    ),
                    width * (1 - t) * 0.526,
                    w,
                    bark,
                )
    div = [0]
    for i in range(1, count):
        div.append((i + rf(-0.311, 0.311)) / count)
    div.append(0.87)
    div = sorted([v * 0.947 for v in div[:-1]] + [0.911])
    for i, (l, r) in enumerate(zip(div, div[1:])):

        def ring(t, d=1):
            a = tau * t
            u = l + (r - l) * (0.5 + 0.491 * d * cos(a) + 0.019 * sin(a))
            v = 0.5 + 0.437 * d * sin(a) + 0.147 * sin(3 * a + i * 0.537)
            return point(min(1, max(0, u)), v)

        tube(
            ring,
            lambda t: width * 0.173 * (1.11 + 0.515 * sin(13 * t + 2 * i)),
            w,
            copper if i % 4 == 0 else edge,
            18,
            5,
        )
        for j in range(4):
            a = 0.125 + 0.25 * j
            p = ring(a)
            q = point(l if j in [1, 2] else r, 1 if j < 2 else 0)
            arc(
                [p, p.lerp(q, 0.56) + Z * rf(-0.009, 0.009), q],
                width * 0.091,
                w,
                copper,
                6,
                4,
            )
            if (i + j) % 4 == 0:
                bead(p, width * 0.191, w, honey)
        if i % 3 == 1 or i == count - 1:
            p = point(r, 0.925)
            q = p + P(rf(-0.012, 0.012), -0.012, -rf(0.032, 0.085) * pluck)
            arc(
                [p, p.lerp(q, 0.62) + F * 0.009, q],
                lambda t: width * 0.129 * (1 - 0.691 * t),
                w,
                copper,
                8,
                6,
            )
            bead(q, width * 0.122, w, honey)
        if i % 2 == 0:
            middle = point(0.54 * r + 0.46 * l, 0.976)
            hook = point(0.54 * r + 0.46 * l, 1.58)
            if (middle - hook).length > 0.035:
                barb(middle, hook - middle, 0.009, w, copper)
        if i + 1 < count:
            arc(
                [
                    point(r, 0),
                    point(r - 0.009, 0.37),
                    point(r + 0.015, 0.63),
                    point(r, 1),
                ],
                width * 0.091,
                w,
                rootwood,
                5,
                5,
            )
    # A few broken veins reach beyond the final cell.
    for j in [0, 1]:
        p = point(0.908, j)
        q = point(0.96, j + (0.48 if j == 1 else 0.32))
        arc(
            [p, p.lerp(q, 0.62) + Z * 0.008, q],
            lambda t: width * 0.196 * (1 - t),
            w,
            copper,
            9,
            5,
        )
    for i in range(6):
        p = point(rf(0.012, 0.134), rf(0.061, 0.933))
        barb(p, P(rf(-0.034, 0.034), -0.066, 0.062), width * 0.443, w, bark)


def rail(coords, x=0, bend=0.02):
    return [
        A(u, v, x + bend * sin(pi * j / (len(coords) - 1)))
        for j, (u, v) in enumerate(coords)
    ]


sail(
    rail([(265, 217), (309, 151), (354, 116), (403, 96), (453, 83)]),
    rail([(271, 224), (309, 179), (351, 156), (385, 148), (428, 146)]),
    group("Sail.0"),
    0.034,
    7,
    0.76,
)
sail(
    rail(
        [(380, 244), (430, 201), (472, 172), (524, 157), (581, 147), (638, 152)],
        0,
        -0.023,
    ),
    rail(
        [(381, 249), (421, 218), (453, 206), (496, 195), (544, 189), (592, 195)],
        0,
        -0.016,
    ),
    group("Sail.1"),
    0.032,
    9,
    1,
)
sail(
    rail([(552, 287), (616, 235), (674, 219), (742, 216), (811, 232)]),
    rail([(549, 291), (620, 260), (682, 248), (746, 253), (812, 279)]),
    group("Sail.2"),
    0.029,
    9,
    1.18,
)
sail(
    rail([(565, 289), (643, 260), (718, 258), (799, 277), (841, 300)], 0.01),
    rail([(566, 289), (641, 273), (710, 274), (773, 303), (821, 345)], 0.014),
    group("Sail.2"),
    0.025,
    8,
    1.5,
)


# A hooked black rostrum. Ellipse centres turn down under the eye,
# then narrow into the point. The inner rim hides under the beak.
def face(t, v):
    u, y, w, depth, tilt = profile(
        [
            (69, 323, 0.002, 0.001, -1.34),
            (66, 304, 0.021, 0.011, -1.36),
            (73, 281, 0.036, 0.023, -1.071),
            (83, 260, 0.058, 0.044, -0.819),
            (102, 241, 0.091, 0.069, -0.59),
            (121, 227, 0.115, 0.092, -0.309),
            (144, 217, 0.123, 0.117, -0.073),
            (160, 215, 0.088, 0.096, 0.128),
            (176, 222, 0.026, 0.036, 0.329),
        ],
        t,
    )
    a = tau * v
    p = A(u, y) + X * w * sin(a) + (Z * cos(tilt) + Y * sin(tilt)) * depth * cos(a)
    return p, skull, uv(106 + 14 * sin(a), 217 + 39 * (1 - t))


grid(58, 38, face, bark)
for j in range(17):

    def edgepath(t):
        return face(t, (j + 0.191 * cos(t * 8 + j)) / 17)[0]

    tube(
        edgepath,
        lambda t: (0.0037 + 0.0061 * (j % 3)) * (0.229 + 0.971 * sin(t * 2.78) ** 1.47),
        skull,
        bark if j % 3 else edge,
        29,
        7,
        patch(221, 249),
    )
    if j in [4, 5, 11, 12]:
        tube(
            lambda t: edgepath(0.123 + 0.816 * t) + X * (0.009 if j < 7 else -0.009),
            lambda t: 0.0026 * sin(pi * t),
            skull,
            copper,
            26,
            5,
        )
for s in sides:
    side = X * s
    # Vents in the curved upper hook catch a thin reflected line.
    bridge = face(0.344, s * 0.137)[0]
    across = (Y + Z * 1.76).normalized()
    oval(
        bridge,
        across * 0.034,
        (Z - Y * 1.76).normalized() * 0.008,
        side * 0.008,
        ebony,
        skull,
        15,
        8,
    )
    arc(
        [
            bridge - across * 0.031,
            bridge + Z * 0.009 + side * 0.004,
            bridge + across * 0.031,
        ],
        0.0024,
        skull,
        copper,
        9,
        5,
    )
    # Paired tapered eye casements and vertical occlusion in the pupil.
    centre = A(102, 241, s * 0.093)
    across = (Y + Z * 0.638).normalized()
    up = (Z - Y * 0.638).normalized()
    oval(centre, side * 0.027, across * 0.067, up * 0.034, sable, skull, 24, 14)
    oval(
        centre + side * 0.018,
        side * 0.013,
        across * 0.045,
        up * 0.019,
        light,
        skull,
        25,
        12,
    )
    oval(
        centre + side * 0.028, side * 0.005, Y * 0.0049, Z * 0.016, ebony, skull, 15, 12
    )
    bead(centre + side * 0.032 + across * 0.009 + up * 0.006, 0.005, skull, pearl)
    for sign in [-1, 1]:

        def lid(t):
            return (
                centre
                + side * (0.019 + 0.009 * sin(pi * t))
                + across * (0.118 * t - 0.057)
                + up * sign * 0.022 * sin(pi * t)
            )

        tube(
            lid,
            lambda t: (0.0053 if sign < 0 else 0.011) * (0.29 + 0.89 * sin(pi * t)),
            skull,
            edge if sign < 0 else rootwood,
            19,
            7,
        )
        tube(
            lambda t: lid(t) + side * 0.005,
            lambda t: 0.0018 * sin(pi * t),
            skull,
            honey,
            21,
            5,
        )
    for j in range(5):
        p = A(115 + 6 * j, 252 - 8 * j, s * (0.082 + 0.006 * j))
        line = [
            p,
            p + side * 0.027 + Y * 0.061 + Z * 0.014,
            p + side * 0.039 + Y * (0.127 + 0.018 * j) - Z * (0.158 - 0.022 * j),
        ]
        arc(line, lambda t: 0.025 * (1 - t**1.7), skull, bark, 14, 9, patch())
        arc(
            [q + 0.012 * side * (1 - i * 0.5) for i, q in enumerate(line)],
            lambda t: 0.006 * (1 - t),
            skull,
            edge,
        )
    # Hollow ear crest, catching the same sap as the dorsal fans.
    sail(
        rail(
            [(103, 228), (125, 190), (162, 146), (208, 91), (249, 47)],
            s * 0.079,
            s * 0.074,
        ),
        rail(
            [(131, 224), (157, 199), (179, 161), (202, 132), (228, 111)],
            s * 0.083,
            s * 0.074,
        ),
        group(f"Plume.{s}"),
        0.025,
        7,
        0.55,
    )
    for j in range(4):
        p = A(112 + 6 * j, 222, s * (0.052 + 0.008 * j))
        line = [
            p,
            A(148 + 9 * j, 172, s * (0.082 + 0.015 * j)),
            A(176 + 16 * j, 99 + 23 * j, s * (0.147 + 0.023 * j)),
        ]
        arc(
            line,
            lambda t: 0.016 * (1 - t**1.493),
            group(f"Plume.{s}"),
            bark,
            18,
            8,
            patch(),
        )
# The long carpal section is nearly bare. Bone ridges twist down each
# limb and divide into jointed digits, each ending in its own hook.
for name, (front, s, a, b, c, paw) in legs.items():
    side = s * X
    trail = [a + 0.085 * Z, b, c, paw]
    widths = (
        [0.091, 0.105, 0.067, 0.051, 0.043, 0.035, 0.042, 0.033, 0.036, 0.051]
        if front
        else [0.098, 0.115, 0.101, 0.071, 0.059, 0.047, 0.038, 0.033, 0.029, 0.041]
    )

    def limb(t, v):
        p = path(trail, t)
        tangent = (path(trail, t + 0.001) - path(trail, t - 0.001)).normalized()
        tx = tangent.cross(X).normalized()
        ty = tangent.cross(tx)
        a = tau * v
        r = h.smooth(widths, t * 9)
        p += (tx * 1.21 * cos(a) + ty * sin(a)) * r * (1 + 0.074 * sin(7 * a + 10 * t))
        w = (
            mix(name, name + ".Lower", ease((t - 0.236) * 5.19))
            if t < 0.51
            else mix(name + ".Lower", name + ".Hock", ease((t - 0.575) * 5.68))
        )
        return p, w, uv(211 + 13 * cos(a), 226 + 49 * t)

    grid(44, 19, limb, bark)
    for i in range(9):

        def vein(t):
            return limb(0.946 * t + 0.018, i / 9 + 0.041 * sin(t * 11 + i * 0.34))

        tube(
            lambda t: vein(t)[0],
            lambda t: (0.012 + 0.004 * cos(t * 17 - i)) * (1 - 0.577 * t),
            lambda t: vein(t)[1],
            edge if i % 4 == 0 else bark,
            31,
            7,
            patch(210, 239, 34),
        )
        for j in range(4):
            t = 0.027 + 0.194 * j + rf(0, 0.151)
            p, w, _ = vein(t)
            if i % 3 or t > 0.721:
                bead(p, 0.004 + 0.003 * (i % 2), w, copper if j % 2 else edge)
                continue
            normal = (p - path(trail, 0.946 * t + 0.018)).normalized()
            d = normal * rf(0.029, 0.071) + Y * rf(0.011, 0.089) + Z * rf(0.025, 0.069)
            barb(p, d, 0.017, w, bark)
    # Staggered scales emerge from the fibres along the shoulders,
    # tapering toward a raised and broken ridge over each knee.
    for row in range(5):
        t = 0.047 + row * 0.061
        for j in range(8):
            v = (j + 0.5 * (row % 2)) / 8
            p, w, _ = limb(t, v)
            tip = limb(t + 0.089, v + 0.036)[0]
            direction = (tip - p).normalized()
            normal = (p - path(trail, t)).normalized()
            lateral = normal.cross(direction).normalized()
            width = rf(0.036, 0.052) * (1 - 0.079 * row)
            point = tip + normal * rf(0.031, 0.073) + Y * 0.028

            def scale(x, y):
                a = tau * y
                r = width * (0.711 + 0.426 * sin(4.44 * x)) * (1 - x**3)
                pos = (p - normal * 0.017).lerp(point, x)
                pos += lateral * cos(a) * r + normal * (
                    0.38 * r * sin(a) + 0.022 * sin(pi * x)
                )
                return pos, w, uv(212 + 13 * cos(a), 211 + 31 * x)

            grid(5, 6, scale, bark)
            tube(
                lambda x: scale(x, 0.25)[0],
                lambda x: 0.0047 * (1 - x),
                w,
                edge if j % 4 else copper,
                7,
                5,
            )
    for i, (hub, rad, w) in enumerate(
        [
            (a, 0.104, group(name)),
            (b, 0.061, group(name + ".Lower")),
            (c, 0.041, group(name + ".Hock")),
        ]
    ):
        oval(
            hub,
            side * rad,
            Y * rad * 1.21,
            Z * rad * 1.239,
            bark,
            w,
            18,
            12,
            uv(224, 242),
        )
        point = hub + side * rad
        oval(point, side * 0.016, Y * rad * 0.64, Z * rad * 0.557, sable, w, 16, 10)
        for j in range(2):

            def rim(t):
                return (
                    point
                    + side * 0.012
                    + (Y * cos(tau * t) + Z * 0.898 * sin(tau * t))
                    * rad
                    * (0.576 + j * 0.134)
                )

            tube(rim, 0.004, w, edge if j else copper, 18, 6)
        bead(point + side * 0.015, rad * 0.122, w, honey)
        for j in range(6):
            angle = tau * j / 6
            p = rim(j / 6)
            barb(
                p,
                (Y * cos(angle) + Z * sin(angle)) * rad * 0.652
                + side * 0.021
                + Y * 0.091,
                0.014,
                w,
                bark,
            )
    w = group(name + ".Paw")
    oval(
        paw + 0.018 * F, 0.069 * X, 0.078 * F, 0.046 * Z, bark, w, 22, 14, uv(231, 255)
    )
    for i in range(4):
        k = i - 1.5
        q = paw + X * k * 0.043 + F * (0.13 - 0.016 * abs(k)) - Z * 0.031
        line = [paw + X * k * 0.021, paw + X * k * 0.032 + F * 0.058 + 0.013 * Z, q]
        arc(line, lambda t: 0.014 + 0.009 * cos(pi * t) ** 2, w, bark, 14, 8, patch())
        oval(q, 0.021 * X, 0.033 * F, 0.026 * Z, rootwood, w, 14, 10)
        for j in [-1, 1]:
            arc([p + X * j * 0.009 + Z * 0.014 for p in line], 0.003, w, edge, 11, 5)
        bead(line[1] + Z * 0.012, 0.005, w, copper)
        tip = q + F * (0.089 if abs(k) < 1 else 0.065) + X * k * 0.017
        claw = [q, q.lerp(tip, 0.51) + Z * 0.004, tip - 0.0417 * Z]
        arc(claw, lambda t: 0.019 * (1 - 0.984 * t**1.496), w, edge, 14, 8)
        arc(
            [claw[0] + Z * 0.017, claw[1] + Z * 0.013, claw[2] + Z * 0.003],
            lambda t: 0.003 * (1 - 0.93 * t),
            w,
            honey,
            10,
            5,
        )
h.finish("Captive light")
counts = dict(Idle=118, Move=34, Attack=76, Hit=24, Victory=104, Yield=80)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    coil = cue(0, 19, 23, 35)
    twist = cue(7, 26, 29, 38)
    reach = cue(24, 37, 40, 68)
    sweep = cue(30, 41, 45, 57)
    rake = cue(14, 25, 43, 54)
    brace = cue(15, 32, 49, 67)
    ripple = cue(4, 18, 27, 49)
    guard = beat("Hit", 0, 0.241, 0.285, 0.614)
    recoil = beat("Hit", 0.194, 0.451, 0.504, 0.97)
    kneel = beat("Yield", 0, 0.742)
    bow = beat("Yield", 0.334, 0.974)
    lift = beat("Victory", 0.063, 0.292, 0.71, 0.937)
    toll = beat("Victory", 0.207, 0.397, 0.473, 0.656) + beat(
        "Victory", 0.59, 0.727, 0.763, 0.892
    )
    look = beat("Idle", 0.136, 0.357, 0.517, 0.684)
    breathe = sin(p)
    step = float(name == "Move")
    shift = P(
        0.018 * cos(p)
        + 0.048 * coil
        - 0.084 * sweep
        + 0.123 * guard
        - 0.076 * recoil
        + 0.105 * kneel,
        0.007 * breathe
        - 0.148 * coil
        + 0.269 * reach
        - 0.171 * recoil
        + 0.033 * lift
        + 0.047 * kneel,
        -0.03
        + 0.014 * breathe
        - 0.133 * coil
        - 0.047 * reach
        - 0.062 * recoil
        + 0.081 * lift
        - 0.291 * kneel
        - 0.046 * step * cos(2 * p),
    )
    turn = (
        Q(
            Z,
            0.021 * breathe
            + 0.246 * twist
            - 0.133 * sweep
            - 0.076 * guard
            + 0.115 * bow
            + 0.022 * step * cos(p),
        )
        @ Q(
            Y,
            -0.041 * breathe
            - 0.211 * twist
            + 0.127 * sweep
            + 0.193 * guard
            + 0.139 * bow,
        )
        @ Q(
            X,
            0.021 * cos(p)
            + 0.154 * coil
            - 0.039 * reach
            + 0.083 * recoil
            - 0.209 * lift
            + 0.166 * kneel
            + 0.045 * step * cos(2 * p),
        )
    )
    key("Root", turn, shift)
    # The amber image beats the reaching paw by twelve frames.
    flash = cue(5, 26, 26, 42)
    key(
        "Undertow",
        Q(X, 0.027 * breathe - 0.033 * flash),
        P(
            0,
            0.008 * breathe - 0.132 * flash + 0.042 * guard - 0.029 * toll,
            0.014 * flash - 0.008 * kneel + 0.004 * breathe,
        ),
    )
    key(
        "Neck",
        Q(Z, 0.148 * look - 0.195 * twist - 0.087 * sweep + 0.184 * guard + 0.106 * bow)
        @ Q(
            X,
            0.041 * breathe
            - 0.242 * coil
            + 0.095 * reach
            + 0.161 * guard
            - 0.184 * lift
            + 0.138 * bow
            + 0.061 * step * sin(2 * p),
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.044 * breathe
            + 0.249 * look
            - 0.103 * twist
            + 0.298 * guard
            - 0.234 * recoil
            - 0.214 * bow
            + 0.036 * step * sin(p),
        )
        @ Q(
            X,
            -0.021 * cos(p)
            + 0.192 * coil
            - 0.036 * reach
            - 0.358 * guard
            + 0.198 * recoil
            - 0.24 * toll
            + 0.089 * bow,
        )
        @ Q(
            Y,
            0.058 * sin(p * 2)
            + 0.127 * twist
            - 0.228 * look
            + 0.221 * guard
            + 0.248 * kneel,
        ),
    )
    for s in sides:
        key(
            f"Plume.{s}",
            Q(
                X,
                0.053 * cos(2 * p + s)
                - 0.298 * coil
                + 0.167 * sweep
                + 0.138 * look
                - 0.141 * recoil
                + 0.197 * toll
                - 0.281 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.072 * breathe
                    + 0.275 * ripple
                    + 0.181 * guard
                    + 0.228 * lift
                    + 0.311 * kneel
                    + 0.041 * step * cos(p)
                ),
            ),
        )
        key(
            f"Mirror.{s}",
            Q(
                X,
                0.257 * sin(p * 2)
                + s
                * (
                    0.186 * look
                    + 1.624 * ripple
                    + 2.4 * toll
                    + 0.645 * guard
                    + 0.391 * kneel
                ),
            ),
            P(
                s * (0.001 + 0.0021 * breathe + 0.014 * ripple + 0.026 * toll),
                0.003 * cos(p),
                0.004 * breathe,
            ),
        )
    for i in range(3):
        fan = cue(1 + 3 * i, 16 + 3 * i, 21 + 3 * i, 36 + 3 * i)
        key(
            f"Sail.{i}",
            Q(
                X,
                0.079 * sin(p - i * 0.919)
                + 0.287 * fan
                - 0.226 * reach
                - 0.202 * recoil
                + 0.228 * toll
                - 0.349 * bow
                + 0.081 * step * cos(p * 2 - i),
            )
            @ Q(
                Y,
                0.056 * sin(2 * p - i)
                + 0.213 * twist
                - 0.139 * guard
                + 0.091 * lift
                + 0.235 * bow,
            )
            @ Q(Z, 0.082 * sin(p - 0.867 * i) + 0.119 * sweep + 0.127 * recoil),
        )
    for n, (front, s, a, b, c, foot) in legs.items():
        phase = p + (pi if front == (s > 0) else 0)
        stride = step * cos(phase)
        swing = step * max(0, sin(phase))
        paw = rake if front and s > 0 else 0
        wind = twist if front and s > 0 else 0
        cross = sweep if front and s > 0 else 0
        anchor = brace if front and s < 0 else 0
        push = reach if front and s > 0 else 0
        # The opening arc lifts the wrist outside the head. The slash
        # finishes across the centre line; the opposite foot stays low.
        delta = P(
            s * 0.031 * swing
            + 0.288 * wind
            - 0.336 * cross
            - 0.06 * anchor
            + 0.124 * s * kneel,
            0.181 * stride
            - 0.116 * wind
            + 0.403 * push
            + 0.214 * anchor
            + (0.226 if front else -0.183) * kneel,
            0.164 * swing**2
            + 0.401 * paw
            + 0.251 * wind
            - 0.079 * cross * paw
            + 0.096 * sin(pi * anchor) ** 2,
        )
        angle = Q(Z, 0.735 * wind - 0.52 * cross) @ Q(
            X,
            -0.312 * wind
            + 0.139 * cross
            + 0.077 * recoil
            - 0.155 * swing
            + 0.058 * coil
            + (0.271 if front else -0.141) * kneel,
        )
        endpoint = foot + delta + angle @ (c - foot)
        socket = A(406, 287) + shift + turn @ (a - A(406, 287))
        top, bottom, slide = solve(
            a, b, c, socket, endpoint, (Y if front else F) + X * s * 0.173
        )
        key(n, turn.inverted() @ top, turn.inverted() @ slide)
        key(n + ".Lower", top.inverted() @ bottom)
        key(n + ".Hock", bottom.inverted() @ angle)
        key(n + ".Paw", angle.inverted() @ Q(X, -0.118 * paw))


bake(rig, tuple(counts.values()), pose)
