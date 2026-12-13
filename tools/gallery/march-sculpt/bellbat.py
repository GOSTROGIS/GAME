"""Bell Dust Bat. Hollow Abbey | split tragus, powder fringe, fingered sails."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 14854
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(736)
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
            (
                patch[0] + 0.033 * cos(a) * sin(pi * u),
                patch[1] + 0.028 * sin(a) * sin(pi * u) + 0.041 * (u - 0.5),
            ),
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


front = paint("Amber ears", folder / "march-concepts/bell_dust_bat.webp")
back = paint("Pewter sails", folder / "march-back-paintings/bell_dust_bat-rear.webp")
for m in (front, back):
    s = m.node_tree.nodes["Principled BSDF"]
    s.inputs["Roughness"].default_value = 0.782
    s.inputs["Specular IOR Level"].default_value = 0.194


# Silver flecks in the painted membrane catch light on both sides.
wing = back.copy()
wing.name = "Silver patagium"
surface = wing.node_tree.nodes["Principled BSDF"]
# Keep the sail receptive to regional coat pigments. Only suspended
# dust motes emit light, so the warning also reads against pale skins.
surface.inputs["Specular IOR Level"].default_value = 0.452
surface.inputs["Roughness"].default_value = 0.612


def uv(x, y):
    return (x / 607, 1 - y / 607)


shell = material("Nut brown", (0.068, 0.037, 0.022))
hoof = material("Hook", (0.021, 0.011, 0.009))
gloss = material("Black lacquer", (0.006, 0.003, 0.002))
dark = material("Mouth", (0.009, 0.002, 0.003))
edge = material("Sienna", (0.179, 0.091, 0.046))
band = material("Amber iris", (0.338, 0.171, 0.071))
flake = material("Grizzled fur", (0.413, 0.298, 0.194))
trim = material("Ivory fang", (0.631, 0.444, 0.253))
silk = material("Silver dust", (0.724, 0.796, 0.932))
white = material("Reflection", (0.893, 0.831, 0.741))
for m, k in [(shell, 0.452), (hoof, 0.261), (gloss, 0.143), (band, 0.371)]:
    m.roughness = k
band.metallic = 0.141
silk.use_nodes = True
bs = silk.node_tree.nodes["Principled BSDF"]
bs.inputs["Emission Color"].default_value = (0.491, 0.607, 0.836, 1)
bs.inputs["Emission Strength"].default_value = 1.65
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = V((0, 0, 0))
bones["Root"].tail = Z * 0.211


def joint(n, a, b, parent="Root"):
    j = bones.new(n)
    j.head = a
    j.tail = b
    j.parent = bones[parent]


silver = material("Powder", (0.464, 0.489, 0.534))
pink = material("Tongue", (0.282, 0.058, 0.049))
nose = material("Nose", (0.092, 0.046, 0.041))
ear = material("Tragus", (0.198, 0.084, 0.051))
down = material("Abbey frost", (0.59, 0.51, 0.411))
ash = material("Dove", (0.221, 0.189, 0.169))
center = V((0, 0.011, 1.212))
head = V((0, -0.338, 1.471))
neck = head + V((0, 0.119, -0.06))
hinge = head + V((0, -0.081, -0.052))
tail = V((0, 0.637, 0.609))
rump = V((0, 0.318, 0.883))
bones["Root"].head = center
bones["Root"].tail = center + Z * 0.147
joint("Head", neck, head)
joint("Jaw", hinge, hinge - Y * 0.172, "Head")
joint("Tail", rump, tail)
sides = (-1, 1)
wings = {}
legs = {}
ears = {}
for s in sides:

    def pt(x, y, z):
        return V((s * x, y, z))

    k = f".{s}"
    a = pt(0.128, -0.119, 1.318)
    b = pt(0.442, 0.062, 1.249)
    c = pt(0.619, -0.262, 1.548)
    tips = [
        pt(1.621, -0.073, 1.457),
        pt(1.539, 0.379, 1.122),
        pt(1.061, 0.623, 0.904),
        pt(0.374, 0.784, 0.483),
    ]
    wings[s] = (a, b, c, tips)
    joint("Wing" + k, a, b)
    joint("Wrist" + k, b, c, "Wing" + k)
    for i, t in enumerate(tips):
        p = c if i < 3 else b
        m = p.lerp(t, 0.526)
        joint(f"Ray.{i}" + k, p, m, "Wrist" + k if i != 3 else "Wing" + k)
        joint(f"Point.{i}" + k, m, t, f"Ray.{i}" + k)
    hip = pt(0.087, 0.242, 0.967)
    knee = pt(0.203, 0.243, 0.844)
    ankle = pt(0.152, 0.381, 0.697)
    legs[s] = (hip, knee, ankle)
    joint("Thigh" + k, hip, knee)
    joint("Shank" + k, knee, ankle, "Thigh" + k)
    joint("Paw" + k, ankle, ankle - Z * 0.118, "Shank" + k)
    earroot = head + pt(0.113, 0.018, 0.024)
    ears[s] = earroot
    joint("Ear" + k, earroot, earroot + pt(0.179, 0.007, 0.278), "Head")
    joint(
        "Tip" + k,
        earroot + pt(0.179, 0.007, 0.278),
        earroot + pt(0.312, 0.037, 0.549),
        "Ear" + k,
    )
    for i in range(6):
        p = earroot + pt(0.074 + i * 0.032, 0, 0.151 + i * 0.055)
        joint(f"Drift.{i}" + k, p, p + Z * 0.046, "Ear" + k)
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


body = group("Root")
skull = group("Head")
jaw = group("Jaw")


def blend(a, b, t):
    w = {}
    for pair, q in ((a, 1 - t), (b, t)):
        for n, v in pair:
            w[n] = w.get(n, 0) + v * q
    assert len(w) <= 4
    return tuple(w.items())


# The arm and four digits form independently folding cambered panels.
# Use the rear study's actual finger landmarks to keep the powder patterns
# on their own side of each spar, even in the folded pose.
for s in sides:
    k = f".{s}"
    a, b, c, tips = wings[s]
    hip, knee, hock = legs[s]
    upper = group("Wing" + k)
    fore = group("Wrist" + k)

    def point(p, w, x, y):
        return p, w, V((303 + s * x, y))

    shoulder = point(a, upper, 39, 203)
    elbow = point(b, fore, 85, 242)
    wrist = point(c, fore, 111, 164)
    foot = point(hock, group("Paw" + k), 23, 349)
    hipjoint = point(hip, group("Thigh" + k), 42, 299)

    def tween(o, p, t):
        return o[0].lerp(p[0], t), blend(o[1], p[1], t), o[2].lerp(p[2], t)

    def straight(o, p):
        return lambda t: tween(o, p, t)

    def ray(i, t):
        origin = wrist if i < 3 else elbow
        bend = [
            (0.014, -0.079, 0.152),
            (0.059, -0.057, 0.108),
            (0.102, 0.013, 0.039),
            (0.069, 0.063, 0.061),
        ][i]
        xy = [(289, 184), (274, 267), (185, 323), (46, 433)][i]
        p = origin[0].lerp(tips[i], t) + V((s * bend[0], bend[1], bend[2])) * sin(
            pi * t
        )
        w = mix(f"Ray.{i}" + k, f"Point.{i}" + k, ease((t - 0.359) / 0.332))
        tex = origin[2].lerp(V((303 + s * xy[0], xy[1])), t)
        tex += V((s * [2, 17, 20, 14][i], [-26, -17, -7, -6][i])) * sin(pi * t)
        return p, w, tex

    def panel(left, right, bow, uvbow, wrinkle, rows=23, cols=21):
        def sail(t, v):
            l = left(t)
            r = right(t)
            p, weight, xy = tween(l, r, v)
            # soft posterior scallop and two ripples in the slack span
            a = sin(pi * v)
            p += V((bow[0] * s, bow[1], bow[2])) * (a**0.627) * t**3
            xy += V((uvbow[0] * s, uvbow[1])) * (a**0.627) * t**3
            amp = (
                sin(pi * t)
                * a
                * (wrinkle + 0.012 * sin(8 * pi * v + 3 * t) + 0.004 * sin(24 * pi * v))
            )
            p += V((0, -0.72, 1)) * amp
            return p, weight, uv(*xy)

        grid(rows, cols, sail, wing, s < 0)
        tube(lambda v: sail(1, v)[0], 0.0034, lambda v: sail(1, v)[1], shell, 26, 5)
        for i in range(13):
            v = rngf(0.061, 0.91)
            start = rngf(0.094, 0.621)
            end = rngf(0.75, 0.987)

            def vein(t):
                return sail(
                    start + (end - start) * t,
                    v + 0.041 * sin(t * 4 + i) + 0.014 * sin(t * 10),
                )

            tube(
                lambda t: vein(t)[0],
                lambda t: 0.00221 * (1 - t) + 0.00048,
                lambda t: vein(t)[1],
                ash if i % 3 else edge,
                11,
                4,
            )
        for i in range(117):
            t = rngf(0.286, 1)
            v = rngf(0.036, 0.98)
            p, w, _ = sail(t, v)
            bead(p, rngf(0.0019, 0.0079), silk if i % 11 == 0 else silver, w, 5)

    panel(
        lambda t: ray(0, t),
        lambda t: ray(1, t),
        (-0.153, -0.044, 0.016),
        (-21, 6),
        0.051,
    )
    panel(
        lambda t: ray(1, t),
        lambda t: ray(2, t),
        (-0.071, -0.063, 0.127),
        (-12, -21),
        0.074,
    )
    panel(
        lambda t: ray(2, t),
        lambda t: ray(3, t),
        (-0.065, -0.118, 0.178),
        (-11, -41),
        0.089,
    )
    panel(
        lambda t: ray(3, t),
        straight(elbow, foot),
        (0.005, -0.074, 0.083),
        (2, -13),
        0.052,
    )
    panel(straight(elbow, foot), straight(shoulder, hipjoint), (0, 0, 0), (0, 0), 0.043)
    panel(
        straight(shoulder, wrist),
        straight(shoulder, elbow),
        (0, 0, 0),
        (0, 0),
        -0.024,
        12,
        12,
    )
    for i in range(4):

        def rod(t):
            return ray(i, t)[0]

        def jointweight(t):
            return ray(i, t)[1]

        tube(rod, lambda t: 0.021 * (1 - t) ** 0.81 + 0.0021, jointweight, shell, 23, 9)
        tube(
            lambda t: rod(t) - Y * (0.016 * (1 - t)),
            lambda t: 0.007 * (1 - t) + 0.001,
            jointweight,
            edge,
            18,
            6,
        )
        bead(rod(0.526), 0.014, hoof, jointweight(0.526))
    for p, q, w, r in [(a, b, upper, 0.056), (b, c, fore, 0.044)]:
        line(p, q, lambda t: r * (1 - 0.329 * t), w, shell, 13, 11)
        bead(q, 0.043, shell, w, 14)
        for d in (-1, 1):
            line(
                p - Z * 0.014 * d - Y * 0.043,
                q - Y * 0.028,
                lambda t: 0.015 - 0.009 * t,
                w,
                nose,
                5,
                6,
            )
    for j in range(2):
        line(
            c,
            c + V((s * (0.153 - 0.047 * j), -0.069, 0.107 - 0.033 * j)),
            lambda t: 0.021 * (1 - t) ** 1.4 + 0.00037,
            fore,
            trim if j else edge,
            11,
            7,
            Z * 0.016,
        )
    # tail web ties into heels, leaving individual grasping toes free
    for p, q, w, r in [
        (hip, knee, group("Thigh" + k), 0.052),
        (knee, hock, group("Shank" + k), 0.033),
    ]:
        line(p, q, lambda t: r * (1 - 0.374 * t), w, shell, 9, 10)
        bead(q, r * 0.744, shell, w, 11)

    def rudder(t, v):
        l = mix("Root", "Tail", t)
        r = mix("Thigh" + k, "Shank" + k, t)
        p = rump.lerp(tail, t).lerp(hip.lerp(hock, t), v)
        return (
            p + Z * sin(pi * v) * 0.023,
            blend(l, r, v),
            uv(299 + s * 22 * v, 283 + 47 * t),
        )

    grid(10, 11, rudder, back, s > 0)
    for j in range(4):
        p = hock + X * (j - 1.5) * 0.009
        q = p + V(((j - 1.5) * 0.028, -0.027, 0.012 * abs(j - 1.5) - 0.086))
        w = group("Paw" + k)
        line(p, q, lambda t: 0.013 - 0.004 * t, w, shell, 5, 7, Y * 0.011)
        line(
            q,
            q - Y * 0.042 - Z * 0.029,
            lambda t: 0.011 * (1 - t) + 0.00027,
            w,
            edge,
            8,
            6,
            -Z * 0.016,
        )
line(rump, tail, lambda t: 0.046 * (1 - t) + 0.007, group("Tail"), shell, 14, 8)
# Fur follows the shoulder blades, breaks over the breast and converges
# in a raised tail ridge. Alternate dark undercoat and brindled guard tufts.
axis = (neck - rump).normalized()
normal = axis.cross(X)


def coat(t, a):
    p = rump.lerp(neck, t) + axis * (0.153 * (2 * t - 1))
    bulge = (0.513 + 0.381 * t + 0.138 * sin(2 * pi * t)) * (
        max(0, sin(pi * t)) ** 0.481
    )
    return p + (X * sin(a) * 0.294 + normal * cos(a) * 0.321) * bulge


def under(t, u):
    return coat(t, u * tau), body, uv(304 + 41 * sin(tau * u), 335 - 151 * t)


grid(28, 27, under, back, True)
for i in range(1691):
    t = rngf(0.089, 0.966)
    a = tau * rng.random()
    n = normal * cos(a) + X * sin(a)
    side = normal * sin(a) - X * cos(a)
    p = coat(t, a)
    length = rngf(0.05, 0.191) * (0.711 + 0.371 * t)
    d = (
        (-axis * (0.651 + t * 0.217) + n * rngf(0.203, 0.572))
        + side * (0.201 * sin(7 * a + 5 * t) + rngf(-0.166, 0.166))
    ) * length
    r = rngf(0.007, 0.023)
    shade = rng.choice(
        [hoof, shell, shell, ash, ash, flake, edge]
        if t < 0.731
        else [ash, shell, flake, ash, flake]
    )
    bristle(p - n * 0.012, d, r, body, shade, n * r * 0.687)
    if i % 3 == 0:
        bristle(
            p,
            d * 1.24 + side * 0.019,
            r * 0.324,
            body,
            flake if i % 2 else ash,
            n * r * 0.653,
        )
# Face, lips, nose leather and a hinged lower jaw.
oval(head, X * 0.182, Y * 0.177, Z * 0.174, back, skull, 34, 24, uv(298, 157))
oval(
    head + V((0, -0.128, -0.032)), X * 0.119, Y * 0.097, Z * 0.061, shell, skull, 27, 14
)
oval(
    head + V((0, -0.207, -0.019)), X * 0.067, Y * 0.042, Z * 0.037, nose, skull, 19, 12
)
oval(
    hinge - Y * 0.061 - Z * 0.059, X * 0.071, Y * 0.046, Z * 0.059, dark, skull, 22, 15
)
oval(hinge - Y * 0.068 - Z * 0.109, X * 0.073, Y * 0.071, Z * 0.026, shell, jaw, 20, 11)
oval(hinge - Y * 0.094 - Z * 0.095, X * 0.045, Y * 0.043, Z * 0.016, pink, jaw, 19, 11)
for s in sides:
    k = f".{s}"
    p = head + V((s * 0.032, -0.239, -0.009))
    oval(p, X * 0.014, Y * 0.018, Z * 0.009, dark, skull, 13, 9)
    for i in range(2):
        line(
            p - X * s * 0.019,
            p + X * 0.021 * s,
            0.0035,
            skull,
            edge if i else nose,
            9,
            5,
            Z * (0.014 - 0.023 * i),
        )
    eye = head + V((s * 0.098, -0.128, 0.022))
    d = V((s * 0.471, -0.873, 0.187)).normalized()
    bead(eye, 0.047, nose, skull, 19)
    bead(eye + d * 0.008, 0.043, gloss, skull, 23)
    bead(eye + d * 0.019, 0.033, band, skull, 19)
    bead(eye + d * 0.026, 0.027, gloss, skull, 21)
    bead(eye + d * 0.051 + Z * 0.011 - X * 0.008, 0.0069, white, skull)
    bead(eye + d * 0.05 + Z * 0.017 + X * 0.005, 0.0027, white, skull)
    # A rolled orbital margin meets the brow and tucks into the cheek.
    outward = V((s * 0.88, 0.47, 0)).normalized()
    vertical = (outward.cross(d) * -s).normalized()
    for side in (-1, 1):

        def orbit(t):
            a = pi * t
            return (
                eye
                + d * (0.016 + 0.015 * sin(a))
                + outward * (0.045 * cos(a))
                + vertical * (side * 0.032 * sin(a) + 0.006 * cos(a))
            )

        tube(
            orbit,
            lambda t: 0.007 + 0.005 * sin(pi * t),
            skull,
            edge if side > 0 else nose,
            22,
            7,
        )
        tube(
            lambda t: orbit(t) + d * 0.007 - vertical * (side * 0.004),
            0.0035,
            skull,
            dark,
            22,
            5,
        )
    brow = eye + Z * 0.036
    line(
        brow - X * s * 0.043,
        brow + X * s * 0.056 + Z * 0.027,
        lambda t: 0.013 - 0.008 * t,
        skull,
        edge,
        9,
        6,
        Z * 0.011 - Y * 0.008,
    )
    p = head + V((s * 0.066, -0.157, -0.041))
    oval(p, X * 0.049, Y * 0.059, Z * 0.036, shell, skull, 18, 12)
    for j in range(9):
        q = p + V((s * 0.037, rngf(-0.031, 0.006), rngf(-0.017, 0.019)))
        bristle(
            q,
            V((s * rngf(0.073, 0.139), rngf(-0.081, -0.031), rngf(-0.022, 0.016))),
            0.00183,
            skull,
            flake,
            Z * 0.008,
        )
    for lower in [False, True]:

        def lip(t):
            return hinge + V(
                (
                    s * (0.071 * sin(pi * t * 0.586)),
                    -0.161 + 0.109 * t**1.77 + 0.023 * lower,
                    -0.013 - 0.106 * lower + (0.052 if lower else -0.034) * t**1.72,
                )
            )

        tube(lip, 0.008, jaw if lower else skull, nose, 14, 7)
        for j in range(6):
            p = lip(j * 0.126)
            r = 0.011 if j == 3 else 0.0056
            line(
                p,
                p + V((-s * r, -0.004, r * (2.126 if lower else -4.117))),
                lambda t: r * (1 - t) ** 1.4 + 0.00021,
                jaw if lower else skull,
                trim,
                8,
                6,
                -Y * 0.004,
            )

    def cheek(t, v):
        a = hinge + V((s * 0.069, -0.061, -0.043))
        b = hinge + V((s * 0.062, -0.048, -0.105))
        return (
            a.lerp(b, t) + V((-s * 0.036 * v, 0.053 * v, 0)),
            mix("Head", "Jaw", t),
            (t, v),
        )

    grid(4, 5, cheek, dark)

    def gum(t, v):
        p = hinge + V((s * (0.06 - 0.018 * t), -0.063 - 0.061 * v, -0.033 - 0.069 * t))
        p.x += s * 0.013 * sin(pi * t)
        return p, mix("Head", "Jaw", t), (t, v)

    grid(5, 4, gum, dark, s < 0)
    for j in range(21):
        a = head + V((s * rngf(0.033, 0.083), rngf(-0.157, -0.129), rngf(0.043, 0.089)))
        bristle(
            a,
            V((s * 0.064, 0.032, 0.041)),
            rngf(0.005, 0.011),
            skull,
            rng.choice([shell, ash, flake]),
            -Y * 0.009,
        )
    for i in range(289):
        a = rngf(0.102, 2.946)
        b = rngf(-0.732, 1.51)
        n = V((s * cos(b) * sin(a), -cos(a) * cos(b), sin(b)))
        if a < 0.985 and b < 0.303:
            continue
        d = (
            V((s * rngf(0.017, 0.069), 0.047, 0.031 if b > 0.346 else -0.051))
            + n * 0.012
        )
        bristle(
            head + n * 0.164,
            d * rngf(0.489, 1.093),
            rngf(0.005, 0.018),
            skull,
            rng.choice([shell, ash, ash, flake, edge]),
            n * 0.009,
        )
    # Deep flaring shell and rolled inner helix. A second lip defines the
    # bell mouth, with the tragus silhouetted over the opening.
    root = ears[s]

    def pinna(t, v):
        x = v * 2 - 1
        width = smooth([0.037, 0.154, 0.218, 0.161, 0.104, 0.048, 0.003], 6 * t)
        centerline = 0.063 * sin(pi * t) + 0.291 * t**1.42
        dy = 0.079 * (1 - x * x) * sin(pi * t) - 0.026 * sin(t * 12)
        return root + V(
            (
                s * (centerline + x * width),
                0.037 * t + dy - 0.051,
                0.536 * t + x * 0.026 * (1 - t) ** 0.634,
            )
        )

    def ew(t):
        return mix("Ear" + k, "Tip" + k, ease((t - 0.313) / 0.431))

    def earface(t, v):
        p = pinna(t, v)
        return (
            p,
            ew(t),
            uv(
                349 - 27 * t + (v - 0.5) * 64 * sin(t * pi) ** 0.544,
                240 - 108 * t - 13 * v,
            ),
        )

    grid(27, 18, earface, front, s < 0)
    for v in (0, 1):
        tube(
            lambda t: pinna(t, v),
            lambda t: 0.019 * (1 - t) ** 0.931 + 0.0018,
            ew,
            nose,
            27,
            9,
        )
        tube(
            lambda t: pinna(t, v) - Y * (0.013 * (1 - t)),
            lambda t: 0.007 * (1 - t) + 0.00083,
            ew,
            edge,
            23,
            5,
        )
    for j in range(7):

        def level(v):
            return 0.106 + j * 0.087 + 0.139 * sin(v * pi) * (1 - j * 0.077)

        tube(
            lambda v: pinna(level(v), v) - Y * 0.002,
            lambda v: 0.003 + 0.006 * (1 - j * 0.123) * sin(pi * v),
            lambda v: ew(level(v)),
            ear,
            19,
            5,
        )
    for j in range(5):
        v = 0.166 + j * 0.166
        tube(
            lambda t: pinna(t * 0.872, v) + Y * 0.001,
            lambda t: 0.0037 * (1 - t) + 0.0005,
            lambda t: ew(t * 0.872),
            edge,
            21,
            4,
        )
    trag = root - Y * 0.057
    line(
        trag,
        trag + V((s * 0.112, -0.021, 0.152)),
        lambda t: 0.046 * (1 - t) ** 0.631 + 0.0006,
        group("Ear" + k),
        ear,
        11,
        9,
        -X * s * 0.027,
    )
    # The powder catches in a short moustache, with long silver tips above
    # the cheeks. Keep its random stream independent of the flight motes.
    guard = random.Random(85 + s)
    roll = guard.uniform
    for j in range(80):
        a = roll(-0.7, 1.36)
        b = roll(-0.71, 0.55)
        normal = V((s * sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
        pad = head + V((s * 0.066, -0.157, -0.041))
        anchor = pad + V((0.047 * normal.x, 0.057 * normal.y, 0.034 * normal.z))
        shaft = V((s * roll(0.018, 0.046), -0.016 - 0.004 * a, 0.016 * b - 0.003))
        bristle(
            anchor,
            shaft,
            roll(0.0016, 0.0042),
            skull,
            guard.choice((flake, ash, ash, down, edge)),
            normal * 0.004,
        )
    for j in range(94):
        t = roll(0, 1)
        start = head + V(
            (s * (0.116 + 0.028 * t), -0.113 + 0.065 * t, roll(-0.068, -0.031))
        )
        shaft = V((s * roll(0.036, 0.104), roll(-0.008, 0.058), roll(-0.064, -0.013)))
        bristle(
            start,
            shaft,
            roll(0.003, 0.009),
            skull,
            guard.choice((flake, ash, down, edge)),
            V((s * 0.004, -0.009, 0.008)),
        )
    # Silky guard hairs grow out of the outer helix and follow both ear joints.
    for j in range(118):
        t = roll(0.062, 0.54)
        start = pinna(t, 1) - Y * 0.003
        shaft = V(
            (s * roll(0.013, 0.045) * (1 - t), roll(-0.014, 0.021), roll(0.019, 0.067))
        )
        bristle(
            start,
            shaft,
            roll(0.0014, 0.0038),
            ew(t),
            guard.choice((ash, down, flake)),
            X * s * 0.005,
        )
    for i in range(87):
        t = rngf(0.077, 0.975)
        v = rng.choice([0, 1])
        p = pinna(t, v)
        bead(p - Y * 0.01, rngf(0.0012, 0.0057), silver, ew(t), 5)
    for i in range(6):
        p = root + V((s * (0.074 + i * 0.032), 0, 0.151 + i * 0.055))
        for j in range(21):
            q = p + 0.186 * V(
                (
                    s * rngf(-0.089, 0.091) * (1 - i * 0.109),
                    rngf(-0.059, 0.017),
                    rngf(-0.042, 0.044),
                )
            )
            bead(
                q,
                rngf(0.00073, 0.00186),
                silk if j % 3 else silver,
                group(f"Drift.{i}" + k),
                5,
            )
mesh = bpy.data.meshes.new("Powdered sails")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Bell Dust Bat · Hollow Abbey", mesh)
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
actor.modifiers.new("Patagium", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=84, Move=24, Attack=72, Hit=18, Victory=72, Yield=52)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def shot(a, b, c, d):
        return beat("Attack", a / 72, b / 72, c / 72, d / 72)

    idle = name == "Idle"
    move = name == "Move"
    look = beat("Idle", 0.189, 0.369, 0.49, 0.751)
    ascent = shot(0, 17, 23, 34)
    gather = shot(4, 15, 24, 34)
    strike = shot(22, 34, 35, 55)
    dive = shot(17, 28, 31, 38)
    brake = shot(32, 39, 46, 61)
    bite = shot(12, 25, 33, 36)
    hit = beat("Hit", 0, 0.263, 0.344, 1)
    blink = beat("Hit", 0, 0.301, 0.437, 0.88)
    hang = beat("Victory", 0.07, 0.264, 0.573, 0.97)
    trill = beat("Victory", 0.13, 0.326, 0.593, 0.887)
    faint = beat("Yield", 0, 0.576)
    shut = beat("Yield", 0.421, 1)
    # Accelerated downstroke and lagging wrist. The distal membrane
    # folds back on the recovery stroke instead of mirroring the descent.
    freq = {"Idle": 6, "Move": 2, "Attack": 5, "Hit": 1, "Victory": 5, "Yield": 3}[name]
    phase = p * freq + 0.367 * sin(p * freq)
    drive = (1 - 0.836 * strike) * (1 - 0.946 * faint) * (1 - 0.442 * hit)
    stroke = sin(phase) * drive
    lag = cos(phase) * drive
    bank = (
        0.137 * move * sin(p)
        + 0.041 * idle * sin(p)
        + 0.303 * hit
        - 0.212 * hang * sin(p)
        + 0.236 * ascent
        - 0.129 * dive
        + 0.197 * shut
    )
    pitch = (
        0.137 * move
        + 0.042 * idle * sin(p)
        - 0.209 * ascent
        + 0.697 * dive
        + 0.058 * strike
        - 0.326 * brake
        - 0.218 * hit
        - 0.193 * hang
        + 0.276 * shut
    )
    yaw = (
        0.097 * idle * sin(p)
        + 0.134 * move * sin(p)
        + 0.192 * hit
        - 0.189 * ascent
        - 0.214 * hang * sin(p)
        + 0.119 * shut
    )
    spin = Q(Z, yaw) @ Q(Y, bank) @ Q(X, pitch)
    dz = (
        0.049 * stroke
        + 0.041 * idle * sin(p)
        + 0.342 * ascent
        - 0.583 * strike
        + 0.059 * brake
        - 0.137 * hit
        + 0.206 * hang
        - 0.394 * faint
        - 0.266 * shut**2
    )
    shift = V(
        (
            0.067 * idle * sin(2 * p)
            + 0.174 * move * sin(p)
            + 0.143 * hit
            - 0.163 * ascent
            - 0.176 * hang * sin(p)
            + 0.149 * shut,
            0.063 * move * cos(p)
            + 0.148 * ascent
            - 1.448 * strike
            + 0.108 * hit
            + 0.114 * hang
            + 0.117 * shut,
            dz,
        )
    )
    key("Root", spin, shift)
    key(
        "Head",
        Q(
            X,
            0.048 * lag
            - 0.127 * move
            + 0.152 * ascent
            - 0.417 * dive
            - 0.115 * strike
            + 0.176 * brake
            + 0.152 * hit
            - 0.274 * hang
            + 0.311 * shut,
        )
        @ Q(Z, 0.321 * look - 0.192 * hit - 0.237 * trill * sin(3 * p)),
    )
    key(
        "Jaw",
        Q(
            X,
            0.078
            + 0.138 * look
            + 0.064 * move
            + 0.467 * bite
            - 0.192 * shot(34, 36, 38, 46)
            + 0.173 * hit
            + 0.421 * trill
            + 0.119 * trill * sin(13 * p)
            - 0.067 * faint,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.161 * lag
            + 0.223 * move
            - 0.192 * ascent
            + 0.431 * strike
            - 0.063 * brake
            + 0.31 * hit
            - 0.176 * hang
            + 0.443 * shut,
        )
        @ Q(Z, 0.114 * idle * sin(p) + 0.192 * move * sin(p) - 0.173 * dive),
    )
    for s in sides:
        k = f".{s}"
        flap = (
            0.648 * stroke
            + 0.161 * lag
            + 0.094
            + 0.112 * move
            + 0.093 * ascent
            + 0.249 * strike
            + 0.412 * brake
            + 0.104 * hit * s
            + 0.261 * hang
            - 0.263 * faint
        )
        sweep = (
            0.122 * lag
            - 0.094 * stroke
            + 0.147 * move
            + 0.532 * strike
            - 0.274 * brake
            + 0.109 * hit
            - 0.141 * hang
            + 0.548 * shut
        )
        key(
            "Wing" + k,
            Q(Z, s * sweep)
            @ Q(Y, -s * flap)
            @ Q(X, 0.093 * lag + 0.093 * move + 0.063 * strike + 0.089 * hang),
        )
        fold = 0.189 * (drive + lag) + 0.321 * strike + 0.127 * hit + 0.341 * shut
        key(
            "Wrist" + k,
            Q(
                Y,
                s
                * (
                    0.257 * lag
                    - 0.063 * stroke
                    + 0.139 * strike
                    - 0.287 * brake
                    + 0.22 * hit * s
                    + 0.381 * shut
                ),
            )
            @ Q(Z, s * fold),
        )
        for i in range(4):
            key(
                f"Ray.{i}" + k,
                Q(
                    X,
                    -0.129 * lag
                    + 0.073 * stroke
                    - 0.092 * move
                    + 0.101 * brake
                    + 0.136 * shut,
                )
                @ Q(
                    Z,
                    s
                    * (0.105 * lag + 0.197 * strike - 0.131 * brake + 0.201 * shut)
                    * (1 - i * 0.333),
                )
                @ Q(Y, s * (0.096 * lag - 0.11 * stroke + 0.063 * hit + 0.117 * shut)),
            )
            key(
                f"Point.{i}" + k,
                Q(
                    Y,
                    s
                    * (
                        0.236 * lag
                        + 0.084 * stroke
                        - 0.22 * brake
                        + 0.161 * hit
                        + 0.187 * shut
                    ),
                )
                @ Q(
                    Z, s * (0.081 * lag + 0.117 * move + 0.182 * strike + 0.264 * shut)
                ),
            )
        key(
            "Thigh" + k,
            Q(
                X,
                0.112 * stroke
                + 0.257 * move
                - 0.123 * ascent
                + 0.576 * strike
                - 0.305 * brake
                + 0.149 * hit
                - 0.322 * hang
                - 0.142 * faint,
            )
            @ Q(Y, s * (0.082 * lag - 0.172 * brake + 0.217 * hit + 0.157 * faint)),
        )
        key(
            "Shank" + k,
            Q(
                X,
                -0.183 * lag
                - 0.157 * move
                + 0.379 * strike
                - 0.253 * hit
                + 0.251 * shut,
            ),
        )
        key(
            "Paw" + k,
            Q(
                X,
                -0.123 * lag
                + 0.387 * strike
                - 0.271 * brake
                + 0.241 * hang
                - 0.328 * shut,
            ),
        )
        twitch = (
            beat("Idle", 0.12, 0.19, 0.23, 0.32)
            if s < 0
            else beat("Idle", 0.56, 0.63, 0.69, 0.8)
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.066 * lag
                    - 0.341 * twitch
                    - 0.206 * gather
                    + 0.243 * strike
                    + 0.271 * blink
                    + 0.116 * hang
                    + 0.439 * shut
                ),
            )
            @ Q(
                X,
                -0.246 * move
                - 0.523 * strike
                + 0.078 * brake
                - 0.234 * hit
                - 0.571 * shut,
            ),
        )
        key(
            "Tip" + k,
            Q(
                X,
                -0.118 * lag
                - 0.217 * strike
                + 0.201 * brake
                + 0.141 * hit
                - 0.236 * shut,
            )
            @ Q(
                Y,
                s
                * (
                    0.172 * twitch
                    + 0.132 * gather
                    - 0.146 * dive
                    + 0.232 * hang
                    + 0.213 * shut
                ),
            ),
        )
        for i in range(6):
            signal = shot(3 + i, 11 + i, 23, 29 + i)
            gust = shot(15 + i, 26 + i, 31 + i, 44 + i)
            fleck = signal + 0.642 * gust + 0.479 * trill
            n = f"Drift.{i}" + k
            dx = (
                0.211 * gust
                - 0.127 * signal * (1 - gather)
                + 0.017 * sin(f * 0.314 + i) * fleck
            )
            key(
                n,
                Q(Y, 0.553 * i * fleck) @ Q(X, 0.147 * f * fleck),
                V(
                    (
                        dx,
                        -0.061 * signal + 0.091 * gust,
                        0.033 * signal + 0.215 * gust + 0.081 * trill,
                    )
                ),
            )
            b = rig.pose.bones[n]
            scale = 0.036 + fleck * (5.28 + 1.12 * sin(f * 1.47 + i))
            b.scale = (scale, scale, scale)
            b.keyframe_insert("scale", frame=f)


bake(rig, tuple(counts.values()), pose)
