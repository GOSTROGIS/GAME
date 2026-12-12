"""Mortar Slug. Hearthmere Underways | collapsed brick vault and peristaltic glide."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 46857
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(3245)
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


front = paint("Wet mantle", folder / "march-concepts/mortar_slug.webp")
rear = paint("Pedal folds", folder / "march-back-paintings/mortar_slug-rear.webp")
brick = paint("Kiln brick", folder / "march-concepts/mortar_slug.webp")
vault = paint("Old lime", folder / "march-back-paintings/mortar_slug-rear.webp")


def tex(x, y):
    return (x / 560, 1 - y / 560)


for m in (front, rear):
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.271
    shader.inputs["Specular IOR Level"].default_value = 0.294
lime = material("Chipped mortar", (0.251, 0.179, 0.129))
dry = material("Chalk dust", (0.44, 0.319, 0.237))
earth = material("Dark seams", (0.053, 0.031, 0.018))
moss = material("Sewer moss", (0.089, 0.071, 0.023))
tip = material("New moss", (0.183, 0.139, 0.041))
eye = material("Eye", (0.064, 0.033, 0.018))
ink = material("Pupil", (0.004, 0.003, 0.002))
iris = material("Iris", (0.518, 0.283, 0.127))
light = material("Reflection", (0.997, 0.953, 0.866))
slime = material("Damp lip", (0.202, 0.129, 0.081))
web = material("Wet seam", (0.018, 0.009, 0.005))
water = material("Mucus", (0.306, 0.239, 0.191))
for m in (water, web, slime, ink, eye):
    m.roughness = 0.094
water.use_nodes = True
water.surface_render_method = "BLENDED"
water.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.601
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
head = V((0, -0.893, 0.762))
root = V((0, 0.119, 0.332))
shell = V((0, 0.149, 0.691))
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.201
joint("Vault", shell, shell + Z * 0.547)
joint("Head", head, head - Y * 0.211)
joint("Wetline", V((0, -0.432, 0.014)), V((0, -0.914, 0.014)))
for i in range(10):
    p = V((0, 1.026 - i * 0.211, 0.119))
    joint(f"Fold.{i}", p, p - Y * 0.177)
for s in sides:
    x = X * s
    k = f".{s}"
    joint("Arm" + k, x * 0.297 - Y * 0.205 + Z * 0.363, x * 0.489 - Y * 0.46 + Z * 0.13)
    joint(
        "Palm" + k,
        x * 0.489 - Y * 0.46 + Z * 0.13,
        x * 0.546 - Y * 0.71 + Z * 0.077,
        "Arm" + k,
    )
    p = head + x * 0.123 - Y * 0.046 + Z * 0.091
    q = p + x * 0.095 - Y * 0.089 + Z * 0.307
    joint("Feeler" + k, p, q, "Head")
    joint("Tip" + k, q, q - Y * 0.033, "Feeler" + k)
    joint(
        "Palp" + k,
        head + x * 0.127 - Y * 0.126,
        head + x * 0.234 - Y * 0.253 - Z * 0.116,
        "Head",
    )
    joint(
        "Drip" + k,
        head + x * 0.057 - Y * 0.196 - Z * 0.094,
        head + x * 0.057 - Y * 0.196 - Z * 0.377,
        "Head",
    )
for i in range(4):
    p = shell + V((0.379 - 0.194 * i, 0.11 * sin(i * 4), 0.778))
    joint(f"Loose.{i}", p, p + Z * 0.087, "Vault")
bpy.ops.object.mode_set(mode="OBJECT")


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


rf = rng.uniform
skull = group("Head")
rock = group("Vault")


# One continuous, scalloped sole. Each transverse fold rides the passing
# muscular wave while the upper mantle stays attached to the shell.
def band(t):
    x = min(8.999, t * 9)
    i = int(x)
    return mix(f"Fold.{i}", f"Fold.{i+1}", x - i)


def sole(t, a):
    r = sin(pi * t) ** 0.517
    d = 0.527 * r * (1 + 0.045 * cos(a * 21 + t * 44) + 0.027 * sin(114 * t - 7 * a))
    h = sin(a)
    q = V((d * cos(a), 1.136 - 1.943 * t, 0.167 + 0.079 * r + h * (0.207 + 0.197 * r)))
    q.z = max(0.00042, q.z)
    q.x *= 1 + 0.207 * max(0, 1 - q.z / 0.405) ** 2
    return q, band(t), tex(205 + 105 * cos(a), 439 + 76 * t + 18 * h)


grid(144, 94, lambda t, u: sole(t, tau * u), rear)
for i in range(31):
    a = pi * i / 30
    tube(
        lambda t: sole(0.007 + 0.823 * t, a)[0],
        lambda t: 0.016 * sin(t * pi) ** 0.462,
        lambda t: band(0.007 + 0.823 * t),
        rear,
        38,
        6,
        lambda t, u: tex(219 + 11 * cos(u * tau), 463 + 19 * t),
    )
for i in range(11):
    a = (i - 5) * 0.237
    p = V((0.317 * sin(a), 0.717 + 0.131 * cos(a), 0.144))
    q = V((0.458 * sin(a), 0.678 + 0.419 * cos(a), 0.032))
    line(
        p,
        q,
        lambda t: 0.067 - 0.027 * t,
        lambda t: band(0.213 - 0.19 * t),
        rear,
        13,
        8,
        Y * 0.063,
    )
    oval(q, X * 0.051, Y * 0.067, Z * 0.041, rear, band(0.037), 11, 7, tex(195, 488))


def throat(t, a):
    c = V((0, 0.352 - 1.255 * t, 0.345 + 0.446 * t))
    r = 0.451 - 0.265 * t + 0.041 * sin(pi * t) + 0.008 * sin(t * 93 + 3 * cos(a))
    r *= 1 - 0.51 * ease((t - 0.823) / 0.169)
    q = c + V((r * cos(a), 0.128 * sin(a), r * 0.849 * sin(a)))
    return (
        q,
        mix("Root", "Head", ease((t - 0.315) / 0.652)),
        tex(275 + 151 * t, 314 - 21 * sin(a)),
    )


grid(73, 47, lambda u, v: throat(u, v * tau), front)
for s in sides:
    x = X * s
    k = f".{s}"
    arm = group("Arm" + k)
    palm = group("Palm" + k)
    points = [
        V((s * a, b, c))
        for a, b, c in (
            (0.227, -0.106, 0.447),
            (0.399, -0.239, 0.319),
            (0.494, -0.437, 0.164),
            (0.487, -0.591, 0.098),
            (0.528, -0.701, 0.071),
        )
    ]

    def shoulder(t):
        return smooth(points, t * 4)

    tube(
        shoulder,
        lambda t: 0.228 - 0.139 * t + 0.01 * sin(t * 65),
        lambda t: mix("Arm" + k, "Palm" + k, ease((t - 0.324) / 0.461)),
        front,
        43,
        23,
        lambda t, v: tex(264 + 23 * cos(v * tau), 326 + 138 * t),
    )
    oval(points[-1], X * 0.203, Y * 0.179, Z * 0.119, rear, palm, 19, 13, tex(218, 442))
    for j in range(4):
        r = j - 1.5
        p = points[-1] + x * (r * 0.074) - Y * 0.022
        q = p + x * (r * 0.066) - Y * (0.284 - 0.039 * r * r) - Z * 0.026
        line(
            p,
            q,
            lambda t: 0.078 - 0.023 * t + 0.003 * cos(t * 37),
            palm,
            front,
            21,
            11,
            Z * 0.023,
        )
        oval(q, X * 0.062, Y * 0.081, Z * 0.056, front, palm, 13, 10, tex(298, 471))
        oval(q - Y * 0.043, X * 0.036, Y * 0.047, Z * 0.028, slime, palm, 11, 8)
        for h in (0.461, 0.619, 0.739):
            hoop(p.lerp(q, h) + Z * 0.019, q - p, 0.061, 0.004, palm, slime)

    # A damp ruffle turns inward to the lip.
    def frill(t, v):
        q, w, uv = throat(0.071 + 0.907 * t, -0.314 if s > 0 else pi + 0.314)
        return (
            q
            + x * v * (0.029 + 0.041 * sin(33 * t) ** 2)
            - Z * v * (0.062 + 0.02 * cos(44 * t)),
            w,
            uv,
        )

    grid(57, 6, frill, front, s < 0)
    tube(lambda t: frill(t, 1)[0], 0.012, lambda t: frill(t, 1)[1], slime, 52, 7)
    for j in range(72):
        t = rf(0.309, 0.934)
        a = rf(-0.291, 1.248)
        q, w, uv = throat(t, a if s > 0 else pi - a)
        oval(q, X * 0.012, Y * 0.022, Z * rf(0.008, 0.019), front, w, 8, 5, uv)

oval(head, X * 0.237, Y * 0.231, Z * 0.153, front, skull, 36, 26, tex(428, 283))
oval(
    head - Y * 0.202 - Z * 0.069, X * 0.136, Y * 0.038, Z * 0.052, earth, skull, 25, 13
)
for i in range(3):
    tube(
        lambda t: head
        + V(
            (
                0.137 * cos(t * tau),
                -0.217 - 0.026 * abs(sin(t * tau)) + 0.014 * i,
                -0.064 + (0.044 + 0.009 * i) * sin(t * tau),
            )
        ),
        0.009,
        skull,
        slime if i != 1 else eye,
        36,
        6,
    )
for j in range(9):
    p = head + V(((j - 4) * 0.026, -0.244 + 0.001 * j, -0.093))
    bristle(p, Z * 0.028, 0.007, skull, slime)
for s in sides:
    x = s * X
    k = f".{s}"
    p = head + x * 0.123 - Y * 0.046 + Z * 0.091
    q = p + x * 0.095 - Y * 0.089 + Z * 0.307
    w = group("Feeler" + k)
    end = group("Tip" + k)
    line(
        p,
        q,
        lambda t: 0.061 * (1 - t) ** 1.8 + 0.019 + 0.002 * sin(39 * t),
        w,
        front,
        28,
        13,
        -Y * 0.017,
    )
    for i in range(6):
        t = 0.048 + i * 0.062
        hoop(
            p.lerp(q, t) - Y * 0.017 * sin(pi * t),
            q - p,
            0.081 - 0.091 * t,
            0.007,
            w,
            slime,
        )
    n = (x * 0.321 - Y * 0.947).normalized()
    a = n.cross(Z)
    bead(q, 0.039, slime, end, 17)
    oval(q + n * 0.026, a * 0.029, n * 0.017, Z * 0.028, eye, end, 21, 12)
    oval(q + n * 0.035, a * 0.023, n * 0.013, Z * 0.023, iris, end, 19, 14)
    oval(q + n * 0.041, a * 0.016, n * 0.011, Z * 0.017, ink, end, 19, 11)
    bead(q + n * 0.051 + a * 0.005 + Z * 0.009, 0.0049, light, end)
    p = head + x * 0.127 - Y * 0.126
    line(
        p,
        p + x * 0.113 - Y * 0.127 - Z * 0.144,
        lambda t: 0.061 * (1 - t) ** 1.34 + 0.013,
        group("Palp" + k),
        rear,
        21,
        9,
        Z * 0.053,
    )
    p = head + x * 0.057 - Y * 0.196 - Z * 0.094
    q = p - Z * (0.329 + s * 0.071)
    line(
        p,
        q,
        lambda t: 0.003 + 0.009 * (1 - t) ** 5,
        group("Drip" + k),
        water,
        13,
        6,
        X * 0.008 * s,
    )
    oval(q, X * 0.011, Y * 0.011, Z * 0.021, water, group("Drip" + k))
    for i in range(38):
        a = rf(0.31, 1.64)
        b = rf(-0.961, 0.792)
        q = (
            head
            + x * 0.229 * cos(a) * cos(b)
            - Y * 0.228 * sin(a) * cos(b)
            + Z * 0.147 * sin(b)
        )
        oval(
            q,
            X * 0.018,
            Y * 0.021,
            Z * rf(0.012, 0.034),
            front,
            skull,
            9,
            6,
            tex(436, 293),
        )


# The collapsed passage is open on both ends. Individually chipped
# voussoirs, broken haunches, damp joints and spilled infill.
def block(o, x, y, z, m, w=rock):
    # Bevel all twelve edges by sampling a rounded cube. The same noise
    # function at shared corners keeps the chipped edges watertight.
    patch = (
        rng.choice([(114, 177), (133, 169), (256, 118), (205, 243)])
        if m == brick
        else rng.choice([(231, 119), (164, 201), (262, 209), (206, 284)])
    )
    axes = (x, y, z)
    phase = rf(0, 30)
    for j in range(3):
        a, b, c = axes[j], axes[(j + 1) % 3], axes[(j + 2) % 3]
        for side in sides:

            def surf(t, v):
                u = smooth([-1, -0.818, 0.041, 0.812, 1], 4 * t)
                h = smooth([-1, -0.814, -0.049, 0.829, 1], 4 * v)
                p = V((side, u, h))
                inset = V(tuple(max(-0.787, min(0.787, f)) for f in p))
                r = inset + (p - inset).normalized() * 0.213
                d = a * r.x + b * r.y + c * r.z
                q = o + d * (1 + 0.054 * cos(d.x * 94 + d.z * 99 + d.y * 137 + phase))
                return q, w, tex(patch[0] + 14 * u, patch[1] + 16 * h)

            grid(4, 4, surf, m, side * a.cross(b).dot(c) > 0)


center = shell + Z * 0.273


def arch(theta):
    return Y * cos(theta) + Z * sin(theta)


for j in range(5):
    x = (j - 2) * 0.202
    for k in range(15):
        if (j, k) in ((1, 1), (2, 0), (1, 2), (3, 11), (3, 12)):
            continue
        angle = pi * (k + 0.5) / 15
        n = arch(angle)
        r = arch(angle + pi / 2)
        q = center + n * rf(0.394, 0.42) + X * (x + rf(-0.016, 0.016))
        block(
            q,
            X * 0.102,
            r * 0.047,
            n * rf(0.074, 0.091),
            brick if j in (0, 4) or k % 3 else vault,
        )
        if j in (0, 4):
            line(
                q + X * 0.102 * (j / 2 - 1) - r * 0.043 - n * 0.057,
                q + X * 0.103 * (j / 2 - 1) - r * 0.052 + n * 0.079,
                0.006,
                rock,
                lime,
                3,
            )
        if j in (1, 2, 3) and k % 4 == j:
            block(q + n * 0.089, X * 0.106, r * 0.075, n * 0.014, vault)
    for s in sides:
        for h in range(3):
            if h == 2 and j == 2:
                continue
            q = center + X * x + Y * s * 0.412 - Z * (0.061 + 0.113 * h)
            block(q, X * 0.104, Y * 0.082, Z * 0.057, brick if h < 2 else vault)
        block(
            center + X * x + Y * 0.259 * s - Z * 0.346,
            X * 0.107,
            Y * 0.263,
            Z * 0.078,
            vault,
        )
# Soot and irregular rubble hide the lower gallery.
oval(center, X * 0.159, Y * 0.359, Z * 0.351, earth, rock, 24, 17)
for j in range(33):
    q = center + V((rf(-0.469, 0.469), rf(-0.311, 0.312), rf(-0.249, -0.104)))
    turn = Q(X, rf(-0.871, 0.758)) @ Q(Y, rf(-0.431, 0.431))
    block(
        q,
        turn @ X * rf(0.061, 0.128),
        turn @ Y * 0.081,
        turn @ Z * 0.044,
        rng.choice([vault, brick, earth]),
    )
for i in range(4):
    p = shell + V((0.379 - 0.194 * i, 0.11 * sin(i * 4), 0.778))
    q = Q(Z, rf(-0.821, 0.911)) @ Q(X, rf(-0.497, 0.311))
    block(p, q @ X * 0.099, q @ Y * 0.139, q @ Z * 0.069, brick, group(f"Loose.{i}"))
for j in range(69):
    side = rng.choice(sides)
    q = center + V((side * 0.486, rf(-0.47, 0.47), rf(-0.395, -0.316)))
    oval(q, X * 0.049, Y * 0.076, Z * 0.041, moss, rock, 8, 5)
    for i in range(5):
        d = V((side * 0.017, rf(-0.017, 0.017), rf(-0.121, -0.041)))
        bristle(
            q + X * side * 0.029,
            d,
            0.009,
            rock,
            rng.choice([tip, moss]),
            X * side * 0.014,
        )
for j in range(112):
    a = rf(0.069, 3.077)
    q = center + X * rf(-0.484, 0.484) + arch(a) * 0.493
    bead(q, rf(0.006, 0.018), rng.choice([dry, lime, earth]), rock, 7)
# Lime lifted off the crown in small irregular rafts, with isolated tufts.
for j in range(29):
    a = rf(0.274, 2.918)
    n = arch(a)
    q = center + X * rf(-0.461, 0.461) + n * 0.495
    x = Q(n, rf(-0.621, 0.621)) @ X
    block(
        q,
        x * rf(0.018, 0.086),
        n.cross(x) * rf(0.046, 0.088),
        n * 0.013,
        rng.choice([lime, vault, vault]),
    )
    for k in range(4):
        p = q + n * 0.011 + x * rf(-0.037, 0.037)
        bead(p, 0.009, tip if k % 2 else moss, rock, 7)
        bristle(p, n * rf(0.016, 0.044), 0.006, rock, moss)
for j in range(17):
    a = rf(-0.771, 0.771)
    x = V((sin(a), cos(a), 0))
    q = center + X * rf(-0.451, 0.451) + Y * 0.494 - Z * rf(0.052, 0.276)
    block(
        q, x * 0.056, x.cross(Z) * 0.094, Z * 0.038, rng.choice([brick, vault, earth])
    )
for p in verts:
    if p.z < 0.009:
        p.z = max(0.0004, p.z)
wet = group("Wetline")
# The seam is an articulated mass with a slick surface. It disappears
# beneath the shell as the front of the mantle pulls free.
for i in range(15):
    q = V(((i - 7) * 0.042, -0.517 - 0.072 * cos(i), 0.018))
    oval(q, X * 0.074, Y * rf(0.226, 0.329), Z * 0.017, web, wet, 17, 11)
    line(
        q, q - Y * 0.307, lambda t: 0.007 * (1 - t) + 0.001, wet, water, 9, 4, X * 0.019
    )
mesh = bpy.data.meshes.new("Mortar vault")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Mortar Slug · Hearthmere Underways", mesh)
bpy.context.collection.objects.link(actor)
for m in materials:
    mesh.materials.append(m)
for f, i in zip(mesh.polygons, indices):
    f.material_index = i
    f.use_smooth = materials[i] not in (brick, vault, earth)
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    uv.data[loop.index].uv = uvs[loop.vertex_index]
vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
for i, row in enumerate(weights):
    for n, w in row:
        if w > 0:
            vg[n].add([i], w, "REPLACE")
actor.parent = rig
actor.modifiers.new("Masonry", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=104, Move=46, Attack=86, Hit=24, Victory=82, Yield=58)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    rest = name == "Idle"
    walk = name == "Move"
    sniff = beat("Idle", 0.196, 0.373, 0.441, 0.703)
    taste = beat("Idle", 0.535, 0.758, 0.846, 0.961)
    curl = atk(0, 19, 23, 36)
    mortar = atk(5, 16, 18, 31)
    thrust = atk(26, 40, 40, 72)
    crash = atk(35, 40, 40, 51)
    stick = atk(40, 51, 54, 79)
    hurt = beat("Hit", 0, 0.218, 0.307, 0.648)
    rockback = beat("Hit", 0.135, 0.467, 0.556, 0.999)
    climb = beat("Victory", 0.072, 0.383, 0.918, 1.211)
    chant = beat("Victory", 0.241, 0.436, 0.612, 0.913)
    sink = beat("Yield", 0.091, 0.579)
    collapse = beat("Yield", 0.368, 0.912)
    glide = -0.794 * thrust - 0.054 * stick + 0.094 * curl + 0.079 * hurt
    key(
        "Root",
        Q(Z, 0.029 * rest * sin(p) + 0.053 * walk * sin(p)),
        V((0.038 * walk * sin(p), glide, 0)),
    )
    key(
        "Wetline",
        Q(Z, 0.034 * walk * sin(p)),
        V((0, -0.723 * mortar + 0.327 * thrust + 0.165 * sink, 0)),
    )
    for i in range(10):
        u = i / 9
        follow = atk(26 + 9 * (1 - u), 40 + 7 * (1 - u), 43 + 7 * (1 - u), 67 + i)
        wave = sin(2 * p - 6.55 * u)
        key(
            f"Fold.{i}",
            Q(Z, 0.041 * walk * wave),
            V(
                (
                    0.052 * walk * cos(p - 4.71 * u)
                    + 0.026 * rest * wave
                    + 0.173 * collapse * (u - 0.66),
                    0.081 * walk * wave
                    + 0.117 * (thrust - follow)
                    + 0.128 * curl * (u - 0.39)
                    - 0.064 * climb * wave,
                    0,
                )
            ),
        )
    vault = Q(
        X,
        0.027 * rest * sin(p)
        + 0.041 * walk * sin(2 * p)
        - 0.183 * curl
        + 0.194 * crash
        - 0.122 * stick
        - 0.177 * hurt
        + 0.187 * rockback
        - 0.123 * climb
        - 0.169 * sink,
    ) @ Q(
        Y,
        0.026 * walk * sin(p)
        + 0.092 * chant * sin(2 * p)
        - 0.211 * hurt
        + 0.352 * collapse,
    )
    key(
        "Vault",
        vault,
        V(
            (
                0.012 * walk * sin(p) - 0.064 * collapse,
                0.078 * curl + 0.146 * thrust - 0.184 * stick,
                0.018 * rest * sin(p)
                + 0.021 * walk * sin(2 * p)
                - 0.059 * curl
                + 0.082 * thrust
                - 0.117 * crash
                - 0.047 * stick
                + 0.078 * climb
                - 0.14 * collapse,
            )
        ),
    )
    for i in range(4):
        jump = atk(37 + i, 43 + i, 44 + i, 53 + i) + rockback + chant
        key(
            f"Loose.{i}",
            Q(
                Y,
                0.094 * walk * sin(2 * p + i)
                + jump * 0.268 * sin(i + 1)
                + 0.392 * collapse * cos(i),
            ),
            V(
                (
                    0.037 * jump * sin(i),
                    0.042 * jump * cos(i),
                    0.079 * jump * (1 + 0.18 * sin(5 * p + i)),
                )
            ),
        )
    for s in sides:
        k = f".{s}"
        phase = p + (pi if s < 0 else 0)
        turn = Q(
            Z,
            s
            * (
                0.099 * curl
                - 0.156 * thrust
                - 0.089 * hurt
                + 0.223 * climb
                - 0.143 * collapse
            ),
        )
        step = walk * cos(phase)
        key(
            "Arm" + k,
            turn,
            V(
                (
                    s * (0.088 * curl + 0.079 * stick - 0.05 * climb),
                    0.091 * step + 0.057 * curl - 0.121 * thrust,
                    0.083 * walk * max(0, sin(phase)) ** 2
                    + 0.079 * climb
                    + 0.034 * hurt,
                )
            ),
        )
        key("Palm" + k, Q(Z, 0.11 * step + 0.099 * climb * s))
        key(
            "Feeler" + k,
            Q(
                Y,
                s
                * (
                    0.109 * rest * cos(p + s)
                    + 0.118 * step
                    + 0.479 * curl
                    - 0.244 * thrust
                    + 0.263 * chant
                    + 0.741 * hurt
                    + 0.951 * sink
                ),
            )
            @ Q(
                X,
                0.242 * sniff
                - 0.241 * taste
                + 0.173 * walk * sin(2 * p)
                + 0.219 * thrust
                - 0.529 * crash
                + 0.274 * rockback
                + 0.318 * chant
                + 0.698 * collapse,
            ),
        )
        key(
            "Tip" + k,
            Q(
                Z,
                0.383 * sniff
                - 0.342 * taste
                + 0.214 * step
                - 0.567 * curl
                + 0.472 * hurt
                + 0.316 * chant
                + 0.643 * sink,
            ),
        )
        key(
            "Palp" + k,
            Q(
                Z,
                s
                * (
                    0.163 * rest * sin(2 * p)
                    + 0.189 * step
                    + 0.262 * curl
                    - 0.379 * thrust
                    + 0.402 * rockback
                    + 0.357 * climb
                    - 0.216 * sink
                ),
            ),
        )
        key(
            "Drip" + k,
            Q(
                X,
                0.124 * rest * sin(2 * p + s)
                + 0.142 * step
                + 0.471 * thrust
                - 0.639 * stick
                - 0.171 * hurt
                + 0.183 * chant
                + 1.124 * sink,
            ),
        )
    key(
        "Head",
        Q(
            Z,
            0.279 * sniff
            - 0.193 * taste
            + 0.061 * walk * sin(p)
            + 0.158 * curl
            - 0.18 * stick
            + 0.213 * hurt
            - 0.267 * chant
            + 0.229 * sink,
        )
        @ Q(
            X,
            0.069 * rest * sin(p)
            + 0.057 * walk * cos(2 * p)
            + 0.086 * curl
            + 0.183 * crash
            - 0.157 * hurt
            + 0.162 * rockback
            - 0.431 * climb
            + 0.181 * chant * sin(4 * p)
            + 0.317 * sink,
        ),
        V(
            (
                0.041 * sniff
                - 0.058 * taste
                + 0.071 * walk * sin(p)
                - 0.091 * hurt
                + 0.148 * chant,
                0.038 * sniff
                + 0.202 * curl
                - 0.196 * thrust
                - 0.041 * crash
                + 0.131 * hurt
                + 0.211 * sink,
                0.034 * rest * sin(p)
                + 0.046 * walk * cos(2 * p)
                - 0.123 * curl
                - 0.123 * crash
                + 0.073 * stick
                - 0.126 * hurt
                + 0.267 * climb
                + 0.036 * chant * sin(4 * p)
                - 0.346 * sink,
            )
        ),
    )


bake(rig, tuple(counts.values()), pose)
