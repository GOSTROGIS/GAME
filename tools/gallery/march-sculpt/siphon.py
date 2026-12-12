"""Flue Siphon. Run on the restored Cinderward blend at 24 fps."""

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
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5911)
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


F = Q(Z, 0.456) @ (-Y)
R = Q(Z, 0.456) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Cinderward", folder / "march-concepts/flue_siphon.webp")
back = paint("Reverse fur", folder / "march-back-paintings/flue_siphon-rear.webp")
for m in (front, back):
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.677
ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Sable", (0.039, 0.022, 0.019))
gloss = material("Smoked fur", (0.071, 0.041, 0.031))
chestnut = material("Ear", (0.098, 0.051, 0.033))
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


def lock(p, q, r, d, w, m):
    strand = q - p
    side = strand.cross(d).normalized()
    if side.length < 0.5:
        side = strand.orthogonal().normalized()
    twist = rng.uniform(-0.641, 0.641)

    def sample(t, v):
        f = 2 * v - 1
        width = r * (0.449 + 0.662 * sin(pi * t)) * (1 - 0.958 * t**5)
        tip = (
            p.lerp(q, t)
            + d * width * (0.44 - 0.28 * abs(f))
            + side * width * (f + twist * t)
        )
        return tip, w, (t, v)

    grid(5, 3, sample, m)


red = material("Capillary", (0.129, 0.034, 0.022))
lip = material("Lip", (0.205, 0.079, 0.056))
tongue = material("Gullet", (0.068, 0.011, 0.009))
copper = material("Hammered edge", (0.33, 0.143, 0.064))
copper.metallic = 0.309
rust.metallic = 0.124
rust.roughness = 0.484

root = P(0, -0.041, 0.514)
chest = P(0, 0.016, 0.881)
neck = P(0, 0.064, 1.173)
head = P(0, 0.149, 1.271)
jaw = P(0, 0.255, 1.274)
tail = P(0, -0.168, 0.416)
limbs = {}
wings = {}
ears = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = chest


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Chest", chest, neck, "Root")
joint("Nape", neck, head, "Chest")
joint("Head", head, P(0, 0.398, 1.367), "Nape")
joint("Jaw", jaw, P(0, 0.39, 1.316), "Head")
joint("Tail", tail, P(0, -0.259, 0.091), "Root")
for s in (-1, 1):
    m = str(s)
    ear = P(0.099 * s, 0.161, 1.356)
    top = ear + P(0.172 * s, -0.008, 0.276)
    ears[s] = (ear, top)
    joint("Pipe." + m, ear, top, "Head")
    joint("Lip." + m, ear.lerp(top, 0.537), top, "Pipe." + m)
    joint("Lid." + m, P(0.081 * s, 0.306, 1.379), P(0.112 * s, 0.316, 1.39), "Head")
    a, k, h, toe = [
        P(x * s, d, z)
        for x, d, z in [
            (0.136, -0.015, 0.471),
            (0.263, 0.108, 0.373),
            (0.109, -0.024, 0.088),
            (0.167, 0.196, 0.01),
        ]
    ]
    n = "Leg." + m
    limbs[n] = a, k, h, toe
    joint(n, a, k, "Root")
    joint(n + ".Lower", k, h, n)
    joint(n + ".Foot", h, toe, n + ".Lower")
    shoulder, elbow, wrist = [
        P(s * x, d, z)
        for x, d, z in [
            (0.191, 0.041, 1.058),
            (0.317, -0.154, 0.762),
            (0.313, 0.112, 1.134),
        ]
    ]
    rays = [
        P(s * x, d, z)
        for x, d, z in [
            (0.313, 0.468, 0.559),
            (0.527, 0.324, 0.302),
            (0.639, 0.131, 0.057),
            (0.572, -0.127, 0.114),
            (0.399, -0.293, 0.218),
        ]
    ]
    wings[s] = shoulder, elbow, wrist, rays
    joint("Arm." + m, shoulder, elbow, "Chest")
    joint("Wing." + m, elbow, wrist, "Arm." + m)
    for j in range(5):
        a = elbow.lerp(rays[-1].lerp(limbs[n][0], 0.5), j / 4)
        joint("Pleat%d." % j + m, a, a + Z * 0.031, "Root")
    for j, tip in enumerate(rays):
        joint("Rib%d." % j + m, wrist, tip, "Wing." + m)
bpy.ops.object.mode_set(mode="OBJECT")


def bead(p, r, w, mat):
    oval(p, X * r, Y * r, Z * r, mat, w, 8, 6)


