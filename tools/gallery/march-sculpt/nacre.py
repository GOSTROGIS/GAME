"""Mother Nacre. Rebuild from her original GLB, including its embedded painting.

blender -b -t 1 --python-exit-code 1 -P nacre.py -- ORIGINAL.glb model.glb
ORIGINAL.glb is work/actor-drafts/cast/mother_nacre_open_rib/mother-nacre-open-rib-authored.glb
from archive revision 4eee730940dfb25d98aa9e94b6ea95802e783332.
The 620 by 930 design space is the full two-to-three source painting.
"""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from stride import plant

source, target = map(Path, sys.argv[sys.argv.index("--") + 1 :])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = bpy.data.objects["Mother Nacre"]
assert all(b in rig.data.bones for b in ("rib.L", "rib.R", "mask", "R.arch.base"))
front, rim, shell, void, pool = bpy.data.objects["shell"].data.materials
assert front.name == "Native nacre"
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o.find_armature() == rig:
        bpy.data.objects.remove(o, do_unlink=True)


def metal(name, col, shine=0.52, rough=0.31):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*col, 1)
    node = m.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*col, 1)
    node.inputs["Metallic"].default_value = shine
    node.inputs["Roughness"].default_value = rough
    return m


blue = metal("Abyssal blue", (0.018, 0.031, 0.051), 0.76, 0.294)
oil = metal("Petrol fringe", (0.025, 0.061, 0.069), 0.68, 0.265)
ash = metal("Aubergine shadow", (0.067, 0.039, 0.059), 0.72)
gilt = metal("Pale shell lip", (0.238, 0.183, 0.143), 0.73)
pearl = metal("Moon pearl", (0.392, 0.442, 0.513), 0.56, 0.237)
iris = metal("Drowned pearl", (0.142, 0.152, 0.226), 0.69, 0.22)
dark = metal("Blue-black horn", (0.006, 0.011, 0.019), 0.52, 0.36)
rng = random.Random(7826)
tau = 2 * pi


def ease(t):
    v = max(0, min(1, t))
    return v * v * (3 - 2 * v)


def smooth(line, t):
    n = len(line) - 1
    i = max(0, min(n - 1, int(t)))
    a, b, c, d = [line[min(n, max(j, 0))] for j in range(i - 1, i + 3)]
    u = t - i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


verts = []
weights = []
uvs = []
faces = []
indices = []
materials = []


def group(n):
    return ((n, 1),)


def mix(n, m, t):
    return ((n, 1 - t), (m, t))


def grid(rows, cols, sample, mat, reverse=False):
    base = len(verts)
    if mat not in materials:
        materials.append(mat)
    index = materials.index(mat)
    for i in range(rows + 1):
        for j in range(cols + 1):
            p, w, uv = sample(i / rows, j / cols)
            verts.append(p)
            weights.append(w)
            uvs.append(uv)
            if i < rows and j < cols:
                a = base + i * (cols + 1) + j
                f = (a, a + 1, a + cols + 2, a + cols + 1)
                faces.append(f[::-1] if reverse else f)
                indices.append(index)


def oval(p, x, y, z, mat, w, n=14, m=9, patch=(0.453, 0.357)):
    def at(u, v):
        a = tau * v
        point = p + sin(u * pi) * (x * cos(a) + y * sin(a)) - z * cos(u * pi)
        return (
            point,
            w,
            (patch[0] + 0.023 * cos(a), patch[1] + 0.019 * sin(a) + 0.043 * (u - 0.5)),
        )

    grid(m, n, at, mat, x.cross(y).dot(z) < 0)


def tube(curve, radius, w, mat, n=10, k=6, texture=None):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (curve(u + 0.0001) - curve(u - 0.0001)).normalized()
        if i == 0:
            a = d.orthogonal().normalized()
        b = d.cross(a).normalized()
        a = b.cross(d)
        frames.append((a, b))

    def at(u, v):
        a, b = frames[round(u * n)]
        r = radius(u) if callable(radius) else radius
        weight = w(u) if callable(w) else w
        coords = texture(u, v) if texture else (u, v)
        return curve(u) + r * (a * cos(tau * v) + b * sin(tau * v)), weight, coords

    grid(n, k, at, mat)


unit = 0.003


def P(x, y, z):
    return V(((x - 302) * unit, y * unit, (914 - z) * unit))


def path(points):
    pts = [P(*p) for p in points]
    return lambda u: smooth(pts, u * (len(pts) - 1))


def uv(x, z):
    return x / 620, 1 - z / 930


def patch(x, z, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), z + h * u)


pelvis = P(288, 0, 584)
neck = P(289, -11, 154)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "pelvis":
        bones.remove(b)
