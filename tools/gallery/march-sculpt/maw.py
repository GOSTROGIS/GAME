"""The Maw Behind Mercy • Last Hunger of the Unmade.
blender -b -t 1 --python-exit-code 1 -P maw.py -- assets/characters/npcs/charnel-princes/maw-behind-mercy-v1.png maw_behind_mercy/model.glb
Front study measured at 613 x 920. The central slit opens on the missing
half of the First Light. The larger two of the seven hands reach past it.
"""

import bpy, sys, random
from math import tau, pi, sin, cos, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    tube,
    grid,
    group,
    mix,
    path,
    paint,
    material,
    joint,
    oval,
    smooth,
)
from performance import X, Y, Z, Q, V, bake

rng = random.Random(31367)
skin = h.front = paint("Prince of the Living Dark", Path(sys.argv[-2]).resolve())
shader = skin.node_tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.342
shader.inputs["Metallic"].default_value = 0.27


def finish(name, c, rough=0.38, metal=0.32):
    m = material(name, c)
    m.roughness = rough
    m.metallic = metal
    return m


pit = finish("Limitless interior", (0.0011, 0.00075, 0.0013), 0.98, 0)
lip = finish("Clotted velvet", (0.034, 0.011, 0.017), 0.47, 0.13)
mineral = finish("Buried violet", (0.059, 0.051, 0.066), 0.251, 0.49)
horn = finish("Oily horn", (0.015, 0.016, 0.023), 0.247, 0.45)
edge = finish("Chitin", (0.11, 0.092, 0.097), 0.237, 0.52)
dusk = finish("Hushed silver", (0.194, 0.171, 0.157), 0.213, 0.71)
gilt = finish("Guttering gold", (0.273, 0.167, 0.078), 0.403, 0.72)
light = finish("Last eclipse", (0.79, 0.436, 0.16), 0.243, 0.56)
light.use_nodes = True
iris = light.node_tree.nodes.get("Principled BSDF")
iris.inputs["Emission Color"].default_value = (0.82, 0.294, 0.077, 1)
iris.inputs["Emission Strength"].default_value = 1.9


def uv(x, y):
    return x / 613, 1 - y / 920


def height(y):
    return 0.218 + (900 - y) * 0.00377


def bead(c, r, m, w):
    oval(c, r * X, r * Y, r * Z, m, w, 7, 4)


def thread(line, r, w, m, n=18, k=7):
    tube(lambda u: path(line, u), r, w, m, n, k)


def silk(u, v):
    return uv(161 + 21 * v + 17 * sin(8 * u), 253 + 227 * u)


bpy.ops.object.armature_add()
rig = h.rig = bpy.context.object
rig.name = "The last hunger"
bpy.ops.object.mode_set(mode="EDIT")
h.bones = rig.data.edit_bones
root = h.bones[0]
root.name = "Root"
root.head = V((0, 0.19, height(485)))
root.tail = root.head + Z * 0.15
center = V((0, 0.088, height(350)))
joint("Head", center, center + Z * 0.36, "Root")
joint("Jaw", V((0, -0.15, height(567))), V((0, -0.19, height(721))), "Head")
joint("Eclipse", center, center - Y * 0.16, "Head")
for s in (-1, 1):
    p = V((s * 0.47, 0.222, height(340)))
    joint(f"Fold.{s}", p, p - Y * 0.39, "Head")
    q = V((s * 0.495, -0.106, height(582)))
    joint(f"Tendril.{s}", q, q - Z * 0.583, "Head")
    joint(f"Fray.{s}", q - Z * 0.583, q - Z * 0.933, f"Tendril.{s}")
