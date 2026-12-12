"""Sedge Hook Heron. Run on the restored Dunmire blend at 24 fps."""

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
assert len(scan.find_armature().data.bones) == 7
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(3384)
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


F = Q(Z, 1.117) @ (-Y)
R = Q(Z, 1.117) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 660, 1 - y / 660


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Dunmire", folder / "march-concepts/sedge_hook_heron.webp")
back = paint(
    "Reverse plumage", folder / "march-back-paintings/sedge_hook_heron-rear.webp"
)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
umber = material("Burnt umber", (0.063, 0.038, 0.021))
ochre = material("Old rush", (0.224, 0.139, 0.063))
bark = material("Bark", (0.109, 0.067, 0.043))
pewter = material("Shadow feather", (0.041, 0.04, 0.046))
pearl = material("Dun", (0.321, 0.256, 0.192))
straw = material("Reed tip", (0.212, 0.178, 0.069))
olive = material("Green crest", (0.095, 0.092, 0.024))
midnight = material("Wet bill", (0.012, 0.011, 0.017))
honey = material("Lemon iris", (0.77, 0.469, 0.029))
russet = material("Amber ring", (0.486, 0.217, 0.019))
water = material("Bead", (0.522, 0.526, 0.479))
glint = material("Glint", (0.891, 0.871, 0.759))
for m in (midnight, honey, ink, water):
    m.roughness = 0.185
U = 1 / 274


def M(x, d, y):
    return P(x * U, (d - 300) * U, (586 - y) * U)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def line(points):
    return [M(*p) for p in points]


# Dimensional landmarks are referenced to the 660-pixel profile.
root = M(0, 284, 299)
breast = M(0, 303, 265)
neck = line(
    [
        (0, 342, 222),
        (0, 389, 204),
        (0, 417, 174),
        (0, 416, 143),
        (0, 394, 119),
        (0, 371, 103),
        (0, 373, 77),
        (0, 395, 60),
        (0, 421, 57),
    ]
)
N = len(neck) - 1
head = neck[-1]


def collar(i):
    return "Head" if i == N else "Neck." + str(i)


def bend(t):
    i = min(N - 1, max(0, int(t * N)))
    return mix(collar(i), collar(i + 1), t * N - i)


bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.105


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Breast", breast, neck[0], "Root")
joint("Tail", M(0, 239, 302), M(0, 118, 462), "Root")
for i, p in enumerate(neck):
    joint(collar(i), p, neck[i + 1] if i < N else M(0, 461, 67), "Root")
joint("Bill", M(0, 444, 67), M(0, 539, 115), "Head")
joint("Jaw", M(0, 441, 73), M(0, 516, 106), "Head")
joint("Crest", M(0, 405, 47), M(0, 342, 33), "Head")
joint("Crest.Tip", M(0, 342, 33), M(0, 257, 49), "Crest")
joint("Bib", M(0, 393, 196), M(0, 391, 303), "Breast")
legs = {}
for i in range(4):
    joint("Drop." + str(i), M(0, 528, 167 + i * 4), M(0, 528, 170 + i * 4), "Bill")
for s in (-1, 1):
    n = "Leg." + str(s)
    shift = 22 * s
    a, k, h, toe = line(
        [
            (31 * s, 271 + shift, 301),
            (36 * s, 258 + shift * 1.8, 412 + 5 * s),
            (43 * s, 306 + shift, 565),
            (47 * s, 372 + shift, 582),
        ]
    )
    legs[n] = (a, k, h, toe)
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, toe, n + ".Lower")
    joint("Lid." + str(s), M(16 * s, 434, 51), M(16 * s, 434, 42), "Head")
    n = "Wing." + str(s)
    joint(n, M(41 * s, 343, 193), M(66 * s, 253, 252), "Breast")
    joint(n + ".Arm", M(66 * s, 253, 252), M(61 * s, 189, 329), n)
    joint(n + ".Tip", M(61 * s, 189, 329), M(34 * s, 95, 442), n + ".Arm")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
torso = group("Breast")
skull = group("Head")


