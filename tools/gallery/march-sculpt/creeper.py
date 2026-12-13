"""Ditchfold Creeper. Run on the restored Graven March blend at 24 fps."""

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
assert len(scan.find_armature().data.bones) == 42
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.find_armature() == rig:
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5162)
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


F = Q(Z, 0.39) @ (-Y)
R = Q(Z, 0.39) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 669, 1 - y / 669


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Graven March", folder / "march-concepts/ditchfold_creeper.webp")
back = paint("Mud scales", folder / "march-back-paintings/ditchfold_creeper-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
seam = material("Oxide seam", (0.193, 0.088, 0.031))
luster = material("Burnished edge", (0.139, 0.107, 0.081))
jointmat = material("Waxed cuticle", (0.068, 0.041, 0.021))
eye = material("Garnet", (0.364, 0.078, 0.012))
eye.roughness = 0.214
shine = material("Pinpoint", (0.742, 0.612, 0.401))
blue = material("Oil blue enamel", (0.038, 0.071, 0.102))
blue.roughness = 0.301
slate = material("Patina", (0.102, 0.153, 0.186))
reed = material("Peat fibre", (0.089, 0.052, 0.022))
reedlight = material("Dry silt", (0.186, 0.125, 0.057))
brown = material("Wet umber", (0.046, 0.022, 0.013))
brown.roughness = 0.375
N = 15


def center(j):
    return P(
        0.216 * sin(tau * j / N),
        0.157 * (j - N * 0.5),
        0.266 + 0.044 * sin(pi * j / N) - 0.053 * ease((3 - j) / 3),
    )


def size(j):
    return (
        0.148
        + 0.022 * sin(pi * j / N)
        - 0.063 * ease((3 - j) / 3)
        - 0.019 * ease((j - 13) / 2)
    )


def side(j):
    return Q(Z, 0.509 * cos(tau * j / N)) @ R


def forward(j):
    return side(j).cross(Z)


def thorax(j):
    return "Head" if j == N else "Ring." + str(j)


def skin(j):
    i = max(0, min(N - 1, int(j)))
    return mix(thorax(i), thorax(i + 1), ease(j - i))


head = center(N)
right = side(N)
nose = forward(N)


def face(x, y, z):
    return head + x * right + y * nose + z * Z


# Each segment has its own local frame. Legs are biased across the
# travel direction so neighbouring ankles stay apart on the inside bend.
root = center(N * 0.5)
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


legs = {}
for j in range(N + 1):
    c = center(j)
    r = size(j)
    joint(thorax(j), c, c + forward(j) * 0.085, "Root")
    if j == N:
        continue
    for s in (-1, 1):
        out = R * s
        a = c + out * r * 0.77 - Z * 0.051
        k = c + out * (r + 0.102) + Z * 0.058 - F * 0.013
        h = c + out * (r + 0.177) - Z * 0.104 - F * 0.026
        tip = h + out * 0.047 - F * 0.021 - Z * (h.z - 0.004)
        n = "Leg.%d.%d" % (j, s)
        legs[n] = (a, k, h, tip)
        joint(n, a, k, thorax(j))
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, tip, n + ".Lower")
for s in (-1, 1):
    n = "Probe." + str(s)
    joint(n, face(s * 0.083, 0.134, 0.015), face(s * 0.147, 0.328, 0.002), "Head")
    joint(n + ".Flag", face(s * 0.147, 0.328, 0.002), face(s * 0.238, 0.547, -0.137), n)
    joint(
        "Jaw." + str(s),
        face(s * 0.042, 0.153, -0.041),
        face(s * 0.016, 0.246, -0.104),
        "Head",
    )
bpy.ops.object.mode_set(mode="OBJECT")


# A continuous ribbed belly under the overlapping brown elytra.
def under(u, v):
    j = u * (N + 0.67) - 0.57
    a = tau * v
    r = size(j) * (0.928 + 0.05 * cos(tau * j)) * (0.262 + 0.738 * ease(u * 22))
    p = center(j) + r * (side(j) * sin(a) + Z * 0.774 * cos(a))
    return p, skin(j), uv(442 + 25 * sin(a), 463 + 58 * u)


