"""Chantry Threadworm. A flexible open throat bound with red knotted silk."""

import bpy, sys, random
import numpy as np
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 40028
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(7138)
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


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


r = rng.uniform
sides = (-1, 1)


root = P(0, 0, 0.4)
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


# Cross sections from the mouth along a twice folded track. Height, radius.
course = [
    (0, 1.154, 0.403, 0.306),
    (0, 0.981, 0.413, 0.332),
    (-0.064, 0.734, 0.431, 0.387),
    (-0.216, 0.498, 0.452, 0.419),
    (-0.398, 0.304, 0.492, 0.413),
    (-0.51, 0.053, 0.591, 0.397),
    (-0.468, -0.179, 0.585, 0.377),
    (-0.312, -0.37, 0.482, 0.34),
    (-0.081, -0.447, 0.394, 0.332),
    (0.168, -0.451, 0.342, 0.304),
    (0.429, -0.484, 0.319, 0.281),
    (0.642, -0.603, 0.302, 0.242),
    (0.708, -0.808, 0.32, 0.232),
    (0.619, -1.01, 0.362, 0.225),
    (0.422, -1.13, 0.394, 0.21),
    (0.164, -1.201, 0.352, 0.201),
    (-0.086, -1.21, 0.3, 0.174),
    (-0.33, -1.234, 0.225, 0.141),
    (-0.601, -1.289, 0.144, 0.109),
    (-0.827, -1.4, 0.091, 0.068),
    (-0.935, -1.537, 0.062, 0.039),
    (-0.957, -1.622, 0.05, 0.002),
]
stations = [P(*row[:3]) for row in course]
end = len(stations) - 1


def seg(i):
    return "Head" if i == 0 else f"Ring.{i}"


for i, c in enumerate(stations):
    joint(seg(i), c, c + Z * 0.119, "Root")