# Each vane has a raised shaft and an irregular trailing edge. Individual
# barbs separate near the point, particularly on the longest remiges.
def plume(points, axis, width, w, painted, texture, phase, edge=pewter, long=False):
    def vane(t, v):
        c = path(points, t)
        tangent = (path(points, t + 0.0001) - path(points, t - 0.0001)).normalized()
        normal = tangent.cross(axis).normalized()
        across = normal.cross(tangent)
        a = 2 * v - 1
        u = sin(pi * t)
        noise = 0.043 * sin(t * 37 + phase) + 0.053 * cos(t * 63 - phase)
        split = 0.274 * max(0, cos(37 * t + phase + 1.22 * a)) ** 9 * abs(a) ** 3 * t
        span = (
            width
            * (0.182 + 0.921 * max(0, u) ** 0.729)
            * (1 - 0.949 * t**7)
            * (1 + noise - split)
        )
        p = (
            c
            + across * (span * a)
            + normal * width * (0.181 * (1 - abs(a)) + 0.092 * a * sin(t * 9 + phase))
        )
        return p, w(t) if callable(w) else w, texture(t, v)

    n = 17 if long else 10
    grid(n, 6, vane, painted)
    tube(lambda t: vane(t, 0.514)[0], lambda t: 0.0027 * (1 - 0.819 * t), w, edge, n, 4)
    if long:
        for j in range(7):
            v = 0.967 if j % 2 else 0.031
            t = 0.287 + j * 0.083
            p = vane(t, v)[0]
            q = path(points, t + 0.1) + (p - path(points, t)) * 1.06
            tube(
                lambda u: p.lerp(q, u),
                lambda u: 0.0023 * (1 - 0.967 * u),
                w,
                edge,
                4,
                3,
            )


# Keel, back, folded haunches and a dark layered train.
along = (F + Z * 0.68).normalized()
cross = R.cross(along)
oval(
    M(0, 281, 258),
    R * 0.239,
    along * 0.49,
    cross * 0.254,
    front,
    body,
    38,
    24,
    uv(257, 299),
)
oval(
    M(0, 343, 222),
    R * 0.217,
    along * 0.305,
    cross * 0.201,
    front,
    torso,
    32,
    22,
    uv(347, 255),
)
for j in range(13):
    f = (j - 6) / 6
    pts = line(
        [
            (f * 32, 259, 274),
            (f * 45, 197, 343),
            (f * 42, 154, 404),
            (f * 26, 113 + 29 * abs(f), 489 - 48 * f * f + 12 * sin(j)),
        ]
    )
    plume(
        pts,
        R,
        0.064,
        group("Tail"),
        back,
        lambda t, v: uv(351 + 25 * f + 12 * v, 336 + 159 * t),
        j,
        pewter,
        True,
    )

for s in (-1, 1):
    n = "Wing." + str(s)
    out = R * s
    axis = (Z - F * 0.941).normalized()
    # A quilt of short scapular feathers lies over two rows of long
    # primaries. Tips and carpal joints unfurl after the shoulder.
    for row, count in enumerate((11, 12, 11, 10)):
        for i in range(count):
            t = i / (count - 1)
            start = 352 - 64 * row / 3 - 92 * t
            y = 183 + 79 * t + 6 * sin(i + row)
            end = (95 + 102 * t, 171 + 128 * t, 207 + 147 * t, 229 + 123 * t)[row]
            bottom = (406 + 52 * t, 324 + 14 * t, 289 - 49 * t, 204 - 11 * t)[
                row
            ] + 11 * cos(i * 3)
            base = 45 + 12 * sin(t * pi)
            side = 53 + 15 * sin(pi * t) + row * 4
            if row == 0:
                start = 269 - 43 * t
                y = 245 + 57 * t
                p = line(
                    [
                        (s * base, start, y),
                        (s * side, 216 - 41 * t, 289 + 62 * t),
                        (s * (side - 6), end + 46, bottom - 66),
                        (s * (31 + 34 * t), end, bottom),
                    ]
                )

                def w(u):
                    return mix(n + ".Arm", n + ".Tip", ease((u - 0.137) * 1.874))

                mat = back
                tex = lambda u, v: uv(314 + 63 * t + 11 * v, 307 + 138 * u)
                seam = pewter
            else:
                p = line(
                    [
                        (s * base, start, y),
                        (s * side, start - 53, y + 29),
                        (s * (side + 7), end + 17, bottom - 24),
                        (s * (side - 5), end, bottom),
                    ]
                )
                if row == 1:

                    def w(u):
                        return mix(n, n + ".Arm", ease((u - 0.203) * 1.231))

                else:
                    w = group(n)
                mat = front
                tex = lambda u, v: uv(
                    (159, 220, 287, 299)[row] + 34 * t + 18 * v,
                    (264, 210, 203, 159)[row] + (130, 81, 59, 34)[row] * u,
                )
                seam = olive if row == 1 else pewter if row == 2 else bark
            plume(
                p,
                axis,
                0.059 if row < 2 else 0.048,
                w,
                mat,
                tex,
                i * 0.821 + row,
                seam,
                row < 2,
            )
    for j in range(14):
        f = j / 13
        pts = line(
            [
                (s * (42 + 11 * f), 354 - 73 * f, 179 + 15 * f),
                (s * (53 + 15 * f), 321 - 67 * f, 165 + 34 * f),
                (s * (75 + 3 * f), 279 - 76 * f, 192 + 42 * f),
                (s * (65 + 6 * f), 253 - 63 * f, 216 + 49 * f),
            ]
        )
        plume(
            pts,
            Z - F,
            0.044,
            group(n),
            front,
            lambda t, v: uv(321 + 18 * v - 47 * t, 165 + 18 * f + 21 * t),
            j,
            bark if j % 3 else pearl,
        )
    # Overlapping sedge-green coverts along both sides of the spine.
    for i in range(8):
        f = i / 7
        pts = line(
            [
                (13 * s, 338 - 71 * f, 171 + 13 * f),
                (46 * s, 286 - 38 * f, 153 + 24 * f),
                (64 * s, 197 + 61 * f, 221 - 44 * f),
                (52 * s, 116 + 113 * f, 352 - 128 * f),
            ]
        )
        plume(
            pts,
            (out + Z * 0.52).normalized(),
            0.051,
            lambda t: mix(n, n + ".Arm", ease((t - 0.276) * 1.337)),
            back,
            lambda t, v: uv(356 + 16 * v + 21 * f, 167 + 137 * t),
            i,
            olive if i % 3 else straw,
            True,
        )

