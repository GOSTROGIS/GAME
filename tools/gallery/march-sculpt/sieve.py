"""Cinder Sieve Worm. Ringed basalt plates, articulated furnace jaw and tapered coil."""

import bpy, sys, random
from math import sin, cos, pi
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from performance import bake, Q, V, X, Y, Z
from measured import paint
from portrait import material

folder = Path(bpy.data.filepath).parent
scan = bpy.data.objects["geometry_0"]
assert len(scan.data.vertices) == 53170
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(56132)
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


F, R = -Y, X


def P(x, d, z):
    return x * R + d * F + z * Z


front = paint("Sintered shells", folder / "march-concepts/cinder_sieve_worm.webp")
back = paint("Slag ridges", folder / "march-back-paintings/cinder_sieve_worm-rear.webp")
rock = material("Clinker", (0.042, 0.024, 0.023))
ash = material("Iron oxide", (0.107, 0.047, 0.033))
coal = material("Spent", (0.011, 0.004, 0.006))
gum = material("Carmine", (0.165, 0.039, 0.022))
tooth = material("Worn ivory", (0.55, 0.3, 0.135))


def fire(n, color, k):
    m = material(n, color)
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (*color, 1)
    bs.inputs["Emission Strength"].default_value = k
    return m


flame = fire("Liquid core", (1, 0.26, 0.019), 3)
heat = fire("Ember", (0.92, 0.091, 0.008), 1)
dusk = fire("Low burn", (0.34, 0.027, 0.004), 0.46)
line = [
    P(*v)
    for v in [
        (0.82, 0.453, 0.1),
        (0.32, 0.47, 0.21),
        (-0.17, 0.527, 0.285),
        (-0.65, 0.5, 0.328),
        (-0.99, 0.19, 0.342),
        (-1, -0.32, 0.363),
        (-0.7, -0.71, 0.383),
        (-0.24, -0.805, 0.42),
        (0.117, -0.69, 0.58),
        (0.208, -0.54, 0.972),
        (0.147, -0.384, 1.39),
        (0.072, -0.12, 1.73),
        (0.025, 0.273, 1.91),
        (0, 0.71, 1.96),
        (0, 1.1, 1.91),
    ]
]
radii = [
    0.023,
    0.156,
    0.252,
    0.29,
    0.303,
    0.317,
    0.333,
    0.337,
    0.342,
    0.367,
    0.381,
    0.407,
    0.427,
    0.45,
    0.435,
]
root = line[7]
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones
for b in list(bones):
    if b.name != "Root":
        bones.remove(b)
bones["Root"].head = root
bones["Root"].tail = root + Z * 0.108


def joint(n, a, b, parent):
    b0 = bones.new(n)
    b0.head = a
    b0.tail = b
    b0.parent = bones[parent]


def segment(i):
    return "Head" if i >= 13 else "Segment." + str(i)


for i in range(7, 14):
    joint(segment(i), line[i], line[i + 1], segment(i - 1) if i > 7 else "Root")
for i in reversed(range(7)):
    joint(segment(i), line[i + 1], line[i], segment(i + 1) if i < 6 else "Root")


def tangent(t):
    return (smooth(line, t + 0.001) - smooth(line, t - 0.001)).normalized()


# Parallel transport keeps ornament seams aligned over both bends.
frames = []
axis = Z
for j in range(1401):
    d = tangent(j / 100)
    side = d.cross(axis).normalized()
    axis = side.cross(d)
    frames.append((axis, side))


def normal(t, a):
    x, y = frames[round(t * 100)]
    return x * cos(a) + y * sin(a)


nose = smooth(line, 13.72)
aim = tangent(13.72)
for j in range(22):
    n = normal(13.72, tau * j / 22)
    base = nose + n * 0.367
    joint(f"Fang.{j}", base, base + aim * 0.139, "Head")
joint("Heart", nose - aim * 0.38, nose - aim * 0.32, "Head")
bpy.ops.object.mode_set(mode="OBJECT")


def weight(t):
    u = min(13, max(0, t - 0.5))
    i = int(u)
    return mix(segment(i), segment(i + 1), u - i) if i < 13 else group("Head")


def shell(t, a, relief):
    r = smooth(radii, t)
    scale = (
        1
        + 0.024 * sin(11 * a + t * 2)
        + 0.012 * cos(23 * a - t * 11)
        + 0.009 * sin(6 * a + t * 14)
    )
    return smooth(line, t) + normal(t, a) * r * (scale + relief)


def plate(i):
    lo = i * 0.5

    def at(u, v):
        t = lo + 0.5 * u
        a = tau * v
        f = smooth([-0.078, 0.043, 0.049, 0.013, -0.028, -0.054, -0.089], 6 * u)
        return (
            shell(t, a, f),
            weight(t),
            (
                0.402 + 0.069 * cos(a * 5 + 0.87 * i),
                0.51 + 0.135 * u + 0.041 * sin(a * 7),
            ),
        )

    grid(10, 76, at, front)


for i in range(27):
    plate(i)
