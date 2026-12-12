"""Barrow Breaker, Graven March. Run on the restored studio blend.

Separate the front paddles, rebuild the missing hind gait and use the
reverse painting to continue the moss and underfur around the haunches.
"""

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
assert len(scan.data.vertices) == 55894
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(4321)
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


F = Q(Z, -0.58) @ (-Y)
R = Q(Z, -0.58) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 690, 1 - y / 690


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Graven March", folder / "march-concepts/barrow_breaker.webp")
back = paint(
    "Autumn guard hairs", folder / "march-back-paintings/barrow_breaker-rear.webp"
)
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.806
fur = [
    material("Guard hair " + str(i), c)
    for i, c in enumerate(
        [
            (0.014, 0.008, 0.007),
            (0.037, 0.025, 0.022),
            (0.061, 0.043, 0.032),
            (0.089, 0.069, 0.052),
            (0.157, 0.128, 0.095),
            (0.252, 0.211, 0.151),
            (0.413, 0.33, 0.244),
        ]
    )
]
peat = material("Sod", (0.046, 0.025, 0.013))
moss = [
    material("Bryophyte " + str(i), c)
    for i, c in enumerate(
        [
            (0.039, 0.035, 0.009),
            (0.077, 0.083, 0.017),
            (0.119, 0.121, 0.021),
            (0.201, 0.176, 0.048),
            (0.269, 0.227, 0.064),
        ]
    )
]
horn = material("Worn keratin", (0.161, 0.111, 0.063))
ivory = material("Ivory", (0.493, 0.346, 0.179))
lip = material("Snarl", (0.086, 0.034, 0.018))
gum = material("Gum", (0.191, 0.062, 0.037))
dark = material("Coal", (0.004, 0.002, 0.002))
leather = material("Nose leather", (0.025, 0.014, 0.012))
leather.roughness = 0.326
gold = material("Umber iris", (0.201, 0.082, 0.021))
gold.roughness = 0.196
glint = material("Eye light", (0.78, 0.71, 0.52))
stem = material("Straw stem", (0.227, 0.138, 0.058))
stone = [
    material("Shale " + str(i), c)
    for i, c in enumerate(
        [
            (0.039, 0.028, 0.017),
            (0.138, 0.102, 0.078),
            (0.209, 0.162, 0.113),
            (0.061, 0.052, 0.043),
        ]
    )
]
root = P(0, -0.008, 0.354)
neck = P(0, 0.208, 0.471)
head = P(0, 0.356, 0.437)
jaw = P(0, 0.408, 0.334)
tail = P(0, -0.394, 0.379)
legs = {}
gravel = []
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.137


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


joint("Neck", neck, head, "Root")
joint("Head", head, P(0, 0.561, 0.314), "Neck")
joint("Jaw", jaw, jaw + F * 0.142, "Head")
joint("Tail", tail, tail - F * 0.145 - Z * 0.139, "Root")
joint("Dorsal detail", P(0, -0.264, 0.594), P(0, 0.218, 0.658), "Root")
for s in (-1, 1):
    ear = P(s * 0.144, 0.399, 0.492)
    joint("Ear " + str(s), ear, ear + Z * 0.066, "Head")
    for fore in (False, True):
        if fore:
            a, k, h = (
                P(0.182 * s, 0.181, 0.393),
                P(0.369 * s, 0.177, 0.261),
                P(0.308 * s, 0.407, 0.119),
            )
        else:
            a, k, h = (
                P(0.171 * s, -0.276, 0.374),
                P(0.322 * s, -0.214, 0.235),
                P(0.283 * s, -0.416, 0.106),
            )
        n = ("Fore." if fore else "Hind.") + str(s)
        t = h + F * (0.261 if fore else 0.145) - Z * h.z
        legs[n] = (a, k, h, t)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, t, n + ".Lower")
        joint(n + ".Spades", h + F * 0.084, t, n + ".Foot")
for j in range(17):
    pos = P(
        (1 if j % 2 else -1) * rng.uniform(0.074, 0.322),
        rng.uniform(0.489, 0.617),
        0.069,
    )
    joint("Shale." + str(j), pos, pos + Z * 0.042, None)
    gravel.append(
        (
            pos,
            rng.uniform(0.029, 0.059),
            rng.uniform(-0.371, 0.371),
            rng.uniform(0.984, 1.268),
        )
    )
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
skull = group("Head")
ridge = group("Dorsal detail")


