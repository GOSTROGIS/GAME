"""Slipway Gull. Gloamharbor | swept crown, trailing web and split red bill."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 31636
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(8093)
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


front = paint("Slipway down", folder / "march-concepts/slipway_gull.webp")
rear = paint("Harbor primaries", folder / "march-back-paintings/slipway_gull-rear.webp")


def tex(x, y):
    return (x / 560, 1 - y / 560)


chalk = material("Chalk bill", (0.691, 0.605, 0.521))
rim = material("Bill seam", (0.154, 0.086, 0.049))
ink = material("Nostril", (0.011, 0.007, 0.004))
black = material("Raven", (0.018, 0.014, 0.013))
slate = material("Gull grey", (0.096, 0.085, 0.074))
grey = material("Pied grey", (0.263, 0.234, 0.214))
white = material("Plume", (0.478, 0.425, 0.394))
talon = material("Claw", (0.052, 0.041, 0.035))
gold = material("Iris", (0.829, 0.473, 0.10))
pupil = material("Pupil", (0.003, 0.002, 0.001))
glint = material("Eye reflection", (0.968, 0.894, 0.829))
for m in (pupil, gold, glint):
    m.roughness = 0.186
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


red = material("Lacquer bill", (0.269, 0.018, 0.011))
garnet = material("Bill ridge", (0.104, 0.012, 0.009))
scar = material("Sea scar", (0.496, 0.121, 0.076))
gullet = material("Throat", (0.064, 0.012, 0.009))
tongue = material("Tongue", (0.394, 0.067, 0.043))
web = material("Dun web", (0.154, 0.046, 0.032))
for m in (red, scar, garnet, tongue):
    m.roughness = 0.294
sides = (-1, 1)
root = V((0, 0.063, 1.003))
bones["Root"].head = root
bones["Root"].tail = root + 0.173 * Z
spine = [
    V((0, y, z))
    for y, z in [(-0.234, 1.117), (-0.373, 1.203), (-0.423, 1.328), (-0.489, 1.441)]
]
for i, (a, b) in enumerate(zip(spine, spine[1:])):
    joint(f"Neck.{i}", a, b, f"Neck.{i-1}" if i else "Root")
head = spine[-1]
jaw = head + V((0, -0.114, -0.041))
joint("Head", head, head - Y * 0.243, "Neck.2")
joint("Jaw", jaw, jaw - 0.23 * Y - 0.111 * Z, "Head")
joint("Crest", head + 0.081 * Z, head + 0.266 * Y + 0.089 * Z, "Head")
joint("Tail", V((0, 0.344, 0.901)), V((0, 0.919, 0.469)))
legs = {}
for s in sides:
    k = f".{s}"
    joint("Wing" + k, V((s * 0.174, -0.177, 1.122)), V((s * 0.284, 0.317, 0.921)))
    joint(
        "Fan" + k,
        V((s * 0.284, 0.317, 0.921)),
        V((s * 0.172, 0.899, 0.573)),
        "Wing" + k,
    )
    joint(
        "Lid" + k,
        head + X * s * 0.121 - Y * 0.086 + Z * 0.059,
        head + X * s * 0.162 - Y * 0.12 + Z * 0.059,
        "Head",
    )
    hip = V((s * 0.143, 0.004, 0.939))
    knee = V((s * 0.187, -0.167, 0.737))
    ankle = V((s * 0.222, 0.086, 0.422))
    foot = V((s * 0.264, -s * 0.131, 0.097))
    label = f"Leg.{s}"
    joint(label, hip, knee)
    joint(label + ".Shin", knee, ankle, label)
    joint(label + ".Tarsus", ankle, foot, label + ".Shin")
    joint(label + ".Foot", foot, foot - Y * 0.234, label + ".Tarsus")
    legs[label] = hip, knee, ankle, foot, s
bpy.ops.object.mode_set(mode="OBJECT")
rngf = rng.uniform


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


body = group("Root")
face = group("Head")


def plume(p, d, a, w, r, mat, patch=(237, 197), curve=-Z * 0.017, rib=False):
    a = a.normalized()
    n = d.cross(a).normalized()

    def point(t, v):
        width = r * (sin(pi * t) ** 0.757 + 0.007)
        q = (
            p
            + d * t
            + curve * sin(pi * t)
            + a * v * width
            + n * width * (0.24 - 0.42 * abs(v))
        )
        return q, w, tex(patch[0] + 7 * v, patch[1] + 22 * t)

    grid(9 if rib else 6, 4, lambda u, v: point(u, v * 2 - 1), mat)
    if rib:
        tube(
            lambda t: point(t, 0)[0],
            lambda t: 0.0024 * (1 - t) + 0.00014,
            w,
            slate,
            9,
            4,
        )


# Inclined keel. Short, chalky breast feathers over a dirty undercoat.
def torso(t, a):
    c = V((0, -0.505 + 1.245 * t, 1.217 - 0.459 * t))
    w = sin(pi * t) ** 0.61 * (0.349 - 0.154 * t)
    h = w * 1.148
    return c + V((w * cos(a), 0, h * sin(a)))


grid(
    41,
    39,
    lambda t, v: (
        torso(t, tau * v),
        body,
        tex(339 - 101 * t, 153 + 67 * t - 23 * sin(tau * v)),
    ),
    front,
    True,
)
for j in range(9):
    for k in range(19):
        a = tau * (k + (j % 2) * 0.5) / 19
        q = torso(0.052 + j * 0.073, a)
        out = V((cos(a), 0, sin(a)))
        d = V((0, rngf(0.116, 0.218), rngf(-0.203, -0.105))) + out * rngf(-0.021, 0.029)
        plume(
            q - out * 0.009,
            d,
            Y.cross(out),
            body,
            0.047,
            front,
            (rngf(303, 346), rngf(127, 191)),
            out * 0.034,
        )
for j in range(11):
    a = (j - 5) * 0.035
    plume(
        V((a, 0.347, 0.927)),
        V((a * 0.173, 0.606 - abs(a) * 0.776, -0.463 - abs(a) * 0.294)),
        X,
        group("Tail"),
        0.081,
        rear,
        (290 + j * 2, 238),
        Z * 0.041,
        True,
    )

for s in sides:
    x = X * s
    wing = group(f"Wing.{s}")
    fan = group(f"Fan.{s}")
    oval(
        V((s * 0.233, 0.096, 1.043)),
        x * 0.091,
        V((0, 0.384, -0.191)),
        V((0, 0.087, 0.176)),
        rear,
        wing,
        29,
        19,
        tex(217, 192),
    )
    for j in range(11):
        v = j / 10
        p = V((s * (0.227 + 0.081 * sin(pi * v)), 0.266, 0.792 + 0.256 * v))
        d = V((-s * (0.071 + 0.074 * v), 0.448 + 0.339 * v, -0.389 + 0.041 * v))
        plume(
            p,
            d,
            Z + 0.496 * Y,
            fan,
            0.084,
            rear,
            (261 + 34 * v, 201 + 19 * v),
            x * 0.041 + Z * 0.046,
            True,
        )
        for k in range(3):
            q = p + d * (0.676 + 0.094 * k)
            plume(
                q,
                d * 0.186 - Z * rngf(0.017, 0.036),
                Z + 0.491 * Y,
                fan,
                0.017,
                rear,
                (291, 291),
                x * 0.011,
            )
    # A scalloped leading edge in several staggered tiers. Each tip separates in flight.
    for j in range(5):
        for k in range(11):
            t = k / 10
            u = j / 4
            q = V(
                (
                    s * (0.251 + 0.079 * sin(pi * t) + 0.034 * sin(pi * u)),
                    -0.276 + 0.362 * t + 0.098 * u,
                    1.316 - 0.164 * t - 0.291 * u + 0.031 * sin(k),
                )
            )
            d = V(
                (
                    -0.033 * s,
                    0.264 + 0.217 * t + rngf(0.013, 0.083),
                    -0.146 - 0.144 * t + rngf(-0.079, 0.05),
                )
            )
            plume(
                q,
                d,
                Z + 0.529 * Y,
                wing,
                0.071,
                rear,
                (208 + 22 * u + 12 * t, 144 + 47 * u + 22 * t),
                x * (0.044 + 0.021 * sin(pi * t)) + Z * 0.037,
                True,
            )
    for k in range(16):
        q = V((s * rngf(0.092, 0.151), rngf(-0.241, 0.045), rngf(1.261, 1.343)))
        plume(
            q,
            V((s * rngf(0.128, 0.243), rngf(0.154, 0.286), rngf(-0.241, -0.127))),
            Y + Z * 0.49,
            wing,
            0.043,
            rear,
            (212 + rngf(1, 26), 101),
            Z * 0.049,
        )


# Mottled saddle and overlapping shoulder coverts. The shortest row tucks
# under the neck and the longest bridges the deep fold over the wing.
for j in range(9):
    for k in range(9):
        t = 0.164 + j * 0.069
        a = (k - 4) * 0.221 - 0.058 * (j % 2)
        n = Z * cos(a) + X * sin(a)
        q = torso(t, pi / 2 - a) - n * 0.012
        d = V((0.069 * sin(a), rngf(0.206, 0.348), -0.053 - 0.214 * (j / 8)))
        plume(
            q,
            d,
            X * cos(a) - Z * sin(a),
            body,
            0.056,
            rear,
            (251 + 18 * a, 106 + j * 11),
            n * 0.079,
            True,
        )
for s in sides:
    w = group(f"Wing.{s}")
    for j in range(5):
        for k in range(9):
            a = -0.54 + k * 0.286 + 0.057 * (j % 2)
            n = V((s * cos(a), 0.32 * sin(a), sin(a))).normalized()
            q = V((0.224 * s, -0.212 + j * 0.109, 1.209 - j * 0.049)) + n * (
                0.048 + 0.049 * sin(pi * j / 5)
            )
            d = V((s * rngf(0.008, 0.061), rngf(0.211, 0.319), rngf(-0.204, -0.086)))
            plume(
                q,
                d,
                Y.cross(n),
                w,
                0.059,
                rear,
                (239 + 29 * cos(a), 115 + 27 * j),
                n * 0.097,
                True,
            )
    for k in range(22):
        q = V((s * rngf(0.109, 0.189), rngf(-0.238, -0.039), rngf(1.275, 1.311)))
        d = V((s * rngf(0.104, 0.188), rngf(0.161, 0.311), rngf(-0.174, -0.057)))
        plume(
            q,
            d,
            Y + 0.37 * Z,
            w,
            0.032,
            rear,
            (225 + rngf(1, 57), 116),
            Z * 0.059,
            True,
        )
    for k in range(13):
        p = head + V((s * rngf(0.023, 0.116), rngf(0.068, 0.137), rngf(0.027, 0.097)))
        d = V((s * rngf(0.042, 0.121), rngf(0.134, 0.251), rngf(-0.224, -0.113)))
        plume(
            p, d, X, group("Crest"), 0.049, rear, (263 + rngf(-31, 31), 54), Y * 0.054
        )


def neck(t):
    return smooth(spine, t * 3)


def collar(t):
    i = min(2, int(t * 3))
    return mix(f"Neck.{i}", f"Neck.{i+1}" if i < 2 else "Head", 3 * t - i)


tube(
    neck,
    lambda t: 0.238 - 0.114 * t,
    collar,
    front,
    22,
    19,
    lambda t, v: tex(345 + 24 * cos(tau * v), 159 - 91 * t),
)
for i in range(6):
    for j in range(16):
        a = tau * (j + i * 0.4) / 16
        radial = V((cos(a), sin(a), 0))
        t = (i + 1) / 6
        q = neck(t) + radial * (0.206 - 0.106 * t)
        plume(
            q,
            radial * rngf(0.066, 0.111) - Z * rngf(0.071, 0.198) + Y * 0.051,
            Z.cross(radial),
            collar(t),
            0.039,
            front,
            (361 + rngf(-9, 19), rngf(63, 111)),
            radial * 0.033,
        )
# Skull and eye masks. The mobile, hooded lid rides over the corneal dome.
oval(head, X * 0.156, Y * 0.209, Z * 0.147, front, face, 33, 25, tex(374, 54))
for s in sides:
    n = V((s * 0.828, -0.561, 0.125)).normalized()
    a = Z.cross(n).normalized()
    b = n.cross(a)
    o = head + V((s * 0.117, -0.089, 0.038))
    oval(o, n * 0.027, a * 0.081, b * 0.049, slate, face, 25, 16)
    oval(o + n * 0.018, n * 0.022, a * 0.048, b * 0.042, ink, face, 26, 17)
    oval(o + n * 0.029, n * 0.018, a * 0.033, b * 0.032, gold, face, 24, 18)
    for j in range(27):
        d = a * cos(tau * j / 27) + b * sin(tau * j / 27)
        line(
            o + n * 0.048 + d * 0.013,
            o + n * 0.041 + d * 0.028,
            0.0013,
            face,
            white if j % 2 else rim,
            2,
            4,
        )
    oval(o + n * 0.043, n * 0.009, a * 0.016, b * 0.018, pupil, face, 18, 13)
    bead(o + n * 0.053 - a * 0.006 + b * 0.009, 0.0048, glint, face)
    bead(o + n * 0.052 + a * 0.009 + b * 0.006, 0.0021, glint, face)
    lid = group(f"Lid.{s}")
    for k in range(3):
        tube(
            lambda t: o
            + n * (0.044 - k * 0.005)
            + a * 0.055 * cos(pi * t)
            + b * ((0.019 + 0.009 * k) * sin(pi * t) + 0.018 * s * cos(pi * t)),
            lambda t: 0.004 + 0.008 * sin(pi * t),
            lid,
            [black, grey, white][k],
            19,
            7,
        )
    for j in range(24):
        q = o + a * s * rngf(0.021, 0.079) + b * rngf(-0.052, 0.044)
        plume(
            q,
            Y * rngf(0.092, 0.261) + X * s * 0.043 + Z * rngf(-0.093, 0.056),
            Z,
            face,
            0.024,
            front,
            (364, rngf(38, 62)),
            n * 0.027,
        )
for i in range(77):
    a = rngf(-1.421, 1.421)
    radial = V((sin(a), 0, cos(a)))
    q = head + radial * rngf(0.098, 0.142) - Y * rngf(0.024, 0.108)
    d = V((0.129 * sin(a), rngf(0.217, 0.407), rngf(-0.109, 0.071)))
    w = group("Crest")
    plume(
        q,
        d,
        Y.cross(radial),
        w,
        rngf(0.013, 0.038),
        rear,
        (259 + 28 * sin(a), rngf(18, 51)),
        radial * rngf(0.039, 0.088),
    )
    if i % 2:
        bristle(q, d * 1.12, 0.004, w, white, radial * 0.094)
# Two individually lofted hooks curl past the mouth. The lower tip curls
# down rather than ending in a blunt half tube.
for lower in (False, True):
    if lower:
        rows = [
            (0.091, -0.015, 0.081, 0.043),
            (0.139, -0.027, 0.078, 0.025),
            (0.207, -0.045, 0.061, 0.023),
            (0.291, -0.083, 0.038, 0.021),
            (0.333, -0.138, 0.023, 0.017),
            (0.334, -0.191, 0.001, 0.002),
        ]
    else:
        rows = [
            (0.069, 0.006, 0.123, 0.076),
            (0.153, 0.029, 0.094, 0.062),
            (0.219, 0.047, 0.072, 0.051),
            (0.287, 0.067, 0.056, 0.045),
            (0.344, 0.053, 0.041, 0.041),
            (0.384, 0.019, 0.024, 0.034),
            (0.396, -0.037, 0.009, 0.016),
            (0.398, -0.067, 0.001, 0.001),
        ]
    w = group("Jaw") if lower else face

    def profile(t):
        return smooth([V(r) for r in rows], (len(rows) - 1) * t)

    def hook(t, a):
        y, z, width, depth = profile(t)
        return head + V((width * cos(a), -y, z + depth * sin(a)))

    def bill(t, v):
        return hook(t, tau * v), w, (t, v)

    grid(44, 29, bill, red)
    for side in sides:
        turn = 0 if side == 1 else pi
        a = turn - 0.416 * side * (1 if not lower else -1)
        tube(
            lambda u: hook(0.109 + 0.885 * u, a),
            lambda u: 0.005 * (1 - u) + 0.0003,
            w,
            garnet,
            32,
            6,
        )
        for i in range(4):
            tube(
                lambda u: hook(
                    0.141 + 0.761 * u,
                    a + side * (0.093 + 0.118 * i + 0.057 * sin(9 * u)),
                ),
                lambda t: 0.0014 * (1 - t) + 0.00016,
                w,
                scar if i % 2 else garnet,
                19,
                4,
            )
        if not lower:
            p = hook(0.439, turn + 0.216 * side)
            oval(p, X * 0.007, V((0, 0.031, -0.008)), Z * 0.009, ink, w, 19, 11)
            tube(
                lambda t: p
                + X * side * 0.003
                + V(
                    (
                        0,
                        0.032 * cos(t * tau),
                        0.011 * sin(t * tau) - 0.008 * cos(t * tau),
                    )
                ),
                0.0029,
                w,
                scar,
                21,
                6,
            )
    for j in range(54):
        t = rngf(0.165, 0.738)
        a = rngf(-0.476, 3.517)
        line(
            hook(t, a),
            hook(t + rngf(0.008, 0.042), a + rngf(-0.124, 0.124)),
            0.0011,
            w,
            scar if j % 3 else garnet,
            3,
            4,
        )
oral = group("Jaw")
oval(jaw - Y * 0.072 - Z * 0.007, X * 0.071, Y * 0.106, Z * 0.026, gullet, oral, 22, 14)
oval(jaw - Y * 0.092 + Z * 0.012, X * 0.049, Y * 0.086, Z * 0.016, tongue, oral, 21, 13)
for s in sides:

    def fold(u, v):
        a = head + V((s * (0.112 - 0.037 * u), -0.095 - 0.113 * u, -0.021 + 0.034 * u))
        b = head + V((s * (0.086 - 0.025 * u), -0.114 - 0.111 * u, -0.046 - 0.013 * u))
        return a.lerp(b, v) - X * s * 0.009 * sin(v * pi), mix("Head", "Jaw", v), (u, v)

    grid(15, 10, fold, garnet, s > 0)
    tube(lambda v: fold(1, v)[0], 0.0043, lambda v: fold(1, v)[1], scar, 11, 5)
    for j in range(6):
        v = (j + 1) / 7
        p = head + V((s * (0.087 - 0.044 * v), -0.157 - 0.138 * v, -0.021 + 0.042 * v))
        line(
            p,
            p - 0.012 * Z + Y * 0.006,
            lambda t: 0.003 * (1 - t) + 0.00023,
            face,
            chalk,
            4,
        )
# A folded tarsus, ring scales above the ankles, and two different webs.
for label, (hip, knee, hock, foot, s) in legs.items():
    fw = group(label + ".Foot")
    for j, (a, b) in enumerate(((hip, knee), (knee, hock), (hock, foot))):
        w = group(label + ["", ".Shin", ".Tarsus"][j])
        if j == 0:
            oval(
                (a + b) * 0.5,
                X * 0.091,
                Y * 0.111,
                (a - b) * 0.735,
                front,
                w,
                19,
                13,
                tex(246, 268),
            )
            for k in range(24):
                d = X * cos(k * 2.47) + Y * sin(k * 2.47)
                plume(
                    a + d * 0.092 - Z * rngf(0.019, 0.098),
                    b - a + Y * 0.173 - Z * 0.057,
                    Z.cross(d),
                    w,
                    0.047,
                    front,
                    (247 + rngf(1, 34), 246),
                    d * 0.034,
                )
        else:

            def radius(t):
                return (0.038 + 0.023 * abs(2 * t - 1) ** 2 + 0.003 * cos(t * 89)) * (
                    1.09 if s > 0 else 0.898
                )

            tube(
                lambda t: a.lerp(b, t),
                radius,
                w,
                front,
                53,
                13,
                lambda t, v: tex(209 + 9 * cos(tau * v) - 9 * t, 337 + 61 * t),
            )
            for k in range(14):
                t = (k + 0.5) / 14
                hoop(a.lerp(b, t), b - a, radius(t), 0.0026, w, rim if k % 3 else web)
            bead(a, radius(0) * 1.138, web, w, 14)
            for k in range(3):
                hoop(a.lerp(b, 0.021 * k), b - a, radius(0) * 1.109, 0.0044, w, garnet)
    wide = s > 0
    size = 1 if wide else 0.552
    pad = foot - Z * 0.048
    oval(
        pad,
        X * (0.075 * size + 0.021),
        Y * (0.096 * size + 0.038),
        Z * 0.0486,
        web,
        fw,
        22,
        16,
    )
    oval(foot, X * 0.065, Y * 0.068, Z * 0.051, front, fw, 19, 15, tex(209, 403))

    def toe(i, t):
        angle = [-0.793, 0.096, 0.958, 3.228][i] * s
        d = Q(Z, angle) @ (-Y)
        return (
            pad
            + d * ([0.433, 0.552, 0.454, 0.168][i] * t * size)
            + Z * (0.004 * sin(4 * pi * t) - 0.016 * t)
        )

    for j in range(2):

        def paddle(u, v):
            t = 0.112 + u * (0.827 - 0.113 * sin(v * pi))
            p = toe(j, t).lerp(toe(j + 1, t), v) - Z * sin(pi * v) * (
                0.007 + 0.003 * sin(v * 33 + u * 3)
            )
            return p, fw, tex(158 + 86 * v, 448 + 33 * u)

        grid(19, 22, paddle, front, s > 0)
        tube(lambda v: paddle(1, v)[0], 0.0068, fw, web, 23, 6)
        for k in range(7):
            tube(
                lambda u: paddle(0.21 + 0.771 * u, (k + 0.52) / 7)[0] + Z * 0.002,
                0.0018,
                fw,
                scar,
                15,
                4,
            )
    for i in range(4):
        r = 0.039 if wide else 0.026
        tube(
            lambda t: toe(i, t),
            lambda t: r * (1 - 0.403 * t + 0.059 * sin(74 * t)),
            fw,
            front,
            48,
            11,
            lambda t, v: tex(211 - 15 * t + 8 * cos(tau * v), 429 + 51 * t),
        )
        d = (toe(i, 1) - toe(i, 0)).normalized()
        for j in range(13):
            t = (j + 0.5) / 13
            hoop(toe(i, t), d, r * (1 - 0.389 * t), 0.0023, fw, rim if j % 2 else scar)
        p = toe(i, 0.943)
        line(
            p,
            p + d * 0.092 * size - Z * 0.028,
            lambda t: r * 0.784 * (1 - t) + 0.00034,
            fw,
            talon,
            14,
            8,
            Z * 0.023,
        )
        line(
            p + Z * r * 0.667,
            p + d * 0.092 * size - Z * 0.028,
            lambda t: 0.0027 * (1 - t) + 0.0002,
            fw,
            grey,
            14,
            5,
            Z * 0.023,
        )
for q in verts:
    if q.z < 0.009:
        q.z = max(0.0004, q.z)
mesh = bpy.data.meshes.new("Slipway feathers")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Slipway Gull · Gloamharbor", mesh)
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
actor.modifiers.new("Flight", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=94, Move=38, Attack=76, Hit=18, Victory=74, Yield=54)


def pose(name, t, p, key, beat):
    def atk(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    idle = name == "Idle"
    walk = name == "Move"
    scan = beat("Idle", 0.061, 0.219, 0.361, 0.702)
    twitch = beat("Idle", 0.612, 0.709, 0.821, 0.993)
    blink = beat("Idle", 0.273, 0.292, 0.303, 0.339) + beat(
        "Idle", 0.744, 0.766, 0.784, 0.816
    )
    breathe = idle * sin(p)
    step = walk * cos(p)
    scrape = atk(5, 21, 22, 32)
    tip = atk(12, 24, 25, 34)
    cut = atk(21, 35, 35, 59)
    snap = atk(31, 36, 38, 44)
    check = atk(35, 44, 46, 63)
    reset = atk(47, 59, 61, 75)
    hurt = beat("Hit", 0, 0.192, 0.286, 0.807)
    recoil = beat("Hit", 0.191, 0.482, 0.598, 0.986)
    display = beat("Victory", 0.063, 0.326, 0.684, 0.988)
    cry = beat("Victory", 0.274, 0.456, 0.579, 0.893)
    stagger = beat("Yield", 0, 0.387, 0.493, 0.847)
    collapse = beat("Yield", 0.266, 0.774)
    shift = V(
        (
            0.034 * breathe
            + 0.038 * step
            - 0.104 * scrape
            + 0.117 * tip
            - 0.054 * cut
            + 0.12 * check
            + 0.073 * hurt
            - 0.119 * stagger
            + 0.117 * collapse,
            0.024 * step
            + 0.102 * scrape
            - 0.662 * cut
            - 0.130 * atk(29, 35, 35, 41)
            - 0.064 * check
            + 0.137 * hurt
            - 0.043 * recoil
            - 0.074 * display
            + 0.113 * stagger
            - 0.101 * collapse,
            0.023 * breathe
            - 0.058 * step**2
            - 0.109 * scrape
            - 0.148 * cut
            - 0.097 * check
            + 0.067 * hurt
            - 0.164 * recoil
            + 0.059 * display
            - 0.184 * stagger
            - 0.463 * collapse,
        )
    )
    bow = (
        Q(
            Z,
            0.058 * step
            - 0.241 * scrape
            + 0.362 * tip
            + 0.108 * cut
            - 0.251 * check
            - 0.283 * hurt
            + 0.107 * cry
            + 0.231 * collapse,
        )
        @ Q(
            Y,
            0.057 * step
            + 0.177 * tip
            - 0.136 * check
            + 0.224 * hurt
            - 0.263 * stagger
            + 0.324 * collapse,
        )
        @ Q(
            X,
            0.034 * breathe
            - 0.065 * step
            + 0.106 * scrape
            - 0.121 * tip
            + 0.402 * cut
            + 0.113 * check
            - 0.263 * hurt
            + 0.208 * recoil
            - 0.147 * display
            - 0.204 * stagger
            + 0.277 * collapse,
        )
    )
    key("Root", bow, shift)
    parent = bow
    for i in range(3):
        hold = atk(24 + i, 33 + i, 36 + i, 46 + i)
        lean = Q(
            Z,
            0.082 * scan
            - 0.046 * twitch
            + 0.132 * scrape
            + 0.217 * tip
            - 0.267 * hold
            + 0.178 * reset
            + 0.213 * hurt
            - 0.143 * stagger,
        ) @ Q(
            X,
            0.034 * breathe
            + 0.051 * walk * sin(2 * p - 0.7 * i)
            - 0.193 * tip
            + 0.312 * hold
            + 0.093 * check
            - 0.164 * hurt
            + 0.091 * recoil
            - 0.159 * cry
            + 0.219 * collapse,
        )
        key(f"Neck.{i}", lean)
        parent = parent @ lean
    aim = (
        Q(
            Z,
            0.639 * scan
            - 0.613 * twitch
            + 0.144 * step
            - 0.643 * scrape
            + 0.498 * tip
            + 0.254 * cut
            - 0.327 * check
            - 0.464 * hurt
            + 0.261 * recoil
            + 0.241 * display * sin(2 * p)
            + 0.463 * collapse,
        )
        @ Q(
            Y,
            -0.126 * scan
            + 0.211 * twitch
            + 0.339 * scrape
            - 0.112 * cut
            + 0.271 * hurt
            + 0.593 * collapse,
        )
        @ Q(
            X,
            0.063 * breathe
            + 0.061 * walk * sin(2 * p)
            + 0.229 * scrape
            - 0.311 * tip
            + 0.163 * cut
            + 0.173 * snap
            + 0.136 * check
            - 0.194 * hurt
            + 0.397 * recoil
            - 0.499 * cry
            + 0.149 * display * sin(5 * p)
            + 0.226 * stagger
            + 0.349 * collapse,
        )
    )
    key("Head", parent.inverted() @ aim)
    key(
        "Crest",
        Q(
            X,
            0.113 * breathe
            + 0.093 * step
            - 0.221 * scrape
            + 0.362 * cut
            - 0.356 * check
            + 0.399 * hurt
            + 0.236 * display
            + 0.109 * cry * sin(6 * p)
            - 0.183 * collapse,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.057 * breathe
            + 0.089 * scan
            - 0.084 * step
            - 0.141 * scrape
            + 0.391 * tip
            + 0.261 * cut
            - 0.438 * snap
            + 0.113 * check
            + 0.362 * hurt
            + 0.436 * cry
            + 0.122 * display * sin(6 * p)
            - 0.133 * collapse,
        ),
    )
    key(
        "Tail",
        Q(
            X,
            0.029 * breathe
            + 0.167 * step
            + 0.253 * scrape
            - 0.071 * cut
            + 0.117 * reset
            + 0.269 * recoil
            + 0.087 * cry
            + 0.441 * collapse,
        )
        @ Q(Z, -0.113 * step + 0.178 * tip - 0.393 * check + 0.271 * stagger),
    )
    for s in sides:
        key(
            f"Lid.{s}",
            Q(
                Y,
                s * (0.547 * blink + 0.207 * scrape + 0.326 * hurt + 0.493 * collapse),
            ),
        )
        fan = atk(8 if s < 0 else 16, 25 if s < 0 else 31, 36 + s * 4, 55 + s * 3)
        follow = atk(17, 34 + s * 3, 42 + s * 3, 63 + s)
        spread = (
            0.031
            + 0.033 * breathe
            + 0.063 * step * s
            + 0.843 * fan
            + 0.171 * s * cut
            + 0.484 * hurt
            + 0.216 * recoil
            + 1.116 * display
            + 0.143 * cry * sin(3 * p)
            + 0.291 * stagger
            + 0.371 * collapse
        )
        flex = (
            0.039 * breathe
            + 0.063 * step
            + 0.311 * fan
            + 0.257 * cut * s
            + 0.217 * check
            - 0.061 * hurt
            + 0.433 * display
            + 0.253 * cry * sin(4 * p)
            + 0.237 * stagger
            + 0.334 * collapse
        )
        key(f"Wing.{s}", Q(Z, -s * spread) @ Q(X, flex) @ Q(Y, -s * 0.313 * spread))
        key(
            f"Fan.{s}",
            Q(
                Z,
                -s
                * (
                    0.057 * breathe
                    + 0.093 * step
                    + 0.377 * follow
                    + 0.267 * hurt
                    + 0.417 * display
                    + 0.193 * collapse
                ),
            )
            @ Q(
                X,
                0.096 * step
                + 0.334 * follow
                - 0.237 * check
                + 0.154 * display * sin(4 * p)
                + 0.284 * collapse,
            ),
        )
    for label, (a, k, h, w, s) in legs.items():
        phase = p + (pi if s < 0 else 0)
        stride = max(0, sin(phase)) ** 2 * walk
        broad = s > 0
        skiff = atk(6, 21, 32, 46) if broad else 0
        forward = atk(20, 31, 46, 58) if not broad else atk(32, 46, 59, 68)
        up = (
            atk(20, 26, 26, 31) + atk(46, 52, 53, 58)
            if not broad
            else atk(32, 38, 39, 46) + atk(59, 63, 63, 68)
        )
        target = w + V(
            (
                0.139 * skiff - 0.078 * forward + 0.036 * s * stride,
                0.221 * cos(phase) * walk
                + 0.157 * skiff
                - (0.443 if broad else 0.762) * forward,
                0.181 * stride + 0.197 * up,
            )
        )
        thigh = Q(
            X,
            0.273 * cos(phase) * walk
            - 0.424 * forward
            - 0.296 * cut
            - 0.629 * collapse
            + 0.161 * skiff,
        )
        # Ease the femur into the narrow cone that allows the full
        # chain to reach the planted foot without lengthening a shin.
        hip = root + shift + bow @ (a - root)
        u, v = h - k, w - h
        delta = target - hip
        axis = delta.normalized()
        aim = thigh @ (k - a)
        reach = (u.length + v.length) - 0.004
        limit = (delta.length_squared + aim.length_squared - reach * reach) / (
            2 * delta.length
        )
        extent = axis.dot(aim)
        if extent < limit + 0.019:
            depth = limit + max(0, extent - limit + 0.019) ** 2 / 0.076
            revised = (
                depth * axis
                + (aim - axis * extent).normalized()
                * max(0, aim.length_squared - depth**2) ** 0.5
            )
            thigh = aim.rotation_difference(revised) @ thigh
        key(label, bow.inverted() @ thigh)
        axis = target - hip - thigh @ (k - a)
        assert abs(u.length - v.length) < axis.length < u.length + v.length
        unit = axis.normalized()
        bias = Y + X * s * 0.082
        bend = (bias - unit * unit.dot(bias)).normalized()
        length = (u.length_squared - v.length_squared + axis.length_squared) / (
            2 * axis.length
        )
        joint = unit * length + bend * max(0, u.length_squared - length**2) ** 0.5
        shin = u.rotation_difference(joint)
        shin2 = v.rotation_difference(axis - joint)
        key(label + ".Shin", thigh.inverted() @ shin)
        key(label + ".Tarsus", shin.inverted() @ shin2)
        key(
            label + ".Foot",
            shin2.inverted() @ Q(Z, 0.332 * skiff) @ Q(X, 0.184 * stride + 0.192 * up),
        )


bake(rig, tuple(counts.values()), pose)