for i in range(2, 27):
    count = min(16, 4 + i)
    for j in range(count):
        a = tau * (j + 0.453 * i + rng.uniform(-0.08, 0.08)) / count
        t = i * 0.5 + rng.uniform(0.198, 0.286)
        r = rng.uniform(0.062, 0.153)

        def pit(u, v):
            k = smooth([0.01, 0.44, 0.62, 0.72, 0.91, 1.16], 5 * u)
            f = smooth([0.041, 0.038, 0.091, 0.121, 0.084, -0.062], 5 * u)
            h = tau * v
            q = t + k * r * sin(h)
            ang = a + k * r * cos(h) * 1.22
            return (
                shell(q, ang, f + 0.01 * sin(h * 4)),
                weight(q),
                (0.363 + 0.044 * cos(h), 0.618 + 0.062 * sin(h)),
            )

        start = len(indices)
        grid(5, 11, pit, back, True)
        color = rng.choice([heat, dusk, coal, coal, coal])
        for m in (color, coal, ash):
            if m not in materials:
                materials.append(m)
        for k in range(33):
            indices[start + k] = materials.index([color, coal, ash][k // 11])
        if rng.random() < 0.41:
            n = normal(t, a)
            c = shell(t, a, 0.038)
            tube(
                lambda u: c
                + n * (0.076 * u - 0.028 * u * u)
                - tangent(t) * 0.129 * u * u,
                lambda u: 0.029 * (1 - u) + 0.002,
                weight(t),
                rock,
                5,
                6,
            )


# Open funnel with concentric luminous channels and radial enamel.
def throat(u, v):
    a = tau * v
    r = smooth([0.448, 0.439, 0.397, 0.343, 0.29, 0.194, 0.024], u * 6)
    d = smooth([-0.098, 0.017, 0.057, 0.041, -0.126, -0.302, -0.415], u * 6)
    p = nose + aim * d + normal(13.72, a) * r * (1 + 0.027 * sin(22 * a + u * 4))
    return p, group("Head"), (0.77 + 0.117 * cos(a), 0.788 + 0.111 * sin(a))


grid(26, 132, throat, front)
for i in range(9):
    r = 0.279 - i * 0.023
    d = -0.112 - i * 0.032
    tube(
        lambda u: nose + aim * d + normal(13.72, tau * u) * r,
        0.017,
        group("Head"),
        (ash, dusk, heat)[i // 3],
        72,
        7,
    )
oval(nose - aim * 0.369, X * 0.136, Y * 0.085, Z * 0.136, flame, group("Heart"), 28, 18)
for j in range(22):
    n = normal(13.72, tau * j / 22)
    a = n.cross(aim)
    w = group(f"Fang.{j}")
    base = nose + n * 0.367
    length = rng.uniform(0.119, 0.189)
    oval(base + aim * 0.024, a * 0.055, n * 0.063, aim * 0.071, gum, w)
    toothline = (
        lambda u: base
        + aim * (0.04 + length * (1.6 * u - 0.93 * u * u))
        - n * length * u * u
        + a * 0.014 * sin(pi * u)
    )
    tube(toothline, lambda u: 0.035 * (1 - u) ** 1.3 + 0.001, w, tooth, 12, 8)
    tube(
        lambda u: base - n * 0.11 * u + aim * (0.021 - 0.223 * u),
        0.012,
        group("Head"),
        ash,
        8,
        6,
    )
    if n.z < -0.25 and j % 2:
        tube(
            lambda u: base
            + n * 0.028
            + aim * 0.134 * u
            - Z * (0.224 * u * u)
            + a * 0.027 * sin(u * 6),
            lambda u: 0.017 * (1 - u) + 0.001,
            w,
            gum,
            14,
            6,
        )
    if j % 2 == 0:
        inner = nose + n * 0.29 - aim * 0.082
        tube(
            lambda u: inner + aim * 0.11 * u - n * 0.081 * u * u + a * 0.035 * u,
            lambda u: 0.024 * (1 - u) + 0.001,
            group("Head"),
            tooth,
            9,
            6,
        )
# Flatten only the contact patch on the underside of the coil.
for p in verts:
    if p.z < 0.082:
        p.z = 0.00015 + 0.08185 * max(0, (p.z - 0.031) / 0.051) ** 1.45
mesh = bpy.data.meshes.new("Perforated mantle")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Cinder Sieve Worm · Cinderward", mesh)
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
actor.modifiers.new("Furnace", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=108, Move=44, Attack=86, Hit=22, Victory=84, Yield=64)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    move = name == "Move"
    spring = beat("Attack", 0.275, 42 / 86, 0.53, 0.86)
    load = beat("Attack", 0, 0.269, 0.29, 0.44)
    bite = beat("Attack", 0.4, 0.51, 0.57, 0.75)
    recoil = beat("Hit", 0, 0.21, 0.26, 0.98)
    lie = beat("Yield", 0.05, 0.85)
    call = beat("Victory", 0.04, 0.23, 0.61, 0.95)
    sway = 0.032 * sin(p) + (0.071 * sin(p * 2) if move else 0)
    key("Root")
    for i in range(7):
        key(
            segment(i),
            Q(Z, (0.044 if move else 0.009) * sin(p + i * 0.78) - 0.026 * spring),
        )
    for i, angle in enumerate([0, 0.411, 0.313, 0.142, -0.114, -0.32, -0.291], 7):
        bow = (
            angle * (0.955 * spring - 0.54 * load - 0.39 * recoil)
            + lie * [0, 0.34, 0.39, 0.18, -0.24, -0.359, -0.22][i - 7]
        )
        key(
            segment(i),
            Q(Z, sway + 0.135 * lie + 0.039 * call * sin(2 * p + i * 0.78))
            @ Q(X, bow + (0.021 * sin(p + i * 0.48) + 0.082 * call if i > 7 else 0)),
        )
    for j in range(22):
        n = normal(13.72, tau * j / 22)
        key(
            f"Fang.{j}",
            Q(
                aim.cross(n),
                0.084 * sin(p * 2 + j * 0.68)
                - load * 0.435
                + 0.46 * spring
                - 0.81 * bite
                + call * 0.53
                - 0.64 * lie,
            ),
        )
    key(
        "Heart",
        Q(),
        aim * (0.024 * sin(2 * p) + 0.152 * spring + 0.097 * call - 0.19 * lie),
    )


bake(rig, tuple(counts.values()), pose)