def tuft(p, d, r, w, mat):
    u = d.orthogonal().normalized() * r
    v = d.normalized().cross(u)

    def at(t, a):
        a *= tau
        return (
            p
            + d * t
            + u * 0.28 * sin(pi * t)
            + (u * cos(a) + v * sin(a)) * (1 - t * t),
            w,
            (t, a),
        )

    grid(2, 3, at, mat)


# A full shoulder girdle under the moss. Staggered guard hairs and broken
# clumps are combed towards the rump, never perpendicular to the skin.
profile = [
    (-0.469, 0.351, 0.028, 0.048),
    (-0.427, 0.366, 0.189, 0.186),
    (-0.329, 0.375, 0.267, 0.248),
    (-0.191, 0.414, 0.327, 0.281),
    (-0.052, 0.433, 0.343, 0.292),
    (0.082, 0.411, 0.346, 0.298),
    (0.183, 0.417, 0.315, 0.264),
    (0.287, 0.417, 0.258, 0.196),
    (0.347, 0.41, 0.148, 0.132),
    (0.38, 0.413, 0.059, 0.066),
]


def trunk(t, a):
    d, z, w, r = [smooth(line, t * 9) for line in zip(*profile)]
    noise = (
        0.009 * cos(11 * a + 17 * t)
        + 0.005 * sin(19 * a - 22 * t)
        + 0.004 * cos(7 * a - 33 * t)
    )
    p = P(
        (w + noise) * sin(a),
        d,
        z + (r + noise) * cos(a) * (1 - 0.129 * max(0, -cos(a))),
    )
    bind = mix("Root", "Neck", ease((t - 0.729) * 3.8)) if t > 0.709 else body
    return p, bind


for j in range(2):

    def pelt(u, v):
        a = tau * v
        t = 0.43 * u if j == 0 else 0.43 + 0.57 * u
        p, w = trunk(t, a)
        if j == 0:
            coord = uv(331 + 57 * sin(a) - 62 * u, 344 - 76 * cos(a) - 21 * u)
        else:
            coord = uv(553 + 37 * sin(a) - 89 * u, 311 - 76 * cos(a) + 37 * u)
        return p, w, coord

    grid(49, 82, pelt, back if j == 0 else front, True)
for j in range(2079):
    a = rng.uniform(-pi, pi)
    t = rng.uniform(0.044, 0.94)
    p, w = trunk(t, a)
    normal = R * sin(a) + Z * cos(a)
    direction = (
        normal * rng.uniform(0.009, 0.031)
        - F * rng.uniform(0.021, 0.051)
        - Z * rng.uniform(0.009, 0.046)
    )
    color = rng.choice(fur[1:4] if cos(a) < 0.28 else fur[2:5])
    direction.z = max(direction.z, 0.107 - p.z)
    tuft(p - normal * 0.003, direction, rng.uniform(0.0011, 0.004), w, color)


# A low club tail with pale ends, carried clear of the rear hocks.
def plume(t):
    return (
        tail
        - F * (0.222 * t - 0.048 * t * t)
        - Z * (0.222 * t * t)
        + R * 0.029 * sin(t * pi)
    )


tw = group("Tail")
tube(
    plume,
    lambda t: 0.014 + 0.082 * (1 - t * t),
    tw,
    back,
    31,
    24,
    patch(219, 319, 19, 114),
)
for j in range(286):
    a = tau * rng.random()
    u = rng.random()
    d = R * sin(a) + (Z * (1 - u) - F * u).normalized() * cos(a)
    tuft(
        plume(u) + d * (0.01 + 0.078 * (1 - u * u)),
        d * 0.014 - F * 0.019 - Z * 0.048,
        0.006,
        tw,
        rng.choice(fur[2:6]),
    )

# Sculpt the muzzle on inclined rings. Project the visible cheek onto its
# mate and carry the dark eye stripe past the ear down to the lower lip.
sections = [
    (0.251, 0.432, 0.169, 0.142, 213, 287, 91),
    (0.328, 0.451, 0.224, 0.169, 215, 271, 151),
    (0.41, 0.431, 0.174, 0.148, 203, 277, 127),
    (0.48, 0.391, 0.128, 0.105, 190, 312, 91),
    (0.523, 0.349, 0.087, 0.079, 181, 351, 59),
    (0.574, 0.317, 0.061, 0.048, 177, 385, 36),
    (0.603, 0.303, 0.035, 0.028, 177, 401, 18),
]