bones["pelvis"].head = pelvis
bones["pelvis"].tail = pelvis + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("shell", pelvis, neck, "pelvis")
joint("Head", neck, P(290, -39, 33), "shell")
arms = {}
legs = {}
for s, side in ((-1, "L"), (1, "R")):

    def A(x, y, z):
        return P(301 + s * x, y, z)

    joint("rib." + side, A(17, -73, 211), A(64, -92, 556), "shell")
    joint(side + ".arch.base", A(94, 38, 616), A(219, 88, 268), "pelvis")
    joint(side + ".arch.distal", A(219, 88, 268), A(109, 75, 49), side + ".arch.base")
    joint("Cover." + side, A(9, 42, 176), A(54, 76, 494), "shell")
    for index, (name, shoulder, elbow, wrist) in enumerate(
        [
            ("high", (94, 1, 145), (217, -43, 227), (131, -142, 293)),
            ("mid", (95, 25, 203), (222, 21, 349), (139, -113, 494)),
            ("low", (92, 4, 307), (185, -52, 479), (121, -132, 515)),
        ]
    ):
        n = side + "." + name
        a, k, h = [A(*p) for p in (shoulder, elbow, wrist)]
        if s < 0:
            k += V((0.022, 0.018, -0.028))
        direction = (h - k).normalized()
        arms[n] = (a, k, h, h + direction * 0.162)
        joint(n + ".base", a, k, "shell")
        joint(n + ".distal", k, h, n + ".base")
        joint(n + ".hand", h, h + direction * 0.081, n + ".distal")
        joint(n + ".fingers", h + direction * 0.051, h + direction * 0.152, n + ".hand")
    a = P(238 if s < 0 else 320, -16, 595)
    k = P(225 if s < 0 else 313, -72, 704)
    h = P(229 if s < 0 else 309, -4, 808)
    t = P(202 if s < 0 else 302, -67, 914)
    n = "leg." + side
    legs[n] = (a, k, h, t)
    joint(n, a, k, "pelvis")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, t, n + ".Lower")
    a = A(91, 29, 562)
    joint("drape." + side, a, A(121, 76, 743), "pelvis")
    joint("hem." + side, A(121, 76, 743), A(178, 137, 881), "drape." + side)
bpy.ops.object.mode_set(mode="OBJECT")
body = group("shell")
hips = group("pelvis")
skull = group("Head")

# A deep, crescent-sided chamber. The far wall bows away from the opening
# and meets the hinge near the top and the heavy pelvic girdle below.
chamber = [
    (128, 28, 33),
    (162, 77, 57),
    (204, 78, 67),
    (259, 79, 76),
    (349, 91, 82),
    (427, 94, 86),
    (532, 79, 74),
    (577, 70, 63),
    (625, 42, 45),
    (651, 3, 6),
]


def section(z):
    i = next((i for i in range(9) if chamber[i + 1][0] > z), 8)
    ratio = (z - chamber[i][0]) / (chamber[i + 1][0] - chamber[i][0])
    return [smooth(row, i + ratio) for row in list(zip(*chamber))[1:]]


def shellpoint(z, a, extra=0):
    w, d = section(z)
    return P(293 + (w + extra) * sin(a), 14 - (d + extra) * cos(a), z)


def recess(u, v):
    z = 129 + 520 * u
    p = shellpoint(z, tau * v, -6)
    if 188 < z < 585 and cos(tau * v) > 0:
        p.y += 0.327 * sin((z - 188) * pi / 397) ** 0.581 * cos(tau * v)
    return p, body, (u, v)


grid(88, 69, recess, void, True)
# Close the upper chest with nested gorget scales, keeping a V at the base.
for j in range(8):
    for s in (-1, 1):

        def scale(u, v):
            a = s * (v * 1.556 + 0.021)
            z = 145 + j * 9.36 - 19 * v + u * 12 + 6 * sin(v * pi * 1.82)
            p = shellpoint(z, a, 7 + 4 * sin(u * pi))
            return p, body, uv(288 + s * (4 + v * 45), 155 + 8 * j - 14 * v + u * 8)

        grid(8, 21, scale, front, s > 0)
        tube(
            lambda t: scale(0.934, t)[0],
            lambda t: 0.001 + 0.003 * sin(t * pi),
            body,
            rim if j % 3 else gilt,
            22,
            5,
        )
# Darker than the outer rim, the new surfaces take their colour from
# reflections on the shell. Only the few deepest highlights self-light.
inner = metal("Folded abalone", (0.068, 0.096, 0.133), 0.47, 0.294)
plum = metal("Amethyst fold", (0.103, 0.066, 0.097), 0.48, 0.31)
glint = metal("Cold seam", (0.131, 0.225, 0.27), 0.59, 0.246)
ember = metal("Sheltered lamps", (0.314, 0.146, 0.073), 0.32, 0.41)
for m, c, power in [
    (glint, (0.114, 0.218, 0.302), 0.32),
    (ember, (0.704, 0.313, 0.112), 0.51),
]:
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (*c, 1)
    bs.inputs["Emission Strength"].default_value = power


