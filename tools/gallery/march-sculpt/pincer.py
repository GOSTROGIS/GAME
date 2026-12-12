"""Shale Pincer. Run in the restored Blender study with the painted reverse.

Build overlapping faulted plates, eight independently planted legs, a pair
of articulated chelae, and a gravel tail that can fan over the right claw.
"""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, X, Y, Z
from measured import paint
from portrait import material
from stride import plant

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 25
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7916)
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


F = Q(Z, 0.54) @ (-Y)
R = Q(Z, 0.54) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 650, 1 - y / 650


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Graven March", folder / "march-concepts/shale_pincer.webp")
back = paint("Back shale", folder / "march-back-paintings/shale_pincer-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
seam = material("Oxide seam", (0.193, 0.088, 0.031))
luster = material("Burnished edge", (0.139, 0.107, 0.081))
jointmat = material("Waxed cuticle", (0.068, 0.041, 0.021))
eye = material("Garnet", (0.364, 0.078, 0.012))
eye.roughness = 0.214
shine = material("Pinpoint", (0.742, 0.612, 0.401))
grit = [
    material("Pale grit " + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.329, 0.227, 0.148),
            (0.427, 0.362, 0.288),
            (0.266, 0.187, 0.121),
            (0.554, 0.456, 0.339),
            (0.164, 0.11, 0.072),
        ]
    )
]
rock = [
    material("Slate leaf " + str(i), rgb)
    for i, rgb in enumerate(
        [
            (0.048, 0.039, 0.036),
            (0.061, 0.052, 0.049),
            (0.103, 0.082, 0.064),
            (0.074, 0.063, 0.059),
        ]
    )
]
root = P(0, -0.031, 0.211)
head = P(0, 0.126, 0.214)
tail = [
    P(*v)
    for v in [
        (0, -0.384, 0.211),
        (0.016, -0.536, 0.303),
        (0.02, -0.651, 0.463),
        (0.026, -0.642, 0.629),
        (0.009, -0.508, 0.801),
        (-0.015, -0.327, 0.931),
        (-0.049, -0.104, 0.979),
        (-0.084, 0.077, 0.908),
        (-0.109, 0.211, 0.788),
        (-0.108, 0.258, 0.673),
        (-0.106, 0.275, 0.573),
    ]
]
legs = {}
claws = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.097


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Head", head, head + F * 0.152, "Root")
for s in (-1, 1):

    def A(x, y, z):
        return P(s * x, y, z)

    for j in range(4):
        d = 0.112 - 0.104 * j
        a = A(0.131, d, 0.187)
        k = A(0.307 + 0.026 * sin(j), d + 0.118 - 0.094 * j, 0.343 + 0.051 * sin(j))
        h = A(0.509 + 0.032 * sin(j), d + 0.163 - 0.139 * j, 0.186)
        tip = A(0.581 + 0.044 * sin(j), d + 0.244 - 0.174 * j, 0.005)
        n = "Leg.%d.%d" % (j, s)
        legs[n] = (a, k, h, tip)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, tip, n + ".Lower")
    a = A(0.111, 0.216, 0.175)
    k = A(0.351, 0.387, 0.211)
    h = A(0.443, 0.494, 0.143)
    end = A(0.235, 0.853, 0.052)
    n = "Palp." + str(s)
    claws[n] = (a, k, h, end)
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Palm", h, end, n + ".Lower")
    joint(n + ".Pincer", h + F * 0.044, end, n + ".Palm")
    p = A(0.047, 0.294, 0.164)
    joint("Mandible." + str(s), p, p + F * 0.079, "Head")
for j in range(len(tail) - 1):
    joint("Tail." + str(j), tail[j], tail[j + 1], "Tail." + str(j - 1) if j else "Root")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
skull = group("Head")

# Remeshed sternum and bolted, shingled dorsal vault. Saw cuts break
# the trailing edge of each scale and expose a fine ochre fracture.
dorsal = [
    (-0.432, 0.065, 0.196, 0.059),
    (-0.36, 0.128, 0.225, 0.092),
    (-0.249, 0.164, 0.243, 0.104),
    (-0.116, 0.194, 0.238, 0.101),
    (0.02, 0.203, 0.228, 0.099),
    (0.127, 0.204, 0.216, 0.095),
    (0.211, 0.178, 0.191, 0.084),
    (0.288, 0.125, 0.179, 0.059),
    (0.316, 0.069, 0.172, 0.029),
]