grid(143, 29, under, back, True)
for j in range(N):
    w = group(thorax(j))
    c = center(j)
    r = size(j)

    def shell(t, v):
        a = (v - 0.5) * 4.35
        g = j - 0.788 + 1.342 * t + 0.207 * abs(sin(a))
        amplitude = size(g) * (0.966 + 0.097 * cos(t * pi)) + (
            0.013 + 0.003 * sin(18 * a + 14 * t)
        ) * (1 - t)
        h = 0.021 * max(0, 1 - abs(a) * 6) + 0.007 * cos(a * 9 - 4 * t)
        p = (
            center(g)
            + side(g) * sin(a) * amplitude
            + Z * (cos(a) * amplitude * 0.892 + h)
        )
        return p, w, uv(446 - 56 * sin(a), 418 + 47 * t + 32 * abs(sin(a)))

    grid(10, 32, shell, back, True)
    for u in (0.044, 0.117):
        tube(
            lambda v: shell(u, v)[0],
            0.006 if u < 0.1 else 0.003,
            w,
            seam if u < 0.1 else jointmat,
            31,
            4,
        )
    for s in (-1, 1):
        for m in range(3):
            p = shell(0.39 + 0.093 * m, 0.5 + s * (0.084 + 0.075 * m))[0]
            oval(p, X * 0.011, Y * 0.011, Z * 0.009, luster, w, 7, 4)

    def bevel(t, v):
        point = shell(0, v)[0]
        return point.lerp(c, t * 0.472), w, uv(430 + 51 * v, 462 + 41 * t)

    grid(3, 28, bevel, back)
    # A saddle of dripping peat, forked at its hem. Twisted roots bridge
    # the breaks and moss gathers on the upstream seam.
    if j in (0, 14):
        continue
    phase = rng.random() * tau

    def mantle(t, v):
        f = 2 * v - 1
        amount = abs(f)
        angle = 1.697 * f
        g = j - 0.856 + 1.494 * t + 0.135 * sin(pi * f) + 0.24 * amount
        g += 0.057 * sin(28 * f + phase) + 0.017 * cos(45 * f + phase)
        rough = 0.008 * sin(18 * t + 6 * f + phase) + 0.005 * sin(18 * f - 17 * t)
        height = size(g) + 0.012 + 0.021 * t + rough
        rag = ease((amount - 0.6) * 2.5)
        drop = rag * (
            0.025 + 0.113 * (sin(t * 11 + phase) ** 6) + 0.032 * cos(26 * t + phase)
        )
        p = (
            center(g)
            + side(g) * height * sin(angle)
            + Z * (height * cos(angle) + 0.015 - drop)
        )
        tex = (
            uv(243 + 45 * f, 251 + 61 * t + 12 * j % 21)
            if j % 2
            else uv(362 + 58 * f, 235 + 51 * t + 24 * amount)
        )
        return p, w, tex

    grid(19, 32, mantle, front if j % 2 else back, True)
    # Flood debris snags at irregular intervals. Anchor each bundle to a
    # single ring so the tips fan apart with the wave through the spine.
    snag = random.Random(2486 + j)
    for tuft in range([0, 2, 1, 0, 2, 3, 1, 1, 0, 3, 2, 0, 1, 2][j]):
        side_sign = snag.choice((-1, 1))
        u0 = snag.uniform(0.25, 0.81)
        v0 = 0.5 + side_sign * snag.uniform(0.012, 0.26)
        origin = mantle(u0, v0)[0]
        a = side(j) * side_sign
        f = forward(j)
        lift = snag.uniform(0.022, 0.052)
        rake = snag.uniform(0.083, 0.193)
        for i in range(7):
            point = (
                origin
                + a * snag.uniform(-0.036, 0.036)
                + f * snag.uniform(-0.046, 0.046)
            )
            r = snag.uniform(0.021, 0.046)
            oval(
                point,
                a * r,
                f * (r * 0.84),
                Z * lift * snag.uniform(0.38, 0.85),
                back if i % 3 else brown,
                w,
                8,
                5,
                uv(353, 268),
            )
        for i in range(19):
            lateral = snag.uniform(-0.07, 0.09)
            bend = snag.uniform(0.29, 1.18)
            length = rake * snag.uniform(0.68, 1.39)
            width = snag.uniform(0.002, 0.009)
            start = origin + a * lateral * 0.33

            def rush(t):
                return (
                    start
                    + a * (bend * length * t + 0.012 * sin(t * 6 + i) * t)
                    - f * (length * t + lateral * sin(t * 3))
                    + Z
                    * (
                        lift * (sin(pi * t) + t * 0.8)
                        - (0.06 + bend * 0.072) * t * t * t
                    )
                )

            tube(
                rush,
                lambda t: width * (1 - 0.93 * t),
                w,
                snag.choice((brown, reed, reedlight, luster, reed)),
                8,
                3,
            )
            if i % 4 == 0:

                def flake(t, v):
                    pos = (
                        rush(t)
                        + f * ((v - 0.5) * 0.038 * (1 - t))
                        + Z * 0.005 * sin(pi * v)
                    )
                    return pos, w, uv(285 + v * 15, 293 + t * 47)

                grid(8, 3, flake, front, side_sign < 0)

    def torn(t, v):
        point = mantle(1, v)[0]
        return point.lerp(c, 0.267 * t), w, uv(240 + 40 * v, 260 + 44 * t)

    grid(3, 31, torn, front, True)
    for m in range(3):
        tube(
            lambda t: mantle(0.927 - 0.086 * m, t)[0],
            0.0035,
            w,
            (reedlight, reed, brown)[m],
            37,
            4,
        )
    for s in (-1, 1):
        for m in range(5):
            t0 = 0.116 + 0.18 * m
            height = rng.uniform(0.065, 0.14)
            bottom = mantle(t0 + 0.074 * sin(4.2 + phase), 0.5 + 0.497 * s)[0]
            height = min(height, bottom.z - 0.086)

            def strand(t):
                if t < 0.6:
                    return mantle(
                        t0 + 0.074 * sin(7 * t + phase),
                        0.5 + s * (0.163 + 0.334 * t / 0.6),
                    )[0]
                tip = (t - 0.6) / 0.4
                return mantle(t0 + 0.074 * sin(4.2 + phase), 0.5 + s * 0.497)[0] + P(
                    0.009 * sin(5 * tip), -0.013 * tip, -height * tip
                )

            tube(
                strand,
                lambda t: 0.008 * (1 - 0.819 * t),
                w,
                rng.choice([reed, brown, reedlight]),
                15,
                4,
            )
            if m % 2 == 0:

                def ragged(t, v):
                    track = strand(0.327 + t * (0.465 + 0.157 * sin(pi * v)))
                    return (
                        track
                        + F * (v - 0.5) * 0.042 * (1 - 0.896 * t)
                        + R * s * 0.005 * sin(t * 11 + v * 5),
                        w,
                        uv(280 + 10 * v, 327 + 97 * t),
                    )

                grid(9, 4, ragged, front, s < 0)
        p = mantle(0.092, 0.5 + s * 0.34)[0]
        q = mantle(0.88, 0.5 + s * 0.42)[0]
        tube(
            lambda t: p.lerp(q, t)
            + P(s * 0.028 * sin(t * pi), 0, -0.092 * sin(pi * t)),
            0.0034,
            w,
            reed,
            11,
            4,
        )