# Two upper hands weave. Two central palms unclasp. A third bank braces
# the base of the throat. The terminal joints let individual claws lag.
arms = []
for id, s, row, rx, depth, scale, slope in [
    (2, -1, 207, 0.205, -0.439, 0.709, -0.016),
    (2, 1, 215, 0.189, -0.386, 0.727, 0.008),
    (1, -1, 316, 0.239, -0.513, 1, 0.057),
    (1, 1, 342, 0.266, -0.463, 0.99, 0.048),
    (3, 1, 415, 0.297, -0.452, 0.95, 0.092),
    (3, -1, 468, 0.239, -0.47, 0.977, 0.142),
    (4, 1, 522, 0.243, -0.395, 0.788, -0.082),
]:
    z = height(row)
    main = id == 1
    ext = 0.546 if id in (1, 3) else 0.354
    wrist = V((s * rx, depth, z - slope * 0.49))
    elbow = V((s * ext, depth + 0.16, z - slope * 1.49))
    base = V((s * ext * 0.86, 0.163, z - slope * 0.12))
    fore = f"Radius.{id}.{s}"
    hand = f"Palm.{id}.{s}"
    upper = f"Arm.{s}" if main else f"Brace.{id}.{s}"
    joint(upper, base, elbow, "Head")
    joint(fore, elbow, wrist, upper)
    joint(hand, wrist, wrist - s * X * 0.099, fore)
    fingers = []
    for j in range(5):
        d = (j - 1.5) * 0.058 * scale
        kn = wrist + V((-s * 0.149 * scale, -0.026, slope * 0.41 + d))
        kn2 = kn + V(
            (
                -s * [0.071, 0.106, 0.116, 0.087, 0.047][j] * scale,
                -0.024,
                slope * 0.32 + d * 0.183,
            )
        )
        end = kn2 + V(
            (
                -s * [0.044, 0.059, 0.065, 0.053, 0.044][j] * scale,
                0.041,
                slope * 0.16 - d * 0.141,
            )
        )
        if id == 2:
            kn.z -= 0.003 * s
            kn2.z -= 0.002 * s
            end.z -= 0.002 * s
        if j == 4:
            kn = wrist + V((-s * 0.025, 0.036, 0.082)) * scale
            kn2 = kn + V((-s * 0.092, 0.015, 0.063)) * scale
            end = kn2 + V((-s * 0.07, -0.01, -0.012)) * scale
        name = f"Clasp.{id}.{s}.{j}"
        joint(name, kn, kn2, hand)
        fingers.append((name, kn, kn2, end))
    arms.append((id, s, upper, fore, hand, base, elbow, wrist, fingers, scale))
h.sculpt()
head = group("Head")
jaw = group("Jaw")
# Mantle. Each cross section runs from the rolled edge of the aperture,
# over the cheek and under the recurved ribs, to the ridge along the back.
sections = [
    (23, 0.002, 0.007, 0.01, 0.006),
    (68, 0.011, 0.174, 0.151, 0.149),
    (109, 0.055, 0.297, 0.274, 0.282),
    (171, 0.222, 0.473, 0.412, 0.439),
    (237, 0.359, 0.588, 0.511, 0.582),
    (318, 0.474, 0.692, 0.553, 0.682),
    (401, 0.508, 0.711, 0.577, 0.709),
    (484, 0.413, 0.669, 0.529, 0.628),
    (550, 0.215, 0.59, 0.403, 0.516),
    (589, 0.009, 0.527, 0.315, 0.423),
    (637, 0.003, 0.347, 0.209, 0.281),
    (701, 0.002, 0.124, 0.125, 0.156),
    (761, 0.001, 0.015, 0.016, 0.026),
]


def section(t):
    return h.profile(sections, t)


def at(y):
    lo = 0
    hi = 1
    for _ in range(14):
        x = (lo + hi) * 0.5
        if section(x)[0] < y:
            lo = x
        else:
            hi = x
    return x