# Hinged sternum with twenty overlapping scored rib pairs and an inset
# seam at each edge, moving apart without deforming the dorsal plates.
for s, side in ((-1, "L"), (1, "R")):
    hinge = group("rib." + side)

    def rib(z, v, ext=0):
        start = 0.056 + 0.553 * ease((z - 198) / 146) - 0.138 * ease((z - 520) / 64)
        angle = s * (start + (1.91 - start) * v)
        p = shellpoint(z, angle, ext)
        p.y -= 0.068 * (1 - v) ** 3
        return p

    grid(78, 27, lambda u, v: (rib(192 + 390 * u, v, 3), hinge, (u, v)), dark, s > 0)
    for j in range(16):
        z = 239 + 21 * j

        def recessed(t):
            edge = rib(z, 0)
            return edge.lerp(P(293 + s * 22, 3, z + 16), t) + X * (
                s * 0.031 * sin(t * pi)
            )

        tube(recessed, lambda t: 0.013 * (1 - 0.77 * t), hinge, pool, 12, 6)
    for j in range(22):

        def flank(u, v):
            z = 198 + j * 17.1 + u * 17.93 - 18 * v + 5 * sin(5 * v + j * 0.28)
            p = rib(z, v, 7 + 5 * sin(pi * u) + 2.6 * cos(6 * v + u))
            x = 289 + s * (min(65, 19 + j * 6) + 34 * v)
            return p, hinge, uv(x, z)

        grid(6, 19, flank, front, s > 0)
        tube(
            lambda t: flank(0.871, t)[0],
            lambda t: 0.001 + 0.003 * sin(t * pi),
            hinge,
            rim if j % 5 else oil,
            19,
            5,
        )
        tube(
            lambda t: flank(t, 0.116)[0],
            0.0027,
            hinge,
            gilt if j % 4 == 0 else iris,
            7,
            4,
        )
        if j % 2 == 0:
            p = flank(0.423, 0.916)[0]
            tube(
                lambda u: p + V((s * 0.054 * u, 0.032 * u, -0.081 * u * u)),
                lambda t: 0.019 * (1 - 0.97 * t),
                hinge,
                blue,
                9,
                6,
            )
    for offset in (0.015, 0.054):
        tube(
            lambda t: rib(198 + t * 378, offset, 13),
            0.005,
            hinge,
            oil if offset > 0.02 else rim,
            63,
            6,
        )

    # A narrow comb behind each lip. The old fine spines remain visible
    # between the overlapping lower plates. Slide the inner edge back
    # along the depth of the chamber before turning it toward the opening.
    # The inner comb must follow its own hinge as the grasp opens.
    for j in range(17):
        h = 246 + 18.3 * j
        height = 0.022 + 0.011 * sin(j * pi / 16)
        length = 0.63 + 0.33 * sin(j * pi / 16)

        def cusp(u):
            back = 0.109 * u + 0.019 * u * u
            leaf = (0.068 * u + 0.011 * sin(pi * u)) * length
            return rib(h, 0, 1.4) + V(
                (-s * leaf, back, -0.045 * u + 0.011 * sin(pi * u))
            )

        def spine(t, a):
            r = (1 - 0.95 * t**2.8) * (0.84 + 0.16 * cos(t * pi * 4))
            return cusp(t) + r * (X * 0.012 * cos(a) + Z * height * sin(a))

        grid(
            14,
            10,
            lambda t, v: (spine(t, v * tau), hinge, (t, v)),
            inner if j % 4 else plum,
            True,
        )

        # A second, uneven highlight at the hinge picks up fragments
        # of the original iridescent shell painting as the plates open.
        def line(t):
            turn = pi * (0.67 + 0.18 * t)
            return spine(0.06 + 0.51 * t, turn if s > 0 else pi - turn)

        tube(
            line,
            lambda t: 0.001 + 0.0049 * sin(t * pi),
            hinge,
            front,
            13,
            7,
            patch(223 if s < 0 else 352, h, 6, 12),
        )
        # A polished edge, then a smaller interruption in the reflected
        # light around the hinge. The pink of the rear pearls recurs here.
        tube(
            lambda t: spine(0.03 + 0.91 * t, pi * (0.745 if s > 0 else 0.255)),
            lambda t: 0.0013 + 0.0029 * sin(t * pi),
            hinge,
            glint if j % 4 != 1 else iris,
            13,
            5,
        )
        p = spine(0.62, pi if s > 0 else 0)
        if j % 3 == 1:
            oval(p, X * 0.0059, Y * 0.0063, Z * 0.009, glint, hinge, 8, 6)

# Far down the chamber are the lamps of Nacre's village. Stagger them
# in depth along the vault, so that when the rib flaps close the lights
# disappear behind real plates. Keep the centre of the opening black.
for s in (-1, 1):
    for k in range(2):

        def vault(t):
            z = 291 + 256 * t
            a = s * (
                0.162
                + 0.156 * k
                + 0.16 * sin(pi * t)
                + 0.042 * sin(2 * t * pi + 0.4 * s)
            )
            p = shellpoint(z, a, -6)
            p.y += 0.327 * sin((z - 188) * pi / 397) ** 0.581 * cos(a)
            return p - Y * (0.024 + 0.056 * k)

        tube(vault, lambda t: 0.003 + 0.011 * sin(t * pi), body, dark, 35, 6)
        for j in range(6):
            t = 0.13 + j * 0.146 + 0.017 * k + 0.013 * s
            p = vault(t)
            tube(
                lambda u: p + V((s * 0.03 * u, -0.023 * sin(u * pi), 0.028 * u)),
                lambda u: 0.007 * (1.01 - u),
                body,
                oil if not j % 2 else plum,
                10,
                6,
            )
            if (s + j + 2 * k) % 3 == 0:
                continue
            oval(
                p - Y * 0.012,
                X * 0.0042,
                Y * 0.0043,
                Z * 0.0115,
                ember if (j + k) % 4 == 0 else glint,
                body,
                8,
                5,
            )

    # Recessed courses under the fixed half of the carapace catch a
    # second reflection only after the outer valves have opened.
    for j in range(9):

        def arch(t):
            u = 0.082 + 0.093 * j + 0.037 * t * t
            z = 264 + 289 * u
            a = s * (0.36 + 0.98 * t + 0.082 * sin(3 * pi * u))
            p = shellpoint(z, a, -6)
            p.y += 0.327 * sin((z - 188) * pi / 397) ** 0.581 * cos(a)
            return p - Y * (0.024 + 0.029 * t)

        tube(arch, lambda t: 0.013 * sin(pi * t) + 0.003, body, blue, 24, 7)
        tube(
            lambda t: arch(t) + Z * 0.009 - Y * 0.009,
            lambda t: 0.0034 * sin(pi * t) + 0.0004,
            body,
            oil if j % 3 else iris,
            20,
            5,
        )