def trunk(t, a):
    d, w, z, r = [smooth(row, 8 * t) for row in zip(*dorsal)]
    return P(w * sin(a), d, z + r * cos(a)), mix(
        "Root", "Head", ease((t - 0.689) * 4.16)
    )


def thorax(u, v):
    p, w = trunk(u, tau * v)
    return p, w, uv(325 + 88 * sin(tau * v), 288 + 53 * u - 26 * cos(tau * v))


grid(54, 43, thorax, back, True)
for j in range(7):
    phase = rng.uniform(0, tau)
    offset = 0.021 + j * 0.136

    def carapace(u, v):
        a = (v - 0.5) * 2.68
        t = offset + 0.171 * u + 0.027 * abs(sin(a)) + 0.009 * cos(a * 6 + j) * u
        t += u**5 * (0.008 * sin(16 * a + phase) + 0.005 * sin(31 * a + phase))
        p, w = trunk(t, a)
        p += R * sin(a) * (0.021 + 0.017 * sin(pi * u))
        p += Z * (
            0.024
            + 0.022 * sin(pi * u)
            + 0.024 * (1 - abs(sin(a)))
            + 0.009 * u**3
            + 0.005 * sin(a * 7 + u)
        )
        p += Z * 0.008 * max(0, 1 - abs(a) * 12)
        coord = uv(325 - 84 * sin(a), 253 + 17 * j + 33 * u + 8 * abs(sin(a)))
        if j >= 4:
            coord = uv(
                268 + 17 * (j - 4) + 61 * sin(a),
                302 + 14 * (j - 4) + 18 * u + 9 * abs(sin(a)),
            )
        return p, w, coord

    grid(16, 71, carapace, back if j < 4 else front, True)

    def edge(u, v):
        p, w, _ = carapace(0.994, v)
        return p - Z * 0.034 * u, w, (u, v)

    grid(4, 71, edge, rock[j % 4], True)
    tube(
        lambda t: carapace(0.986, t)[0],
        0.0053,
        lambda t: carapace(0.986, t)[1],
        seam,
        68,
        4,
    )
    tube(
        lambda t: carapace(t, 0.501)[0] + Z * 0.001,
        0.004,
        lambda t: carapace(t, 0.501)[1],
        luster,
        13,
        4,
    )
    for k in range(12):
        v = rng.uniform(0.041, 0.951)
        tube(
            lambda t: carapace(0.591 + 0.391 * t, v + 0.015 * sin(6 * t + k))[0]
            + Z * 0.001,
            0.0013,
            lambda t: carapace(0.591 + 0.391 * t, v)[1],
            ink if k % 3 else seam,
            7,
            3,
        )
# The head sits in shadow beneath a flaring cheek shelf. Secondary
# spot eyes look outward, above two nested pairs of feeding claws.
oval(
    P(0, 0.242, 0.179),
    R * 0.139,
    F * 0.109,
    Z * 0.105,
    front,
    skull,
    27,
    17,
    uv(378, 394),
)
for s in (-1, 1):
    for j in range(3):
        loc = P(s * (0.042 + 0.028 * j), 0.338 - 0.014 * j, 0.219 - 0.009 * j)
        r = 0.019 - 0.0025 * j
        oval(loc, R * r * 1.33, F * r, Z * r, ink, skull, 17, 11)
        oval(
            loc + F * r * 0.694,
            R * r * 0.823,
            F * r * 0.642,
            Z * r * 0.801,
            eye,
            skull,
            17,
            11,
        )
        oval(loc + F * r * 1.189, R * 0.006, F * 0.003, Z * 0.008, ink, skull)
        oval(
            loc + F * r * 1.31 + Z * 0.005 - R * 0.003,
            X * 0.003,
            Y * 0.003,
            Z * 0.003,
            shine,
            skull,
            8,
            5,
        )
    # Folded hoods run into a pointed central nasal scute.
    tube(
        lambda t: P(
            s * (0.011 + 0.121 * t), 0.346 - 0.043 * t * t, 0.243 + 0.029 * sin(4 * t)
        ),
        lambda t: 0.004 + 0.01 * sin(pi * t),
        skull,
        back,
        17,
        8,
        patch(359, 362, 6, 31),
    )
    tube(
        lambda t: P(
            s * (0.006 + 0.022 * sin(4 * t)),
            0.329 + 0.033 * sin(t * 2.3),
            0.251 - 0.115 * t,
        ),
        lambda t: 0.005 + 0.014 * sin(pi * t),
        skull,
        front,
        15,
        9,
        patch(369, 386, 8, 29),
    )
    tube(
        lambda t: P(s * 0.004, 0.347 + 0.026 * sin(t * 2.3), 0.249 - 0.101 * t),
        0.003,
        skull,
        seam,
        13,
        5,
    )
    n = "Mandible." + str(s)
    w = group(n)
    for j in range(2):
        coords = [
            P(s * (0.047 + 0.038 * j), 0.283, 0.174),
            P(s * (0.059 + 0.049 * j), 0.327, 0.154),
            P(s * (0.043 + 0.063 * j), 0.36, 0.114),
            P(s * (0.013 + 0.067 * j), 0.379, 0.092),
        ]
        tube(
            lambda t: smooth(coords, 3 * t),
            lambda t: 0.028 * (1 - 0.981 * t * t),
            w,
            back,
            21,
            11,
            patch(337, 467, 4, 47),
        )
        for k in range(3):
            p = smooth(coords, 0.61 + 0.517 * k)
            oval(p, R * 0.024, F * 0.022, Z * 0.024, jointmat, w, 11, 7)
            tube(
                lambda u: p + 0.022 * (R * cos(tau * u) + Z * sin(tau * u)),
                0.0024,
                w,
                seam,
                12,
                4,
            )


