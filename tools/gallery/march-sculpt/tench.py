"""Harl Tench, cistern listener. Start with the restored Afterward stage."""

import sys, bpy, bmesh
from pathlib import Path
from math import sin, cos, pi

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv, fit_face

folder = Path(bpy.data.filepath).parent
rig = bpy.data.objects["Harl Tench"]
body = bpy.data.objects["harl_tench · fitted organs, hands and dress"]
bpy.data.objects.remove(bpy.data.objects["geometry_0"], do_unlink=True)
# Retain the studio finger meshes and knotted cast net. Discard the duplicate head and fins.
m = bmesh.new()
m.from_mesh(body.data)
layer = m.verts.layers.deform.active
remove = []
for v in m.verts:
    g = body.vertex_groups[max(v[layer].keys(), key=v[layer].get)].name
    if g.startswith("Hand"):
        s = int(g.split(".")[1])
        v.co = (
            V((s * 0.073, -0.31, 0.78))
            + (v.co - V((0.047 + s * 0.037, -0.267, 0.72))) * 1.13
        )
    elif g == "Spine" and any(f.material_index == 4 for f in v.link_faces):
        v.co.y -= 0.076
    else:
        remove.append(v)
bmesh.ops.delete(m, geom=remove, context="VERTS")
flesh = material("River clay", (0.185, 0.097, 0.071))
body.data.materials.append(flesh)
for face in m.faces:
    if face.material_index not in (3, 4):
        face.material_index = 5
m.to_mesh(body.data)
m.free()
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, pos, parent):
    b = bones.get(name) or bones.new(name)
    b.head = V(pos)
    b.tail = b.head + 0.06 * Z
    b.parent = bones[parent]


for name in ("Auditory fin.1", "Auditory fin.-1", "Crooked neck"):
    bones.remove(bones[name])
joint("Spine", (0, 0, 0.85), "Root")


def arch(t):
    return V(
        (
            -0.044 + 0.278 * t * t,
            -0.055 - 0.127 * t - 0.052 * t * t,
            1.245 + 0.68 * t - 0.16 * t * t,
        )
    )


neck = "Sweeping eel neck"
joint(neck, arch(0), "Spine")
joint("Throat", arch(0.5), neck)
joint("Head", arch(1), "Throat")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, (s * 0.17, -0.05, 1.205), "Spine")
    joint("Forearm" + k, (s * 0.141, -0.21, 0.955), "Arm" + k)
    joint("Hand" + k, (s * 0.073, -0.31, 0.78), "Forearm" + k)
    joint("Foot" + k, (s * 0.124, 0.056 * s, 0.115), "Root")
    joint("Ear fin" + k, arch(0.79) + s * 0.046 * X, "Throat")
    joint("Gill" + k, arch(0.39) + s * 0.052 * X, neck)
    joint("Train" + k, (s * 0.14, 0, 0.81), "Spine")
bpy.ops.object.mode_set(mode="OBJECT")
brush = portrait(rig)
front = paint("Cistern portrait", folder / "march-concepts/harl_tench.webp")
back = paint("Net and wrack", folder / "march-back-paintings/harl_tench-rear.webp")