dark = [seal, ink, charcoal, umber, gloss, umber, gloss]
gold = [mink, rust, gloss, chestnut, umber]
# Narrow waist under the forelimbs, pronounced shoulders and an
# unbroken tuft that tapers down the back between the folded wings.
body = [
    (0.314, -0.121, 0.037, 0.044),
    (0.398, -0.071, 0.146, 0.136),
    (0.547, -0.03, 0.177, 0.191),
    (0.736, 0.001, 0.159, 0.152),
    (0.892, 0.033, 0.216, 0.176),
    (1.067, 0.05, 0.246, 0.19),
    (1.161, 0.061, 0.17, 0.156),
    (1.271, 0.134, 0.118, 0.135),
    (1.33, 0.188, 0.09, 0.091),
]


def flank(t, v):
    z, d, r, y = profile(body, t)
    a = v * tau
    out = R * sin(a) + F * cos(a)
    p = P(r * sin(a), d + y * cos(a), z)
    if t < 0.767:
        w = mix("Root", "Chest", ease((t - 0.362) / 0.221))
    else:
        w = mix("Chest", "Nape", ease((t - 0.767) / 0.152))
    return p, w, uv(314 + 53 * sin(a) + 16 * sin(11 * t), 392 - 193 * t + 12 * cos(a))


grid(64, 42, flank, back)


def tuft(p, w, out, up, size, r, shade):
    q = (
        p
        + up * size
        + out * rng.uniform(0.006, 0.036)
        + P(rng.uniform(-0.019, 0.019), rng.uniform(-0.015, 0.015), -0.004)
    )
    lock(p - out * 0.009, q, r, out, w, shade)


for j in range(883):
    t, v = rng.uniform(0.052, 0.996), rng.random()
    p, w, _ = flank(t, v)
    a = tau * v
    out = R * sin(a) + F * cos(a)
    light = cos(a) > 0.744 and t > 0.31 or cos(a) < -0.608 and t < 0.824
    grain = -Z + R * sin(a) * 0.211 * max(0, sin(7 * t))
    tuft(
        p,
        w,
        out,
        grain,
        rng.uniform(0.053, 0.14),
        rng.uniform(0.007, 0.019),
        rng.choice(gold if light and j % 3 == 0 else dark),
    )
    if j % 5 == 0:
        tube(
            lambda u: p
            + out * 0.029 * sin(u * pi)
            + grain * u * 0.152
            + R * 0.009 * sin(u * 8),
            lambda u: 0.0023 * (1 - 0.973 * u),
            w,
            rng.choice(gold),
            9,
            3,
        )


def tassel(u, v):
    axis = path([P(0, -0.119, 0.683), tail, P(0, -0.225, 0.268), P(0, -0.25, 0.083)], u)
    r = 0.091 * (1 - 0.816 * u**2)
    return (
        axis + (R * sin(v * tau) - F * cos(v * tau)) * r,
        mix("Root", "Tail", ease((u - 0.24) * 4)),
        uv(313 + 22 * cos(tau * v), 291 + 201 * u),
    )


grid(19, 17, tassel, back)
for i in range(183):
    u, v = rng.random() * 0.89, rng.random()
    p, w, _ = tassel(u, v)
    tuft(
        p,
        w,
        R * sin(tau * v) - F * cos(tau * v),
        -Z,
        0.112 - 0.057 * u,
        0.012,
        rng.choice(dark if i % 3 else gold),
    )

