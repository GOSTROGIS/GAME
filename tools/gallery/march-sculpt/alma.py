"""blender -b restored/alma_tern.blend -P alma.py -- submissions/alma_tern/model.glb"""

import bpy, math, random, sys
from mathutils import Matrix, Vector
from math import sin, cos, pi

o = bpy.data.objects["Measured portrait facial musculature"]
m = o.data
assert len(m.vertices) == 31126 and len(m.polygons) > 0
rig = o.find_armature()
pivot = Vector((0.055, 0, 1.58))
right = Vector((0.96, 0.28, 0))
front = Vector((0.28, -0.96, 0))
up = Vector((0, 0, 1))
turn = Matrix.Rotation(0.22, 3, right)
for v in m.vertices:
    p = v.co - pivot
    # Seat the free hand on the belt, easing back toward the elbow.
    if 579 <= v.index < 647 or 29601 <= v.index < 29945:
        t = min(1, max(0, (1.25 - v.co.z) / 0.12))
        v.co.y += 0.116 * t
        v.co.x -= 0.039 * t
    if v.index >= 31013:
        t = max(0, min(1, (v.co.z - 1.43) / 0.09))
        v.co.y = v.co.y * 1.55 - 0.014 * t
        v.co.x = 0.055 + (v.co.x - 0.055) * 1.12
        v.co.z += 0.022 * t
    elif any(g.group == 8 and g.weight > 0.5 for g in v.groups):
        p -= front * max(0, p.dot(front) - 0.059) * min(0.32, max(0, -p.z * 6))
        v.co = pivot + turn @ p
m.update()
# The painted neck is narrow in side view. Give the throat a rounded transition.
m.materials[13] = bpy.data.materials["Tinted finger skin"]


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = 0.68
    return mat


ink = material("Lash charcoal", (0.018, 0.007, 0.005))
skin = material("Lid rose", (0.29, 0.117, 0.073))
white = material("Warm sclera", (0.49, 0.39, 0.31))
iris = material("Hazel", (0.084, 0.045, 0.014))
light = material("Catchlight", (0.96, 0.87, 0.7))
bone = "Head"