# The scapular mantle overlaps both folded wings and hides the gap
# above the tail as the long coverts move away from the body.
for j in range(13):
    f = (j - 6) / 6
    pts = line(
        [
            (f * 39, 341, 186),
            (f * 49, 291, 146 + 16 * f * f),
            (f * 55, 216, 191 + 31 * f * f),
            (f * 48, 151, 266 + 38 * f * f),
            (f * 28, 104 + 19 * f * f, 386 - 37 * f * f),
        ]
    )
    plume(
        pts,
        R,
        0.059,
        lambda t: mix("Breast", "Tail", ease((t - 0.191) * 1.62)),
        back,
        lambda t, v: uv(347 + 19 * f + 12 * v, 159 + 173 * t),
        j,
        olive if j % 3 else straw,
    )
for s in (-1, 1):
    n = "Wing." + str(s)
    for j in range(10):
        f = j / 9
        pts = line(
            [
                (s * (23 + 37 * f), 338, 178 + 51 * f),
                (s * (42 + 28 * f), 256, 155 + 112 * f),
                (s * (61 + 11 * f), 173, 219 + 99 * f),
                (s * 39, 93 + 81 * f, 415 - 58 * f),
            ]
        )
        plume(
            pts,
            Z - F,
            0.065,
            lambda t: mix(n, n + ".Arm", ease((t - 0.214) * 1.319)),
            back,
            lambda t, v: uv(329 + 18 * v + 11 * f, 190 + 113 * t),
            j,
            olive if j % 2 else pewter,
            True,
        )
    for j in range(11):
        f = j / 10
        pts = line(
            [
                (s * (37 + 15 * f), 349 - 79 * f, 196 + 59 * f),
                (s * 71, 332 - 87 * f, 214 + 74 * f),
                (s * 69, 272 - 77 * f, 281 + 49 * f),
                (s * 57, 223 - 46 * f, 324 + 68 * f),
            ]
        )
        plume(
            pts,
            Z - F,
            0.053,
            lambda t: mix(n, n + ".Arm", ease((t - 0.296) * 1.583)),
            front,
            lambda t, v: uv(301 - 34 * t + 13 * v + 6 * f, 224 + 72 * t),
            j,
            pewter,
        )
    for j in range(12):
        f = j / 11
        pts = line(
            [
                (s * (18 + 39 * f), 392 - 53 * f, 184 + 7 * f),
                (s * (26 + 41 * f), 382 - 36 * f, 224 + 37 * f),
                (s * (27 + 34 * f), 351 - 44 * f, 272 + 51 * f),
                (s * (18 + 21 * f), 312 - 47 * f, 339 + 12 * sin(j)),
            ]
        )
        plume(
            pts,
            R * s - Z * 0.583,
            0.048,
            torso,
            front,
            lambda t, v: uv(373 + 16 * v - 21 * t, 217 + 64 * t),
            j,
            umber,
        )