# Backward-sloping ankle, opposing toe, four narrow gripping toes.
for n, (a, k, h, toe) in limbs.items():
    s = 1 if a.dot(R) > 0 else -1
    for j, (first, end, r, part) in enumerate(
        [(a, k, 0.083, n), (k, h, 0.064, n + ".Lower")]
    ):
        w = group(part)
        tube(
            lambda u: first.lerp(end, u),
            lambda u: r * (0.812 + 0.312 * sin(pi * u) - 0.335 * u),
            w,
            front,
            14,
            15,
            patch(243, 374, 12, 69),
        )
        oval(
            first,
            R * r * 0.832,
            F * r * 0.871,
            Z * r * 0.927,
            back,
            w,
            14,
            10,
            uv(397, 461),
        )
        for i in range(8):
            out = R * cos(i * pi / 4) + F * sin(i * pi / 4)
            tube(
                lambda u: first.lerp(end, u)
                + out * r * (0.767 + 0.225 * sin(pi * u) - 0.347 * u),
                lambda u: 0.008 * (1 - 0.74 * u),
                w,
                gloss if i % 3 else chestnut,
                9,
                5,
            )
    w = group(n + ".Foot")
    oval(h, R * 0.047, F * 0.058, Z * 0.042, front, w, 13, 10, uv(260, 451))
    for j in range(5):
        f = j - 1.5
        end = (
            toe + P(f * 0.047 * s, -0.017 * f * f, -0.002)
            if j != 4
            else h + P(-s * 0.044, -0.11, -0.08)
        )
        knuckle = h.lerp(end, 0.685) + Z * 0.031
        line = [h, h.lerp(end, 0.387) - Z * 0.013, knuckle, end + Z * 0.023]
        tube(
            lambda u: path(line, u),
            lambda u: 0.023 * (1 - 0.48 * u),
            w,
            front,
            14,
            8,
            patch(259, 441, 11, 26),
        )
        bead(knuckle, 0.019, w, chestnut)
        tube(
            lambda u: line[-1].lerp(end - Z * 0.006, u)
            + F * (0.018 if j != 4 else -0.012) * sin(pi * u),
            lambda u: 0.011 * (1 - 0.865 * u),
            w,
            mink,
            8,
            6,
        )
        oval(end - Z * 0.005, X * 0.002, Y * 0.002, Z * 0.003, umber, w, 6, 4)


def finger(s, wrist, rays, i, u):
    p = wrist.lerp(rays[i], u)
    p += P(s * (0.061 + 0.012 * i), 0.026 * cos(0.73 * i), -0.054) * sin(u * pi)
    return p + F * 0.019 * sin(3 * pi * u)


# Five independently splayed fingers. The scalloped membrane has the
# exact same weights as its bordering spars along each attachment.
for s, (shoulder, elbow, wrist, rays) in wings.items():
    m = str(s)
    humerus = "Arm." + m
    radius = "Wing." + m
    names = ["Rib%d." % i + m for i in range(len(rays))]
    for a, b, name, r in [
        (shoulder, elbow, humerus, 0.073),
        (elbow, wrist, radius, 0.04),
    ]:
        w = group(name)
        tube(
            lambda u: a.lerp(b, u),
            lambda u: r * (0.847 + 0.147 * sin(pi * u) - 0.429 * u),
            w,
            back,
            17,
            12,
            patch(201, 231, 11, 74),
        )
        oval(a, R * r, F * r, Z * r, front, w, 14, 9, uv(209, 223))
        for j in range(4):
            offset = s * R * cos(pi * j / 3) + F * sin(pi * j / 3)
            tube(
                lambda u: a.lerp(b, u) + offset * r * (0.732 - 0.368 * u),
                lambda u: r * (0.152 - 0.113 * u),
                w,
                rust if j == 2 else gloss,
                12,
                5,
            )
    bead(wrist, 0.032, group(radius), gloss)
    tube(
        lambda u: wrist + P(s * 0.029 * u, 0.089 * u, 0.05 * sin(pi * u) - 0.039 * u),
        lambda u: 0.016 * (1 - 0.956 * u),
        group(radius),
        mink,
        9,
        7,
    )

    def rib(i, u):
        return finger(s, wrist, rays, i, u)

    for i, tip in enumerate(rays):
        w = group(names[i])
        base = 0.022 - 0.0013 * i
        tube(
            lambda u: rib(i, u),
            lambda u: base * (1 - 0.762 * u + 0.128 * cos(tau * u * 3)),
            w,
            back,
            28,
            10,
            patch(194, 259, 7, 114),
        )
        for side in (-1, 1):
            tube(
                lambda u: rib(i, u)
                + R * s * base * 0.811 * (1 - 0.737 * u)
                + F * side * 0.007,
                lambda u: 0.0048 * (1 - 0.76 * u),
                w,
                chestnut if side < 0 else rust,
                22,
                5,
            )
        for k in (0.32, 0.648):
            p = rib(i, k)
            bead(p, base * (1.29 - 0.681 * k), w, chestnut)
            tube(
                lambda u: p + P(s * 0.021 * u, 0.009, 0.011 * sin(pi * u) - 0.027 * u),
                lambda u: 0.009 * (1 - 0.958 * u),
                w,
                mink,
                6,
                5,
            )

    def section(i, t, v):
        # Contract the trailing hem toward the wrist and bag the
        # central red leather into shallow tension folds.
        scallop = (0.218 if i == 0 else 0.149) * sin(pi * v) ** 0.862
        u = t - t**3 * (scallop + 0.016 * sin(15 * v) * sin(pi * v))
        p = rib(i, u).lerp(rib(i + 1, u), v)
        out = R * s + F * (0.76 - 0.493 * i)
        p += out * sin(pi * u) * sin(pi * v) * (0.022 + 0.009 * sin(v * 17 + u * 5))
        p += Z * 0.009 * sin(pi * v) * sin(17 * t + 2 * v)
        return (
            p,
            mix(names[i], names[i + 1], v),
            uv(168 + 34 * v + 7 * i + 13 * sin(pi * t), 288 + 82 * t + 11 * v),
        )

    for i in range(4):
        grid(29, 14, lambda t, v: section(i, t, v), front, s > 0)
        tube(
            lambda u: section(i, 1, u)[0],
            0.0047,
            lambda u: section(i, 1, u)[1],
            gloss,
            16,
            5,
        )
        for j in range(6):
            start = rng.uniform(0.247, 0.814)
            edge = j % 2
            extent = rng.uniform(0.147, 0.421)

            def vein(u):
                v = edge + (1 - 2 * edge) * (extent * u + 0.018 * sin(8 * u) * u)
                return section(i, start + 0.174 * u, v)

            tube(
                lambda u: vein(u)[0],
                lambda u: 0.0036 * (1 - 0.911 * u),
                lambda u: vein(u)[1],
                red if j % 3 else umber,
                10,
                4,
            )

    # The posterior web creases at the elbow. Control its center line
    # explicitly so that a folded forearm does not pinch off the sail.
    def web(t, v):
        thigh = limbs["Leg." + m][0]
        outer = rib(4, t)
        inner = shoulder.lerp(thigh, t) - F * 0.082 * sin(pi * t)
        middle = outer.lerp(inner, 0.5) + Z * 0.073 * t**3 - F * 0.041 * sin(t * pi)
        middle = middle.lerp(elbow, (1 - t) ** 3)
        p = outer.lerp(middle, 2 * v) if v < 0.5 else middle.lerp(inner, 2 * v - 1)
        p -= F * 0.031 * sin(pi * t) * sin(2 * pi * v) ** 2
        j = min(3, int(t * 4))
        fac = 4 * t - j
        mid = 1 - abs(2 * v - 1)
        weight = [
            ("Pleat%d." % j + m, mid * (1 - fac)),
            ("Pleat%d." % (j + 1) + m, mid * fac),
        ]
        if v < 0.5:
            weight.append((names[4], 1 - mid))
        else:
            weight.extend([("Chest", (1 - mid) * (1 - t)), ("Root", (1 - mid) * t)])
        return p, weight, uv(212 + 31 * v, 332 + 105 * t)

    grid(24, 16, web, back, s < 0)
    tube(lambda v: web(1, v)[0], 0.005, lambda v: web(1, v)[1], charcoal, 16, 5)
    tube(
        lambda t: web(t, 0.5)[0],
        lambda t: 0.01 * (1 - 0.826 * t),
        lambda t: web(t, 0.5)[1],
        gloss,
        24,
        6,
    )