def muzzle(t, a):
    d, z, x, r, u, v, w = [smooth(line, 6 * t) for line in zip(*sections)]
    cheek = 1 + 0.041 * cos(6 * a + 10 * t)
    p = P(x * sin(a) * cheek, d + 0.21 * r * cos(a), z + r * cos(a))
    coord = uv(u + w * abs(sin(a)), v - 0.441 * w * cos(a))
    return p, coord


grid(
    67,
    79,
    lambda u, v: (muzzle(u, tau * v)[0], skull, muzzle(u, tau * v)[1]),
    front,
    True,
)
for j in range(1474):
    a = rng.uniform(-pi, pi)
    u = rng.uniform(0.19, 0.926)
    p, _ = muzzle(u, a)
    angle = abs(a)
    boundary = 0.268 + 0.102 * u + 0.022 * sin(17 * u)
    if boundary < angle < 0.706 + 0.105 * u:
        palette = fur[:2]
    elif angle < 1.65:
        palette = fur[3:7]
    else:
        palette = fur[0:4]
    r = R * sin(a) + Z * cos(a)
    d = -F * rng.uniform(0.016, 0.037) + r * rng.uniform(0.006, 0.017) - Z * 0.011
    tuft(
        p - r * 0.002,
        d * (1.23 - 0.67 * u),
        rng.uniform(0.0014, 0.0056),
        skull,
        rng.choice(palette),
    )
for s in (-1, 1):
    # Naturally tapered mask bands curve with the skull.
    for j in range(3):

        def mask(u, v):
            t = 0.196 + 0.713 * u
            a = s * (
                0.381
                + 0.023 * u
                + 0.032 * sin(10 * t)
                + (v - 0.516) * (0.27 - 0.089 * u)
                + j * 0.144
                + 0.026 * sin(41 * u + j)
            )
            p, _ = muzzle(t, a)
            return (
                p + (Z * cos(a) + R * sin(a)) * 0.004,
                skull,
                uv(302 + 16 * v - 114 * u + 10 * j - 16 * sin(3 * u), 216 + 174 * u),
            )

        grid(41, 9, mask, front, s > 0)
        for i in range(159):
            u = rng.uniform(0.068, 0.926)
            v = rng.random()
            loc, w, _ = mask(u, v)
            tuft(
                loc,
                -F * 0.018 + Z * 0.019 + R * s * 0.004,
                0.0026,
                w,
                rng.choice(fur[:3]),
            )
    for j in range(130):
        t = rng.uniform(0.246, 0.839)
        p, _ = muzzle(t, s * rng.uniform(0, 0.271))
        tuft(p, Z * 0.014 - F * 0.02, 0.0024, skull, rng.choice(fur[3:6]))
    eye, _ = muzzle(0.628, s * 0.785)
    outward = (R * s * 0.681 + F * 0.565 + Z * 0.49).normalized()
    horizontal = Z.cross(outward).normalized()
    vertical = outward.cross(horizontal)
    eye -= outward * 0.0025
    oval(
        eye, horizontal * 0.026, vertical * 0.014, outward * 0.011, dark, skull, 19, 13
    )
    oval(
        eye + outward * 0.009,
        horizontal * 0.013,
        vertical * 0.011,
        outward * 0.005,
        gold,
        skull,
        18,
        11,
    )
    oval(
        eye + outward * 0.013,
        horizontal * 0.006,
        vertical * 0.008,
        outward * 0.003,
        dark,
        skull,
    )
    oval(
        eye + outward * 0.016 + vertical * 0.004 - horizontal * 0.003,
        X * 0.0026,
        Y * 0.0026,
        Z * 0.0026,
        glint,
        skull,
        9,
        6,
    )
    for lid in (-1, 1):

        def rim(t):
            return (
                eye
                + horizontal * 0.029 * (2 * t - 1)
                + vertical * (lid * 0.011 * sin(t * pi) + s * 0.009 * (t - 0.5))
                + outward * 0.006
            )

        tube(
            rim,
            lambda t: 0.002 + 0.004 * sin(t * pi),
            skull,
            fur[1] if lid < 0 else fur[0],
            17,
            6,
        )
    ear = P(s * 0.159, 0.409, 0.514)
    ew = group("Ear " + str(s))
    oval(ear, R * 0.041, F * 0.026, Z * 0.044, fur[1], ew, 22, 16)
    oval(ear + F * 0.023, R * 0.028, F * 0.009, Z * 0.026, fur[0], ew, 20, 13)

    def rim(t):
        angle = t * pi + 0.032
        return (
            ear
            + R * (0.035 * cos(angle) + 0.008 * s * sin(angle))
            + Z * (0.041 * sin(angle) - 0.011 * t)
            + F * 0.021
        )

    tube(rim, lambda t: 0.007 + 0.004 * sin(pi * t), ew, fur[5], 24, 7)
    for j in range(29):
        p = ear + R * rng.uniform(-0.03, 0.03) + F * 0.026 - Z * 0.019
        tuft(
            p,
            R * 0.014 * s + Z * rng.uniform(0.01, 0.036) + F * 0.007,
            0.005,
            ew,
            rng.choice(fur[1:5]),
        )
    for j in range(69):
        a = tau * rng.random()
        outer = R * cos(a) + Z * sin(a)
        tuft(
            ear + R * 0.036 * cos(a) + Z * 0.039 * sin(a) + F * 0.014,
            outer * 0.012 - F * 0.009 + Z * 0.011,
            0.0036,
            ew,
            rng.choice(fur[3:]),
        )
    for j in range(14):
        origin = P(
            s * rng.uniform(0.03, 0.049),
            rng.uniform(0.562, 0.581),
            rng.uniform(0.286, 0.322),
        )
        tube(
            lambda t: origin + R * s * 0.089 * t - F * 0.031 * t - Z * 0.022 * t * t,
            lambda t: 0.00087 * (1 - 0.92 * t),
            skull,
            rng.choice(fur[2:6]),
            7,
            3,
        )
