"""The Hollow March travelling regalia. Blender 4.3, no input file.
-P tools/gallery/road-gear.py -- site/fight/assets/road-gear.glb

Pin origin is the clothing surface. The stem runs back through that surface.
One unit equals one socket radius. Forward is -Y, which exports as glTF +Z.
"""

from pathlib import Path
from types import SimpleNamespace
import sys
from math import cos, sin, tau, pi, sqrt
import bpy

sys.path.insert(0, str(Path(__file__).parent))
from gear_mesh import Piece, material, X, Y, Z, V

bpy.ops.wm.read_factory_settings(use_empty=True)
F = -Y
gold = material("Polished brass", (0.76, 0.417, 0.126), 0.67, 0.31)
metal = material("Antique bronze", (0.256, 0.098, 0.034), 0.68, 0.42)
iron = material("Blued steel", (0.056, 0.083, 0.107), 0.6, 0.51)
ivory = material("Pearl", (0.71, 0.593, 0.376), 0.12, 0.33)
dye = material("March enamel", (0.023, 0.236, 0.28), 0.16, 0.3)
felt = material("March velvet", (0.018, 0.108, 0.121), 0.0, 0.77)
red = material("Red glass", (0.51, 0.029, 0.022), 0.22, 0.21)


def oval(t, x, z):
    return x * cos(t * tau) * X + z * sin(t * tau) * Z


def line(fn, r, m, n=18):
    def point(t, v):
        tang = (fn(min(t + 0.00001, 1)) - fn(max(t - 0.00001, 0))).normalized()
        side = tang.cross(F)
        if side.length < 0.001:
            side = X.copy()
        side.normalize()
        return fn(t) + r * (side * cos(v * tau) + side.cross(tang) * sin(v * tau))

    p.grid(lambda u, v: point(v, u), 6, n, m)


def facet(c, r, d, m, n=12):
    p.grid(
        lambda u, v: c + oval(u, r, r) * sin(v * pi * 0.5) + F * d * cos(v * pi * 0.5),
        n,
        4,
        m,
    )


def trim(c, w, h, r, m):
    line(lambda t: c + oval(t, w, h), r, m, 28)


def pin():
    # Small stem and flared leather foot. Only the stem enters the garment.
    p.grid(
        lambda u, v: F * (-0.18 + 0.48 * v)
        + oval(u, 0.118 + 0.152 * v * v, 0.118 + 0.152 * v * v),
        16,
        5,
        metal,
    )
    facet(F * 0.20, 0.326, 0.12, iron)
    trim(F * 0.25, 0.305, 0.305, 0.038, gold)


def finish():
    o = p.emit(
        SimpleNamespace(data=SimpleNamespace(bones={"head", "shoulders", "wrists"}))
    )
    o["slot"] = p.bone
    del o["bone"]


# Split plumes cut from dyed vellum. Bright spines catch the light in profile.
p = Piece("plumes", "head")
pin()
for j, angle in enumerate([-0.61, 0.61, -0.32, 0.32, 0]):
    up = Z * cos(angle) + X * sin(angle)
    across = X * cos(angle) - Z * sin(angle)
    h = 1.02 + 0.14 * j

    def vane(u, v):
        w = (2 * u - 1) * sin(v * pi) ** 0.63 * (0.245 + 0.033 * cos(16 * v * pi))
        return (
            F * (0.24 + 0.046 * j + 0.19 * v + 0.082 * (1 - abs(2 * u - 1)))
            + up * (v * h - 0.23)
            + across * (w + 0.158 * v * v)
        )

    p.grid(
        vane,
        10,
        24,
        lambda u, v: gold if v > 0.85 else (dye if u >= 0.5 else felt),
        False,
    )
    line(lambda t: vane(0.5, t) + F * 0.012, 0.021, ivory, 22)
    for d in (-1, 1):
        for v in [0.33, 0.49, 0.65]:
            line(
                lambda t: vane(0.5 + 0.43 * d * t, v + 0.101 * t) + F * 0.008,
                0.011,
                gold,
                6,
            )
facet(F * 0.57, 0.335, 0.09, metal)
trim(F * 0.593, 0.314, 0.314, 0.035, gold)
facet(F * 0.665, 0.154, 0.102, red)
finish()

p = Piece("daywheel", "head")
pin()
for i in range(12):
    d = oval(i / 12, 1, 1)
    w = oval(i / 12 + 0.25, 1, 1)

    def ray(u, v):
        return (
            F * (0.274 + 0.078 * (1 - abs(u * 2 - 1)))
            + Z * 0.196
            + d * (0.47 + v * (0.63 if i % 2 else 0.416))
            + w * (u - 0.5) * (0.226 - 0.219 * v)
        )

    p.grid(ray, 4, 4, lambda u, v: gold if u > 0.45 else metal, False)
    p.bead(ray(0.5, 1), 0.047, ivory, 7)
c = F * 0.35 + Z * 0.196
facet(c, 0.634, 0.16, metal, 24)
trim(c, 0.616, 0.616, 0.049, gold)
facet(c + F * 0.077, 0.527, 0.115, felt, 20)
trim(c + F * 0.154, 0.389, 0.389, 0.028, gold)
for j in range(10):
    p.bead(c + F * 0.15 + oval(j / 10, 0.475, 0.475), 0.048, ivory, 7)