# Annulated blue legs, with copper wear on the leading edge of the socket.
def shin(a, b, r, w, lower):
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)

    def ring(t, v):
        a0 = tau * v
        width = r * (0.867 + 0.185 * sin(pi * t) - 0.197 * t + 0.054 * cos(5 * a0))
        p = a.lerp(b, t) + Z * 0.006 * sin(t * pi) + width * (x * cos(a0) + y * sin(a0))
        return p, w, (t, v)

    grid(8, 9, ring, blue)
    for t in (0.11, 0.923):
        tube(lambda v: ring(t, v)[0], 0.0039, w, seam if t > 0.8 else luster, 9, 4)
    tube(lambda t: ring(t, 0.402)[0], 0.002, w, slate, 8, 4)
    if lower:
        tube(lambda t: ring(t, 0.839)[0], 0.0025, w, slate, 8, 4)


for n, (a, k, h, tip) in legs.items():
    for i, (p, q, part) in enumerate(
        ((a, k, n), (k, h, n + ".Lower"), (h, tip, n + ".Foot"))
    ):
        w = group(part)
        r = (0.033, 0.023, 0.014)[i]
        oval(p, X * r, Y * r, Z * r, jointmat, w, 8, 5)
        if i < 2:
            shin(p, q, r * 0.921, w, i)
        else:

            def spike(t):
                return p.lerp(q, t) + P(
                    0.009 * sin(pi * t) * (1 if n.endswith(".1") else -1),
                    0.014 * sin(pi * t),
                    0,
                )

            tube(spike, lambda t: 0.014 * (1 - 0.914 * t), w, blue, 11, 7)
            for t in (0.167, 0.553):
                u = spike(t)
                r = 0.015 * (1 - 0.91 * t)
                tube(
                    lambda v: u + r * (X * cos(tau * v) + Y * sin(tau * v)),
                    0.0028,
                    w,
                    luster,
                    9,
                    4,
                )
            oval(q, X * 0.004, Y * 0.004, Z * 0.004, ink, w, 7, 4)