# Flared copper-lined ear canals, each swept around a widening cone.
# Their outside follows the rear painting. The interior is a second
# concentric surface, darkening to a recessed throat with radial folds.
for s, (a, b) in ears.items():
    m = str(s)
    d = (b - a).normalized()
    u = F.cross(d).normalized()
    v = d.cross(u)

    def canal(t, q, inner=False):
        theta = tau * q
        r = (
            0.072
            + 0.023 * t
            + 0.011 * sin(3 * pi * t)
            + 0.01 * t
            + 0.012 * cos(4.81 * t)
        )
        r *= 1 + 0.037 * cos(theta * 3 + 4 * t) + 0.021 * sin(theta * 13 + t)
        if inner:
            r -= 0.013 + 0.015 * (1 - t)
        radial = u * cos(theta) + v * sin(theta)
        p = a.lerp(b, t) + radial * r + F * (0.019 * sin(pi * t) + 0.027 * t * t)
        p += d * (0.01 * sin(theta * 4) * t - 0.028 * t * sin(theta))
        p += Z * 0.011 * sin(pi * t) * cos(5 * theta)
        w = mix("Pipe." + m, "Lip." + m, ease((t - 0.368) * 3.5))
        return p, w, uv(248 + 38 * t + 12 * cos(theta), 92 + 16 * sin(theta) - 37 * t)

    grid(26, 36, canal, back)
    grid(22, 36, lambda t, v: canal(t, v, True), ink, True)
    oval(a + F * 0.012, u * 0.084, v * 0.084, d * 0.017, ink, group("Pipe." + m), 21, 7)
    for i in range(3):
        t = (0.513, 0.853, 1)[i]
        tube(
            lambda q: canal(t, q)[0],
            0.005 if i < 2 else 0.009,
            lambda q: canal(t, q)[1],
            umber if i < 2 else copper,
            37,
            7,
        )
    for j in range(12):
        q = j / 12
        tube(
            lambda t: canal(t, q)[0],
            lambda t: 0.003 + 0.0013 * cos(t * 8),
            lambda t: canal(t, q)[1],
            gloss if j % 3 else rust,
            13,
            5,
        )
        tube(
            lambda t: canal(0.46 + 0.54 * t, q, True)[0],
            lambda t: 0.003 * (1 + t),
            lambda t: canal(0.46 + 0.54 * t, q, True)[1],
            charcoal,
            9,
            4,
        )
        p, w, _ = canal(1, q)
        bead(p, 0.0085, w, mink if j % 4 == 0 else rust)
    # Pinna curves from the root of the pipe down into the cheek.
    p = a + F * 0.057 - Z * 0.018
    w = group("Pipe." + m)
    oval(p, R * 0.081, F * 0.038, Z * 0.089, red, w, 16, 11)
    oval(p + F * 0.032, R * 0.051, F * 0.013, Z * 0.059, ink, w, 13, 9)
    tube(
        lambda t: p + R * 0.061 * cos(t * tau) + Z * 0.073 * sin(t * tau) + F * 0.034,
        0.008,
        w,
        lip,
        19,
        6,
    )