facet(c + F * 0.172, 0.29, 0.19, dye, 16)
trim(c + F * 0.21, 0.273, 0.273, 0.027, gold)
p.bead(c + F * 0.35, 0.109, ivory)
finish()

# Folded swallowtail tabs beneath a pearl moth.
p = Piece("silkmoth", "shoulders")
pin()
for j in (-1, 1):

    def tab(u, v):
        return (
            X * (j * (0.136 + v * 0.231) + 0.374 * (u - 0.5))
            - Z * v * (1.1 + 0.289 * abs(u - 0.5))
            + F * (0.21 + 0.05 * cos(u * tau) + 0.198 * v)
        )

    p.grid(
        tab,
        10,
        8,
        lambda u, v: gold if u < 0.09 or u > 0.87 or v > 0.84 else felt,
        False,
    )
    for k in (0, 1):
        d = V((j, 0, 0.69 if k else -0.34)).normalized()
        w = V((-d.z, 0, d.x))

        def wing(u, v):
            return (
                F * (0.369 + 0.18 * v + 0.081 * sin(pi * u))
                + d * v * (1.078 if k else 0.837)
                + w * (u - 0.5) * 0.624 * sin(0.99 * pi * v) ** 0.6
            )

        p.grid(wing, 10, 14, lambda u, v: dye if k else felt, False)
        for a in (0, 0.48, 1):
            line(lambda t: wing(a, t), 0.023, gold, 14)
        p.bead(wing(0.5, 0.73), 0.083, ivory)
line(lambda t: F * 0.503 + Z * (0.369 - 0.79 * t), 0.083, metal)
p.bead(F * 0.532 + Z * 0.27, 0.128, ivory)
p.bead(F * 0.532, 0.108, red)
finish()

# Riveted scallops of a small parade pauldron.
p = Piece("pavise", "shoulders")
pin()
for i in (2, 1, 0):

    def plate(u, v):
        t = (u - 0.5) * 2
        return (
            X * t * (1.028 - 0.117 * i - 0.141 * v)
            + F * (0.316 + 0.093 * (2 - i) + 0.234 * (1 - t * t) + 0.076 * v)
            + Z
            * (
                0.67
                - 0.414 * i
                - 0.554 * v
                - 0.309 * t * t
                - 0.052 * cos(5 * pi * t) * v
            )
        )

    p.grid(
        plate,
        32,
        7,
        lambda u, v: metal if v > 0.84 else (iron if i % 2 else dye),
        False,
    )
    line(lambda t: plate(t, 1), 0.043, gold, 32)
    for x in (0, 1):
        line(lambda t: plate(x, t), 0.034, metal, 8)
    for j in range(5):
        p.bead(plate((j + 0.5) / 5, 0.67), 0.046, gold, 7)
c = F * 0.79 + Z * 0.34
facet(c, 0.281, 0.117, metal)
trim(c, 0.26, 0.26, 0.037, gold)
facet(c + F * 0.1, 0.149, 0.106, red)
finish()

# Tied wrist seal and faceted watch case.
p = Piece("waxseal", "wrists")
pin()
for j in (-1, 1):

    def loop(u, v):
        return (
            X * j * (0.203 + u * 0.702)
            + Z * (0.27 * sin(pi * u) * cos(tau * v) - 0.23 * u)
            + F * (0.325 + 0.152 * sin(tau * v))
        )

    p.grid(lambda u, v: loop(v, u), 12, 10, lambda u, v: dye if u > 0.15 else felt)
    line(lambda t: loop(t, 0.25), 0.028, gold, 10)
c = F * 0.483
facet(c, 0.681, 0.16, red, 16)
trim(c + F * 0.072, 0.593, 0.593, 0.056, metal)
trim(c + F * 0.144, 0.443, 0.443, 0.035, gold)
for j in range(5):
    line(
        lambda t: c
        + F * 0.166
        + oval(j * 0.4, 0.326, 0.326).lerp(oval((j + 1) * 0.4, 0.326, 0.326), t),
        0.036,
        gold,
        3,
    )
finish()

p = Piece("tideclock", "wrists")
pin()
c = F * 0.289
facet(c, 0.944, 0.211, metal, 16)
trim(c + F * 0.095, 0.805, 0.805, 0.083, gold)
facet(c + F * 0.178, 0.717, 0.128, iron, 20)
for j in range(12):
    line(
        lambda t: c
        + F * 0.31
        + oval(j / 12, 0.635, 0.635) * (1 - t * (0.34 if j % 3 == 0 else 0.16)),
        0.034,
        ivory,
        4,
    )
trim(c + F * 0.32, 0.357, 0.357, 0.024, dye)
for j in (1, 5):
    line(lambda t: c + F * 0.374 + oval(j / 12, 0.49, 0.49) * t, 0.041, gold, 4)
p.bead(c + F * 0.39, 0.144, red)
finish()
bpy.ops.export_scene.gltf(
    filepath=str(Path(sys.argv[-1]).resolve()),
    export_extras=True,
    export_animations=False,
)
