"""Fit Mavis Latch's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/mavis-gear.py -- /path/to/reviewed/mavis-latch.glb
"""

from hashlib import sha256
from math import sin, cos, tau, pi
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).parent))
from gear_mesh import Piece, material, roundel, X, Y, Z

yard = Path(__file__).resolve().parents[2] / "site/fight"
source = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
digest = sha256(source.read_bytes()).hexdigest()
assert (
    json.loads((yard / "march-clips.json").read_text())[digest]["key"]
    == "cast/mavis_latch"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")

iron = material("Oxidised copper", (0.034, 0.046, 0.047), 0.59, 0.49)
copper = material("Hammered copper", (0.337, 0.116, 0.046), 0.73, 0.41)
gold = material("Polished edge", (0.583, 0.296, 0.079), 0.74, 0.34)


def finish():
    mount = p.emit(rig)
    mount["fit"] = digest


def line(path, r, mat, ref=Z, n=10):
    def stroke(u, v):
        tangent = (path(min(1, v + 0.0001)) - path(max(0, v - 0.0001))).normalized()
        side = ref.cross(tangent).normalized()
        return path(v) + r * (cos(tau * u) * side + sin(tau * u) * tangent.cross(side))

    p.grid(stroke, 6, n, mat)


def bar(a, b, r, mat):
    axis = (b - a).normalized()
    line(lambda t: a.lerp(b, t), r, mat, axis.orthogonal(), 2)


claret = material("Port wine", (0.157, 0.017, 0.029))
plum = material("Plum velvet", (0.062, 0.009, 0.017))
red = material("Cochineal", (0.333, 0.034, 0.041))
silk = material("Satin ribbon", (0.624, 0.386, 0.189))
silver = material("Door silver", (0.461, 0.387, 0.319), 0.737, 0.334)
bronze = material("Old bell", (0.163, 0.074, 0.026), 0.477, 0.533)
enamel = material("Turquoise enamel", (0.011, 0.178, 0.149), 0.29, 0.163)
coal = material("Cavities", (0.006, 0.005, 0.007))
oak = material("Fumed oak", (0.092, 0.041, 0.021))
patina = material("Verdigris", (0.024, 0.077, 0.071), 0.531, 0.496)


def disc(center, dx, dy, r, mat):
    line(
        lambda t: center + dx * cos(t * tau) + dy * sin(t * tau),
        r,
        mat,
        dx.cross(dy).normalized(),
        28,
    )


def tablet(center, x, y, z, mat):
    corners = [center + x * i + y * j for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    p.grid(lambda u, v: corners[round(4 * u)] + z * (2 * v - 1), 4, 1, mat)
    for s in (-1, 1):
        p.grid(
            lambda u, v: center + z * s + x * s * (2 * u - 1) + y * (2 * v - 1),
            1,
            1,
            mat,
            False,
        )


def key(center, up, forward, d, mat):
    """A warded key in relief with a pierced quatrefoil bow."""
    across = up.cross(forward)
    for i in range(4):
        a = i * tau / 4
        h = center + (across * cos(a) + up * sin(a)) * d * 0.171
        disc(h, across * d * 0.131, up * d * 0.131, d * 0.044, mat)
    bar(center - up * d * 0.233, center - up * d * 0.844, d * 0.048, mat)
    p.bead(center, d * 0.075, mat)
    for q in (0.354, 0.769):
        h = center - up * q * d
        bar(h - d * 0.077 * across, h + d * 0.077 * across, d * 0.036, mat)
    for q in (0.564, 0.711):
        h = center - up * q * d
        tablet(
            h + across * d * 0.096,
            d * 0.105 * across,
            d * 0.038 * up,
            d * 0.034 * forward,
            mat,
        )


def rosette(center, up, normal, r):
    across = up.cross(normal)
    disc(center, across * r, up * r, 0.0027, gold)
    for j in range(6):
        a = tau * j / 6
        axis = across * cos(a) + up * sin(a)
        wide = normal.cross(axis)

        def petal(u, v):
            b = tau * u
            return (
                center
                + axis * r * (0.167 + 0.741 * v)
                + r * sin(pi * v) * (0.208 * wide * cos(b) + 0.143 * normal * sin(b))
            )

        p.grid(petal, 6, 8, red if j % 2 else claret)
    p.bead(center + normal * 0.002, r * 0.244, gold)


# Troubled hosts still wear the bell captain's badge. The little cap
# tilts left, with gold soutache, a folded rosette and a pair of cords.
base = V((0.068, -0.009, 1.431))
p = Piece("porter", "Head")


def cap(u, v):
    a = tau * u
    r = 0.093 + 0.004 * sin(pi * v) + 0.0015 * cos(12 * a) * sin(pi * v)
    return (
        base
        + roundel(u, r, r + 0.005)
        + Z * (0.085 * v + 0.014 * sin(a) - 0.004 * cos(a))
        - X * v * 0.019
    )


p.grid(lambda u, v: cap(u, 0.035).lerp(base + Z * 0.005, v), 64, 6, plum)
p.grid(cap, 64, 14, lambda u, v: plum if v < 0.17 or v > 0.863 else claret)
for v, r, mat in (
    (0, 0.0036, plum),
    (0.109, 0.0027, silk),
    (0.171, 0.0017, gold),
    (0.873, 0.0018, silk),
    (0.961, 0.0034, red),
):
    p.rim(lambda u: cap(u, v), r, mat, 64)
p.grid(
    lambda u, v: cap(u, 1).lerp(base + Z * 0.093 - X * 0.019, v)
    + Z * 0.007 * sin(pi * v),
    64,
    11,
    plum,
)
for n in range(12):
    for j in range(2):
        line(
            lambda t: cap((n + t) / 12, 0.603 - 0.129 * sin(pi * t) + 0.043 * j),
            0.00147,
            silk,
            n=11,
        )
    p.bead(cap(n / 12, 0.621), 0.0032, gold)
for s in (-1, 1):
    a = cap(s * 0.211, 0.315)
    b = cap(s * 0.046, 0.413)
    for j in range(2):
        line(
            lambda t: a.lerp(b, t)
            + V((s * 0.021, -0.042, -0.034 - 0.009 * j)) * sin(pi * t),
            0.0022,
            gold,
            n=21,
        )
    p.bead(a, 0.006, gold)
rosette(cap(0, 0.511) - Y * 0.009, Z, -Y, 0.035)
key(cap(0.5, 0.671) + Y * 0.003, Z, Y, 0.047, silk)
finish()

# A nested Gothic arch over each of seven small doors. The central
# warded key is fixed above her brow, clear of the movable scarf.
p = Piece("wardkey", "Head")


def circlet(u, v):
    a = tau * u
    return base + roundel(u, 0.091, 0.093) + Z * (0.034 * v - 0.018 + 0.004 * cos(a))


p.grid(lambda u, v: circlet(u, 0.153).lerp(base + Z * 0.003, v), 63, 6, plum)
p.grid(circlet, 63, 6, patina)
for v in (0, 1):
    p.rim(lambda u: circlet(u, v), 0.0036, gold, 63)
for i in range(7):
    a = tau * i / 7
    normal = roundel(i / 7, 1, 1)
    x = Z.cross(normal)
    h = 0.099 if i == 0 else 0.074 if i in (1, 6) else 0.057
    c = circlet(i / 7, 0.63) + normal * 0.004

    def door(u, v):
        r = 2 * u - 1
        return (
            c
            + x * (0.038 * r)
            + Z * v * h * (1 - 0.434 * abs(r) ** 1.31)
            - normal * 0.006 * r * r
        )

    p.grid(door, 14, 7, iron, False)
    for v in (0.847, 1):
        line(lambda t: door(t, v), 0.0031, bronze if v < 1 else gold, normal, 16)
    for s in (-1, 1):
        start = door(0.5 + 0.46 * s, 0)
        bar(start, door(0.5 + 0.46 * s, 1), 0.0033, copper)
        p.bead(start, 0.0058, gold)
        bar(start, door(0.5, 0.721), 0.0017, bronze)
    p.bead(door(0.5, 1), 0.0063, gold)
    if i == 0:
        key(door(0.5, 0.517) + normal * 0.006, Z, normal, 0.068, gold)
    else:
        disc(door(0.5, 0.431) + normal * 0.003, 0.013 * x, 0.019 * Z, 0.0026, gold)
        p.bead(door(0.5, 0.431) + normal * 0.004, 0.012, enamel)
    for j in range(4):
        p.bead(circlet((i + 0.5 * j / 2) / 7, 0.219), 0.0029, copper)
finish()
# Shutters swing at chest height. Both shoulder pieces end above the
# latch plates. The stronger flare at the back lies over the long cape.
for s in (-1, 1):
    name = "Arm." + str(s)
    p = Piece("valance", name)
    root = V((-0.146 if s < 0 else 0.239, 0.006, 1.241))

    def shoulder(u, v):
        a = pi * (u - 0.5)
        r = 0.119 + 0.067 * v
        return root + V(
            (
                s * (r * sin(pi * 0.49 * v + 0.236) * cos(a) - 0.061 * (1 - v)),
                (0.069 + 0.107 * v) * sin(a),
                0.021
                - 0.165 * v**1.42
                - 0.062 * sin(a) ** 2 * (1 - v)
                + 0.023 * sin(3 * a + 0.467) * v,
            )
        )

    def pleat(u, v):
        a = pi * (u - 0.5)
        return (
            shoulder(u, v)
            + V((s * cos(a), sin(a), 0.594 * (1 - v)))
            * (0.012 * sin(23 * a) * v + 0.005 * cos(38 * a) * v + 0.012)
            + Z * (0.011 * cos(13 * a) * v)
        )

    p.grid(pleat, 88, 17, lambda u, v: plum if v > 0.857 else claret, False)
    for v in (0.061, 0.712, 0.801, 0.985):
        line(
            lambda t: pleat(t, v),
            0.0032 if v > 0.976 else 0.00196,
            silk if v > 0.65 else red,
            n=93,
        )
    for j in range(13):
        a = pleat((j + 0.501) / 13, 0.968)
        p.bead(a, 0.0046, gold)
        for k in (-1, 0, 1):
            end = a + V((0.004 * k, -0.004 * k, -0.018 + 0.004 * sin(j)))
            bar(a, end, 0.0016, silk)
            p.bead(end, 0.0021, red)
    rosette(
        pleat(0.162, 0.527) + V((0.005 * s, -0.008, 0.001)),
        Z,
        V((0.441 * s, -0.897, 0)),
        0.031,
    )
    finish()

    # Three sliding courses finished with brass gate bars and pointed
    # arches. Each merlon has two hand-set studs and a silver crosspiece.
    p = Piece("keep", name)
    for j in range(3):

        def course(u, v):
            a = pi * (u - 0.5)
            return shoulder(u, 0.015 + 0.283 * j + 0.369 * v) + V(
                (s * cos(a), sin(a), 0.667)
            ) * ((0.029 - 0.006 * j) + 0.01 * v)

        p.grid(course, 57, 9, iron if j != 1 else patina, False)
        for v in (0, 0.816, 0.988):
            line(
                lambda t: course(t, v),
                0.0041 if v == 0 else 0.0027,
                gold if v > 0.9 else bronze,
                n=51,
            )
        for k in range(13):
            u = (k + 0.5) / 13
            p.bead(course(u, 0.447), 0.0041, gold)

    def wall(u, v):
        a = pi * (u - 0.5)
        n = V((s * cos(a), sin(a), 0))
        return shoulder(u, 0.53) + n * 0.034 + Z * (0.062 * v - 0.026)

    p.grid(wall, 72, 7, patina, False)
    for v in (0, 1):
        line(lambda t: wall(t, v), 0.0044, bronze, n=54)
    for j in range(8):
        a = pi * ((j + 0.5) / 8 - 0.5)
        n = V((s * cos(a), sin(a), 0))
        x = Z.cross(n)
        c = shoulder((j + 0.5) / 8, 0.53) + n * 0.036 + Z * 0.011
        bar(c + Z * 0.046, c - Z * 0.051, 0.0046, copper)
        for k in (-1, 1):
            p.bead(c + Z * 0.041 * k, 0.0053, gold)
        tablet(c + Z * 0.055, 0.017 * x, 0.007 * n, 0.021 * Z, patina)
        p.bead(c + Z * 0.053 + 0.009 * n, 0.0049, gold)
        bar(c + Z * 0.075 - 0.019 * x, c + Z * 0.075 + 0.019 * x, 0.0037, gold)
        if j < 7:

            def arch(t):
                u = (j + 0.5 + t) / 8
                return (
                    wall(u, 0.456 + 0.49 * sin(pi * t))
                    + V((s * cos(pi * (u - 0.5)), sin(pi * (u - 0.5)), 0)) * 0.006
                )

            line(arch, 0.0038, silver, n, 15)
    finish()
# Left and right wrists differ in both pitch and radius. Measure the
# hands at the end of each sleeve rather than using the long forearm
# bones, which reach into the hanging cape.
for s in (-1, 1):
    a, b = (
        (V((-0.292, -0.137, 0.971)), V((-0.238, -0.179, 0.984)))
        if s < 0
        else (V((0.396, -0.134, 0.969)), V((0.352, -0.168, 0.977)))
    )
    axis = (b - a).normalized()
    x = axis.cross(Z).normalized()
    z = x.cross(axis)

    def sleeve(u, v):
        r = 0.043 - 0.012 * v + 0.003 * sin(pi * v)
        return a.lerp(b, v) + r * (z * cos(tau * u) + x * sin(tau * u))

    name = "Forearm." + str(s)
    normal = -x * s
    # Pick the near side of the cuff so the badge is visible front-on.
    if normal.y > 0:
        normal.negate()
    p = Piece("guest", name)
    p.grid(sleeve, 36, 9, claret)
    for i in range(2):

        def ribbon(u, v):
            return sleeve(
                u, 0.068 + v * 0.249 + 0.366 * i + 0.136 * sin(tau * u + 0.914 * i)
            ) + 0.003 * (z * cos(tau * u) + x * sin(tau * u))

        p.grid(ribbon, 36, 6, silk if i else red)
        for v in (0, 1):
            line(lambda t: ribbon(t, v), 0.0018, gold, axis, 36)
    c = a.lerp(b, 0.514) + normal * 0.048
    bar(c - normal * 0.013, c, 0.007, bronze)
    rosette(c, z, normal, 0.023)
    for i in (-1, 1):

        def loose(u, v):
            return (
                c
                + axis * (0.026 * i * v + 0.017 * (u - 0.5))
                + normal * (0.008 * sin(pi * v))
                + z * (-0.068 * v + 0.006 * abs(2 * u - 1) * v)
            )

        p.grid(loose, 8, 9, silk if i < 0 else red, False)
        line(lambda t: loose(0.5, t), 0.0012, gold, normal, 14)
    finish()
    p = Piece("knock", name)
    p.grid(sleeve, 36, 11, patina)
    for v in (0.034, 0.18, 0.862, 0.982):
        line(
            lambda t: sleeve(t, v),
            0.0033,
            gold if v in (0.034, 0.982) else bronze,
            axis,
            41,
        )
    for i in range(10):
        p.bead(sleeve(i / 10, 0.38), 0.0041, gold)
    c = a.lerp(b, 0.526) + normal * 0.046
    bar(c - normal * 0.011, c, 0.007, bronze)
    tablet(c, axis * 0.024, z * 0.031, normal * 0.0048, bronze)
    for i in (-1, 1):
        for j in (-1, 1):
            p.bead(c + axis * 0.017 * i + z * 0.024 * j + normal * 0.004, 0.0038, gold)
    disc(c + normal * 0.007, axis * 0.021, z * 0.026, 0.0036, copper)
    p.bead(c + normal * 0.012 + z * 0.004, 0.012, enamel)
    bar(
        c + normal * 0.017 + z * 0.01 - axis * 0.018,
        c + normal * 0.017 + z * 0.01 + axis * 0.018,
        0.006,
        gold,
    )
    disc(c + normal * 0.021 - z * 0.019, axis * 0.026, z * 0.031, 0.0056, gold)
    p.bead(c + normal * 0.021 - z * 0.049, 0.0088, bronze)
    finish()

bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/mavis-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