# A folded octagonal cuticle along each leg, ridged knees and split feet.
def segment(p, q, w, r, tex, source):
    d = (q - p).normalized()
    u = d.cross(Z).normalized()
    up = u.cross(d)

    def beam(t, v):
        a = tau * v
        size = r * smooth((0.59, 1, 0.964, 0.78, 0.542), 4 * t)
        point = (
            p.lerp(q, t)
            + size * (u * cos(a) + up * sin(a) * 0.908)
            + Z * 0.006 * sin(pi * t)
        )
        return point, w, tex(t, v)

    grid(13, 9, beam, source, True)
    for v in (0.115, 0.327, 0.697):
        tube(
            lambda t: beam(t, v)[0],
            lambda t: 0.002 + 0.003 * sin(t * pi),
            w,
            rock[1] if v > 0.2 else seam,
            12,
            4,
        )
    for t in (0.116, 0.931):
        tube(lambda v: beam(t, v)[0], 0.004, w, jointmat, 12, 5)


for n, (a, k, h, tip) in legs.items():
    fore = n[4] == "0" or n[4] == "1"
    for j, (p, q, bone) in enumerate(
        [(a, k, n), (k, h, n + ".Lower"), (h, tip, n + ".Foot")]
    ):
        w = group(bone)
        oval(p, X * 0.03, Y * 0.03, Z * 0.031, jointmat, w, 13, 9)
        if j < 2:
            segment(
                p,
                q,
                w,
                (0.041, 0.029)[j],
                patch(156, 305, 8, 51) if fore else patch(187, 331, 11, 62),
                back,
            )
        else:
            line = [h, h.lerp(tip, 0.45) + Z * 0.019, tip]
            tube(
                lambda t: smooth(line, t * 2),
                lambda t: 0.023 * (1 - 0.892 * t),
                w,
                back,
                17,
                8,
                patch(104, 442, 3, 84),
            )
            for index in range(2):
                point = smooth(line, 0.576 + 0.619 * index)
                tube(
                    lambda t: point + 0.017 * (R * cos(tau * t) + F * sin(tau * t)),
                    0.0034,
                    w,
                    luster,
                    12,
                    4,
                )
            oval(tip, X * 0.005, Y * 0.005, Z * 0.005, rock[1], w, 9, 6)
