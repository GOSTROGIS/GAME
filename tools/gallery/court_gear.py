"""Blender helpers for fitting accessories in a reviewed body's local space."""

from hashlib import sha256
from math import cos, sin, pi, tau
from pathlib import Path
import bpy, sys
from mathutils import Vector as V, Quaternion as Q
from gear_mesh import Piece, material, X, Y, Z, roundel

F = -Y


def actor(expected):
    global digest, rig
    source = Path(sys.argv[sys.argv.index("--") + 1])
    digest = sha256(source.read_bytes()).hexdigest()
    if expected != digest:
        raise ValueError("Refit to the revised skeleton before exporting")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")


def finish(file, mounts=10):
    objects = bpy.context.selected_objects
    assert len(objects) == mounts and len(set(o["item"] for o in objects)) == 6
    bpy.ops.export_scene.gltf(
        filepath=str(Path(__file__).resolve().parents[2] / "site/fight/assets" / file),
        use_selection=True,
        export_extras=True,
        export_animations=False,
    )


def joint(name):
    return rig.data.bones[name].head_local


def section(t, rows):
    i = min(len(rows) - 2, max(0, int(t * (len(rows) - 1))))
    u = t * (len(rows) - 1) - i
    return tuple(a + (b - a) * u for a, b in zip(rows[i], rows[i + 1]))


class Mount(Piece):
    def done(self):
        mount = self.emit(rig)
        mount["fit"] = digest

    def line(self, fn, r, m, n=17, ref=Z):
        def path(u, v):
            tangent = (fn(min(1, v + 0.0001)) - fn(max(0, v - 0.0001))).normalized()
            d = ref.cross(tangent)
            e = (
                d.normalized()
                if d.length > 0.00001
                else tangent.orthogonal().normalized()
            )
            width = r(v) if callable(r) else r
            return fn(v) + width * (e * cos(tau * u) + tangent.cross(e) * sin(tau * u))

        self.grid(path, 6, n, m)

    def bar(self, a, b, r, m):
        self.line(lambda t: a.lerp(b, t), r, m, 2, (b - a).orthogonal())

    def ring(self, c, x, y, r, m, n=24):
        self.line(
            lambda t: c + x * cos(tau * t) + y * sin(tau * t), r, m, n, x.cross(y)
        )

    def gem(self, c, x, y, z, m, n=8):
        def surface(u, v):
            h, r = section(v, [(-1, 0), (-0.12, 1), (0.22, 1), (0.94, 0.64), (1, 0)])
            return c + z * h + r * (x * cos(tau * u) + y * sin(tau * u))

        self.grid(surface, n, 4, m)

    def flare(self, c, x, y, z, m, n=7):
        def surface(u, v):
            r, h = section(v, [(0.01, -1), (1, 0), (0.01, 1)])
            r *= 0.67 + 0.33 * cos(n * tau * u)
            return c + z * h + r * (x * cos(tau * u) + y * sin(tau * u))

        self.grid(surface, n * 2, 2, m)

    def crown(self, c, x, y, height, mat, metal, profile):
        def shape(u, v):
            w, h = profile(u, v)
            return c + (x * sin(tau * u) + y * cos(tau * u)) * w + height * h * Z

        self.grid(shape, 64, 9, mat)
        for v in (0.052, 0.951):
            self.rim(lambda t: shape(t, v), 0.0029, metal, 64)
        return shape

    def sleeve(self, a, b, r, width, t, sign, mat, edge):
        axis = (b - a).normalized()
        x = axis.cross(F).normalized()
        if x.dot(X) * sign < 0:
            x = -x
        y = x.cross(axis)
        if y.dot(F) < 0:
            y = -y
        c = a.lerp(b, t)

        def cuff(u, v):
            k, z = section(
                v,
                [
                    (0.79, -0.49),
                    (1, -0.5),
                    (0.973, -0.31),
                    (0.931, 0.337),
                    (1, 0.5),
                    (0.81, 0.482),
                ],
            )
            return (
                c + axis * (width * z) + k * r * (x * cos(tau * u) + y * sin(tau * u))
            )

        self.grid(cuff, 32, 10, mat)
        for v in (0.225, 0.788):
            self.rim(lambda u: cuff(u, v), 0.0032, edge, 33)
        forward = (x * 0.76 + y * 0.65).normalized()
        across = axis.cross(forward)
        return c + forward * (r * 0.958), across, axis, forward

    def plate(self, c, x, y, z, mat, n=32):
        def geometry(u, v):
            r, h = section(
                v,
                [
                    (0.0001, 1),
                    (0.647, 0.913),
                    (0.904, 0.623),
                    (1, 0.154),
                    (0.996, -0.173),
                    (0.811, -0.159),
                ],
            )
            return c + r * (x * cos(u * tau) + y * sin(u * tau)) + h * z

        self.grid(geometry, n, 10, mat)
        return geometry
