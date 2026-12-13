"""Rope Rat Kinglet. A mooring hawser unlays into three loose falls."""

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
assert len(scan.data.vertices) == 24591
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(2401)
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
            assert isinstance(w, tuple), (sample, w, mat)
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


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 600, 1 - y / 600


def patch(x, y, w, h):
    return lambda u, v: uv(x + w * cos(tau * v), y + h * u)


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)

root = P(0, -0.071, 0.558)
legs = {}
head = P(0, 0.507, 0.827)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.11


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


joint("Scruff", root, head, "Root")
joint("Head", head, head + Z * 0.13, "Scruff")
joint("Jaw", P(0, 0.761, 0.795), P(0, 1.085, 0.731), "Head")
for s in sides:
    joint(f"Ear.{s}", P(0.18 * s, 0.525, 0.941), P(0.259 * s, 0.539, 1.148), "Head")
    joint(
        f"Tag.{s}", P(0.302 * s, 0.581, 1.001), P(0.316 * s, 0.582, 0.809), f"Ear.{s}"
    )
    for fore in [True, False]:
        n = ("Fore" if fore else "Hind") + f".{s}"
        a = P(
            (0.156 if fore else 0.175) * s,
            0.365 if fore else -0.397,
            0.535 if fore else 0.58,
        )
        k = P(0.208 * s, 0.221 if fore else -0.207, 0.306 if fore else 0.354)
        h = P(
            (0.246 if fore else 0.264) * s,
            (0.55 if fore else -0.489) + s * 0.052,
            0.078,
        )
        toe = h + P(0, 0.171, -0.048)
        legs[n] = (a, k, h, toe)
        joint(n, a, k, "Root")
        joint(n + ".Lower", k, h, n)
        joint(n + ".Foot", h, toe, n + ".Lower")