for s in (-1, 1):
    fold = f"Fold.{s}"

    def sideweight(v):
        return mix("Head", fold, 1 - h.ease((v - 0.11) * 1.61))

    def sectionpt(t, v):
        y, w, r, d, b = section(t)
        arch = (
            sin(16 * pi * v + t * 3.1)
            + 0.39 * sin(42 * pi * v + t * 6)
            + 0.17 * cos(82 * pi * v)
        )
        ripple = min(1, r / 0.42) * (0.019 + 0.021 * v) * arch
        x, a = h.profile(
            [
                (w, -0.94 * d),
                (w + (r - w) * 0.46, -d),
                (0.949 * r, -0.774 * d),
                (1.018 * r, -0.382 * d),
                (r, 0.02 * b),
                (0.903 * r, 0.487 * b),
                (0.638 * r, 0.805 * b),
                (0.35 * r, 0.916 * b),
                (0.074 * r, b),
                (0, 0.981 * b),
            ],
            v,
        )
        f = h.ease(v * 10) * h.ease((1 - v) * 8)
        return V(
            (
                s * (x + ripple * f * sin(pi * v)),
                a - ripple * f * cos(pi * v),
                height(y),
            )
        )

    def shade(t, v):
        y, w, r, d, b = section(t)
        if v < 0.35:
            x = sectionpt(t, v).x
            return uv(307 + x / 0.00377 * 0.97, min(659, max(54, y)))
        return uv(187 - 29 * sin(19 * v + 1.3 * t) + 19 * cos(5 * t), 187 + 371 * t)

    grid(
        91, 61, lambda u, v: (sectionpt(u, v), sideweight(v), shade(u, v)), skin, s > 0
    )

    # Inset vestibule and separate lips. Between them only the eclipse can
    # reflect light. The uprights run back under the upper and lower cusps.
    def cheek(t, v):
        y, w, r, d, b = section(t)
        gap = (0.028 + 0.031 * sin(pi * t * 5) ** 2) * sin(pi * t) ** 2
        return V(
            (
                s * (w * (1 - v) + gap * v),
                -0.94 * d
                + (d * 0.493 + 0.033 * min(1, d / 0.3)) * v
                + 0.003 * sin(t * 63) * v
                + 0.029 * sin(pi * v),
                height(y),
            )
        )

    grid(
        99,
        16,
        lambda t, v: (
            cheek(t, v),
            sideweight(0),
            uv(320 + 43 * v, 257 + 27 * sin(t * 14 + v)),
        ),
        skin,
        s < 0,
    )
    grid(
        91,
        8,
        lambda t, v: (
            cheek(t, 1) + V((s * 0.018 * v * sin(pi * t), 0.398 * v * sin(pi * t), 0)),
            sideweight(0),
            (0.5, 0.5),
        ),
        pit,
        s < 0,
    )
    for j in range(4):
        v = 1 - 0.014 * j**1.7
        tube(
            lambda t: cheek(t, v),
            lambda t: (0.013 if j == 0 else 0.0043) * sin(pi * t),
            sideweight(0),
            [lip, horn, mineral, horn][j],
            99,
            7,
        )
    tube(
        lambda t: sectionpt(t, 0),
        lambda t: 0.017 * sin(pi * t),
        sideweight(0),
        horn,
        111,
        9,
    )
    tube(
        lambda t: sectionpt(t, 0) - Y * 0.013 * sin(pi * t),
        lambda t: 0.0039 * sin(pi * t),
        sideweight(0),
        gilt,
        111,
        6,
    )
    for j in range(7):
        v0 = 0.155 + j * 0.118

        def ridge(t):
            return sectionpt(t, v0 + 0.028 * sin(t * 7 + j))

        tube(
            ridge,
            lambda t: (0.009 + 0.013 * j / 7) * sin(pi * t) ** 0.731,
            sideweight(v0),
            horn,
            73,
            6,
        )
        tube(
            lambda t: ridge(t)
            + V((s * sin(pi * v0), -cos(pi * v0), 0)) * 0.012 * sin(pi * t),
            lambda t: 0.0038 * sin(pi * t),
            sideweight(v0),
            edge,
            68,
            5,
        )
    for j, y in enumerate([94, 127, 159, 193, 243, 299, 364, 418, 475, 535, 603]):
        # A crest, two blade flutes and a secondary hook on each shoulder scale
        t0 = at(y)
        w = sideweight(0.389)
        base = sectionpt(t0, 0.421)
        ext = 0.117 + 0.089 * sin((j + 1) / 12 * pi)

        def spur(u):
            return path(
                [
                    sectionpt(max(0, t0 - 0.044), 0.679),
                    base,
                    base + V((s * ext * 0.582, -0.092, 0.047)),
                    base + V((s * ext, -0.148, -0.044)),
                    base + V((s * ext * 0.94, -0.221, -0.16 - 0.106 * j / 11)),
                ],
                u,
            )

        def prong(u, v):
            n = (spur(min(1, u + 0.001)) - spur(max(0, u - 0.001))).normalized()
            a = n.cross(Y).normalized()
            b = n.cross(a)
            r = (0.099 + 0.048 * j / 11) * smooth(
                [0.52, 1.1, 0.735, 0.373, 0.003], u * 4
            )
            ang = tau * v
            p = spur(u) + r * (0.745 * a * cos(ang) + b * sin(ang)) * (
                1 + 0.122 * sin(ang * 5)
            )
            return p, w, uv(173 + 21 * cos(ang) + 27 * (1 - u), 188 + 84 * u)

        grid(23, 12, prong, skin)
        for k in [0, 0.43, 0.817]:
            tube(lambda u: prong(u, k)[0], lambda u: 0.007 * (1 - u), w, edge, 19, 5)
        thread(
            [
                spur(0.38),
                spur(0.56) + Y * 0.031,
                spur(0.684) + V((s * 0.12, 0.038, -0.063)),
            ],
            lambda u: 0.033 * (1 - u),
            w,
            horn,
        )

        # Repeated chevrons bind the heavy plates across the unseen back.
        def rib(u):
            return sectionpt(t0 - 0.029 * sin(pi * u) + 0.035 * u, 0.984 - 0.59 * u)

        tube(
            rib,
            lambda u: (0.041 + 0.019 * sin(j)) * (0.295 + sin(pi * u)),
            lambda u: sideweight(0.984 - 0.59 * u),
            horn,
            32,
            9,
        )
        tube(
            lambda u: rib(u) + 0.031 * Z * sin(pi * u),
            lambda u: 0.008 * sin(pi * u),
            lambda u: sideweight(0.984 - 0.59 * u),
            edge,
            32,
            6,
        )
        thread(
            [rib(0.3), rib(0.28) + Y * 0.1, rib(0.24) + Y * 0.183 - Z * 0.134],
            lambda u: 0.052 * (1 - u),
            head,
            mineral,
        )
    for j in range(16):
        t0 = at(472 + rng.uniform(-14, 32))
        v = 0.036 + j * 0.049
        p = sectionpt(t0, v)
        down = height(682 + rng.uniform(0, 85))
        length = p.z - (
            height(873 - 101 * sin(pi * v) + rng.uniform(-27, 26))
            if j % 4 == 1
            else down
        )

        # Sulphur-edged pleats. Each outer tatter changes from Fold to Tendril
        # at the stalk, then passes to Fray for a separate recovery in the water.
        def hem(u, vv):
            q = sectionpt(t0, v + vv * 0.063)
            l = length * (1 - 0.13 * vv - 0.027 * cos(vv * 14))
            return q + V(
                (
                    -q.x * (0.22 + 0.134 * vv) * u + 0.033 * s * sin(6 * u + j) * u,
                    -q.y * 0.248 * u + 0.025 * sin(10 * vv + u) * u,
                    -l * u,
                )
            )

        def train(u):
            return (
                mix(fold, f"Tendril.{s}", h.ease(u * 2))
                if u < 0.5
                else mix(f"Tendril.{s}", f"Fray.{s}", h.ease(u * 2 - 1))
            )

        grid(
            19,
            6,
            lambda u, vv: (
                hem(u, vv),
                train(u),
                uv(215 + 21 * vv + 10 * sin(3 * u), 505 + 114 * u),
            ),
            skin,
            s > 0,
        )
        tube(lambda u: hem(u, 0), lambda u: 0.0081 * (1 - 0.96 * u), train, horn, 21, 5)
        tube(lambda u: hem(0.998, u), 0.0028, train(0.998), gilt, 10, 5)
    for j in range(4):
        p = sectionpt(at(487 + j * 29), 0.271 + 0.105 * j)
        end = V((s * (0.524 - 0.112 * j), 0.147 * j - 0.37, height(858 - 38 * j)))

        def quill(u):
            return path(
                [
                    p,
                    p + V((s * 0.112, -0.047, -0.225)),
                    p.lerp(end, 0.53) + s * 0.087 * X,
                    end,
                ],
                u,
            )

        tube(quill, lambda u: 0.064 * (1 - u) ** 0.704, train, horn, 36, 9)
        tube(
            lambda u: quill(u) - 0.059 * Y * (1 - u) ** 0.704,
            lambda u: 0.006 * (1 - u),
            train,
            edge,
            31,
            5,
        )

