"""Build Bell Warden's swappable pieces in Blender 4.3.2. Run from GAME."""

from math import sin, cos, pi, tau
from pathlib import Path
import bpy
from mathutils import Vector as V

assets = Path(__file__).resolve().parents[2] / "site/fight/assets"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(assets / "bell-warden.glb"))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
body = bpy.data.objects["geometry_0"]
assert len(body.data.vertices) == 15100
bpy.context.view_layer.update()

X, Y, Z = map(V, ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def material(name, color, metallic=0, roughness=0.78):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.metallic = metallic
    mat.roughness = roughness
    mat.use_backface_culling = False
    return mat


gold = material("Rubbed brass", (0.43, 0.241, 0.094), 0.77, 0.37)
bronze = material("Vestry bronze", (0.148, 0.076, 0.032), 0.68, 0.5)
iron = material("Burnt umber", (0.049, 0.024, 0.016), 0.52, 0.48)
garnet = material("Oath glass", (0.46, 0.025, 0.011), 0.13, 0.21)
wrap = material("Woven madder", (0.139, 0.03, 0.016))
teal = material("River wool", (0.017, 0.086, 0.082))
indigo = material("Lining", (0.008, 0.034, 0.042))
moss = material("Alder leaf", (0.068, 0.093, 0.042))
leaf = material("Green fringe", (0.092, 0.128, 0.047))
spruce = material("Dyed felt", (0.033, 0.066, 0.027))
silver = material("River silver", (0.214, 0.244, 0.256), 0.72, 0.29)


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

    def emit(self):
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


bpy.ops.object.select_all(action="DESELECT")
relics = []


def finish(piece):
    relics.append(piece.emit())


def roundel(u, x, y):
    return X * (x * sin(tau * u)) - Y * (y * cos(tau * u))


# A shallow, hammered coronet. The small iron lining seats on the hair.
p = Piece("vigil", "head")


def band(u, v):
    return V(
        (-0.028, -0.143, 0.482 + 0.026 * v + 0.003 * cos(7 * tau * u) * v)
    ) + roundel(u, 0.052 + 0.004 * v, 0.057 + 0.004 * v)


p.grid(band, 84, 6, lambda u, v: bronze if v < 0.22 else gold)
for v in (0, 1):
    p.rim(lambda u: band(u, v), 0.0029, iron if not v else gold, 84)
for i in range(14):
    width = 0.027

    def fin(u, v):
        t = i / 14 + width * (2 * u - 1) * (1 - v * 0.96)
        h = 0.047 if i == 0 else 0.033 if i % 2 == 0 else 0.014
        return band(t, 1) + roundel(t, 0.012, 0.012) * v + Z * (h * v - 0.003)

    p.grid(fin, 6, 6, lambda u, v: gold if u < 0.24 or u > 0.73 else bronze, False)
    p.bead(band(i / 14, 0.5), 0.009 if i % 2 == 0 else 0.005, iron, 12)
    p.bead(
        band(i / 14, 0.5) + roundel(i / 14, 0.004, 0.004),
        0.007 if i % 2 == 0 else 0.003,
        garnet,
        12,
    )
finish(p)

p = Piece("reed", "head")


def hood(u, v):
    a = tau * (0.5 + (u - 0.5) * (0.71 + 0.29 * min(1, max(0, (v - 0.46) * 4))))
    t = max(0, (v - 0.59) / 0.41)
    r = cos(pi * 0.494 * t) * (
        0.07 + 0.028 * (1 - v) ** 2 + 0.003 * sin(10 * a + v * 3)
    )
    return V(
        (
            -0.03 + sin(a) * r,
            -0.131 - cos(a) * r * 1.19 + 0.009 * (1 - v),
            0.378 + 0.166 * v + 0.011 * sin(3 * a) * (1 - v),
        )
    )


p.grid(hood, 60, 36, lambda u, v: indigo if min(u, 1 - u) < 0.03 else teal, False)
for side in (0, 1):
    p.grid(lambda u, v: hood(abs(side - u * 0.012), v) - Y * 0.001, 4, 25, gold, False)
for i in range(13):
    p.bead(hood((i + 0.5) / 13, 0.056), 0.0037, gold)
finish(p)

for side, suffix in [(-1, "R"), (1, "L")]:
    p = Piece("vestry", "upper_arm." + suffix)
    pivot = V((-0.034 + side * 0.114, -0.085 - 0.02 * side, 0.326))
    for i in range(3):

        def cap(u, v):
            a = tau * u
            tilt = (0.058 if not i else 0.91) + v * (1.29 if not i else 0.45)
            r = (0.077 - 0.004 * i) * sin(tilt) * (1 + 0.02 * cos(12 * a))
            return pivot + V(
                (
                    side * (0.009 * i + 0.009 * v) + r * sin(a),
                    -r * 1.1 * cos(a),
                    0.077 * cos(tilt) - 0.03 * i - 0.012 * side * sin(a),
                )
            )

        p.grid(cap, 48, 12, lambda u, v: bronze if v < 0.83 else iron)
        p.rim(lambda u: cap(u, 1), 0.0037, gold, 48)
        p.grid(
            lambda u, v: cap(u, 1) - roundel(u, v * 0.024, v * 0.024) + Z * v * 0.004,
            48,
            3,
            iron,
        )
        if i == 0:
            for j in range(12):

                def rib(u, v):
                    w = (j + 0.5 + (u - 0.5) * 0.055) / 12
                    return cap(w, v * 0.81) + 0.0017 * (Z + roundel(w, 1, 1))

                p.grid(rib, 3, 10, iron, False)
        for j in range(12):
            p.bead(cap(j / 12, 0.72 if not i else 0.55), 0.0046, gold)
    p.bead(pivot + Z * 0.074, 0.012, iron)
    p.bead(pivot + Z * 0.079, 0.009, garnet)
    finish(p)

    # A matched pair. The two forearms have markedly different contours.
    base = V((-0.211, -0.099, 0.058) if side < 0 else (0.109, -0.125, 0.078))
    elbow = V((-0.193, -0.055, 0.15) if side < 0 else (0.099, -0.097, 0.162))
    for item in ("thread", "tide"):
        p = Piece(item, "forearm." + suffix)

        def sleeve(u, v):
            a = tau * u
            r = 0.033 + 0.014 * v + (0.003 if item == "tide" else 0)
            return base.lerp(elbow, v) + V(
                (r * sin(a), -r * 1.02 * cos(a), 0.005 * cos(a))
            )

        for end in (0, 1):
            p.grid(
                lambda u, v: sleeve(u, end)
                - roundel(u, 0.021 * v, 0.021 * v)
                + Z * (1 - 2 * end) * v * 0.008,
                36,
                3,
                iron,
            )
        if item == "thread":
            for j in range(6):

                def fold(u, v):
                    return sleeve(
                        u, (j + v + 0.72 * sin(tau * u + 0.22 * j)) / 6
                    ) + roundel(u, 0.003 * v, 0.003 * v)

                p.grid(fold, 32, 4, wrap)
                p.rim(lambda u: fold(u, 1), 0.0016, iron if j % 3 else gold, 32)
        else:
            p.grid(
                sleeve,
                40,
                10,
                lambda u, v: (
                    indigo if v < 0.2 or v > 0.79 or round(40 * u) % 5 == 0 else silver
                ),
            )
            for v in (0, 1):
                p.rim(lambda u: sleeve(u, v), 0.003, gold)
            for i in range(8):
                p.bead(sleeve(i / 8, 0.5), 0.005, gold)
                for j in (-1, 1):
                    p.grid(
                        lambda x, y: sleeve(
                            (i + 0.5 + (x - 0.5) * 0.76) / 8,
                            0.48 + j * (0.22 * abs(x - 0.5) + 0.068 * y),
                        )
                        + roundel((i + 0.5) / 8, 0.002, 0.002),
                        6,
                        3,
                        bronze,
                        False,
                    )
        finish(p)

p = Piece("alder", "chest")
for i in range(3):

    def stole(u, v):
        a = tau * u
        t = i * 0.34 + v * 0.41
        r = 0.078 + 0.094 * sin(t * 1.5) + 0.006 * sin(19 * a + t)
        return V(
            (
                -0.034 + sin(a) * r,
                -0.082 - cos(a) * (0.073 + 0.056 * sin(t * 1.2)) + 0.005 * sin(a * 15),
                0.414
                - 0.106 * t**1.43
                - 0.036 * cos(a) ** 2 * t
                - 0.011 * cos(13 * a) * v,
            )
        )

    p.grid(stole, 104, 12, [leaf, moss, spruce][i])
    p.rim(lambda u: stole(u, 1), 0.0026, gold if i == 0 else leaf, 104)
    for j in range(13):
        p.bead(stole(j / 13, 0.89), 0.0045, bronze)
finish(p)

if "--" in __import__("sys").argv:
    # Optional Blender review in the Warden's rest pose.
    for item in relics:
        item.matrix_world = body.matrix_world
else:
    bpy.ops.export_scene.gltf(
        filepath=str(assets / "gear.glb"),
        use_selection=True,
        export_extras=True,
        export_animations=False,
    )