# Two rigid elytra close around a line of inlaid vertebrae. Engraving
# is traced on the curved plates so it follows the breathing motion.
for s, side in ((-1, "L"), (1, "R")):
    w = group("Cover." + side)

    def cover(u, v):
        a = pi - s * (0.018 + v * (1.342 + 0.132 * sin(u * pi)))
        z = 149 + 473 * u - 14 * sin(pi * v) + 16 * v * u
        ridge = 7 + 14 * sin(pi * v) + 5 * cos(v * pi * 6 + u * 4) + 8 * sin(pi * u)
        return shellpoint(z, a, ridge), w, (u, v)

    grid(69, 32, cover, blue, s < 0)
    for v in (0.013, 0.077, 0.329, 0.73, 0.968):
        tube(lambda t: cover(t, v)[0], 0.0048, w, rim if v < 0.1 else oil, 52, 6)
    for j in range(14):

        def inlay(t):
            return cover(0.089 + j * 0.059 + 0.064 * sin(t * 2.53), 0.041 + 0.84 * t)[0]

        tube(
            inlay,
            lambda t: 0.002 + 0.008 * sin(pi * t),
            w,
            shell if j % 4 else ash,
            19,
            6,
        )
        tube(
            lambda t: inlay(t) + Y * 0.005,
            0.0019,
            w,
            gilt if j % 4 == 0 else rim,
            19,
            4,
        )
        p = inlay(0.224)
        oval(p, X * 0.008, Y * 0.012, Z * 0.009, iris, w, 9, 6)
for j in range(19):
    p = shellpoint(158 + 23 * j, pi, 21)
    oval(p, X * 0.034, Y * 0.031, Z * 0.041, ash, body, 13, 9)
    oval(
        p + Y * 0.023,
        X * 0.021,
        Y * 0.018,
        Z * 0.024,
        iris if j % 4 else pearl,
        body,
        11,
        7,
    )

# The mask is an uninterrupted pearly almond, not a human face. Use the
# original painted highlights, then turn the brow and pointed chin in depth.
mask = [
    (24, 288, -35, 3, 4),
    (31, 285, -41, 21, 28),
    (48, 283, -47, 30, 41),
    (69, 281, -54, 29, 37),
    (86, 282, -55, 21, 29),
    (118, 281, -52, 10, 14),
    (132, 281, -48, 1, 2),
]


def visor(t, a):
    z, x, y, w, d = [smooth(line, t * 6) for line in zip(*mask)]
    return P(x + w * sin(a), y - d * cos(a) - 4 * cos(3 * a) * sin(pi * t), z)


for back in (False, True):

    def shield(t, v):
        a = (v - 0.5) * pi + pi * back
        p = visor(t, a)
        return p, skull, uv(302 + p.x / unit, 914 - p.z / unit)

    grid(31, 28, shield, dark if back else front, True)
for s in (-1, 1):

    def crown(t):
        return visor(0.063 + 0.854 * t, s * (1.017 + 0.508 * sin(4 * t))) - Y * 0.002

    tube(crown, lambda t: 0.003 + 0.006 * sin(pi * t), skull, rim, 31, 7)
    tube(
        lambda t: visor(0.198 + 0.484 * t, s * (1.27 - 0.979 * t)) - Y * 0.006,
        lambda t: 0.001 + 0.004 * sin(pi * t),
        skull,
        gilt,
        27,
        6,
    )
    tube(
        lambda t: visor(0.414 + 0.327 * t, s * (1.449 - 0.823 * t)) - Y * 0.005,
        0.0034,
        skull,
        oil,
        19,
        5,
    )
tube(
    lambda t: visor(0.051 + 0.918 * t, 0.048 * sin(t * 10)) - Y * 0.004,
    lambda t: 0.002 + 0.004 * sin(t * pi),
    skull,
    rim,
    35,
    6,
)
oval(
    visor(0.376, 0.363) - Y * 0.007,
    X * 0.011,
    Y * 0.007,
    Z * 0.015,
    pearl,
    skull,
    14,
    11,
)
oval(P(294, 9, 80), X * 0.123, Y * 0.119, Z * 0.165, dark, skull, 32, 24)
# Back of the mask carries a concentric whorl inlaid in the helmet.
for j in range(10):
    a = tau * j / 10

    def whorl(t):
        r = sin(t * 1.27)
        angle = a + 0.87 * t
        return P(294, 9, 80) + V(
            (0.124 * r * cos(angle), 0.122 * cos(t * 1.27), 0.166 * r * sin(angle))
        )

    tube(
        whorl,
        lambda t: 0.002 + 0.006 * sin(pi * t),
        skull,
        oil if j % 2 else shell,
        21,
        6,
    )