def build(name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.vertex_groups.new(name=bone).add(list(range(len(verts))), 1, "REPLACE")
    obj.parent = rig
    obj.modifiers.new("Follow portrait", "ARMATURE").object = rig
    for f in mesh.polygons:
        f.use_smooth = True


def grid(name, fn, n, k, mat):
    vs = [fn(i / n, j / k) for j in range(k + 1) for i in range(n + 1)]
    build(
        name,
        vs,
        [
            (a, a + 1, a + n + 2, a + n + 1)
            for j in range(k)
            for a in range(j * (n + 1), j * (n + 1) + n)
        ],
        mat,
    )


def tube(name, fn, r, mat, n=30):
    frames = []
    for i in range(n + 1):
        u = i / n
        d = (fn(u + 0.0001) - fn(u - 0.0001)).normalized()
        x = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ x
        frames.append((x, x.cross(d)))
        prev = d

    def sweep(u, v):
        x, y = frames[round(u * n)]
        return fn(u) + r(u) * (x * cos(2 * pi * v) + y * sin(2 * pi * v))

    grid(name, sweep, n, 8, mat)


for side, indices in [(-1, (33, 133, 159, 145)), (1, (362, 263, 386, 374))]:
    a, b, h, l = [m.vertices[i].co.copy() for i in indices]
    x = (b - a).normalized()
    normal = x.cross(up).normalized()
    z = normal.cross(x)
    width = (b - a).length

    def eye(t, y):
        return (
            a.lerp(b, t)
            + normal * (0.0003 + 0.004 * sin(pi * t) * (1 - 0.27 * y * y))
            + z * (0.001 * sin(pi * t) + y * 0.00365 * sin(pi * t))
        )

    grid("Cornea", lambda t, v: eye(t, 2 * v - 1), 32, 10, white)
    for radius, depth, mat in [
        (0.0048, 0.00016, ink),
        (0.0041, 0.00029, iris),
        (0.0024, 0.00043, ink),
        (0.0008, 0.00062, light),
    ]:

        def disk(t, v):
            u = (
                0.52
                + (radius * v * cos(2 * pi * t) - (0.0012 if mat == light else 0))
                / width
            )
            y = max(
                -1,
                min(
                    1,
                    (
                        radius * v * sin(2 * pi * t)
                        + (0.0019 if mat == light else 0.0002)
                    )
                    / (0.00365 * sin(pi * u)),
                ),
            )
            return eye(u, y) + normal * depth

        grid(mat.name, disk, 32, 9, mat)
    for sign in [-1, 1]:
        tube(
            "Orbital rim",
            lambda u: eye(u, sign) + z * (sign * 0.00065),
            lambda u: 0.00035 + 0.00098 * sin(pi * u),
            skin,
        )
    tube(
        "Upper lash",
        lambda u: eye(u, 1) + normal * 0.0011,
        lambda u: 0.0002 + 0.00048 * sin(pi * u),
        ink,
    )
import bmesh

bm = bmesh.new()
bm.from_mesh(m)
bmesh.ops.delete(
    bm,
    geom=[
        v
        for v in bm.verts
        if 4671 <= v.index < 28827 or 29401 <= v.index < 29601 or 567 <= v.index < 579
    ],
    context="VERTS",
)
bm.to_mesh(m)
bm.free()
hair = [
    material("Chestnut " + str(i), tuple(x * k for x in (0.035, 0.014, 0.008)))
    for i, k in enumerate((0.38, 0.65, 0.93, 1.5, 2.1))
]
rng = random.Random(316)


def local(x, y, z):
    return pivot + turn @ (right * x + front * y + up * z)


def cap(t, v):
    a = 2 * pi * t
    b = v * (1.62 - 0.75 * cos(a) + 0.09 * cos(3 * a))
    return local(
        0.076 * sin(a) * sin(b), 0.078 * cos(a) * sin(b) - 0.003, 0.093 * cos(b) + 0.011
    )


grid("Swept crown", cap, 64, 24, hair[0])


def bun(t, v):
    a, b = 2 * pi * t, pi * v
    return local(
        0.068 * cos(a) * sin(b) - 0.014,
        0.055 * sin(a) * sin(b) - 0.073,
        0.056 * cos(b) + 0.045,
    )


grid("Pinned knot", bun, 44, 22, hair[1])
for i in range(94):
    t = i / 94
    phase = rng.random() * 6.28

    def lock(u):
        a = t + 0.039 * sin(4 * u + phase) + 0.12 * (1 - u)
        return cap(a, 0.11 + 0.92 * u) + turn @ up * (0.006 * sin(11 * u + phase))

    tube(
        "Swept wave",
        lock,
        lambda u: 0.0004 + 0.007 * sin(pi * u) ** 0.5,
        rng.choice(hair[:4]),
        24,
    )
for i in range(36):
    t = i / 36
    tube(
        "Coil",
        lambda u: bun(t + 0.17 * sin(4 * u + t * 9), u),
        lambda u: 0.002 + 0.007 * sin(pi * u),
        rng.choice(hair),
        24,
    )
for side in [-1, 1]:
    for j in range(6):
        a = rng.uniform(0, 6.28)

        def curl(u):
            return local(
                side * (0.056 + 0.009 * sin(12 * u + a) + 0.005 * j),
                0.043 - 0.036 * u + 0.008 * cos(12 * u + a),
                0.067 - u * (0.069 + 0.009 * j),
            )

        tube(
            "Loose tendril", curl, lambda u: 0.004 * (1 - u) + 0.0004, rng.choice(hair)
        )
for side in [-1, 1]:

    def ear(u):
        a = u * pi * 1.85
        return local(
            side * (0.069 + 0.004 * sin(a)),
            0.021 + 0.009 * cos(a),
            -0.009 + 0.014 * sin(a),
        )

    tube("Helix", ear, lambda u: 0.002 + 0.001 * sin(pi * u), skin)
# Each finger follows its own phalanx around the sloping peel shaft.
for j, joint in enumerate(["Index", "Middle", "Ring", "Little"]):
    bone = joint + ".-1"

    def finger(u):
        a = -2.92 + u * (4.13 - 0.17 * j)
        z = 1.406 - 0.0157 * j - 0.004 * u
        return Vector(
            (
                -0.255 + 0.05 * (z - 1.4) + 0.022 * cos(a),
                -0.254 + 0.06 * (z - 1.4) + 0.022 * sin(a),
                z,
            )
        )

    tube(
        joint,
        finger,
        lambda u: (0.0088 - 0.00048 * j)
        * (1 - 0.23 * u)
        * min(1, math.sqrt(max(0, 12 * (1 - u)))),
        skin,
    )
bone = "Thumb.-1"


def thumb(u):
    a = 3.18 - u * 2.85
    return Vector(
        (
            -0.255 + 0.023 * cos(a),
            -0.254 + 0.023 * sin(a),
            1.382 + 0.035 * sin(u * 2.15),
        )
    )


tube(
    "Opposing thumb",
    thumb,
    lambda u: 0.011 * (1 - 0.25 * u) * min(1, math.sqrt(max(0, 10 * (1 - u)))),
    skin,
)
bone = "Hand.-1"
grid(
    "Thenar pad",
    lambda u, v: Vector(
        (
            -0.282 + 0.016 * cos(2 * pi * u) * sin(pi * v),
            -0.255 + 0.026 * sin(2 * pi * u) * sin(pi * v),
            1.382 + 0.036 * cos(pi * v),
        )
    ),
    24,
    16,
    skin,
)
# Consolidate accessories for a single skinned draw group.
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if (
        obj.type == "MESH"
        and obj.find_armature() == rig
        and obj != o
        and len(obj.vertex_groups) == 1
    ):
        obj.select_set(True)
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.object.join()

if "--" in sys.argv:
    from pathlib import Path

    target = Path(sys.argv[-1]).resolve()
    if target.suffix == ".glb":
        target.parent.mkdir(exist_ok=True, parents=True)
        bpy.ops.export_scene.gltf(filepath=str(target), export_animations=False)
