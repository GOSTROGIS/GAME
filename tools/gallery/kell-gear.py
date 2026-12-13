"""Fit Kell Oren's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/kell-gear.py -- /path/to/reviewed/kell-oren.glb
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
    == "cast/kell_oren"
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


straw = material("Sunlit straw", (0.551, 0.321, 0.107))
reed = material("Dried oats", (0.268, 0.139, 0.044))
wheat = material("Chaff", (0.809, 0.571, 0.248))
spruce = material("Fir green", (0.014, 0.085, 0.061))
mint = material("Field mint", (0.096, 0.259, 0.141))
oxblood = material("Madder red", (0.139, 0.016, 0.018))
bronze = material("Cast bronze", (0.194, 0.09, 0.023), 0.61, 0.39)
sage = material("Oxidised bronze", (0.028, 0.083, 0.061), 0.43, 0.51)


# The gilded sheaf repeats on the armour as an embossed maker's mark.
# Milliners use a spray of the real ears tucked behind the harvest band.
def ear(a, b, across, ceremonial=False):
    stem = (b - a).normalized()
    normal = stem.cross(across).normalized()
    span = (b - a).length
    mat = gold if ceremonial else wheat
    bar(a, b, 0.0018, mat)
    for j in range(10):
        side = 1 if j % 2 else -1
        c = a.lerp(b, 0.294 + 0.067 * j)
        axis = (stem * 0.814 + side * across * 0.581).normalized()
        wide = axis.cross(normal).normalized()

        def kernel(u, v):
            return (
                c
                + axis * span * 0.198 * v
                + 0.0046
                * sin(pi * v) ** 0.69
                * (wide * cos(tau * u) + normal * sin(tau * u))
            )

        p.grid(kernel, 7, 6, mat)
        bar(c + axis * span * 0.167, c + axis * span * 0.328, 0.00075, mat)


band = V((0.026, -0.015, 1.813))


def cap(u, v):
    a = tau * u
    wide = 0.137 - 0.029 * v - 0.006 * cos(5 * a) * v
    return (
        band
        + roundel(u, wide, wide + 0.013)
        + Z * (0.108 * v + 0.007 * cos(a) + 0.005 * cos(3 * a) * v)
    )


p = Piece("harvest", "Head")


def brim(u, v):
    a = tau * u
    return (
        band
        + roundel(u, 0.125 + 0.115 * v, 0.14 + 0.109 * v)
        + Z
        * (
            0.007 * cos(a)
            + v
            * (
                0.017 * cos(a)
                - 0.028
                + 0.012 * cos(3 * a + 0.881)
                + 0.017 * sin(a) ** 4
            )
        )
    )


# A turned sweatband closes the gap from the broad brim to the curls.
def sweatband(u, v):
    a = tau * u
    drop = 1 - cos(v * pi / 2)
    return (
        band
        + roundel(u, 0.129 - 0.036 * v, 0.147 - 0.039 * v)
        + Z * (0.007 * cos(a) - drop * (0.021 + 0.006 * sin(a) ** 2))
    )


p.grid(sweatband, 68, 9, oxblood)
p.rim(lambda t: sweatband(t, 1), 0.0031, reed, 66)
p.grid(brim, 72, 14, lambda u, v: straw if int(96 * u + 14 * v) % 3 else reed)
for j in range(1, 15):
    p.rim(lambda t: brim(t, j / 14), 0.0031, straw if j % 3 else reed, 80)
for j in range(48):
    line(lambda v: brim(j / 48 + 0.013 * v, v), 0.0016, reed if j % 3 else wheat, n=10)
p.grid(cap, 72, 16, lambda u, v: reed if int(96 * u + 16 * v) % 2 else straw)
p.grid(lambda u, v: cap(u, 1).lerp(band + Z * 0.092, v), 64, 9, straw)
for v in (0.56, 0.661, 0.728, 0.819, 0.917, 1):
    p.rim(lambda u: cap(u, v), 0.0036, reed, 54)


def sash(u, v):
    return (
        cap(u, 0.081 + 0.378 * v)
        + roundel(u, 0.009, 0.009)
        + Z * 0.004 * sin(tau * u * 4 + 4 * v)
    )


p.grid(sash, 68, 8, spruce)
for t in [0, 0.083, 0.931, 1]:
    p.rim(lambda u: sash(u, t), 0.0021, mint, 55)
for j in range(36):
    p.bead(sash(j / 36, 0.546), 0.0028, straw, 6)
for j in range(3):
    a = sash(0.783, 0.316)
    ear(a, a + V((-0.024 - 0.023 * j, 0.094 - 0.034 * j, 0.083 + 0.009 * j)), X)
p.bead(sash(0.783, 0.398), 0.012, gold)
finish()

p = Piece("crown", "Head")


def circlet(u, v):
    a = tau * u
    top = 0.046 + 0.029 * (0.5 + 0.5 * cos(a * 8)) ** 3
    return (
        band
        + roundel(u, 0.132 - 0.011 * v, 0.145 - 0.009 * v)
        + Z * (0.011 * cos(a) - 0.029 + top * v)
    )


p.grid(
    circlet,
    120,
    16,
    lambda u, v: oxblood if v < 0.18 else bronze if v > 0.838 else sage,
)
# A soft felt roll under the bronze edge bears the weight of the ears.
p.grid(
    lambda u, v: circlet(u, 0.074)
    - roundel(u, 0.028 * v, 0.027 * v)
    + Z * 0.006 * sin(v * pi),
    68,
    7,
    oxblood,
)
for t in (0, 0.181, 0.832, 1):
    p.rim(lambda u: circlet(u, t), 0.0034, gold if t in (0, 1) else copper, 120)
for j in range(8):
    u = j / 8
    x = V((cos(tau * u), sin(tau * u), 0))
    n = roundel(u, 1, 1)
    a = circlet(u, 0.147) + n * 0.005
    p.bead(a, 0.0088, copper)
    ear(a, a + Z * 0.076, x, True)
    for s in (-1, 1):
        bar(a, circlet(u + 0.061 * s, 0.912) + n * 0.003, 0.0022, gold)
        p.bead(circlet(u + 0.032 * s, 0.451), 0.0042, gold)
finish()

for side in (-1, 1):
    bone = "Arm." + str(side)
    start, end = (
        rig.data.bones[bone].head_local.copy(),
        rig.data.bones[bone].tail_local.copy(),
    )
    axis = (end - start).normalized()
    out = Y.cross(axis).normalized() * -side
    front = out.cross(axis).normalized() * -side

    # Outside shoulder surface arcs from the front to the back seam.
    def yoke(u, v):
        a = (u - 0.5) * 3.984
        distance = -0.063 + 0.237 * v + 0.024 * sin(10 * pi * u) * v
        radius = 0.038 + 0.071 * sin(pi * min(1, v * 0.902 + 0.084)) ** 0.56 + 0.031 * v
        return start + axis * distance + radius * (out * cos(a) + front * sin(a))

    def lining(edge, mat):
        # Close the opening between deltoid and first tier across the crest.
        def cushion(u, v):
            return edge(u, 0).lerp(start, v) - axis * 0.029 * sin(v * pi)

        p.grid(cushion, 44, 11, mat, False)
        line(
            lambda t: cushion(t, 0.026),
            0.0048,
            straw if mat == spruce else gold,
            axis,
            41,
        )
        for j in range(12):
            p.bead(
                cushion((j + 0.5) / 12, 0.199),
                0.0049,
                reed if mat == spruce else copper,
            )

    p = Piece("sheaf", bone)
    lining(yoke, spruce)
    p.grid(yoke, 42, 22, spruce, False)
    for i in range(27):
        u = i / 26

        def splint(t):
            return yoke(u + 0.011 * sin(12 * t + i), t) + axis * 0.029 * t**3 * (
                0.79 + 0.31 * cos(i * 3)
            )

        line(splint, 0.0066, reed if i % 2 == 0 else straw, Y, 18)
        line(
            lambda t: splint(t)
            + 0.006 * (out * cos((u - 0.5) * 3.984) + front * sin((u - 0.5) * 3.984)),
            0.0011,
            wheat,
            Y,
            17,
        )
    for k in (0.226, 0.66):

        def binding(u, v):
            a = (u - 0.5) * 3.984
            return yoke(u, k + 0.109 * v) + 0.011 * (out * cos(a) + front * sin(a))

        p.grid(binding, 46, 5, spruce, False)
        for t in (0, 1):
            line(lambda u: binding(u, t), 0.0025, mint, axis, 42)
        for j in range(11):
            p.bead(binding((j + 0.5) / 11, 0.5), 0.0034, straw)
    finish()
    p = Piece("granary", bone)
    p.grid(yoke, 48, 21, oxblood, False)
    for j in range(3):

        def lamina(u, v):
            a = (u - 0.5) * 3.984
            return yoke(
                u, 0.021 + j * 0.292 + v * (0.31 + 0.024 * cos(14 * pi * u))
            ) + (0.024 - 0.006 * j + 0.006 * sin(pi * v)) * (
                out * cos(a) + front * sin(a)
            )

        if j == 0:
            lining(lamina, oxblood)
        for t in (0, 1):
            p.grid(
                lambda u, v: lamina(t, u).lerp(yoke(t, j * 0.292 + u * 0.31), v),
                17,
                4,
                bronze,
                False,
            )
        p.grid(lamina, 56, 10, lambda u, v: bronze if int(7 * u) % 2 else sage, False)
        for t in (0, 0.91, 1):
            line(lambda u: lamina(u, t), 0.0032, gold if t == 1 else copper, axis, 56)
        for i in range(8):
            line(lambda t: lamina(i / 7, t), 0.0023, iron, Y, 10)
        for i in range(7):
            u = (i + 0.5) / 7
            p.bead(lamina(u, 0.47), 0.006, gold)
            if j == 1:
                a = (u - 0.5) * 3.984
                normal = out * cos(a) + front * sin(a)
                ear(
                    lamina(u, 0.11) + normal * 0.005,
                    lamina(u, 0.84) + normal * 0.005,
                    front * cos(a) - out * sin(a),
                    True,
                )
    finish()

    bone = "Forearm." + str(side)
    a, b = (
        rig.data.bones[bone].head_local.copy(),
        rig.data.bones[bone].tail_local.copy(),
    )
    axis = (a - b).normalized()
    x = axis.cross(X if side == 1 else Y).normalized()
    y = axis.cross(x)

    def wrist(u, v):
        r = 0.037 + 0.022 * v
        return b.lerp(a, 0.074 + 0.559 * v) + r * (x * cos(u * tau) + y * sin(u * tau))

    p = Piece("haycord", bone)
    p.grid(wrist, 36, 21, spruce)
    for i in range(7):
        line(
            lambda t: wrist(t, (0.827 + i) / 8 + 0.027 * cos(2 * tau * t + i)),
            0.0046,
            reed if i % 2 else straw,
            axis,
            42,
        )
    for j in range(3):
        line(
            lambda t: wrist(j / 3 + 0.024 * cos(tau * 7 * t), t)
            + 0.005 * (x * cos(j * tau / 3) + y * sin(j * tau / 3)),
            0.0034,
            mint,
            axis,
            42,
        )
    for i in range(12):
        p.bead(wrist(i / 12, 0.5), 0.006, bronze)
    finish()
    p = Piece("tally", bone)
    p.grid(wrist, 40, 12, oxblood)
    for edge in (0.08, 0.926):
        p.grid(
            lambda u, v: wrist(u, edge)
            - 0.006 * v * (x * cos(tau * u) + y * sin(tau * u))
            + 0.003 * axis * sin(pi * v),
            42,
            4,
            oxblood,
        )
    for j in range(10):

        def tally(u, v):
            q = (j + 0.039 + 0.922 * u) / 10
            return wrist(q, 0.094 + 0.813 * v) + (0.011 + 0.004 * sin(u * pi)) * (
                x * cos(q * tau) + y * sin(q * tau)
            )

        p.grid(tally, 6, 12, bronze if j % 2 else sage, False)
        for v in (0.093, 0.916):
            p.bead(tally(0.5, v), 0.0039, gold)
        for i in range(4):
            v = 0.316 + i * 0.119
            line(lambda u: tally(0.18 + 0.663 * u, v), 0.0016, gold, axis, 5)
        line(
            lambda t: tally(0.147 + 0.689 * t, 0.254 + 0.483 * t),
            0.0019,
            copper,
            axis,
            6,
        )
    for v in (0.063, 0.93):
        line(
            lambda u: wrist(u, v) + 0.009 * (x * cos(tau * u) + y * sin(tau * u)),
            0.0051,
            gold,
            axis,
            36,
        )
    finish()
bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/kell-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