oval(P(294, 49, 80), X * 0.026, Y * 0.018, Z * 0.042, iris, skull, 17, 12)
oval(P(294, 55, 80), X * 0.014, Y * 0.011, Z * 0.024, pearl, skull, 13, 10)
tube(
    path([(291, 11, 186), (289, 4, 149), (291, 4, 97)]),
    lambda t: 0.096 - 0.038 * t,
    lambda t: mix("shell", "Head", ease(0.16 + t)),
    shell,
    24,
    24,
)
for s, side in ((-1, "L"), (1, "R")):

    def A(x, y, z):
        return P(293 + s * x, y, z)

    for j in range(3):
        rail = [
            A(29, -52, 200),
            A(48 + 9 * j, -36, 135),
            A(55 + 14 * j, -14, 77),
            A(47 + 16 * j, 2, 46),
            A(17 + 26 * j, 7, 21 + 17 * j),
        ]

        def crownplate(u, v):
            loc = smooth(rail, u * 4)
            d = V((s * 0.55, 1, 0)).normalized()
            return (
                loc
                + d * ((v - 0.5) * 0.099 * abs(sin(pi * u)) ** 0.74)
                + X * (s * 0.014 * sin(3 * pi * v) * sin(pi * u)),
                body,
                uv(333 + 13 * v, 117 - 57 * u),
            )

        grid(36, 9, crownplate, blue if j % 2 else front, s < 0)
        tube(
            lambda t: crownplate(t, 0.021)[0],
            lambda t: 0.002 + 0.003 * sin(pi * t),
            body,
            rim,
            26,
            5,
        )
    # Raked shoulder armour under the tall, fluted collar.
    for j in range(3):

        def shoulder(t, v):
            x = 27 + t * 101 - 19 * sin(pi * v) * t
            y = -68 + v * 84 + 39 * t
            z = (
                184
                - 57 * t
                + 0.041 * x
                - 9 * sin(t * pi)
                - 14 * j
                + 37 * v
                + 19 * sin(pi * v) * sin(t * pi)
                + v * 14 * t
            )
            return (
                A(x, y, z),
                body,
                uv(326 + 91 * t, 194 - 71 * t - 13 * sin(pi * t) + 12 * v),
            )

        grid(22, 16, shoulder, front, s > 0)
        tube(
            lambda u: shoulder(u, 0.069)[0],
            lambda t: 0.008 - 0.007 * t,
            body,
            oil if j else gilt,
            27,
            5,
        )

    # Keep the swept outer arch behind all three elbow pairs.
    base = side + ".arch.base"
    distal = side + ".arch.distal"
    arch = [
        A(84, 7, 585),
        A(130, 52, 528),
        A(192, 108, 412),
        A(233, 124, 256),
        A(210, 118, 141),
        A(158, 92, 66),
        A(103, 72, 41),
    ]

    def hoop(t):
        return smooth(arch, t * 6)

    def hoopw(t):
        return mix(base, distal, ease((t - 0.399) / 0.208))

    tube(hoop, lambda t: 0.009 + 0.019 * sin(pi * t), hoopw, dark, 67, 13)
    for j in range(4):
        angle = j * pi / 2
        tube(
            lambda t: hoop(t)
            + Y * (0.008 + 0.019 * sin(t * pi)) * cos(angle)
            + X * 0.016 * sin(angle),
            lambda t: 0.002 + 0.003 * sin(pi * t),
            hoopw,
            blue if j else rim,
            59,
            6,
        )
    for j in range(10):
        t = 0.701 + j * 0.026
        p = hoop(t)
        tube(
            lambda u: p + V((-s * 0.051 * u, 0.009 * u, 0.067 * u * u)),
            lambda u: 0.017 * (1 - u),
            group(distal),
            oil if j % 4 == 2 else shell,
            9,
            7,
        )
