"""Mesh builders for fitted Sill Yard accessories. Units are Blender mesh coordinates."""

import bpy
from math import cos, sin, pi, tau
from mathutils import Vector as V

X, Y, Z = map(V, ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def material(name, color, metallic=0, roughness=0.78):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metallic
    mat.roughness = roughness
    mat.use_backface_culling = False
    return mat


# Mesh coordinates stay in the body bind space, before its arena placement.
# The game applies the inverse bind of each attachment's target joint once.
class Piece:
    def __init__(self, item, bone):
        self.item, self.bone = item, bone
        self.points, self.faces, self.paint, self.mats = [], [], [], []

    def grid(self, fn, n, m, mat, wrap=True):
        i = len(self.points)
        width = n if wrap else n + 1
        self.points.extend(fn(u / n, v / m) for v in range(m + 1) for u in range(width))
        for v in range(m):
            for u in range(n):
                a = i + v * width + u
                b = i + v * width + (u + 1) % width
                self.faces.append((a, b, b + width, a + width))
                color = mat(u / n, v / m) if callable(mat) else mat
                if color not in self.mats:
                    self.mats.append(color)
                self.paint.append(self.mats.index(color))

    def bead(self, at, size, mat, n=8):
        self.grid(
            lambda u, v: at
            + size
            * (sin(pi * v) * (cos(tau * u) * X + sin(tau * u) * Y) - cos(pi * v) * Z),
            n,
            5,
            mat,
        )

    def rim(self, fn, r, mat, n=40):
        def edge(u, v):
            p = fn(u)
            tangent = (fn(u + 0.0001) - fn(u - 0.0001)).normalized()
            side = tangent.cross(Z).normalized()
            return p + r * (side * cos(tau * v) + side.cross(tangent) * sin(tau * v))

        self.grid(edge, n, 6, mat)

    def emit(self, rig):
        assert self.bone in rig.data.bones
        name = f"{self.item}-{self.bone}"
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        for mat in self.mats:
            mesh.materials.append(mat)
        for f, m in zip(mesh.polygons, self.paint):
            f.material_index = m
            f.use_smooth = True
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj["item"], obj["bone"] = self.item, self.bone
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
        return obj


def roundel(u, x, y):
    return X * (x * sin(tau * u)) - Y * (y * cos(tau * u))
