"""Choir Cicada · Orra’s lost harmony.
blender -b -t 1 -P choircicada.py -- /tmp/choir_cicada/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(1237)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/choir_cicada.png"
h.front = scale = paint("Ivory cicada", art)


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


def uv(u, v):
    return u / 493, 1 - v / 740


arm = bpy.data.armatures.new("Discarded voice")
rig = h.rig = bpy.data.objects.new("Choir Cicada", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
from harbor_mesh import solve

thorax = V((0, -0.137, 0.733))
head = V((0, -0.678, 0.986))
tail = V((0, 0.296, 0.71))
hinge = V((0, -0.207, 1.216))
joint("Body", thorax, head, "Root")
joint("Head", head, head + F * 0.203, "Body")
joint("Abdomen", tail, tail + Y * 0.339, "Body")
joint("Beak", head + F * 0.186, head + F * 0.265 - Z * 0.243, "Head")
legs = {}
for s in sides:
    k = f".{s}"
    joint("Wing" + k, hinge, hinge + Y * 0.921 - Z * 0.402 + X * s * 0.352, "Body")
    joint("Hood" + k, head + X * 0.229 * s, head + X * 0.293 * s - Z * 0.377, "Head")
    p = head + V((s * 0.194, -0.19, -0.058))
    joint("Sac" + k, p, p + F * 0.066 - Z * 0.247, "Head")
    for i, (y, kx, ky, kz, x, fy) in enumerate(
        [
            (-0.421, 0.529, -0.721, 0.462, 0.684, -0.966),
            (-0.052, 0.679, -0.185, 0.544, 0.821, -0.332),
            (0.081, 0.718, 0.222, 0.41, 0.818, 0.658),
        ]
    ):
        label = f".{i}{k}"
        a = V((s * 0.238, y, 0.392 - 0.116 * (i == 2)))
        b = V((s * kx, ky, kz))
        c = V((s * x, fy, 0.101))
        legs[label] = a, b, c, s, i
        joint("Femur" + label, a, b, "Body")
        joint("Tibia" + label, b, c, "Femur" + label)
        joint("Tarsus" + label, c, c - Z * 0.096, "Tibia" + label)
home = V((0, -0.29, 0.657))
for i in range(11):
    joint(f"Choir.{i}", home, home + Z * 0.054, "Root")
h.sculpt()
carapace = layer("Old bone", 0.472, 0.129)
weave = layer("Choir linen", 0.752, 0.061)
chitin = layer("Wing panels", 0.414, 0.328)
sac = layer("Scarlet tymbal", 0.259, 0.116)
gilt = layer("Shutter frame", 0.417, 0.488)
chalk = ink("Limestone", (0.311, 0.243, 0.173), 0.485)
jointink = ink("Bone seams", (0.065, 0.039, 0.024), 0.517)
brown = ink("Shell", (0.119, 0.087, 0.064), 0.476)
iron = ink("Wrought iron", (0.053, 0.033, 0.017), 0.321, 0.587)
inkred = ink("Veins", (0.32, 0.029, 0.014), 0.284, 0.051)
glaze = ink("Wet red", (0.927, 0.163, 0.056), 0.216, 0.031, 0.081, 0.42)
muslin = ink("Fray", (0.027, 0.02, 0.019))
dust = ink("Choir dust", (0.901, 0.589, 0.272), 0.415, 0.244, 0.756, 0.867)
powder = ink("Husk", (0.657, 0.323, 0.153), 0.511, 0.196, 0.4, 0.493)
air = ink("Exhalation", (0.743, 0.504, 0.359), 0.562, 0.014, 0.116, 0.16)
feather = ink("Choir motes", (0.943, 0.749, 0.487), 0.242, 0.211, 1.3)
body = group("Body")
face = group("Head")
# Stacked abdominal plates taper beneath the wings. The sternum begins
# behind the paired lungs and remains exposed between the front coxae.
oval(thorax, X * 0.394, Y * 0.528, Z * 0.432, carapace, body, 33, 22, uv(248, 433))
for i in range(8):
    u = i / 7
    p = V((0, 0.071 + u * 0.778, 0.686 - u * 0.331))
    w = mix("Body", "Abdomen", ease(u * 3))
    d = (Y - Z * 0.472).normalized()
    n = X.cross(d)
    r = 0.382 - 0.223 * u * u
    oval(p, X * r, n * r, d * 0.179, carapace, w, 25, 15, uv(295, 507))
    ring(p + d * 0.032, X * (r - 0.002), n * (r - 0.002), 0.008, w, jointink, 25)
    for s in sides:
        c = p + X * r * s
        oval(c, X * 0.007, Y * 0.024, Z * 0.015, tar, w, 11, 6)
        ring(c, Y * 0.024, Z * 0.015, 0.0038, w, brown, 13)
for i in range(7):
    p = V((0, -0.562 - 0.09 * i / 7, 0.448 + i * 0.053))
    for s in sides:
        q = p + V((s * 0.196, 0.037, 0.099))
        arc(
            [p, p + V((s * 0.098, 0.006, 0.036)), q],
            lambda t: 0.023 + 0.026 * sin(pi * t),
            body,
            brown,
        )
        arc(
            [p + F * 0.022, p + V((s * 0.098, -0.033, 0.036)), q + F * 0.017],
            0.006,
            body,
            chalk,
        )
# Scalloped ivory brow, divided mouth and fully rounded compound eyes.
oval(head, X * 0.321, F * 0.234, Z * 0.254, scale, face, 32, 21, uv(122, 300))
for s in sides:
    k = f".{s}"
    p = head + V((s * 0.197, -0.172, 0.047))
    d = (F + X * s * 0.491).normalized()
    a = Z.cross(d)
    oval(p, a * 0.097, Z * 0.101, d * 0.085, tar, face, 21, 14)
    ring(p + d * 0.035, a * 0.092, Z * 0.095, 0.012, face, jointink)
    ring(p + d * 0.042, a * 0.09, Z * 0.094, 0.004, face, bronze)
    oval(p + d * 0.034, a * 0.086, Z * 0.089, d * 0.064, pupil, face, 29, 16)
    for i in range(13):
        theta = rf(0.13, 1.336)
        phi = rf(0, tau)
        point = (
            p
            + d * (0.034 + 0.064 * cos(theta))
            + sin(theta) * (Z * 0.089 * sin(phi) + a * 0.086 * cos(phi))
        )
        bead(point, 0.0029, face, brown, 6)
    for j in range(3):
        bead(
            p + d * 0.092 + Z * (0.029 - j * 0.008) + a * (-0.023 + j * 0.009),
            0.0063 - 0.0013 * j,
            face,
            sun,
        )
    for i in range(3):

        def ridge(t):
            return path(
                [
                    head + V((s * x, -y, z + i * 0.034))
                    for x, y, z in [
                        (0.004, 0.234, 0.023),
                        (0.087, 0.216, 0.061),
                        (0.154, 0.184, 0.119),
                        (0.228, 0.138, 0.116),
                    ]
                ],
                t,
            )

        tube(
            ridge,
            lambda t: 0.028 - 0.012 * t,
            face,
            carapace,
            17,
            8,
            lambda t, v: uv(109 + 24 * t, 286 - 9 * i + 4 * sin(tau * v)),
        )
        tube(lambda t: ridge(t) + F * (0.026 - 0.012 * t), 0.0023, face, brown, 17, 4)

    def jaw(t):
        return path(
            [
                head + V((s * x, -y, z))
                for x, y, z in [
                    (0.073, 0.193, 0.013),
                    (0.045, 0.244, -0.047),
                    (0.023, 0.262, -0.136),
                    (0.007, 0.245, -0.217),
                ]
            ],
            t,
        )

    tube(
        jaw,
        lambda t: 0.052 * (1 - t) + 0.004,
        group("Beak"),
        carapace,
        21,
        11,
        lambda t, v: uv(118 + 4 * sin(tau * v), 292 + t * 28),
    )
    tube(
        lambda t: jaw(t) + F * (0.044 * (1 - t) + 0.006),
        0.003,
        group("Beak"),
        chalk,
        11,
        4,
    )
    # Vascular pattern and waxy glints remain anchored as each sac swells.
    w = group("Sac" + k)

    def lung(t, v):
        z, r, y, x = profile(
            [
                (-0.356, 0.005, 0.24, 0.189),
                (-0.33, 0.079, 0.251, 0.211),
                (-0.253, 0.138, 0.247, 0.223),
                (-0.155, 0.149, 0.241, 0.208),
                (-0.058, 0.114, 0.207, 0.171),
                (0.013, 0.051, 0.188, 0.133),
                (0.021, 0.002, 0.173, 0.121),
            ],
            t,
        )
        a = tau * v
        d = r * (1 + 0.026 * sin(6 * a + 4 * t) + 0.014 * cos(13 * a - 3 * t))
        q = head + V((s * x + d * sin(a), -y - d * cos(a) * 0.877, z))
        return q, w, uv(184 + 27 * sin(a), 382 - 62 * t + 3 * cos(a))

    grid(29, 48, lung, sac)
    for i in range(9):
        phase = i / 9
        tube(
            lambda t: lung(t, phase + 0.033 * sin(8 * t + i))[0],
            lambda t: 0.0009 + 0.0021 * sin(t * pi),
            w,
            inkred,
            25,
            4,
        )
        for j in [-1, 1]:
            tube(
                lambda t: lung(
                    0.512 - 0.26 * t,
                    phase + 0.033 * sin(8 * (0.512 - 0.26 * t) + i) + j * 0.041 * t,
                )[0],
                lambda t: 0.002 * (1 - t),
                w,
                inkred,
                9,
                4,
            )
    for i in range(5):
        q = lung(rf(0.46, 0.674), rf(-0.086, 0.081))[0]
        bead(q, rf(0.003, 0.007), w, glaze)


# The hood is open in front, lifted above the eyes and ragged at the hem.
def hood(t, v):
    a = (v - 0.5) * pi
    n = cos(a)
    r = 0.412 * (1 - 0.228 * t)
    z = 1.086 + 0.221 * n - 0.081 * t
    p = V(
        (
            r * sin(a),
            -0.966 + 0.987 * t,
            z + 0.025 * sin(9 * a + t * 8) + 0.015 * cos(17 * t + a),
        )
    )
    return (
        p,
        mix("Head", "Body", ease(t)),
        uv(152 + 19 * sin(a), 241 + 7 * sin(t * tau)),
    )


grid(29, 54, hood, weave, False)
tube(lambda t: hood(0, t)[0], 0.006, face, muslin, 52, 5)
for s in sides:
    k = f".{s}"

    def cowl(t, v):
        p, w, _ = hood(v, 1 if s > 0 else 0)
        p.x += (
            s
            * ease(t * 5)
            * (0.027 * sin(11 * v + 5 * t) + 0.016 * cos(24 * v - 3 * t) + 0.02 * t)
        )
        p.z -= t * (
            0.442 + 0.353 * abs(sin(v * pi)) + 0.069 * cos(v * 34) + 0.054 * sin(v * 13)
        )
        p.y += t * (0.047 * sin(v * 21) + 0.178)
        d = ease(t * 2.3)
        return (
            p,
            tuple((n, x * (1 - d)) for n, x in w) + (("Hood" + k, d),),
            uv(243 + 9 * sin(v * tau), 278 + 77 * t),
        )

    grid(25, 29, cowl, weave, s > 0)
    tube(lambda t: cowl(0, t)[0], 0.006, lambda t: cowl(0, t)[1], muslin, 29, 5)
    for i in range(24):
        v = i / 24
        end, w, _ = cowl(1, v)
        n = V((rf(-0.032, 0.032), 0.052, -rf(0.017, 0.066)))
        arc(
            [end, end + n * 0.612 + X * 0.011, end + n],
            lambda t: 0.0048 * (1 - t),
            w,
            muslin,
            6,
            4,
        )
    for i in range(9):
        t = i / 9
        tube(lambda u: cowl(u, t)[0], 0.0023, lambda u: cowl(u, t)[1], muslin, 21, 4)
# A worn double binding, dry lint and the shadowed seam of the hood.
for v in [0.038, 0.072]:
    tube(lambda t: hood(v, t)[0], 0.0039, face, muslin, 48, 4)
for i in range(41):
    v = rf(0, 1)
    p, w, _ = hood(0, v)
    d = V((rf(-0.009, 0.009), -0.014, rf(-0.033, -0.006)))
    arc(
        [p, p + d * 0.56 + F * 0.006, p + d],
        lambda t: 0.0016 * (1 - t),
        w,
        muslin,
        6,
        3,
    )
arc(
    [
        head + V((0, -0.271, 0.017)),
        head + V((0, -0.255, 0.084)),
        head + V((0, -0.223, 0.171)),
    ],
    0.011,
    face,
    chalk,
)
for i in range(5):
    q = V((0, -0.199 + 0.087 * i, 1.459 - 0.068 * i))
    oval(
        q,
        X * (0.061 + i * 0.022),
        Y * 0.113,
        Z * 0.122,
        carapace,
        body,
        17,
        12,
        uv(244, 430),
    )
    ring(q, Y * 0.093, X * (0.064 + i * 0.021), 0.007, body, bronze)
# Curved paired shutters. All lancets, quatrefoils and iron hinges use
# common surface coordinates so that the traceries read on both sides.
for s in sides:
    k = f".{s}"
    w = group("Wing" + k)

    def glass(t, v):
        r = sin(pi * t) ** 1.041
        x = 0.009 + 0.441 * t + 0.172 * r + 0.072 * sin(v * pi) * r
        y = -0.218 + 1.312 * t + r * (v - 0.5) * 0.808
        z = 1.567 - 1.422 * t + r * (v - 0.5) * 0.839
        return V((x * s, y, z)), w, uv(293 + 104 * t + 23 * v, 197 + 217 * t - 44 * v)

    grid(54, 31, glass, chitin, s > 0)
    for u in [0, 0.037, 0.117, 0.456, 0.5, 0.544, 0.886, 0.963, 1]:

        def spine(t):
            return glass(t, u)[0]

        tube(
            spine,
            0.014 if u in [0, 0.5, 1] else 0.006,
            w,
            gilt,
            53,
            7,
            lambda t, v: uv(307 + 17 * t, 273 + 14 * sin(tau * v)),
        )
        if u in [0.037, 0.456, 0.544, 0.963]:
            tube(lambda t: spine(t) + X * s * 0.005, 0.0026, w, brass, 43, 4)
    for v in [0.286, 0.714]:
        for u in [0.204, 0.562]:

            def trefoil(t):
                angle = tau * t
                f = 1 + 0.203 * cos(angle * 4)
                return glass(u + 0.053 * cos(angle) * f, v + 0.118 * sin(angle) * f)[0]

            tube(trefoil, 0.006, w, bronze, 34, 6)
            tube(
                lambda t: glass(u + 0.077 * cos(tau * t), v + 0.16 * sin(tau * t))[0],
                0.004,
                w,
                brass,
                33,
                5,
            )
            for m in [-1, 1]:
                for sign in [-1, 1]:
                    a = v + 0.083 * m

                    def window(t):
                        x, y = profile(
                            [
                                (0.278, 0),
                                (0.296, 0.64),
                                (0.338, 1),
                                (0.421, 0.923),
                                (0.458, 0.639),
                                (0.482, 0),
                            ],
                            t,
                        )
                        return glass(x + (u - 0.204), a + sign * y * 0.081)[0]

                    tube(window, 0.0056, w, bronze, 16, 6)
        for side in sides:

            def pointed(t):
                return glass(
                    0.656 + 0.292 * t, v + 0.143 * side * sin(pi * t) ** 0.536
                )[0]

            tube(pointed, 0.0054, w, bronze, 19, 5)
    for u in [0.146, 0.267, 0.408, 0.614]:
        q = glass(u, 0.5)[0]
        d = (glass(u + 0.02, 0.5)[0] - q).normalized()
        x = d.cross(X).normalized()
        tube(lambda t: q + d * (t - 0.5) * 0.065, 0.018, w, iron, 6, 9)
        for j in sides:
            ring(
                q + d * j * 0.026,
                x * 0.019,
                d.cross(x) * 0.019,
                0.0024,
                w,
                brass,
                12,
                4,
            )
            arc(
                [q, glass(u, 0.5 + j * 0.054)[0], glass(u, 0.5 + j * 0.107)[0]],
                0.009,
                w,
                iron,
                6,
            )
            bead(glass(u, 0.5 + j * 0.106)[0], 0.008, w, brass)
    for j in range(27):
        u = rf(0.102, 0.867)
        v = rf(0.084, 0.913)
        x = rf(-0.061, 0.047)
        tube(
            lambda t: glass(u + t * 0.046, v + x * t + 0.011 * sin(6 * t))[0],
            0.00148,
            w,
            bronze,
            6,
            4,
        )
    arc(
        [hinge, hinge + X * 0.148 * s + Z * 0.074, glass(0.227, 0.164)[0]],
        0.048,
        w,
        brown,
    )
    for i in range(6):
        p = glass(0.351 + i * 0.074, 0)[0]
        arc(
            [
                p,
                p + Y * 0.082 - X * s * 0.032,
                p + Y * 0.133 - X * s * 0.048 - Z * 0.038,
            ],
            lambda t: 0.02 * (1 - t),
            w,
            iron,
            9,
            5,
        )
# Three pairs of pointed feet with chamfered segments and guard spines.
for label, (a, b, c, s, i) in legs.items():
    upper = group("Femur" + label)
    lower = group("Tibia" + label)
    claw = group("Tarsus" + label)
    for index, (begin, end, w, r) in enumerate(
        [(a, b, upper, 0.049), (b, c, lower, 0.033)]
    ):
        axial = (end - begin).normalized()
        d = axial.cross(X).normalized()
        e = axial.cross(d)

        def stem(t, v):
            angle = tau * v
            size = r * (
                1 + 0.218 * sin(pi * t) + 0.094 * sin(angle * 5 + t) - 0.237 * t
            )
            return (
                begin.lerp(end, t) + size * (d * sin(angle) - e * cos(angle)),
                w,
                uv(274 + 10 * sin(angle), 471 - 24 * t),
            )

        grid(17, 14, stem, carapace)
        oval(
            begin,
            X * r * 1.29,
            Y * r * 1.29,
            Z * r * 1.29,
            scale,
            w,
            13,
            8,
            uv(241, 450),
        )
        for u in [0.108, 0.773, 0.876]:
            ring(
                begin.lerp(end, u),
                d * r * 1.097,
                e * r * 1.097,
                0.0051,
                w,
                jointink,
                14,
                5,
            )
        for v in [0.026, 0.427, 0.783]:
            tube(lambda t: stem(t, v)[0], 0.0032, w, chalk, 13, 4)
        if index:
            for j in range(6):
                t = 0.251 + j * 0.113
                p = stem(t, 0.36 * (j % 2))[0]
                vec = (p - b.lerp(c, t)).normalized()
                arc(
                    [
                        p,
                        p + vec * 0.022 + axial * 0.019,
                        p + vec * 0.039 + axial * 0.054,
                    ],
                    lambda t: 0.009 * (1 - t),
                    w,
                    brown,
                    5,
                    4,
                )
    f = (F * (1 - i) + X * s * 0.827).normalized()
    bead(c, 0.039, claw, jointink, 12)
    for j in [-1, 1]:
        v = Z.cross(f) * j * 0.019
        arc(
            [
                c,
                c + f * 0.044 + v - Z * 0.013,
                c + f * 0.088 + v * 1.29 - Z * 0.053,
                c + f * 0.089 + v * 1.6 - Z * 0.101,
            ],
            lambda t: 0.019 * (1 - t) + 0.002,
            claw,
            tar,
            11,
            7,
        )
# The expanding front of the song is made of short curling ribbons of
# dust and suspended specks. None of the effect is visible at rest.
for i in range(11):
    w = group(f"Choir.{i}")
    for j in range(34):
        a = tau * j / 34 + rf(-0.044, 0.046)
        r = rf(0.32, 0.974) if j % 3 else 1
        q = home + X * r * cos(a) + Z * (0.401 * r * sin(a)) + Y * rf(-0.061, 0.061)
        radius = rf(0.003, 0.016)
        oval(
            q,
            X * radius,
            Y * radius * rf(1, 3),
            Z * radius,
            feather if j % 7 == 0 else dust if j % 4 == 0 else powder,
            w,
            6,
            4,
        )
        if j % 4 == 0:
            span = rf(0.25, 0.82)

            def ripple(t):
                return (
                    home
                    + X * r * cos(a + t * span)
                    + Z * (0.396 * r * sin(a + t * span))
                    + Y * (0.029 * sin(t * 8 + a))
                )

            tube(ripple, lambda t: 0.005 * sin(pi * t) + 0.001, w, dust, 9, 4)

            def swirl(t, v):
                return (
                    ripple(v) + Y * 0.102 * t + (home - ripple(v)) * 0.06 * t,
                    w,
                    (0.5, 0.5),
                )

            grid(2, 9, swirl, air)
for j, p in enumerate(h.verts):
    if h.weights[j][0][0].startswith("Choir."):
        h.verts[j] = home + (p - home) * 0.0125
        continue
    p.z = max(0.0004, p.z)
h.finish("Husk over the bed")
counts = (108, 40, 86, 22, 90, 66)


def pose(name, t, p, key, beat):
    moving = name == "Move"
    walk = sin(p) * moving
    heave = sin(p) * (name == "Idle")
    glance = beat("Idle", 0.079, 0.318, 0.506, 0.872)

    def at(*frames):
        return beat("Attack", *(i / 86 for i in frames))

    first = at(5, 17, 26, 33)
    second = at(17, 30, 33, 43)
    flat = at(26, 33, 44, 69)
    blow = at(29, 40, 44, 68)
    shudder = sin(p * 11) * blow
    pulse = at(34, 43, 45, 49)
    recoil = at(43, 49, 50, 62)
    shock = beat("Hit", 0, 0.176, 0.241, 0.561)
    ache = beat("Hit", 0.181, 0.43, 0.508, 1)
    hymn = beat("Victory", 0, 0.33, 0.682, 0.94)
    vibrato = sin(8 * p) * hymn
    wilt = beat("Yield", 0.051, 0.43, 0.479, 0.91)
    fold = beat("Yield", 0.248, 0.837)
    end = beat("Yield", 0.688, 0.941)
    shift = V(
        (
            0.014 * heave
            + 0.028 * walk
            - 0.026 * first
            + 0.018 * second
            + 0.052 * shock
            - 0.021 * ache
            + 0.027 * hymn
            + 0.036 * fold,
            0.014 * heave
            + 0.038 * first
            + 0.033 * second
            - 0.036 * blow
            + 0.052 * recoil
            + 0.067 * shock
            - 0.036 * ache
            - 0.016 * hymn
            - 0.046 * fold,
            0.016 * heave
            - 0.035 * moving
            + 0.026 * walk**2
            + 0.021 * first
            + 0.019 * second
            - 0.046 * blow
            - 0.056 * shock
            - 0.109 * ache
            + 0.054 * hymn
            - 0.107 * wilt
            - 0.154 * fold,
        )
    )
    pitch = (
        0.016 * heave
        + 0.027 * walk
        - 0.043 * first
        - 0.046 * second
        + 0.078 * blow
        - 0.062 * shock
        + 0.091 * ache
        - 0.093 * hymn
        + 0.117 * fold
    )
    yaw = (
        0.024 * heave
        + 0.056 * walk
        - 0.046 * first
        + 0.041 * second
        + 0.079 * shock
        + 0.071 * fold
    )
    bodyQ = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y, 0.017 * heave + 0.035 * walk + 0.083 * shock - 0.046 * ache - 0.101 * end
        )
    )
    neckQ = Q(
        Z,
        0.097 * glance
        - 0.719 * yaw
        - 0.048 * first
        + 0.069 * second
        + 0.13 * shock
        - 0.172 * ache
        + 0.119 * hymn
        + 0.161 * fold,
    ) @ Q(
        X,
        0.043 * heave
        + 0.069 * walk
        - 0.078 * first
        - 0.061 * second
        + 0.132 * blow
        + 0.021 * shudder
        - 0.097 * recoil
        - 0.112 * shock
        + 0.163 * ache
        - 0.214 * hymn
        + 0.179 * wilt
        + 0.113 * end,
    )
    key("Root")
    key("Body", bodyQ, shift)
    key("Head", neckQ)
    key(
        "Abdomen",
        Q(
            X,
            0.066 * heave
            + 0.059 * walk
            - 0.091 * first
            - 0.064 * second
            + 0.112 * blow
            + 0.123 * shock
            + 0.154 * hymn
            + 0.068 * fold,
        ),
    )
    key(
        "Beak",
        Q(
            X,
            0.083 * heave
            - 0.156 * second
            + 0.489 * blow
            + 0.086 * shudder
            + 0.117 * shock
            + 0.179 * hymn
            + 0.063 * vibrato
            - 0.16 * end,
        ),
    )
    frame = round(
        t * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
    )

    def size(label, amount):
        obj = rig.pose.bones[label]
        obj.scale = (amount,) * 3
        obj.keyframe_insert(data_path="scale", frame=frame)

    for s in sides:
        k = f".{s}"
        key(
            "Wing" + k,
            Q(
                Y,
                -s
                * (
                    0.013 * heave
                    + 0.028 * walk
                    + 0.089 * first
                    + 0.088 * second
                    + 0.346 * blow
                    + 0.047 * shudder
                    + 0.214 * shock
                    + 0.117 * ache
                    + 0.542 * hymn
                    + 0.078 * vibrato
                    + 0.224 * wilt
                    + 0.169 * fold
                ),
            ),
        )
        key(
            "Hood" + k,
            Q(
                X,
                0.06 * heave
                + 0.076 * walk
                + 0.075 * first
                + 0.046 * second
                + 0.286 * blow
                + 0.078 * shudder
                + 0.094 * shock
                + 0.168 * hymn
                + 0.147 * fold,
            )
            @ Q(Y, -s * (0.107 * blow + 0.061 * first + 0.083 * second)),
        )
        swell = first if s < 0 else second
        empty = flat if s < 0 else pulse + 0.57 * recoil
        key(
            "Sac" + k,
            Q(
                Y,
                s
                * (
                    0.037 * heave
                    + 0.061 * walk
                    - 0.091 * swell
                    + 0.097 * empty
                    + 0.076 * shock
                    + 0.104 * ache
                    + 0.165 * fold
                ),
            )
            @ Q(
                X,
                0.036 * walk
                - 0.091 * swell
                + 0.143 * blow
                + 0.048 * shudder
                + 0.166 * shock
                + 0.061 * hymn,
            ),
        )
        size(
            "Sac" + k,
            1
            + 0.066 * heave
            + 0.031 * walk
            + 0.312 * swell
            - 0.479 * empty
            + 0.047 * shudder
            - 0.14 * shock
            - 0.069 * ache
            + 0.158 * hymn
            + s * 0.128 * vibrato
            - 0.212 * wilt
            - 0.593 * fold,
        )
    for label, (a, b, c, s, i) in legs.items():
        origin = thorax + shift + bodyQ @ (a - thorax)
        u = ((t + (0.25 if (i % 2 == 0) == (s > 0) else 0.75)) % 1) * 2
        y = 0.129 * (
            (1 - 2 * ease(u) + 2 * u * (u - 1) * (2 * u - 1)) if u < 1 else (2 * u - 3)
        )
        lift = moving * max(0, sin(pi * u))
        target = c + V(
            (
                s * (0.034 * lift + 0.061 * fold),
                y * moving,
                0.091 * lift
                + 0.122 * shock * (i == 0)
                + 0.148 * hymn * (i == 0)
                + 0.041 * blow * (i == 0),
            )
        )
        top, bottom, extra = solve(
            a, b, c, origin, target, Z + X * s * 0.379 + Y * (i - 1) * 0.32
        )
        key("Femur" + label, bodyQ.inverted() @ top, bodyQ.inverted() @ extra)
        key("Tibia" + label, top.inverted() @ bottom)
        key(
            "Tarsus" + label,
            bottom.inverted() @ Q(X, 0.269 * lift + 0.261 * shock * (i == 0)),
        )
    for i in range(11):
        u = i / 10
        value = at(32 + 8 * u, 35 + 8 * u, 43 + 3 * u, 51 + 6 * u)
        point = V((0, -0.93 - 1.37 * u, 0.759 - 0.249 * u + 0.043 * sin(i + p * 9)))
        label = f"Choir.{i}"
        key(label, Q(Y, 0.126 * sin(p * 6 + i)), point - home if value > 0.001 else V())
        size(label, 80 * max(0.0001, value * (0.293 + 0.707 * u)))


bake(rig, counts, pose)