# Flattened slate chelae. Their meeting edges are serrated, with a stack
# of splintered leaves on either cheek. The inner digit opens separately.
for n, (a, k, h, end) in claws.items():
    s = 1 if n == "Palp.1" else -1
    segment(a, k, group(n), 0.054, patch(210, 395, 14, 29), front)
    segment(k, h, group(n + ".Lower"), 0.063, patch(187, 373, 16, 45), front)
    for b, p in ((n, a), (n + ".Lower", k), (n + ".Palm", h)):
        oval(p, X * 0.051, Y * 0.058, Z * 0.052, rock[2], group(b))
    for inner in (False, True):
        if inner:
            points = [
                h + F * 0.029,
                P(s * 0.368, 0.564, 0.123),
                P(s * 0.309, 0.671, 0.082),
                P(s * 0.252, 0.764, 0.058),
                P(s * 0.181, 0.831, 0.046),
            ]
            widths = (0.059, 0.066, 0.046, 0.029, 0.001)
            depth = (0.031, 0.041, 0.023, 0.014, 0.002)
            w = group(n + ".Pincer")
        else:
            points = [
                h - F * 0.057,
                P(s * 0.482, 0.534, 0.143),
                P(s * 0.467, 0.697, 0.112),
                P(s * 0.368, 0.825, 0.069),
                P(s * 0.205, 0.89, 0.04),
            ]
            widths = (0.031, 0.124, 0.106, 0.061, 0.002)
            depth = (0.016, 0.058, 0.041, 0.024, 0.002)
            w = group(n + ".Palm")

        def pincer(t, v):
            a = tau * v
            loc = smooth(points, t * 4)
            d = (
                smooth(points, 4 * t + 0.001) - smooth(points, 4 * t - 0.001)
            ).normalized()
            across = Z.cross(d).normalized()
            normal = d.cross(across)
            ridges = (
                0.036 * sin(39 * t + 7 * a)
                + 0.018 * cos(11 * a + 61 * t)
                + 0.039 * sin(19 * t - 4 * a)
            )
            loc += (
                across * smooth(widths, t * 4) * cos(a)
                + normal * smooth(depth, t * 4) * sin(a)
            ) * (1 + ridges)
            x = 206 + 133 * t + 24 * cos(a) + 6 * sin(35 * t + a)
            y = 449 + 56 * t + 18 * cos(a) + 5 * sin(42 * t - 3 * a)
            return loc, w, uv(x, y)

        grid(46, 19, pincer, front)
        for j in range(5):

            def flake(u, v):
                t = (
                    0.048
                    + 0.156 * j
                    + 0.215 * u
                    + 0.014 * sin(27 * v) * u * u
                    + 0.031 * abs(2 * v - 1)
                )
                point, weight, tex = pincer(t, 0.019 + 0.462 * v)
                crown = sin(pi * v) * (
                    0.011 + 0.006 * sin(t * 9 + v * 21) + 0.004 * cos(v * 51 - t * 17)
                )
                return point + Z * (0.001 + crown * u), weight, tex

            grid(11, 23, flake, front)

            def escarpment(u, v):
                p0, w0, _ = flake(0.996, v)
                return p0 - Z * 0.016 * u, w0, (u, v)

            grid(2, 23, escarpment, rock[j % 4])
            tube(lambda v: flake(0.99, v)[0], 0.0024, w, luster, 31, 4)
        for v in (0.011, 0.04, 0.175, 0.417, 0.475, 0.505, 0.612):
            tube(
                lambda t: pincer(t, v)[0],
                lambda t: (0.004 if v < 0.1 else 0.003) * (1 - 0.81 * t),
                w,
                rock[0] if v > 0.15 else luster,
                36,
                4,
            )
        for j in range(13):
            t = 0.119 + j * 0.063
            offset = 0.212 + 0.118 * sin(19 * j)
            tube(
                lambda u: pincer(t + 0.018 * cos(6 * u), offset + 0.082 * u)[0],
                0.0018,
                w,
                seam if j % 3 == 0 else rock[0],
                8,
                3,
            )
        for j in range(8):
            t = 0.326 + j * 0.073
            p = pincer(t, 0.5 if (inner == (s > 0)) else 0)[0]
            q = p + R * ((1 if inner else -1) * s * 0.023) + F * 0.011 - Z * 0.003
            tube(
                lambda u: p.lerp(q, u),
                lambda u: 0.014 * (1 - 0.968 * u),
                w,
                rock[2],
                6,
                6,
            )


# Faceted gravel, each block bedded in oxidised sediment. Their breaks
# carry right around the raised tail; neighbouring strata turn separately.
def rubble(p, r, w, mat, tex):
    skew = rng.uniform(-0.46, 0.45)
    ax = Q(F, skew) @ R
    ay = Q(R, skew) @ Z
    z = ay.cross(ax).normalized()
    irregular = [[rng.uniform(0.718, 1.273) for _ in range(6)] for _ in range(5)]

    def stone(t, v):
        a = v * tau + 0.417 * t
        b = t * pi
        length = r * irregular[round(t * 4)][round(v * 6) % 6]
        point = p + length * (sin(b) * (ax * cos(a) + z * sin(a)) + ay * cos(b) * 0.997)
        return point, w, tex(t, v)

    grid(4, 6, stone, mat, True)