snout = P(0, 0.613, 0.298)
oval(snout, R * 0.045, F * 0.028, Z * 0.027, leather, skull, 29, 18)
for s in (-1, 1):
    oval(
        snout + F * 0.021 + R * s * 0.024 - Z * 0.002,
        R * 0.011,
        F * 0.006,
        Z * 0.007,
        dark,
        skull,
    )
    tube(
        lambda t: snout
        + R * s * (0.014 + 0.018 * t)
        + F * 0.026
        + Z * 0.008 * sin(pi * t),
        0.002,
        skull,
        fur[2],
        12,
        5,
    )
tube(lambda t: snout + F * 0.027 - Z * t * 0.02, 0.0017, skull, dark)
# Short lower jaw, visible canine roots and an uneven incisor row.
jw = group("Jaw")
oval(P(0, 0.515, 0.278), R * 0.066, F * 0.08, Z * 0.029, dark, jw, 22, 16)
oval(
    P(0, 0.513, 0.249), R * 0.059, F * 0.079, Z * 0.024, front, jw, 22, 15, uv(201, 424)
)
for s in (-1, 1):

    def mouth(u):
        return P(
            s * (0.062 * sin(u * pi * 0.619)),
            0.586 - 0.132 * u**1.7,
            0.255 + 0.063 * u * u,
        )

    tube(mouth, 0.007, jw, lip, 27)
    for j in range(6):
        p = mouth(0.092 + j * 0.086)
        tube(
            lambda t: p
            + Z * t * (0.031 if j == 4 else 0.012)
            + F * 0.004 * sin(pi * t),
            lambda t: 0.005 * (1 - 0.93 * t),
            jw,
            ivory,
            7,
            7,
        )
    p = P(s * 0.05, 0.562, 0.295)
    tube(
        lambda t: p - Z * 0.032 * t - F * 0.007 * t * t,
        lambda t: 0.008 * (1 - 0.95 * t),
        skull,
        ivory,
        9,
        8,
    )

