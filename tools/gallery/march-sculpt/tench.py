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
for s in (-1, 1):
    k = "." + str(s)
    brush.bone = "Foot" + k

    def boot(u, v):
        a = u * 2 * pi
        z, w, l, off = [
            (0, 0.065, 0.15, -0.054),
            (0.024, 0.07, 0.154, -0.054),
            (0.064, 0.072, 0.16, -0.066),
            (0.094, 0.065, 0.143, -0.064),
            (0.115, 0.063, 0.085, -0.02),
            (0.16, 0.057, 0.061, 0),
            (0.21, 0.064, 0.071, 0),
            (0.28, 0.063, 0.062, 0),
            (0.49, 0.074, 0.078, 0),
        ][round(v * 8)]
        return V(
            (
                s * 0.124 + w * sin(a) - s * 0.08 * (l * cos(a) + off),
                0.056 * s + off - l * cos(a),
                z,
            )
        )

    surface(
        "Sodden boot",
        boot,
        36,
        8,
        front,
        lambda u, v: (0.47 + s * 0.056 + 0.015 * sin(2 * pi * u), 0.045 + 0.1 * v),
    )
    for i in range(5):
        brush.tube(
            "Puttee",
            lambda u: V(
                (
                    s * 0.124 + 0.066 * sin(2 * pi * u),
                    0.056 * s - 0.071 * cos(2 * pi * u),
                    0.15 + i * 0.027 + 0.016 * sin(2 * pi * u + i),
                )
            ),
            lambda u: 0.008,
            peat if i % 2 else flax,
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
# A continuous curved throat, with a soft transition across the second joint.
brush.bone = neck


def throat(u, v):
    a = 2 * pi * u
    r = 0.054 + 0.024 * (1 - v) ** 5 + 0.006 * sin(6 * a + v * 3) + 0.012 * v
    tangent = (arch(v + 0.001) - arch(v - 0.001)).normalized()
    side = Y.cross(tangent).normalized()
    return arch(v) + r * (sin(a) * side - cos(a) * tangent.cross(side))


o = surface(
    "Eel throat",
    throat,
    48,
    48,
    front,
    lambda u, v: (0.454 + 0.088 * v * v + 0.025 * sin(u * 2 * pi), 0.726 + 0.159 * v),
)
g = o.vertex_groups.new(name="Throat")
for v in o.data.vertices:
    f = max(0, min(1, (v.index // 49 - 18) / 12))
    o.vertex_groups[neck].add([v.index], 1 - f, "REPLACE")
    g.add([v.index], f, "REPLACE")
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
    0.0023,
    folder / "afterward-studio/harl_tench/face-points.json",
)


def cap(u, v):
    a = 2 * pi * u
    b = (2.56 - 0.98 * cos(a)) * (1 - v)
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
        lambda t: (0.003 + 0.005 * (i % 4 == 0)) * (1 - t**3),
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
