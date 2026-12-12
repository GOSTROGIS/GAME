"""Refit Joss's face and trailing boot without moving the wardrobe mounts."""

import bpy, bmesh, random
from math import sin, cos, pi, tau, exp
from mathutils import Matrix, Vector as V
from performance import X, Y, Z
from portrait import material, finish


def refit(body, rig, scene):
    brush = scene["brush"]
    rng = random.Random(1209)
    rand = rng.uniform
    # Retain the measured face, sash, sleeves, foreground boot and all
    # rig transforms. The old throat passed through the lower cheek.
    bm = bmesh.new()
    bm.from_mesh(body.data)
    deform = bm.verts.layers.deform.active
    head = body.vertex_groups["Head"].index
    foot = body.vertex_groups["Foot.1"].index
    retire = set()
    for f in bm.faces:
        mat = body.data.materials[f.material_index].name
        if mat.startswith(
            (
                "Burnished strand",
                "Skin shaded under the jaw",
                "Unlit temple and neck",
                "Oiled boot leather",
                "Welt",
            )
        ):
            retire.update(f.verts)
        if (
            mat == "Throat"
            and f.calc_center_median().z > 1.39
            and abs(f.calc_center_median().x) < 0.125
        ):
            retire.update(f.verts)
    for v in bm.verts:
        if v[deform].get(foot, 0) > 0 or (
            v.index >= 468 and v[deform].get(head, 0) > 0.001
        ):
            retire.add(v)
    bmesh.ops.delete(bm, geom=list(retire), context="VERTS")
    bm.to_mesh(body.data)
    bm.free()
    m = body.data

    def blend(x, a, b):
        t = min(1, max(0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    def spline(P, u):
        t = u * (len(P) - 1)
        i = max(0, min(len(P) - 2, int(t)))
        a, b, c, d = [P[max(0, min(j, len(P) - 1))] for j in range(i - 1, i + 3)]
        t -= i
        return b + 0.5 * t * (
            c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))
        )

    def ball(p, x, y, z, c, n=12):
        return brush.grid(
            "Raised detail",
            lambda t, v: p
            + z * (-cos(pi * v))
            + sin(pi * v) * (x * cos(t * tau) + y * sin(t * tau)),
            n,
            n // 2 + 1,
            c,
        )

    def cord(fn, r, c, n=24):
        brush.tube("Rounded trim", fn, r if callable(r) else lambda t: r, c, n)

    def glaze(mesh, fn):
        uv = mesh.data.uv_layers.new()
        for loop in mesh.data.loops:
            uv.data[loop.index].uv = fn(loop.vertex_index)

    concept = body.data.materials[0]
    brush.bone = "Foot.1"
    boot = scene["leather"]
    tread = scene["sole"]
    tongue = material("Cordovan", (0.084, 0.033, 0.016))
    lace = material("Dubbin", (0.112, 0.044, 0.021))
    seam = material("Linen thread", (0.226, 0.125, 0.061))
    brass = material("Oxidised eyelet", (0.166, 0.094, 0.052))
    brass.metallic = 0.63
    # The planted foot in the painting turns out below a gathered cuff.
    # Keep the ankle aligned with the existing step bone.
    ankle = V((0.166, 0.149, 0))
    right = V((0.539, 0.842, 0)).normalized()
    forward = V((right.y, -right.x, 0))

    def shoe(x, y, z):
        return ankle + right * x + forward * y + Z * z

    def treadline(u, h, scale):
        a = tau * u
        k = 0.062 + 0.009 * cos(a) + 0.009 * cos(2 * a)
        x = k * sin(a) * (1 + 0.2 * cos(a) ** 2)
        y = 0.074 + 0.161 * cos(a)
        return shoe(x * scale, (y - 0.074) * scale + 0.074, h)

    def sole(u, v):
        radius = min(1, 11 * v, 11 * (1 - v)) ** 0.32
        return treadline(u, 0.036 * v, radius)

    brush.grid("Built sole", sole, 62, 20, tread)
    for h in (0.013, 0.027, 0.036):
        cord(lambda u: treadline(u, h, 1.01), 0.0032, boot if h < 0.032 else tongue, 60)
    for i in range(34):
        cord(lambda u: treadline((i + 0.565 * u) / 34, 0.033, 1.042), 0.00111, seam, 4)
    # Toe box, instep, heel and shaft form a single swept upper.
    profiles = [
        V(v)
        for v in [
            (0.034, 0.073, 0.156, 0.065),
            (0.052, 0.071, 0.153, 0.066),
            (0.078, 0.066, 0.148, 0.064),
            (0.096, 0.038, 0.117, 0.063),
            (0.128, 0.015, 0.087, 0.059),
            (0.162, -0.004, 0.073, 0.056),
            (0.198, -0.009, 0.079, 0.064),
            (0.247, -0.014, 0.08, 0.071),
        ]
    ]

    def vamp(t, v):
        a = t * tau
        z, shift, d, w = spline(profiles, v)
        wrinkle = 0.0028 * sin(33 * v + 3 * cos(a)) * sin(pi * v)
        return shoe(
            (w + wrinkle) * sin(a),
            shift + (d + wrinkle) * cos(a),
            z - 0.009 * cos(a) * sin(pi * v),
        )

    leather = brush.grid("Stained vamp", vamp, 56, 42, concept)
    glaze(
        leather,
        lambda i: (
            0.591 + 0.012 * sin((i % 57) * tau / 56),
            0.098 + 0.066 * (i // 57) / 42,
        ),
    )
    for h in (0.077, 0.903, 0.972):
        cord(lambda t: vamp(t, h), 0.0047, boot, 52)

    def toe(t, v):
        a = 0.244 * (t - 0.5)
        return vamp(a, 0.021 + (0.244 + 0.077 * sin(pi * t)) * v) + forward * 0.002

    brush.grid("Reinforced toe", toe, 25, 13, boot)
    cord(lambda t: toe(t, 1), 0.0024, tongue)
    for j in range(11):
        cord(
            lambda t: toe((j + 0.61 * t) / 11, 0.968) + forward * 0.0018,
            0.00088,
            seam,
            4,
        )

    # The tongue and facing follow the instep. Lace across paired eyelets
    # with alternating over-under passes and tie off at the outside.
    def flap(t, v):
        return vamp((t - 0.5) * 0.216, 0.349 + 0.578 * v) + forward * 0.005

    brush.grid("Boot tongue", flap, 17, 17, tongue)
    for s in (-1, 1):

        def facing(t, v):
            return vamp(s * (0.071 + 0.117 * t), 0.324 + 0.608 * v) + forward * 0.006

        brush.grid("Lace stay", facing, 14, 17, boot)
        cord(lambda v: facing(0, v), 0.0024, lace)

    def eye(s, j):
        return flap(0.5 + 0.306 * s, 0.051 + 0.142 * j) + forward * 0.007

    for j in range(7):
        for s in (-1, 1):
            p = eye(s, j)
            ball(p, X * 0.006, Y * 0.006, Z * 0.005, brass, 9)
            if j < 6:

                def tie(u):
                    return flap(
                        0.5 + s * 0.306 * (1 - 2 * u), 0.051 + 0.142 * (j + u)
                    ) + forward * (0.009 + 0.002 * s * sin(pi * u))

                cord(tie, 0.0034, lace, 11)
    for j in range(2):
        cord(
            lambda u: vamp(u, 0.822 + 0.043 * j - 0.052 * cos(tau * u)) + Z * 0.003,
            0.0064,
            tongue,
            47,
        )
    knot = eye(1, 6)
    for s in (-1, 1):
        cord(
            lambda t: knot
            + right * (s * 0.026 * sin(pi * t))
            + Z * (0.013 * sin(t * tau) - 0.003 * t)
            + forward * 0.018 * sin(pi * t),
            0.00296,
            lace,
        )
        cord(
            lambda t: knot
            + right * s * 0.028 * sin(1.86 * t)
            + forward * 0.023 * t
            - Z * 0.088 * t,
            0.0028,
            lace,
        )

    # Canvas folds rise into the coat, blended at the knee.
    def breeches(t, v):
        a = t * tau
        r = (
            0.072
            + 0.017 * v
            + 0.014 * sin(36 * v + 2 * sin(2 * a) + 0.6 * cos(7 * a))
            + 0.004 * sin(7 * a + 4 * v)
        )
        origin = V((0.161 - 0.051 * v, 0.16 - 0.126 * v, 0.204 + 0.353 * v))
        return origin + V((r * sin(a), -r * cos(a), 0.014 * cos(a + 7 * v)))

    leg = brush.grid("Bunched breeches", breeches, 54, 42, concept)
    glaze(
        leg,
        lambda i: (
            0.586 + 0.018 * sin((i % 55) * tau / 54),
            0.181 + 0.037 * (i // 55) / 42,
        ),
    )
    belt = brush.grid(
        "Returned cuff",
        lambda t, v: breeches(t, 0.092).lerp(vamp(t, 0.786), v),
        54,
        10,
        tongue,
    )
    for piece, count in ((leg, 42), (belt, 10)):
        root = piece.vertex_groups.new(name="Root")
        for vert in piece.data.vertices:
            f = blend((vert.index // 55) / count, 0.176, 0.842) if piece == leg else 0
            root.add([vert.index], f, "REPLACE")
            piece.vertex_groups["Foot.1"].add([vert.index], 1 - f, "REPLACE")
    brush.bone = "Head"
    pivot = scene["pivot"]
    right = scene["right"]
    forward = scene["forward"]
    tilt = Matrix.Rotation(-0.071, 3, right)

    def local(x, y, z):
        return pivot + tilt @ (x * right + y * forward + z * Z)

    # Correct the foreshortened temple while retaining the sculpted
    # cheekbones, nose and mouth of the measured face.
    old = scene["turn"].inverted()
    assert m.materials[0].name == "Source painting"
    for v in list(m.vertices)[:468]:
        p = old @ (v.co - pivot)
        q = tilt.inverted() @ (p - pivot)
        depth = forward.dot(q)
        width = right.dot(q)
        if abs(width) > 0.061 and -0.029 < q.z < 0.017 and -0.021 < depth < 0.016:
            f = (
                blend(q.z, 0.017, 0.003)
                * blend(depth, -0.021, -0.01)
                * blend(depth, 0.016, 0.009)
            )
            p = p + right * ((0.061 if width > 0 else -0.061) - width) * f
        x, y, z = p.dot(right), p.dot(forward), p.z
        x -= 0.0143 * blend(y, 0.018, 0.074)
        y += 0.004 * blend(x, -0.041, 0.046) * blend(y, 0.014, 0.041)
        z += 0.0043 * blend(x, -0.028, 0.046)
        if z < -0.047:
            y -= 0.009 * blend(-z, 0.047, 0.068)
        x *= 0.957 - 0.109 * blend(-z, 0.012, 0.05)
        y += 0.002 * exp(-(((z - 0.003) / 0.015) ** 2) - (x / 0.014) ** 2)
        v.co = local(x, y, z)
    m.update()
    skin = material("Jaw umber", (0.191, 0.092, 0.062))
    blush = material("Ear cartilage", (0.151, 0.061, 0.038))
    hollow = material("Ear shadow", (0.063, 0.021, 0.012))
    brow = material("Brow", (0.033, 0.013, 0.007))
    brush.eyes(m, 0, 0.557, 0.00432)
    # A fine line between closed lips and dark accents at the nostrils.
    mouth = [m.vertices[k].co.copy() for k in (61, 78, 82, 13, 312, 308, 291)]
    cord(
        lambda t: spline(mouth, t) + forward * 0.00058,
        lambda t: 0.00032 + 0.00056 * sin(pi * t),
        hollow,
    )
    for k in (98, 327):
        ball(
            m.vertices[k].co + forward * 0.001,
            right * 0.0024,
            forward * 0.0016,
            Z * 0.0011,
            hollow,
            10,
        )
    for i in range(2):
        ids = ((70, 63, 105, 66, 107), (336, 296, 334, 293, 300))[i]
        eyebrow = [m.vertices[j].co.copy() for j in ids]
        for k in range(7):
            cord(
                lambda t: spline(eyebrow, t)
                + forward * (0.0025 + 0.00037 * sin(t * 8 + k))
                + Z * (k * 0.00054 - 0.00194 - 0.0024 * t),
                lambda t: 0.00019 + 0.00043 * max(0, sin(pi * t)),
                brow,
                14,
            )
    rim = [
        127,
        234,
        93,
        132,
        58,
        172,
        136,
        150,
        149,
        176,
        148,
        152,
        377,
        400,
        378,
        379,
        365,
        397,
        288,
        361,
        323,
        454,
        356,
    ]

    def jaw(t, v):
        a = (t - 0.5) * pi
        p = m.vertices[rim[round(t * (len(rim) - 1))]].co
        q = local(0.06 * sin(a), -0.026 + 0.047 * cos(a), -0.073 + 0.044 * abs(sin(a)))
        return p.lerp(q, v) - Z * 0.007 * sin(pi * v)

    brush.grid("Underside of jaw", jaw, len(rim) - 1, 12, skin)
    # Support the ear root and return the neck behind the mandible.
    ball(local(0, -0.015, 0.003), 0.066 * X, 0.066 * Y, 0.068 * Z, skin, 32)

    def collar(t, v):
        a = t * tau
        origin = V((-0.026, 0.081, 1.415)).lerp(local(0, -0.009, -0.022), v)
        return origin + (0.053 - 0.012 * sin(pi * v)) * (
            right * sin(a) + forward * cos(a)
        )

    throat = brush.grid("Nape", collar, 46, 26, skin)
    spine = throat.vertex_groups.new(name="Spine")
    for v in throat.data.vertices:
        f = blend((v.index // 47) / 26, 0.171, 0.734)
        spine.add([v.index], 1 - f, "REPLACE")
        throat.vertex_groups["Head"].add([v.index], f, "REPLACE")
    for s in (-1, 1):
        p = local(0.064 * s, 0.001, -0.008)
        n = right * s

        # A shallow concha under an asymmetric upper rim. The lobule is
        # solid, so neither end of the helix projects through the hair.
        def ear(t, v):
            a = t * tau
            h = 0.019 * cos(a)
            return (
                p
                + n * (0.005 + 0.003 * sin(pi * v) + 0.0033 * sin(v * pi * 1.441) ** 2)
                + v
                * (
                    forward * (0.011 * sin(a) * (1 + 0.264 * cos(a)) - 0.163 * h)
                    + Z * h
                )
            )

        ball(p, 0.008 * n, forward * 0.010, Z * 0.018, skin, 18)
        brush.grid("Pinna", lambda t, v: ear(t if s > 0 else 1 - t, v), 31, 10, blush)
        ball(
            p + n * 0.0097 - Z * 0.001,
            forward * 0.0049,
            n * 0.00161,
            Z * 0.0094,
            hollow,
            12,
        )

        def helix(t):
            return ear(0.641 + 0.679 * t, 0.836) + n * 0.00052

        cord(helix, lambda u: 0.00202 * sin(pi * u) ** 0.762, skin, 24)
        ball(
            p + 0.008 * n + 0.004 * forward - 0.004 * Z,
            n * 0.003,
            forward * 0.003,
            Z * 0.005,
            blush,
            10,
        )
    # Overlap the reversed folds with a diagonal wrap. Both edges return
    # inside the collar so the knitted surface holds through shoulder turns.
    brush.bone = "Spine"
    wool = scene["cloth"]

    def scarf(t, v):
        a, b = t * tau, v * tau
        width = 0.19 + 0.029 * cos(b) + 0.004 * sin(7 * a + 0.5)
        return V(
            (
                -0.021 + width * sin(a),
                0.031 - 0.912 * width * cos(a),
                1.473 + 0.021 * sin(b) - 0.032 * sin(a) - 0.005 * cos(3 * a),
            )
        )

    brush.grid("Crossed scarf fold", scarf, 94, 17, wool[1])
    for v in (0.073, 0.114):
        cord(lambda t: scarf(t, v), 0.00163, wool[2], 83)
    brush.bone = "Head"
    # Fine, irregular curls part at the crown, with the silhouette kept
    # just inside both detachable glazier circlets.
    mats = [
        material(
            "Chestnut fibre " + str(i), tuple(q * k for q in (0.039, 0.019, 0.011))
        )
        for i, k in enumerate((0.31, 0.57, 0.88, 1.19, 1.62, 2.08))
    ]

    def safe(p):
        q = tilt.inverted() @ (p - pivot)
        depth = forward.dot(q)
        width = right.dot(q)
        if abs(width) > 0.061 and -0.029 < q.z < 0.017 and -0.021 < depth < 0.016:
            f = (
                blend(q.z, 0.017, 0.003)
                * blend(depth, -0.021, -0.01)
                * blend(depth, 0.016, 0.009)
            )
            p = p + right * ((0.061 if width > 0 else -0.061) - width) * f
        x, y, z = p
        d = ((x + 0.053) / 0.087) ** 2 + ((y - 0.148) / 0.093) ** 2
        if z > 1.619 and d > 1:
            factor = d**-0.5
            return V(((x + 0.053) * factor - 0.053, (y - 0.148) * factor + 0.148, z))
        return p

    def scalp(t, v):
        a = t * tau
        b = v * (1.684 - 1.039 * cos(a) + 0.122 * cos(3 * a))
        return local(
            0.069 * sin(a) * sin(b),
            0.077 * cos(a) * sin(b) - 0.009,
            0.073 * cos(b) + 0.006,
        )

    brush.grid("Chestnut roots", scalp, 42, 23, mats[0])
    for i in range(73):
        a = i / 73
        phase = rand(0, tau)
        ending = rand(0.952, 1.077)
        sweep = rand(-0.158, -0.034)

        def strand(t):
            b = a + sweep * (1 - t) + 0.021 * sin(8 * t + phase)
            n = (scalp(b, 0.05 + t * ending) - pivot).normalized()
            return safe(
                scalp(b, 0.05 + t * ending) + n * (0.002 + 0.003 * sin(phase + 11 * t))
            )

        cord(
            strand,
            lambda t: 0.00351 * max(0, sin(t * pi)) ** 0.879,
            rng.choice(mats[:4]),
            22,
        )

    def lock(line, count=3, size=0.00273):
        phase = rand(0, tau)
        for j in range(count):
            axis = right * cos(phase + 2 * j) + forward * sin(phase + 2 * j)

            def path(t):
                p = spline(line, t) + j * 0.00163 * (
                    axis * cos(5 * t + phase) + Z * sin(4 * t)
                )
                return safe(p)

            def r(t):
                return (
                    size
                    * (1 if j == 0 else 0.445)
                    * (0.308 * (1 - t) + 0.624 * max(0, sin(t * pi)) ** 0.793)
                    * blend(t, 0, 0.079)
                    * blend(t, 1, 0.764)
                )

            cord(path, r, rng.choice(mats[:4] if j == 0 else mats[1:]), 24)

    # Different phases and lengths leave room for the visible ear.
    for i in range(38):
        a = 1.084 + (tau - 2.168) * i / 37
        phase = rand(0, tau)
        fall = rand(0.093, 0.137) if cos(a) < -0.33 else rand(0.061, 0.096)
        radius = rand(0.006, 0.013)
        line = []
        for k in range(11):
            t = k / 10
            theta = a - 0.203 * (1 - t) + 0.128 * sin(phase + 9 * t)
            r = 0.049 + 0.021 * sin(pi * t * 0.742) + radius * cos(phase + 9 * t)
            z = 0.066 - t * fall + 0.006 * sin(phase + 9 * t)
            line.append(local(r * sin(theta), r * cos(theta) - 0.011, z))
        lock(line, 2, 0.00209)
    for s in (-1, 1):
        for i in range(8):
            a = i / 7
            b = rand(-0.003, 0.003)

            def l(x, y, z):
                return local(
                    s * (x + b),
                    y + 0.003 * sin(x * 172 + i),
                    z + 0.005 * cos(y * 351 + i),
                )

            line = [
                l(0.012, 0.014, 0.069),
                l(0.026, 0.049 - 0.032 * a, 0.077),
                l(0.043, 0.059 - 0.033 * a, 0.072),
                l(0.057, 0.051 - 0.025 * a, 0.057),
                l(0.068, 0.044 - 0.032 * a, 0.047),
                l(0.062, 0.048 - 0.03 * a, 0.039),
                l(0.062, 0.042 - 0.029 * a, 0.026),
                l(0.073, 0.027 - 0.019 * a, 0.011),
                l(0.066, 0.026 - 0.009 * a, 0.006),
            ]
            if i % 3 == 0:
                line = line[:-2]
            lock(line, 2, 0.00183)
        for i in range(6):
            t = i / 5
            line = [
                local(s * x, y + rand(-0.006, 0.006), z - 0.009 * t)
                for x, y, z in (
                    (0.072, -0.023, 0.025),
                    (0.081, -0.038, 0.011),
                    (0.078, -0.05, -0.009),
                    (0.071, -0.048, -0.023),
                    (0.076, -0.029, -0.031),
                    (0.068, -0.024, -0.04),
                    (0.063, -0.035, -0.052),
                )
            ]
            lock(line, 2, 0.00184)
    # Three loose locks fall between the brows. Others curl over the part.
    for i in range(13):
        a = i / 12
        s = -1 if i < 8 else 1
        x = (a - 0.5) * 0.061
        b = rand(0.003, 0.011) * s
        z = rand(0.033, 0.052) if i in (2, 5, 10) else rand(0.05, 0.066)
        line = [
            local(x * 0.43, 0.014, 0.066),
            local(x + b, 0.026, 0.081),
            local(x + 2 * b, 0.049, 0.077),
            local(x + b, 0.056, 0.066),
            local(x - b, 0.063, 0.059),
            local(x, 0.068, z),
            local(x + b, 0.068, z - 0.004),
        ]
        lock(line, 2, 0.00153)
    for i in range(13):
        a = rand(0.02, tau)
        line = []
        for j in range(9):
            t = j / 8
            r = 0.017 + 0.041 * t
            line.append(
                local(
                    r * sin(a + 0.161 * t),
                    r * cos(a + 0.161 * t),
                    0.073 + 0.016 * sin(pi * t) - 0.015 * t,
                )
            )
        lock(line, 1, 0.00121)
    # The outlying fine hairs catch light above the part.
    for k in range(16):
        a = rand(0.24, tau)
        b = rand(0.007, 0.016)
        line = []
        for j in range(11):
            t = j / 10
            theta = a + 0.44 * cos(5 * t) + 0.17 * t
            r = 0.028 + 0.041 * t
            z = 0.064 - 0.018 * t + b * sin(pi * t) + 0.009 * cos(6 * t)
            line.append(local(r * sin(theta), r * cos(theta), z))
        lock(line, 1, 0.00097)
    for s in (-1, 1):
        for i in range(11):
            x, y, z = (
                0.069 + rand(-0.005, 0.006),
                rand(0.012, 0.038),
                rand(0.013, 0.039),
            )
            line = [
                local(
                    s * (x - 0.008 * cos(t * pi)),
                    y + 0.008 * sin(9 * t + i),
                    z - 0.03 * t + 0.008 * sin(6 * t + i),
                )
                for t in (0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1)
            ]
            lock(line, 1, 0.000751)
    # Keep the published height used to normalize the courtyard fighter.
    fibres = [
        v
        for o in bpy.context.scene.objects
        if o.type == "MESH" and o.active_material in mats
        for v in o.data.vertices
        if v.co.z > 1.669
    ]
    rise = (1.71033144 - 1.669) / (max(v.co.z for v in fibres) - 1.669)
    for v in fibres:
        v.co.z = 1.669 + rise * (v.co.z - 1.669)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in (leg, belt, throat, body):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    finish(body, rig, None)