for j, (a, b) in enumerate(zip(tail, tail[1:])):
    n = "Tail." + str(j)
    w = group(n)
    d = (b - a).normalized()
    side = d.cross(R).normalized()
    across = side.cross(d)
    if j == 9:
        tube(
            lambda t: a.lerp(b, t) + F * 0.027 * sin(pi * t),
            lambda t: 0.024 * (1 - 0.967 * t),
            w,
            front,
            19,
            10,
            patch(342, 161, 3, 31),
        )
        continue
    r = (0.064, 0.071, 0.072, 0.066, 0.067, 0.059, 0.064, 0.055, 0.041)[j]
    tube(
        lambda t: a.lerp(b, t),
        lambda t: r * (0.86 + 0.134 * sin(pi * t)),
        w,
        back,
        17,
        14,
        patch(451, 135, 14, 39),
    )
    for t in (0, 0.972):
        oval(
            a.lerp(b, t),
            X * r * 0.884,
            Y * r * 0.884,
            Z * r * 0.884,
            jointmat,
            w,
            12,
            8,
        )
    for m in range(3):
        for k in range(8):
            t = (0.37 + m + rng.uniform(-0.16, 0.16)) / 3
            a0 = tau * (k + 0.46 * m) / 8
            p = a.lerp(b, t) + r * 0.84 * (side * cos(a0) + across * sin(a0))
            radius = r * rng.uniform(0.346, 0.629)
            material_face = (
                front if k % 3 == 0 else back if k % 3 == 1 else rng.choice(grit)
            )
            tex = (
                patch(167 + 14 * cos(a0), 92, 11, 29)
                if material_face == front
                else patch(455 + 6 * cos(a0), 138, 17, 28)
            )
            rubble(p, radius, w, material_face, tex)

mesh = bpy.data.meshes.new("Shale and quartz")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Shale Pincer · Graven March", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = f.index < len(mesh.polygons) - 9 * 3 * 8 * 24
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Vaulted tail", "ARMATURE").object = rig

# Tarsal contact is fixed through weight shifts. The two walking groups
# each carry half the body while their counterparts fold up in sequence.
counts = (86, 28, 58, 17, 62, 48)