tail = [
    P(*p)
    for p in [
        (0, -0.481, 0.578),
        (0.041, -0.699, 0.505),
        (0.113, -0.881, 0.405),
        (0.236, -1.037, 0.326),
        (0.397, -1.131, 0.298),
        (0.583, -1.152, 0.291),
        (0.774, -1.094, 0.282),
        (0.93, -0.976, 0.278),
        (1.043, -0.808, 0.316),
        (1.099, -0.618, 0.341),
        (1.092, -0.423, 0.359),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Hawser.{i}", a, b, "Root" if not i else f"Hawser.{i-1}")
bpy.ops.object.mode_set(mode="OBJECT")
front = paint("Quayside brindle", folder / "march-concepts/rope_rat_kinglet.webp")
rear = paint("Scabs", folder / "march-back-paintings/rope_rat_kinglet-rear.webp")
umber = material("Burnt umber", (0.091, 0.041, 0.023))
ash = material("Coarse fur", (0.263, 0.151, 0.086))
black = material("Kohl", (0.019, 0.009, 0.006))
jet = material("Pupil", (0.004, 0.002, 0.001))
jet.roughness = 0.13
salt = material("Incisor", (0.675, 0.491, 0.308))
bone = material("Hemp", (0.447, 0.266, 0.112))
rose = material("Nose", (0.263, 0.091, 0.067))
raw = material("Rawhide", (0.131, 0.025, 0.016))
moss = material("Ear tag", (0.338, 0.162, 0.046))
honey = material("Grommet", (0.614, 0.363, 0.121))
honey.metallic = 0.83
glint = material("Reflection", (0.898, 0.823, 0.731))


def rod(ps, w, rad, mat=front, n=6, end=0.092, k=5, tex=(151, 133)):
    tube(
        lambda t: path(ps, t),
        lambda t: rad * (1 - (1 - end) * t),
        w,
        mat,
        n,
        k,
        patch(*tex, 8, 65),
    )


def tuft(p, delta, width, w, m=front, tex=(154, 147)):
    # Curl each wet lock off the undercoat.
    out = V((r(-0.022, 0.022), r(-0.023, 0.023), r(-0.015, 0.014)))
    rod(
        [p, p + delta * 0.431 + out, p + delta * 0.769 - out * 0.32, p + delta],
        w,
        width,
        m,
        5,
        0.026,
        4,
        tex,
    )


def fur(surface, num, delta, w, tex=(145, 141), sz=0.013):
    for i in range(num):
        t, v = r(0.015, 0.983), r(0, 1)
        p = surface(t, v)[0]
        tuft(
            p,
            delta(t, v) * r(0.474, 1.32),
            sz * r(0.422, 1.22),
            w(t) if callable(w) else w,
            rng.choice([front, front, rear, front, umber, ash, black]),
            tex,
        )


body = group("Root")
skull = group("Head")


def spine_weight(t):
    return mix("Root", "Scruff", ease((t - 0.507) / 0.42))


def coat(t, v):
    d, z, rx, rz = profile(
        [
            (-0.642, 0.548, 0.021, 0.065),
            (-0.542, 0.608, 0.251, 0.296),
            (-0.365, 0.659, 0.317, 0.368),
            (-0.078, 0.675, 0.286, 0.321),
            (0.186, 0.647, 0.269, 0.293),
            (0.36, 0.658, 0.281, 0.331),
            (0.526, 0.728, 0.224, 0.239),
            (0.615, 0.793, 0.133, 0.15),
        ],
        t,
    )
    a = tau * v
    return (
        P(rx * cos(a), d, z + rz * sin(a)),
        spine_weight(t),
        uv(217 + 206 * t, 239 - 69 * sin(a)),
    )


grid(56, 44, coat, front)
fur(
    coat,
    1740,
    lambda t, v: P(0.057 * cos(v * tau), -0.157, 0.061 * sin(v * tau) - 0.017),
    spine_weight,
    (263, 175),
    0.009,
)
for n, (a, k, h, toe) in legs.items():
    fore = n.startswith("Fore")
    for j, b, c, rad in [
        (n, a, k, 0.109 if fore else 0.172),
        (n + ".Lower", k, h, 0.057 if fore else 0.08),
    ]:
        w = group(j)
        ps = (
            [b, c]
            if fore or b == a
            else [b, b.lerp(c, 0.68) - 0.079 * F + 0.039 * Z, c]
        )
        tube(
            lambda t: path(ps, t),
            lambda t: rad * (1 + 0.168 * sin(pi * t) - 0.486 * t),
            w,
            front if b == a else rear,
            17,
            13,
            patch(257, 225, 32, 114),
        )
        oval(b, X * rad, Y * rad, Z * rad * 1.07, front, w, 20, 12, uv(253, 232))
        for i in range(121 if b == a else 35):
            t = r(0.01, 0.71 if b != a else 0.88)
            q = r(0, tau)
            tuft(
                path(ps, t) + rad * (0.932 - 0.408 * t) * (X * cos(q) + Y * sin(q)),
                P(0.033 * cos(q), -0.055, -0.043),
                r(0.003, 0.011),
                w,
                rng.choice([umber, ash, front, black]),
                (264, 213),
            )
    w = group(n + ".Foot")
    oval(
        h + P(0, 0.037, -0.011),
        X * 0.073,
        Y * 0.111,
        Z * 0.053,
        rear,
        w,
        18,
        9,
        uv(279, 282),
    )
    for i in range(5):
        j = i - 2
        p = toe + P(0.051 * j, 0.042 - 0.017 * abs(j), 0.003)
        tube(
            lambda t: h.lerp(p, t)
            + X * (0.019 * j) * (1 - t)
            + Z * 0.027 * sin(t * pi),
            lambda t: 0.023 - 0.009 * t + 0.005 * sin(3 * t * pi),
            w,
            rear,
            13,
            8,
            patch(222, 274, 8, 45),
        )
        oval(p, X * 0.019, Y * 0.026, Z * 0.033, umber, w)
        rod(
            [p, p + P(j * 0.003, 0.036, -0.004), p + P(j * 0.004, 0.056, -0.032)],
            w,
            0.012,
            salt,
            7,
        )


def face(t, v):
    d, z, rx, rz = profile(
        [
            (0.407, 0.796, 0.062, 0.085),
            (0.581, 0.834, 0.232, 0.23),
            (0.724, 0.867, 0.206, 0.176),
            (0.836, 0.888, 0.154, 0.127),
            (0.953, 0.914, 0.121, 0.089),
            (1.062, 0.941, 0.07, 0.056),
            (1.097, 0.961, 0.022, 0.017),
        ],
        t,
    )
    a = tau * v
    return (
        P(rx * cos(a), d, z + rz * sin(a)),
        skull,
        uv(384 + 138 * t, 197 - 37 * sin(a)),
    )


grid(40, 36, face, front)
fur(
    face,
    649,
    lambda t, v: P(0.034 * cos(v * tau), -0.15, 0.049 * sin(v * tau) - 0.011)
    * (1 - t) ** 0.62,
    skull,
    (423, 169),
    0.008,
)
jaw = group("Jaw")
oval(
    P(0, 0.849, 0.715),
    X * 0.097,
    F * 0.201,
    Z * 0.067,
    front,
    jaw,
    22,
    13,
    uv(437, 207),
)
oval(P(0, 0.912, 0.766), X * 0.084, F * 0.136, Z * 0.033, raw, jaw)
oval(P(0, 0.881, 0.826), X * 0.099, F * 0.149, Z * 0.03, black, skull)
oval(P(0, 1.081, 0.957), X * 0.067, F * 0.046, Z * 0.043, rose, skull)
for s in sides:
    n = X * s
    oval(P(0.03 * s, 1.116, 0.966), X * 0.014, F * 0.009, Z * 0.012, black, skull)
    eye = P(0.151 * s, 0.809, 0.961)
    for offset, size, mat in [
        (0, 0.049, umber),
        (0.009, 0.041, black),
        (0.018, 0.032, jet),
    ]:
        oval(eye + n * offset, X * size, F * size, Z * size, mat, skull, 22, 14)
    for f, z, rad in [(0.016, 0.015, 0.008), (-0.006, 0.022, 0.003)]:
        oval(eye + n * 0.041 + F * f + Z * z, X * rad, Y * rad, Z * rad, glint, skull)
    rod(
        [
            eye + P(0.019 * s, -0.067, 0.037),
            eye + P(0.019 * s, 0.006, 0.04),
            eye + P(-0.019 * s, 0.068, 0.012),
        ],
        skull,
        0.025,
        front,
        12,
        0.21,
        9,
        (433, 159),
    )
    oval(
        P(0.061 * s, 0.984, 0.899),
        X * 0.073,
        F * 0.084,
        Z * 0.068,
        front,
        skull,
        21,
        14,
        uv(489, 182),
    )
    for j in range(19):
        a = P(s * r(0.104, 0.121), r(0.94, 1.028), r(0.872, 0.935))
        d = P(r(0.122, 0.337) * s, r(-0.17, 0.176), r(-0.123, 0.127))
        rod(
            [a, a + 0.49 * d + Z * 0.032, a + d],
            skull,
            r(0.0011, 0.0028),
            rng.choice([black, ash, bone]),
            8,
        )
    for j in range(3):
        if j == 0:
            rod(
                [
                    P(0.032 * s, 1.032, 0.879),
                    P(0.036 * s, 1.048, 0.832),
                    P(0.039 * s, 1.013, 0.78),
                ],
                skull,
                0.021,
                salt,
                10,
                0.396,
                9,
            )
            rod(
                [
                    P(0.027 * s, 1.007, 0.736),
                    P(0.034 * s, 1.048, 0.754),
                    P(0.037 * s, 1.061, 0.816),
                ],
                jaw,
                0.018,
                salt,
                10,
                0.37,
                9,
            )
        for sign, w in [(1, jaw), (-1, skull)]:
            a = P(s * 0.07, 0.867 + j * 0.034, 0.766 if sign == 1 else 0.83)
            rod(
                [a, a + Z * sign * 0.023, a + Z * sign * 0.041 - F * 0.009],
                w,
                0.011,
                salt,
                5,
            )
    w = group(f"Ear.{s}")

    def ear(t, v):
        a = tau * v
        return (
            P(
                s * (0.236 + 0.134 * t * cos(a) + 0.044 * t * sin(a)),
                0.533 + 0.055 * t * t + 0.025 * t * sin(3 * a) + 0.018 * cos(a),
                1.047 + 0.134 * t * sin(a) + 0.008 * sin(6 * a) * t,
            ),
            w,
            uv(415 + 23 * t * cos(a), 166 + 29 * t * sin(a)),
        )

    grid(14, 42, ear, front, s < 0)
    tube(lambda t: ear(1, t)[0], lambda t: 0.012 + 0.004 * sin(31 * t), w, rose, 55, 9)
    tube(lambda t: ear(0.55, 0.16 + 0.682 * t)[0], 0.011, w, umber, 24, 8)
    oval(
        P(0.194 * s, 0.54, 0.976),
        X * 0.089,
        F * 0.063,
        Z * 0.073,
        front,
        w,
        14,
        12,
        uv(412, 183),
    )
    w = group(f"Tag.{s}")
    a = P(0.306 * s, 0.602, 0.976)
    tube(
        lambda t: a + X * 0.023 * cos(t * tau) + Z * 0.04 * sin(t * tau),
        0.008,
        w,
        honey,
        25,
        8,
    )
    a += P(0, 0.013, -0.036)

    def tab(t, v):
        return (
            a
            + P(
                0.045 * cos(tau * v) + s * 0.011 * t,
                0.009 * sin(tau * v) + 0.011 * t * t,
                -0.15 * t,
            ),
            w,
            (v, t),
        )

    grid(4, 20, tab, moss)
    for j in range(4):
        b = a + P(-0.017 + 0.011 * s, 0.014, -0.084 - 0.011 * j)
        rod([b, b + P(0.036, 0.002, 0.024)], w, 0.0027, black, 4, 0.78)
    oval(a + P(0, 0.009, -0.018), X * 0.011, F * 0.006, Z * 0.011, honey, w)


def tailweight(t):
    i = min(8, int(10 * t))
    return mix(f"Hawser.{i}", f"Hawser.{i+1}", min(1, 10 * t - i))


def braid(t, phase, rad):
    axis = (path(tail, min(1, t + 0.001)) - path(tail, max(0, t - 0.001))).normalized()
    out = Z.cross(axis).normalized()
    return path(tail, t) + rad * (out * cos(phase) + axis.cross(out) * sin(phase))


for j in range(3):

    def strand(t):
        return braid(
            t,
            tau * (j / 3 + 3.91 * min(0.73, t)),
            0.053 + 0.093 * ease((t - 0.69) / 0.297),
        )

    tube(
        strand,
        lambda t: 0.058 - 0.052 * ease((t - 0.69) / 0.31),
        tailweight,
        rear,
        156,
        10,
        patch(182, 314, 15, 127),
    )
    for k in range(11):

        def fibre(t):
            return (
                strand(t)
                + braid(
                    t, tau * (k / 11 - 6 * t), 0.053 + 0.017 * sin(k * 12 + t * 17) * t
                )
                - path(tail, t)
            )

        tube(
            fibre,
            lambda t: 0.009 - 0.008 * t,
            tailweight,
            rng.choice([bone, ash, umber]),
            100,
            4,
        )
    for k in range(218):
        t = r(0.04, 0.994)
        d = path(tail, min(1, t + 0.052)) - path(tail, t)
        tuft(
            strand(t) + P(r(-0.057, 0.057), r(-0.054, 0.051), r(-0.04, 0.04)),
            d + P(r(-0.073, 0.073), 0, r(-0.088, 0.088)),
            0.004,
            tailweight(t),
            rng.choice([bone, umber, ash]),
        )
    # The three unlaid ends separate into small kinks of tarred hemp.
    for k in range(18):
        t0 = r(0.889, 0.989)
        p = strand(t0)
        q = strand(1)
        sweep = P(r(-0.136, 0.156), r(0.041, 0.184), r(-0.039, 0.149))
        bend = P(r(-0.046, 0.046), 0, r(-0.03, 0.05))
        tube(
            lambda t: path([p, q + bend * 0.31, q + sweep * 0.52 + bend, q + sweep], t),
            lambda t: (0.008 if k % 4 == 0 else 0.004) * (1 - 0.91 * t),
            lambda t: tailweight(min(1, t0 + (1 - t0) * 3 * t)),
            rng.choice([ash, umber, bone]),
            16,
            5,
        )
# Fibres pulled from the lashings cling to the wet ridge of the spine.
for i in range(9):
    t0 = r(0.34, 0.665)
    v = r(0.115, 0.38)
    rise = r(0.038, 0.087)
    length = r(0.104, 0.278)
    kink = r(-0.05, 0.061)
    twist = r(3.8, 9.2)
    for k in range(3):

        def loose(t):
            root = coat(t0 - length * t, v + kink * sin(t * twist + i) + k * 0.004)[0]
            return root + Z * (
                rise * sin(pi * t) ** 1.24
                - 0.009
                + 0.026 * t
                + 0.022 * t * sin(i + twist * t)
            )

        tube(
            loose,
            lambda t: (0.0049 - k * 0.0012) * (1 - 0.87 * t),
            lambda t: spine_weight(t0 - length * t),
            [bone if i % 2 else ash, umber, ash][k],
            17,
            5,
        )
for j in [0, 0.21, 0.423, 0.671]:

    def wrap(t):
        return braid(j + 0.067 * t, tau * 4.18 * t, 0.109 + 0.006 * sin(43 * t))

    tube(wrap, 0.017, lambda t: tailweight(j + 0.067 * t), raw, 100, 7)
mesh = bpy.data.meshes.new("Rope and guard hairs")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Rope Rat Kinglet · Gloamharbor", mesh)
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
actor.modifiers.new("Hawser", "ARMATURE").object = rig

print("mesh", len(verts), 2 * len(faces))


def pose(name, t, p, key, beat):
    def act(a, b, c, d):
        return beat("Attack", a / 68, b / 68, c / 68, d / 68)

    tuck = act(3, 21, 25, 33)
    spring = act(26, 39, 42, 65)
    arc = max(0, 1 - ((68 * t - 35.5) / 7.5) ** 2) if name == "Attack" else 0
    hit = beat("Hit", 0, 0.27, 0.39, 1)
    fall = beat("Yield", 0.032, 0.886)
    cry = beat("Victory", 0.12, 0.36, 0.61, 0.95)
    run = float(name == "Move")
    shift = P(
        0.014 * sin(p),
        0.805 * spring - 0.077 * tuck,
        -0.023
        + 0.013 * sin(2 * p)
        - 0.087 * tuck
        + 0.334 * arc
        - 0.082 * fall
        - 0.069 * hit,
    )
    key("Root", Q(), shift)
    key(
        "Scruff",
        Q(
            X,
            0.045 * sin(p) + 0.181 * tuck + 0.251 * spring - 0.172 * cry + 0.267 * fall,
        ),
    )
    key(
        "Head",
        Q(Z, 0.121 * sin(p * 2) * (1 - spring) + 0.294 * hit)
        @ Q(X, -0.071 * sin(p) - 0.128 * spring + 0.132 * fall - 0.259 * cry),
    )
    key(
        "Jaw",
        Q(
            X,
            0.055 * cos(p * 2)
            + 0.366 * act(18, 32, 35, 39)
            - 0.137 * spring
            + 0.462 * cry
            + 0.144 * hit,
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s
                * (0.139 * sin(3 * p + s) + 0.413 * tuck + 0.382 * fall + 0.261 * hit),
            ),
        )
        key(
            f"Tag.{s}",
            Q(X, 0.182 * sin(2 * p + s) + 0.591 * arc - 0.444 * spring + 0.313 * hit),
        )
    for n in legs:
        fore = n.startswith("Fore")
        side = (1 if n.endswith(".1") else -1) * (1 if fore else -1)
        stride = run * 0.109 * side * cos(p)
        lift = run * 0.103 * max(0, side * sin(p)) ** 2
        lift += arc * (0.397 if fore else 0.509)
        # Alternate the diagonals twice as the shoulders recede.
        first = 44 if side > 0 else 49
        back = sum(act(j, j + 2, j + 3, j + 5) for j in (first, first + 10))
        stride += (0.411 if fore else 0.377) * sum(
            act(28, 40, j, j + 5) for j in (first, first + 10)
        )
        plant(legs, key, n, P(0, stride, lift + 0.134 * back) - shift)
    for i in range(10):
        pull = act(3 + i, 14 + i, 25 + i, 46 + i)
        key(
            f"Hawser.{i}",
            Q(
                Z,
                0.062 * sin(2 * p - i * 0.565) * (1 - pull)
                + 0.061 * run * sin(p - i * 0.338)
                + (0.15 if i == 0 else 0.302) * pull
                + 0.038 * fall
                - 0.069 * cry,
            ),
        )


bake(rig, (96, 30, 68, 18, 76, 58), pose)