# A short wedge of a face with a divided leaf nose, reflective eyes,
# exposed incisors and pale whiskers radiating from the muzzle.
skull = group("Head")
chin = group("Jaw")
oval(
    P(0, 0.204, 1.327),
    R * 0.146,
    F * 0.159,
    Z * 0.13,
    back,
    skull,
    28,
    17,
    uv(311, 126),
)
oval(
    P(0, 0.305, 1.343),
    R * 0.087,
    F * 0.133,
    Z * 0.061,
    front,
    skull,
    19,
    13,
    uv(342, 127),
)
oval(
    P(0, 0.331, 1.272),
    R * 0.077,
    F * 0.103,
    Z * 0.037,
    front,
    chin,
    22,
    13,
    uv(344, 146),
)
oval(P(0, 0.348, 1.299), R * 0.076, F * 0.092, Z * 0.027, tongue, chin, 22, 11)
oval(P(0, 0.356, 1.315), R * 0.069, F * 0.088, Z * 0.022, ink, skull, 18, 10)
oval(P(0, 0.375, 1.292), R * 0.051, F * 0.059, Z * 0.013, lip, chin, 18, 10)
for s in (-1, 1):
    m = str(s)
    out = (R * s + F * 0.832).normalized()
    span = (F - R * s * 0.832).normalized()
    eye = P(0.093 * s, 0.321, 1.382)
    oval(eye, span * 0.048, out * 0.028, Z * 0.04, ink, skull, 18, 11)
    oval(eye + out * 0.015, span * 0.035, out * 0.025, Z * 0.03, honey, skull, 17, 11)
    oval(eye + out * 0.021, span * 0.031, out * 0.026, Z * 0.028, jet, skull, 19, 13)
    bead(eye + out * 0.044 + Z * 0.011 - span * 0.005, 0.005, skull, shine)
    bead(eye + out * 0.044 + Z * 0.004 + span * 0.007, 0.0024, skull, ivory)

    def brow(t):
        return (
            eye
            + span * (t - 0.5) * 0.107
            + Z * (0.014 + 0.021 * sin(t * pi) - 0.019 * t)
            + out * 0.016
        )

    tube(
        brow,
        lambda t: 0.007 + 0.007 * sin(pi * t),
        skull,
        front,
        18,
        8,
        patch(319, 103, 6, 11),
    )
    tube(
        lambda t: eye
        + span * 0.083 * (t - 0.5)
        + out * 0.018
        - Z * 0.028 * sin(t * pi),
        0.005,
        skull,
        chestnut,
        15,
        6,
    )
    oval(
        eye + out * 0.027 + Z * 0.024,
        span * 0.032,
        out * 0.015,
        Z * 0.011,
        umber,
        group("Lid." + m),
    )
    for j in range(19):
        p = brow(rng.random())
        lock(
            p,
            p + P(0.014 * s, -0.041, rng.uniform(0.004, 0.037)),
            0.004,
            out,
            skull,
            rng.choice(gold),
        )
    # Muzzle is bilobed and raised, with a rim around each nostril.
    oval(
        P(0.041 * s, 0.367, 1.344),
        R * 0.042,
        F * 0.063,
        Z * 0.034,
        front,
        skull,
        18,
        10,
        uv(349, 122),
    )
    p = P(0.021 * s, 0.423, 1.369)
    slant = (Z - R * s * 0.531 - F * 0.368).normalized()
    across = (R + Z * s * 0.342).normalized()
    oval(p, across * 0.024, F * 0.018, slant * 0.031, lip, skull, 16, 10)
    oval(p + F * 0.018, across * 0.012, F * 0.006, slant * 0.019, ink, skull, 16, 10)
    tube(
        lambda t: p
        + across * 0.014 * cos(tau * t)
        + slant * 0.021 * sin(tau * t)
        + F * 0.019,
        0.004,
        skull,
        chestnut,
        19,
        6,
    )
    tube(
        lambda t: p + P(s * (0.021 - 0.047 * t), 0.013 - 0.02 * t, 0.014 + 0.047 * t),
        lambda t: 0.006 * (1 - 0.89 * t),
        skull,
        lip,
        11,
        6,
    )
    for j in range(114):
        q = rng.uniform(0.16, 2.718)
        a = rng.uniform(0.573, 2.906)
        normal = P(s * sin(a) * sin(q), cos(a) * sin(q), cos(q))
        point = P(
            s * 0.144 * sin(a) * sin(q),
            0.204 + 0.156 * cos(a) * sin(q),
            1.327 + 0.128 * cos(q),
        )
        tuft(
            point,
            skull,
            normal,
            -F + Z * (0.47 * cos(q)),
            rng.uniform(0.035, 0.061),
            0.007,
            rng.choice(dark if j % 3 else gold),
        )
    for i in range(43):
        p = P(
            s * rng.uniform(0.083, 0.125),
            rng.uniform(0.239, 0.288),
            rng.uniform(1.263, 1.345),
        )
        tuft(
            p,
            skull,
            out,
            -Z - F * 0.5,
            rng.uniform(0.036, 0.075),
            0.007,
            rng.choice(gold),
        )
    for i in range(11):
        p = P(0.059 * s, 0.403 - 0.008 * (i % 4), 1.331 + 0.006 * (i % 3))
        delta = P(
            rng.uniform(0.089, 0.172) * s,
            rng.uniform(-0.105, 0.034),
            rng.uniform(-0.127, 0.037),
        )
        tube(
            lambda t: p + delta * t + Z * 0.013 * sin(pi * t),
            lambda t: 0.0015 * (1 - 0.908 * t),
            skull,
            mink if i % 3 else ivory,
            11,
            4,
        )
    for low in (True, False):
        w = chin if low else skull

        def gum(q):
            return P(
                s * 0.074 * sin(q * 1.471),
                0.429 - 0.085 * q * q,
                (1.284 if low else 1.326) + 0.005 * cos(q * 7),
            )

        tube(gum, 0.008, w, lip, 17, 6)
        for j in range(6):
            q = 0.09 + 0.165 * j
            a = gum(q)
            length = (0.017 + 0.004 * sin(j)) if j != 2 else (0.031 if low else 0.047)
            delta = P(0.005 * s, 0.011 if low else 0.004, length if low else -length)
            tube(
                lambda u: a + delta * u + F * 0.006 * sin(pi * u),
                lambda u: (0.009 if j == 2 else 0.006) * (1 - 0.935 * u),
                w,
                ivory,
                8,
                6,
            )