# Elbows swept back under the heavy forequarters; both sets of claws
# carry load on the convex underground side of their hooked tips.
for n, (a, k, h, t) in legs.items():
    fore = n.startswith("Fore")
    s = 1 if n.endswith(".1") else -1
    mat = front if fore else back
    centers = [
        a + Z * 0.061,
        a,
        a.lerp(k, 0.42),
        k,
        k.lerp(h, 0.44),
        h,
        h.lerp(t, 0.347),
    ]
    profile_arm = (
        (0.081, 0.141, 0.143, 0.129, 0.099, 0.086, 0.053)
        if fore
        else (0.097, 0.151, 0.136, 0.097, 0.081, 0.072, 0.045)
    )

    def binding(t):
        if t < 2:
            return mix("Root", n, ease(t * 0.788))
        if t < 4.4:
            return mix(n, n + ".Lower", ease((t - 2.416) / 1.14))
        return mix(n + ".Lower", n + ".Foot", ease((t - 4.39) / 1.014))

    def arm(t, angle):
        c = smooth(centers, t)
        d = (smooth(centers, t + 0.001) - smooth(centers, t - 0.001)).normalized()
        up = d.cross(R).normalized()
        radial = up.cross(d) * cos(angle) + up * sin(angle)
        radius = smooth(profile_arm, t) * (0.991 + 0.041 * cos(9 * angle + 3 * t))
        p = c + radial * radius
        if fore:
            tex = uv(
                463 + 32 * cos(angle) - 29 * t / 6, 346 + 145 * t / 6 + 11 * sin(angle)
            )
        else:
            tex = uv(
                407 + 31 * cos(angle) - 23 * t / 6, 365 + 169 * t / 6 + 9 * sin(angle)
            )
        return p, radial, binding(t), tex

    def skin(u, v):
        p, r, w, coord = arm(u * 6, v * tau)
        return p, w, coord

    grid(36, 27, skin, mat)
    # Continuous pads at the deepest elbow folds and feathered heels.
    jointw = mix(n, n + ".Lower", 0.5)
    if fore:
        oval(k, R * 0.108, F * 0.093, Z * 0.081, mat, jointw, 23, 16, uv(445, 424))
    else:
        oval(
            h + Z * 0.019,
            R * 0.074,
            F * 0.079,
            Z * 0.083,
            mat,
            group(n + ".Foot"),
            17,
            13,
            uv(371, 523),
        )
    # A ruff extends over each upper arm, joining the shoulder smoothly.
    for j in range(381):
        t = rng.uniform(0.173, 2.861)
        loc, r, w, _ = arm(t, rng.uniform(0, tau))
        tuft(
            loc - r * 0.003,
            r * 0.023 - F * 0.016 - Z * 0.041,
            rng.uniform(0.002, 0.006),
            w,
            rng.choice(fur[1:5]),
        )
    for j in range(481):
        t = rng.uniform(0.54, 4.628)
        loc, r, w, _ = arm(t, rng.uniform(0, tau))
        tuft(
            loc - r * 0.005,
            r * 0.019 - F * 0.028 - Z * 0.021,
            rng.uniform(0.0018, 0.0042),
            w,
            rng.choice(fur[:5]),
        )
    palm = group(n + ".Foot")
    toes = group(n + ".Spades")
    center = h + F * (0.062 if fore else 0.048) - Z * 0.022
    oval(
        center,
        R * (0.124 if fore else 0.096),
        F * (0.106 if fore else 0.071),
        Z * 0.067,
        mat,
        palm,
        24,
        13,
        uv(431, 506) if fore else uv(387, 523),
    )
    # Broad palm pad behind the five points shares their planted plane.
    pad = h - Z * (h.z - 0.046) + F * 0.031
    oval(
        pad, R * (0.106 if fore else 0.084), F * 0.072, Z * 0.046, fur[1], palm, 18, 12
    )
    for j in range(5):
        spread = j - 2
        axis = Q(Z, 0.139 * spread + (0.81 * s if not fore else 0.027 * s)) @ F
        across = Z.cross(axis)
        base = (
            center
            + F * (0.068 if fore else 0.036)
            + R * spread * (0.043 if fore else 0.032)
        )
        oval(
            base,
            across * (0.032 if fore else 0.026),
            axis * 0.047,
            Z * 0.046,
            mat,
            toes,
            15,
            11,
            uv(432, 491) if fore else uv(373, 546),
        )
        for f in range(21):
            d = across * rng.uniform(-0.019, 0.019) + axis * rng.uniform(-0.017, 0.019)
            tuft(
                base + Z * 0.041 + d,
                d * 0.31 - F * 0.028 + Z * 0.009,
                0.004,
                toes,
                rng.choice(fur[1:5]),
            )
        reach = (0.146 - 0.012 * abs(spread)) if fore else 0.076
        tip = base + axis * reach + Z * (0.003 - base.z)
        curve = [
            base + axis * 0.008 + Z * 0.018,
            base + axis * reach * 0.48 + Z * 0.009,
            tip - axis * (0.025 if fore else 0.014) + Z * 0.046,
            tip,
        ]

        def claw(u, v):
            p = smooth(curve, 3 * u)
            d = (
                smooth(curve, 3 * u + 0.001) - smooth(curve, 3 * u - 0.001)
            ).normalized()
            b = d.cross(across).normalized()
            width = (
                (0.027 if fore else 0.018)
                * (1 - 0.958 * u**1.83)
                * (1 + 0.058 * sin(7 * tau * v))
            )
            point = p + width * (across * cos(tau * v) + b * sin(tau * v) * 0.773)
            return point, toes, uv(418 - 24 * u + 9 * cos(tau * v), 539 + 82 * u)

        grid(19, 14, claw, front)
        oval(tip, axis * 0.0029, across * 0.0027, Z * 0.003, horn, toes, 9, 6)
        for v in (0.047, 0.221, 0.534):
            tube(
                lambda t: claw(t * 0.958, v)[0],
                lambda t: 0.0024 - 0.0019 * t,
                toes,
                horn if v != 0.221 else fur[4],
                13,
                5,
            )
        tube(lambda t: claw(0.127, t)[0], 0.0023, toes, fur[1], 19, 4)