for i in range(13):
    c = P((i - 6) * 0.061, 1.103, 0.104)
    joint(f"Silk.{i}", c, c + Z * 0.065, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
skin = paint("Rippled mantle", folder / "march-concepts/chantry_threadworm.webp")
back = paint(
    "Folds at the cincture",
    folder / "march-back-paintings/chantry_threadworm-rear.webp",
)
red = material("Red cord", (0.166, 0.014, 0.009))
blood = material("Dyed silk", (0.279, 0.031, 0.016))
black = material("Gullet", (0.009, 0.001, 0.0009))
claret = material("Deep throat", (0.055, 0.006, 0.003))
brick = material("Lip", (0.223, 0.064, 0.036))
buff = material("Striae", (0.314, 0.131, 0.072))
pearl = material("Gloss", (0.547, 0.277, 0.193))
russet = material("Twine", (0.064, 0.008, 0.006))
for m in (skin, back, brick, claret, pearl):
    m.roughness = 0.561
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.561


def frame(t):
    t = max(0, min(end, t))
    center = smooth(stations, t)
    tangent = (
        smooth(stations, max(0, t - 0.05)) - smooth(stations, min(end, t + 0.05))
    ).normalized()
    side = Z.cross(tangent).normalized()
    up = tangent.cross(side)
    radius = smooth([row[3] for row in course], t)
    return center, tangent, side, up, radius


def wt(t):
    i = max(0, min(end - 1, int(t)))
    return mix(seg(i), seg(i + 1), max(0, min(1, t - i)))


frames = {}


def ring(t, a, h=0):
    if t not in frames:
        frames[t] = frame(t)
    c, f, x, z, radius = frames[t]
    rib = t + 0.043 * sin(3 * a + t) + 0.032 * sin(5 * a)
    dim = (
        radius
        * (
            1
            - 0.086 * cos(tau * rib)
            + 0.021 * sin(5 * tau * rib)
            + 0.021 * sin(7 * a + 2 * t)
            + 0.012 * cos(13 * a)
        )
        + h
    )
    p = c + dim * (x * cos(a) + z * sin(a))
    p.z = max(0.025, p.z - 0.074 * ease((0.34 - p.z) / 0.225))
    return p


def wall(u, v):
    t = end * u
    a = tau * v
    if t < 8:
        uv = (
            (151 + 32 * cos(a) + 20 * sin(t)) / 440,
            1 - (217 + 34 * sin(a) + 15 * cos(3 * t)) / 440,
        )
    else:
        uv = (
            (283 + 62 * cos(a + u)) / 627,
            1 - (428 + 55 * cos(t * 1.83) + 26 * sin(a)) / 627,
        )
    return ring(t, a), wt(t), uv


for t0, t1, m in [(0, 8, skin), (8, end, back)]:
    grid((t1 - t0) * 15, 88, lambda u, v: wall((t0 + u * (t1 - t0)) / end, v), m, True)


# Lined lumen narrows into the first turn. Rings at the lip follow the actual rim.
def throat(u, a):
    p = ring(u * 2.43, a)
    center = frame(u * 2.43)[0]
    k = (0.81 - 0.805 * u) * (0.948 + 0.047 * cos(15 * a) + 0.05 * sin(39 * u + a * 3))
    return center + (p - center) * k


for lo, hi, m in [(0, 0.108, brick), (0.108, 0.356, claret), (0.356, 1, black)]:
    grid(
        14,
        96,
        lambda u, v: (
            throat(lo + u * (hi - lo), tau * v),
            wt(2.43 * (lo + u * (hi - lo))),
            (u, v),
        ),
        m,
    )
grid(
    6,
    96,
    lambda u, v: (
        ring(0, tau * v).lerp(throat(0, tau * v), u)
        + F * (0.024 * sin(pi * u) + 0.008 * cos(17 * tau * v)),
        group("Head"),
        (u, v),
    ),
    brick,
)
for i in range(84):
    a = i * tau / 84
    pts = [
        ring(0.22, a),
        ring(0.025, a, 0.006),
        ring(0, a).lerp(throat(0, a), 0.48) + F * 0.028,
        throat(0.012, a),
        throat(0.12, a + 0.06),
    ]
    tube(
        lambda t: path(pts, t),
        lambda t: (0.003 if i % 3 else 0.007) * sin(pi * t) ** 0.5,
        group("Head"),
        rng.choice([buff, brick, claret]),
        11,
        5,
    )
    if i % 5 == 0:
        q = throat(0.028, a)
        tube(
            lambda t: q.lerp(throat(0.233, a + 0.027), t) - Z * 0.032 * sin(pi * t),
            lambda t: 0.001 + 0.009 * (1 - t) ** 2,
            group("Head"),
            pearl,
            9,
            5,
        )
for a in [0.29, 0.59, 0.86, 2.14, 2.51, 2.92]:
    start = throat(0.039, a)
    stop = throat(0.025, -a)
    tube(
        lambda t: start.lerp(stop, t) - F * 0.042 * sin(pi * t),
        lambda t: 0.0016 + 0.012 * abs(2 * t - 1) ** 9,
        group("Head"),
        buff,
        16,
        5,
    )

# Individual bobbins wind around the annuli, tightened by small figure-eight knots.
for i in range(19):
    gauge = 1 - i * 0.029
    for j in range(3):

        def loop(t):
            a = tau * t
            u = (
                i
                + 0.332
                + 0.061 * cos(3 * a + i)
                + 0.053 * sin(2 * a - i)
                + 0.057 * sin(a * 17 + tau * j / 3)
            )
            return ring(u, a, 0.012 + 0.009 * cos(a * 17 + tau * j / 3))

        tube(loop, 0.0081 * gauge, wt(i + 0.342), [red, blood, russet][j], 138, 5)
    for j in range(5):
        a = 0.14 + 0.71 * j + 0.123 * sin(i * 2 + j)
        u = i + 0.341 + 0.061 * cos(3 * a + i) + 0.053 * sin(2 * a - i)
        center = ring(u, a, 0.018)
        _, f, x, z, _ = frame(u)
        n = x * cos(a) + z * sin(a)
        side = n.cross(f)
        for q in range(3):
            phase = q * tau / 3
            tube(
                lambda t: center
                + gauge
                * (
                    f * 0.029 * cos(2 * tau * t + phase)
                    + side * 0.034 * sin(tau * t)
                    + n * (0.014 + 0.019 * sin(3 * tau * t + phase))
                ),
                0.0072 * gauge,
                wt(u),
                [red, blood, russet][q],
                29,
                5,
            )
        if i < 17:

            def seam(t):
                return ring(
                    u + t, a + 0.188 * sin(pi * t + i) + 0.023 * sin(37 * t), 0.011
                )

            tube(seam, 0.006 * gauge, lambda t: wt(u + t), red, 20, 5)
        if j in [0, 4] and i % 2 == 0:
            vec = (n - Z * n.z).normalized()
            tip = center + vec * r(0.135, 0.313)
            tip.z = 0.039
            for q in range(3):

                def tassel(t):
                    p = (
                        center.lerp(tip, t)
                        + vec * 0.086 * sin(pi * t)
                        + f * (0.017 + q * 0.016) * sin(t * 9 + q * 0.72)
                    )
                    p.z = max(0.031, p.z - 0.185 * sin(pi * t))
                    return p

                tube(tassel, 0.004, wt(u), [red, blood, russet][q], 24, 5)


# A trailing cord at the bottom of the lumen. Thirteen stations draw the
# slack out of the line and pull it across the choir step.
def silk(u):
    return P(
        (12 * u - 6) * 0.061,
        1.103 + 0.099 * cos(tau * u),
        0.104 + 0.018 * sin(u * 11 * pi),
    )


def silkweight(u):
    i = min(11, int(u * 12))
    return mix(f"Silk.{i}", f"Silk.{i+1}", 12 * u - i)


for j in range(3):
    tube(
        lambda u: silk(u)
        + 0.007 * (Z * cos(tau * (u * 24 + j / 3)) + F * sin(tau * (u * 24 + j / 3))),
        0.006,
        silkweight,
        [red, blood, russet][j],
        152,
        5,
    )
for i in range(13):
    u = i / 12
    oval(silk(u), X * 0.022, F * 0.026, Z * 0.023, blood, silkweight(u), 10, 6)
    for k in sides:
        tube(
            lambda t: silk(u)
            + P(0.02 * k * t, 0.024 * sin(t * pi), 0.025 * sin(tau * t)),
            0.0048,
            silkweight(u),
            red,
            14,
            5,
        )
# Braided stays link the snare ends to either side of the outer lip.
for side in sides:
    u = 0 if side < 0 else 1
    eye = ring(0.12, 3.48 if side < 0 else -0.341)
    finish = silk(u)
    for strand in range(3):

        def braid(t):
            a = tau * (strand / 3 + 6 * t)
            return eye.lerp(finish, t) + P(
                0.006 * cos(a),
                0.006 * sin(a) + 0.066 * sin(t * pi),
                -0.052 * sin(t * pi),
            )

        tube(
            braid,
            0.005,
            lambda t: mix("Head", f"Silk.{12*u}", t),
            [red, blood, russet][strand],
            36,
            5,
        )
mesh = bpy.data.meshes.new("Ridged mantle and knotted silk")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Chantry Threadworm · Hollow Abbey", mesh)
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
actor.modifiers.new("Knot stations", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=102, Move=40, Attack=78, Hit=22, Victory=80, Yield=60)
# In each frame solve the common vertical offset from the skinned
# underside. The moving snare and the soft folds both enter this solve.
underside = np.array([i for i, p in enumerate(verts) if p.z < 0.44])
tags = [b.name for b in rig.data.bones]
bind = np.array([list(verts[i]) + [1.0] for i in underside])
pairs = [list(weights[i]) + [("Root", 0)] for i in underside]
bone_index = np.array([[tags.index(n) for n, w in pair[:2]] for pair in pairs])
influence = np.array([[w for n, w in pair[:2]] for pair in pairs])


def pose(name, t, p, key, beat):
    f = counts[name] * t
    taut = beat("Attack", 0.09, 29 / 78, 41 / 78, 0.749)
    pulse = beat("Attack", 0.366, 41 / 78, 0.583, 0.798)
    recoil = beat("Hit", 0, 0.26, 0.38, 1)
    fall = beat("Yield", 0, 0.875)
    sing = beat("Victory", 0.083, 0.31, 0.711, 0.963)
    run = float(name == "Move")
    for i, c in enumerate(stations):
        h = ease(1 - i / 7)
        _, axis, x, z, _ = frame(i)
        wave = sin(2 * p - i * 0.73)
        # Contraction travels from the back of the arch to the lip.
        snap = beat(
            "Attack",
            max(0.027, 0.4 - 0.038 * i),
            max(0.166, 41 / 78 - 0.035 * i),
            max(0.32, 0.604 - 0.028 * i),
            max(0.561, 0.791 - 0.022 * i),
        )
        move = P(
            0.122 * run * wave
            + 0.031 * sin(p - i * 0.721)
            + h * (0.119 * recoil - 0.195 * fall),
            h * (0.548 * snap - 0.157 * taut - 0.176 * recoil - 0.098 * fall),
            h * (0.081 * pulse + 0.48 * sing + 0.13 * recoil),
        )
        move += axis * (0.122 * run * cos(p - i * 0.612) + 0.024 * wave)
        tilt = Q(
            X, h * (-0.126 * pulse - 0.59 * sing - 0.167 * recoil + 0.063 * fall)
        ) @ Q(Z, h * (0.071 * sin(p) + 0.24 * fall))
        b = rig.pose.bones[seg(i)]
        width = 1 + 0.027 * wave + 0.055 * run * sin(i * 0.641 - p) + 0.041 * taut
        b.scale = (width, 1 - 0.27 * fall + 0.039 * wave, width)
        b.keyframe_insert("scale", frame=round(f))
        key(seg(i), tilt, move)
    for i in range(13):
        u = i / 12
        q = silk(u)
        tension = (
            ease((f - 5 - i * 0.23) / 20) * ease((61 - f) / 19)
            if name == "Attack"
            else 0
        )
        pos = q.lerp(
            P(
                (i - 6) * 0.129,
                1.82 - 0.21 * (2 * u - 1) ** 2,
                0.16 + 0.107 * sin(pi * u),
            ),
            tension,
        )
        pos += P(
            0.023 * sin(p + u * 2) * (1 - tension),
            0.038 * sin(2 * p + i * 0.29) + 0.087 * pulse,
            0.012 * cos(p * 3 + i * 0.2) + 0.112 * pulse,
        )
        key(f"Silk.{i}", Q(X, 0.119 * sin(p + i)), pos - q)
    # These are rotations about each station in world coordinates.
    planes = []
    for n in tags:
        b = rig.pose.bones[n]
        basis = b.bone.matrix_local
        tr = basis @ b.matrix_basis @ basis.inverted()
        planes.append(tuple(tr[2]))
    surfaces = np.einsum("njk,nk,nj->n", np.array(planes)[bone_index], bind, influence)
    key("Root", Q(), Z * (0.00028 - surfaces.min()))


bake(rig, tuple(counts.values()), pose)