tube(
    lambda t: P(0, 0.448 - 0.019 * t, 1.353 + 0.058 * t),
    lambda u: 0.007 * (1 - 0.72 * u),
    skull,
    rust,
    11,
    7,
)

# Soot-stiff ruff, with a second grain across each scapula and the
# small windswept crest between the two pipes.
for i in range(232):
    t = rng.uniform(0.597, 0.944)
    v = rng.random()
    p, w, _ = flank(t, v)
    d = F * cos(tau * v) + R * sin(tau * v)
    tuft(
        p + d * 0.012,
        w,
        d,
        R * sin(tau * v) * 0.621 - Z,
        rng.uniform(0.061, 0.103),
        0.011,
        rng.choice(gold if i % 3 == 0 else dark),
    )
for i in range(115):
    a = rng.uniform(-1.132, 1.132)
    b = rng.uniform(-1.541, 1.541)
    out = P(sin(a) * cos(b), sin(b), cos(b) * cos(a))
    p = P(
        0.146 * sin(a) * cos(b), 0.203 + 0.153 * sin(b), 1.327 + 0.132 * cos(b) * cos(a)
    )
    tuft(
        p,
        skull,
        out,
        -F + Z * 0.232,
        rng.uniform(0.022, 0.062),
        0.005,
        rng.choice(gold if i % 4 == 0 else dark),
    )