def surface(name, fn, n, k, mat, mapuv):
    obj = brush.grid(name, fn, n, k, mat)
    uv(obj, lambda i: mapuv((i % (n + 1)) / n, (i // (n + 1)) / k))
    return obj


peat = material("Waterlogged leather", (0.039, 0.025, 0.018))
hemp = material("Coir", (0.19, 0.104, 0.055))
flax = material("Silt on flax", (0.097, 0.059, 0.036))


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def curve(points, t):
    t = max(0, min(1, t)) * (len(points) - 1)
    i = min(int(t), len(points) - 2)
    u = t - i
    a, b, c, d = [points[min(max(j, 0), len(points) - 1)] for j in range(i - 1, i + 3)]
    return b + 0.5 * u * (
        c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
    )


def bead(label, p, x, y, z, mat):
    brush.grid(
        label,
        lambda u, v: p
        - z * cos(v * pi)
        + sin(v * pi) * (x * cos(u * 2 * pi) + y * sin(u * 2 * pi)),
        11,
        7,
        mat,
    )


tar = material("Pitched leather", (0.013, 0.009, 0.006))
cork = material("Net floats", (0.111, 0.034, 0.017))
oak = material("Peat stain", (0.058, 0.033, 0.015))
brass = material("Oxidised brass", (0.172, 0.093, 0.041))
brass.metallic = 0.45
brass.roughness = 0.46
for s in (-1, 1):
    k = "." + str(s)
    brush.bone = "Foot" + k
    # The edges of both soles retain the original flat ground contact.
    # Heel, narrow waist, toe-box and vamp are cut on an asymmetric last.
    center = V((s * 0.124, s * 0.056, 0))
    toe = (s * 0.116 * X - Y).normalized()
    across = Z.cross(toe)
    last = [
        (0.0001, 0.001, 0.062, -0.058),
        (0.0001, 0.057, 0.192, 0.071),
        (0.008, 0.066, 0.204, 0.077),
        (0.019, 0.071, 0.209, 0.081),
        (0.026, 0.07, 0.204, 0.078),
        (0.033, 0.068, 0.202, 0.077),
        (0.045, 0.069, 0.203, 0.079),
        (0.063, 0.067, 0.201, 0.075),
        (0.077, 0.062, 0.188, 0.071),
        (0.088, 0.06, 0.157, 0.068),
        (0.107, 0.059, 0.108, 0.066),
        (0.129, 0.057, 0.074, 0.064),
        (0.164, 0.056, 0.063, 0.063),
        (0.211, 0.061, 0.07, 0.068),
        (0.253, 0.063, 0.064, 0.067),
        (0.309, 0.06, 0.062, 0.06),
        (0.49, 0.075, 0.071, 0.069),
    ]

    def boot(u, v):
        z, w, f, b = [curve(col, v) for col in zip(*last)]
        a = u * 2 * pi
        d = 0.5 * (f - b + (f + b) * cos(a))
        flared = 1 + 0.178 * cos(a) - 0.089 * cos(3 * a)
        roll = 0.009 * smooth((d - 0.138) / 0.056) + 0.012 * smooth(
            (0.035 - abs(d - 0.019)) / 0.029
        )
        folds = 0.003 * sin(6 * a + 89 * z) * smooth((z - 0.042) / 0.096)
        return (
            center
            + toe * d
            + across
            * ((w * flared + folds) * sin(a) - s * 0.012 * max(0, d / 0.213) ** 2)
            + Z * (max(0, z) + roll * (1 - smooth((z - 0.019) / 0.077)))
        )

    brush.grid("Heel and outsole", lambda u, v: boot(u, v * 0.25), 45, 13, tar)
    surface(
        "Waxed vamp",
        lambda u, v: boot(u, 0.25 + 0.75 * v),
        45,
        36,
        front,
        lambda u, v: (0.441 + s * 0.038 + 0.017 * sin(2 * pi * u), 0.035 + 0.098 * v),
    )
    for v, r, m in [
        (0.193, 0.0037, peat),
        (0.251, 0.0048, oak),
        (0.279, 0.0023, tar),
        (0.69, 0.0036, peat),
    ]:
        brush.tube("Welt", lambda u: boot(u, v), lambda u: r, m, 49)
    for j in range(36):
        brush.tube(
            "Stitch",
            lambda u: boot((j + u * 0.56) / 36, 0.256) + Z * 0.004,
            lambda u: 0.0011,
            flax,
            3,
        )

    def strap(u, v):
        a = u * 2 * pi
        return boot(u, 0.727 + 0.052 * v - 0.041 * cos(a) + 0.018 * sin(a)) + (
            0.004 + 0.003 * sin(pi * v)
        ) * (across * sin(a) + toe * cos(a))

    surface(
        "Instep strap",
        strap,
        44,
        6,
        back,
        lambda u, v: (0.476 + 0.011 * sin(2 * pi * u), 0.099 + 0.017 * v),
    )
    for v in [0, 1]:
        brush.tube("Strap edge", lambda u: strap(u, v), lambda u: 0.0021, oak, 45)
    t = 0.2 if s > 0 else 0.8
    brush.tube(
        "Buckle",
        lambda u: strap(t + 0.043 * cos(2 * pi * u), 0.5 + 0.66 * sin(2 * pi * u))
        + X * s * 0.004,
        lambda u: 0.0029,
        brass,
        19,
    )
    for sign in (-1, 1):
        for j in range(3):
            p = boot(sign * 0.057, 0.563 + 0.043 * j)
            bead("Eyelet", p, X * 0.004, Y * 0.004, Z * 0.004, brass)
            if j < 2:
                brush.tube(
                    "Lacing",
                    lambda u: boot(sign * 0.057 * (1 - 2 * u), 0.563 + 0.043 * (j + u))
                    + toe * 0.003,
                    lambda u: 0.0024,
                    peat,
                    12,
                )
    for i in range(5):

        def binding(u, v):
            a = u * 2 * pi
            return (
                center
                + (0.066 + 0.005 * sin(pi * v)) * (across * sin(a) + toe * cos(a))
                + Z * (0.163 + 0.028 * i + 0.015 * sin(a + 1.834 * i) + 0.032 * v)
            )

        surface(
            "Puttee",
            binding,
            33,
            5,
            back,
            lambda u, v: (0.459 + 0.017 * sin(2 * pi * u), 0.066 + 0.022 * v),
        )
        brush.tube(
            "Fold",
            lambda u: binding(u, 0.881),
            lambda u: 0.0026,
            oak if i % 2 else tar,
            35,
        )
    # Side panels have their own pendulum pivots.
    for j in range(3):
        brush.bone = "Spine"

        def coat(u, v):
            a = s * (pi * u + 0.03 * sin(8 * v + 5 * u))
            r = (
                0.013 * sin(82 * u + 4 * v)
                + 0.007 * sin(141 * u - 7 * v)
                + 0.004 * cos(39 * v + u * 7)
            )
            w = 0.356 - 0.124 * v - 0.152 * v**19 + r + 0.019 * j
            d = 0.209 - 0.048 * v - 0.082 * v**15 + r + 0.026 * j
            hem = (
                0.23
                + 0.11 * u
                + 0.043 * sin(34 * u)
                + 0.026 * sin(87 * u)
                + 0.011 * cos(199 * u)
                + [0, 0.19, 0.56][j]
            )
            return V(
                (
                    w * sin(a) - 0.037 * v,
                    d * -cos(a) + 0.018 - 0.065 * v**6,
                    hem + (1.342 - hem) * v,
                )
            )

        for half, mat in enumerate([front, back]):
            # Overlap at the side seam. Sample cloth clear of the painted sleeves.
            def panel(u, v):
                l = (u if s > 0 else 1 - u) * 0.505 + 0.495 * half
                if j == 2:
                    l = 0.21 + 0.74 * l
                if j == 1:
                    l = 0.07 + 0.84 * l
                return coat(l, v)

            def dye(u, v):
                x, y, z = panel(u, v)
                return (
                    (
                        0.441 + s * (0.104 + 0.018 * sin(7 * u + v))
                        if half == 0
                        else 0.495 - 0.245 * x
                    ),
                    0.235 + (z - 0.23) * 0.349 + 0.017 * sin(9 * u),
                )

            panel_obj = surface("Frayed mantle", panel, 55, 40, mat, dye)
            if j == 0:
                train = panel_obj.vertex_groups.new(name="Train" + k)
                for v in panel_obj.data.vertices:
                    w = max(0, min(1, (0.85 - v.co.z) * 2.6))
                    train.add([v.index], w, "REPLACE")
                    panel_obj.vertex_groups["Spine"].add([v.index], 1 - w, "REPLACE")
        for edge in (0, 1):
            brush.tube(
                "Bound edge", lambda v: panel(edge, v), lambda v: 0.005, flax, 37
            )
    brush.bone = "Arm" + k

    def sleeve(u, v):
        a = u * 2 * pi
        w = 0.066 + 0.038 * sin(pi * v) + 0.009 * cos(8 * a + 3 * v)
        return V(
            (
                s * (0.141 + 0.029 * v) + w * sin(a),
                -0.21 + 0.16 * v - w * cos(a),
                0.91 + 0.38 * v + 0.02 * sin(a),
            )
        )

    surface(
        "Gathered wool",
        sleeve,
        40,
        28,
        front,
        lambda u, v: (0.468 + s * 0.072 + 0.027 * sin(2 * pi * u), 0.485 + 0.138 * v),
    )
    brush.bone = "Forearm" + k

    def linen(u, v):
        a = 2 * pi * u
        w = 0.047 + 0.024 * v + 0.035 * (1 - v) ** 8 + 0.007 * sin(9 * a + v * 3)
        return V(
            (
                s * (0.073 + 0.068 * v) + w * sin(a),
                -0.31 + 0.1 * v - w * cos(a),
                0.754 + 0.281 * v + 0.016 * sin(7 * a) * (1 - v),
            )
        )

    surface(
        "Shirt",
        linen,
        44,
        18,
        front,
        lambda u, v: (0.466 + s * 0.05 + 0.023 * sin(2 * pi * u), 0.45 + 0.12 * v),
    )
    for j in range(3):
        brush.tube("Cuff", lambda u: linen(u, 0.1 + 0.047 * j), lambda u: 0.004, hemp)
brush.bone = "Spine"


def hood(u, v):
    a = 2 * pi * u
    r = 0.173 - 0.091 * v + 0.011 * sin(11 * a + 3 * v) + 0.01 * sin(v * 9)
    return V(
        (
            -0.04 + r * sin(a),
            -0.069 - r * cos(a),
            1.293 + 0.096 * v - 0.114 * max(0, cos(a)) ** 3 + 0.018 * cos(a * 4),
        )
    )


surface(
    "Turned collar",
    hood,
    72,
    18,
    back,
    lambda u, v: (0.493 + 0.081 * cos(7 * u), 0.63 + 0.054 * v),
)
for i in [0, 1]:
    brush.tube(
        "Twined cord",
        lambda u: hood(u, 0.94 - 0.09 * i),
        lambda u: 0.005,
        hemp if i else peat,
        72,
    )
# Cinch the fishing net into the shoulder seams with knotted cords.
for s in (-1, 1):

    def line(t):
        return V(
            (
                -0.043 + s * (0.12 + 0.118 * sin(pi * t)),
                0.012 - 0.198 * cos(pi * t),
                1.065 + 0.287 * sin(pi * t) - 0.132 * t,
            )
        )

    for i in [0, 1]:
        brush.tube(
            "Laid rope",
            lambda t: line(t)
            + X * 0.004 * cos(t * 97 + pi * i)
            + Z * 0.004 * sin(t * 97 + pi * i),
            lambda t: 0.005,
            hemp if i else flax,
            98,
        )
    for j in range(4):
        brush.tube(
            "Net toggle",
            lambda u: line(0.18 * j + 0.17)
            + 0.013 * (X * sin(2 * pi * u) + Y * cos(2 * pi * u)),
            lambda u: 0.004,
            peat,
        )


# Keep the cast net, but gather it over a hollow willow creel.
# Each diagonal run passes over then under the next winding.
def basket(t, v):
    a = 2 * pi * t
    r = 0.071 + 0.103 * max(0, sin(v * pi)) ** 0.63 + 0.021 * v
    return V(
        (
            -0.067 + 0.054 * v + r * sin(a),
            0.186 + 0.053 * sin(pi * v) - r * 0.607 * cos(a),
            0.814 + 0.451 * v + 0.01 * cos(a * 3) * sin(pi * v),
        )
    )


for j in range(15):
    brush.tube(
        "Willow rib",
        lambda t: basket(j / 15, t),
        lambda t: 0.0056,
        oak if j % 3 else flax,
        19,
    )
for v in [0.016, 0.066, 0.129, 0.238, 0.454, 0.675, 0.819, 0.91, 0.948, 0.99]:
    for i in range(2):
        brush.tube(
            "Twill",
            lambda t: basket(t, v) + Z * 0.004 * cos(30 * pi * t + pi * i),
            lambda t: 0.004,
            flax if i else peat,
            50,
        )
for side in (-1, 1):
    for j in range(8):
        brush.tube(
            "Net bias",
            lambda t: basket(j / 8 + side * t * 0.477, t)
            + Y * (0.008 + 0.004 * sin(15 * pi * t) * side),
            lambda t: 0.0032,
            hemp if side > 0 else flax,
            39,
        )

    def yoke(u):
        return curve(
            [
                basket(0.5 + side * 0.223, 0.74),
                V((-0.056 + side * 0.194, 0.171, 1.245)),
                V((-0.043 + side * 0.236, 0.053, 1.275)),
                V((-0.043 + side * 0.226, -0.032, 1.216)),
                V((-0.037 + side * 0.262, -0.146, 1.08)),
                V((-0.045 + side * 0.222, -0.205, 0.969)),
            ],
            u,
        )

    for i in range(2):
        brush.tube(
            "Harness",
            lambda t: yoke(t)
            + 0.004 * (X * cos(t * 97 + pi * i) + Z * sin(t * 97 + pi * i)),
            lambda t: 0.0056,
            flax if i else hemp,
            69,
        )
    for j in range(3):
        p = basket(0.5 + side * (0.102 + 0.06 * j), 0.249 + 0.16 * j)
        end = p - Z * (0.054 + 0.01 * j) + Y * 0.019 + side * X * 0.016
        brush.tube("Drop", lambda u: p.lerp(end, u), lambda u: 0.0047, hemp, 7)
        bead("Clay sinker", end, X * 0.021, Y * 0.023, Z * 0.031, cork)
        brush.tube(
            "Lashing",
            lambda u: end + X * 0.022 * sin(2 * pi * u) + Y * 0.024 * cos(2 * pi * u),
            lambda u: 0.0027,
            flax,
            18,
        )
    for j in range(3):
        p = yoke(0.396 + 0.277 * j)
        bead("Chestnut float", p, X * 0.018, Y * 0.021, Z * 0.027, cork)
        brush.tube(
            "Hitch",
            lambda u: p + X * 0.018 * sin(2 * pi * u) + Y * 0.021 * cos(2 * pi * u),
            lambda u: 0.003,
            flax,
            17,
        )
for j in range(6):
    for i in range(6):
        # Tie the knots exactly where the two opposed bias runs intersect.
        t = (j + 1) / (16 * 0.477)
        p = basket((i + 1) / 8 + (j + 1) / 16, t) + Y * 0.008
        bead("Square knot", p, X * 0.008, Y * 0.007, Z * 0.006, flax)
# The long throat widens into paired muscle bands at the clavicles.
# In the first third of the bend the skin increasingly follows the neck.
brush.bone = neck


def throat(u, v):
    a = u * 2 * pi
    r = 0.054 + 0.018 * (1 - v) ** 5 + 0.003 * sin(a * 6 + v * 3) + 0.012 * v
    tendon = (
        0.004 * sin(pi * v) ** 0.676 * (cos(9 * a + 3 * v) + 0.59 * sin(13 * a - 2 * v))
    )
    flare = (1 - smooth(v / 0.344)) ** 2
    x = r + tendon + flare * (0.078 + 0.006 * sin(5 * a))
    y = r + tendon + flare * (0.056 + 0.018 * cos(a))
    tangent = (arch(v + 0.001) - arch(v - 0.001)).normalized()
    side = Y.cross(tangent).normalized()
    return (
        arch(v)
        + x * sin(a) * side
        - y * cos(a) * tangent.cross(side)
        - Z * 0.058 * flare * cos(a)
    )


def bind(o, values):
    g = o.vertex_groups.new(name="Throat")
    base = o.vertex_groups.new(name="Spine")
    for v, x in zip(o.data.vertices, values):
        upper = smooth((x - 0.352) / 0.295)
        lower = 1 - smooth((x - 0.026) / 0.251)
        o.vertex_groups[neck].add([v.index], 1 - upper - lower, "REPLACE")
        g.add([v.index], upper, "REPLACE")
        base.add([v.index], lower, "REPLACE")


o = surface(
    "Eel throat",
    throat,
    65,
    53,
    front,
    lambda u, v: (0.454 + 0.088 * v * v + 0.023 * sin(u * 2 * pi), 0.726 + 0.159 * v),
)
bind(o, [(v.index // 66) / 53 for v in o.data.vertices])
for s in (-1, 1):
    for j in range(3):

        def cord(u, v):
            t = 0.027 + 0.882 * u
            a = s * (0.081 + 0.018 * j + 0.093 * u + 0.012 * sin(5 * u + j))
            normal = V((sin(a * 2 * pi), -cos(a * 2 * pi), 0))
            cross = normal.cross(Z)
            r = (0.0029 + 0.0013 * j) * sin(pi * u) ** 0.78
            return throat(a, t) + r * (
                cross * cos(2 * pi * v) + normal * sin(2 * pi * v)
            )

        strand = surface(
            "Tendon",
            cord,
            44,
            7,
            front,
            lambda u, v: (
                0.457 + 0.082 * u * u,
                0.729 + 0.158 * u + 0.004 * cos(v * 2 * pi),
            ),
        )
        bind(
            strand, [0.027 + 0.882 * (v.index % 45) / 44 for v in strand.data.vertices]
        )
# Rolled and frayed return of the hood. The lower edge meets the coat
# while the upper edge is sewn to the expanding throat.
brush.bone = "Spine"


def inner(u, v):
    a = u * 2 * pi
    p = hood(u, 1)
    q = throat(u, 0.196 - 0.041 * cos(a))
    return p.lerp(q, v) + sin(pi * v) * (
        V((0.011 * sin(a), -0.011 * cos(a), 0.006 + 0.008 * sin(7 * a)))
    )


lip = surface(
    "Folded neckline",
    inner,
    77,
    9,
    back,
    lambda u, v: (0.482 + 0.021 * sin(u * 2 * pi), 0.721 + 0.034 * v),
)
g = lip.vertex_groups.new(name=neck)
for vert in lip.data.vertices:
    w = smooth((vert.index // 78) / 9) * smooth(
        (0.17 - 0.041 * cos(2 * pi * (vert.index % 78) / 77)) / 0.251
    )
    lip.vertex_groups["Spine"].add([vert.index], 1 - w, "REPLACE")
    g.add([vert.index], w, "REPLACE")
for s in (-1, 1):

    def lapel(u, v):
        p = curve(
            [
                V((-0.044, -0.191, 1.008)),
                V((-0.044 + s * 0.056, -0.204, 1.161)),
                V((-0.044 + s * 0.134, -0.162, 1.263)),
                V((-0.044 + s * 0.156, 0.001, 1.316)),
                V((-0.044, 0.119, 1.277)),
            ],
            u,
        )
        return p + max(0, sin(pi * u)) ** 0.47 * (
            X * s * 0.044 * (2 * v - 1) + Z * 0.036 * v - Y * 0.021 * sin(v * pi)
        )

    surface(
        "Torn lapel",
        lapel,
        34,
        8,
        back,
        lambda u, v: (0.46 + 0.025 * v, 0.616 + 0.123 * u),
    )
    for v in [0.106, 0.944]:
        brush.tube("Cord edge", lambda u: lapel(u, v), lambda u: 0.003, oak, 37)
    for j in range(4):
        row = 0.068 * j + 0.036
        pin = lapel(row, 0.551) - Y * 0.003
        brush.tube(
            "Button loop",
            lambda u: lapel(
                row + 0.014 * sin(2 * pi * u), 0.551 + 0.217 * cos(2 * pi * u)
            )
            - Y * 0.002,
            lambda u: 0.0023,
            flax,
            17,
        )
        bead(
            "Frog",
            pin,
            X * 0.008,
            Y * 0.008,
            Z * 0.011,
            brass,
        )
rim = material("Capillary copper", (0.36, 0.125, 0.052))
vein = material("Gill cartilage", (0.325, 0.213, 0.134))
for s in (-1, 1):
    for high in (False, True):
        brush.bone = ("Ear fin" if high else "Gill") + "." + str(s)
        origin = arch(0.79 if high else 0.39) + s * 0.035 * X

        def fin(u, v):
            w = sin(pi * u) ** 0.52 if 0 < u < 1 else 0
            return origin + V(
                (
                    s * (0.213 * u + 0.03 * w * v),
                    0.09 * u + 0.03 * sin(pi * u) + 0.008 * sin(19 * v) * w,
                    (-0.067 if high else -0.129) * u + (0.165 * v - 0.07) * w,
                )
            )

        surface(
            "Listening fan",
            fin,
            36,
            18,
            front,
            lambda u, v: (
                0.53 - 0.105 * u,
                0.903 - 0.031 * u + 0.046 * (v - 0.5) * sin(pi * u),
            ),
        )
        for j in range(9):
            brush.tube(
                "Blood vessel",
                lambda u: fin(u, j / 8),
                lambda u: (0.004 if j in (0, 8) else 0.0015) * (1 - 0.45 * u),
                rim if j % 2 == 0 else vein,
                24,
            )
brush.bone = "Head"
local, right, fw, up, pts, skin = fit_face(
    folder,
    "harl_tench",
    rig,
    brush,
    front,
    arch(1),
    0.18,
    -0.14,
    1.99,
    False,
    0.53,
    0.0047,
    folder / "afterward-studio/harl_tench/face-points.json",
)


# Keep the traced mouth and brow, opening the pale gaze just enough
# to catch light. Blend the chin into the old portrait's exposed return.
dark = material("Pale socket", (0.049, 0.022, 0.016))
milk = material("Clouded cornea", (0.456, 0.37, 0.292))
mist = material("Milky iris", (0.303, 0.251, 0.208))
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    label = obj.name.split(".")[0]
    if label == "Mandible return":
        obj.data.materials[0] = front
        uv(
            obj,
            lambda i: (0.584 + 0.017 * (i % 23) / 22, 0.892 + 0.017 * (i // 23) / 9),
        )
    if label in (
        "Cornea",
        "Lash charcoal",
        "Hazel",
        "Catchlight",
        "Orbital rim",
        "Upper lash",
    ):
        for vertex in obj.data.vertices:
            vertex.co += fw * 0.0029 + up * 0.00075
    if label == "Cornea":
        obj.data.materials[0] = milk
    if label in ("Lash charcoal", "Hazel"):
        obj.data.materials[0] = mist
    if label == "Orbital rim":
        obj.data.materials[0] = skin
for sign, indices in [(-1, [70, 63, 105, 66, 107]), (1, [300, 293, 334, 296, 336])]:
    for i in range(5):

        def brow(t):
            return (
                curve([pts[a] for a in indices], t)
                + fw * (0.0011 + 0.00041 * i)
                + up * (0.001 * i - 0.004 + 0.001 * sin(t * 6 + i))
            )

        brush.tube(
            "Silt brow",
            brow,
            lambda t: 0.00083 * sin(t * pi),
            peat if i % 2 else oak,
            17,
        )
    nostril = pts[98 if sign < 0 else 327]
    bead(
        "Nostril",
        nostril + fw * 0.0006,
        right * 0.0032,
        -fw * 0.0013,
        up * 0.0016,
        dark,
    )


def line_of_lip(t):
    return curve([pts[i] for i in (61, 81, 13, 311, 291)], t) + fw * 0.001 - up * 0.001


brush.tube("Breath", line_of_lip, lambda t: 0.0002 + 0.0013 * sin(t * pi), dark, 21)


def cap(u, v):
    a = 2 * pi * u
    b = (2.56 - 1.394 * cos(a)) * (1 - v)
    return local(
        0.091 * sin(a) * sin(b), 0.092 * cos(a) * sin(b) - 0.02, 0.116 * cos(b)
    )


surface(
    "Damp crown",
    cap,
    48,
    20,
    back,
    lambda u, v: (0.462 + 0.043 * sin(2 * pi * u), 0.914 + 0.048 * v),
)
# Anchor each tapered forelock to the crown. The high hairline remains
# broken between the two temples when turning to listen.
for side in (-1, 1):
    for j in range(17):
        u = side * (j + 0.5) / 95

        def wave(t):
            a = u + side * (0.023 * sin(4 * t + 0.46 * j) + 0.051 * (1 - t))
            v = 0.659 * (1 - t) - (0.078 + 0.043 * sin(j * 4)) * (abs(t) ** 1.8)
            return (
                cap(a, v)
                + (fw * cos(2 * pi * a) + right * sin(2 * pi * a))
                * (0.001 + 0.006 * sin(7 * t + j) ** 2)
                + up * 0.0004
            )

        brush.tube(
            "Forelock",
            wave,
            lambda t: (0.0052 - 0.0032 * (j % 2)) * (1 - 0.894 * t**2),
            [peat, oak, tar, peat, flax][j % 5],
            21,
        )
        if j % 2 == 0:
            brush.tube(
                "Silver strand",
                lambda t: wave(t) + fw * 0.003,
                lambda t: 0.00076 * (1 - t**2),
                hemp if j % 4 else tar,
                18,
            )

for i in range(76):
    a = 1.01 + 4.27 * i / 75

    def lock(t):
        b = a + 0.21 * sin(7 * t + i) * t
        r = 0.047 + 0.059 * sin(pi * t * 0.68) + 0.011 * sin(11 * t + i * 7)
        return local(
            r * sin(b),
            r * cos(b) - 0.018,
            0.099
            - 0.218 * abs(t) ** 1.4
            + 0.025 * sin(i * 8) * t
            + 0.009 * cos(i + 13 * t),
        )

    brush.tube(
        "Weed curl",
        lock,
        lambda t: (0.003 + 0.0031 * (i % 4 == 0)) * (1 - t**3),
        [peat, flax, peat, peat, hemp][i % 5],
        18,
    )
finish(body, rig, None)


def pose(name, t, p, key, beat):
    walk = name == "Move"
    step = sin(p) if walk else 0
    drift = sin(p) if name == "Idle" else 0
    hear = beat("Idle", 0.21, 0.46, 0.54, 0.96)
    gather = beat("Attack", 0.01, 0.32, 0.38, 0.53)
    plunge = beat("Attack", 0.39, 0.55, 0.58, 0.84)
    snap = beat("Attack", 0.47, 0.575, 0.62, 0.77)
    return_wave = beat("Attack", 0.66, 0.84, 0.86, 1)
    hit = beat("Hit", 0, 0.19, 0.26, 0.91)
    shake = beat("Hit", 0.19, 0.41, 0.46, 0.86)
    find = beat("Victory", 0.05, 0.29, 0.34, 0.66)
    listen = beat("Victory", 0.36, 0.78)
    droop = beat("Yield", 0.06, 0.72)
    fade = beat("Yield", 0.38, 0.96)
    key(
        "Spine",
        Q(X, -0.104 * gather + 0.266 * plunge - 0.14 * hit + 0.15 * droop)
        @ Q(Z, 0.12 * step - 0.21 * gather + 0.13 * plunge - 0.17 * find),
        Z * (0.008 * drift - 0.038 * step**2 - 0.06 * droop),
    )
    key(
        neck,
        Q(
            Y,
            0.12 * drift
            - 0.41 * gather
            - 0.22 * plunge
            - 0.26 * hit
            - 0.43 * listen
            - 0.51 * droop,
        )
        @ Q(
            X, -0.13 * gather + 0.807 * plunge - 0.23 * hit + 0.41 * droop + 0.06 * step
        ),
    )
    key(
        "Throat",
        Q(
            X,
            0.34 * snap - 0.27 * return_wave + 0.17 * shake + 0.37 * fade + 0.13 * hear,
        )
        @ Q(Y, -0.3 * gather + 0.28 * snap + 0.21 * find - 0.12 * step),
    )
    key(
        "Head",
        Q(
            X,
            -0.073 * drift
            + -0.18 * gather
            - 0.15 * snap
            - 0.38 * hit
            + 0.14 * listen
            + 0.27 * fade,
        )
        @ Q(Z, 0.55 * hear - 0.71 * find + 0.64 * listen + 0.18 * step - 0.3 * shake)
        @ Q(Y, 0.36 * hear + 0.34 * listen - 0.27 * snap),
    )
    for s in (-1, 1):
        k = "." + str(s)
        fan = (
            0.16 * drift
            + 0.24 * step
            + 0.68 * gather
            - 0.57 * snap
            + 0.39 * return_wave
            - 0.6 * hit
            + 0.5 * listen
            - 0.98 * fade
        )
        key(
            "Ear fin" + k,
            Q(Y, -s * fan) @ Q(Z, s * (0.18 * hear + 0.61 * snap + 0.18 * shake)),
        )
        key(
            "Gill" + k,
            Q(Y, -s * (0.63 * fan + 0.24 * shake - 0.18 * return_wave + 0.12 * drift)),
        )
        key(
            "Arm" + k,
            Q(
                Y,
                -s
                * (
                    0.49 * gather
                    + 0.24 * plunge
                    + 0.29 * hit
                    + 0.09 * find
                    + 0.034 * drift
                ),
            )
            @ Q(X, 0.11 * s * step - 0.18 * gather - 0.46 * plunge + 0.14 * droop),
        )
        key(
            "Forearm" + k,
            Q(X, -0.41 * gather + 0.16 * hit - 0.14 * listen - 0.12 * step * s),
        )
        key(
            "Hand" + k,
            Q(
                X,
                0.21 * gather
                - 0.52 * plunge
                + 0.46 * shake
                + 0.11 * drift
                - 0.14 * fade,
            ),
        )
        key(
            "Foot" + k,
            Q(),
            Y * (s * 0.15 * step)
            + Z * (0.091 * max(0, s * cos(p)) ** 2 if walk else 0),
        )
        key(
            "Train" + k,
            Q(X, -0.24 * s * step + 0.135 * plunge - 0.08 * return_wave + 0.07 * hit)
            @ Q(Y, -s * (0.06 * gather + 0.05 * shake + 0.013 * drift)),
        )


bake(rig, (98, 34, 60, 18, 62, 48), pose)
