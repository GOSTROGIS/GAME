"""Shared bind-space geometry and linkage solvers for harbor and underways actors."""

import bpy, random
from math import sin, cos, pi, tau
from pathlib import Path
from performance import Q, V, X, Y, Z
from measured import paint
from portrait import material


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
    assert isinstance(mat, bpy.types.Material), mat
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


def P(x, d, z):
    return x * R + d * F + z * Z


def uv(x, y):
    return x / 627, 1 - y / 627


def path(points, t):
    return smooth(points, t * (len(points) - 1))


def profile(row, t):
    return [smooth(v, t * (len(row) - 1)) for v in zip(*row)]


def joint(n, a, b, parent):
    bone = bones.new(n)
    bone.head = a
    bone.tail = b
    bone.parent = bones[parent]


flat = set()


def begin(name, angle, seed, region="Gloamharbor"):
    global rig, rng, F, R, front, back, bones
    for seq in [verts, weights, uvs, faces, indices, materials, flat]:
        seq.clear()
    source = Path(bpy.data.filepath)
    assert source.stem == name
    rig = bpy.data.objects["geometry_0"].find_armature()
    for obj in list(bpy.context.scene.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    rng = random.Random(seed)
    F = Q(Z, angle * pi / 180) @ (-Y)
    R = Q(Z, angle * pi / 180) @ X
    front = paint(region, source.parent / "march-concepts" / (name + ".webp"))
    back = paint(
        "Reverse", source.parent / "march-back-paintings" / (name + "-rear.webp")
    )
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = rig.data.edit_bones
    for b in list(bones):
        if b.name != "Root":
            bones.remove(b)


ink = material("Gorge", (0.011, 0.008, 0.007))
charcoal = material("River rock", (0.024, 0.019, 0.018))
seal = material("Soot", (0.014, 0.011, 0.012))
umber = material("Clay", (0.039, 0.022, 0.019))
gloss = material("Gravel", (0.082, 0.069, 0.057))
chestnut = material("Casing", (0.123, 0.084, 0.063))
rust = material("Cinnamon", (0.186, 0.139, 0.106))
mink = material("Mink", (0.286, 0.217, 0.172))
silt = material("Cream", (0.379, 0.276, 0.187))
ivory = material("Quill", (0.541, 0.439, 0.342))
honey = material("Brown iris", (0.194, 0.093, 0.027))
jet = material("Cornea", (0.005, 0.003, 0.002))
shine = material("Reflection", (0.568, 0.497, 0.394))

iron = material("Wet iron", (0.079, 0.066, 0.056))
oxide = material("Pitted rust", (0.163, 0.054, 0.021))
bronze = material("Copper bloom", (0.29, 0.118, 0.033))
gold = material("Worn brass", (0.39, 0.236, 0.094))
sand = material("Quartz", (0.431, 0.364, 0.308))
slate = material("Slate", (0.092, 0.081, 0.076))
for m in [iron, oxide, bronze, gold]:
    m.roughness = 0.418
    m.metallic = 0.412
for m in [jet, shine, honey]:
    m.roughness = 0.126


def root_at(root, head):
    bones["Root"].head = root
    bones["Root"].tail = root + Z * 0.082
    joint("Head", head, head + F * 0.133, "Root")


def sculpt():
    bpy.ops.object.mode_set(mode="OBJECT")


def finish(title):

    mesh = bpy.data.meshes.new(title)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    actor = bpy.data.objects.new(title + " · " + front.name, mesh)
    bpy.context.collection.objects.link(actor)
    for m in materials:
        mesh.materials.append(m)
    for f, i in zip(mesh.polygons, indices):
        f.material_index = i
        f.use_smooth = f.index not in flat
    uv = mesh.uv_layers.new()
    for loop in mesh.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    vg = {b.name: actor.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for i, row in enumerate(weights):
        for n, w in row:
            if w > 0:
                vg[n].add([i], w, "REPLACE")
    actor.parent = rig
    actor.modifiers.new("Bind", "ARMATURE").object = rig


def bead(c, r, w, m):
    oval(c, X * r, Y * r, Z * r, m, w, 6, 3)


def thorn(c, d, r, w, m=rust):
    tube(
        lambda t: c + t * d + Z * r * 0.543 * sin(pi * t),
        lambda t: r * (1 - 0.958 * t),
        w,
        m,
        6,
        6,
    )


def link(c, axis, normal, pitch, i, w):
    a = axis.normalized()
    b = (normal - a * normal.dot(a)).normalized()
    if b.length < 0.15:
        b = a.orthogonal().normalized()
    b = Q(a, (pi / 2) * (i % 2) + 0.067 * sin(i * 12)) @ b

    def arc(t):
        u = cos(t * tau)
        return c + pitch * (a * (0.826 * u - 0.071 * u**3) + b * 0.418 * sin(t * tau))

    tube(
        arc,
        lambda t: pitch * (0.165 + 0.016 * sin(t * 31 + i)),
        w,
        [iron, oxide, iron, chestnut, oxide][i % 5],
        15,
        6,
    )
    for j in range(2):
        bead(
            arc(0.07 + 0.28 * j + 0.11 * sin(i)) + b * pitch * 0.097,
            pitch * 0.093,
            w,
            bronze if j == 1 else iron,
        )


def lash(curve, w, pitch=0.086):
    # Sample by arc length to maintain the same pitch around tight bends.
    table = [curve(i / 100) for i in range(101)]
    dist = [0]
    for a, b in zip(table, table[1:]):
        dist.append(dist[-1] + (b - a).length)
    n = max(2, round(dist[-1] / pitch))
    steps = []
    k = 1
    for i in range(n + 1):
        d = dist[-1] * i / n
        while k < 100 and d > dist[k]:
            k += 1
        steps.append(
            table[k - 1].lerp(
                table[k], (d - dist[k - 1]) / max(0.00001, dist[k] - dist[k - 1])
            )
        )
    side = (steps[1] - steps[0]).orthogonal().normalized()
    for i, (a, b) in enumerate(zip(steps, steps[1:])):
        side = (b - a).cross(side).cross(b - a).normalized()
        link((a + b) * 0.5, b - a, side, dist[-1] / n, i, w)


def solve(a, k, h, origin, target, normal):
    # Bend the joint in its preferred plane. A shoulder may slide along
    # its socket when a planted foot is at the edge of its reach.
    delta = target - origin
    axis = delta.normalized()
    u = k - a
    v = h - k
    extra = axis * (
        max(0, delta.length - u.length - v.length + 0.0001)
        + min(0, delta.length - abs(u.length - v.length) - 0.0001)
    )
    delta -= extra
    d = (u.length_squared - v.length_squared + delta.length_squared) / (
        2 * delta.length
    )
    normal = (normal - axis * normal.dot(axis)).normalized()
    bend = axis * d + normal * max(0, u.length_squared - d * d) ** 0.5
    return u.rotation_difference(bend), v.rotation_difference(delta - bend), extra