# Reverse-jointed wader legs, scaly shins, enlarged hock and four toes.
for n, (a, k, h, toe) in legs.items():
    s = 1 if a.dot(R) > 0 else -1
    for j, (p, q, ctrl) in enumerate(((a, k, n), (k, h, n + ".Lower"))):
        w = group(ctrl)
        r = 0.024 if j == 0 else 0.019
        d = (q - p).normalized()
        x = d.cross(R).normalized()

        def leg(t, v):
            width = r * (0.847 + 0.562 * abs(2 * t - 1) ** 4 + 0.071 * sin(t * 78))
            return (
                p.lerp(q, t) + width * (x * cos(tau * v) + R * sin(tau * v)),
                w,
                uv(304 + 5 * sin(tau * v), 345 + 117 * j + 83 * t),
            )

        grid(31, 10, leg, front)
        for t in (0.031, 0.091, 0.158, 0.207, 0.481, 0.583, 0.801, 0.856, 0.914, 0.971):
            tube(lambda v: leg(t, v)[0], 0.0029, w, bark if t > 0.3 else umber, 11, 4)
        oval(p, X * 0.036, Y * 0.036, Z * 0.037, back, w, 11, 7, uv(265, 453))
    oval(a, R * 0.064, F * 0.066, Z * 0.103, front, group(n), 17, 11, uv(313, 326))
    for j in range(8):
        angle = j * tau / 8
        f = R * cos(angle) + F * sin(angle)
        plume(
            [a + f * 0.053, a.lerp(k, 0.201) + f * 0.058, a.lerp(k, 0.453) + f * 0.041],
            Z.cross(f),
            0.021,
            group(n),
            front,
            lambda t, v: uv(312 + 9 * v, 308 + 47 * t),
            j,
            bark,
        )
    w = group(n + ".Foot")
    oval(h, R * 0.042, F * 0.046, Z * 0.031, back, w, 14, 9, uv(261, 591))
    for i in range(4):
        angle = (-0.841, -0.12, 0.798, 2.947)[i] * s
        distance = (0.193, 0.298, 0.236, 0.156)[i]
        direction = Q(Z, angle) @ F
        tip = h + direction * distance
        tip.z = 0.006
        mid = h.lerp(tip, 0.327) - Z * 0.027
        mid.z = 0.027
        toe_line = [
            h,
            mid,
            mid.lerp(tip, 0.551) + Z * 0.004,
            mid.lerp(tip, 0.829) + Z * 0.014,
            tip,
        ]
        tube(
            lambda t: path(toe_line, 0.829 * t),
            lambda t: 0.018 * (1 - 0.543 * t),
            w,
            back,
            19,
            8,
            patch(263, 601, 6, 17),
        )
        for t in (0.267, 0.413, 0.624, 0.768):
            pt = path(toe_line, t)
            oval(pt, X * 0.014, Y * 0.014, Z * 0.012, umber, w, 8, 5)
        tube(
            lambda t: path(toe_line, 0.751 + 0.249 * t),
            lambda t: 0.012 * (1 - 0.931 * t),
            w,
            midnight,
            8,
            7,
        )
        oval(tip, X * 0.006, Y * 0.006, Z * 0.006, midnight, w, 8, 6)
# Flexible S-neck. Continuously blended collar weights keep the pale
# throat and the short dark hackles attached through the full thrust.
widths = [0.143, 0.101, 0.075, 0.069, 0.065, 0.061, 0.056, 0.061, 0.073]


def surface(t, v):
    a = tau * v
    r = smooth(widths, t * N)
    c = path(neck, t)
    tangent = (path(neck, t + 0.0001) - path(neck, t - 0.0001)).normalized()
    up = tangent.cross(R)
    p = c + r * (R * cos(a) + up * sin(a)) * (1 + 0.027 * sin(9 * a + 11 * t))
    return (
        p,
        bend(t),
        uv(398 + 11 * sin(a) + 11 * cos(7 * t), 185 - 107 * t + 4 * cos(a)),
    )


grid(71, 26, surface, front)
for j in range(6):
    for k in range(9):
        t = 0.904 - 0.124 * j
        v = (k + 0.46 * j) / 9
        c = path(neck, t)
        p = surface(t, v)[0]
        out = (p - c).normalized()
        q = surface(t - 0.064, v + 0.014)[0] + out * 0.007
        tip = surface(t - 0.147, v + 0.014 * sin(k))[0] + out * 0.016 - Z * 0.018
        side = (p - tip).cross(out).normalized()
        plume(
            [p, q, tip],
            side,
            0.019,
            lambda u: bend(t - 0.121 * u),
            front,
            lambda u, v: uv(371 + 18 * v + 7 * sin(k), 81 + 11 * j + 19 * u),
            k,
            pearl if j % 3 else bark,
        )