def pose(name, t, p, key, beat):
    idle = sin(p) if name == "Idle" else 0
    run = float(name == "Move")
    stride = run * sin(p)
    wind = beat("Attack", 0, 0.411, 0.458, 0.592)
    fan = beat("Attack", 0.034, 0.312, 0.54, 0.846)
    snap = beat("Attack", 0.466, 34 / 58, 0.645, 0.964)
    stagger = beat("Hit", 0, 0.257, 0.293, 0.917)
    recoil = beat("Hit", 0.311, 0.527, 0.529, 1)
    parade = beat("Victory", 0.056, 0.379)
    curl = beat("Yield", 0.115, 0.82)
    sag = beat("Yield", 0, 0.484)
    dance = parade * sin(3 * p)
    shift = P(
        0.012 * stride - 0.009 * wind + 0.012 * snap - 0.019 * stagger,
        0.006 * idle - 0.028 * wind + 0.081 * snap - 0.038 * stagger,
        0.009 * idle
        + 0.014 * sin(2 * p) * run
        - 0.018 * wind
        - 0.022 * snap
        + 0.023 * stagger
        + 0.033 * parade
        - 0.059 * sag,
    )
    pivot = (
        Q(Z, 0.034 * stride + 0.066 * wind - 0.052 * snap + 0.089 * stagger)
        @ Q(
            R,
            0.018 * idle
            - 0.064 * wind
            + 0.052 * snap
            - 0.073 * stagger
            - 0.129 * parade
            + 0.047 * sag,
        )
        @ Q(F, 0.041 * stride + 0.031 * fan + 0.061 * stagger - 0.054 * sag)
    )
    key("Root", pivot, shift)
    for n, (a, k, h, tip) in legs.items():
        s = 1 if a.dot(R) > 0 else -1
        j = int(n[4])
        phase = p - 0.14 * j
        sign = s * (-1) ** j
        lift = run * max(0, sign * sin(phase)) ** 2
        scrape = beat("Yield", 0.075 + 0.192 * j, 0.246 + 0.192 * j)
        offset = P(
            0.009 * s * lift - 0.038 * s * scrape,
            -0.064 * run * sign * cos(phase) - 0.029 * scrape,
            0.066 * lift + 0.032 * sin(pi * scrape),
        )

        def solve(part, q):
            key(part, q @ pivot.inverted() if part.endswith(".Foot") else q)

        plant(legs, solve, n, pivot.inverted() @ (h + offset - root - shift) + root - h)

    key(
        "Head",
        Q(
            Z,
            0.094 * idle
            - 0.079 * wind
            + 0.072 * snap
            - 0.236 * stagger
            + 0.088 * dance,
        )
        @ Q(
            R,
            -0.057 * idle
            + 0.043 * stride
            - 0.128 * wind
            - 0.062 * snap
            + 0.148 * recoil
            - 0.207 * parade
            - 0.045 * sag,
        ),
    )
    for n, (a, k, h, end) in claws.items():
        s = 1 if n == "Palp.1" else -1
        active = 1 if s == 1 else 0
        gape = (
            0.103 * idle
            + 0.033 * stride
            + 0.372 * wind
            + 0.27 * stagger
            + 0.197 * parade
            + 0.133 * dance
            + 0.046 * curl
        )
        key("Mandible." + str(s), Q(Z, s * gape) @ Q(R, -0.37 * gape))
        turn = 0.038 * stride + s * (
            0.039 * idle + 0.123 * stagger + 0.103 * parade + 0.146 * sag
        )
        raise_arm = (
            0.026 * idle
            + 0.08 * run
            + 0.031 * s * stride
            + 0.153 * stagger
            + 0.651 * parade
            + 0.176 * s * dance
            + (0.124 + 0.041 * active) * sag
        )
        elbow = 0.023 * idle - 0.114 * sag + 0.149 * parade
        fold = (
            0.026 * idle
            - 0.036 * stride
            - 0.116 * stagger
            - 0.131 * parade
            - 0.092 * sag
        )
        pinch = (
            0.073 * (1 - cos(p)) * (name == "Idle")
            + 0.067 * run
            + 0.131 * stagger
            + 0.202 * parade
            + 0.184 * s * dance
            + 0.085 * curl
        )
        if active:
            turn += 0.208 * wind - 0.477 * snap
            raise_arm += 0.462 * wind + 0.227 * snap
            elbow += 0.191 * wind + 0.152 * snap
            fold -= 0.212 * wind
            fold += 0.741 * snap
            pinch += 0.406 * beat("Attack", 0.145, 0.418, 0.495, 34 / 58)
        else:
            turn -= 0.137 * fan + 0.137 * snap
            raise_arm += 0.114 * fan + 0.147 * snap
            elbow -= 0.147 * fan
            fold += 0.102 * fan
            pinch += 0.096 * fan
        key(n, Q(Z, turn) @ Q(R, -raise_arm))
        key(n + ".Lower", Q(Z, s * elbow) @ Q(R, 0.056 * wind - 0.121 * parade))
        key(
            n + ".Palm",
            Q(Z, s * fold)
            @ Q(F, s * (0.292 * wind * active + 0.372 * parade))
            @ Q(R, 0.211 * snap * active + 0.159 * parade),
        )
        key(n + ".Pincer", Q(Z, -s * pinch))

    for j in range(10):
        delay = 0.014 * j
        wave = beat(
            "Attack", 0.303 + delay, 0.558 + delay, 0.581 + delay, 0.843 + delay
        )
        lash = beat("Hit", delay, 0.211 + delay, 0.256 + delay, 0.82 + delay)
        tilt = (
            0.019 * idle * cos(j * 0.433)
            + 0.022 * run * sin(p - 0.396 * j)
            + 0.014 * dance
        )
        twist = 0.013 * idle + 0.012 * stride
        roll = 0
        if j == 0:
            twist += 0.685 * fan + 0.218 * lash + 0.512 * parade - 1.09 * curl
            roll = -0.139 * fan + 0.273 * lash - 0.156 * parade + 1.49 * curl
            tilt += 0.124 * fan - 0.184 * lash + 0.176 * parade - 0.213 * curl
        elif j < 6:
            tilt += (
                0.061 * wave
                - 0.042 * fan
                - 0.031 * lash
                - 0.056 * parade
                + 0.083 * curl
            )
        else:
            tilt += 0.064 * wave - 0.029 * recoil - 0.063 * curl - 0.023 * parade
        key("Tail." + str(j), Q(Z, twist) @ Q(F, roll) @ Q(R, tilt))


bake(rig, counts, pose)