# A broken spine of sedum, peat and cups; distribute the clumps along the
# measured arch. Shorter blades fill the margins without hiding the ears.
for j in range(113):
    t = rng.uniform(0.133, 0.868)
    a = rng.uniform(-0.58, 0.58) * (0.579 + 0.469 * sin(t * pi))
    p, _ = trunk(t, a)
    p += Z * rng.uniform(-0.017, 0.004)
    w = rng.uniform(0.028, 0.071)
    oval(
        p,
        R * w,
        F * w * 0.952,
        Z * w * 0.354,
        front,
        ridge,
        10,
        6,
        uv(324 + 94 * sin(11 * t), 157 + 12 * cos(7 * a)),
    )
    for k in range(29):
        q = p + P(
            rng.uniform(-w * 0.73, w * 0.73),
            rng.uniform(-w * 0.64, w * 0.64),
            w * 0.388,
        )
        tuft(
            q,
            P(
                rng.uniform(-0.018, 0.018),
                rng.uniform(-0.024, 0.009),
                rng.uniform(0.017, 0.047),
            ),
            rng.uniform(0.002, 0.006),
            ridge,
            rng.choice(moss),
        )
    if j % 3 == 0:
        height = rng.uniform(0.035, 0.112)
        top = p + P(0.024 * sin(j), 0.019 * cos(j), height)
        radius = rng.uniform(0.008, 0.032)
        tube(
            lambda u: p.lerp(top, u) + R * 0.009 * sin(pi * u),
            lambda t: 0.004 - 0.002 * t,
            ridge,
            stem,
            8,
            5,
        )
        oval(
            top,
            R * radius,
            F * radius,
            Z * radius * 0.343,
            fur[3 + j % 2],
            ridge,
            13,
            7,
        )
        tube(
            lambda t: top + R * radius * cos(tau * t) + F * radius * sin(tau * t),
            0.0017,
            ridge,
            fur[5],
            16,
            4,
        )
# Shale clods are built at the planted paw stations; their independent
# tracks form a low rolling crest rather than scaling the front limbs.
for i, (pos, radius, side, distance) in enumerate(gravel):
    w = group("Shale." + str(i))

    def pebble(t, v):
        a = tau * v
        r = radius * (1 + 0.112 * sin(13 * t + 7 * a) + 0.083 * sin(5 * a + 7 * t))
        p = pos + r * (
            sin(t * pi) * (R * cos(a) + F * 0.858 * sin(a)) + Z * 0.734 * cos(t * pi)
        )
        return p, w, (t, v)

    grid(6, 8, pebble, rng.choice(stone), True)
mesh = bpy.data.meshes.new("Heather and shale")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Barrow Breaker · Graven March", mesh)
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
actor.modifiers.new("Four paw stance", "ARMATURE").object = rig

counts = (88, 30, 60, 18, 65, 50)