# The terminal spine points down between the last two legs.
tail = center(0)
oval(
    tail - forward(0) * 0.094,
    side(0) * 0.084,
    forward(0) * 0.139,
    Z * 0.088,
    back,
    group(thorax(0)),
    17,
    12,
    uv(446, 525),
)
tube(
    lambda t: tail - forward(0) * 0.293 * t - Z * 0.121 * t * t,
    lambda t: 0.092 * (1 - 0.983 * t),
    group(thorax(0)),
    back,
    16,
    13,
    patch(457, 518, 12, 61),
)
for j in range(3):

    def spur(t, v):
        angle = (v - 0.5) * 4.064
        u = 0.061 + j * 0.045 + 0.059 * t - 0.012 * abs(sin(angle))
        radius = 0.09 - 0.096 * u + 0.008 * t
        rim = 0.017 * max(0, 1 - abs(angle) * 4)
        p = (
            tail
            - forward(0) * u
            + side(0) * sin(angle) * radius
            + Z * (cos(angle) * radius + rim - 0.017 * t - 0.006 * j)
        )
        return p, group(thorax(0)), uv(453 + 28 * sin(angle), 479 + 22 * j + 19 * t)

    grid(6, 19, spur, back)
    tube(lambda t: spur(0.973, t)[0], 0.004, group(thorax(0)), seam, 22, 4)
    for s in (-1, 1):
        pt = spur(0.614, 0.5 + s * 0.192)[0]
        oval(pt, X * 0.009, Y * 0.009, Z * 0.009, luster, group(thorax(0)), 8, 5)
        origin = spur(0.732, 0.5 + s * 0.445)[0]
        tube(
            lambda t: origin + P(s * 0.011 * sin(t * 5 + j), 0, -0.074 * t),
            lambda t: 0.005 * (1 - 0.892 * t),
            group(thorax(0)),
            reed,
            9,
            4,
        )
skull = group("Head")
oval(
    face(0, 0.032, 0.002),
    right * 0.133,
    nose * 0.156,
    Z * 0.113,
    front,
    skull,
    31,
    19,
    uv(500, 441),
)


def mask(t, v):
    a = 4.676 * (v - 0.5)
    r = 0.114 + 0.019 * sin(t * pi) - 0.021 * t + 0.006 * sin(11 * a - 9 * t)
    p = face(
        r * sin(a),
        -0.052 + 0.251 * t - 0.024 * abs(sin(a)),
        0.012 + r * 0.827 * cos(a) + 0.012 * (1 - abs(sin(a))),
    )
    return p, skull, uv(507 + 31 * sin(a), 436 + 42 * t + 6 * abs(sin(a)))


grid(28, 51, mask, front, True)
for t in (0.081, 0.898, 0.992):
    tube(
        lambda v: mask(t, v)[0], 0.0052, skull, seam if t != 0.898 else jointmat, 47, 6
    )