# Elongated keel under the throat. Distinct barbs turn towards each other
# to form the pierced tip of the painted hourglass.
for s in [-1, 1]:
    for j in range(2):

        def barbel(u):
            return (
                path(
                    [
                        V((0.02 * s, -0.313, height(582))),
                        V((0.096 * s, -0.25, height(683))),
                        V((0.137 * s, -0.183, height(758))),
                        V((0.104 * s, -0.218, height(827))),
                        V((0, -0.256, height(865))),
                    ],
                    u,
                )
                + (Z * 0.089 + Y * 0.084) * j
            )

        tube(barbel, lambda u: 0.026 - 0.014 * u, jaw, horn, 42, 9)
        tube(
            lambda u: barbel(u) - Y * (0.026 - 0.014 * u),
            lambda u: 0.0036 * (1 - u),
            jaw,
            edge,
            38,
            5,
        )
    thread(
        [
            V((0, -0.246, height(805))),
            V((s * 0.067, -0.261, height(856))),
            V((s * 0.052, -0.257, height(891))),
            V((0, -0.256, height(909))),
        ],
        lambda u: 0.019 * (1 - u),
        jaw,
        mineral,
    )
thread(
    [
        V((0, -0.299, height(561))),
        V((0, -0.278, height(703))),
        V((0, -0.246, height(868))),
    ],
    lambda u: 0.052 - 0.041 * u,
    jaw,
    horn,
    32,
    11,
)
for j in range(8):
    bead(
        V((0, -0.35 + 0.012 * j, height(591 + 27 * j))),
        0.014 - 0.0009 * j,
        dusk if j == 0 else edge,
        jaw,
    )