def pose(name, t, p, key, beat):
    rest = float(name == "Idle")
    move = float(name == "Move")
    breath = rest * (1 - cos(p))
    sniff = beat("Idle", 0.128, 0.178, 0.189, 0.24) + beat(
        "Idle", 0.256, 0.296, 0.312, 0.36
    )
    stride = move * sin(p)
    load = beat("Attack", 0.012, 0.261, 0.344, 0.53)
    dig = beat("Attack", 0.152, 0.289, 0.36, 0.476)
    push = beat("Attack", 0.309, 32 / 60, 0.595, 0.91)
    toss = beat("Attack", 0.44, 0.562, 0.588, 0.77)
    shock = beat("Hit", 0.01, 0.22, 0.253, 0.731)
    stagger = beat("Hit", 0.219, 0.527, 0.556, 0.981)
    roar = beat("Victory", 0.118, 0.486, 0.686, 0.938)
    call = beat("Victory", 0.029, 0.251, 0.278, 0.433)
    proud = beat("Victory", 0.327, 0.844)
    buckle = beat("Yield", 0.03, 0.433)
    slouch = beat("Yield", 0.362, 0.886)
    heavy = beat("Yield", 0.603, 0.736, 0.753, 0.925)
    shift = P(
        0.011 * rest * sin(p)
        + 0.033 * stride
        - 0.056 * shock
        + 0.023 * stagger
        + 0.035 * slouch,
        0.008 * breath
        - 0.055 * load
        + 0.108 * push
        - 0.075 * shock
        - 0.031 * roar
        + 0.015 * slouch,
        -0.007 * breath
        - 0.026 * move
        + 0.011 * move * cos(2 * p)
        - 0.049 * load
        - 0.048 * push
        + 0.034 * toss
        - 0.031 * shock
        - 0.038 * stagger
        - 0.03 * call
        - 0.041 * buckle
        - 0.017 * slouch
        - 0.006 * heavy,
    )
    pitch = (
        0.016 * breath
        + 0.042 * move * cos(2 * p)
        + 0.134 * dig
        - 0.188 * toss
        - 0.076 * shock
        + 0.067 * stagger
        - 0.146 * roar
        + 0.061 * buckle
        + 0.026 * heavy
    )
    roll = (
        0.024 * rest * sin(p)
        + 0.072 * stride
        - 0.146 * shock
        + 0.096 * stagger
        + 0.078 * slouch
    )
    pivot = Q(R, pitch) @ Q(F, roll)
    steps = {}
    for n, (a, k, h, tip) in legs.items():
        side = 1 if n.endswith(".1") else -1
        fore = n.startswith("Fore")
        sign = side if fore else -side
        lift = move * max(0, sign * sin(p)) ** 2
        scoop = beat("Attack", 0.369, 0.539, 0.567, 0.681) if fore else 0
        draw = beat("Attack", 0.054, 0.157, 0.199, 0.288) if fore else 0
        recover = beat("Attack", 0.72, 0.798, 0.836, 0.974) if fore else 0
        brace = beat("Attack", 0.321, 0.572, 0.732, 0.938) if fore else 0
        scrape = beat("Attack", 0.091, 0.245, 0.333, 0.469) if fore else 0
        tap = (
            beat("Victory", 0.02, 0.164, 0.19, 0.316)
            if fore and side < 0
            else beat("Victory", 0.202, 0.346, 0.36, 0.493) if fore else 0
        )
        offset = P(
            side * (0.013 * lift - 0.104 * brace + 0.015 * tap),
            -0.087 * move * sign * cos(p) + 0.159 * brace - 0.071 * scrape,
            0.068 * lift + 0.122 * scoop + 0.073 * draw + 0.081 * recover + 0.099 * tap,
        )
        goal = h + offset
        diff = root + pivot @ (a - root) + shift - goal
        length = (k - a).length + (h - k).length - 0.001
        shift.z -= max(
            0, diff.z - max(0, length * length - diff.x**2 - diff.y**2) ** 0.5
        )
        steps[n] = (
            goal,
            0.125 * lift + 0.299 * scoop + 0.133 * recover + 0.161 * tap,
            0.164 * lift + 0.216 * draw + 0.149 * scoop + 0.211 * tap,
        )
    key("Root", pivot, shift)
    key(
        "Neck",
        Q(
            R,
            0.022 * breath
            + 0.064 * sniff
            + 0.094 * move * sin(2 * p)
            + 0.172 * load
            - 0.165 * toss
            - 0.146 * shock
            + 0.126 * stagger
            - 0.184 * roar
            + 0.132 * buckle
            + 0.061 * slouch,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.141 * rest * sin(p)
            - 0.052 * stride
            - 0.135 * load
            + 0.284 * shock
            + 0.096 * call
            + 0.114 * proud
            - 0.418 * slouch,
        )
        @ Q(
            R,
            -0.119 * sniff
            - 0.076 * move * cos(2 * p)
            - 0.097 * dig
            + 0.082 * push
            + 0.164 * stagger
            - 0.173 * roar
            - 0.136 * proud
            + 0.153 * slouch,
        ),
    )
    key(
        "Jaw",
        Q(
            R,
            0.061 * breath
            + 0.044 * sniff
            + 0.063 * move * (1 - cos(2 * p))
            + 0.216 * load
            + 0.164 * toss
            + 0.264 * shock
            + 0.496 * roar
            + 0.132 * call
            + 0.086 * heavy,
        ),
    )
    key(
        "Tail",
        Q(
            Z,
            0.233 * rest * sin(p)
            - 0.325 * stride
            + 0.279 * load
            - 0.167 * push
            + 0.316 * shock
            + 0.456 * roar * sin(4 * p)
            - 0.166 * slouch,
        )
        @ Q(
            R,
            0.061 * breath
            + 0.113 * load
            + 0.239 * toss
            + 0.146 * roar
            + 0.389 * slouch,
        ),
    )
    key(
        "Dorsal detail",
        Q(
            R,
            0.014 * breath
            + 0.036 * move * sin(2 * p)
            - 0.064 * load
            + 0.058 * toss
            + 0.051 * shock
            - 0.039 * stagger
            + 0.029 * roar
            - 0.035 * buckle,
        ),
    )
    for side in (-1, 1):
        key(
            "Ear " + str(side),
            Q(
                R,
                0.164 * rest * sin(3 * p + side) * sin(p)
                - 0.062 * stride
                - 0.36 * load
                + 0.313 * toss
                - 0.52 * shock
                + 0.164 * call
                - 0.331 * slouch,
            )
            @ Q(F, side * (0.165 * load + 0.224 * stagger - 0.176 * roar)),
        )
    for n, (a, k, h, tip) in legs.items():
        goal, paw, claw = steps[n]

        def solve(part, q):
            key(part, q @ pivot.inverted() @ Q(R, -paw) if part == n + ".Foot" else q)

        plant(legs, solve, n, pivot.inverted() @ (goal - shift - root) + root - h)
        key(n + ".Spades", Q(R, -claw))
    # The grounded crest closes beneath the two palms before the release.
    # Individual clods travel in staggered arcs, bounce once, then settle.
    for i, (pos, radius, side, distance) in enumerate(gravel):
        n = "Shale." + str(i)
        scale = 0.0001
        point = pos
        q = Q()
        if name == "Attack":
            frame = round(t * 60)
            launch = 30 + i % 5
            start = P(pos.dot(R) * 0.56, 0.724 + 0.022 * sin(i), 0.079)
            if 11 <= frame < launch:
                scale = max(0.0001, ease((frame - 11 - i % 6) / 7))
                point = pos.lerp(start, ease((frame - 17) / 13))
            if launch <= frame < 55:
                span = 7 + i % 4
                delta = frame - launch
                flight = min(1, delta / span)
                point = start.lerp(P(side, distance, radius * 1.19), flight) + Z * (
                    4.905 * (span / 24) ** 2 * flight * (1 - flight)
                )
                if delta > span:
                    skip = min(1, (delta - span) / 4)
                    point += F * 0.064 * skip + Z * 0.089 * skip * (1 - skip)
                q = Q((R * cos(i) + F * sin(i)), 0.273 * min(delta, span + 4))
                scale = max(0.0001, 1 - ease((frame - 46 - i % 4) / 6))
        key(n, q, point - pos)
        ctrl = rig.pose.bones[n]
        ctrl.scale = V((scale,) * 3)
        ctrl.keyframe_insert(
            "scale",
            frame=round(
                t
                * counts[
                    ("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)
                ]
            ),
        )


bake(rig, counts, pose)