for j in range(24):
    f = (j - 11.5) / 12
    end = 264 + rng.uniform(0.0, 91)
    pts = line(
        [
            (f * 16, 407, 144),
            (f * 29, 437, 178),
            (f * 39, 433 - 16 * f * f, 232),
            (f * 41, 396 + 23 * sin(j), end),
        ]
    )
    plume(
        pts,
        R,
        0.023,
        lambda t: mix("Neck.3", "Bib", ease(t * 2.3)),
        front,
        lambda t, v: uv(423 - 17 * t + 7 * v, 163 + 69 * t),
        j,
        pearl if j % 4 else olive,
        True,
    )
    if j % 3 == 0:
        p = pts[-1]
        tube(
            lambda t: p + P(0.007 * sin(t * 9), -0.023 * t, -0.181 * t),
            lambda t: 0.0042 * (1 - 0.892 * t),
            group("Bib"),
            straw,
            11,
            4,
        )

# Dark crown, ivory cheek and black orbital stripe. Irises sit beneath a
# low lid, with a separate narrow fan of feathers behind each eye.
oval(head, R * 0.074, F * 0.147, Z * 0.081, front, skull, 31, 19, uv(419, 56))
oval(M(0, 429, 68), R * 0.061, F * 0.112, Z * 0.048, front, skull, 23, 13, uv(408, 72))
for s in (-1, 1):
    for i in range(7):
        x = (12 + 7 * sin(i * 0.43)) * s
        pts = line(
            [
                (x, 448, 60 + i),
                (x * 1.14, 424, 58 + 2 * i),
                (x * 0.911, 389, 57 + 3 * i),
            ]
        )
        plume(
            pts,
            Z,
            0.018,
            skull,
            front,
            lambda t, v: uv(439 - 47 * t, 52 + i * 3 + 4 * v),
            i,
            pewter if i < 3 else pearl,
        )
    out = (R * s + F * 0.338).normalized()
    across = (F - R * s * 0.338).normalized()
    p = M(s * 18, 435, 58)
    oval(p, out * 0.014, across * 0.042, Z * 0.029, ink, skull, 21, 11)
    p += out * 0.012
    oval(p, across * 0.022, out * 0.011, Z * 0.022, russet, skull, 17, 11)
    oval(p + out * 0.006, across * 0.019, out * 0.01, Z * 0.019, honey, skull, 21, 11)
    oval(p + out * 0.014, across * 0.011, out * 0.005, Z * 0.012, ink, skull, 17, 9)
    oval(
        p + out * 0.02 + Z * 0.005 - F * 0.003,
        X * 0.0029,
        Y * 0.0029,
        Z * 0.0029,
        glint,
        skull,
        9,
        5,
    )

    def hood(t):
        return (
            p
            + across * (0.103 * (t - 0.5))
            + Z * (0.011 + 0.014 * sin(t * pi))
            + out * 0.009
        )

    tube(hood, 0.008, skull, pewter, 16, 6)
    oval(
        p + out * 0.013 + Z * 0.022,
        across * 0.024,
        out * 0.012,
        Z * 0.008,
        pewter,
        group("Lid." + str(s)),
        17,
        7,
    )
    for i in range(4):
        pts = line(
            [(7 * s, 446, 54), (13 * s, 428, 41 + i), (11 * s, 407 - 5 * i, 26 + i)]
        )
        plume(
            pts,
            (R + Z * 0.46).normalized(),
            0.012,
            skull,
            front,
            lambda t, v: uv(427 - 16 * t, 48 + 6 * v),
            i,
            bark,
        )

# A true hooked culmen around the gape. The black lower mandible can
# open independently and closes against a narrow ochre cutting edge.
bill = line(
    [
        (0, 441, 64),
        (0, 469, 75),
        (0, 504, 93),
        (0, 531, 112),
        (0, 544, 130),
        (0, 546, 148),
        (0, 539, 161),
        (0, 527, 164),
        (0, 519, 157),
        (0, 517, 143),
    ]
)


def radius(t):
    return U * smooth((9.3, 7, 5, 3.8, 3.1, 2.65, 2.24, 1.97, 1.41, 0.082), t * 9)


tube(lambda t: path(bill, t), radius, group("Bill"), midnight, 74, 15)
for s in (-1, 1):
    tube(
        lambda t: path(bill, t) + radius(t) * R * s, 0.002, group("Bill"), pewter, 61, 4
    )
    p = path(bill, 0.114) + R * s * 0.025
    oval(p, R * 0.003, F * 0.018, Z * 0.006, ink, group("Bill"), 12, 7)
    for i in range(6):
        t = 0.058 + i * 0.037
        p = path(bill, t) - Z * radius(t) * 0.851
        tube(
            lambda u: p + P(s * 0.004 * u, -0.006 * u, -0.018 * u),
            lambda u: 0.0039 * (1 - 0.973 * u),
            group("Bill"),
            bark,
            4,
            4,
        )
