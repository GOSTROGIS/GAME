"""Shoreline Auger. Axial rotation drives the spiral of limestone teeth."""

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
assert len(scan.data.vertices) == 21768
rig = scan.find_armature()
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH":
        bpy.data.objects.remove(obj, do_unlink=True)
rng = random.Random(5321)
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


course = [
    (0, 1.166, 0.427, 0.377),
    (0, 0.978, 0.453, 0.396),
    (0.021, 0.813, 0.479, 0.428),
    (0.067, 0.665, 0.493, 0.448),
    (0.147, 0.527, 0.484, 0.439),
    (0.247, 0.397, 0.464, 0.423),
    (0.346, 0.25, 0.444, 0.412),
    (0.391, 0.077, 0.424, 0.391),
    (0.361, -0.12, 0.407, 0.371),
    (0.29, -0.291, 0.39, 0.36),
    (0.152, -0.427, 0.371, 0.341),
    (-0.021, -0.527, 0.364, 0.328),
    (-0.21, -0.589, 0.361, 0.321),
    (-0.38, -0.696, 0.351, 0.311),
    (-0.53, -0.827, 0.327, 0.298),
    (-0.598, -0.994, 0.307, 0.274),
    (-0.59, -1.156, 0.289, 0.266),
    (-0.48, -1.303, 0.267, 0.239),
    (-0.344, -1.412, 0.246, 0.215),
    (-0.165, -1.476, 0.212, 0.191),
    (0.014, -1.505, 0.203, 0.177),
    (0.208, -1.56, 0.176, 0.146),
    (0.38, -1.61, 0.127, 0.108),
    (0.47, -1.643, 0.119, 0.045),
    (0.491, -1.66, 0.11, 0.001),
]
stations = [P(*row[:3]) for row in course]
end = len(stations) - 1


def seg(i):
    return "Head" if i == 0 else f"Ring.{i}"


for i, c in enumerate(stations):
    joint(seg(i), c, c + Z * 0.119, "Root")
for i in range(24):
    a = P(0, 1.014, 0.22)
    joint(f"Foam.{i}", a, a + Z * 0.059, "Root")
bpy.ops.object.mode_set(mode="OBJECT")
skin = paint("Sandcast", folder / "march-concepts/shoreline_auger.webp")
back = paint("Marl ridges", folder / "march-back-paintings/shoreline_auger-rear.webp")
brick = material("Lip", (0.221, 0.074, 0.054))
claret = material("Folds", (0.087, 0.024, 0.015))
black = material("Gullet", (0.019, 0.006, 0.004))
lime = material("Limestone", (0.585, 0.403, 0.267))
pearl = material("Broken tips", (0.769, 0.568, 0.41))
brown = material("Umber", (0.097, 0.051, 0.023))
sand = material("Gravel", (0.306, 0.162, 0.069))
wet = material("Nacre", (0.292, 0.56, 0.61))
gloss = material("Foam", (0.797, 0.916, 0.966))
for m in (skin, back, wet, brick, gloss):
    m.roughness = 0.326
    if m.use_nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.341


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
            - 0.044 * cos(tau * rib * 1.72)
            + 0.012 * sin(3 * tau * rib)
            + 0.021 * sin(7 * a + 2 * t)
            + 0.012 * cos(13 * a)
        )
        + h
    )
    p = c + dim * (x * cos(a) + z * sin(a))
    p.z = max(0.00032, p.z - 0.074 * ease((0.34 - p.z) / 0.225))
    return p


def wall(u, v):
    t = end * u
    a = tau * v
    if t < 8:
        uv = (
            (152 + 47 * cos(2 * a + t * 0.248) + 17 * sin(2 * t)) / 440,
            1 - (188 + 31 * sin(2 * a) + 22 * cos(2 * t)) / 440,
        )
    else:
        uv = (
            (309 + 49 * cos(3 * a + u) + 19 * sin(1.652 * t)) / 627,
            1 - (243 + 49 * cos(t * 1.56) + 37 * sin(3 * a)) / 627,
        )
    return ring(t, a), wt(t), uv


for t0, t1, m in [(0, 8, skin), (8, end, back)]:
    grid((t1 - t0) * 15, 88, lambda u, v: wall((t0 + u * (t1 - t0)) / end, v), m, True)