mesh = bpy.data.meshes.new("Pipes and patagia")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Flue Siphon · Cinderward", mesh)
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
actor.modifiers.new("Vault and flare", "ARMATURE").object = rig


def pose(name, t, p, key, beat):
    still = float(name == "Idle")
    air = float(name == "Move")
    f = t * 68
    breath = sin(2 * p) * still
    listen = beat("Idle", 0.117, 0.36, 0.494, 0.817)
    ear = beat("Attack", 0.018, 0.171, 0.356, 0.652)
    crouch = beat("Attack", 0.042, 0.165, 0.19, 0.249)
    leap = beat("Attack", 0.161, 0.298, 0.517, 0.701)
    strike = beat("Attack", 0.402, 0.573, 0.602, 0.738)
    settle = beat("Attack", 0.562, 0.619, 0.654, 0.748)
    retreat = beat("Attack", 0.678, 0.766, 0.846, 0.962)
    turn = beat("Hit", 0, 0.194, 0.256, 0.726)
    stagger = beat("Hit", 0.233, 0.542, 0.61, 1)
    show = beat("Victory", 0.043, 0.292, 0.704, 0.97)
    cry = beat("Victory", 0.237, 0.456, 0.543, 0.791)
    strut = beat("Victory", 0.673, 0.984)
    bow = beat("Yield", 0.023, 0.65)
    close = beat("Yield", 0.371, 0.992)

    # Two separate arcs. Contact occurs at frame 40, then a short
    # recoil hop brings the toes back to their perch.
    u = max(0, min(1, (f - 17) / 23))
    v = max(0, min(1, (f - 48) / 14))
    height = 4.74 * u * (1 - u) + 1.25 * v * (1 - v) if name == "Attack" else 0
    advance = 1.289 * (ease(u * u) - ease(v)) if name == "Attack" else 0
    height += air * (0.673 - 0.106 * cos(p * 2 - 0.84))
    travel = P(0.071 * air * sin(p), advance, height)
    compress = P(
        0.012 * breath - 0.052 * turn + 0.024 * strut,
        -0.048 * crouch - 0.051 * turn - 0.037 * bow,
        0.008 * breath
        - 0.074 * crouch
        - 0.096 * settle
        - 0.053 * stagger
        - 0.078 * bow,
    )
    key("Root", Q(), travel + compress)
    pitch = (
        0.657 * air
        + 0.187 * crouch
        + 0.421 * strike
        + 0.124 * settle
        - 0.191 * turn
        + 0.106 * stagger
        - 0.138 * show
        + 0.534 * bow
    )
    body = (
        Q(R, pitch)
        @ Q(
            Z,
            0.127 * listen
            + 0.084 * air * sin(p)
            - 0.224 * turn
            - 0.188 * strut
            + 0.09 * bow,
        )
        @ Q(F, 0.103 * air * cos(p) + 0.199 * turn)
    )
    key("Chest", body)
    key(
        "Nape",
        Q(
            R,
            -0.038 * breath
            - 0.247 * air
            - 0.158 * ear
            + 0.248 * strike
            + 0.182 * turn
            - 0.113 * cry
            + 0.204 * bow,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.338 * listen
            - 0.129 * ear
            - 0.319 * turn
            + 0.235 * stagger
            + 0.384 * strut
            + 0.299 * close,
        )
        @ Q(
            R,
            0.089 * listen
            - 0.216 * air
            + 0.194 * crouch
            + 0.164 * strike
            - 0.256 * turn
            - 0.157 * cry
            + 0.293 * close,
        )
        @ Q(F, -0.248 * listen + 0.111 * turn - 0.224 * strut - 0.137 * close),
    )
    key(
        "Jaw",
        Q(
            R,
            0.026 * breath + 0.041 * air + 0.398 * strike + 0.141 * turn + 0.485 * cry,
        ),
    )
    key(
        "Tail",
        Q(
            R,
            0.116 * breath
            - 0.464 * air
            - 0.329 * leap
            - 0.14 * retreat
            - 0.193 * turn
            + 0.172 * show,
        )
        @ Q(F, 0.218 * listen + 0.09 * air * sin(p)),
        -Z * compress.z,
    )
    blink = (
        beat("Idle", 0.516, 0.545, 0.577, 0.606)
        + beat("Hit", 0.004, 0.113, 0.332, 0.555)
        + close
    )
    # Angled takeoff stroke, braked at the bottom of the plunge.
    spread = (
        0.023 * still * (1 + sin(p))
        + 0.99 * air
        + 0.221 * crouch
        + 0.873 * leap
        + 0.076 * strike
        + 0.22 * settle
        + 0.431 * retreat
        + 0.448 * turn
        + 0.161 * stagger
        + 0.962 * show
        + 0.177 * bow
    )
    flap = (
        0.522 * air * sin(2 * p)
        + leap * (0.37 * cos((f - 18) * 0.337))
        + 0.339 * strike
        - 0.112 * settle
        + 0.194 * retreat
        + 0.17 * turn
        + 0.132 * show * sin(p * 3)
    )
    for s, (shoulder, elbow, wrist, rays) in wings.items():
        m = str(s)
        key("Lid." + m, Q(), P(0.006 * s, 0.005, -0.024) * blink)
        prick = beat(
            "Idle",
            0.103 + 0.04 * s,
            0.214 + 0.04 * s,
            0.315 + 0.04 * s,
            0.482 + 0.04 * s,
        )
        key(
            "Pipe." + m,
            Q(
                F,
                s
                * (
                    0.142 * prick
                    - 0.219 * air
                    - 0.544 * ear
                    + 0.275 * turn
                    - 0.361 * show
                    - 0.745 * bow
                ),
            )
            @ Q(
                R,
                0.051 * breath - 0.266 * air - 0.205 * ear - 0.361 * turn - 0.461 * bow,
            ),
        )
        key(
            "Lip." + m,
            Q(
                F,
                s
                * (
                    -0.104 * prick
                    + 0.073 * air * sin(p * 2)
                    - 0.317 * ear
                    + 0.108 * turn
                    - 0.193 * cry
                    - 0.364 * bow
                ),
            ),
        )
        # Independent shoulder, radius, and five phalanges. Resolve
        # their rotations in chest space so the web stays continuous.
        extension = spread * (1 + 0.036 * s * air * sin(p))
        lift = Q(F, s * flap)
        a = elbow - shoulder
        b = wrist - elbow
        arm = lift @ a.rotation_difference(
            a.lerp(P(0.364 * s, -0.079, 0.021), extension)
        )
        lower = lift @ b.rotation_difference(
            b.lerp(P(0.431 * s, 0.099, 0.056), extension)
        )
        key("Arm." + m, arm)
        key("Wing." + m, arm.inverted() @ lower)
        for j in range(5):
            bend = (1.77, 1.614, 1.336, 0.997, 0.612)[j] * extension
            fan = (-0.266, -0.119, 0.068, 0.334, 0.534)[j] * extension
            flex = 0.129 * air * cos(p * 2 - 0.21 * j) + 0.115 * leap * sin(
                0.337 * f - 0.27 * j
            )
            absolute = lift @ Q(Z, s * fan) @ Q(F, s * (bend + flex))
            key("Rib%d." % j + m, lower.inverted() @ absolute)
        elbow_delta = body @ ((shoulder - chest) + arm @ (elbow - shoulder)) - (
            elbow - chest
        )
        wrist_delta = elbow_delta + (body @ lower) @ (wrist - elbow) - (wrist - elbow)
        for j in range(5):
            u = j / 4
            d = finger(s, wrist, rays, 4, u) - wrist
            edge = wrist_delta + (body @ absolute) @ d - d
            inside = (body @ (shoulder - chest) - (shoulder - chest)) * (1 - u)
            translation = edge.lerp(inside, 0.5).lerp(elbow_delta, (1 - u) ** 3)
            key("Pleat%d." % j + m, Q(), translation)
        # Keep both perching feet anchored through the crouch. The
        # feet fold up on the ascent, then open for the landing.
        n = "Leg." + m
        tuck = (
            air
            + 0.784 * beat("Attack", 0.25, 0.34, 0.423, 0.541)
            + 0.418 * beat("Attack", 0.706, 0.793, 0.81, 0.911)
        )
        step = beat("Hit", 0.067, 0.259, 0.352, 0.653) if s < 0 else 0
        goal = P(
            0.041 * s * tuck, -0.165 * tuck - 0.063 * step, 0.193 * tuck + 0.091 * step
        )

        def solve(part, q):
            key(part, q @ Q(R, 0.342 * tuck) if part.endswith(".Foot") else q)

        plant(limbs, solve, n, goal - compress)


bake(rig, (84, 28, 68, 20, 72, 54), pose)
