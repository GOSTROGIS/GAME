"""Model a second rib of bone behind Knell's original flying buttresses.
Keep the measured face and pivot every new component on existing controls.
"""

import bpy, bmesh, random
from math import sin, cos, pi, tau, exp
from mathutils import Vector as V
from performance import X, Y, Z


def refit(body, rig):
    mesh = body.data
    assert len(mesh.vertices) == 73686
    ink = mesh.materials[8]
    brownbone = mesh.materials[9]
    bronze = mesh.materials[6]
    edge = mesh.materials[7]
    iron = mesh.materials[5]
    linen = mesh.materials[4]
    wine = mesh.materials[3]
    nail = mesh.materials[2]
    original = mesh.materials[0]
    rng = random.Random(993)
    rand = rng.uniform

    def pigment(n, c, r=0.68):
        mat = bpy.data.materials.new(n)
        mat.use_nodes = True
        p = mat.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value = (*c, 1)
        p.inputs["Roughness"].default_value = r
        return mat

    ivory = pigment("Polished vertebral ridge", (0.312, 0.204, 0.143))
    bone = pigment("Weathered strut", (0.138, 0.081, 0.058))
    recess = pigment("Bone pore", (0.092, 0.047, 0.025))
    scarlet = pigment("Wine damask", (0.082, 0.013, 0.011))
    sanguine = pigment("Cope thread", (0.171, 0.031, 0.019))
    lace = pigment("Lace", (0.462, 0.324, 0.207))
    russet = pigment("Faded madder", (0.118, 0.034, 0.016))
    leather = pigment("Road leather", (0.054, 0.029, 0.017), 0.51)
    seam = pigment("Burnished piping", (0.124, 0.061, 0.028), 0.54)
    tread = pigment("Caulked sole", (0.024, 0.014, 0.011))
    skin = pigment("Finger", (0.282, 0.151, 0.097))
    blush = pigment("Knuckle", (0.237, 0.114, 0.073))
    groove = pigment("Umbra", (0.065, 0.021, 0.013))
    lip = pigment("Parched lip", (0.147, 0.049, 0.031))

    def blend(x, a, b):
        f = min(1, max(0, (x - a) / (b - a)))
        return f * f * (3 - 2 * f)

    def spline(rows, t):
        u = t * (len(rows) - 1)
        i = min(len(rows) - 2, max(0, int(u)))
        a, b, c, d = [rows[min(len(rows) - 1, max(0, k))] for k in range(i - 1, i + 3)]
        u -= i
        return b + 0.5 * u * (
            c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
        )

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    landmarks = [bm.verts[17385 + i].co.copy() for i in range(468)]
    assert abs(landmarks[33].z - 1.62255) < 0.0001
    df = bm.verts.layers.deform.active
    retire = []
    for v in bm.verts:
        bone_name = body.vertex_groups[
            max(v[df].items(), key=lambda pair: pair[1])[0]
        ].name
        x, y, z = v.co
        if bone_name.startswith(("Hand.", "Foot.")):
            retire.append(v)
        elif bone_name.startswith("Stride."):
            # Form a longer train behind the existing bell mounts. Keep
            # the front panel clear of the hanging bronze cups.
            v.co.y += blend(y, -0.038, 0.193) * (
                0.063 + 0.086 * blend(z, 1.39, 0.36)
            ) + 0.024 * blend(z, 1.39, 0.58)
            v.co.z += 0.048 * blend(z, 0.477, 0.154) * blend(y, 0.002, 0.144)
        elif bone_name.startswith(("Sleeve.", "Forearm.")):
            f = blend(z, 1.36, 0.921)
            v.co.y = y - 0.09 * f - 0.013
            v.co.x += (1 if x > 0 else -1) * 0.023 * f
        elif bone_name in ("Bell.1.0", "Bell.-1.0"):
            v.co.x -= (1 if x > 0 else -1) * 0.103 * blend(z, 1.503, 1.373)
            v.co.y -= 0.161 * blend(z, 1.503, 1.373)
        elif bone_name == "Root":
            if z > 1.5:
                for f in v.link_faces:
                    if f.material_index == 0:
                        f.material_index = 9
            v.co.y = y * 1.49
        elif bone_name == "Head" and v.index >= 21330:
            v.co.y += 0.017 * blend(y, -0.041, 0.067)
    bmesh.ops.delete(bm, geom=retire, context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    vs = []
    faces = []
    slots = []
    groups = {}
    texels = []
    mats = []

    def surface(fn, cols, rows, mat, reverse=False, uv=None):
        k = len(vs)
        if mat not in mats:
            mats.append(mat)
        slot = mats.index(mat)
        for j in range(rows + 1):
            for i in range(cols + 1):
                u, v = i / cols, j / rows
                p = fn(u, v)
                vs.append(p)
                texels.append(uv(u, v) if uv else (0.5 + p.x * 0.5, 0.5 * p.z))
                if j < rows and i < cols:
                    a = len(vs) - 1
                    f = (a, a + 1, a + cols + 2, a + cols + 1)
                    faces.append(f[::-1] if reverse else f)
                    slots.append(slot)
        groups.setdefault(joint, []).extend(range(k, len(vs)))

    def oval(p, x, y, z, c, n=14):
        surface(
            lambda u, v: p
            - z * cos(pi * v)
            + sin(pi * v) * (x * cos(tau * u) + y * sin(tau * u)),
            n,
            n // 2 + 1,
            c,
            x.cross(y).dot(z) < 0,
        )

    def bead(p, r, c, n=10):
        oval(p, r * X, r * Y, r * Z, c, n)

    def tube(fn, r, c, m=12, n=7):
        frames = []
        for i in range(m + 1):
            u = i / m
            d = (fn(u + 0.00001) - fn(u - 0.00001)).normalized()
            if i == 0:
                x = d.orthogonal().normalized()
            y = d.cross(x).normalized()
            x = y.cross(d)
            frames.append((x, y))

        def section(u, v):
            x, y = frames[round(v * m)]
            return fn(v) + (r(v) if callable(r) else r) * (
                x * cos(tau * u) + y * sin(tau * u)
            )

        surface(section, n, m, c)

    def line(ps, r, c, m=12, n=6):
        tube(
            lambda t: spline(ps, t),
            lambda t: r * (0.035 + 0.965 * sin(pi * t) ** 0.52),
            c,
            m,
            n,
        )

    def ring(p, x, y, r, c, n=24):
        tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, c, n, 6)

    def column(rows, c, n=28, m=24, fold=0):
        def point(u, v):
            x, y, z, rx, ry = (spline(vals, v) for vals in zip(*rows))
            a = tau * u
            frill = fold * (
                sin(a * 7 + v * 3)
                + 0.64 * sin(a * 11 - v)
                + 0.329 * sin(a * 19 + v * 4)
            )
            return V((x + (rx + frill) * sin(a), y - (ry + frill) * cos(a), z))

        surface(point, n, m, c, rows[0][2] > rows[-1][2])
        return point

    # The outer bridge curls around a second rear arch. Its open intervals
    # leave a triangular window at either side of the suspended head.
    for s in (-1, 1):
        joint = "Root"

        def p(x, y, z):
            return V((s * x, y, z))

        bridge = [
            p(0.384, 0.013, 1.521),
            p(0.419, 0.054, 1.628),
            p(0.464, 0.067, 1.761),
            p(0.337, 0.127, 1.808),
            p(0.204, 0.121, 1.877),
            p(0.091, 0.066, 1.913),
            p(0, 0.026, 1.923),
        ]
        rib = [
            p(0.335, 0.034, 1.54),
            p(0.318, 0.079, 1.65),
            p(0.267, 0.089, 1.76),
            p(0.204, 0.121, 1.877),
        ]
        for path, radii in [
            (bridge, [0.058, 0.051, 0.043, 0.032, 0.038, 0.039, 0.044]),
            (rib, [0.034, 0.025, 0.019, 0.027]),
        ]:

            def arc(v):
                return spline(path, v)

            def fascia(u, v):
                center = arc(v)
                t = (arc(v + 0.001) - arc(v - 0.001)).normalized()
                a = t.cross(Y).normalized()
                b = t.cross(a)
                r = spline(radii, v)
                r *= (
                    1
                    + 0.072 * sin(7 * tau * u + 6 * v)
                    + 0.052 * cos(13 * tau * u - 9 * v)
                )
                return center + (cos(tau * u) * a + sin(tau * u) * b * 1.212) * r

            surface(fascia, 21, 30, bone)
            for i in range(7):
                v0 = rand(0.002, 0.221)
                v1 = rand(0.687, 0.997)
                tube(
                    lambda t: fascia(
                        i / 7 + 0.038 * sin(4 * t + i), v0 + (v1 - v0) * t
                    ),
                    lambda t: 0.0001 + 0.0039 * sin(pi * t),
                    brownbone if i % 3 else ivory,
                    17,
                    6,
                )
        for x, z, width, depth in [
            (0.465, 1.763, 0.041, 0.123),
            (0.213, 1.876, 0.024, 0.143),
            (0.079, 1.926, 0.032, 0.103),
        ]:
            # Bridging struts weave across the sagittal cleft.
            a = p(x, -0.031, z)
            b = p(x + 0.006, depth, z)
            tube(
                lambda t: a.lerp(b, t) - Z * 0.022 * sin(pi * t),
                lambda t: width * (1.083 - 0.443 * sin(pi * t)),
                brownbone,
                16,
                15,
            )
            for k in (-1, 1):
                line(
                    [
                        a + 0.019 * Z,
                        a.lerp(b, 0.52) + Z * (width - 0.022) + s * X * k * 0.009,
                        b + 0.011 * Z,
                    ],
                    0.003,
                    ivory,
                )
        cap = p(0.461, -0.024, 1.772)
        oval(cap, X * 0.051, Y * 0.076, Z * 0.046, brownbone, 24)
        for side in (-1, 1):
            a = cap + Y * (0.069 * side)
            oval(a, X * 0.025, Y * 0.013, Z * 0.021, recess, 15)
            ring(a, X * 0.027, Z * 0.022, 0.006, bone)
            for j in range(8):
                u = j * 0.739
                q = a + 0.014 * (X * cos(u) + Z * sin(u))
                oval(
                    q + Y * 0.007 * side,
                    X * 0.004,
                    Y * 0.006,
                    Z * rand(0.003, 0.008),
                    leather,
                    9,
                )
        outer = [
            p(0.403, -0.046, 1.58),
            p(0.422, -0.069, 1.68),
            p(0.454, -0.078, 1.761),
            p(0.343, -0.067, 1.817),
            p(0.208, -0.029, 1.883),
            p(0.085, -0.023, 1.946),
            p(0, -0.019, 1.932),
        ]
        for i in range(3):
            line(
                [v + Z * (i * 0.007 - 0.006) - Y * (0.004 * i) for v in outer],
                0.0055 if i == 0 else 0.0024,
                brownbone if i < 2 else ivory,
                37,
                7,
            )
        # Tie each cord around the whole neck of the arch, including
        # the reverse. Let the two ropes cross underneath the clasp.
        for i in range(5):
            tube(
                lambda t: p(
                    0.374 + 0.091 * sin(t * tau),
                    0.015 - 0.137 * cos(t * tau),
                    1.564 + 0.013 * i + 0.021 * sin(tau * t + i),
                ),
                0.009,
                scarlet if i % 2 else wine,
                26,
                6,
            )
        hub = p(0.384, -0.123, 1.565)
        oval(hub, 0.039 * X, 0.019 * Y, 0.046 * Z, scarlet)
        ring(hub - 0.014 * Y, X * 0.038, Z * 0.044, 0.005, bronze)
        ring(hub - 0.019 * Y, X * 0.024, Z * 0.028, 0.0029, edge)
        bead(hub - 0.021 * Y, 0.012, iron)
        line([hub, p(0.381, -0.146, 1.519), p(0.406, -0.127, 1.46)], 0.004, bronze)
        # Pitted outer table. Fluted lines follow the load-bearing
        # curve from the posterior arch to the joint above the cuff.
        for j in range(6):
            a = j * 0.76
            path = [
                p(0.41 + 0.019 * cos(a), -0.057 + 0.024 * sin(a), 1.58),
                p(0.432 + 0.014 * cos(a), -0.065 + 0.026 * sin(a), 1.714),
                p(0.467 + 0.019 * cos(a), -0.084 + 0.026 * sin(a), 1.767),
                p(0.429, -0.087 + 0.011 * sin(a), 1.795),
                p(0.339, -0.064 + 0.018 * sin(a), 1.832),
            ]
            line(path, 0.0022 if j % 2 else 0.0029, ivory if j % 3 else recess, 22)
        # The pivot is fixed to the clasp. The forged bow and terminal
        # loop swing with the upper bell; the suspension cord nests inside.
        ring(p(0.401, -0.131, 1.496), X * 0.015, Z * 0.02, 0.0034, bronze)
        joint = f"Bell.{s}.0"
        eye = p(0.297, -0.293, 1.369)
        arm = [
            p(0.4, -0.131, 1.50),
            p(0.384, -0.174, 1.469),
            p(0.337, -0.24, 1.428),
            p(0.304, -0.287, 1.407),
            eye,
        ]
        tube(
            lambda t: spline(arm, t),
            lambda t: 0.0052 + 0.0012 * sin(pi * t),
            bronze,
            18,
            7,
        )
        line(
            [arm[0], p(0.38, -0.17, 1.434), p(0.337, -0.219, 1.398), arm[-2]],
            0.0038,
            iron,
            14,
        )
        ring(eye, X * 0.009, Z * 0.013, 0.0033, edge, 14)
        for j in (1, 3):
            bead(arm[j], 0.009, edge, 9)
        h = str(s)
        joint = "Stride." + h
        # A gathered cope breaks into two trailing damask panels.
        for back in (False, True):
            side = 1 if back else -1
            end = 0.398 if back else 0.506

            def hem(u, v):
                z = (1.572 * (1 - v) + v * end) + v**4 * (
                    0.069 * cos(7 * u + side)
                    + 0.016 * sin(23 * u)
                    + 0.013 * cos(47 * u)
                )
                angle = (
                    (-1.044 + 0.894 * u + 0.073 * sin(v * 5 + 0.2))
                    if not back
                    else (-1.172 + 2.478 * u + 0.143 * sin(v * 6 + s))
                )
                rx = 0.098 + 0.131 * v
                ry = (0.139 + 0.269 * v) if back else (0.131 + 0.034 * v)
                dr = 0.014 * sin((22 if back else 14) * u + 4 * v) + 0.006 * cos(
                    43 * u + v * 6
                )
                return p(
                    0.378 + (rx + dr) * sin(angle) - 0.028 * v,
                    0.024 + side * (ry + dr) * cos(angle),
                    z,
                )

            surface(
                hem,
                30,
                29,
                original,
                (side * s) < 0,
                lambda u, v: (
                    (0.28 + 0.054 * u, 0.768 - 0.522 * v)
                    if not back
                    else (0.653 + 0.036 * u, 0.785 - 0.513 * v)
                ),
            )
            if back:
                # Curved embroidery is sewn on the cloth surface, with
                # the long crosses following the same folds as the edging.
                def thread(u, v):
                    a = -1.172 + 2.478 * u + 0.143 * sin(v * 6 + s)
                    return hem(u, v) + p(0.006 * sin(a), 0.006 * cos(a), 0)

                for phase in (0.114, 0.768):
                    tube(
                        lambda t: thread(t, phase + 0.042 * sin(pi * t)),
                        0.004,
                        wine,
                        49,
                        5,
                    )
                    tube(
                        lambda t: thread(t, phase + 0.05 * sin(pi * t) + 0.012),
                        0.0027,
                        linen,
                        49,
                        5,
                    )
                for j in range(13):
                    u = (j + 0.5) / 13
                    v = 0.803 + 0.042 * sin(pi * u)
                    for sign in (-1, 1):
                        line(
                            [
                                thread(u + sign * 0.021 * k, v + 0.011 * k)
                                for k in (-1, 0, 1)
                            ],
                            0.0028,
                            linen,
                            4,
                            4,
                        )
                for v in (0.243, 0.49, 0.703):
                    for sign in (-1, 1):
                        line(
                            [
                                thread(
                                    0.5 + sign * 0.082 * sin(pi * k / 8),
                                    v + 0.136 * (k / 8 - 0.5),
                                )
                                for k in range(9)
                            ],
                            0.0038,
                            wine,
                            12,
                            5,
                        )
                    line(
                        [thread(0.50, v + 0.047 * k) for k in (-1, 0, 1)],
                        0.0045,
                        linen,
                        9,
                        5,
                    )
                    line(
                        [thread(0.50 + k * 0.043, v - 0.008) for k in (-1, 0, 1)],
                        0.0038,
                        linen,
                        9,
                        5,
                    )
                for u in (0.171, 0.829):
                    tube(
                        lambda t: thread(u + 0.034 * sin(7 * t), 0.029 + 0.919 * t),
                        0.0046,
                        wine,
                        37,
                        6,
                    )
                    for k in range(24):
                        line(
                            [
                                thread(u + 0.034 * sin(7 * t), 0.029 + 0.919 * t)
                                + Y * 0.003
                                for t in (k / 24, (k + 0.3) / 24, (k + 0.64) / 24)
                            ],
                            0.0019,
                            linen,
                            4,
                            4,
                        )
            for i in (0.016, 0.983):
                tube(lambda t: hem(i, t) + Y * side * 0.003, 0.0037, wine, 36, 6)
                for j in range(17):
                    line(
                        [
                            hem(i, j / 18) + Y * side * 0.005,
                            hem(i, (j + 0.36) / 18) + Y * side * 0.006,
                            hem(i, (j + 0.65) / 18) + Y * side * 0.005,
                        ],
                        0.0016,
                        linen,
                        4,
                        4,
                    )
            tube(
                lambda u: hem(u, 0.958 - 0.022 * sin(17 * u)) + Y * side * 0.005,
                0.0034,
                russet,
                32,
                6,
            )
            for j in range(24):
                q = hem(j / 24, 1)
                length = rand(0.019, 0.066)
                line(
                    [
                        q + Z * 0.009,
                        q - Z * length * 0.53 + s * X * 0.006,
                        q - Z * length,
                    ],
                    0.00183,
                    linen if j % 4 == 0 else wine,
                    m=5,
                    n=4,
                )
        # A slashed strip of mourning cloth falls across the outside
        # of each pillar, curling back as it passes the waist.
        for k in (-1, 1):

            def train(u, t):
                a = 0.998 + 0.422 * (k + 1) + 0.765 * u + 0.163 * sin(7 * t + 1.54 * k)
                r = (
                    0.099
                    + 0.127 * t
                    + 0.031 * sin(3 * t)
                    + 0.012 * cos(u * 14 + k + 2 * t)
                )
                depth = 0.124 + 0.245 * t + 0.034 * t * t
                return p(
                    0.388 + r * sin(a),
                    0.03 - depth * cos(a),
                    1.553
                    - (1.181 + 0.04 * k) * t
                    + t**4 * (0.078 * sin(4 * u + 2 * k) + 0.023 * cos(25 * u)),
                )

            surface(
                train,
                19,
                24,
                original,
                s == 1,
                lambda u, v: (0.331 + 0.035 * u, 0.715 - 0.512 * v),
            )
            for q in (0.0, 0.994):
                tube(lambda t: train(q, t), 0.0032, wine, 29, 6)
            tube(
                lambda t: train(t, 0.914 + 0.024 * cos(t * 6.25)), 0.0024, linen, 27, 5
            )
            for j in range(15):
                q = train(j / 15, 1)
                line(
                    [
                        q + Z * 0.007,
                        q - Z * 0.011,
                        q - Z * rand(0.027, 0.071) - X * s * 0.007,
                    ],
                    0.00156,
                    wine,
                    m=5,
                    n=4,
                )
        # A leg beneath the vestment follows the original stride.
        column(
            [
                (s * 0.367, 0.028, 1.061, 0.076, 0.073),
                (s * 0.385, 0.021, 0.863, 0.081, 0.078),
                (s * 0.376, 0.017, 0.643, 0.073, 0.079),
                (s * 0.375, 0.011, 0.367, 0.058, 0.062),
                (s * 0.36, 0.003, 0.244, 0.048, 0.044),
            ],
            leather,
            18,
            13,
            0.004,
        )
        joint = "Sleeve." + h
        column(
            [
                (s * 0.371, -0.012, 1.614, 0.014, 0.021),
                (s * 0.38, -0.056, 1.534, 0.079, 0.079),
                (s * 0.42, -0.079, 1.371, 0.071, 0.071),
                (s * 0.439, -0.083, 1.203, 0.063, 0.061),
                (s * 0.448, -0.106, 1.076, 0.047, 0.048),
            ],
            wine,
            25,
            18,
            0.0046,
        )

        # Embroidered band and bone-white lace edge.
        def border(u, v):
            a = tau * u
            r = 0.084 + 0.009 * sin(7 * a + 1) + 0.006 * cos(11 * a - 2 * v)
            return p(
                0.449 + r * sin(a),
                -0.111 - r * 1.127 * cos(a),
                1.286 - 0.129 * v - 0.038 * sin(a) + 0.018 * v**3 * sin(14 * a),
            )

        surface(
            border,
            60,
            9,
            original,
            s == 1,
            lambda u, v: (0.701 + 0.038 * sin(u * pi), 0.626 - 0.081 * v),
        )
        for v0 in (0.039, 0.183, 0.794):
            tube(lambda t: border(t, v0), 0.0037, wine, 72, 5)
        for j in range(19):
            q = border(j / 19, 0.475)
            outward = V((s * sin(tau * j / 19), -cos(tau * j / 19), 0))
            i = outward.cross(Z)
            ring(q + 0.003 * outward, 0.009 * i, 0.017 * Z, 0.0019, linen, 12)
            bead(q + 0.004 * outward, 0.004, russet, 7)
        joint = "Forearm." + h

        # The cuff bears the forearm's weight in the outer swing.
        def ruffle(u, v):
            a = tau * u
            r = 0.058 + 0.034 * v + 0.007 * sin(9 * a) + 0.007 * cos(12 * a + v)
            return p(
                0.469 + r * sin(a),
                -0.154 - r * cos(a),
                1.082
                - 0.165 * v
                + 0.033 * sin(a + 2.4)
                + v**3 * (0.026 * cos(8 * a) + 0.018 * sin(14 * a)),
            )

        surface(
            ruffle,
            64,
            10,
            original,
            s == 1,
            lambda u, v: (0.279 + 0.031 * sin(3 * u), 0.536 - 0.062 * v),
        )
        tube(lambda t: ruffle(t, 0.961), 0.0028, linen, 115, 5)
        for j in range(35):
            q = ruffle(j / 35, 1)
            line(
                [q + Z * 0.01, q - Z * 0.005, q - Z * rand(0.014, 0.034) + X * 0.004],
                0.0012,
                lace,
                6,
                4,
            )
        column(
            [
                (s * 0.441, -0.07, 1.201, 0.048, 0.056),
                (s * 0.448, -0.106, 1.132, 0.055, 0.052),
                (s * 0.462, -0.158, 1.026, 0.051, 0.049),
                (s * 0.475, -0.19, 0.936, 0.04, 0.033),
                (s * 0.476, -0.199, 0.891, 0.032, 0.028),
                (s * 0.475, -0.191, 0.849, 0.021, 0.016),
            ],
            skin,
            23,
            19,
        )
        joint = "Hand." + h
        # Lay out the thumb separately and place the tips on a shallow
        # arc so the knuckles stay legible from the side of the sleeve.
        wrist = p(0.475, -0.196, 0.884)
        oval(wrist, 0.031 * X, 0.031 * Y, 0.046 * Z, skin)
        column(
            [
                (s * 0.475, -0.196, 0.914, 0.024, 0.022),
                (s * 0.474, -0.197, 0.881, 0.033, 0.031),
                (s * 0.472, -0.201, 0.838, 0.043, 0.029),
                (s * 0.47, -0.204, 0.808, 0.044, 0.021),
                (s * 0.47, -0.201, 0.793, 0.026, 0.014),
                (s * 0.47, -0.199, 0.785, 0.01, 0.003),
            ],
            skin,
            22,
            14,
        )
        for j in range(5):
            f = j - 1.5
            a = p(0.47 + f * 0.021, -0.208 + 0.003 * f * f, 0.808 - 0.005 * abs(f))
            length = [0.084, 0.092, 0.088, 0.071][j % 4]
            b = a + p(0.003 * f, -0.006, -0.042)
            c = a + p(0.004 * f, 0.001, -0.81 * length)
            d = a + p(0.005 * f, 0.013, -length)
            if j == 4:
                a, b, c, d = (
                    p(0.438, -0.192, 0.856),
                    p(0.42, -0.196, 0.818),
                    p(0.412, -0.204, 0.791),
                    p(0.411, -0.215, 0.773),
                )
                oval(a, 0.022 * X, 0.021 * Y, 0.032 * Z, skin)
            else:
                line(
                    [
                        wrist - Y * 0.03 - Z * 0.002,
                        a.lerp(wrist, 0.4) - Y * 0.027,
                        a - Y * 0.009,
                    ],
                    0.0021,
                    blush,
                    12,
                )
            r = 0.012 if j == 4 else 0.0106
            tube(
                lambda t: spline([a, b, c, d], t),
                lambda t: r * (1.19 - 0.388 * t + 0.065 * cos(t * 6 * pi)),
                skin,
                13,
                8,
            )
            bead(a, r * 1.17, skin)
            bead(b, r * 1.13, blush)
            bead(d, r * 0.806, skin)
            for t in (0.319, 0.369, 0.662):
                v = spline([a, b, c, d], t)
                line(
                    [
                        v - 0.007 * X - 0.006 * Y,
                        v - 0.011 * Y,
                        v + 0.007 * X - 0.006 * Y,
                    ],
                    0.00094,
                    blush,
                    6,
                    4,
                )
            axis = (c - d).normalized()
            oval(
                d + axis * 0.004 - Y * 0.0064,
                X * 0.0063,
                (axis.cross(X)) * 0.003,
                axis * 0.009,
                nail,
                10,
            )
        joint = "Foot." + h

        # Match the source sole height, including the unloaded heel.
        def foot(x, y, z):
            return p(0.362 + x, y, z)

        column(
            [
                (s * 0.362, 0.001, 0.404, 0.048, 0.053),
                (s * 0.362, 0.009, 0.343, 0.061, 0.067),
                (s * 0.362, 0.016, 0.261, 0.064, 0.071),
                (s * 0.362, 0.002, 0.168, 0.065, 0.076),
                (s * 0.362, -0.028, 0.128, 0.073, 0.107),
                (s * 0.362, -0.045, 0.09, 0.074, 0.118),
            ],
            leather,
            23,
            19,
            0.0029,
        )

        def toe(u, v):
            a = tau * u
            y = 0.092 - 0.318 * v
            r = spline([0, 0.051, 0.064, 0.07, 0.082, 0.067, 0], v)
            top = spline([0.085, 0.154, 0.191, 0.162, 0.147, 0.145, 0.085], v)
            return foot(
                r * cos(a), y, (0.085 + top) * 0.5 + sin(a) * (top - 0.085) * 0.5
            )

        surface(toe, 26, 27, leather, s < 0)

        def outline(t):
            a = tau * t
            return foot(
                0.081 * sin(a) * (0.909 + 0.171 * cos(a)),
                -0.069 - 0.163 * cos(a),
                0.058,
            )

        def sole(u, v):
            q = outline(u)
            k = spline([0.001, 0.955, 0.996, 1, 0.957, 0.908, 0.02], v)
            q.x = s * 0.362 + (q.x - s * 0.362) * k
            q.y = -0.069 + (q.y + 0.069) * k
            q.z += spline([0, 0, 0.004, 0.018, 0.027, 0.037, 0.039], v)
            return q

        surface(sole, 52, 6, tread, s < 0)
        tube(lambda t: sole(t, 0.701), 0.0047, seam, 54, 7)
        for j in range(27):
            line(
                [sole((j + k) / 27, 0.668) for k in (0, 0.32, 0.692)],
                0.00148,
                linen,
                5,
                4,
            )
        oval(foot(0, -0.132, 0.108), 0.073 * X, 0.086 * Y, 0.029 * Z, leather, 18)
        tongue = column(
            [
                (s * 0.362, -0.028, 0.286, 0.041, 0.041),
                (s * 0.362, -0.036, 0.245, 0.068, 0.048),
                (s * 0.362, -0.061, 0.201, 0.064, 0.053),
                (s * 0.362, -0.089, 0.159, 0.064, 0.052),
                (s * 0.362, -0.117, 0.114, 0.064, 0.044),
            ],
            leather,
            24,
            16,
        )
        for j in (-1, 1):
            line(
                [
                    foot(0.042 * j, -0.069, 0.243),
                    foot(0.05 * j, -0.082, 0.197),
                    foot(0.055 * j, -0.119, 0.145),
                ],
                0.0031,
                seam,
            )
        for r in range(4):
            for sign in (-1, 1):

                def bootlace(t):
                    u = sign * 0.097 * (1 - 2 * t)
                    v = 0.235 + 0.109 * (r + t)
                    return tongue(u, v) - Y * (0.003 + 0.002 * sign * sin(pi * t))

                bead(bootlace(0), 0.0072, iron)
                tube(bootlace, 0.0039, seam, m=10, n=6)
        for k in (-1, 1):
            tube(lambda t: tongue(0.127 * k, 0.186 + 0.517 * t), 0.00395, seam, 13, 6)
        for level in (0.203, 0.311, 0.346):
            ring(foot(0, 0.008, level), X * 0.064, Y * 0.072, 0.0055, seam)
        for side in (-1, 1):
            line(
                [
                    foot(side * 0.044, -0.041, 0.338),
                    foot(side * 0.061, -0.012, 0.24),
                    foot(side * 0.066, -0.031, 0.167),
                    foot(side * 0.067, -0.071, 0.12),
                    foot(side * 0.07, -0.107, 0.1),
                ],
                0.0046,
                seam,
            )
    joint = "Root"
    hub = V((0.004, 0.052, 1.913))
    oval(hub, X * 0.061, Y * 0.058, Z * 0.046, bone, 22)
    ring(hub + 0.044 * Y, X * 0.033, Z * 0.026, 0.005, brownbone)
    for i in range(9):
        a = tau * i / 9
        p = hub + 0.052 * Y + 0.026 * (X * cos(a) + Z * sin(a))
        oval(p, X * 0.0035, Y * 0.006, Z * 0.0041, recess, 8)
    for s in (-1, 1):
        # The posterior crest reaches around and folds into the ribs.
        for i in range(5):
            ps = [
                V((s * x, y, z + 0.007 * i))
                for x, y, z in [
                    (0.009, 0.081, 1.914),
                    (0.083, 0.103, 1.903),
                    (0.202, 0.154, 1.869),
                    (0.328, 0.157, 1.796),
                    (0.435, 0.121, 1.76),
                    (0.466, 0.092, 1.733),
                ]
            ]
            line(
                ps,
                0.0034 if i % 2 == 0 else 0.0022,
                brownbone if i % 2 == 0 else recess,
                32,
                6,
            )
    joint = "Head"
    at = lambda i: landmarks[i].copy()
    # Both eyes remain shut. Follow the curve of the lower eyelid and
    # reverse the brow heights for the inverted head.
    for lower, upper, brow in [
        (
            (33, 163, 144, 145, 153, 154, 133),
            (33, 161, 160, 159, 158, 157, 133),
            (70, 63, 105, 66, 107),
        ),
        (
            (362, 380, 373, 374, 380, 381, 263),
            (362, 385, 386, 387, 388, 263),
            (336, 296, 334, 293, 300),
        ),
    ]:
        if lower[0] == 362:
            lower = (362, 382, 381, 380, 374, 373, 390, 263)

        def lid(t):
            return (
                spline([at(i) for i in lower], t).lerp(
                    spline([at(i) for i in upper], t), 0.51
                )
                - Y * 0.004
            )

        line([lid(i / 9) - Z * 0.0012 for i in range(10)], 0.00187, blush, 16, 7)
        line([lid(i / 9) + Z * 0.0019 for i in range(10)], 0.00131, lip, 16, 7)
        line([lid(i / 9) - Y * 0.00197 for i in range(10)], 0.00073, ink, 20)
        for j in range(12):
            p = lid((j + 1) / 14)
            line(
                [
                    p,
                    p - Y * 0.0024 + Z * 0.00075,
                    p - Y * 0.0044 + Z * rand(0.001, 0.003),
                ],
                0.00037,
                ink,
                5,
                4,
            )
        for j in range(9):
            line(
                [
                    at(i) - Y * rand(0.0013, 0.0032) + Z * (j - 4) * 0.00054
                    for i in brow
                ],
                0.00058,
                groove,
                16,
                4,
            )
    lips = [at(i) - Y * 0.0015 for i in (61, 78, 82, 13, 312, 308, 291)]
    line(lips, 0.0029, lip, 19)
    line([p + Z * 0.0015 - Y * 0.002 for p in lips], 0.0012, groove, 19)
    for i in (98, 327):
        oval(at(i) - Y * 0.001, X * 0.0038, Y * 0.002, Z * 0.0022, groove, 9)
    # The reverse of the suspended skull disappears into a continuation
    # of the wet locks, coming up in patches behind the ears.
    for i in range(91):
        a = rand(-1.927, 1.927)
        n = V((sin(a), cos(a), 0))
        p = V((0.036, 0.009, rand(1.632, 1.714)))
        d = V((rand(-0.021, 0.021), rand(-0.011, 0.012), -rand(0.134, 0.244)))
        tube(
            lambda t: p
            + n * (0.069 + 0.043 * min(1, t * 3) + 0.005 * sin(11 * t + i))
            + d * t
            + X * 0.005 * sin(8 * t + i),
            lambda t: 0.0045 * (1.02 - t**1.44),
            ink if i % 7 else leather,
            9,
            5,
        )
    # Return each temple into the skull beneath the ear and the first
    # fall of hair. The reflected ear is inverted with the face.
    for s in (-1, 1):
        p = V((0.035 + s * 0.079, -0.058, 1.654))
        oval(p, X * 0.015, Y * 0.02, Z * 0.038, blush, 19)
        oval(p + X * s * 0.009 - Y * 0.007, X * 0.009, Y * 0.015, Z * 0.022, groove)
        helix = [
            p + V((s * 0.013, y * 0.81, z * 0.81))
            for y, z in [
                (-0.012, 0.021),
                (0.004, 0.037),
                (0.018, 0.011),
                (0.018, -0.027),
                (0.005, -0.044),
                (-0.009, -0.038),
                (-0.017, -0.014),
                (-0.01, -0.008),
            ]
        ]
        line(helix, 0.0048, blush, 20)
        for i in range(16):
            q = p + V((s * rand(-0.011, 0.012), rand(0.016, 0.037), rand(0.018, 0.049)))
            line(
                [
                    q,
                    q + X * s * 0.027 - Z * 0.046,
                    q + X * s * 0.028 - Z * 0.11,
                    q + X * s * 0.018 - Z * rand(0.146, 0.235),
                ],
                0.0031,
                ink,
                16,
            )
    for i in range(36):
        a = rand(-1.43, 1.43)
        top = V((0.035 + 0.032 * sin(a), 0.045 * cos(a), 1.805 + rand(-0.036, 0.013)))
        side = V((sin(a), cos(a), 0))
        line(
            [
                top,
                top + side * 0.028 - Z * 0.081,
                top + side * 0.068 - Z * 0.124,
                top + side * 0.094 - Z * 0.192,
                top + side * 0.073 - Z * rand(0.266, 0.359),
            ],
            rand(0.0021, 0.0047),
            ink,
            13,
            5,
        )
    for side in ("-1", "1"):
        assert max(vs[i].z for i in groups["Foot." + side]) < 0.42
        assert min(vs[i].z for i in groups["Hand." + side]) > 0.66
    assert min(vs[i].z for i in groups["Root"]) > 1.4
    detail = bpy.data.meshes.new("Gothic voussoirs and mourning lace")
    detail.from_pydata(vs, [], faces)
    for m in mats:
        detail.materials.append(m)
    detail.polygons.foreach_set("material_index", slots)
    detail.polygons.foreach_set("use_smooth", [True] * len(faces))
    uv = detail.uv_layers.new(name=mesh.uv_layers.active.name)
    uv.data.foreach_set("uv", [x for f in faces for i in f for x in texels[i]])
    detail.update()
    ob = bpy.data.objects.new("Mantle refit", detail)
    bpy.context.collection.objects.link(ob)
    for n, ids in groups.items():
        ob.vertex_groups.new(name=n).add(ids, 1, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    # Stained, porous bone on both arches. A continuous projection across
    # adjoining ribs keeps the fine grain aligned at the keystone.
    import numpy as np

    size = 256
    y, x = np.mgrid[:size, :size].astype(float) * tau / size
    prng = np.random.default_rng(478)

    def patina(freq):
        values = np.zeros_like(x)
        for k in range(7):
            a, b = prng.integers(-freq, freq + 1, 2)
            values += np.sin(a * x + b * y + prng.random() * tau)
        return values / 3.75

    ochre = patina(5)
    grain = patina(19)
    marble = np.sin(11 * x - 7 * y + 3.7 * ochre + 1.85 * grain)
    pores = prng.normal(0, 1, x.shape)
    k = 0.858 + 0.167 * ochre + 0.125 * grain + 0.081 * marble + 0.059 * pores
    k -= 0.206 * (marble > 0.89) + 0.34 * (pores > 1.792)
    k += 0.193 * (pores < -1.973)
    fleck = np.stack(
        [
            0.566 * k,
            0.442 * k - 0.028 * ochre,
            0.371 * k - 0.021 * grain,
            np.ones_like(x),
        ],
        axis=2,
    )
    image = bpy.data.images.new(
        "Marrow striations", width=size, height=size, alpha=False
    )
    image.pixels.foreach_set(np.clip(fleck, 0, 1).astype(np.float32).ravel())
    image.pack()
    for mat in (brownbone, bone, ivory):
        nodes = mat.node_tree.nodes
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        mat.node_tree.links.new(
            tex.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"]
        )
    uv = mesh.uv_layers.active.data
    for f in mesh.polygons:
        if mesh.materials[f.material_index] in (brownbone, bone, ivory):
            for li in f.loop_indices:
                x, y, z = mesh.vertices[mesh.loops[li].vertex_index].co
                uv[li].uv = (2.31 * x + 1.96 * y, 2.55 * z + 1.088 * y - 0.541 * x)