# Streaks of darker silt settle along the compressed edge of each ridge.
# Use the same arc and weights as the outer wall, clear of the contact patch.
for j in range(1, int((end - 0.7) * 1.72)):

    def seam(u, v):
        a = tau * v
        width = 0.048 + 0.017 * cos(4 * a + j) + 0.009 * sin(13 * a)
        t = (
            j / 1.72
            - 0.043 * sin(3 * a + j / 1.72)
            - 0.032 * sin(5 * a)
            + (u - 0.5) * width
        )
        return ring(t, a, 0.0037 + 0.0022 * sin(pi * u)), wt(t), (u, v)

    grid(3, 96, seam, brown if j % 3 else claret, True)


# Lined lumen narrows into the first turn. Rings at the lip follow the actual rim.
def throat(u, a):
    p = ring(u * 2.74, a)
    center = frame(u * 2.74)[0]
    k = (0.91 - 0.905 * u) * (0.948 + 0.047 * cos(15 * a) + 0.05 * sin(39 * u + a * 3))
    return center + (p - center) * k


for lo, hi, m in [(0, 0.108, brick), (0.108, 0.356, claret), (0.356, 1, black)]:
    grid(
        14,
        96,
        lambda u, v: (
            throat(lo + u * (hi - lo), tau * v),
            wt(2.74 * (lo + u * (hi - lo))),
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
# Five turns of progressively smaller, recurved limestone wedges.
for i in range(97):
    u = i / 97
    a = tau * (5 * u + 0.197)
    x = X * cos(a) + Z * sin(a)
    tangent = -X * sin(a) + Z * cos(a)
    tip = throat(u * 0.831, a)
    w = wt(u * 0.981)
    length = (
        0.172 - 0.079 * u + (0.057 + 0.009 * cos(a * 6)) * ease((0.216 - u) / 0.052)
    )

    def tooth(s, v):
        l, girth, arc, twist = profile(
            [
                (0, 0.163, 0, 0),
                (0.172, 0.338, 0.016, 0.026),
                (0.644, 0.241, 0.203, 0.342),
                (0.881, 0.145, 0.374, 0.506),
                (1, 0.006, 0.511, 0.775),
            ],
            s,
        )
        b = tau * v
        p = tip + length * (
            F * (l + 0.134)
            + tangent * (girth * cos(b) + twist)
            + x * (0.72 * girth * sin(b) - arc + 0.049)
        )
        return p, w, (v, s)

    grid(9, 8, tooth, lime if i % 4 else pearl)
    tube(lambda t: tooth(t, 0.61)[0], lambda t: 0.007 * (1 - t), w, pearl, 7, 4)
# Salt, sand and shell fragments follow the spiral compression of the skin.
for i in range(1461):
    t0 = r(0.062, end - 1.05)
    a = tau * (t0 * 0.747 + r(-0.074, 0.074))
    p = ring(t0, a)
    if p.z < 0.133:
        continue
    radius = r(0.004, 0.019) * (1.34 if i % 7 == 0 else 1)
    oval(
        p,
        X * radius,
        Y * radius * 0.844,
        Z * radius * 0.782,
        rng.choice([sand, sand, lime, brown, brown, pearl]),
        wt(t0),
        5,
        3,
    )
for i in range(24):
    c = P(0, 1.014, 0.22)
    w = group(f"Foam.{i}")
    rad = 0.034 + 0.032 * (i % 5) / 4
    oval(c, X * rad, Y * rad, Z * rad, wet, w, 12, 8)
    oval(
        c + Z * 0.69 * rad + F * 0.64 * rad,
        X * 0.34 * rad,
        Y * 0.199 * rad,
        Z * 0.179 * rad,
        gloss,
        w,
        9,
        5,
    )
mesh = bpy.data.meshes.new("Salted rings")
mesh.from_pydata(verts, [], faces)
mesh.update()
actor = bpy.data.objects.new("Shoreline Auger · Veil Coast Frontier", mesh)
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
actor.modifiers.new("Limestone teeth", "ARMATURE").object = rig
print(
    "Mesh",
    len(verts),
    len(faces) * 2,
    "bounds",
    [(min(p[i] for p in verts), max(p[i] for p in verts)) for i in range(3)],
)
counts = dict(Idle=98, Move=38, Attack=76, Hit=22, Victory=82, Yield=58)
# In each frame solve the common vertical offset from the skinned
# underside. The limestone spiral and wet bands both enter this solve.
underside = np.array(
    [i for i, p in enumerate(verts) if not weights[i][0][0].startswith("Foam")]
)
tags = [b.name for b in rig.data.bones]
bind = np.array([list(verts[i]) + [1.0] for i in underside])
pairs = [list(weights[i]) + [("Root", 0)] for i in underside]
bone_index = np.array([[tags.index(n) for n, w in pair[:2]] for pair in pairs])
influence = np.array([[w for n, w in pair[:2]] for pair in pairs])


def pose(name, t, p, key, beat):
    f = counts[name] * t

    def act(a, b, c, d):
        return beat("Attack", a / 76, b / 76, c / 76, d / 76)

    wind = act(2, 21, 24, 34)
    burst = act(25, 36, 39, 60)
    sting = beat("Hit", 0, 0.26, 0.39, 1)
    slump = beat("Yield", 0, 0.866)
    signal = beat("Victory", 0.04, 0.293, 0.678, 0.951)
    run = float(name == "Move")
    for i, c in enumerate(stations):
        h = ease(1 - i / 8)
        wave = sin(2 * p - i * 0.726)
        axis = frame(i)[1]
        surge = act(max(3, 25 - i), max(14, 36 - i), max(22, 38 - i), max(38, 63 - i))
        move = P(
            0.032 * sin(p - i * 0.643)
            + 0.121 * run * wave
            + h * (0.124 * sting - 0.24 * slump),
            h * (0.58 * surge - 0.212 * wind - 0.183 * sting - 0.171 * slump),
            h * (0.298 * burst + 0.548 * signal + 0.099 * sting - 0.044 * slump),
        )
        move += axis * (0.095 * run * cos(p - i * 0.683) + 0.019 * wave)
        roll = Q(
            axis,
            h
            * (
                0.086 * sin(p)
                + 0.236 * wave * run
                - 0.318 * wind
                + 1.164 * burst
                + 0.432 * signal
                - 0.531 * sting
            ),
        )
        bend = Q(
            X, h * (-0.366 * burst - 0.067 * wind - 0.572 * signal + 0.241 * slump)
        ) @ Q(Z, 0.138 * slump * h)
        b = rig.pose.bones[seg(i)]
        width = 1 + 0.026 * wave + 0.041 * run * sin(i * 0.65 - p) + 0.063 * wind
        b.scale = (width, 1 - 0.29 * slump + 0.03 * wave, width)
        b.keyframe_insert("scale", frame=round(f))
        key(seg(i), bend @ roll, move)
    # These are rotations about each station in world coordinates.
    planes = []
    for n in tags:
        b = rig.pose.bones[n]
        basis = b.bone.matrix_local
        tr = basis @ b.matrix_basis @ basis.inverted()
        planes.append(tuple(tr[2]))
    surfaces = np.einsum("njk,nk,nj->n", np.array(planes)[bone_index], bind, influence)
    key("Root", Q(), Z * (0.00028 - surfaces.min()))
    for i in range(24):
        u = (f - 3 - i * 0.842) / 11
        shown = name == "Attack" and 0 < u < 1
        phase = i * 0.738 + u * 0.422
        n = f"Foam.{i}"
        b = rig.pose.bones[n]
        swell = 0.023 + sin(pi * u) ** 0.731 if shown else 0.0001
        b.scale = (swell,) * 3
        b.keyframe_insert("scale", frame=round(f))
        travel = P(
            (0.718 - i * 0.019) * cos(phase),
            1.648 + i * 0.024 + 0.284 * sin(phase),
            0.112 + 0.221 * u,
        )
        key(
            n,
            Q(Z, phase) if shown else Q(),
            travel - P(0, 1.014, 0.22) + Z * surfaces.min() if shown else P(0, 0, 0),
        )


bake(rig, tuple(counts.values()), pose)
