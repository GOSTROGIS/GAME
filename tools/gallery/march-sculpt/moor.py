"""Hesta Moor. Rebuild the second shadow on the restored studio rig in Blender 4.3."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from measured import paint, uv
from portrait import portrait, material, finish

folder = Path(bpy.data.filepath).parent
body = bpy.data.objects["Hesta Moor"]
assert len(body.data.vertices) == 27938
rig = body.find_armature()
# The original two-headed stage has the right split but cropped
# face shells, ungrounded feet and no separate jaw or fingers.
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.data = bpy.data.meshes.new("Second shadow")
body.vertex_groups.clear()
brush = portrait(rig)
rng = random.Random(4756)
front = paint("Shared arm", folder / "march-concepts/hesta_moor.webp")
rear = paint("Torn layers", folder / "march-back-paintings/hesta_moor-rear.webp")
ash = material("Peat", (0.018, 0.013, 0.012))
oak = material("Split oak", (0.089, 0.046, 0.026))
straw = material("Rawhide", (0.193, 0.112, 0.061))
iron = material("Repairs", (0.129, 0.097, 0.066))
iron.metallic = 0.76
iron.roughness = 0.55
skin = material("Knuckles", (0.253, 0.145, 0.114))
rose = material("Nail beds", (0.343, 0.207, 0.159))
shadow = material("Furrows", (0.073, 0.029, 0.017))
wisps = [
    material("Wisps " + str(i), (0.039 * k, 0.024 * k, 0.019 * k))
    for i, k in enumerate((0.31, 0.76, 1, 1.66))
]
reed = [
    material("Raw umber " + str(i), (0.064 * k, 0.034 * k, 0.019 * k))
    for i, k in enumerate((0.24, 0.47, 0.69, 1, 1.66))
]
for cloth in (front, rear):
    shader = cloth.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    shader.inputs["Specular IOR Level"].default_value = 0.135
toward = V((0, -1, 0))
right = Z.cross(toward)


def pt(x, y, z):
    return x * right + y * toward + z * Z


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def at(t, rows):
    i = min(len(rows) - 2, int(t * (len(rows) - 1)))
    f = t * (len(rows) - 1) - i
    return tuple(x + (y - x) * f for x, y in zip(rows[i], rows[i + 1]))


def flow(t, rows):
    u = t * (len(rows) - 1)
    i = max(0, min(len(rows) - 2, int(u)))
    a, b, c, d = [rows[min(len(rows) - 1, max(0, k))] for k in range(i - 1, i + 3)]
    u -= i
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


def facial(t, rows):
    return tuple(flow(t, col) for col in zip(*rows))


def fillet(points, r, mat, m=16):
    tube(
        lambda t: flow(t, points),
        lambda t: r * (0.017 + 0.983 * max(0, sin(pi * t)) ** 0.624),
        mat,
        m,
    )


# Braids taper from a flattened, asymmetric root. A fine stray hair
# follows the exposed lip of each lock rather than tracing a cylinder.
def lock_ribbon(curve, normal, width, mat, length=14):
    sections = []
    for j in range(length + 1):
        t = j / length
        tangent = (curve(t + 0.0001) - curve(t - 0.0001)).normalized()
        across = tangent.cross(normal(t)).normalized()
        sections.append((across, across.cross(tangent).normalized()))

    def edge(u, v):
        x, y = sections[round(length * u)]
        a = tau * v
        size = width * (0.018 + max(0, sin(pi * u)) ** 0.53) * (1 - 0.508 * u)
        return curve(u) + size * (x * cos(a) + y * 0.328 * sin(a))

    return brush.grid("Swept lock", edge, length, 6, mat)


def patch(name, fn, n, m, mat, texture):
    obj = brush.grid(name, fn, n, m, mat)
    uv(
        obj,
        lambda i: (
            texture(i % (n + 1) / n, (i // (n + 1)) / m)[0] / 660,
            1 - texture(i % (n + 1) / n, (i // (n + 1)) / m)[1] / 660,
        ),
    )
    return obj


def tube(fn, r, mat, n=16):
    # Four sides suffice for the stitched threads. Keep full radial
    # resolution on the lips, leather welts and other broad contours.
    sides = 4 if mat == thread or mat in (wisps + flax) else 6
    if mat in (lip, skin, rose):
        sides = 8
    frames = []
    for j in range(n + 1):
        t = j / n
        d = (fn(t + 0.0001) - fn(t - 0.0001)).normalized()
        x = d.orthogonal().normalized() if j == 0 else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def shape(t, v):
        x, y = frames[round(t * n)]
        return fn(t) + (r(t) if callable(r) else r) * (
            x * cos(tau * v) + y * sin(tau * v)
        )

    brush.grid("Binding", shape, n, sides, mat)


def oval(p, x, y, z, mat, n=12):
    return brush.grid(
        "Form",
        lambda u, v: p
        + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u))
        + z * cos(pi * v),
        n,
        n // 2,
        mat,
    )


def bead(p, r, mat):
    oval(p, r * X, r * Y, r * Z, mat, 8)


def ring(p, x, y, r, mat, n=30):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, mat, n)


def arc(a, b, r, direction=right):
    axis = (b - a).normalized()
    x = axis.cross(direction).normalized()
    y = x.cross(axis)

    def shape(u, v):
        q = v * tau
        return a.lerp(b, u) + (x * cos(q) + y * sin(q)) * r(u, v)

    return shape


flax = [
    material("Flaxen " + str(i), (0.118 * k, 0.072 * k, 0.047 * k))
    for i, k in enumerate((0.38, 0.67, 1, 1.73))
]
thread = material("Darning yarn", (0.315, 0.206, 0.126))
ivory = material("Clouded cornea", (0.491, 0.412, 0.353))
lip = material("Lip", (0.224, 0.101, 0.081))
cloud = material("Cataract", (0.402, 0.352, 0.299))
mist = material("Raised gaze", (0.102, 0.082, 0.057))
ink = material("Mouth", (0.013, 0.005, 0.005))
hip = pt(0, 0, 0.965)
waist = pt(0, 0, 1.251)
# The elder arches away to the left. The younger twists forward and
# carries the only arm, reaching across the waistband to the opposite hip.
twins = [
    (
        "Greater trunk",
        "Greater neck",
        "Head",
        pt(-0.196, 0.009, 1.59),
        pt(-0.363, 0.141, 1.758),
    ),
    (
        "Lesser trunk",
        "Lesser neck",
        "Speaking sister",
        pt(0.261, 0.013, 1.478),
        pt(0.391, 0.118, 1.627),
    ),
]
shoulder = pt(0.191, 0.158, 1.456)
elbow = pt(0.096, 0.302, 1.226)
wrist = pt(-0.168, 0.339, 0.954)
hand = pt(-0.186, 0.351, 0.832)
digits = ("Index", "Middle", "Ring", "Little")
legs = {}
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
bones["Mouthless elder"].name = "Head"


def place(name, a, b, parent=None):
    bone = bones.get(name) or bones.new(name)
    bone.use_connect = False
    bone.head = a
    bone.tail = b
    if parent:
        bone.parent = bones[parent]


place("Body", hip - Z * 0.16, hip)
place("Spine", hip, waist, "Body")
for trunk, neck, head, a, b in twins:
    place(trunk, waist, a, "Spine")
    place(neck, a, b, trunk)
    place(head, b - Z * 0.061, b + Z * 0.077, neck)
place(
    "Voice",
    twins[1][-1] - Z * 0.031,
    twins[1][-1] + pt(0.04, 0.039, -0.075),
    "Speaking sister",
)
place("Shared sleeve.proximal", shoulder, shoulder - Z * 0.068, "Lesser trunk")
place(
    "Shared sleeve.distal",
    shoulder - Z * 0.068,
    shoulder - Z * 0.093,
    "Shared sleeve.proximal",
)
place("Single writing arm.proximal", shoulder, elbow, "Shared sleeve.distal")
place("Single writing arm.distal", elbow, wrist, "Single writing arm.proximal")
place("Writing hand", wrist, hand, "Single writing arm.distal")
for j, digit in enumerate(digits):
    p = hand + right * (j - 1.5) * 0.024
    place(digit, p, p - Z * 0.091, "Writing hand")
place("Thumb", wrist + pt(0.036, 0.007, -0.054), hand + pt(0.066, 0, 0), "Writing hand")
place("Vacant sleeve", pt(-0.389, 0.001, 1.525), pt(-0.38, 0, 1.178), "Greater trunk")
for side, ankle in [(-1, "Older left ankle"), (1, "Younger right ankle")]:
    s = str(side)
    top = hip + right * side * 0.107
    foot = pt(side * 0.156, -side * 0.051, 0.118)
    knee = top.lerp(foot, 0.51) + pt(0, 0.119, 0)
    place("Thigh." + s, top, knee, "Body")
    place("Shin." + s, knee, foot, "Thigh." + s)
    place(ankle, foot, foot + pt(0, 0.148, -0.052), "Shin." + s)
    legs[s] = (top, knee, foot, ankle)
place("Underskirt", waist, waist - Z * 0.97, "Body")
for j in range(14):
    a = tau * j / 14
    p = waist + pt(0.166 * cos(a), 0.118 * sin(a), 0)
    place("Panel." + str(j), p, p - Z * 0.985, "Body")
bpy.ops.object.mode_set(mode="OBJECT")

# Each set of cross-sections follows one face on the front painting.
# z, half width, depth, nose projection, temple xy, centre xy. No upper
# or lower lip ridges are introduced into the elder's sealed jaw.
elder = [
    (0.114, 0.022, 0.021, 0, 215, 13, 206, 14),
    (0.098, 0.061, 0.065, 0, 227, 16, 202, 16),
    (0.068, 0.086, 0.088, 0.002, 233, 19, 201, 21),
    (0.048, 0.092, 0.101, 0.003, 236, 23, 200, 28),
    (0.031, 0.094, 0.096, 0.007, 238, 27, 199, 33),
    (0.021, 0.094, 0.089, 0.012, 239, 31, 198, 36),
    (0.009, 0.093, 0.09, 0.024, 240, 34, 197, 38),
    (-0.003, 0.093, 0.099, 0.032, 241, 37, 197, 39),
    (-0.014, 0.091, 0.097, 0.039, 242, 40, 197, 40),
    (-0.022, 0.089, 0.094, 0.034, 242, 43, 198, 42),
    (-0.029, 0.088, 0.094, 0.013, 242, 46, 199, 44),
    (-0.038, 0.085, 0.098, 0.002, 242, 49, 200, 47),
    (-0.046, 0.083, 0.1, 0, 241, 52, 200, 50),
    (-0.055, 0.081, 0.101, 0, 240, 55, 201, 53),
    (-0.065, 0.078, 0.101, 0, 237, 58, 202, 56),
    (-0.078, 0.074, 0.1, 0, 234, 61, 203, 61),
    (-0.092, 0.065, 0.098, 0, 230, 67, 204, 67),
    (-0.103, 0.045, 0.087, 0, 222, 72, 206, 72),
    (-0.109, 0.02, 0.061, 0, 214, 75, 208, 74),
]
younger = [
    (0.094, 0.019, 0.017, 0, 476, 66, 480, 65),
    (0.083, 0.045, 0.044, 0, 473, 69, 488, 67),
    (0.064, 0.066, 0.067, 0, 469, 73, 492, 71),
    (0.043, 0.072, 0.084, 0.004, 466, 77, 496, 76),
    (0.029, 0.073, 0.081, 0.008, 465, 80, 497, 78),
    (0.019, 0.075, 0.074, 0.014, 465, 83, 498, 81),
    (0.011, 0.074, 0.078, 0.023, 464, 86, 500, 84),
    (0.001, 0.073, 0.082, 0.031, 463, 89, 502, 86),
    (-0.009, 0.071, 0.079, 0.037, 463, 92, 504, 89),
    (-0.016, 0.07, 0.078, 0.031, 463, 95, 504, 91),
    (-0.023, 0.069, 0.077, 0.012, 463, 97, 501, 93),
    (-0.031, 0.068, 0.082, 0.003, 463, 100, 500, 96),
    (-0.038, 0.067, 0.091, 0, 464, 102, 501, 99),
    (-0.048, 0.065, 0.086, 0, 464, 105, 501, 103),
    (-0.058, 0.062, 0.09, 0, 465, 108, 501, 107),
    (-0.067, 0.058, 0.085, 0, 466, 111, 501, 110),
    (-0.079, 0.05, 0.087, 0, 469, 114, 502, 114),
    (-0.087, 0.034, 0.076, 0, 476, 116, 501, 117),
    (-0.091, 0.017, 0.055, 0, 482, 117, 498, 117),
]
for small, (trunk, neck, name, base, pivot) in enumerate(twins):
    brush.bone = name
    rows = younger if small else elder
    scale = 0.81 if small else 1
    color = flax if small else wisps
    R = Q(Z, 0.592 if small else -0.304) @ right
    F = R.cross(Z)
    turn = Q(toward, 0.129 if small else 0.307) @ Q(R, -0.293 if small else -0.369)

    def head(x, y, z):
        return pivot + turn @ (x * R + y * F + z * Z)

    def face(u, v):
        z, w, d, n, *_ = facial(v, rows)
        a = pi * (u - 0.5)
        x = w * sin(a)
        if not small:
            x *= 1 - 0.107 * smooth((-z - 0.066) / 0.041)
            z += 0.0128 * smooth((-z - 0.054) / 0.041) * sin(a) ** 2

        y = d * cos(a) + n * 0.691 * exp(-((x / (0.016 * scale)) ** 2))
        y += (
            0.011
            * scale
            * exp(
                -((abs(x) / scale - 0.049) ** 2 / 0.00048 + (z + 0.009) ** 2 / 0.00045)
            )
        )
        y -= (
            0.008
            * scale
            * exp(
                -((abs(x) / scale - 0.042) ** 2 / 0.00041 + (z - 0.02) ** 2 / 0.000119)
            )
        )
        y += (
            0.0036
            * scale
            * exp(
                -(((abs(x) / scale - 0.013) / 0.008) ** 2)
                - ((z / scale + 0.022) / 0.008) ** 2
            )
        )
        y -= (
            0.004
            * scale
            * exp(
                -(((abs(x) / scale - 0.055) / 0.021) ** 2)
                - ((z / scale + 0.061) / 0.026) ** 2
            )
        )
        return head(x, y, z)

    def portrait_uv(u, v):
        *_, a, b, x, y = facial(v, rows)
        angle = abs(u - 0.5) * pi
        blend = 0.732 * sin(angle) + 0.268 * (1 - cos(angle))
        return x + (a - x) * blend, y + (b - y) * blend

    patch(name, face, 84, 54, front, portrait_uv)

    # Wrap the cheek into the nape on its own measured plane. The front
    # and underside share a rim, closing the chin across the head tilt.
    def occiput(u, v):
        z, w, d, *_ = facial(v, rows)
        if not small:
            w *= 1 - 0.107 * smooth((-z - 0.066) / 0.041)
            z += 0.0128 * smooth((-z - 0.054) / 0.041) * cos(pi * u) ** 2
        a = pi * u
        return head(w * cos(a), -(d * 0.947 + 0.025 * scale) * sin(a), z)

    patch("Cranium", occiput, 35, 34, front, lambda u, v: portrait_uv(1, v))

    def underjaw(u, v):
        p = face(u, 1)
        target = occiput(1 - u, 1)
        return p.lerp(target, v) - turn @ (Z * (0.0045 * sin(pi * v) * sin(pi * u)))

    patch("Mandible", underjaw, 33, 9, front, lambda u, v: portrait_uv(u, 0.991))
    for side in (-1, 1):
        p = head(0.087 * scale * side, 0.001, -0.018 * scale)
        i = turn @ (R * side)
        j = turn @ F
        k = turn @ Z
        oval(p, i * 0.013 * scale, j * 0.017 * scale, k * 0.026 * scale, skin)
        oval(
            p + 0.01 * i * scale,
            i * 0.004 * scale,
            j * 0.009 * scale,
            k * 0.016 * scale,
            lip,
        )
        fillet(
            [
                p + scale * (i * 0.013 + j * y + k * z)
                for y, z in [
                    (0.006, -0.021),
                    (-0.011, -0.01),
                    (-0.014, 0.013),
                    (-0.006, 0.024),
                    (0.009, 0.023),
                    (0.014, 0.011),
                    (0.009, 0.002),
                ]
            ],
            0.0031,
            rose,
            15,
        )
        fillet(
            [
                p + scale * (i * 0.015 - j * 0.003 - k * 0.013),
                p + scale * (i * 0.015 - j * 0.005 + k * 0.006),
                p + scale * (i * 0.015 + j * 0.007 + k * 0.011),
            ],
            0.0021,
            skin,
            11,
        )

        def lid(t, h=0):
            u = 0.5 + side * (0.065 + 0.133 * t)
            arch = sin(pi * t)
            return face(u, 5 / 18) + turn @ (
                F * (0.0007 + 0.0034 * arch - 0.0018 * h * h * arch)
                + Z
                * (0.0016 * t + arch * ((0.00623 if small else 0.0047) * h - 0.0014))
            )

        brush.grid(
            "Ivory under lid" if small else "Close of sleep",
            lambda u, v: lid(u, 2 * v - 1),
            24,
            7,
            cloud if small else skin,
        )
        if small:
            # The cataract drifts under the raised upper lid.
            def crescent(u, v):
                t = 0.51 + 0.222 * (u - 0.5)
                q = 0.146 + 0.734 * v * sin(pi * u) ** 0.45
                return lid(t, q) + j * 0.00044

            brush.grid("Pearled glance", crescent, 10, 5, mist)
        upper = 1 if small else -0.28
        tube(
            lambda t: lid(t, upper) + j * 0.00031,
            lambda t: 0.00009 + 0.00081 * sin(pi * t),
            ink,
            21,
        )
        tube(
            lambda t: lid(t, -1),
            lambda t: 0.00015 + 0.00081 * sin(pi * t),
            lip if small else skin,
            19,
        )
        tube(
            lambda t: lid(t, 1) + Z * 0.0008,
            lambda t: 0.00017 + 0.00134 * sin(pi * t),
            skin,
            19,
        )
        for step in range(10):
            t = 0.17 + 0.079 * step
            q = lid(t, upper)
            fillet(
                [
                    q,
                    q + 0.0011 * j + 0.0006 * i,
                    q + 0.0022 * j + 0.0017 * i + 0.0015 * k * (1 if small else -1),
                ],
                0.00033,
                shadow,
                6,
            )
        for step in range(2):
            tube(
                lambda t: face(
                    0.5 + side * (0.082 + 0.122 * t), (5.63 + 0.288 * step) / 18
                )
                + j * 0.00022,
                lambda t: 0.00013 + 0.00039 * sin(pi * t),
                lip if step == 0 else skin,
                13,
            )
        for layer in range(12):
            spread = rng.uniform(-0.0023, 0.0023)

            def brow(t):
                return face(0.5 + side * (0.067 + 0.171 * t), 3.38 / 18) + turn @ (
                    F * (0.0007 + 0.0011 * sin(pi * t))
                    + Z * (0.005 * sin(pi * t) - 0.007 * t * t + spread)
                )

            tube(
                brow,
                lambda t: 0.00004 + 0.00053 * sin(pi * t) ** 0.57,
                rng.choice(color[:2]),
                12,
            )
        q = face(0.5 + 0.051 * side, 9 / 18)
        oval(q, i * 0.0045, j * 0.0019, k * 0.0028, shadow)
        fillet(
            [q - 0.004 * i, q + 0.0029 * j + 0.0036 * k, q + 0.006 * i - 0.0019 * j],
            0.00136,
            skin,
        )
    if small:
        # The smaller sister moves her jaw and lower lip independently.
        def mouth(t, h):
            return (
                face(0.381 + 0.238 * t, (13 + h * 0.94 * sin(pi * t)) / 18) + F * 0.004
            )

        brush.grid("Open mouth", lambda u, v: mouth(u, 2 * v - 1), 28, 10, ink)
        tube(lambda t: mouth(t, -1), lambda t: 0.0002 + 0.0024 * sin(pi * t), lip, 24)
        for k in range(4):
            p = mouth(0.364 + k * 0.078, -0.76)
            oval(p, 0.0027 * R, 0.0019 * F, 0.002 * Z, ivory, 8)
        brush.bone = "Voice"
        tube(lambda t: mouth(t, 1), lambda t: 0.0003 + 0.0031 * sin(pi * t), lip, 24)
        brush.grid(
            "Lip return",
            lambda t, v: mouth(t, 1).lerp(face(0.381 + 0.238 * t, 15 / 18), v),
            24,
            6,
            skin,
        )
        brush.bone = name

    # A low centre part swept outward into a loose knot. The fall over
    # the temple crosses the hairline at different heights on each side.
    def cap(u, v):
        a = tau * u
        b = (1.736 - 0.824 * cos(a) + 0.057 * cos(5 * a) - 0.054 * sin(7 * a)) * v
        d = 0.126 + 0.012 * (1 - cos(a)) - 0.006 * v**3
        return head(
            0.105 * scale * sin(a) * sin(b),
            scale * (d * cos(a) * sin(b) - 0.013),
            scale * (0.124 * cos(b) + 0.006),
        )

    patch(
        "Soft crown",
        cap,
        59,
        33,
        rear,
        lambda u, v: (
            (221 + 15 * sin(u * tau), 51 + 13 * v)
            if small
            else (441 + 19 * sin(u * tau), 22 + 21 * v)
        ),
    )

    def normal(u, v):
        return (cap(u, v) - pivot).normalized()

    for j in range(58):
        s = (-1) ** j
        f = (j // 2) / 28

        def course(t):
            return s * (
                0.0003
                + 0.469 * t
                + 0.009 * f
                + 0.012 * sin(11 * t + f * 8) * sin(pi * t)
            ), 0.937 - 0.814 * f + 0.367 * f * t - 0.209 * t + 0.248 * t * t + 0.047 * sin(
                7 * t + f * 12
            )

        def sweep(t):
            u, v = course(t)
            return cap(u, v) + normal(u, v) * scale * (
                -0.006 + 0.011 * sin(pi * t) + 0.003 * sin(8 * t + 2 * j)
            )

        lock_ribbon(
            sweep, lambda t: normal(*course(t)), 0.0124 * scale, color[j % 4], 18
        )
        tube(
            lambda t: sweep(t) + normal(*course(t)) * 0.0037,
            lambda t: 0.00004 + 0.00076 * sin(pi * t),
            color[(j + 1) % 4],
            18,
        )
    for s in (-1, 1):
        for j in range(11):

            def fly(t):
                u = s * (0.006 + 0.019 * j + 0.192 * t)
                return cap(
                    u, 0.91 + 0.085 * sin(5 * t + j) + 0.082 * sin(t * pi)
                ) + turn @ (F * 0.004 * cos(9 * t + j) + Z * 0.004 * sin(11 * t + j))

            tube(fly, lambda t: 0.00002 + 0.00121 * sin(pi * t), color[j % 4], 16)
    bun = head(0.004, -0.153 * scale, -0.046 * scale)
    oval(
        bun,
        (turn @ R) * 0.064 * scale,
        (turn @ F) * 0.051 * scale,
        (turn @ Z) * 0.057 * scale,
        color[1],
        22,
    )
    for j in range(21):
        a = tau * j / 21
        width = rng.uniform(0.006, 0.016)
        hue = rng.choice(color)

        def braid(t):
            r = 0.065 + 0.005 * cos(3 * tau * t + a)
            b = a + 1.62 * t
            return bun + scale * (
                turn
                @ (
                    R * cos(b) * r * sin(pi * t)
                    + Z * sin(b) * r * sin(pi * t)
                    + F * 0.057 * cos(pi * t)
                    + 0.003 * R * sin(t * 11 + a)
                )
            )

        lock_ribbon(braid, lambda t: (braid(t) - bun).normalized(), width, hue, 16)
    for j in range(9):
        a = tau * j / 9

        def twist(t):
            b = a + 2.88 * t
            return (
                bun
                + (
                    turn
                    @ (
                        R * cos(b) * 0.056 * t
                        + Z * sin(b) * 0.056 * t
                        - F * (0.059 - 0.018 * t * t)
                    )
                )
                * scale
            )

        tube(twist, lambda t: 0.00008 + 0.0027 * sin(pi * t), color[j % 4], 18)
    for j in range(83):
        part = rng.uniform(0.136, 0.24) if j % 4 < 2 else rng.uniform(0.017, 0.288)
        s = (-1) ** (j // 2)
        phase = rng.uniform(0, tau)
        drop = rng.uniform(0.082, 0.206)

        def lock(t):
            u = part + (0.485 - part) * t + 0.013 * sin(12 * t + phase)
            v = 0.811 + 0.142 * sin(5 * t + phase)
            p = cap(s * u, v)
            if j % 4 < 2:
                p = (
                    cap(s * (part + 0.029 * sin(5 * t + phase)), 0.656 + 0.357 * t)
                    - Z * drop * t * t
                    + R * s * 0.013 * t
                )
            return p + sin(pi * t) * (
                R * 0.013 * sin(t * 10 + phase)
                + F * 0.012 * cos(t * 13 + phase)
                + Z * 0.011 * sin(8 * t + phase)
            )

        hue = rng.choice(color)
        if j % 4 == 0:
            lock_ribbon(lock, lambda t: (lock(t) - pivot).normalized(), 0.006, hue, 17)
        tube(lock, lambda t: 0.000059 + 0.0012 * (1 - t**2), hue, 17)
    # Short overlapping locks at the base of the skull and on the
    # hairline. Let the lowest hairs turn back behind the ear.
    for s in (-1, 1):
        for j in range(23):
            part = 0.123 + 0.012 * j

            def strand(t):
                u = s * (part + 0.19 * t - 0.021 * sin(4 * t + j))
                v = 0.738 + 0.303 * sin(2.12 * t) + 0.049 * sin(11 * t + j)
                d = normal(u, v)
                return (
                    cap(u, v)
                    + d * 0.011 * sin(t * pi)
                    + Z * (0.007 * sin(t * 11 + j) - 0.018 * t)
                )

            lock_ribbon(
                strand,
                lambda t: (strand(t) - pivot).normalized(),
                0.0098,
                color[j % 4],
                12,
            )
        for j in range(8):

            def parting(t):
                u = s * (0.002 + 0.115 * t)
                v = 0.937 - 0.06 * j + 0.084 * sin(t * pi)
                return cap(u, v) + normal(u, v) * (0.0032 * sin(t * pi))

            tube(
                parting,
                lambda t: 0.00003 + 0.00176 * sin(pi * t),
                color[(j + 1) % 4],
                11,
            )
    for j in range(13):
        a = tau * j / 13

        def braid_end(t):
            w = a + 2.079 * t
            radius = 0.013 + 0.046 * t
            return (
                bun
                + scale
                * (
                    turn
                    @ (
                        R * radius * cos(w)
                        + Z * radius * sin(w)
                        - F * (0.054 - 0.021 * t)
                    )
                )
                + 0.004 * R * cos(11 * t + a)
            )

        tube(braid_end, lambda t: 0.0001 + 0.0047 * sin(pi * t), color[(j + 1) % 4], 14)
transition = {}
# The cloth winds around each twin before the two bodices share a sash.
# The exposed shoulder blades meet a seam on the reverse.
for small, (trunk, neck, name, base, pivot) in enumerate(twins):
    brush.bone = trunk
    scale = 0.811 if small else 1
    axis = (pivot - base).normalized()
    outer = Q(toward, -0.337 if small else 0.409) @ right
    up = outer.cross(Y).normalized()
    frame = up.rotation_difference(axis)
    # One continuous skin from shoulder blade to ear, including the
    # sloping trapezius behind each neck. A wide transition to the neck
    # transform prevents the old rigid neckline from opening on a bow.
    stations = [
        (-0.206, 0.062, 0.061, 0),
        (-0.137, 0.133, 0.083, 0),
        (-0.093, 0.202, 0.109, 0),
        (-0.058, 0.213, 0.126, 0),
        (-0.026, 0.178, 0.114, 0.105),
        (-0.009, 0.136, 0.099, 0.246),
        (0.008, 0.111, 0.084, 0.451),
        (0.038, 0.091, 0.078, 0.689),
        (0.082, 0.072, 0.067, 0.91),
        (0.141, 0.068, 0.063, 1),
        (0.196, 0.072, 0.064, 1),
        (0.251, 0.047, 0.045, 1),
        (0.298, 0.001, 0.001, 1),
    ]

    def mantle(u, v):
        t = tau * u
        y = sin(t)
        x = cos(t)
        h, r, d, tilt = facial(v, stations)
        orientation = Q().slerp(frame, max(0, min(1, tilt)))
        center = base + scale * (up * min(0, h) + axis * max(0, h))
        z = 0.011 * exp(-(((abs(x) - 0.56) / 0.276) ** 2) - ((v - 0.34) / 0.123) ** 2)
        d += z + 0.009 * exp(-(((v - 0.384 - 0.032 * cos(t * 5)) / 0.039) ** 2)) * max(
            0, y
        )
        taper = 1 + 0.034 * sin(6 * t + v * 2) * exp(-(((v - 0.673) / 0.212) ** 2))
        return center + orientation @ (outer * r * x + toward * d * y) * scale * taper

    yoke = patch(
        "Clavicle and throat",
        mantle,
        66,
        39,
        front,
        lambda u, v: (
            (459 + 8 * cos(u * tau) + 8 * v, 145 - 27 * v)
            if small
            else (255 + 8 * cos(u * tau) - 32 * v, 129 - 57 * v)
        ),
    )
    for vert in yoke.data.vertices:
        v = (vert.index // 67) / 39
        transition[tuple(vert.co)] = (trunk, neck, smooth((v - 0.328) / 0.439))
    for side in (-1, 1):
        tube(
            lambda t: mantle(
                0.25 + side * (0.023 + 0.116 * t), 0.349 + 0.051 * sin(pi * t)
            ),
            lambda t: 0.00006 + 0.00260 * sin(pi * t),
            skin,
            16,
        )
    for j in range(4):
        tube(
            lambda t: mantle(0.75 + 0.008 * (t - 0.5), 0.255 + 0.029 * j) + Y * 0.0012,
            0.00114,
            thread,
            6,
        )

    def collar(u, v):
        a = tau * u
        q = 0.267 + 0.086 * v + 0.029 * sin(4 * a + v)
        return mantle(u, q) + scale * (outer * cos(a) + toward * sin(a)) * (
            0.009 + 0.006 * sin(pi * v)
        )

    patch(
        "Linen fold",
        collar,
        58,
        10,
        front,
        lambda u, v: (294 + 13 * cos(u * tau), 170 + 18 * v),
    )
    tube(lambda t: collar(t, 0.877), 0.0024, reed[4], 52)

    def corset(u, v):
        a = tau * u
        r, d = at(
            v,
            [
                (0.141, 0.138),
                (0.149, 0.146),
                (0.163, 0.149),
                (0.188, 0.145),
                (0.237, 0.146),
                (0.246, 0.141),
            ],
        )
        height = max(0, 1 - v) ** 0.8
        shape = (
            waist.lerp(base, v * 0.94)
            + pt(0.054 * (1 if small else -1), 0, -0.026) * height
        )
        fold = 0.007 * sin(15 * a + v * 7) + 0.008 * cos(5 * a - v * 22)
        return shape + scale * (
            (outer * v + right * (1 - v)) * (r + fold) * cos(a)
            + toward * (d + fold) * sin(a)
            - up * 0.075 * sin(a) ** 2 * v**3
        )

    oval(waist.lerp(base, 0.48), right * 0.136, toward * 0.128, Z * 0.163, reed[1], 18)
    patch(
        "Wrapped bodice",
        corset,
        74,
        29,
        front,
        lambda u, v: (
            (417 + 29 * cos(u * tau), 232 - 52 * v)
            if small
            else (304 + 31 * cos(u * tau), 212 - 54 * v)
        ),
    )

    # A fuller belt joins the wrapped torsos over the rear opening.
    def crosswrap(u, v):
        a = tau * u
        p = corset(u, 0.11 + 0.45 * v + 0.026 * sin(a))
        return p + pt(0.013 * cos(a), 0.021 * sin(a), 0.006 * sin(7 * a + v * 9))

    patch(
        "Winding sash",
        crosswrap,
        54,
        9,
        rear,
        lambda u, v: (304 + 22 * cos(u * tau), 181 + 32 * v),
    )
    for side in (0.085, 0.903):
        tube(lambda t: crosswrap(t, side), 0.00291, reed[2], 37)

    # Fold the bodice back over its top edge and line the inside.
    def lining(u, v):
        p = corset(u, 1)
        return p.lerp(base - up * 0.069, v) + up * 0.008 * sin(pi * v)

    patch(
        "Bodice turnback",
        lining,
        66,
        10,
        front,
        lambda u, v: (309 + 14 * sin(u * tau), 184 + 8 * v),
    )
    tube(lambda t: corset(t, 1), 0.0039, reed[3], 55)
    for j in range(3):

        def lap(t, v):
            f = 0.646 + 0.088 * j + 0.116 * v + 0.061 * cos(t * tau)
            return corset(t, f) + pt(0.006 * cos(tau * t), 0.009 * sin(tau * t), 0)

        patch(
            "Braided neckline",
            lap,
            57,
            6,
            rear,
            lambda u, v: (309 + 22 * cos(u * tau), 163 + 17 * v),
        )
        tube(lambda t: lap(t, 0.91), 0.0027, reed[4], 49)
    for side in (-1, 1):
        # There is no second arm beneath the elder's long sleeve.
        if small and side == -1:
            continue
        brush.bone = "Vacant sleeve" if not small and side == -1 else trunk
        p = base + outer * scale * 0.203 * side
        oval(p - up * 0.041, outer * 0.075, toward * 0.079, up * 0.08, reed[3], 16)

        # Seat the strap on a gathered sleeve cap. Both ends disappear
        # into the wrapped bodice so there is no straight cut above the back.
        def shoulder_seam(u, v):
            a = -0.63 + (pi + 1.306) * u
            w = sin(pi * u)
            r = (
                0.069
                + 0.024 * w
                + 0.006 * sin(v * 15 + 2 * u)
                + 0.004 * sin(24 * u + 2 * v)
            )
            return p + scale * (
                up * r * sin(a)
                + toward * r * 1.092 * cos(a)
                + outer
                * side
                * (
                    (0.079 + 0.039 * w) * (v - 0.59)
                    - 0.078 * (1 - w) ** 2
                    + 0.004 * cos(11 * u + 3 * v)
                )
                - Z * 0.034
            )

        patch(
            "Capped linen",
            shoulder_seam,
            32,
            17,
            front,
            lambda u, v: (
                (319 + 17 * v, 69 + 64 * u)
                if not small
                else (411 + 16 * v, 134 + 38 * u)
            ),
        )
        for v in (0.035, 0.948):
            tube(lambda t: shoulder_seam(t, v), 0.0031, reed[3], 29)

        def band(t, v):
            return shoulder_seam(t, 0.217 + 0.252 * v) + (
                0.005 + 0.0022 * sin(pi * v)
            ) * (up * sin(pi * t) + toward * cos(pi * t))

        patch(
            "Ravelled binding",
            band,
            23,
            6,
            rear,
            lambda u, v: (309 + 9 * v, 196 + 26 * u),
        )
        for j in range(9):
            tube(
                lambda t: band(0.153 + j * 0.083 + t * 0.012, 0.077 + 0.861 * t)
                + up * 0.0012,
                0.00127,
                thread,
                5,
            )
        for j in range(9):
            anchor = shoulder_seam(0.143 + 0.083 * j, 0.98)
            d = side * outer
            fillet(
                [
                    anchor,
                    anchor + d * 0.019 - Z * 0.022,
                    anchor + d * 0.027 - Z * (0.024 + 0.034 * (1 + sin(j * 4))),
                ],
                0.00164,
                thread,
                9,
            )
        length = 0.133 if small else (0.399 if side == -1 else 0.156)

        def sleeve(u, v):
            a = tau * u
            r = (
                0.054
                + 0.035 * sin(pi * v * 0.71)
                + 0.008 * sin(a * 10 + v * 7)
                + 0.008 * cos(6 * a - 11 * v)
            )
            return p + pt(
                r * cos(a) + side * 0.014 * v,
                r * sin(a),
                0.011
                - v
                * (
                    length
                    + 0.051 * cos(a) * side
                    + 0.026 * cos(6 * a)
                    + 0.011 * cos(23 * a)
                )
                + 0.015 * cos(a),
            )

        patch(
            "Unfilled sleeve",
            sleeve,
            62,
            26,
            front,
            lambda u, v: (
                (410 + 14 * cos(u * tau), 135 + 36 * v)
                if small
                else (198 + 17 * sin(u * tau), 141 + 78 * v)
            ),
        )
        for j in range(9):
            p0 = sleeve(rng.random(), 1)
            drop = rng.uniform(0.024, 0.087)
            tube(
                lambda t: p0 + pt(0.006 * sin(7 * t), 0.005 * sin(t * 13), -t * drop),
                lambda t: 0.0026 * (1 - t) + 0.0004,
                thread,
                6,
            )
# Long joined forearm and its split cuff.
brush.bone = "Shared sleeve.proximal"


def shoulder_cap(u, v):
    a = tau * u
    b = pi * 0.63 * v
    r = 0.073 + 0.007 * cos(6 * a + v * 2)
    return shoulder + pt(r * cos(a) * sin(b), r * sin(a) * sin(b), 0.063 * cos(b))


patch(
    "Arm cap",
    shoulder_cap,
    28,
    15,
    front,
    lambda u, v: (420 + 13 * cos(tau * u), 135 + 32 * v),
)


def shared(u, v):
    a = tau * u
    r = 0.059 + 0.019 * v + 0.009 * sin(a * 8 + v * 3)
    return shoulder.lerp(elbow, 0.45 * v) + pt(
        r * cos(a), r * sin(a), 0.032 - 0.012 * sin(a * 5)
    )


patch(
    "Shared sleeve",
    shared,
    51,
    18,
    front,
    lambda u, v: (417 + 14 * cos(tau * u), 134 + 40 * v),
)
brush.bone = "Shared sleeve.distal"
patch(
    "Pinking",
    lambda u, v: shared(u, 0.878 + 0.097 * v) - Z * 0.023 * v * (1 + sin(tau * u * 13)),
    69,
    5,
    rear,
    lambda u, v: (210 + 9 * sin(tau * u), 166 + 8 * v),
)
brush.bone = "Single writing arm.proximal"
shape = arc(shoulder, elbow, lambda t, v: 0.044 - 0.014 * t + 0.005 * sin(t * pi))
patch(
    "Humerus",
    shape,
    22,
    34,
    front,
    lambda u, v: (408 - 38 * u + 8 * sin(v * tau), 172 + 64 * u),
)
brush.bone = "Single writing arm.distal"
oval(elbow, 0.039 * right, 0.036 * toward, 0.036 * Z, skin)
shape = arc(
    elbow,
    wrist,
    lambda t, v: 0.035 + 0.006 * sin(6 * t) - 0.005 * t + 0.0016 * sin(tau * v * 4),
)
patch(
    "Long forearm",
    shape,
    28,
    37,
    front,
    lambda u, v: (373 - 86 * u + 6 * cos(tau * v), 238 + 86 * u + 5 * cos(tau * v)),
)
for j in range(4):
    tube(
        lambda t: shape(t, 0.071 + 0.219 * j + 0.009 * sin(6 * t)),
        lambda t: 0.0014 * sin(pi * t),
        skin,
        19,
    )
brush.bone = "Writing hand"
oval(wrist, 0.029 * right, 0.028 * toward, 0.033 * Z, skin)
shape = arc(wrist, hand, lambda t, v: 0.03 + 0.017 * t + 0.003 * sin(11 * t))
patch(
    "Back of hand",
    lambda t, v: shape(t, v) - toward * 0.021 * t * cos(v * tau),
    19,
    32,
    front,
    lambda u, v: (287 - 11 * u + 7 * sin(tau * v), 327 + 45 * u),
)
oval(hand, 0.049 * right, 0.028 * toward, 0.027 * Z, skin)
for j, digit in enumerate(digits):
    p = hand + right * (j - 1.5) * 0.024
    tube(
        lambda t: wrist.lerp(p, t) + pt(0, 0.026 + 0.008 * sin(pi * t), 0),
        0.002,
        rose,
        9,
    )
    brush.bone = digit
    length = [0.101, 0.134, 0.119, 0.094][j]

    def finger(t):
        return p + pt(
            (j - 1.5) * 0.014 * t + 0.018 * t**3,
            0.012 * sin(4 * t) - 0.034 * t * t,
            -length * t,
        )

    tube(finger, lambda t: 0.0125 - 0.004 * t, skin, 13)
    for t in (0.4, 0.68):
        bead(finger(t), 0.011, skin)
    bead(finger(1), 0.0086, skin)
    oval(
        finger(0.937) + toward * 0.007, 0.0057 * right, 0.003 * toward, 0.008 * Z, rose
    )
    brush.bone = "Writing hand"
brush.bone = "Thumb"
tube(
    lambda t: wrist
    + pt(
        0.023 + 0.019 * sin(pi * t) + 0.014 * t, 0.009 - 0.025 * t, -0.057 - 0.109 * t
    ),
    lambda t: 0.018 - 0.008 * t,
    skin,
)
bead(hand + pt(0.055, -0.028, -0.046), 0.011, skin)
# Overlapping autumn cloth panels. Each remnant is measured from the
# paintings; neighbouring panels part from one another as the twins walk.
brush.bone = "Body"


def skirt(u, v, thickness=0):
    a = tau * u
    z, r, d = at(
        v,
        [
            (1.318, 0.196, 0.137),
            (1.191, 0.264, 0.172),
            (1.067, 0.308, 0.214),
            (0.876, 0.359, 0.249),
            (0.657, 0.419, 0.284),
            (0.437, 0.461, 0.317),
            (0.208, 0.486, 0.341),
        ],
    )
    fold = 0.013 * sin(21 * a + 3 * v) + 0.01 * cos(13 * a - 4 * v)
    return pt(
        (r + fold + thickness) * cos(a),
        (0.031 * v + (d + fold + thickness) * sin(a)),
        z,
    )


brush.bone = "Underskirt"
patch(
    "Lining",
    lambda u, v: skirt(u, 0.924 * v, -0.009),
    101,
    34,
    rear,
    lambda u, v: (331 + 58 * cos(tau * u), 216 + 311 * v),
)
remnants = [
    (front, 358, 279, 61, 62),
    (front, 390, 429, 42, 32),
    (front, 309, 393, 27, 46),
    (front, 332, 478, 44, 56),
    (front, 392, 492, 33, 58),
    (rear, 268, 291, 32, 41),
    (rear, 341, 359, 35, 63),
    (rear, 319, 250, 28, 61),
    (rear, 380, 414, 29, 83),
    (rear, 294, 452, 46, 77),
]


def stitch(path, across, count):
    for k in range(count):
        t = (k + 0.45) / count
        a = path(t)
        b = across(t)
        tube(
            lambda x: a.lerp(b, x)
            + Z * 0.002 * sin(pi * x)
            + 0.003 * (a - waist).normalized() * sin(pi * x),
            0.0022,
            thread,
            5,
        )


for i in range(14):
    brush.bone = "Panel." + str(i)

    def panel(u, v):
        a = (i + (u - 0.5) * 1.173 + 0.081 * sin(4 * v + i)) / 14
        t = v * (
            0.977 + 0.024 * sin(i * 3) + 0.023 * cos(5 * u + i) + 0.008 * sin(31 * u)
        )
        return skirt(a, t, 0.016 + 0.005 * sin(11 * u + v * 15))

    x = 215 + ((i * 39) % 176)
    patch(
        "Full gore",
        panel,
        17,
        32,
        rear,
        lambda u, v: (max(255, x) + 21 * u, 244 + 287 * v),
    )
    for j in range(3):
        mat, x, y, w, h = remnants[(i * 3 + j * 7) % len(remnants)]
        start = 0.072 + j * 0.278 + 0.068 * sin(i * 5 + j)
        end = 0.36 + 0.278 * j + 0.08 * sin(i * 2 + j + 1)
        if j == 2:
            end = 0.975 + 0.031 * sin(7 * i)

        def square(u, v):
            t = (
                start
                + (end - start) * v
                + 0.019 * cos(5 * u + 2 * i + j)
                + 0.006 * sin(33 * u)
            )
            a = (
                i + (u - 0.5) * 1.024 + 0.08 * sin(4 * t + i) + 0.025 * sin(9 * v + j)
            ) / 14
            return skirt(
                a, t, 0.033 + 0.006 * cos(12 * u + t * 9) + 0.004 * sin(17 * v + u * 7)
            )

        patch("Patch", square, 16, 15, mat, lambda u, v: (x + w * u, y + h * v))
        stitch(lambda t: square(0.922, t), lambda t: square(1.047, t + 0.021), 6)
        if j < 2:
            stitch(lambda t: square(t, 0.958), lambda t: square(t + 0.021, 1.044), 5)
        for k in range(4):
            p = square(rng.random(), 1)
            drop = rng.uniform(0.011, 0.05)
            tube(
                lambda t: p + pt(0.004 * sin(9 * t), 0.002 * sin(7 * t), -t * drop),
                lambda t: 0.0028 * (1 - t) + 0.0002,
                rng.choice(reed),
                6,
            )
brush.bone = "Body"
oval(waist + Z * 0.036, right * 0.242, toward * 0.158, Z * 0.098, reed[2], 26)
for i in range(4):

    def sash(u, v):
        a = u * tau
        return pt(
            (0.239 + 0.01 * i) * cos(a),
            (0.163 + 0.008 * i) * sin(a),
            1.249
            + 0.022 * i
            + 0.033 * v
            + 0.039 * cos(a + 2 * i)
            + 0.009 * sin(7 * a + 3 * v),
        )

    patch(
        "Belt wraps",
        sash,
        65,
        6,
        front,
        lambda u, v: (336 + 17 * cos(tau * u), 212 + 5 * i + 6 * v),
    )
    tube(lambda t: sash(t, 0.9), 0.0038, reed[3], 53)
for f in (-1, 1):
    p = pt(-0.102 * f, 0.172 * f, 1.294)
    for j in range(3):
        ring(p, 0.022 * right + Z * 0.016 * j, 0.028 * Z, 0.0057, reed[4], 15)
        tube(
            lambda t: p + pt(0.078 * f * t - 0.013 * j, 0.039 * f * t, -0.126 * t),
            0.006,
            reed[3],
            12,
        )
# Sewn boots and layered ankle wrappings. The soles share one ground plane.
for s, (a, k, h, ankle) in legs.items():
    brush.bone = "Thigh." + s
    patch(
        "Breeches",
        arc(
            a,
            k - Z * 0.088,
            lambda u, v: 0.118 - 0.015 * u + 0.009 * sin(v * tau * 8 + u * 6),
        ),
        28,
        26,
        rear,
        lambda u, v: (295 + 26 * sin(v * tau), 346 + 154 * u),
    )
    brush.bone = "Shin." + s
    # A folded knee pad backs the hollow trouser cuff on the deepest bow.
    oval(k, right * 0.082, toward * 0.077, Z * 0.082, reed[1], 18)
    patch(
        "Puttee",
        arc(h, k, lambda u, v: 0.059 + 0.027 * u + 0.004 * cos(v * tau * 4)),
        27,
        24,
        front,
        lambda u, v: (275 + 3 * u + 9 * cos(v * tau), 601 - 62 * u),
    )
    for j in range(8):

        def wrap(u, v):
            a = tau * u
            progress = (j + u + 0.97 * v) * 0.105
            r = 0.064 + 0.024 * progress + 0.003 * sin(a * 5) + 0.005 * sin(pi * v)
            return h.lerp(k, progress) + pt(
                r * cos(a), r * sin(a), 0.015 * cos(a * 2 + j)
            )

        patch(
            "Linen wrap",
            wrap,
            24,
            5,
            front,
            lambda u, v: (273 + 0.39 * j + 9 * sin(u * tau), 604 - 6 * j - 9 * v),
        )
    for j in (-1, 1):

        def lace(t):
            b = t * tau * 2.27 * j
            r = 0.069 + 0.018 * t
            return h.lerp(k, 0.047 + 0.78 * t) + pt(r * cos(b), r * sin(b), 0)

        tube(lace, 0.007, reed[1], 60)
    brush.bone = ankle
    sole = h - Z * h.z

    # Welt and sole follow a boot last with a rounded toe, a lifted
    # instep and a narrow heel. Angle each foot away from its neighbour.
    yaw = Q(Z, 0.157 * int(s))

    def last(t, v):
        z, width, length, shift = facial(
            v,
            [
                (0, 0.066, 0.134, 0.048),
                (0.019, 0.072, 0.142, 0.055),
                (0.028, 0.074, 0.145, 0.055),
                (0.054, 0.074, 0.146, 0.056),
                (0.073, 0.073, 0.137, 0.052),
                (0.087, 0.068, 0.108, 0.038),
                (0.119, 0.066, 0.078, 0.013),
                (0.149, 0.063, 0.072, 0.004),
                (0.173, 0.068, 0.072, 0.001),
            ],
        )
        a = t * tau
        return sole + yaw @ pt(
            width * cos(a) * (0.946 + 0.113 * sin(a)),
            shift + length * sin(a),
            z + 0.0026 * sin(7 * a) * sin(pi * v),
        )

    patch(
        "Boot upper",
        last,
        49,
        25,
        front,
        lambda u, v: (265 + 13 * sin(tau * u) + 2 * v, 636 - 36 * v),
    )
    brush.grid(
        "Cobbler's sole",
        lambda u, v: last(u, 0).lerp(sole + toward * 0.042, v),
        44,
        3,
        ash,
    )
    for v in (0.081, 0.167, 0.219, 0.781, 0.968):
        tube(lambda t: last(t, v), 0.0039, oak if v > 0.15 else ash, 37)
    for j in range(24):
        tube(lambda t: last((j + 0.613 * t) / 24, 0.19), 0.00165, straw, 4)
    for j in range(4):
        for k in (-1, 1):

            def lace(t):
                return (
                    last(0.25 + k * 0.089 * (1 - 2 * t), 0.521 + 0.086 * (j + t))
                    + 0.004 * Z
                    + 0.003 * toward
                )

            bead(lace(0), 0.006, iron)
            tube(lace, 0.0032, reed[3], 13)
    for side in (-1, 1):
        tube(lambda t: last(0.25 + side * 0.115, 0.48 + 0.398 * t), 0.0037, oak, 15)
        tube(
            lambda t: last(0.25 + side * 0.149 * t, 0.317 + 0.104 * t),
            0.0027,
            straw,
            13,
        )
finish(body, rig, None)
for _, neck, *_ in twins:
    body.vertex_groups.new(name=neck)
for vert in body.data.vertices:
    seam = transition.get(tuple(vert.co))
    if seam:
        trunk, neck, mix = seam
        body.vertex_groups[trunk].add([vert.index], 1 - mix, "REPLACE")
        body.vertex_groups[neck].add([vert.index], mix, "REPLACE")

# Anchor the cloth at the belt. Only the free hem bunches up around the knees.
fixed = body.vertex_groups["Body"]
cloth = {
    g.index: g
    for g in body.vertex_groups
    if g.name.startswith("Panel.") or g.name == "Underskirt"
}
for v in body.data.vertices:
    group = cloth.get(v.groups[0].group) if v.groups else None
    if group and v.co.z > 0.419:
        weight = smooth((v.co.z - 0.419) / 0.791)
        group.add([v.index], 1 - weight, "REPLACE")
        fixed.add([v.index], weight, "REPLACE")


# Conflicting gestures from the two spines. The younger directs the
# fingertips, while the elder leans away to balance the shared arm.
def pose(name, t, p, key, beat):
    walk = name == "Move"
    stride = walk * sin(p)
    bob = walk * sin(2 * p)
    idle = sin(p) * (name == "Idle")
    breathe = sin(p * 2) * (name == "Idle")
    call = beat("Idle", 0.253, 0.412, 0.454, 0.632)
    draw = beat("Attack", 0.022, 0.273, 0.301, 0.468)
    lift = beat("Attack", 0.13, 0.359, 0.392, 0.516)
    strike = beat("Attack", 0.319, 0.505, 0.55, 0.758)
    follow = beat("Attack", 0.552, 0.707, 0.776, 0.972)
    shock = beat("Hit", 0, 0.212, 0.316, 0.741)
    recoil = beat("Hit", 0.19, 0.494, 0.609, 0.943)
    write = beat("Victory", 0.017, 0.353, 0.677, 0.918)
    dispute = beat("Victory", 0.328, 0.522, 0.553, 0.771)
    claim = beat("Victory", 0.669, 0.938)
    resist = beat("Yield", 0, 0.203, 0.247, 0.535)
    bow = beat("Yield", 0.096, 0.923)
    shift = pt(
        0.038 * stride + 0.037 * draw - 0.031 * strike - 0.029 * shock,
        -0.042 * draw + 0.067 * strike - 0.051 * shock + 0.012 * idle,
        0.008 * breathe
        - 0.011 * bob
        - 0.038 * draw
        - 0.044 * strike
        - 0.038 * follow
        - 0.051 * recoil
        - 0.202 * bow
        + 0.014 * claim,
    )
    key("Body", Q(), shift)
    spine = Q(
        right,
        0.025 * breathe
        - 0.097 * draw
        + 0.126 * strike
        - 0.189 * shock
        + 0.096 * recoil
        + 0.062 * write
        + 0.372 * bow,
    ) @ Q(
        Z,
        0.08 * stride
        + 0.262 * draw
        + 0.096 * strike
        + 0.174 * shock
        - 0.152 * write
        + 0.147 * dispute,
    )
    key("Spine", spine)
    key(
        "Greater trunk",
        Q(
            toward,
            0.073 * idle
            - 0.066 * stride
            + 0.141 * draw
            - 0.132 * strike
            + 0.173 * shock
            - 0.154 * write
            - 0.126 * dispute
            + 0.183 * claim
            + 0.192 * bow,
        )
        @ Q(
            right,
            0.042 * bob
            + 0.137 * draw
            - 0.107 * strike
            + 0.177 * follow
            - 0.172 * shock
            + 0.191 * recoil
            + 0.123 * write
            - 0.107 * claim
            + 0.166 * bow,
        ),
    )
    key(
        "Greater neck",
        Q(
            right,
            0.058 * breathe
            + 0.136 * call
            - 0.091 * draw
            + 0.192 * strike
            - 0.114 * shock
            + 0.165 * write
            + 0.219 * bow,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            0.161 * idle
            + 0.076 * stride
            + 0.251 * draw
            + 0.424 * strike
            - 0.138 * shock
            + 0.496 * write
            - 0.344 * claim
            - 0.172 * bow,
        )
        @ Q(
            right,
            0.089 * breathe
            + 0.157 * draw
            + 0.172 * strike
            + 0.164 * shock
            - 0.288 * claim
            + 0.297 * bow,
        ),
    )
    key(
        "Vacant sleeve",
        Q(
            right,
            0.091 * idle
            + 0.137 * stride
            - 0.195 * draw
            + 0.239 * strike
            - 0.296 * follow
            + 0.201 * shock
            - 0.299 * write
            - 0.39 * bow,
        ),
    )
    key(
        "Lesser trunk",
        Q(
            toward,
            -0.081 * idle
            + 0.059 * stride
            - 0.169 * draw
            + 0.078 * strike
            - 0.143 * shock
            + 0.039 * write
            + 0.13 * dispute
            + 0.079 * bow,
        )
        @ Q(
            right,
            -0.026 * bob
            - 0.062 * draw
            + 0.118 * strike
            - 0.088 * shock
            + 0.217 * recoil
            + 0.079 * write
            - 0.221 * resist
            + 0.233 * bow,
        ),
    )
    key(
        "Lesser neck",
        Q(
            right,
            -0.083 * breathe
            + 0.07 * stride
            - 0.127 * draw
            + 0.167 * strike
            + 0.181 * shock
            + 0.197 * write
            + 0.119 * bow,
        ),
    )
    key(
        "Speaking sister",
        Q(
            Z,
            -0.171 * idle
            - 0.089 * stride
            - 0.416 * draw
            - 0.349 * strike
            + 0.281 * shock
            - 0.589 * write
            - 0.213 * dispute
            + 0.119 * claim
            - 0.123 * bow,
        )
        @ Q(
            right,
            -0.128 * call
            + 0.169 * draw
            + 0.157 * strike
            - 0.283 * shock
            + 0.228 * write
            - 0.216 * claim
            - 0.271 * resist
            + 0.215 * bow,
        ),
    )
    key(
        "Voice",
        Q(
            right,
            0.028 * breathe
            + 0.05 * call
            + 0.027 * bob
            + 0.065 * strike
            + 0.049 * shock
            + (0.044 + 0.024 * sin(6 * p)) * write
            - 0.03 * bow,
        ),
    )
    key(
        "Underskirt",
        Q(
            right,
            0.018 * idle + 0.025 * bob + 0.032 * draw - 0.038 * strike + 0.037 * shock,
        ),
        Z * 0.153 * bow,
    )
    for j in range(14):
        a = tau * j / 14
        key(
            "Panel." + str(j),
            Q(
                right,
                0.022 * idle
                + 0.133 * cos(a) * stride
                + 0.038 * bob
                + 0.056 * draw
                - 0.097 * strike
                + 0.068 * follow
                + 0.087 * shock
                - 0.24 * bow * max(0, sin(a)),
            ),
            Z * (0.047 * max(0, cos(a) * stride) + 0.158 * bow),
        )
    for s, (a, k, h, ankle) in legs.items():
        side = int(s)
        phase = side * stride
        dest = (
            h + pt(0, -side * 0.144 * walk * cos(p), 0.099 * max(0, phase) ** 2) - shift
        )
        knee = k.lerp((a + dest) * 0.5, 0.43) + toward * (
            0.051
            + 0.058 * max(0, phase)
            + 0.039 * strike
            + 0.021 * draw
            + 0.022 * recoil
            + 0.176 * bow
        )
        thigh = (k - a).rotation_difference(knee - a)
        shin = (h - k).rotation_difference(dest - knee)
        key("Thigh." + s, thigh)
        key(
            "Shin." + s,
            thigh.inverted() @ shin,
            thigh.inverted() @ (knee - a) - (k - a),
        )
        key(ankle, shin.inverted(), shin.inverted() @ (dest - knee) - (h - k))
    # Limit reach to the combined lengths. The wrist describes a high
    # arc, then loops round to scratch the final letter in the air.
    target = wrist + pt(
        0.036 * idle
        + 0.082 * stride
        + 0.448 * draw
        + 0.179 * lift
        + 0.096 * strike
        - 0.168 * follow
        + 0.196 * shock
        + (0.146 + 0.069 * sin(4 * p)) * write
        + 0.039 * claim
        - 0.052 * bow,
        0.042 * breathe
        + 0.026 * stride
        + 0.194 * draw
        + 0.16 * lift
        + 0.424 * strike
        + 0.136 * follow
        + 0.027 * shock
        + (0.229 + 0.029 * cos(4 * p)) * write
        + 0.086 * resist
        + 0.14 * bow,
        0.019 * breathe
        + 0.032 * bob
        + 0.364 * draw
        + 0.224 * lift
        + 0.571 * strike
        + 0.334 * follow
        + 0.166 * shock
        + 0.115 * recoil
        + (0.476 + 0.048 * cos(6 * p)) * write
        + 0.069 * claim
        + 0.143 * resist
        + 0.071 * bow,
    )
    d = target - shoulder
    a = (elbow - shoulder).length
    b = (wrist - elbow).length
    length = min(d.length, a + b - 0.003)
    axis = d.normalized()
    target = shoulder + axis * length
    normal = pt(0.633, 0.199, -0.782)
    normal = (normal - axis * axis.dot(normal)).normalized()
    u = (length * length + a * a - b * b) / (2 * length)
    joint = shoulder + axis * u + normal * sqrt(max(0, a * a - u * u))
    upper = (elbow - shoulder).rotation_difference(joint - shoulder)
    lower = (wrist - elbow).rotation_difference(target - joint)
    key("Shared sleeve.proximal", upper)
    key("Shared sleeve.distal")
    key("Single writing arm.proximal")
    key("Single writing arm.distal", upper.inverted() @ lower)
    reach = Q(
        right,
        0.11 * breathe
        + 0.142 * stride
        - 0.409 * draw
        - 0.659 * lift
        - 1.771 * strike
        - 0.96 * follow
        - 0.16 * shock
        - 1.672 * write
        - 0.227 * resist
        - 0.437 * bow,
    ) @ Q(
        toward,
        -0.143 * idle
        + 0.259 * draw
        - 0.268 * strike
        + 0.521 * follow
        + 0.481 * shock
        - 0.189 * write,
    )
    key("Writing hand", lower.inverted() @ reach)
    for j, digit in enumerate((*digits, "Thumb")):
        key(
            digit,
            Q(
                right,
                0.096 * idle
                + 0.121 * stride
                + 0.491 * draw
                - 0.204 * strike
                + 0.357 * follow
                + 0.441 * shock
                + (0.634 if j else -0.161) * write
                + 0.381 * bow,
            )
            @ Q(toward, (j - 1.7) * (0.102 * strike + 0.054 * shock - 0.051 * write)),
        )


bake(rig, (104, 42, 50, 22, 73, 54), pose)