# Each brittle arm has a striated cross-section, dark ball joint and a
# hand which uncurls independently of the crossing elbow pair above it.
for n, (a, k, h, t) in arms.items():
    side = -1 if n[0] == "L" else 1
    upper = n + ".base"
    lower = n + ".distal"
    palm = n + ".hand"
    digits = n + ".fingers"
    start = group(upper)
    hand = group(palm)
    oval(a, X * 0.056, Y * 0.057, Z * 0.057, shell, start)
    oval(k, X * 0.034, Y * 0.033, Z * 0.034, iris, mix(upper, lower, 0.5))
    for i, (p, q, bone) in enumerate([(a, k, upper), (k, h, lower)]):
        axis = (q - p).normalized()
        w = group(bone)
        across = axis.cross(Y).normalized()
        out = across.cross(axis)

        def segment(u, v):
            angle = tau * v
            r = smooth(
                (
                    (0.028, 0.039, 0.021, 0.017, 0.026)
                    if not i
                    else (0.029, 0.033, 0.022, 0.014, 0.012)
                ),
                4 * u,
            )
            if "high" not in n:
                r *= 0.846
            r *= 1 + 0.181 * cos(5 * angle + 4 * u)
            point = (
                p.lerp(q, u)
                + (across * sin(angle) + out * cos(angle)) * r
                + Z * 0.009 * sin(pi * u)
            )
            x = 401 + 118 * u if not i else 526 - 103 * u
            z = 146 + 76 * u if not i else 225 + 65 * u
            return point, w, uv(x, z + 6 * cos(angle))

        grid(22, 15, segment, front if "high" in n else dark)
        for j in range(4):
            tube(
                lambda t: segment(t, 0.163 + 0.2 * j)[0],
                lambda t: 0.001 + 0.002 * sin(pi * t),
                w,
                (blue, rim, shell, oil)[j],
                19,
                4,
            )
        for u in (0.083, 0.898):
            tube(lambda t: segment(u, t)[0], 0.0027, w, rim, 21, 4)
    direction = (t - h).normalized()
    across = direction.cross(Y).normalized()
    outward = across.cross(direction)
    oval(
        h + direction * 0.024,
        across * 0.027,
        outward * 0.013,
        direction * 0.046,
        blue,
        hand,
    )
    for j in range(5):
        s = j - 2
        p0 = h + direction * 0.013 + across * 0.006 * s
        p1 = h + direction * 0.055 + across * 0.012 * s
        p2 = (
            h
            + direction * (0.093 - 0.008 * abs(s))
            + across * 0.024 * s
            - outward * 0.019
        )
        end = (
            h
            + direction * (0.131 - 0.009 * abs(s))
            + across * 0.029 * s
            + outward * 0.015
        )
        points = [p0, p1, p2, end]
        tube(
            lambda t: smooth(points, 3 * t),
            lambda t: (0.008 + 0.001 * sin(6 * pi * t)) * (1 - 0.936 * t * t),
            lambda t: mix(palm, digits, ease((t - 0.211) / 0.239)),
            shell if j % 2 else rim,
            16,
            7,
        )
        oval(p1, X * 0.009, Y * 0.009, Z * 0.009, oil, group(digits), 9, 5)
# Load-bearing talons fan forward; fluted rear skirts taper into separate
# pointed trains and clear the floor when her weight changes.
oval(pelvis, X * 0.221, Y * 0.135, Z * 0.113, dark, hips, 24, 15)
for n, (a, k, h, t) in legs.items():
    side = n[-1]
    s = -1 if side == "L" else 1
    for j, (p, q, w) in enumerate(
        [(a, k, group(n)), (k, h, group(n + ".Lower")), (h, t, group(n + ".Foot"))]
    ):

        def shin(u, v):
            angle = tau * v
            line = p.lerp(q, u)
            line += X * (s * 0.018 * sin(pi * u))
            if j == 0:
                r = smooth((0.064, 0.079, 0.063, 0.033, 0.031), 4 * u)
            elif j == 1:
                r = smooth((0.038, 0.042, 0.031, 0.018, 0.023), 4 * u)
            else:
                r = 0.021 * (1 - u**3) + 0.001
            r *= 1 + 0.113 * cos(7 * angle + 1.55 * u)
            point = line + r * (X * sin(angle) - Y * cos(angle))
            return point, w, uv(302 + point.x / unit, 914 - point.z / unit)

        grid(27, 19, shin, front if j < 2 else blue)
        for i in range(6):
            tube(
                lambda u: shin(u * 0.987, i / 6)[0],
                lambda u: 0.001 + 0.003 * sin(pi * u),
                w,
                (rim, shell, blue)[i % 3],
                17,
                5,
            )
        if j < 2:
            oval(q, X * 0.036, Y * 0.035, Z * 0.039, dark, w)
        else:
            oval(t + Z * 0.004, X * 0.004, Y * 0.005, Z * 0.004, gilt, w, 8, 6)
    for j in range(4):
        w = group("drape." + side)
        p = P(300 + s * (77 + 8 * j), 37 + 12 * j, 564 + 19 * j)
        oval(p, X * 0.069, Y * 0.091, Z * 0.128, shell, w, 15, 11)
        for k in range(2):
            tube(
                lambda u: p
                + Y * 0.091 * cos(tau * u)
                + X * 0.069 * sin(tau * u)
                + Z * (0.024 * cos(tau * u) + k * 0.021),
                0.004,
                w,
                oil,
                26,
                5,
            )
    for j in range(7):
        f = j / 6

        def drape(u, v):
            x = 67 + 27 * f + 34 * u + 81 * (u**5) + 13 * sin(4 * v + f) + 18 * f * u
            y = (
                21
                + 44 * f
                + 123 * u
                + 61 * f * ease(2 * u)
                - 26 * sin(pi * v)
                + 7 * cos(19 * v)
                + 35 * sin(pi * u) * (f - 0.5)
            )
            z = (
                542
                + 337 * u
                + 14 * cos(4 * v + f) * u
                + 7 * f * u
                - 39 * sin(pi * f) * u
                + 22 * (v - 0.5) * u
            )
            p = P(300 + s * x, y, z)
            return (
                p,
                mix("drape." + side, "hem." + side, ease((u - 0.44) * 3.11)),
                uv(391 + 19 * f + 31 * u + 9 * v, 596 + 251 * u),
            )

        grid(29, 10, drape, front if j % 2 else blue, s < 0)
        tube(
            lambda t: drape(t, 0.913)[0],
            lambda t: 0.002 + 0.004 * sin(pi * t),
            lambda t: drape(t, 0.913)[1],
            oil if j % 3 else rim,
            33,
            5,
        )
    # The long flutes above still set the floor limit. A skirt of separate
    # tapering fibres starts inside them and fans out into the free space
    # below the arches. The upper and lower weighting matches the train.
    # A dedicated seed keeps earlier procedural details deterministic.
    comb = random.Random(8381 + s)
    for j in range(26):
        f = j / 25
        length = comb.uniform(219, 317)
        if j % 6 == 0:
            length = 320 - 34 * f
        wave = comb.uniform(-21, 21)
        phase = comb.uniform(-pi, pi)
        drift = comb.uniform(-32, 24)
        thick = comb.uniform(0.0043, 0.0104)
        hook = comb.uniform(10, 36)

        def fibre(t):
            x = (
                73
                + 30 * f
                + 39 * t
                + (31 + 99 * f) * t**4
                + wave * sin(pi * t)
                + 5 * t * sin(phase + 9 * t)
            )
            y = 19 + 35 * f + (54 + 154 * f + drift) * t + 22 * sin(phase + 4 * t) * t
            z = 553 + length * t - hook * t**5
            return P(300 + s * x, y, z)

        def weave(t):
            return mix(
                "drape." + side,
                "hem." + side,
                ease(((length * t + 11) / 337 - 0.44) * 3.11),
            )

        tube(
            fibre,
            lambda t: thick * (1.05 - 0.96 * t * t) * (1 + 0.09 * cos(t * 31 + phase)),
            weave,
            (blue, dark, ash, oil, dark)[j % 5],
            32,
            6,
        )
        if j % 3 == 1:
            tube(
                lambda t: fibre(t) - Y * thick * (0.94 - 0.81 * t * t),
                lambda t: 0.00146 * (1.1 - t * t),
                weave,
                glint if j % 8 == 1 else iris,
                32,
                4,
            )
        if j % 4 == 3:
            for n in range(3):
                u = 0.567 + 0.049 * n
                r = thick * (1.18 - 0.17 * n)
                oval(
                    fibre(u),
                    X * r,
                    Y * r,
                    Z * r * 1.26,
                    iris if n != 1 else oil,
                    weave(u),
                    8,
                    5,
                )

