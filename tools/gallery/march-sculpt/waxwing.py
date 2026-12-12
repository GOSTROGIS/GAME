"""Vault Waxwing. Run on the restored Hollow Abbey blend at 24 fps."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material
from mathutils import Matrix

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.find_armature().data.bones) == 8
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


F = Q(Z, 1.035) @ (-Y)
R = Q(Z, 1.035) @ X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


front = paint("Hollow Abbey", folder / "march-concepts/vault_waxwing.webp")
back = paint("Flight feathers", folder / "march-back-paintings/vault_waxwing-rear.webp")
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


wine = material("Burgundy", (0.094, 0.013, 0.012))
wax = material("Red wax", (0.179, 0.032, 0.025))
rim = material("Stamp", (0.291, 0.071, 0.044))
quill = material("Quill grey", (0.117, 0.089, 0.078))
gold = material("Old brass", (0.39, 0.214, 0.081))
gold.metallic = 0.66
gold.roughness = 0.394
wax.roughness = 0.327

# Folded remiges hang back from the shoulder. The frame rotates as a
# unit on the power stroke, and the outer primaries twist independently.
sides = (-1, 1)
pivot = P(0, 0, 0.891)
neck = P(0, 0.166, 1.092)
wings = {}
feet = {}
tethers = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = pivot
bones["Root"].tail = neck


def joint(n, a, b, parent):
    bn = bones.new(n)
    bn.head = a
    bn.tail = b
    bn.parent = bones[parent]


joint("Head", neck, P(0, 0.212, 1.244), "Root")
joint("Crest", P(0, 0.188, 1.277), P(0, -0.145, 1.293), "Head")
joint("Bill", P(0, 0.323, 1.211), P(0, 0.446, 1.224), "Head")
joint("Tail", P(0, -0.213, 0.724), P(0, -0.606, 0.419), "Root")
for s in sides:
    origin = P(0.164 * s, 0.167, 1.027)
    T = P(-0.052 * s, -0.73, -0.681).normalized()
    B = -s * T.cross(P(0.833 * s, -0.471, 0.428)).normalized()
    N = -s * B.cross(T)
    wings[s] = origin, T, B, N
    joint(f"Wing.{s}", origin, origin + T * 0.334, "Root")
    joint(f"Fan.{s}", origin + T * 0.334, origin + T * 0.818, f"Wing.{s}")
    for i, (u, v, l) in enumerate(
        [
            (0.015, -0.056, 0.135),
            (0.176, 0.087, 0.21),
            (0.352, -0.043, 0.173),
            (0.454, 0.164, 0.21),
            (0.707, 0.125, 0.211),
        ]
    ):
        p = origin + T * u + B * v + N * (0.107 - 0.049 * u)
        tethers[s, i] = p, l
        joint(
            f"Cord.{s}.{i}",
            p,
            p + l * (T * 0.671 - B * 0.742),
            f"Wing.{s}" if i < 3 else f"Fan.{s}",
        )
    a = P(0.091 * s, -0.054, 0.736)
    h = P(0.112 * s, -0.148, 0.559)
    k = P(0.125 * s, 0.008, 0.432)
    feet[s] = a, h, k
    joint(f"Thigh.{s}", a, h, "Root")
    joint(f"Shin.{s}", h, k, f"Thigh.{s}")
    joint(f"Foot.{s}", k, k + F * 0.128, f"Shin.{s}")
    joint(f"Lid.{s}", P(0.112 * s, 0.253, 1.232), P(0.124 * s, 0.248, 1.251), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
body = group("Root")
head = group("Head")


def plumage(row, w, art, source, tufts, palette):
    def surface(t, v):
        a = v * tau
        z, y, dx, dy = profile(row, t)
        out = R * sin(a) + F * cos(a)
        p = P(dx * sin(a), y + dy * cos(a), z) + out * 0.0026 * sin(13 * a + t * 6)
        x0, y0, sw, sh = source
        return p, w, uv(x0 + sw * sin(a) + 4 * sin(5 * t), y0 + sh * t + 3 * cos(a))

    grid(32, 52, surface, art)
    for _ in range(tufts):
        t, v = rng.uniform(0.084, 0.941), rng.random()
        p, _, _ = surface(t, v)
        d = R * sin(tau * v) + F * cos(tau * v)
        fl = 1 if w == body else 0.611
        tip = p + fl * (
            d * rng.uniform(0.009, 0.023)
            - Z * rng.uniform(0.019, 0.062)
            - F * rng.uniform(0.024, 0.066)
        )
        lock(
            p - d * 0.006,
            tip,
            fl * rng.uniform(0.005, 0.014),
            d,
            w,
            rng.choice(palette),
        )


plumage(
    [
        (0.568, -0.172, 0.018, 0.021),
        (0.622, -0.113, 0.143, 0.16),
        (0.731, -0.079, 0.199, 0.288),
        (0.846, 0.021, 0.244, 0.312),
        (0.989, 0.09, 0.215, 0.237),
        (1.084, 0.128, 0.15, 0.165),
        (1.166, 0.19, 0.102, 0.118),
        (1.19, 0.21, 0.026, 0.024),
    ],
    body,
    front,
    (471, 166, 16, -111),
    267,
    [rust, mink, quill, chestnut, silt, mink],
)
plumage(
    [
        (1.037, 0.171, 0.036, 0.041),
        (1.108, 0.188, 0.136, 0.138),
        (1.193, 0.212, 0.149, 0.151),
        (1.254, 0.224, 0.126, 0.124),
        (1.296, 0.211, 0.084, 0.079),
        (1.312, 0.198, 0.025, 0.023),
    ],
    head,
    front,
    (409, 81, 18, -56),
    141,
    [mink, quill, chestnut, silt, mink],
)
# Short hooked two-piece bill. A divided mask wraps from the cere
# behind each sunken eye, narrowing to a burnt umber ear tuft.
for upper in [True, False]:

    def bill(t, v):
        a = pi * v
        s = 1 if upper else -1
        span = (1 - t) ** 0.716
        z = 1.216 + 0.015 * sin(t * pi) - 0.016 * t**6
        p = P(
            0.055 * span * cos(a),
            0.306 + 0.171 * t,
            z + s * (0.003 + span * (0.056 if upper else 0.027) * sin(a)),
        )
        return (
            p,
            head if upper else group("Bill"),
            uv(465 + 31 * t, 24 + (3 if upper else 7) * sin(a)),
        )

    grid(19, 17, bill, front, upper)
    for side in [0, 1]:
        tube(
            lambda u: bill(u, side)[0],
            0.0028,
            head if upper else group("Bill"),
            seal,
            16,
            5,
        )
    grid(
        14,
        5,
        lambda t, v: (bill(t, 0)[0].lerp(bill(t, 1)[0], v), bill(t, 0)[1], (t, v)),
        ink,
        upper,
    )
for s in sides:
    lateral = R * s
    gaze = (lateral + 0.31 * F).normalized()
    tangent = (F - 0.31 * lateral).normalized()
    eye = P(0.129 * s, 0.256, 1.228)
    oval(
        eye - gaze * 0.014, tangent * 0.076, gaze * 0.022, Z * 0.042, seal, head, 24, 13
    )

    def mask(t, v):
        y = 0.249 + 0.113 * t
        x = 0.149 * (max(0.053, 1 - ((y - 0.214) / 0.155) ** 2) ** 0.5)
        return (
            P(s * x, y, 1.226 + (0.06 - 0.029 * t + 0.005 * sin(27 * t)) * (v - 0.5)),
            head,
            (t, v),
        )

    grid(13, 5, mask, ink, s < 0)
    for i in range(13):
        a = i / 12
        lock(
            eye + tangent * 0.041 + Z * (0.04 * a - 0.014),
            eye
            - F * (0.074 + 0.07 * a)
            + Z * (0.065 * a - 0.039)
            - lateral * (0.011 + 0.029 * a),
            0.011,
            gaze,
            head,
            ink if i % 2 else seal,
        )
    oval(
        eye + gaze * 0.005, tangent * 0.032, gaze * 0.021, Z * 0.031, ink, head, 25, 14
    )
    oval(
        eye + gaze * 0.017,
        tangent * 0.023,
        gaze * 0.011,
        Z * 0.023,
        honey,
        head,
        24,
        14,
    )
    oval(
        eye + gaze * 0.022, tangent * 0.018, gaze * 0.007, Z * 0.019, jet, head, 24, 13
    )
    for h, k, r in [(0.009, 0.009, 0.005), (0.003, 0.014, 0.002)]:
        oval(
            eye + gaze * 0.029 + tangent * h + Z * k,
            R * r,
            F * r,
            Z * r,
            shine,
            head,
            9,
            5,
        )
    lid = group(f"Lid.{s}")
    for j in (-1, 1):

        def arc(t):
            return (
                eye
                + gaze * (0.015 + 0.005 * sin(pi * t))
                + tangent * (0.029 * cos(pi * t))
                + Z * (j * 0.026 * sin(pi * t))
            )

        tube(arc, 0.0039, lid if j == 1 else head, chestnut, 24, 6)
    tube(
        lambda t: eye
        + tangent * (0.099 * t - 0.034)
        + Z * (-0.042 + 0.011 * t)
        - gaze * 0.004,
        0.0062,
        head,
        silt,
        14,
        6,
    )
    oval(P(0.036 * s, 0.393, 1.25), F * 0.017, lateral * 0.003, Z * 0.006, ink, head)
    for i in range(9):
        p = P(s * (0.004 + i * 0.006), 0.363 - i * 0.002, 1.212 - 0.001 * i)
        lock(
            p,
            p - F * 0.014 - Z * (0.091 - 0.007 * i),
            0.011,
            F,
            head,
            seal if i % 2 else charcoal,
        )
    for i in range(13):
        p = eye + tangent * (0.01 + 0.006 * i) - Z * 0.035 - gaze * 0.012
        lock(p, p - F * 0.046 - Z * 0.022, 0.005, gaze, head, mink if i % 3 else ivory)
# Streaming crest with a second fine rust filament at each edge.
for i in range(37):
    x = rng.uniform(-0.072, 0.072)
    p = P(x, 0.284 - rng.uniform(0.026, 0.096), 1.268 + rng.uniform(-0.008, 0.015))
    end = P(x * 1.81, -rng.uniform(0.117, 0.264), rng.uniform(1.107, 1.311))
    height = rng.uniform(0.033, 0.081)

    def plume(t):
        return p.lerp(end, t) + Z * height * sin(pi * t) + R * 0.004 * sin(6 * t)

    def wt(t):
        return mix("Head", "Crest", ease(t * 2.2))

    m = rng.choice([mink, rust, silt, chestnut, rim, quill, rim, wax])
    tube(plume, lambda u: 0.007 * (1 - u**1.46) + 0.0005, wt, m, 17, 5)
    tube(
        lambda u: plume(u) + Z * 0.006 * sin(pi * u),
        lambda u: 0.002 * (1 - 0.93 * u),
        wt,
        rim if i % 3 else ivory,
        17,
        4,
    )


def feather(a, b, across, out, width, w, art, red, shade):
    # Paired vanes cup around the rachis and split near the point.
    start = rng.uniform(-0.026, 0.018)
    notch = rng.uniform(0.64, 0.88)

    def vane(t, v):
        x = 2 * v - 1
        f = (0.399 + 0.65 * sin(t * pi * 0.815)) * (1 - 0.97 * t**7)
        f *= 1 - 0.17 * max(0, 1 - abs(t - notch) * 28) * abs(x)
        p = a.lerp(b, t) + across * (x * width * f + start * sin(t * pi))
        p += out * (width * (0.312 - 0.295 * abs(x)) * f + 0.028 * sin(t * pi))
        p += out * 0.0018 * sin(57 * t - 3 * abs(x))
        wt = w(t) if callable(w) else w
        # Paint from intact wing patches between the cords, reserving
        # the red terminal band for primaries and tail.
        xy = (
            uv(334 + 9 * x - 68 * t, 147 + 54 * t)
            if art == front
            else uv(303 + 11 * x + 31 * t, 157 + 63 * t)
        )
        if red and t > 0.821:
            xy = (
                uv(120 + 6 * x - 13 * (t - 0.821), 523 + 276 * (t - 0.821))
                if art == front
                else uv(431 + 6 * x, 516 + 233 * (t - 0.821))
            )
        return p, wt, xy

    grid(18, 8, vane, art, across.cross(b - a).dot(out) < 0)
    tube(
        lambda t: vane(t, 0.5)[0],
        lambda t: width * 0.043 * (1 - 0.84 * t),
        w,
        shade,
        13,
        4,
    )
    for j in range(5):
        u = 0.431 + j * 0.103
        x = 1 if j % 2 else -1
        tube(
            lambda t: vane(u + t * 0.066, 0.5 + x * t * 0.48)[0] + out * 0.0009,
            lambda t: 0.0011 * (1 - 0.65 * t),
            lambda t: vane(u + t * 0.066, 0.5)[1],
            shade,
            3,
            3,
        )


for i in range(-5, 6):
    x = i / 5
    feather(
        P(x * 0.09, -0.151, 0.711),
        P(x * 0.224, -0.772 + 0.161 * x * x, 0.098 + 0.233 * x * x),
        R,
        (Z - 0.711 * F).normalized(),
        0.073,
        group("Tail"),
        back,
        True,
        quill,
    )
for i in range(-3, 4):
    x = i / 3
    feather(
        P(x * 0.086, 0.046, 1.107),
        P(x * 0.16, -0.432, 0.684 + 0.151 * x * x),
        R,
        (Z - F).normalized(),
        0.056,
        body,
        back,
        False,
        mink,
    )
for s in sides:
    o, T, B, N = wings[s]

    def wing(t, b, h):
        return o + T * t + B * b + N * h

    def weight(u):
        return mix(f"Wing.{s}", f"Fan.{s}", ease((u - 0.26) / 0.17))

    oval(
        wing(0.172, 0, -0.061),
        T * 0.23,
        B * 0.132,
        N * 0.069,
        back,
        group(f"Wing.{s}"),
        28,
        14,
        uv(313, 189),
    )
    for j, (n, a, b, spread, h) in enumerate(
        [
            (12, 0.288, 1.041, 0.191, 0.012),
            (10, 0.154, 0.721, 0.193, 0.048),
            (9, 0.013, 0.482, 0.165, 0.081),
            (8, -0.066, 0.218, 0.121, 0.099),
        ]
    ):
        for i in range(n):
            x = 2 * i / (n - 1) - 1
            v = spread * x
            c = a + 0.029 * x * x
            d = b * (1 - 0.149 * x * x) + rng.uniform(-0.014, 0.018)
            start = wing(c, v * 0.645, h - 0.034 * x * x)
            end = wing(d, v * (1.421 if not j else 1.183), h - 0.071 * x * x)
            feather(
                start,
                end,
                B,
                N,
                0.058 if j < 2 else 0.051,
                lambda t: weight(c + (d - c) * t),
                back if i % 3 else front,
                j == 0,
                quill if i % 4 else mink,
            )
    for i in range(6):
        b = 0.044 * i - 0.121
        feather(
            wing(-0.061, b * 0.351, -0.016),
            wing(0.086, b, 0.11 - 0.039 * abs(b) / 0.121),
            B,
            N,
            0.038,
            group(f"Wing.{s}"),
            back,
            False,
            mink,
        )
    for i in range(5):
        p, length = tethers[s, i]
        n = f"Cord.{s}.{i}"
        w = group(n)
        pull = T * 0.671 - B * 0.742
        span = T * 0.742 + B * 0.671
        center = p + pull * length + N * 0.006
        oval(
            p,
            T * 0.021,
            B * 0.021,
            N * 0.006,
            gold,
            group(f"Wing.{s}" if i < 3 else f"Fan.{s}"),
        )
        oval(p + N * 0.005, T * 0.014, B * 0.014, N * 0.006, ink, w)
        for j in (-1, 1):

            def cord(t):
                return (
                    p.lerp(center - pull * 0.043, t)
                    + N * (0.002 + 0.011 * sin(pi * t) + 0.002 * cos(34 * t))
                    + span * (0.005 * j + 0.002 * sin(34 * t))
                )

            tube(cord, 0.0038, w, gold if j == 1 else mink, 24, 5)
        for j in range(4):
            oval(
                center - pull * (0.04 + 0.005 * j),
                N * 0.008,
                span * 0.011,
                pull * 0.004,
                gold,
                w,
                8,
                4,
            )
        # Five lobes stamped into the face and running drips below.
        oval(center, span * 0.054, pull * 0.055, N * 0.014, wax, w, 18, 9)
        for j in range(2):

            def ring(t):
                a = tau * t
                r = (0.047 if j == 0 else 0.033) + 0.002 * cos(7 * a)
                return center + N * 0.011 + r * (span * cos(a) + pull * sin(a))

            tube(ring, 0.006 if not j else 0.0025, w, rim if not j else wine, 32, 6)

        def stamp(t):
            r = 0.018 + 0.009 * sin(5 * tau * t)
            return center + N * 0.014 + r * (span * cos(tau * t) + pull * sin(tau * t))

        tube(stamp, 0.0031, w, rim, 50, 5)
        oval(center + N * 0.015, R * 0.006, F * 0.006, Z * 0.006, rim, w, 9, 5)
        for k in [-1, 1]:
            a = center + pull * 0.044 + span * 0.014 * k
            b = a + pull * rng.uniform(0.023, 0.052)
            tube(
                lambda t: a.lerp(b, t),
                lambda u: 0.006 * (1 - 0.422 * sin(pi * u)),
                w,
                wax,
                6,
                5,
            )
            oval(b, span * 0.006, pull * 0.009, N * 0.006, rim, w, 8, 5)
    a, h, k = feet[s]
    thigh = group(f"Thigh.{s}")
    shin = group(f"Shin.{s}")
    foot = group(f"Foot.{s}")
    tube(
        lambda t: a.lerp(h, t),
        lambda u: 0.087 * (1 - 0.794 * u),
        thigh,
        front,
        16,
        13,
        patch(441, 162, 13, 61),
    )
    oval(h, R * 0.027, F * 0.025, Z * 0.022, charcoal, shin)
    tube(
        lambda t: h.lerp(k, t), lambda u: 0.017 + 0.003 * cos(50 * u), shin, seal, 30, 9
    )
    oval(k, R * 0.032, F * 0.029, Z * 0.019, charcoal, foot)
    for i in (-1, 0, 1, 2):
        end = k + P(
            s * i * 0.067 if i != 2 else 0.018,
            0.122 - 0.027 * abs(i) if i != 2 else -0.079,
            -0.011,
        )
        tube(
            lambda t: k.lerp(end, t) + Z * 0.009 * sin(pi * t),
            lambda t: 0.011 + 0.002 * cos(24 * t),
            foot,
            charcoal,
            17,
            6,
        )
        tube(
            lambda t: end
            + (end - k).normalized() * 0.036 * sin(1.813 * t)
            - Z * 0.049 * t * t,
            lambda t: 0.009 * (1 - 0.918 * t),
            foot,
            ink,
            10,
            7,
        )
        for j in range(4):
            oval(
                k.lerp(end, 0.173 + 0.211 * j) + Z * 0.011,
                R * 0.011,
                F * 0.013,
                Z * 0.008,
                gloss,
                foot,
                8,
                4,
            )
mesh = bpy.data.meshes.new("Seals and remiges")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Vault Waxwing · Hollow Abbey", mesh)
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
actor.modifiers.new("Choir", "ARMATURE").object = rig

counts = (96, 36, 80, 20, 74, 65)


def pose(name, t, p, key, beat):
    flight = name == "Move"
    still = name == "Idle"
    beatwing = sin(3 * p + 0.06) * flight
    listen = beat("Idle", 0.101, 0.18, 0.293, 0.42) - beat(
        "Idle", 0.53, 0.679, 0.771, 0.901
    )
    bob = sin(2 * p) * still
    jump = beat("Attack", 0, 0.19, 0.39, 0.57)
    circle = beat("Attack", 0.13, 0.345, 0.401, 0.561)
    dive = beat("Attack", 0.362, 0.6, 0.6, 0.816)
    flap = beat("Attack", 0.053, 0.224, 0.617, 0.927)
    recover = beat("Attack", 0.613, 0.763, 0.805, 0.98)
    fold = beat("Attack", 0.311, 0.421, 0.463, 0.565)
    knock = beat("Hit", 0, 0.166, 0.21, 0.729)
    brace = beat("Hit", 0.205, 0.532, 0.579, 0.98)
    chant = beat("Victory", 0.021, 0.324, 0.554, 0.771)
    bow = beat("Victory", 0.543, 0.746, 0.813, 0.985)
    perch = beat("Victory", 0.779, 0.997)
    breakaway = beat("Yield", 0, 0.197, 0.281, 0.524)
    drop = beat("Yield", 0.203, 0.786)
    rest = beat("Yield", 0.566, 0.973)
    energy = 1 if flight or still else (1 - cos(p)) * 0.5
    altitude = (
        0.101 * still
        + 0.038 * bob
        + flight * (0.136 - 0.074 * cos(3 * p))
        + 0.748 * jump
        + 0.316 * recover
        + 0.147 * circle
        - 0.253 * dive
        + 0.134 * knock
        + 0.071 * brace
        + 0.172 * chant
        + 0.062 * perch
        + 0.183 * breakaway
        - 0.259 * drop
    )
    shift = P(
        0.059 * flight * sin(p)
        + 0.349 * circle
        - 0.137 * recover
        - 0.121 * knock
        + 0.156 * drop,
        0.018 * bob
        + 0.052 * flight * cos(3 * p)
        + 0.524 * circle
        + 1.354 * dive
        + 0.395 * recover
        - 0.18 * knock
        - 0.156 * chant
        + 0.165 * bow
        - 0.177 * drop,
        altitude,
    )
    yaw = (
        0.087 * listen
        + 0.103 * flight * sin(p)
        - 0.863 * circle
        + 0.277 * recover
        - 0.312 * knock
        + 0.35 * chant
        - 0.227 * bow
        - 0.54 * drop
    )
    roll = (
        0.148 * flight * cos(p)
        + 0.064 * listen
        - 0.529 * circle
        + 0.277 * recover
        + 0.412 * knock
        + 0.109 * chant
        - 0.112 * bow
        + 0.118 * drop
    )
    pitch = (
        0.038 * bob
        + 0.46 * flight
        + 0.083 * beatwing
        + 0.136 * circle
        + 0.527 * dive
        + 0.167 * recover
        - 0.151 * knock
        + 0.194 * brace
        - 0.181 * chant
        + 0.301 * bow
        - 0.135 * breakaway
        + 0.722 * drop
    )
    key("Root", Q(Z, yaw) @ Q(F, roll) @ Q(R, pitch), shift)
    key(
        "Head",
        Q(F, -0.64 * roll + 0.127 * listen)
        @ Q(Z, 0.411 * listen - 0.634 * yaw - 0.24 * knock + 0.313 * perch)
        @ Q(
            R,
            -0.324 * flight
            - 0.094 * bob
            + 0.384 * circle
            + 0.017 * dive
            - 0.238 * knock
            - 0.191 * chant
            + 0.194 * bow
            + 0.436 * rest,
        ),
    )
    key(
        "Crest",
        Q(
            R,
            0.147 * energy * sin(4 * p)
            + 0.277 * circle
            - 0.306 * dive
            + 0.27 * knock
            - 0.162 * rest,
        ),
    )
    key(
        "Bill",
        Q(
            R,
            0.139 * beat("Idle", 0.32, 0.359, 0.376, 0.414)
            + 0.142 * flight * (0.5 - 0.5 * cos(3 * p))
            + 0.416 * dive
            + 0.259 * knock
            + 0.376 * chant * (0.653 + 0.347 * cos(5 * p))
            + 0.155 * breakaway,
        ),
    )
    key(
        "Tail",
        Q(Z, -0.31 * yaw + 0.151 * energy * sin(2 * p))
        @ Q(
            R,
            0.036 * bob
            - 0.177 * flight
            + 0.18 * jump
            + 0.298 * dive
            + 0.273 * knock
            + 0.34 * chant
            + 0.195 * breakaway
            - 0.168 * drop,
        ),
    )
    for s in sides:
        # The outboard frame folds independently after each downstroke.
        o, T, B, N = wings[s]
        opening = (
            flight
            + 0.038 * still * (1 + sin(2 * p))
            + flap
            - 0.592 * fold
            + 0.314 * recover * (1 - flap)
            + 0.721 * knock
            + 0.263 * brace
            + 0.866 * chant
            + 0.072 * perch
            + 0.664 * breakaway
            + 0.214 * drop
            - 0.162 * rest
        )
        spread = Q(
            F,
            s
            * (
                0.122
                + 0.466 * beatwing
                + 0.078 * sin(p) * flight
                + 0.566 * dive
                + 0.291 * chant
                + 0.171 * knock
                + 0.456 * flap * cos(5 * p)
                + 0.055 * bob
            ),
        )
        steer = Q(
            Z,
            s
            * (
                -0.14
                + 0.126 * beatwing
                - 0.26 * circle
                - 0.197 * recover
                - 0.356 * drop
                + 0.864 * dive
            ),
        )
        extended = steer @ spread
        target = Matrix(
            [extended @ (R * s), extended @ (-F), extended @ Z]
        ).transposed()
        basis = Matrix([T, B, N]).transposed()
        rotation = (target @ basis.transposed()).to_quaternion()
        key(f"Wing.{s}", Q().slerp(rotation, min(1, opening)))
        key(
            f"Fan.{s}",
            Q(
                N,
                s
                * (
                    0.126 * energy * sin(3 * p)
                    - 0.116 * jump
                    - 0.221 * fold
                    + 0.215 * dive
                    + 0.159 * chant
                ),
            )
            @ Q(
                B,
                s
                * (
                    0.283 * flight * cos(3 * p)
                    - 0.294 * dive
                    + 0.091 * bob
                    + 0.201 * knock
                    + 0.121 * chant
                    + 0.184 * breakaway
                ),
            ),
        )
        for i in range(5):
            swing = (
                0.068 * energy * sin(3 * p - 0.516 * i)
                + 0.134 * beatwing
                + 0.353 * circle * sin(8 * p + i * 2.23)
                - 0.23 * dive
                + 0.183 * recover
                + 0.244 * knock
                + 0.056 * rest
            )
            key(
                f"Cord.{s}.{i}",
                Q(N, s * swing)
                @ Q(
                    B,
                    s
                    * (
                        0.042 * energy * cos(p - i)
                        + 0.145 * circle
                        + 0.092 * knock
                        + 0.105 * chant
                    ),
                ),
            )
        tuck = (
            0.691 * flight
            + 0.627 * jump
            + 0.549 * recover
            + 0.293 * knock
            + 0.466 * chant
            + 0.324 * breakaway
            + 0.223 * drop
        )
        key(
            f"Thigh.{s}",
            Q(R, tuck - 0.79 * dive + 0.062 * bob + 0.032 * perch - 0.655 * drop),
        )
        key(
            f"Shin.{s}",
            Q(R, 0.783 * tuck - 0.369 * dive + 0.125 * brace - 0.224 * drop),
        )
        key(
            f"Foot.{s}",
            Q(
                R,
                -0.147 * tuck
                + 0.638 * dive
                - 0.036 * bob
                + 0.219 * brace
                + 0.21 * drop,
            ),
        )
        blink = (
            beat("Idle", 0.264, 0.287, 0.291, 0.318)
            + beat("Move", 0.403, 0.462, 0.477, 0.527)
            + knock
            + fold
            + 0.47 * bow
            + rest
        )
        key(f"Lid.{s}", Q(), -Z * 0.032 * blink)


bake(rig, counts, pose)