for j in range(19):
    t = 0.061 + j * 0.046
    y, w, r, d, b = section(t)
    p = V((0, b, height(y)))
    oval(p, X * r * 0.121, Y * 0.043, Z * 0.084, mineral, head, 11, 6)
    thread(
        [p, p + Y * 0.086, p + Y * 0.128 - Z * 0.082],
        lambda u: 0.035 * (1 - u),
        head,
        horn,
        9,
    )
# The split skin closes in front of an eclipse. Only a crescent is lit
# until the two interior curtains pull clear on the held breath.
oval(center + Y * 0.161, X * 0.494, Y * 0.259, Z * 0.898, pit, head, 25, 18)
orb = group("Eclipse")
sun = center - Y * 0.147
oval(sun, X * 0.187, Y * 0.062, Z * 0.187, pit, orb, 36, 18)


def ring(u):
    return sun + 0.187 * (X * cos(tau * u) + Z * sin(tau * u))


tube(ring, 0.016, orb, horn, 80, 8)
tube(lambda u: ring(u) - Y * 0.015, 0.005, orb, gilt, 80, 6)
tube(lambda u: ring(u * 0.501 + 0.252) - Y * 0.019, 0.006, orb, light, 42, 6)
for j in range(33):
    p = ring(j / 33)
    thread(
        [
            p,
            p + (p - sun) * 0.132,
            p + (p - sun) * rng.uniform(0.166, 0.316) + Y * 0.024,
        ],
        lambda u: 0.009 * (1 - u),
        orb,
        gilt,
        5,
        5,
    )