tube(lambda t: mask(t, 0.5)[0], 0.006, skull, luster, 21, 5)
oval(face(0, 0.169, -0.032), right * 0.081, nose * 0.033, Z * 0.066, ink, skull, 19, 13)
for s in (-1, 1):
    p = face(s * 0.093, 0.133, 0.064)
    oval(p, right * 0.034, nose * 0.036, Z * 0.032, jointmat, skull, 18, 13)
    p += right * 0.013 * s + nose * 0.019 + Z * 0.011
    oval(p, right * 0.025, nose * 0.026, Z * 0.023, eye, skull, 22, 15)
    oval(
        p + nose * 0.01 + right * s * 0.009 + Z * 0.004,
        right * 0.017,
        nose * 0.019,
        Z * 0.019,
        ink,
        skull,
        18,
        13,
    )
    oval(
        p + nose * 0.025 + Z * 0.015 + right * s * 0.011,
        X * 0.005,
        Y * 0.005,
        Z * 0.005,
        shine,
        skull,
        8,
        5,
    )
    tube(
        lambda t: face(
            s * (0.067 + 0.056 * t), 0.145 - 0.052 * t, 0.084 + 0.021 * sin(t * pi)
        ),
        0.009,
        skull,
        back,
        16,
        7,
        patch(422, 470, 6, 17),
    )
    for k in range(3):

        def cheek(u, v):
            angle = 1.02 + 1.693 * v
            d = 0.101 - 0.056 * k - 0.069 * u + 0.018 * cos(9 * v)
            r = 0.127 + 0.013 * (1 - u) + 0.005 * cos(17 * v) - 0.01 * abs(d)
            return (
                face(s * r * sin(angle), d, r * 0.843 * cos(angle)),
                skull,
                uv(492 + 14 * u, 443 + 17 * v + 6 * k),
            )

        grid(7, 17, cheek, back if k == 0 else front, s < 0)
        tube(lambda v: cheek(0.034, v)[0], 0.0047, skull, luster, 16, 5)
        tube(lambda v: cheek(0.247, v)[0], 0.0023, skull, jointmat, 16, 4)
        oval(cheek(0.32, 0.427)[0], X * 0.011, Y * 0.011, Z * 0.012, seam, skull, 8, 5)
    n = "Probe." + str(s)

    def tendril(t):
        return face(
            s * (0.083 + 0.155 * t),
            0.134 + 0.413 * t,
            0.015 + 0.082 * t - 0.234 * t * t,
        )

    def feeler(t):
        return mix(n, n + ".Flag", ease((t - 0.394) / 0.175))

    tube(tendril, lambda t: 0.014 * (1 - 0.864 * t), feeler, blue, 34, 9)
    for i in range(12):
        t = 0.042 + 0.081 * i
        r = 0.018 * (1 - 0.822 * t)
        p = tendril(t)
        oval(
            p, X * r, Y * r, Z * r, luster if i % 2 == 0 else jointmat, feeler(t), 9, 6
        )
        tube(
            lambda u: p + P(0.004 * s * u, 0, -0.033 * u),
            lambda u: 0.002 * (1 - 0.981 * u),
            feeler(t),
            reed,
            4,
            4,
        )
    w = group("Jaw." + str(s))
    line = [
        face(s * x, d, z)
        for x, d, z in (
            (0.049, 0.152, -0.037),
            (0.063, 0.218, -0.057),
            (0.047, 0.237, -0.099),
            (0.005, 0.224, -0.124),
        )
    ]
    tube(
        lambda t: smooth(line, t * 3),
        lambda t: 0.031 * (1 - 0.979 * t * t),
        w,
        back,
        21,
        11,
        patch(453, 461, 8, 51),
    )
    for t in (0.13, 0.28, 0.475):
        p = smooth(line, t * 3)
        oval(p, X * 0.027, Y * 0.032, Z * 0.027, jointmat, w, 12, 8)
    for i in range(4):
        point = face(s * (0.011 + i * 0.016), 0.193, -0.02)
        tube(
            lambda t: point + nose * 0.022 * t - Z * 0.035 * t,
            lambda t: 0.009 * (1 - 0.976 * t),
            skull,
            luster,
            6,
            7,
        )
    for i in range(3):
        p = face(s * (0.021 + i * 0.031), 0.152 - 0.011 * i, -0.063)
        tube(
            lambda t: p + P(0.004 * sin(t * 7 + i), 0, -(0.109 + 0.019 * sin(i)) * t),
            lambda t: 0.006 * (1 - 0.938 * t),
            skull,
            reed,
            11,
            5,
        )
