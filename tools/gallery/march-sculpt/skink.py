"""Drywell Skink. Salt Waste | hinged frill, coursed scale armour, long curved tail."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 51878
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(642)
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


front = paint("Limestone", folder / "march-concepts/drywell_skink.webp")
rear = paint("Capstones", folder / "march-back-paintings/drywell_skink-rear.webp")
fan = rear.copy()
fan.name = "Copper sails"
for m in (front, rear, fan):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.28
    shader.inputs["Roughness"].default_value = 0.561 if m != fan else 0.726


def tex(x, y):
    return (x / 560, 1 - y / 560)


sand = material("Stone", (0.358, 0.236, 0.149))
pale = material("Chalk", (0.649, 0.508, 0.351))
shadow = material("Undercoat", (0.127, 0.073, 0.043))
bark = material("Vermilion", (0.234, 0.066, 0.024))
red = material("Dust", (0.394, 0.153, 0.064))
gilt = material("Ochre", (0.501, 0.246, 0.112))
nail = material("Hook", (0.059, 0.032, 0.021))
black = material("Pupil", (0.006, 0.003, 0.002))
iris = material("Amber iris", (0.264, 0.099, 0.023))
white = material("Reflection", (0.956, 0.901, 0.827))
lip = material("Lip", (0.067, 0.029, 0.016))
palate = material("Mouth", (0.096, 0.012, 0.011))
pink = material("Tongue", (0.269, 0.044, 0.031))
ivory = material("Ivory tooth", (0.796, 0.636, 0.43))
for m in (nail, black, iris):
    m.roughness = 0.151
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


sides = (-1, 1)
root = V((0, 0.062, 0.415))
neck = V((0, -0.283, 0.652))
head = V((0, -0.676, 1.057))
hinge = head + V((0, -0.054, -0.029))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.166
joint("Neck", neck, head)
joint("Head", head, head - Y * 0.327 + Z * 0.141, "Neck")
joint("Jaw", hinge, hinge - Y * 0.331 + Z * 0.096, "Head")
joint("Dewlap", hinge, hinge + Y * 0.101 - Z * 0.286, "Neck")
legs = {}
eyes = {}
for s in sides:
    k = f".{s}"
    eyes[s] = head + V((s * 0.136, -0.168, 0.098))
    joint("Eye" + k, eyes[s], eyes[s] - Y * 0.051, "Head")
    for f in sides:
        n = ("Fore" if f < 0 else "Hind") + k
        if f < 0:
            a, b, h = (
                V((s * 0.154, -0.284, 0.537)),
                V((s * 0.417, -0.217, 0.321)),
                V((s * 0.369, -0.501, 0.074)),
            )
        else:
            a, b, h = (
                V((s * 0.194, 0.338, 0.279)),
                V((s * 0.441, 0.129, 0.298)),
                V((s * 0.487, 0.536, 0.069)),
            )
        joint(n, a, b)
        joint(n + ".Lower", b, h, n)
        joint(n + ".Foot", h, h - Y * 0.157 - Z * 0.044, n + ".Lower")
        legs[n] = (a, b, h, s, f)
# Cross sections run from the muzzle base to the long return of the tail.
spine = [
    head,
    V((0, -0.479, 0.887)),
    neck,
    V((0, -0.11, 0.484)),
    V((0, 0.174, 0.359)),
    V((0, 0.411, 0.294)),
    V((0.021, 0.631, 0.274)),
    V((0.144, 0.917, 0.225)),
    V((0.414, 1.13, 0.183)),
    V((0.687, 1.16, 0.149)),
    V((0.897, 1.041, 0.118)),
    V((1.016, 0.843, 0.089)),
    V((1.021, 0.616, 0.064)),
    V((0.94, 0.419, 0.051)),
    V((0.813, 0.201, 0.067)),
]
widths = [
    0.146,
    0.167,
    0.205,
    0.229,
    0.247,
    0.229,
    0.166,
    0.139,
    0.119,
    0.094,
    0.071,
    0.053,
    0.037,
    0.021,
    0.002,
]


def center(t):
    return smooth(spine, t)


def tag(i):
    return "Tail" if i == 0 else f"Tail.{i}"


for i in range(18):
    joint(
        tag(i),
        center(5 + i * 0.5),
        center(5 + (i + 1) * 0.5),
        "Root" if i == 0 else tag(i - 1),
    )
fanpivot = head + V((0, 0.117, -0.031))
rays = {}
for s in sides:
    for i in range(11):
        theta = 0.047 + i * 0.272
        radial = V((s * sin(theta), 0.071 * cos(theta), cos(theta))).normalized()
        rootpoint = fanpivot + radial * 0.143
        length = smooth(
            [
                0.432,
                0.511,
                0.549,
                0.602,
                0.607,
                0.613,
                0.59,
                0.567,
                0.534,
                0.486,
                0.366,
            ],
            i,
        )
        end = rootpoint + V(
            (radial.x * length, 0.127 + 0.143 * cos(theta), radial.z * length * 0.692)
        )
        # High folded dorsal ribs overlap the lower scallops.
        end.z += (0.091, 0.076, 0.031)[i] * (1 + s * 0.096) if i < 3 else 0
        label = f"Frill.{i}.{s}"
        joint(label, rootpoint, end, "Neck")
        rays[label] = (rootpoint, end, radial, s, i)
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


def bead(p, r, m, w, n=8):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def line(p, q, r, w, m, steps=1, l=5, arc=Z * 0):
    tube(lambda t: p.lerp(q, t) + arc * sin(pi * t), r, w, m, steps, l)


def bristle(p, d, r, w, m, curve=-Z * 0.006):
    line(p, p + d, lambda t: r * (1 - t) ** 1.58 + 0.00009, w, m, 3, 4, curve)


def hoop(p, d, r, t, w, m):
    a = d.orthogonal().normalized()
    b = d.normalized().cross(a)
    tube(lambda u: p + r * (a * cos(tau * u) + b * sin(tau * u)), t, w, m, 17, 6)


body = group("Root")
skull = group("Head")
jaw = group("Jaw")


def tendon(t):
    if t < 0.624:
        return mix("Head", "Neck", ease((t + 0.147) / 0.771))
    if t < 2.407:
        return mix("Neck", "Root", ease((t - 1.61) / 0.797))
    if t < 5.181:
        return mix("Root", "Tail", ease((t - 4.753) / 0.428))
    pos = min(17, (t - 5) * 2)
    j = int(pos)
    return (
        group(tag(17))
        if j >= 17
        else mix(tag(j), tag(j + 1), ease((pos - j - 0.618) / 0.382))
    )


def trunk(t, u, h=0):
    p = center(t)
    d = (center(t + 0.0001) - center(t - 0.0001)).normalized()
    x = d.cross(Z).normalized()
    n = x.cross(d)
    radius = smooth(widths, t)
    ratio = 1.152 - 0.288 * ease((t - 1) / 3) + 0.113 * ease((t - 5) / 2)
    return p + ((radius + h) * sin(u)) * x + ((radius * ratio + h) * cos(u)) * n


grid(
    159, 28, lambda t, v: (trunk(t * 14, tau * v), tendon(t * 14), (v, t)), shadow, True
)
# Broad dorsal keystones narrow to small shingles on the flanks. Pitched
# relief at each trailing point follows the body's taper around the bend.
for i in range(65):
    t = smooth(
        [0.133, 2.748, 5.683, 8.016, 10.25, 12.006, 13.112, 13.771, 13.914], 8 * i / 65
    )
    step = (
        smooth(
            [0.133, 2.748, 5.683, 8.016, 10.25, 12.006, 13.112, 13.771, 13.914],
            8 * (i + 1) / 65,
        )
        - t
    )
    r = smooth(widths, t)
    count = 16 if t < 9.99 else 12
    for j in range(count):
        a = tau * (j + 0.5 * (i % 2)) / count
        ridge = ease((cos(a) - 0.647) / 0.317)
        x0 = rngf(221, 247) if t > 5 else rngf(276, 322)
        y0 = rngf(295, 341) if t > 5 else rngf(229, 266)
        phase = rngf(-0.052, 0.052)

        def tile(u, v):
            w = 2 * v - 1
            z = min(
                14,
                t
                + step
                * (
                    u * (1.438 + 0.119 * ridge)
                    - 0.528
                    - (0.224 + 0.296 * ridge) * u**4 * abs(w)
                ),
            )
            angle = a + phase * u + 4.04 * w / count * (1 - 0.166 * cos(pi * u))
            h = r * (
                0.026
                + 0.054 * u
                + (0.033 + 0.104 * ridge) * (1 - abs(w)) * (0.5 + 0.5 * u)
            )
            return trunk(z, angle, h), tendon(z), tex(x0 + w * 8, y0 + 11 * u)

        grid(5, 4, tile, rear)
        if r > 0.029:

            def returned(u, v):
                p, w, uv = tile(1, v)
                inward = (center(t) - p).normalized()
                return p + inward * r * u * 0.186, w, uv

            grid(1, 4, returned, sand)
            if ridge > 0.361:
                for edge in (0, 1):

                    def flank(u, v):
                        p, w, uv = tile(u, edge)
                        return p + (center(t) - p).normalized() * r * 0.103 * v, w, uv

                    grid(4, 1, flank, sand, edge == 0)
        if r > 0.037:
            tube(
                lambda v: tile(1, v)[0],
                r * 0.0117,
                lambda v: tile(1, v)[1],
                pale if j % 2 else sand,
                4,
                3,
            )
        if ridge > 0.536:
            tube(
                lambda u: tile(u, 0.5)[0],
                lambda u: r * (0.029 - 0.018 * u),
                lambda u: tile(u, 0.5)[1],
                pale,
                6,
                4,
            )
# Fan with alternating creases, a damaged trailing edge, two stress veins
# per bay, and a scatter of crusted deposits along each mobile rib.
for s in sides:
    for j in range(11):
        label = f"Frill.{j}.{s}"
        a, b, d, _, _ = rays[label]
        w = group(label)

        def spar(t):
            return a.lerp(b, t) + Y * 0.039 * sin(pi * t)

        tube(spar, lambda t: 0.023 - 0.019 * t, w, bark, 19, 9)
        tube(
            lambda t: spar(t) - Y * 0.014 * (1 - 0.66 * t),
            lambda t: 0.009 - 0.006 * t,
            w,
            gilt,
            17,
            6,
        )
        line(
            b,
            b + (b - a).normalized() * 0.043,
            lambda t: 0.009 * (1 - t) + 0.0002,
            w,
            pale,
            4,
            6,
        )
        for m in range(8):
            t = m * 0.108 + 0.149
            bead(spar(t) - Y * 0.012, 0.008, pale, w, 6)
        if j == 10:
            continue
        right = f"Frill.{j+1}.{s}"
        c, e, _, _, _ = rays[right]
        breaks = [0] + [rngf(-0.049, 0.029) for z in range(19)] + [0]
        for i in range(2):
            p = rng.randint(3, 17)
            breaks[p] -= rngf(0.044, 0.098)

        torn = j == (7 if s > 0 else 8)
        if torn:
            breaks[8:13] = [-0.031, -0.048, -0.404, -0.121, 0.011]

        def surface(t, v):
            z = t + t**4 * (smooth(breaks, 20 * v) - 0.099 * sin(pi * v) ** 0.734)
            q = spar(z).lerp(c.lerp(e, z) + Y * 0.039 * sin(pi * z), v)
            if torn:
                q.y += 0.047 * t**3 * sin(2 * pi * v)
            fold = sin(pi * v)
            q.y += (
                fold
                * (0.047 + 0.011 * sin(7 * v + 0.74 * j) + 0.007 * sin(21 * v + 8 * t))
                * (0.463 + t)
            )
            theta = 0.047 + (j + v) * 0.272
            return (
                q,
                mix(label, right, v),
                tex(
                    339 + sin(theta) * s * (21 + z * 117),
                    117 - cos(theta) * (23 + z * 72),
                ),
            )

        grid(15, 60 if torn else 20, surface, fan, s > 0)
        tube(
            lambda v: surface(1, v)[0],
            0.004,
            lambda v: surface(1, v)[1],
            red,
            60 if torn else 22,
            4,
        )
        for m in range(4):
            v = 0.136 + 0.228 * m

            def vein(t):
                u = t * 0.801 + 0.12
                return surface(u, v + 0.036 * sin(t * 11 + j))

            tube(
                lambda t: vein(t)[0],
                lambda t: 0.0037 - 0.0024 * t,
                lambda t: vein(t)[1],
                gilt if m % 3 == 0 else red,
                13,
                4,
            )
        for m in range(21):
            t = rngf(0.229, 0.99)
            v = rng.random()
            p, w0, _ = surface(t, v)
            bead(p, rngf(0.0021, 0.007), rng.choice([sand, pale, bark]), w0, 5)
        for m in range(4):
            v = rngf(0.143, 0.826)
            p, w0, _ = surface(1, v)
            bristle(p, d * rngf(0.018, 0.044), 0.005, w0, gilt)
# Sprawling limbs with scaled knuckles and five independently curved toes
# on each pad. The sole under the penultimate joint bears the load.
for n, (a, b, h, s, end) in legs.items():
    for j, (p, q, r0, r1) in enumerate(
        [(a, b, 0.111 if end < 0 else 0.147, 0.076), (b, h, 0.081, 0.047)]
    ):
        w = group(n if j == 0 else n + ".Lower")
        d = (q - p).normalized()
        x = d.cross(Y).normalized()
        y = d.cross(x)

        def limb(u, v, relief=0):
            r = r0 * (1 - u) + r1 * u + sin(pi * u) * (0.016 - j * 0.009) + relief
            return p.lerp(q, u) + r * (x * cos(v) + y * sin(v))

        grid(16, 18, lambda t, v: (limb(t, v * tau), w, (v, t)), shadow)
        for c, r in ((p, r0), (q, r1)):
            oval(c, X * r, Y * r, Z * r, front, w, 13, 9, tex(217, 301))
        for i in range(7 if not j else 9):
            count = 10 if i < 4 else 8
            for z in range(count):

                def scale(t, v):
                    u = (i + t * 1.151 - 0.093) / (9 if j else 7)
                    a = tau * (z + 0.5 * (i % 2) + (v - 0.5) * 1.078) / count
                    r = 0.0031 + 0.0061 * sin(pi * v) * sin(pi * t)
                    return (
                        limb(u, a, r),
                        w,
                        tex(216 + 13 * sin(a) + 6 * v, 289 + 27 * u + 6 * t),
                    )

                grid(3, 4, scale, front)
    w = group(n + ".Foot")
    oval(
        h - Z * 0.021 - Y * 0.021,
        X * 0.079,
        Y * 0.104,
        Z * 0.041,
        front,
        w,
        16,
        9,
        tex(224, 302),
    )
    for i in range(5):
        a = (-0.511 + 0.339 * i) if end < 0 else (-0.331 + 0.357 * i)
        d = V((s * sin(a), -cos(a), 0))
        p = h + X * s * (i - 2) * 0.021 - Y * 0.056 - Z * 0.026
        q = p + d * (0.093 + 0.034 * (2 - abs(i - 2)))
        q.z = 0.0163
        line(p, q, lambda t: 0.022 - 0.008 * t, w, sand, 7, 8, Z * 0.017)
        for m in range(4):
            f = m / 4
            bead(
                p.lerp(q, f) + Z * (0.016 * sin(pi * f)),
                0.0225 - 0.006 * f,
                pale if m == 1 else sand,
                w,
                9,
            )
        oval(q, X * 0.017, Y * 0.021, Z * 0.016, front, w, 11, 8, tex(201, 285))
        tube(
            lambda t: q + d * 0.068 * t + Z * (0.037 * sin(pi * t) - 0.0142 * t),
            lambda t: 0.012 * (1 - t) ** 0.821 + 0.00041,
            w,
            nail,
            10,
            7,
        )
# Upturned head. A folded throat pouch hangs between the jaw and frill.
sections = [
    (0.081, 0.034, 0.12, 0.147),
    (0.001, 0.037, 0.178, 0.149),
    (-0.107, 0.066, 0.172, 0.131),
    (-0.193, 0.108, 0.141, 0.104),
    (-0.283, 0.139, 0.103, 0.077),
    (-0.361, 0.154, 0.083, 0.061),
    (-0.403, 0.161, 0.058, 0.046),
    (-0.418, 0.159, 0.013, 0.014),
]


def skullpoint(t, v):
    y, z, r, h = [smooth([p[i] for p in sections], t * 7) for i in range(4)]
    p = V((r * sin(v), y, z + h * cos(v)))
    p.z = max(p.z, -0.064 - 0.48 * y)
    return head + p


def seam(t, s):
    p = skullpoint(t, 1.397 * s)
    p.z = head.z - 0.064 - 0.48 * (p.y - head.y)
    return p


grid(
    43,
    32,
    lambda t, v: (
        skullpoint(t, v * tau),
        skull,
        tex(174 - 81 * t, 117 - 44 * t - 6 * cos(tau * v)),
    ),
    front,
    True,
)


def mandible(t, v):
    q = seam(t * 0.851 + 0.091, 1)
    a = tau * v
    p = q + V((0, 0.011, -0.038 + 0.034 * cos(a)))
    p.x = q.x * 0.931 * sin(a)
    return p, jaw, tex(169 - 71 * t, 123 - 34 * t + 7 * cos(a))


grid(37, 26, mandible, front, True)
# Close the upturned muzzle at both ends, including the exposed chin.
for edge in (0, 1):

    def cap(t, v):
        p = mandible(edge, v)[0]
        center = (mandible(edge, 0)[0] + mandible(edge, 0.5)[0]) * 0.5
        return (
            center.lerp(p, t) + Y * 0.008 * (1 - t) * (1 - 2 * edge),
            jaw,
            tex(161 - edge * 57 + t * 11, 109 - edge * 19 + 8 * v),
        )

    grid(4, 23, cap, front, edge == 1)
oval(
    head + V((0, -0.411, 0.159)),
    X * 0.034,
    Y * 0.011,
    Z * 0.022,
    front,
    skull,
    19,
    11,
    tex(110, 85),
)
oval(
    head + V((0, 0.038, 0.036)),
    X * 0.158,
    Y * 0.122,
    Z * 0.154,
    front,
    skull,
    19,
    11,
    tex(159, 99),
)

oval(
    head + V((0, -0.347, 0.076)),
    X * 0.079,
    Y * 0.061,
    Z * 0.031,
    front,
    jaw,
    17,
    10,
    tex(134, 94),
)


def floor(t, v):
    q = seam(0.08 + t * 0.876, 1)
    q.x *= 2 * v - 1
    return q - Z * 0.004, skull, (v, t)


grid(34, 14, floor, palate)
oval(
    head + V((0, -0.262, 0.054)),
    X * 0.059,
    Y * 0.089 + Z * (-0.043),
    Z * 0.012,
    pink,
    jaw,
    19,
    9,
)
for i in range(13):
    u = 0.101 + i * 0.067
    for j in range(12):
        a = (j - 5.5 + 0.471 * (i % 2)) * 0.256
        p = skullpoint(u, a)
        if abs(p.y - head.y + 0.168) < 0.069 and abs(p.z - head.z - 0.098) < 0.054:
            continue

        def plate(t, v):
            q = skullpoint(u + 0.081 * (t - 0.5), a + (v - 0.5) * 0.303)
            n = V((sin(a), 0.291 * cos(a), cos(a)))
            return (
                q + n * (0.002 + 0.006 * sin(pi * t) * sin(pi * v)),
                skull,
                tex(158 - 59 * u + 7 * v, 109 - 37 * u + 7 * t),
            )

        grid(4, 4, plate, front, True)
for s in sides:
    k = f".{s}"

    def furl(t, v):
        a = seam(0.082 + 0.232 * t, s)
        return a - X * s * 0.026 - Z * 0.039 * v, mix("Head", "Jaw", v), (t, v)

    grid(9, 6, furl, palate)
    tube(lambda t: seam(0.157 + 0.776 * t, s), 0.0058, skull, lip, 27, 6)
    tube(lambda t: mandible(t, 0.246 * s)[0] + Z * 0.019, 0.005, jaw, sand, 24, 6)
    for j in range(13):
        t = 0.212 + 0.052 * j
        p = seam(t, s)
        oval(
            p + Z * 0.017,
            X * 0.009,
            Y * 0.024 + Z * (-0.011),
            Z * 0.014,
            front,
            skull,
            10,
            6,
            tex(129 - j, 97),
        )
        q = p - X * s * 0.017
        bristle(q, -Z * 0.028 - Y * 0.003, 0.0061, skull, ivory)
    begin = len(verts)
    # Bronzed orbital plates and round, deep-set eyes.
    w = group("Eye" + k)
    p = eyes[s]
    d = V((s * 0.902, -0.397, 0.144)).normalized()
    x = Z.cross(d).normalized()
    y = d.cross(x)
    oval(p, x * 0.059, y * 0.049, d * 0.033, lip, skull, 18, 12)
    bead(p + d * 0.016, 0.039, iris, w, 21)
    oval(p + d * 0.049, x * 0.023, y * 0.028, d * 0.011, black, w, 21, 15)
    for j in range(19):
        a = tau * j / 19
        r = x * cos(a) + y * sin(a)
        line(
            p + d * 0.049 + r * 0.021,
            p + d * 0.035 + r * 0.033,
            0.00097,
            w,
            gilt,
            4,
            4,
            d * 0.002,
        )
    for j in (1, -1):

        def lid(t):
            return (
                p
                + x * cos(t * pi) * 0.053
                + y * (0.036 * j * sin(pi * t) + s * 0.006 * cos(pi * t))
                + d * (0.019 + 0.013 * sin(pi * t))
            )

        tube(lid, 0.0069, skull, lip, 19, 6)
        tube(lambda t: lid(t) + y * 0.014 * j, 0.0119, skull, sand, 19, 6)
        if j == 1:
            tube(
                lambda t: lid(t) + y * 0.031 - d * 0.009,
                lambda t: 0.014 + 0.011 * sin(pi * t),
                skull,
                pale,
                19,
                7,
            )
    bead(p + d * 0.058 + y * 0.011 - x * 0.008, 0.0069, white, w)
    bead(p + d * 0.057 + y * 0.015 + x * 0.005, 0.0031, white, w)
    for i in range(begin, len(verts)):
        verts[i] = p + (verts[i] - p) * 0.82
    for q, r in [
        (skullpoint(0.717, 0.973 * s), 0.016),
        (head + V((s * 0.173, -0.011, 0.023)), 0.024),
    ]:
        oval(q, x * r, y * r * 0.858, d * 0.011, lip, skull, 15, 9)
        tube(
            lambda t: q + r * (x * cos(tau * t) + y * 0.86 * sin(tau * t)) + d * 0.004,
            0.0037,
            skull,
            sand,
            17,
            5,
        )
    for j in range(3):
        q = head + V((s * (0.065 + 0.021 * j), -0.107, -0.075))
        line(
            q,
            q + V((s * 0.052, 0.167, -0.163)),
            lambda t: 0.017 * (1 - t) + 0.006,
            group("Dewlap"),
            sand,
            8,
            6,
            -Y * 0.044,
        )


def pouch(t, v):
    p = (hinge - Y * 0.081).lerp(neck, t)
    a = (2 * v - 1) * 1.739
    r = 0.147 + 0.058 * t
    p += V(
        (
            r * sin(a),
            -0.092 * cos(a) - 0.007 * cos(v * 38),
            -0.063 - 0.047 * sin(pi * t),
        )
    )
    # Follow the inner rim of the moving jaw right up to the hinge.
    m = 2 * v - 1
    rim = mandible(0.546 - 0.295 * m * m, 0.5 - 0.196 * m)[0]
    rim.z += 0.009
    blend = ease(t / 0.365)
    return (
        p.lerp(rim, 1 - blend),
        mix("Jaw", "Dewlap", blend),
        tex(140 + 19 * v, 125 + 104 * t),
    )


grid(23, 28, pouch, front, True)
for edge in (0, 1):

    def cheek(t, u):
        p, w, uv = pouch(t, edge)
        q = hinge.lerp(neck, t) + Z * 0.018
        return p.lerp(q, u), w, uv

    grid(18, 5, cheek, sand, edge == 1)

for j in range(7):
    tube(
        lambda t: pouch(t, j / 6)[0],
        lambda t: 0.005 + 0.006 * sin(t * pi),
        lambda t: pouch(t, j / 6)[1],
        sand,
        18,
        5,
    )
for i in range(8):
    for j in range(6):

        def shield(t, v):
            p, w, uv = pouch((i + t) / 8, (j + 0.018 + 0.956 * v) / 6)
            return p - Y * (0.006 + 0.011 * sin(pi * t) * sin(pi * v)), w, uv

        grid(4, 4, shield, front, True)


# The central hinge between the uppermost spars is skinned across both
# roots. It stays joined as the left and right halves chatter apart.
def bridge(t, v):
    u = t * (0.877 + 0.056 * cos(v * 2 * pi))
    l = "Frill.0.-1"
    r = "Frill.0.1"
    a, b = rays[l][:2]
    c, d = rays[r][:2]
    return (
        a.lerp(b, u).lerp(c.lerp(d, u), v) + Y * 0.039 * sin(pi * u),
        mix(l, r, v),
        tex(324 + 9 * v, 91 - 66 * u),
    )


grid(12, 7, bridge, fan)
mesh = bpy.data.meshes.new("Salt armour")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Drywell Skink · Salt Waste Frontier", mesh)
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
actor.modifiers.new("Rattle", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=88, Move=28, Attack=76, Hit=20, Victory=72, Yield=52)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    idle = name == "Idle"
    run = name == "Move"

    def cue(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    lean = cue(0, 10, 18, 29)
    buzz = cue(5, 8, 20, 25)
    openfan = cue(17, 26, 36, 53)
    dart = cue(18, 35, 39, 68)
    lunge = cue(23, 35, 36, 49)
    catch = cue(31, 36, 37, 45)
    recoil = cue(38, 45, 49, 62)
    hit = beat("Hit", 0, 0.194, 0.237, 0.764)
    wince = beat("Hit", 0.11, 0.412, 0.512, 1)
    salute = beat("Victory", 0.05, 0.264, 0.671, 0.969)
    call = beat("Victory", 0.233, 0.357, 0.536, 0.76)
    droop = beat("Yield", 0.024, 0.644)
    close = beat("Yield", 0.39, 0.98)
    watch = beat("Idle", 0.131, 0.279, 0.393, 0.621)
    breath = sin(p) * idle
    wave = sin(p) * run
    bob = sin(2 * p) * run
    shift = V(
        (
            0.019 * breath
            + 0.061 * wave
            - 0.052 * lean
            + 0.064 * hit
            + 0.023 * salute * sin(p * 3)
            - 0.047 * close,
            0.013 * breath
            + 0.097 * lean
            - 0.741 * dart
            - 0.071 * lunge
            + 0.077 * hit
            + 0.042 * salute
            + 0.021 * droop,
            0,
        )
    )
    spin = Q(
        Z, 0.141 * wave - 0.081 * lean + 0.121 * hit - 0.087 * call + 0.069 * close
    )
    key("Root", spin, shift)
    key(
        "Neck",
        Q(
            X,
            0.061 * breath
            + 0.221 * run
            + 0.09 * bob
            - 0.17 * lean
            + 0.731 * lunge
            - 0.207 * recoil
            + 0.327 * wince
            - 0.188 * salute
            + 0.396 * droop
            + 0.114 * close,
        )
        @ Q(
            Z,
            0.122 * watch
            - 0.178 * wave
            - 0.052 * buzz
            + 0.184 * hit
            - 0.24 * call
            + 0.168 * close,
        ),
    )
    key(
        "Head",
        Q(
            X,
            -0.031 * breath
            - 0.108 * run
            - 0.039 * bob
            + 0.097 * lean
            - 0.127 * openfan
            - 0.118 * lunge
            + 0.124 * catch
            + 0.186 * hit
            - 0.107 * wince
            - 0.113 * call
            + 0.21 * close,
        )
        @ Q(
            Z,
            0.223 * watch
            - 0.129 * wave
            + 0.079 * lean
            - 0.231 * hit
            + 0.117 * salute * sin(3 * p)
            - 0.341 * close,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.026
            + 0.046 * watch
            + 0.027 * run
            + 0.076 * buzz
            + 0.547 * openfan
            - 0.494 * catch
            + 0.23 * hit
            + 0.479 * call
            + 0.126 * call * sin(7 * p)
            - 0.012 * close,
        ),
    )
    key(
        "Dewlap",
        Q(
            X,
            0.087 * breath
            + 0.131 * bob
            - 0.066 * lean
            - 0.123 * openfan
            + 0.063 * catch
            + 0.121 * wince
            - 0.158 * call
            - 0.217 * droop,
        ),
    )
    for s in sides:
        key(
            f"Eye.{s}",
            Q(
                Z,
                0.151 * watch
                - 0.131 * wave
                + 0.153 * lean
                - 0.112 * openfan
                - 0.079 * hit
                + 0.157 * salute
                + 0.092 * close,
            ),
        )
    for label, (a, b, d, s, i) in rays.items():
        # A ripple crosses both fans from the throat to the upper rim.
        flutter = sin(f * 2.272 - i * 0.471 + s * 0.387) * buzz
        spread = cue(17 + 0.36 * i, 22 + 0.4 * i, 36 + i * 0.34, 49 + i * 0.517)
        fold = (
            0.686
            + 0.073 * breath
            + 0.153 * run
            + 0.071 * bob
            + 0.162 * lean
            - 0.219 * buzz
            + 0.211 * flutter
            - 0.831 * spread
            + 0.197 * recoil
            + 0.281 * wince
            - 0.634 * salute
            + 0.387 * droop
            + 0.219 * close
        )
        axis = d.cross(Y).normalized()
        key(
            label,
            Q(axis, fold * (0.743 + 0.027 * i))
            @ Q(
                d,
                0.079 * breath
                + 0.117 * wave
                + 0.073 * flutter
                - 0.196 * spread
                + 0.134 * hit
                + 0.079 * call
                - 0.117 * close,
            ),
        )
    # Tail sweeps stay horizontal. The wide tip follows the hip pulse
    # progressively later, keeping all caudal rings above the ground.
    for i in range(18):
        key(
            tag(i),
            Q(
                Z,
                0.009 * idle * sin(p - 0.341 * i)
                + 0.033 * run * sin(p - 0.412 * i)
                + 0.017 * lean
                - 0.027 * dart
                + 0.026 * recoil
                + 0.023 * hit
                + 0.014 * salute * sin(p * 2 - 0.31 * i)
                + 0.018 * close,
            ),
        )
    for n, (a, b, h, s, end) in legs.items():
        phase = p + pi * (s * end < 0)
        step = max(0, sin(phase)) ** 2 * run
        gain = lift = 0
        if name == "Attack":
            for i in range(2):
                off = 4.5 * (s * end > 0)
                take = ease((f - 17 - i * 9 - off) / 4.5)
                back = ease((f - 44 - i * 12 - (6 if off == 0 else 0)) / 6)
                gain += 0.378 * (take - back)
                lift += sin(pi * take) + sin(pi * back)
        target = h + V(
            (
                s * (0.051 * step + 0.053 * droop),
                0.144 * cos(phase) * run - gain - 0.129 * droop * end,
                0.104 * step + 0.132 * lift,
            )
        )
        hip = root + shift + spin @ (a - root)
        u = b - a
        v = h - b
        axis = target - hip
        d = axis.normalized()
        slide = d * max(0, axis.length - u.length - v.length + 0.0001)
        axis -= slide
        bias = V((s * 0.791, -end * 0.669, 0.141))
        pole = (bias - d * bias.dot(d)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        elbow = d * length + pole * max(0, u.length_squared - length**2) ** 0.5
        q = u.rotation_difference(elbow)
        lower = v.rotation_difference(axis - elbow)
        key(n, spin.inverted() @ q, spin.inverted() @ slide)
        key(n + ".Lower", q.inverted() @ lower)
        key(n + ".Foot", lower.inverted() @ Q(X, 0.23 * step + 0.141 * lift))


bake(rig, tuple(counts.values()), pose)