# Long flattened hands. Each tendon grows out of the web rather than
# terminating at a ball joint. The five rays have separate curl bones.
for id, s, upper, fore, hand, base, elbow, wrist, fingers, scale in arms:

    def aw(u):
        return (
            mix(upper, fore, h.ease((u - 0.363) * 4))
            if u < 0.696
            else mix(fore, hand, h.ease((u - 0.756) * 4.23))
        )

    def arm(u):
        return path([base, elbow, wrist], u)

    tube(
        arm,
        lambda u: (0.058 + 0.053 * (1 - u)) * scale,
        aw,
        skin,
        32,
        12,
        lambda u, v: uv(197 + 14 * sin(v * tau), 346 + 53 * u),
    )
    for k in range(5):
        tube(
            lambda u: arm(u)
            + scale
            * (0.058 + 0.039 * (1 - u))
            * (Z * sin(k * 1.053) - Y * cos(k * 1.053)),
            lambda u: 0.016 * scale * (1 - u * 0.6),
            aw,
            horn,
            19,
            5,
        )

    def handpoint(u, v):
        point = path(
            [elbow, wrist, (fingers[0][1] + fingers[3][1]) / 2], u * 0.72 + 0.28
        )
        q = tau * v
        return (
            point
            - Y * 0.011 * scale
            + scale
            * (0.097 * Z * sin(q) + 0.051 * Y * cos(q))
            * (0.878 + 0.163 * u + 0.058 * cos(q * 7))
            * (1 - h.ease((u - 0.693) / 0.307)),
            aw(0.56 + 0.54 * u),
            uv(218 + 13 * cos(q), 322 + 38 * u + 8 * sin(q)),
        )

    grid(16, 18, handpoint, skin, s > 0)
    for j, (name, kn, kn2, end) in enumerate(fingers):
        w = group(name)
        rake = wrist.lerp(elbow, 0.684) + Z * (kn.z - wrist.z) * 0.892 - Y * 0.021

        def claw(u):
            return path(
                [rake, wrist + Z * (kn.z - wrist.z) * 0.861 - Y * 0.059, kn, kn2, end],
                u,
            )

        def grip(u):
            return (
                mix(fore, hand, h.ease(u * 4))
                if u < 0.31
                else mix(hand, name, h.ease((u - 0.349) * 4.07))
            )

        radius = 0.0243 * scale * (0.76 if j == 4 else 1)

        def knuckles(u):
            return radius * smooth([0.657, 1, 1.276, 0.85, 1.186, 0.826, 0.394], u * 6)

        tube(
            claw,
            knuckles,
            grip,
            skin,
            26,
            9,
            lambda u, v: uv(263 + 53 * u, 316 + 5 * cos(v * tau) - 4 * u),
        )
        for direction in [-1, 1]:
            tube(
                lambda u: claw(u) + knuckles(u) * (-Y * 0.86 + Z * 0.45 * direction),
                lambda u: 0.0039 * scale * (1 - u**4),
                grip,
                mineral,
                18,
                5,
            )
        for m, p in enumerate([kn, kn2]):
            d = radius * (1.212 - 0.066 * m)
            oval(p, X * d * 1.292, Y * d, Z * d, mineral, w, 9, 6)
            tube(
                lambda u: p
                - d * Y * sin(pi * u)
                + 0.92 * d * Z * cos(pi * u)
                - s * d * X * 0.281,
                0.00281 * scale,
                w,
                dusk,
                7,
                5,
            )
            thread(
                [
                    p - d * Y * 0.873,
                    p - Y * d * 1.26 - s * X * 0.021,
                    p - Y * d * 1.366 - s * X * 0.044,
                ],
                lambda u: 0.0092 * (1 - u),
                w,
                edge,
                5,
                5,
            )
        nail = end - s * X * 0.029 * scale + Y * 0.022 * scale
        thread(
            [claw(0.81) - Y * radius * 0.82, end - Y * radius * 0.681, nail],
            lambda u: radius * 0.744 * (1 - u**1.26),
            w,
            edge,
            9,
            6,
        )
        thread(
            [claw(0.84) - Y * radius * 1.279, end - Y * radius * 1.082, nail],
            lambda u: 0.0027 * (1 - u),
            w,
            dusk,
            7,
            4,
        )

h.finish("Custodian of the unseen half")