under = line([(0, 439, 73), (0, 467, 84), (0, 496, 96), (0, 516, 106)])
tube(
    lambda t: path(under, t),
    lambda t: 0.021 * (1 - 0.946 * t),
    group("Jaw"),
    umber,
    21,
    10,
)
for s in (-1, 1):
    tube(
        lambda t: path(under, t) + P(0.013 * s * (1 - t), 0, 0.007),
        lambda t: 0.0036 * (1 - 0.691 * t),
        group("Jaw"),
        ochre,
        17,
        4,
    )
for i in range(4):
    p = path(bill, 0.755) - Z * (0.01 + 0.014 * i)
    r = (0.005, 0.004, 0.0029, 0.0016)[i]
    oval(p, X * r, Y * r, Z * r * 1.29, water, group("Drop." + str(i)), 9, 6)

# Bent reeds trail behind the skull. Their tips lag behind the base of
# the crest when the bird checks its head at the waterline.
for j in range(24):
    x = rng.uniform(-1, 1)
    end = rng.uniform(175, 331)
    height = rng.uniform(58, 171)
    pts = line(
        [
            (x * 12, 429, 49),
            (x * 21, 395, rng.uniform(24, 54)),
            (x * 47, 346, rng.uniform(27, 63)),
            (x * 64, (end + 337) * 0.5, height * 0.568),
            (x * 66, end, height),
        ]
    )

    def crest_weight(t):
        return mix("Crest", "Crest.Tip", ease((t - 0.303) * 1.52))

    plume(
        pts,
        (Z + R * x).normalized(),
        rng.uniform(0.008, 0.023),
        crest_weight,
        front if j % 3 else olive,
        lambda t, v: uv(409 - 121 * t, 41 + 13 * v + 17 * t),
        j,
        straw if j % 2 else olive,
        True,
    )
    if j % 3 == 0:
        p = pts[-1]
        tube(
            lambda t: p + P(0.009 * cos(t * 7), -0.076 * t, -0.057 * t * t),
            lambda t: 0.003 * (1 - 0.892 * t),
            group("Crest.Tip"),
            olive,
            8,
            4,
        )
mesh = bpy.data.meshes.new("Reed and quill")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Sedge Hook Heron · Dunmire", mesh)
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
actor.modifiers.new("Marsh flight", "ARMATURE").object = rig

# Ten passes through the neck chain keep links at their measured length
# even when the shoulders sink and the bill approaches the water.
lengths = [(b - a).length for a, b in zip(neck, neck[1:])]


def fit(line):
    base = line[0].copy()
    tip = line[-1].copy()
    for _ in range(10):
        line[-1] = tip
        for j in range(N - 1, 0, -1):
            line[j] = line[j + 1] + (line[j] - line[j + 1]).normalized() * lengths[j]
        line[0] = base
        for j in range(N):
            line[j + 1] = line[j] + (line[j + 1] - line[j]).normalized() * lengths[j]
    return line


dip_line = [
    P(*p)
    for p in [
        (0, 0.513, 1.046),
        (0, 0.641, 1.126),
        (0, 0.737, 1.117),
        (0, 0.808, 1.038),
        (0, 0.811, 0.938),
        (0, 0.786, 0.845),
        (0, 0.787, 0.737),
        (0, 0.819, 0.634),
    ]
]
counts = (96, 40, 64, 18, 68, 54)


