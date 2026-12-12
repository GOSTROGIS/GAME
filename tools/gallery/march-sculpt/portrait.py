"""Skinned portrait surfaces for the studio's 468-point face topology."""

import bpy
from math import sin, cos, pi
from mathutils import Vector
from types import SimpleNamespace


def material(name, rgb):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness = 0.68
    return mat


def portrait(rig):
    up = Vector((0, 0, 1))
    brush = SimpleNamespace(bone="Head")
    ink = material("Lash charcoal", (0.018, 0.007, 0.005))
    skin = material("Lid rose", (0.29, 0.117, 0.073))
    white = material("Warm sclera", (0.49, 0.39, 0.31))
    iris = material("Hazel", (0.084, 0.045, 0.014))
    light = material("Catchlight", (0.96, 0.87, 0.7))

    def build(name, verts, faces, mat):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(mat)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.vertex_groups.new(name=brush.bone).add(
            list(range(len(verts))), 1, "REPLACE"
        )
        obj.parent = rig
        obj.modifiers.new("Follow portrait", "ARMATURE").object = rig
        for f in mesh.polygons:
            f.use_smooth = True
        return obj

    def grid(name, fn, n, k, mat):
        vs = [fn(i / n, j / k) for j in range(k + 1) for i in range(n + 1)]
        return build(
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
            x = (
                d.orthogonal().normalized()
                if not i
                else prev.rotation_difference(d) @ x
            )
            frames.append((x, x.cross(d)))
            prev = d

        def sweep(u, v):
            x, y = frames[round(u * n)]
            return fn(u) + r(u) * (x * cos(2 * pi * v) + y * sin(2 * pi * v))

        grid(name, sweep, n, 8, mat)

    def eyes(m, offset=0, gaze=0.52, opening=0.00365):
        for side, indices in [(-1, (33, 133, 159, 145)), (1, (362, 263, 386, 374))]:
            a, b, h, l = [m.vertices[offset + i].co.copy() for i in indices]
            x = (b - a).normalized()
            normal = x.cross(up).normalized()
            z = normal.cross(x)
            width = (b - a).length

            def eye(t, y):
                return (
                    a.lerp(b, t)
                    + normal * (0.0003 + 0.004 * sin(pi * t) * (1 - 0.27 * y * y))
                    + z * (0.001 * sin(pi * t) + y * opening * sin(pi * t))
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
                        gaze
                        + (
                            radius * v * cos(2 * pi * t)
                            - (0.0012 if mat == light else 0)
                        )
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
                            / (opening * sin(pi * u)),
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

    brush.grid, brush.tube, brush.eyes, brush.skin = grid, tube, eyes, skin
    return brush


def finish(o, rig, target):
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

    if target and target.suffix == ".glb":
        target.parent.mkdir(exist_ok=True, parents=True)
        bpy.ops.export_scene.gltf(filepath=str(target), export_animations=False)