def pose(name, t, p, key, beat):
    draw = beat("Attack", 0.028, 0.288, 0.334, 0.474)
    openwide = beat("Attack", 0.201, 0.426, 0.616, 0.909)
    reach = beat("Attack", 0.365, 51 / 98, 0.522, 0.831)
    clasp = beat("Attack", 0.497, 0.599, 0.67, 0.816)
    snatch = beat("Attack", 0.427, 51 / 98, 51 / 98, 0.594)
    hit = beat("Hit", 0.006, 0.21, 0.267, 0.979)
    bloom = beat("Victory", 0.092, 0.459, 0.652, 0.973)
    settle = beat("Yield", 0.018, 0.918)
    swim = 1 if name == "Move" else 0
    key(
        "Root",
        Q(
            Z,
            0.084 * sin(p)
            + 0.158 * draw
            - 0.072 * reach
            + 0.233 * hit
            - 0.22 * bloom
            + 0.227 * settle,
        ),
        V(
            (
                0.053 * sin(p) + 0.124 * hit,
                0.21 * draw - 1.042 * reach - 0.218 * snatch + 0.241 * hit,
                0.054 * sin(p) + 0.116 * draw + 0.139 * bloom - 0.093 * settle,
            )
        ),
    )
    key(
        "Head",
        Q(
            X,
            0.041 * cos(p)
            - 0.192 * draw
            + 0.137 * reach
            - 0.27 * hit
            - 0.177 * bloom
            + 0.397 * settle
            + 0.188 * swim,
        )
        @ Q(Y, 0.047 * sin(p) + 0.164 * hit - 0.156 * bloom + 0.116 * settle),
    )
    key(
        "Jaw",
        Q(
            X,
            -0.075 * sin(p)
            - 0.329 * draw
            + 0.202 * reach
            + 0.379 * clasp
            + 0.112 * hit
            - 0.364 * bloom
            - 0.153 * settle
            + 0.134 * swim,
        ),
    )
    key(
        "Eclipse",
        Q(
            Y,
            0.474 * sin(p)
            + 0.724 * draw
            - 1.922 * openwide
            + 0.133 * hit
            + pi * bloom
            - 0.931 * settle,
        ),
        -Y * (0.215 * openwide + 0.235 * bloom),
    )
    for s in [-1, 1]:
        key(
            f"Fold.{s}",
            Q(
                Z,
                s
                * (
                    0.018 * cos(p + s)
                    - 0.018 * draw
                    + 0.434 * openwide
                    + 0.175 * hit
                    + 0.444 * bloom
                    - 0.054 * settle
                    + 0.047 * swim
                ),
            ),
        )
        key(
            f"Tendril.{s}",
            Q(
                X,
                0.122 * sin(p + s)
                + 0.237 * draw
                + 0.442 * reach
                - 0.17 * hit
                - 0.128 * settle
                + 0.455 * swim,
            )
            @ Q(Y, -s * (0.098 * sin(p) + 0.231 * openwide + 0.231 * bloom)),
        )
        key(
            f"Fray.{s}",
            Q(
                X,
                0.167 * sin(p + s - 1)
                - 0.49 * draw
                - 0.169 * reach
                - 0.33 * clasp
                + 0.255 * hit
                - 0.228 * bloom
                + 0.237 * settle
                + 0.435 * swim,
            ),
        )
    for i, (id, s, upper, fore, hand, base, elbow, wrist, fingers, scale) in enumerate(
        arms
    ):
        phase = p + i * 1.16
        main = id == 1
        lift = sin(phase) * 0.061
        flourish = 0.279 if id == 2 else -0.299 if id != 1 else 0.199 * s
        strain = beat(
            "Attack",
            0.071 + i * 0.019,
            0.23 + i * 0.023,
            0.324 + i * 0.031,
            0.58 + i * 0.031,
        )
        key(
            upper,
            Q(
                Z,
                s
                * (
                    0.022 * sin(phase)
                    + 0.169 * strain
                    + (-0.012 if main else 0.041) * openwide
                    - (0.741 if main else 0.032) * reach
                    + (0.121 if main else 0) * clasp
                    + 0.07 * hit
                    + 0.027 * bloom
                    - 0.042 * settle
                    + 0.049 * swim
                ),
            )
            @ Q(
                X,
                -lift
                - 0.095 * draw
                + (0.426 * reach if main else -flourish * openwide)
                - 0.202 * hit
                - 0.119 * bloom
                + 0.354 * settle,
            ),
        )
        key(
            fore,
            Q(
                Z,
                s
                * (
                    0.047 * cos(phase)
                    + 0.241 * strain
                    + (1.206 if main else 0.305) * reach
                    + (0.108 if main else 0.017) * clasp
                    + 0.241 * hit
                    + 0.351 * bloom
                    - 0.119 * settle
                ),
            )
            @ Q(Y, s * (lift + flourish * bloom - 0.122 * settle)),
        )
        key(
            hand,
            Q(
                Z,
                s
                * (
                    0.079 * sin(phase)
                    + 0.521 * strain
                    + (0.878 if main else 0.346) * reach
                    - 0.076 * clasp
                    + 0.326 * hit
                    + 0.644 * bloom
                    - 0.274 * settle
                ),
            )
            @ Q(X, lift + 0.352 * draw - 0.173 * reach + 0.187 * hit - 0.214 * bloom),
        )
        for j, (finger, *_) in enumerate(fingers):
            oppose = -0.617 if j == 4 else 1
            ripple = beat(
                "Attack",
                0.03 + 0.051 * j,
                0.21 + 0.044 * j,
                0.24 + 0.047 * j,
                0.45 + 0.028 * j,
            )
            key(
                finger,
                Q(
                    Z,
                    s
                    * oppose
                    * (
                        0.117 * sin(phase + j)
                        - 0.491 * ripple
                        + 0.136 * reach
                        - 0.726 * clasp
                        - 0.491 * hit
                        + 0.21 * bloom
                        - 0.435 * settle
                    ),
                )
                @ Q(
                    Y,
                    s
                    * (j - 1.621)
                    * (
                        0.014 * sin(phase + j)
                        + 0.095 * openwide
                        + 0.182 * bloom
                        - 0.053 * settle
                    ),
                ),
            )


bake(rig, (128, 54, 98, 27, 112, 84), pose)