def pose(name, t, p, key, beat):
    idle = float(name == "Idle")
    walk = float(name == "Move")
    sway = idle * sin(p)
    stride = walk * sin(p)
    dip = beat("Attack", 0.017, 0.341, 0.404, 0.551)
    spring = beat("Attack", 0.408, 36 / 64, 0.612, 0.962)
    arrest = beat("Attack", 0.547, 0.667, 0.707, 0.976)
    hit = beat("Hit", 0.0, 0.224, 0.256, 0.717)
    reel = beat("Hit", 0.223, 0.548, 0.568, 0.983)
    display = beat("Victory", 0.054, 0.382)
    flap = display * sin(2 * p)
    sag = beat("Yield", 0, 0.641)
    sink = beat("Yield", 0.266, 0.953)

    pivot = Q(
        Z,
        0.088 * stride
        + 0.036 * sway
        - 0.091 * dip
        + 0.071 * spring
        + 0.171 * hit
        - 0.08 * reel
        - 0.162 * sag,
    ) @ Q(R, -0.042 * stride + 0.071 * dip + 0.106 * spring - 0.081 * hit + 0.085 * sag)
    shift = P(
        0.021 * stride + 0.029 * hit - 0.044 * sag,
        0.054 * dip + 0.229 * spring - 0.086 * hit - 0.068 * sag,
        -0.023 * idle * (1 - cos(p))
        - 0.048 * walk
        + 0.036 * walk * sin(2 * p)
        - 0.241 * dip
        - 0.136 * spring
        - 0.062 * hit
        - 0.348 * sag,
    )
    goals = {}
    for n, (a, k, h, toe) in legs.items():
        s = 1 if n == "Leg.1" else -1
        lift = walk * max(0, s * sin(p)) ** 2
        advance = beat("Attack", 0.186, 0.339, 0.708, 0.917) if s > 0 else 0
        stab = (
            beat("Attack", 0.103, 0.236, 0.268, 0.364)
            + beat("Attack", 0.647, 0.79, 0.822, 0.942)
            if s > 0
            else 0
        )
        salute = beat("Victory", 0.17, 0.46) if s < 0 else 0
        target = h + P(
            0.016 * s * lift + 0.052 * s * sag,
            -0.172 * s * walk * cos(p) + 0.209 * advance - 0.099 * salute,
            0.142 * lift + 0.113 * stab + 0.146 * salute,
        )
        goals[n] = target
        diff = root + shift + pivot @ (a - root) - target
        reach = (k - a).length + (h - k).length - 0.0001
        shift.z -= max(0, diff.z - (max(0, reach**2 - diff.x**2 - diff.y**2)) ** 0.5)
    key("Root", pivot, shift)
    for n, (a, k, h, toe) in legs.items():

        def solve(part, q):
            key(part, q @ pivot.inverted() if part.endswith(".Foot") else q)

        plant(legs, solve, n, pivot.inverted() @ (goals[n] - root - shift) + root - h)

    spine = Q(
        Z,
        -0.091 * stride
        + 0.059 * dip
        - 0.101 * spring
        - 0.217 * hit
        + 0.139 * display
        + 0.267 * sink,
    ) @ Q(
        R,
        0.019 * sway
        + 0.05 * walk
        + 0.421 * dip
        + 0.261 * spring
        - 0.201 * hit
        + 0.113 * reel
        - 0.148 * display
        + 0.319 * sink,
    )
    key("Breast", spine)
    key(
        "Tail",
        Q(
            R,
            0.071 * sway
            + 0.131 * stride
            + 0.362 * dip
            + 0.19 * spring
            - 0.097 * hit
            + 0.23 * display
            + 0.227 * sag,
        )
        @ Q(
            Z,
            0.147 * stride
            - 0.173 * dip
            + 0.169 * arrest
            + 0.193 * reel
            + 0.072 * flap
            - 0.113 * sag,
        ),
    )
    key(
        "Bib",
        Q(
            R,
            0.061 * sway
            + 0.163 * stride
            - 0.226 * dip
            + 0.318 * spring
            - 0.263 * arrest
            - 0.21 * hit
            + 0.311 * reel
            + 0.186 * flap
            - 0.19 * sink,
        ),
    )
    for s in (-1, 1):
        n = "Wing." + str(s)
        flutter = 0.033 * idle * (1 - cos(p)) + 0.093 * walk + 0.117 * stride * s
        spread = (
            flutter
            + 0.214 * dip
            + 0.792 * spring
            + 0.177 * arrest
            + 0.469 * hit
            + 0.136 * reel
            + 1.132 * display
            + 0.137 * flap
            + 0.237 * sag
        )
        fan = (
            0.326 * spring
            - 0.24 * arrest
            + 0.229 * hit
            - 0.111 * reel
            + 0.488 * display
            + 0.501 * flap
            + 0.307 * sag
        )
        key(
            n,
            Q(F, s * fan)
            @ Q(Z, -s * spread)
            @ Q(
                R,
                0.028 * stride
                + 0.194 * dip
                + 0.196 * hit
                + 0.267 * display
                + 0.328 * sag,
            ),
        )
        key(
            n + ".Arm",
            Q(Z, -s * (0.238 * spread + 0.16 * spring))
            @ Q(F, s * (0.342 * fan + 0.121 * flap)),
        )
        key(
            n + ".Tip",
            Q(
                F,
                s
                * (
                    0.097 * stride
                    - 0.336 * spring
                    + 0.303 * arrest
                    + 0.176 * reel
                    - 0.392 * flap
                    + 0.117 * sag
                ),
            ),
        )

    line = []
    base = root + shift + pivot @ (breast - root) + pivot @ spine @ (neck[0] - breast)
    line.append(base)
    for i, c in enumerate(neck[1:], 1):
        u = i / N
        peak = sin(u * pi)
        point = c + (base - neck[0]) * (1 - u)
        point += (
            P(
                0.041 * sway
                + 0.037 * stride
                - 0.198 * hit
                + 0.082 * reel
                + 0.076 * flap
                - 0.163 * sink,
                0.056 * sway
                + 0.079 * walk * cos(p)
                - 0.219 * hit
                + 0.063 * reel
                - 0.107 * display
                + 0.036 * sink,
                0.027 * sway
                + 0.062 * stride
                - 0.082 * hit
                - 0.136 * reel
                + 0.138 * display
                + 0.044 * flap
                - 0.741 * sink,
            )
            * u
        )
        point = point.lerp(dip_line[i - 1], dip)
        point = point.lerp(
            base.lerp(P(0, 1.331, 0.846), u) + P(0, -0.013 * peak, 0.081 * peak), spring
        )
        line.append(point)
    fit(line)
    for i in range(N):
        start = max(0, i - 1)
        axis = neck[i + 1] - neck[start]
        target = line[i + 1] - line[start]
        key(
            collar(i),
            pivot.inverted() @ axis.rotation_difference(target),
            pivot.inverted() @ (line[i] - root - shift) + root - neck[i],
        )
    turn = (
        Q(
            Z,
            0.137 * sway
            + 0.073 * stride
            + 0.061 * dip
            - 0.021 * spring
            - 0.286 * hit
            + 0.076 * reel
            + 0.223 * flap
            + 0.279 * sink,
        )
        @ Q(
            R,
            0.038 * sway
            + 0.037 * stride
            + 0.637 * dip
            - 0.259 * spring
            + 0.113 * arrest
            - 0.347 * hit
            + 0.126 * reel
            - 0.316 * display
            + 0.283 * sink,
        )
        @ Q(F, 0.046 * sway - 0.139 * hit + 0.332 * sink)
    )
    key(
        "Head",
        pivot.inverted() @ turn,
        pivot.inverted() @ (line[-1] - root - shift) + root - head,
    )
    key(
        "Bill",
        Q(
            R,
            -0.009 * sway
            - 0.028 * walk
            - 0.024 * dip
            - 0.012 * spring
            + 0.029 * hit
            - 0.033 * display,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.024 * idle * (1 - cos(2 * p))
            + 0.027 * walk
            + 0.193 * beat("Attack", 0.31, 0.46, 0.5, 36 / 64)
            + 0.257 * hit
            + 0.247 * display
            + 0.109 * flap,
        ),
    )
    key(
        "Crest",
        Q(
            R,
            0.048 * sway
            + 0.128 * stride
            - 0.251 * dip
            + 0.299 * spring
            - 0.171 * arrest
            + 0.221 * hit
            - 0.146 * reel
            + 0.193 * display
            + 0.117 * flap
            - 0.238 * sink,
        ),
    )
    key(
        "Crest.Tip",
        Q(
            Z,
            0.063 * sway
            + 0.16 * stride
            - 0.178 * dip
            + 0.192 * spring
            + 0.174 * reel
            + 0.215 * flap
            + 0.21 * sink,
        )
        @ Q(
            R,
            0.033 * sway
            - 0.144 * stride
            - 0.242 * spring
            + 0.206 * arrest
            - 0.148 * hit
            + 0.147 * display
            - 0.136 * sag,
        ),
    )
    blink = (
        beat("Idle", 0.274, 0.304, 0.314, 0.334)
        + beat("Idle", 0.841, 0.866, 0.874, 0.901)
        + 0.23 * dip
        + 0.931 * hit
        + sink
    )
    for s in (-1, 1):
        key(
            "Lid." + str(s),
            Q(F, -s * 0.373 * blink),
            P(0.01 * s * blink, 0.003 * blink, -0.021 * blink),
        )
    for j in range(4):
        trail = 1 - j * 0.077
        bead = (
            0.067 * idle * (1 - cos(p))
            + 0.061 * walk * (1 - cos(2 * p))
            + 0.08 * arrest
            + 0.027 * reel
            + 0.153 * display
            + 0.043 * sink
        )
        key("Drop." + str(j), Q(), turn.inverted() @ (-Z * bead * trail))


bake(rig, counts, pose)