mesh = bpy.data.meshes.new("Layered mantle")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Mother Nacre · open rib", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = True
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Palace of shells", "ARMATURE").object = rig

# Sample only the rigidly weighted bottom flutes at each frame. These
# should follow the hip but not sink through a planted talon.
trains = {
    s: [
        co - rig.data.bones["hem." + s].head_local
        for co, row in zip(verts, weights)
        if ("hem." + s, 1) in row
    ]
    for s in ("L", "R")
}
counts = (94, 36, 64, 18, 68, 52)


def pose(name, t, p, key, beat):
    still = float(name == "Idle")
    moving = float(name == "Move")
    inhale = still * (1 - cos(p))
    sway = still * sin(p)
    step = moving * sin(p)
    ready = beat("Attack", 0.014, 0.306, 0.386, 0.534)
    split = beat("Attack", 0.115, 0.39, 0.545, 0.844)
    strike = beat("Attack", 0.396, 38 / 64, 0.603, 0.927)
    after = beat("Attack", 0.623, 0.701, 0.766, 0.96)
    hit = beat("Hit", 0.01, 0.224, 0.258, 0.766)
    rebound = beat("Hit", 0.226, 0.548, 0.607, 0.979)
    claim = beat("Victory", 0.02, 0.554)
    flash = beat("Victory", 0.264, 0.485, 0.531, 0.864)
    fail = beat("Yield", 0.025, 0.468)
    fall = beat("Yield", 0.264, 0.833)
    settle = beat("Yield", 0.657, 0.977)
    shift = V(
        (
            0.011 * sway + 0.036 * step - 0.027 * strike - 0.071 * hit + 0.048 * fall,
            0.007 * inhale
            + 0.071 * ready
            - 0.209 * strike
            + 0.102 * hit
            + 0.037 * claim
            - 0.071 * fall,
            -0.009 * inhale
            - moving * (0.046 - 0.023 * cos(2 * p))
            - 0.036 * ready
            - 0.094 * strike
            - 0.066 * hit
            - 0.042 * rebound
            - 0.135 * fail
            - 0.148 * fall,
        )
    )
    key("pelvis", Q(), shift)
    pitch = (
        -0.016 * inhale
        + 0.039 * moving * sin(2 * p)
        - 0.139 * ready
        + 0.267 * strike
        - 0.046 * after
        - 0.195 * hit
        + 0.133 * rebound
        - 0.084 * claim
        - 0.082 * flash
        + 0.219 * fail
        + 0.498 * fall
    )
    key(
        "shell",
        Q(X, pitch)
        @ Q(Y, 0.032 * sway + 0.042 * step - 0.109 * hit + 0.089 * fall)
        @ Q(
            Z, 0.038 * sway + 0.088 * step + 0.141 * ready - 0.127 * hit + 0.051 * claim
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.219 * sway
            - 0.065 * step
            - 0.18 * ready
            + 0.283 * hit
            + 0.171 * flash
            - 0.241 * fall,
        )
        @ Q(
            X,
            0.023 * inhale
            - 0.061 * moving * sin(2 * p)
            + 0.132 * ready
            - 0.163 * strike
            + 0.262 * rebound
            - 0.174 * claim
            + 0.398 * fail,
        ),
    )
    openrib = (
        0.026 * inhale
        + 0.038 * moving * (1 - cos(2 * p))
        + 0.288 * split
        + 0.076 * after
        - 0.067 * hit
        + 0.155 * rebound
        + 0.183 * claim
        + 0.157 * flash
        + 0.071 * fail
        - 0.055 * settle
    )
    for n, (a, k, h, t0) in legs.items():
        side = n[-1]
        s = 1 if side == "R" else -1
        lift = moving * max(0, s * sin(p)) ** 2
        goal = V(
            (
                s * (0.022 * lift + 0.071 * fall),
                0.106 * moving * s * cos(p),
                0.106 * lift,
            )
        )

        def solve(part, q):
            key(part, q @ Q(X, -0.068 * lift) if part.endswith(".Foot") else q)

        plant(legs, solve, n, goal - shift)
        key("rib." + side, Q(Y, -s * openrib) @ Q(Z, -s * 0.413 * openrib))
        key("Cover." + side, Q(Z, -s * 0.81 * openrib))
        key(
            side + ".arch.base",
            Q(
                Y,
                s
                * (
                    0.021 * inhale
                    + 0.062 * step * s
                    + 0.204 * split
                    - 0.082 * strike
                    + 0.112 * hit
                    + 0.227 * claim
                    + 0.181 * fall
                ),
            )
            @ Q(X, -0.226 * ready + 0.199 * strike - 0.067 * claim + 0.214 * fail),
        )
        key(
            side + ".arch.distal",
            Q(
                Y,
                s
                * (
                    0.036 * sway
                    + 0.123 * ready
                    - 0.196 * strike
                    + 0.232 * after
                    - 0.154 * rebound
                    - 0.201 * flash
                    + 0.474 * settle
                ),
            ),
        )
        # Gather each train over the bent leg; its leading edge skims the
        # floor while the rear edge follows the travelling talon.
        skirt = (
            0.034 * sway
            + 0.078 * step
            - 0.185 * ready
            + 0.327 * strike
            - 0.17 * after
            + 0.142 * hit
            - 0.139 * rebound
            + 0.159 * flash
        )
        upper = Q(X, skirt) @ Q(
            Y,
            -s
            * (
                0.079 * inhale
                + 0.12 * abs(step)
                + 0.141 * strike
                + 0.335 * fail
                + 0.351 * fall
            ),
        )
        lower = Q(Y, -s * (0.121 * lift + 0.217 * fall)) @ Q(X, -0.51 * skirt)
        base = rig.data.bones["drape." + side].head_local
        end = rig.data.bones["hem." + side].head_local
        vertical = (upper @ lower).inverted() @ Z
        low = (base + shift + upper @ (end - base)).z + min(
            vertical.dot(co) for co in trains[side]
        )
        key("drape." + side, upper)
        key("hem." + side, lower, upper.inverted() @ Z * max(0, 0.012 - low))
        for j, tier in enumerate(("high", "mid", "low")):
            stem = side + "." + tier
            liftarm = (2 - j) * (0.088 * claim + 0.126 * flash)
            loose = still * (sin(p + 0.71 * j) - sin(0.71 * j))
            arch = (
                0.051 * loose
                + 0.078 * step * s
                + 0.19 * split
                + 0.31 * claim
                - 0.132 * hit
                + 0.229 * rebound
            )
            # High pair fans wide, middle pair braces, lower pair converges.
            wind = (0.178, 0.289, 0.342)[j] * ready
            throw = (0.139, 0.442, 1.256)[j] * strike
            key(
                stem + ".base",
                Q(Z, s * (wind - throw + arch * 0.23 + 0.146 * fall))
                @ Q(
                    Y,
                    -s
                    * (
                        liftarm
                        + 0.057 * loose
                        + 0.083 * step
                        + 0.064 * split
                        + 0.099 * hit
                        - 0.289 * fail
                        - 0.372 * fall
                    ),
                ),
            )
            key(
                stem + ".distal",
                Q(
                    Z,
                    s
                    * (
                        arch
                        + 0.45 * wind
                        + (1.236 if j == 2 else 1.713) * throw
                        - 0.584 * fall
                    ),
                )
                @ Q(
                    X,
                    -0.073 * loose
                    + 0.162 * split
                    - 0.144 * after
                    + 0.412 * hit
                    - 0.277 * fall,
                ),
            )
            key(
                stem + ".hand",
                Q(
                    Y,
                    s
                    * (
                        0.098 * loose
                        - 0.139 * step
                        + 0.424 * ready
                        - 0.348 * strike
                        + 0.217 * claim
                        + 0.533 * fall
                    ),
                )
                @ Q(Z, s * (0.206 * arch + 0.223 * throw)),
            )
            key(
                stem + ".fingers",
                Q(
                    X,
                    0.137 * loose
                    + 0.113 * step
                    - 0.482 * ready
                    + 0.413 * strike
                    - 0.27 * after
                    + 0.339 * hit
                    + 0.363 * claim
                    - 0.344 * fail,
                ),
            )


bake(rig, counts, pose)
