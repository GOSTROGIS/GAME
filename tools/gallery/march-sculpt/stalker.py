"""Folio Stalker. Run on the restored Hollow Abbey blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 18
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4200)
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
        d = (curve(min(1, u + 0.0001)) - curve(max(0, u - 0.0001))).normalized()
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


F = Q(Z, 1.071) @ (-Y)
R = Q(Z, 1.071) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Hollow Abbey", folder / "march-concepts/folio_stalker.webp")
back = paint("Vellum", folder / "march-back-paintings/folio_stalker-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Smoked fur", (0.071, 0.041, 0.031))
chestnut = material("Casing", (0.098, 0.051, 0.033))
rust = material("Cinnamon", (0.16, 0.096, 0.061))
mink = material("Mink", (0.218, 0.153, 0.104))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Reflection", (0.568, 0.497, 0.394))
for m in (front, back, seal, gloss, charcoal, jet, honey, ink, shine):
    value = 0.156 if m in (jet, honey, ink, shine) else 0.561
    m.roughness = value
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = value


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


# Dark amber chitin under a stack of split, painted vellum pages.
bronze = material("Tarnished hinge", (0.237, 0.131, 0.071))
bronze.metallic = 0.479
bronze.roughness = 0.346
wine = material("Oxblood", (0.099, 0.024, 0.016))
gilt = material("Gilt edge", (0.341, 0.202, 0.081))
sides = (-1, 1)
base = P(0, -0.183, 1.139)
thorax = P(0, 0.066, 1.366)
neck = P(0, 0.547, 1.689)
tip = P(0, 0.793, 1.643)
legs = {}
claws = {}
feelers = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = base
bones["Root"].tail = thorax


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Thorax", thorax, neck, "Root")
joint("Head", neck, tip, "Thorax")
joint("Abdomen", base, P(0, -1.17, 0.475), "Root")
for s in sides:
    a = P(0.109 * s, 0.429, 1.576)
    b = P(0.214 * s, 0.466, 1.072)
    c = P(0.261 * s, 0.907, 1.443)
    d = P(0.19 * s, 0.995, 0.788)
    claws[s] = a, b, c, d
    joint(f"Coxa.{s}", a, b, "Thorax")
    joint(f"Femur.{s}", b, c, f"Coxa.{s}")
    joint(f"Hook.{s}", c, d, f"Femur.{s}")
    for j in range(2):

        h = P(0.153 * s, -0.19 - 0.229 * j, 0.953 - 0.117 * j)
        k = P(0.601 * s, 0.43 - 0.996 * j, 1.022 - 0.156 * j)
        ankle = P(0.721 * s, 0.731 - 1.503 * j, 0.074)
        toe = P(0.807 * s, 0.868 - 1.791 * j, 0.008)
        n = f"Leg.{s}.{j}"
        legs[n] = h, k, ankle, toe
        joint(n, h, k, "Root")
        joint(n + ".Lower", k, ankle, n)
        joint(n + ".Foot", ankle, toe, n + ".Lower")
    for i in range(6):
        p = P(0.074 * s, -0.18 + 0.048 * i, 1.211 + 0.045 * i)
        joint(f"Folio.{s}.{i}", p, p + P(0.093 * s, -0.586, -0.246), "Root")
    e = P(0.064 * s, 0.711, 1.832)
    m = P(0.367 * s, 0.542, 2.169)
    f = P(0.894 * s, 0.021, 1.746)
    feelers[s] = e, m, f
    joint(f"Antenna.{s}", e, m, "Head")
    joint(f"Filament.{s}", m, f, f"Antenna.{s}")
    joint(f"Jaw.{s}", P(0.049 * s, 0.752, 1.667), P(0.017 * s, 0.816, 1.561), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
head = group("Head")
trunk = group("Thorax")
abdomen = group("Abdomen")


def node(p, r, w, m=seal):
    oval(p, R * r, F * r, Z * r, m, w, 12, 8)


def barb(p, d, r, w, m):
    tube(
        lambda t: p + d * t + Z * 0.021 * sin(pi * t),
        lambda t: r * (1 - t * 0.972),
        w,
        m,
        7,
        4,
    )


def ring(p, a, b, r, w, m):
    tube(lambda t: p + a * cos(t * tau) + b * sin(t * tau), r, w, m, 18, 5)


# Lobed abdomen and overlapping articulated lamellae, visible under
# the page margins. Each band has a thin raised distal lip.
axis = P(0, -0.811, -0.585).normalized()
up = R.cross(axis).normalized()


def belly(t):
    return thorax + axis * (1.736 * t) + Z * 0.063 * sin(pi * t)


def girth(t):
    return 0.069 + 0.183 * sin(pi * t) ** 0.811 - 0.059 * t


def gut(t, v):
    a = tau * v
    p = belly(t) + girth(t) * (R * sin(a) + up * cos(a))
    return (
        p,
        mix("Root", "Abdomen", ease((t - 0.152) / 0.321)),
        uv(325 + 12 * sin(a), 307 + 63 * t),
    )


grid(34, 30, gut, front)
for i in range(11):

    def plate(t, v):
        u = 0.041 + 0.079 * i + 0.123 * t
        p, w, _ = gut(u, v)
        p += (p - belly(u)).normalized() * (0.013 + 0.019 * sin(0.81 * pi * t))
        return p, w, uv(342 + 8 * sin(v * tau), 212 + 37 * t)

    grid(8, 28, plate, front)
    tube(lambda v: plate(1, v)[0], 0.006, lambda v: plate(1, v)[1], chestnut, 28, 4)
    for s in sides:
        p, w, _ = plate(0.784, 0.25 * s)
        barb(p, axis * 0.131 + R * 0.037 * s, 0.022, w, gloss)
# Long, fluted pronotum from the hinge to the narrow throat.
direction = (neck - thorax).normalized()
dorsal = direction.cross(R).normalized()


def collar(t, v):
    a = tau * v
    r = 0.119 - 0.063 * sin(pi * t) + 0.002 * cos(3 * a)
    p = thorax.lerp(neck, t) + (dorsal * cos(a) + R * sin(a)) * r
    return p, trunk, uv(448 + 5 * sin(a), 150 - 29 * t)


grid(26, 32, collar, front)
node(neck, 0.105, trunk, gloss)
for i in range(9):
    tube(
        lambda u: collar((i + 0.44) / 9, u)[0],
        0.009,
        trunk,
        bronze if i % 3 == 1 else charcoal,
        26,
        5,
    )
for s in sides:
    for j in range(4):

        def shield(t, v):
            u = j * 0.202 + 0.235 * t
            p, _, _ = collar(u, (0.25 + v * 0.64) * s / tau)
            return (
                p + P(s * (0.027 * sin(pi * t) + 0.009), -0.035 * t, -0.029 * t),
                trunk,
                uv(269 + 9 * v, 219 + 18 * t),
            )

        grid(10, 8, shield, front, s < 0)
    tube(lambda t: collar(t, s * 0.311)[0], 0.009, trunk, mink, 22, 5)
# A broad triangular face narrows into paired mandibles. Wrapped
# orbital rims continue into the two crest horns behind the eyes.
rows = [
    (1.596, 0.787, 0.012, 0.017),
    (1.635, 0.749, 0.071, 0.071),
    (1.713, 0.687, 0.136, 0.116),
    (1.791, 0.646, 0.168, 0.137),
    (1.846, 0.648, 0.129, 0.098),
    (1.873, 0.632, 0.044, 0.042),
    (1.876, 0.642, 0.013, 0.013),
]


def face(t, v):
    z, y, x, d = profile(rows, t)
    a = tau * v
    p = P(x * sin(a), y + d * cos(a), z)
    return p, head, uv(494 + 6 * sin(a), 153 - 47 * t)


grid(26, 36, face, front)
for s in sides:
    lateral = R * s
    gaze = (0.842 * lateral + 0.539 * F).normalized()
    tangent = (0.842 * F - 0.539 * lateral).normalized()
    eye = P(0.143 * s, 0.714, 1.761)
    node(eye, 0.084, head, charcoal)
    oval(eye + gaze * 0.021, tangent * 0.072, gaze * 0.079, Z * 0.08, ink, head, 24, 16)
    oval(
        eye + gaze * 0.041,
        tangent * 0.063,
        gaze * 0.062,
        Z * 0.067,
        gloss,
        head,
        24,
        15,
    )
    oval(
        eye + gaze * 0.066, tangent * 0.046, gaze * 0.043, Z * 0.053, jet, head, 24, 16
    )
    for i in range(11):
        for j in range(4):
            a = (i - 5) * 0.188
            h = (j - 1.5) * 0.014
            node(
                eye
                + gaze * (0.106 - 0.012 * a * a - 0.075 * abs(h))
                + tangent * 0.041 * a
                + Z * h,
                0.0022,
                head,
                gloss,
            )
    node(eye + gaze * 0.099 + tangent * 0.019 + Z * 0.031, 0.009, head, shine)
    node(eye + gaze * 0.103 + tangent * 0.031 + Z * 0.018, 0.004, head, ivory)
    ring(eye + gaze * 0.034, tangent * 0.076, Z * 0.085, 0.0068, head, bronze)

    def brow(t):
        return path(
            [
                P(0.008 * s, 0.818, 1.608),
                P(0.074 * s, 0.776, 1.779),
                P(0.128 * s, 0.686, 1.844),
                P(0.204 * s, 0.531, 1.864),
            ],
            t,
        )

    tube(
        brow,
        lambda u: 0.021 * (0.323 + 0.805 * sin(pi * u)) * (1 - 0.964 * u**5),
        head,
        front,
        26,
        8,
        patch(497, 104, 6, 32),
    )
    tube(
        lambda u: brow(u) + P(0.001, 0.008, 0.011),
        lambda t: 0.004 * (1 - 0.88 * t),
        head,
        silt,
        24,
        5,
    )
    for i in range(5):
        a = i / 5
        tube(
            lambda t: brow(0.189 + 0.273 * a)
            + t * P(s * (0.038 - 0.01 * a), -0.021, 0.019 + 0.044 * a),
            0.0031,
            head,
            chestnut,
            6,
            4,
        )
    jaw = group(f"Jaw.{s}")

    def fang(t):
        return path(
            [
                P(s * 0.045, 0.746, 1.678),
                P(0.054 * s, 0.814, 1.601),
                P(0.027 * s, 0.839, 1.558),
                P(0.009 * s, 0.855, 1.585),
            ],
            t,
        )

    tube(fang, lambda t: 0.021 * (1 - 0.946 * t), jaw, ink, 18, 7)
    barb(fang(0.37), P(0.029 * s, 0.037, -0.046), 0.009, jaw, seal)
    e, m, f = feelers[s]

    def hair(t):
        return path(
            [
                e,
                e + P(0.104 * s, -0.043, 0.221),
                m,
                m + P(0.291 * s, -0.256, -0.063),
                f,
            ],
            t,
        )

    def feel(t):
        return mix(f"Antenna.{s}", f"Filament.{s}", ease((t - 0.384) / 0.246))

    node(e, 0.029, head, bronze)
    tube(hair, lambda t: 0.011 * (1 - 0.719 * t), feel, gloss, 48, 7)
    for i in range(21):
        t = (i + 0.3) / 21
        node(hair(t), 0.012 * (1 - 0.713 * t), feel(t), bronze if i % 2 else chestnut)
tube(
    lambda u: P(0, 0.822 - 0.099 * u, 1.617 + 0.23 * u) + F * 0.031 * sin(pi * u),
    0.009,
    head,
    silt,
    21,
    5,
)
for i in range(4):
    node(P(0, 0.821 - 0.013 * i, 1.659 + 0.029 * i), 0.011, head, charcoal)


# Four braced walking legs. The articulated front pair is much
# heavier, with a double file of teeth on each inner edge.
def jointcap(p, d, r, w):
    a = d.orthogonal().normalized()
    b = d.cross(a).normalized()
    oval(p, a * r, b * r, d * r * 0.728, gloss, w, 14, 9)
    ring(p + d * r * 0.343, a * r * 0.842, b * r * 0.842, 0.006, w, bronze)
    node(p + d * r * 0.496, r * 0.386, w, seal)


for n, (a, b, c, d) in legs.items():
    outer = R if a.dot(R) > 0 else -R
    upper = group(n)
    lower = group(n + ".Lower")
    foot = group(n + ".Foot")
    jointcap(a, outer, 0.063, body)
    jointcap(b, outer, 0.057, lower)
    jointcap(c, outer, 0.024, foot)
    for calf in [False, True]:
        p, q, w = (b, c, lower) if calf else (a, b, upper)
        r = 0.036 if calf else 0.056
        tube(
            lambda t: p.lerp(q, t),
            lambda t: r * (1 - 0.49 * t + 0.172 * sin(3 * pi * t)),
            w,
            front,
            21,
            9,
            patch(388, 320, 12, 14),
        )
        tube(
            lambda t: p.lerp(q, t) + outer * r * (0.872 - 0.52 * t),
            0.006,
            w,
            mink,
            15,
            4,
        )
        for i in range(5):
            t = 0.21 + 0.127 * i
            barb(
                p.lerp(q, t),
                (q - p) * 0.081 - Z * 0.067 + outer * 0.015,
                r * 0.316,
                w,
                ink,
            )
        if calf:
            node(p.lerp(q, 0.687), r * 0.76, w, charcoal)
    tube(
        lambda t: c.lerp(d, t) - Z * 0.018 * sin(pi * t),
        lambda t: 0.015 - 0.009 * t,
        foot,
        seal,
        13,
        6,
    )
    oval(d, R * 0.018, F * 0.032, Z * 0.008, ink, foot, 12, 8)
    tube(lambda u: d + outer * 0.046 * u + Z * 0.025 * u * u, 0.005, foot, gloss)
for s, (a, b, c, d) in claws.items():
    outer = R * s
    u = group(f"Coxa.{s}")
    v = group(f"Femur.{s}")
    w = group(f"Hook.{s}")
    jointcap(a, outer, 0.072, trunk)
    jointcap(b, outer, 0.057, v)
    jointcap(c, outer, 0.047, w)
    for leg in [0, 1]:
        start, end, part = (a, b, u) if not leg else (b, c, v)
        bow = -F if not leg else Z

        def arm(t):
            return start.lerp(end, t) + bow * 0.022 * sin(pi * t)

        def thick(t):
            return 0.029 + 0.033 * sin(pi * t) ** 0.74

        tube(arm, thick, part, front, 21, 14, patch(489 if leg else 437, 211, 7, 29))
        for j in [-1, 1]:
            tube(
                lambda t: arm(t)
                + outer * (thick(t) * 0.81)
                + bow * j * thick(t) * 0.552,
                0.0056,
                part,
                silt if j > 0 else gloss,
                18,
                5,
            )
        for i in range(7):
            t = 0.18 + 0.11 * i
            barb(
                arm(t) - bow * thick(t) * 0.786,
                (start - end) * 0.052 - bow * 0.061,
                0.013,
                part,
                seal,
            )

    def hook(t):
        return path(
            [
                c,
                c + P(0.017 * s, 0.118, -0.102),
                c + P(0.026 * s, 0.179, -0.314),
                d + P(0.041 * s, 0.117, 0.129),
                d,
            ],
            t,
        )

    tube(hook, lambda t: 0.043 * (1 - 0.949 * t**1.5), w, ink, 34, 12)
    tube(
        lambda t: hook(t) + outer * 0.041 * (1 - 0.966 * t**1.5),
        lambda t: 0.006 * (1 - 0.93 * t),
        w,
        bronze,
        26,
        4,
    )
    for i in range(7):
        t = 0.15 + 0.086 * i
        barb(
            hook(t) - F * 0.016,
            P(-0.012 * s, -0.086 + 0.007 * i, -0.057),
            0.018 - 0.0012 * i,
            w,
            ink,
        )
    # The pointed folios overlap unevenly. Each has a printed recto,
    # curled spine, separate binding and genuine cuts at the margins.
    jointcap(thorax + outer * 0.111, outer, 0.089, body)
    # The upper bifolia lie across the spine when closed, overlapping
    # just enough to hide the segmented underside between the wings.
    for j in range(3):
        w = group(f"Folio.{s}.{3+j}")

        def cover(t, v):
            fray = 0.037 * sin(19 * v + 2 * s) + 0.011 * cos(57 * v)
            length = [1.62, 1.376, 0.969][j]
            a = length * t + fray * t**5 + 0.117 * v * t
            width = 0.119 + 0.278 * sin(pi * t * 0.791)
            x = width * v - 0.053 + 0.044 * t * sin(j + 1) + 0.036 * t * t
            z = (
                0.059 * sin(pi * v)
                + 0.163 * sin(pi * t * 0.912)
                - v * v * 0.157 * sin(pi * t)
            )
            z += 0.012 * sin(12 * v + 3 * t) + 0.009 * cos(23 * v + t)
            p = P(s * x, 0.073 - a, 1.424 - 0.594 * a + z + 0.041 * j - 0.008 * s)
            if j == 0:
                coords = uv(375 + 20 * v, 299 + 94 * t)
            elif j == 1:
                coords = uv(303 - 75 * v, 225 + 70 * t + 48 * v)
            else:
                coords = uv(241 + 71 * v, 269 - 49 * v + 43 * t)
            return p, w, coords

        grid(25, 19, cover, front if j == 2 else back, s < 0)
        for edge in [0, 1]:
            tube(lambda t: cover(t, edge)[0], 0.0038, w, gilt if not j else mink, 24, 4)
        tube(lambda v: cover(1, v)[0], 0.0037, w, chestnut, 24, 4)
    for i in range(6):
        p = P(0.074 * s, -0.18 + 0.048 * i, 1.211 + 0.045 * i)
        length = [1.416, 1.388, 1.349, 1.221, 1.139, 0.918][i]
        w = group(f"Folio.{s}.{i}")
        dark = i in (1, 4)
        trim = wine if dark else mink

        def page(t, v):
            f = 2 * v - 1
            jag = (
                0.024 * sin(16 * v + 3 * i) + 0.013 * cos(34 * v) + 0.009 * sin(66 * v)
            )
            q = t + (0.038 * f + jag) * t**5
            x = (0.232 + 0.036 * sin(4 * i)) * (sin(pi * t) ** 0.614) + 0.091 * t
            span = (0.229 + 0.029 * cos(i)) * (
                0.13 + 0.821 * sin(pi * t * 0.768) ** 0.716
            )
            sweep = 0.183 * cos(i * 4.089) * t * t
            side = span * f + sweep * 0.42
            z = side - 0.029 * abs(f) + 0.009 * cos(9 * v + 5 * t)
            z += 0.021 * sin(5 * t + 3 * v + i) + 0.034 * sin(pi * t)
            x += (
                side * (0.379 if i % 2 == 1 else -0.651)
                + 0.061 * (1 - f * f) * t
                + 0.034 * sin(i) * t
            )
            vertex = p + P(
                s * x, -length * q - 0.52 * side, -length * q * (0.678 - 0.019 * i) + z
            )
            if dark:
                coords = uv(371 + 14 * f - 5 * sin(6 * t), 311 + 72 * t)
            elif i % 2 == 0:
                coords = uv(309 + 27 * f - 33 * t, 209 + 85 * t + 10 * f)
            else:
                coords = uv(294 - 112 * t + 11 * f, 217 + 44 * t + 12 * f)
            return vertex, w, coords

        rows, cols = 26, 17
        start = len(verts)
        grid(rows, cols, page, back if dark or i % 2 == 0 else front, s > 0)
        for j in range(18):
            a = rng.randrange(11, rows)
            b = rng.choice([0, 1, cols - 1, cols - 2, rng.randrange(cols)])
            k = (len(faces) - rows * cols) + a * cols + b
            # Tear short slits by moving shared corners into the sheet.
            vertex = start + a * (cols + 1) + b
            verts[vertex] += P(0.012 * s, 0.018, 0.03 * rng.uniform(-1, 1))
            if j % 2 == 0:
                faces[k] = faces[k][:3]
        for edge in [0, 1]:
            tube(lambda t: page(t, edge)[0], 0.0034, w, trim, 26, 4)
        tube(lambda t: page(1, t)[0], 0.0029, w, trim, 19, 4)
        tube(
            lambda t: page(t, 0.471)[0] + outer * 0.002,
            0.0021,
            w,
            gilt if dark else chestnut,
            25,
            4,
        )
        for j in range(9):
            t = rng.uniform(0.36, 0.97)
            pt = page(t, rng.choice([0, 1]))[0]
            barb(pt, P(-0.008 * s, -0.063, -0.041), 0.004, w, trim)
        node(p + outer * 0.041, 0.033, w, bronze)
mesh = bpy.data.meshes.new("Torn folios and chitin")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Folio Stalker · Hollow Abbey", mesh)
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
actor.modifiers.new("Marginalia", "ARMATURE").object = rig
counts = (104, 32, 70, 18, 68, 58)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    idle = name == "Idle"
    energy = 1 if walk or idle else (1 - cos(p)) * 0.5
    sway = walk * sin(p)
    pulse = idle * sin(2 * p)
    watch = beat("Idle", 0.053, 0.214, 0.346, 0.486) - beat(
        "Idle", 0.526, 0.728, 0.761, 0.938
    )
    unbind = beat("Attack", 0.104, 0.373, 0.526, 0.831)
    raise_arms = beat("Attack", 0.172, 0.417, 0.45, 0.597)
    strike = beat("Attack", 0.441, 0.6, 0.6, 0.802)
    snatch = beat("Attack", 0.609, 0.709, 0.757, 0.937)
    shock = beat("Hit", 0, 0.216, 0.287, 0.759)
    steady = beat("Hit", 0.241, 0.597, 0.641, 1)
    display = beat("Victory", 0.042, 0.314, 0.471, 0.768)
    sign = beat("Victory", 0.367, 0.523, 0.601, 0.818)
    fold = beat("Victory", 0.619, 0.831)
    lurch = beat("Yield", 0, 0.171, 0.249, 0.534)
    sink = beat("Yield", 0.154, 0.827)
    close = beat("Yield", 0.517, 0.992)
    shift = P(
        0.041 * sway + 0.021 * watch - 0.055 * shock + 0.029 * fold + 0.073 * sink,
        0.021 * energy * sin(2 * p) * (1 - strike)
        - 0.124 * raise_arms
        + 0.164 * strike
        - 0.027 * snatch
        - 0.127 * shock
        + 0.041 * steady
        - 0.067 * display
        + 0.096 * sign
        - 0.087 * sink,
        0.021 * pulse
        + 0.031 * walk * sin(2 * p)
        - 0.057 * raise_arms
        - 0.096 * strike
        + 0.041 * snatch
        - 0.098 * shock
        + 0.053 * display
        - 0.033 * fold
        + 0.031 * lurch
        - 0.291 * sink,
    )
    key("Root", Q(), shift)
    # An alternating diagonal gait keeps the lower link and foot
    # locked to the planted toe, including through the forward snap.
    for j in range(2):
        for s in sides:
            phase = (t + (0.5 if (j == 0) == (s == 1) else 0)) % 1
            lift = sin(phase * tau) ** 2 if phase < 0.5 and walk else 0
            glide = (-0.157 * cos(tau * phase)) * walk
            step = P(0.047 * lift * s, glide, 0.116 * lift)
            plant(legs, key, f"Leg.{s}.{j}", step - shift)
    chest = Q(
        Z,
        0.093 * sway
        + 0.126 * watch
        - 0.137 * shock
        + 0.246 * display
        - 0.243 * sign
        - 0.194 * sink,
    ) @ Q(
        R,
        0.061 * pulse
        + 0.044 * walk * sin(2 * p)
        - 0.222 * raise_arms
        + 0.237 * strike
        + 0.119 * snatch
        - 0.284 * shock
        + 0.247 * steady
        - 0.246 * display
        + 0.191 * fold
        + 0.919 * sink,
    )
    key("Thorax", chest)
    key(
        "Head",
        Q(
            Z,
            0.439 * watch
            - 0.092 * sway
            + 0.251 * shock
            - 0.217 * display
            + 0.15 * fold
            + 0.211 * sink,
        )
        @ Q(F, 0.139 * watch - 0.145 * shock + 0.171 * sign + 0.33 * close)
        @ Q(
            R,
            -0.069 * pulse
            + 0.154 * raise_arms
            + 0.137 * strike
            - 0.244 * shock
            + 0.124 * display
            + 0.416 * close,
        ),
    )
    key(
        "Abdomen",
        Q(Z, 0.123 * sway - 0.039 * watch + 0.161 * shock + 0.121 * display)
        @ Q(
            R,
            0.044 * pulse
            + 0.031 * walk * sin(2 * p)
            + 0.117 * strike
            + 0.086 * shock
            + 0.147 * display
            + 0.259 * sink,
        ),
    )
    for s in sides:
        flick = energy * sin(3 * p + s)
        key(
            f"Antenna.{s}",
            Q(
                Z,
                s
                * (
                    0.153 * flick
                    - 0.214 * unbind
                    + 0.24 * strike
                    - 0.176 * shock
                    + 0.248 * sign
                    - 0.339 * close
                ),
            )
            @ Q(
                R,
                0.094 * energy * cos(2 * p + s)
                - 0.178 * raise_arms
                + 0.277 * strike
                - 0.144 * display
                + 0.281 * sink,
            ),
        )
        key(
            f"Filament.{s}",
            Q(
                F,
                s
                * (
                    0.179 * energy * sin(3 * p + 0.832 * s - 0.931)
                    - 0.32 * strike
                    + 0.182 * snatch
                    + 0.212 * shock
                    + 0.295 * sign
                    - 0.244 * close
                ),
            ),
        )
        key(
            f"Jaw.{s}",
            Q(
                F,
                s
                * (
                    0.094 * energy * (1 + sin(5 * p))
                    + 0.476 * unbind
                    - 0.271 * strike
                    + 0.167 * shock
                    + 0.297 * display
                    + 0.35 * lurch
                ),
            ),
        )
        # Independent blade angles keep the points clear of the
        # thorax in the wind-up and close them on the same beat.
        ready = s * (0.136 * sway + 0.039 * pulse)
        arm = Q(
            Z,
            s * (0.176 * raise_arms - 0.076 * strike + 0.057 * shock + 0.127 * display),
        ) @ Q(
            R,
            ready
            + 0.213 * raise_arms
            - 0.929 * strike
            - 0.273 * snatch
            + 0.223 * shock
            - 0.617 * display
            + 0.162 * fold
            + 0.496 * sink,
        )
        fore = Q(
            Z,
            s
            * (
                0.434 * raise_arms
                - 0.078 * strike
                + 0.159 * shock
                + 0.447 * display
                - 0.158 * sign
            ),
        ) @ Q(
            R,
            0.082 * flick * (1 - strike)
            - 0.429 * raise_arms
            + 0.709 * strike
            + 0.391 * snatch
            - 0.174 * shock
            - 0.128 * display
            + 0.385 * sign
            + 0.126 * fold
            - 0.382 * sink,
        )
        tip = Q(Z, s * (0.389 * raise_arms - 0.044 * strike + 0.237 * display)) @ Q(
            R,
            0.162 * flick * (1 - strike)
            - 0.291 * raise_arms
            - 0.927 * strike
            + 0.473 * snatch
            - 0.312 * shock
            - 0.784 * display
            + 0.461 * sign
            - 0.13 * fold
            + 0.012 * close,
        )
        key(f"Coxa.{s}", arm)
        key(f"Femur.{s}", arm.inverted() @ fore)
        key(f"Hook.{s}", fore.inverted() @ tip)
        for i in range(6):
            u = i / 5
            open_page = beat(
                "Attack",
                0.081 + 0.123 * u,
                0.271 + 0.133 * u,
                0.591 + 0.04 * u,
                0.817 + 0.069 * u,
            )
            lift = beat(
                "Victory",
                0.077 + 0.132 * u,
                0.299 + 0.064 * u,
                0.533 + 0.132 * u,
                0.829 + 0.117 * u,
            )
            flutter = energy * sin(3 * p + i * 0.629 + 0.626 * s)
            yaw = -s * (
                (0.266 + 0.429 * u) * open_page
                + (0.244 + 0.314 * u) * lift
                + 0.036 * flutter
                + 0.163 * shock
                + 0.164 * lurch
            )
            pitch = (
                0.017 * flutter
                + 0.033 * walk
                + (0.216 + 0.638 * u) * open_page
                + (0.246 + 0.724 * u) * lift
                + 0.16 * shock
                + 0.084 * snatch
                + 0.279 * sink
            )
            key(
                f"Folio.{s}.{i}",
                Q(Z, yaw)
                @ Q(R, pitch)
                @ Q(F, s * (0.032 * flutter + 0.061 * lift + 0.118 * open_page)),
            )


bake(rig, counts, pose)