mesh = bpy.data.meshes.new("Peat and enamel")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Ditchfold Creeper · Graven March", mesh)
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
actor.modifiers.new("Conducting rings", "ARMATURE").object = rig

counts = (90, 30, 70, 21, 68, 55)


def pose(name, t, p, key, beat):
    # The front third of the wall peels up first. When the jaws snap
    # closed the same wave is still travelling through the last legs.
    walk = float(name == "Move")
    idle = float(name == "Idle")
    wind = beat("Attack", 0.025, 0.338, 0.416, 0.584)
    bite = beat("Attack", 0.432, 41 / 70, 0.621, 0.978)
    hit = beat("Hit", 0, 0.19, 0.211, 0.742)
    shake = beat("Hit", 0.217, 0.481, 0.489, 0.946)
    display = beat("Victory", 0.011, 0.342)
    hail = display * sin(p * 2.54)
    fall = beat("Yield", 0.043, 0.507)
    key("Root")
    for j in range(N + 1):
        v = j / N
        phase = p + 1.338 * j
        late = 0.278 * (1 - v)
        wave = beat("Attack", 0.208 + late, 0.414 + late, 0.476 + late, 0.614 + late)
        wall = beat(
            "Attack", 0.389 + late, 0.574 + late, 0.592 + late, 0.918 + 0.082 * (1 - v)
        )
        ripple = beat("Hit", late, 0.201 + late, 0.224 + late, 0.704 + late)
        fold = beat("Yield", 0.374 * (1 - v), 0.614 + 0.354 * (1 - v))
        lead = ease((v - 0.694) / 0.306)
        brow = ease((v - 0.784) / 0.216)
        # Compression and reversal are delayed one ring at a time.
        x = 0.011 * idle * sin(p + v * pi) + 0.028 * walk * sin(phase)
        x += (-0.223 * wind + 0.157 * bite + 0.052 * wall) * lead + 0.058 * wave * (
            1 - lead
        )
        x += (
            -0.082 * ripple * sin(pi * v)
            + 0.039 * shake
            + 0.094 * hail * lead
            - 0.081 * fold * cos(pi * v)
        )
        d = 0.009 * walk * cos(phase) + 0.003 * idle * sin(p)
        d += (
            -0.112 * wind * lead
            + 0.189 * wall
            + 0.039 * bite * lead
            - 0.082 * hit * lead
            - 0.057 * display * lead
            + 0.032 * fold
        )
        z = 0.009 * idle * sin(p - v * pi) + 0.013 * walk * cos(phase) + 0.049 * wave
        z += (
            0.169 * wind * lead
            + 0.035 * bite * brow
            + 0.032 * ripple
            + 0.291 * display * lead
            + 0.025 * hail * brow
            - 0.049 * fold
        )
        pivot = Q(
            Z,
            0.039 * walk * cos(phase)
            + 0.038 * idle * sin(p + v * pi)
            - 0.409 * wind * lead
            - 0.332 * bite * brow
            + 0.164 * hit * lead
            + 0.18 * hail * brow
            + 0.117 * fold * v,
        )
        pivot @= Q(
            R,
            -0.043 * idle * sin(p) * lead
            - 0.224 * wind * lead
            - 0.029 * bite * lead
            + 0.113 * hit * lead
            - 0.477 * display * lead
            + 0.041 * fold,
        )
        pivot @= Q(
            F,
            0.045 * walk * sin(phase)
            + 0.12 * wind * lead
            - 0.139 * ripple
            - 0.098 * fold,
        )
        c = center(j)
        offset = P(x, d, z)
        key(thorax(j), pivot, offset)
        if j == N:
            continue

        for s in (-1, 1):
            n = "Leg.%d.%d" % (j, s)
            a, k, h, tip = legs[n]
            # Opposing steps lock their final link in world space.
            cycle = phase + (0.0 if s > 0 else pi)
            raise_foot = walk * max(0, sin(cycle)) ** 2
            slide = -0.056 * walk * cos(cycle)
            lift = 0.071 * raise_foot
            foot = P(0.009 * s * raise_foot, slide, lift)
            if name == "Attack":
                # Alternate footholds while the rush crosses the body.
                cycles = 5
                step = t * cycles + 0.5 * (s < 0) + 0.195 * j
                u = step % 1
                stride = ease((u - 0.38) / 0.62)

                def target(time):
                    def bump(a, b, c, d):
                        return ease((time - a) / (b - a)) - ease((time - c) / (d - c))

                    first = bump(0.025, 0.338, 0.416, 0.584)
                    last = bump(0.432, 41 / 70, 0.621, 0.978)
                    middle = bump(
                        0.389 + late,
                        0.574 + late,
                        0.592 + late,
                        0.918 + 0.082 * (1 - v),
                    )
                    return P(
                        (-0.223 * first + 0.157 * last + 0.052 * middle) * lead,
                        -0.112 * first * lead + 0.189 * middle + 0.039 * last * lead,
                        0,
                    )

                tap = sin(pi * stride) * ease(t * 10) * ease((1 - t) * 10)
                f = t + (0.322 - u) / cycles
                foot = target(f).lerp(target(f + 1 / cycles), stride) * ease(
                    t * 10
                ) * ease((1 - t) * 10) + P(0.017 * s * tap, 0, 0.066 * tap)
                foot += P(-0.021 * s * wind * lead, 0, 0.115 * wind * lead)
            if display:
                foot += P(
                    s * 0.024 * display * lead,
                    0.062 * display * lead,
                    (0.239 + 0.046 * sin(phase)) * display * lead,
                )
            if fold:
                scrape = ease((t - 0.418 * (1 - v) - 0.238 * (1 + s)) / 0.093)
                foot += P(
                    -0.059 * s * scrape, -0.026 * scrape, 0.031 * sin(pi * scrape)
                )
            goal = h + foot
            pivot_point = c + offset + pivot @ (a - c)
            diff = goal - pivot_point
            limit = (k - a).length + (h - k).length - 0.002
            if diff.length > limit:
                planar = diff - Z * diff.z
                radius = max(0, limit**2 - diff.z**2) ** 0.5
                goal = pivot_point + planar.normalized() * radius + Z * diff.z

            def solve(part, q):
                key(part, q @ pivot.inverted() if part.endswith(".Foot") else q)

            plant(legs, solve, n, pivot.inverted() @ (goal - c - offset) + c - h)
    for s in (-1, 1):
        n = "Probe." + str(s)
        whisk = (
            0.093 * idle * sin(p + s)
            + 0.091 * walk * sin(p)
            + 0.289 * wind
            + 0.241 * display
            + 0.087 * hail
            - 0.079 * fall
        )
        key(
            n,
            Q(Z, s * whisk - 0.234 * hit + 0.118 * shake)
            @ Q(
                right,
                -0.109 * idle * sin(2 * p + s)
                - 0.068 * walk * sin(p + s)
                - 0.237 * wind
                + 0.041 * bite
                - 0.189 * display
                - 0.091 * fall,
            ),
        )
        key(
            n + ".Flag",
            Q(
                Z,
                0.112 * idle * sin(p * 2 + s)
                + s
                * (
                    0.119 * walk * cos(p)
                    + 0.291 * hit
                    - 0.172 * shake
                    + 0.097 * hail
                    - 0.204 * bite
                ),
            )
            @ Q(
                right,
                0.097 * idle * sin(p + s)
                + 0.082 * walk * cos(p + s)
                + 0.286 * wind
                - 0.115 * bite
                + 0.178 * display,
            ),
        )
        gape = (
            0.14 * idle * (1 - cos(p * 2))
            + 0.102 * walk * (1 - cos(p))
            + 0.701 * wind
            + 0.294 * hit
            + 0.384 * display
            + 0.319 * hail
            + 0.093 * fall
        )
        key("Jaw." + str(s), Q(Z, s * gape) @ Q(right, -0.12 * gape))


bake(rig, counts, pose)
