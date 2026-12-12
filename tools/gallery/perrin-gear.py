"""Fit Perrin Lark's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/perrin-gear.py -- /path/to/reviewed/perrin-lark.glb
"""

from hashlib import sha256
from math import sqrt, sin, cos, tau, pi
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
    == "cast/perrin_lark"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")

# His blue apron ties inform the cap and tracing cloth. The warm set uses
# incised pale tablets bedded into beaten copper, like his letter samples.
ink = material("Lampblack", (0.013, 0.01, 0.009))
iron = material("Oxidised copper", (0.034, 0.046, 0.047), 0.59, 0.49)
copper = material("Hammered copper", (0.337, 0.116, 0.046), 0.73, 0.41)
gold = material("Polished edge", (0.583, 0.296, 0.079), 0.74, 0.34)
hide = material("Ox blood", (0.126, 0.035, 0.021))
chalk = material("Chalk", (0.612, 0.523, 0.382))
stone = material("Warm limestone", (0.335, 0.258, 0.184), 0.07, 0.79)
slate = material("Shale", (0.113, 0.092, 0.071))
blue = material("Indigo", (0.016, 0.047, 0.133))
sky = material("Woad thread", (0.033, 0.113, 0.243))
navy = material("Blue black", (0.006, 0.016, 0.041))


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


def letter(mark, origin, x, y, r):
    # Draw the letterer's own four punches, including his split R leg.
    glyphs = {
        "L": [(0, 1), (0, 0), (1, 0)],
        "A": [(0, 0), (0.5, 1), (1, 0), (0.81, 0.38), (0.19, 0.38)],
        "R": [
            (0, 0),
            (0, 1),
            (0.78, 1),
            (1, 0.81),
            (0.78, 0.53),
            (0, 0.53),
            (0.33, 0.53),
            (1, 0),
        ],
        "K": [(0, 0), (0, 1), (0, 0.41), (1, 1), (0.32, 0.613), (1, 0)],
    }
    path = [origin + (u - 0.5) * x + (v - 0.5) * y for u, v in glyphs[mark]]
    for a, b in zip(path, path[1:]):
        bar(a, b, r, ink)
    for point in path:
        p.bead(point, r, ink, 6)


def plaque(center, x, y, depth, mat):
    # Chamfered inscription tablet with a recessed foot and bevelled lip.
    def face(u, v):
        a = u * tau
        scale, d = [(0.91, -0.34), (1, 0), (1, 0.58), (0.90, 1), (0, 1)][round(4 * v)]
        k = scale / (abs(sin(a)) ** 7 + abs(cos(a)) ** 7) ** (1 / 7)
        return center + k * (x * sin(a) - y * cos(a)) + depth * d

    p.grid(face, 24, 4, mat)


# Folded cap. A chalk pencil passes through the stitched band at the temple.
p = Piece("chalk", "Head")
origin = V((0, -0.028, 1.778))


def band(u, v):
    a = tau * u
    return (
        origin
        + roundel(u, 0.127 + 0.003 * v, 0.14 + 0.004 * v)
        + Z * (0.047 * v + 0.014 * cos(a) - 0.01 * sin(a))
    )


def cap(u, v):
    a = tau * u
    r = cos(v * pi / 2) * (
        1 + 0.319 * sin(v * pi) + 0.047 * sin(9 * a + 2 * v) * sin(v * pi)
    )
    return (
        origin
        + r * roundel(u, 0.129, 0.143)
        + Z
        * (
            0.038
            + 0.085 * sin(pi * v / 2)
            + 0.014 * cos(a) * (1 - v)
            - 0.031 * sin(a) * r
        )
        - X * 0.046 * v
        + Y * 0.012 * v
    )


p.grid(cap, 72, 18, lambda u, v: blue if int(12 * u) % 3 else sky)
p.grid(band, 64, 6, navy)
p.grid(lambda u, v: band(u, 0.97).lerp(cap(u, 0.06), v), 72, 4, blue)
for v in (0, 0.88, 1):
    p.rim(lambda t: band(t, v), 0.0028, gold if v == 0.88 else sky, 56)
for j in range(12):
    line(lambda t: cap(j / 12, t), 0.00185, navy, roundel(j / 12, 1, 1), 18)
for j in range(38):
    bar(band((j + 0.13) / 38, 0.27), band((j + 0.56) / 38, 0.37), 0.00148, chalk)
p.bead(cap(0, 1), 0.011, gold)
a = band(0.747, 0.5) - X * 0.011
bar(a - Y * 0.079 - Z * 0.025, a + Y * 0.061 + Z * 0.032, 0.0074, chalk)
for i in (-1, 1):
    c = a + Y * i * 0.021 + Z * (0.004 + i * 0.008)
    line(
        lambda t: c - X * (0.009 * sin(t * pi) - 0.006) + Z * (0.013 - 0.026 * t),
        0.004,
        hide,
        Y,
    )
    p.bead(c + 0.014 * Z + 0.005 * X, 0.0046, gold)
finish()

# A battered stone and copper frontlet with a stepped LARK inscription.
p = Piece("epitaph", "Head")


def crown(u, v):
    a = tau * u
    return (
        origin
        + roundel(u, 0.128 - 0.004 * v, 0.141 - 0.004 * v)
        + Z * (0.056 * v + 0.016 * cos(a) - 0.007 + 0.012 * sin(pi * v))
    )


p.grid(crown, 64, 7, hide)


# Fold the leather upper edge back towards the hair and stitch it down.
def backing(u, v):
    return (
        crown(u, 1)
        - v * roundel(u, 0.047, 0.053)
        + Z * (0.007 * sin(v * pi) - 0.018 * v)
    )


p.grid(backing, 64, 7, hide)
for v in (0.18, 0.71):
    p.rim(lambda t: backing(t, v), 0.0021, copper)
for j in range(18):
    bar(backing(j / 18, 0.15), backing(j / 18, 0.71), 0.0017, gold)
for v in (0, 0.11, 0.87, 1):
    p.rim(
        lambda t: crown(t, v),
        0.0048 if v in (0, 1) else 0.0028,
        gold if v in (0.11, 0.87) else copper,
        56,
    )
for j in range(18):
    u = (j - 1.5) / 18
    a = tau * u
    outward = roundel(u, 1, 1)
    tangent = V((cos(a), sin(a), 0))
    h = 0.028 + (0.012 if j in (1, 2) else 0.007 if j in (0, 3) else 0.005 * (j % 2))
    c = crown(u, 0.20) + Z * (h - 0.009)
    plaque(c, 0.024 * tangent, (h + 0.003) * Z, 0.011 * outward, copper)
    plaque(
        c + 0.01 * outward,
        0.021 * tangent,
        h * Z,
        0.009 * outward,
        stone if j < 4 or j % 2 else slate,
    )
    if j < 4:
        letter("LARK"[j], c + 0.02 * outward, 0.023 * tangent, 0.039 * Z, 0.0021)
    else:
        plaque(
            c + 0.018 * outward,
            0.012 * (tangent + Z),
            0.012 * (Z - tangent),
            0.004 * outward,
            iron,
        )
        p.bead(c + 0.024 * outward, 0.0056, gold)
finish()

for sign in (-1, 1):
    # The shoulder caps follow the sleeve head, not the swinging stone.
    for heavy in (False, True):
        p = Piece("pediment" if heavy else "tracing", f"Arm.{sign}")

        def shoulder(u, v, extra=0):
            a = tau * u
            w = (0.103 + 0.014 * v + extra) * sqrt(
                max(0, 1 - (1 - min(1, v * 1.74)) ** 2)
            )
            return V(
                (
                    sign * (0.208 + 0.039 * v),
                    0.003,
                    1.573 - 0.227 * v - 0.02 * sin(a) * v * sign,
                )
            ) + roundel(u, w, w + 0.009 * v)

        p.grid(shoulder, 54, 20, hide if heavy else navy)
        # The upper fastening is visible during Perrin’s overhand lift.
        # Press an eight-point mark into the joint between the four seams.
        p.rim(lambda t: shoulder(t, 0.143, 0.014), 0.004, copper if heavy else sky)
        top = shoulder(0, 0)
        for i in range(8):
            a = i / 8
            line(
                lambda t: shoulder(a, 0.164 * t * t, 0.018),
                0.0029,
                gold if heavy else sky,
                roundel(a + 0.25, 1, 1),
                10,
            )
            p.bead(shoulder(a, 0.139, 0.012), 0.0042, gold)
        plaque(top, 0.028 * X, 0.028 * Y, 0.009 * Z, copper if heavy else navy)
        plaque(
            top + 0.009 * Z,
            0.015 * (X + Y),
            0.015 * (Y - X),
            0.004 * Z,
            stone if heavy else sky,
        )
        p.bead(top + 0.013 * Z, 0.006, gold)
        for j in range(3):

            def fold(u, v):
                t = (
                    0.15
                    + 0.23 * j
                    + 0.39 * v
                    + 0.062 * cos(tau * u * 6) * v * v * (not heavy)
                )
                return shoulder(u, t, 0.015 - 0.005 * j + 0.007 * v)

            p.grid(
                fold, 54, 10, [iron, copper, iron][j] if heavy else [blue, sky, blue][j]
            )
            p.rim(lambda t: fold(t, 1), 0.005, copper if heavy else navy)
            p.rim(lambda t: fold(t, 0.923), 0.002, gold if heavy else chalk, 54)
            for k in range(10):
                u = (k + 0.5 * (j % 2)) / 10
                if sign * sin(tau * u) < -0.404:
                    continue
                if heavy:
                    radial = roundel(u, 1, 1)
                    tangent = V((cos(tau * u), sin(tau * u), 0))
                    slope = (fold(u, 0.236) - fold(u, 0.872)).normalized()
                    normal = tangent.cross(slope).normalized()
                    c = fold(u, 0.59) + radial * 0.002
                    plaque(
                        c,
                        0.038 * tangent,
                        0.027 * slope,
                        0.011 * normal,
                        stone if j != 1 else slate,
                    )
                    for dx in (-1, 1):
                        p.bead(c + 0.012 * normal + dx * 0.029 * tangent, 0.004, gold)
                    if j == 1:
                        bar(
                            c + 0.013 * normal + 0.015 * slope,
                            c + 0.013 * normal - 0.015 * slope,
                            0.0029,
                            gold,
                        )
                else:
                    # V-shaped chalk lines over the folded blue cloth.
                    for dx in (-1, 1):
                        line(
                            lambda t: fold(u + dx * 0.039 * t, 0.819 - 0.503 * t),
                            0.00195,
                            chalk,
                            roundel(u, 1, 1),
                            8,
                        )
                    p.bead(fold(u, 0.81), 0.0052, gold)
        finish()

    # Independently fit the raised tablet wrist and the low mallet wrist.
    elbow = rig.data.bones[f"Forearm.{sign}"].head_local
    wrist = rig.data.bones[f"Hand.{sign}"].head_local
    axis = (elbow - wrist).normalized()
    out = (X - axis * axis.dot(X)).normalized()
    across = axis.cross(out)
    for heavy in (False, True):
        p = Piece("type" if heavy else "rule", f"Forearm.{sign}")

        def radial(u):
            return out * cos(tau * u) + across * sin(tau * u)

        def cuff(u, v):
            r = 0.044 + 0.018 * v + 0.003 * sin(pi * v)
            return wrist + axis * (0.041 + 0.148 * v) + radial(u) * r

        p.grid(cuff, 42, 12, hide if heavy else blue)
        for t in (0, 0.082, 0.897, 1):
            line(lambda u: cuff(u, t), 0.0042, gold if heavy else sky, axis, 37)
        if heavy:
            for j in range(9):
                u = j / 9
                n = radial(u)
                x = axis.cross(n)
                y = (cuff(u, 1) - cuff(u, 0)).normalized()
                c = cuff(u, 0.5)
                plaque(c, x * 0.0185, y * 0.062, n * 0.009, copper)
                plaque(c + n * 0.009, x * 0.0145, y * 0.049, n * 0.004, stone)
                letter("LARK"[j % 4], c + n * 0.014, 0.017 * x, 0.038 * y, 0.0016)
                for i in (-1, 1):
                    p.bead(c + n * 0.013 + i * y * 0.055, 0.0048, gold)
        else:
            for j in range(32):
                u = j / 32
                for side in (0, 1):
                    height = 0.212 if j % 4 == 0 else 0.125 if j % 2 == 0 else 0.068
                    bar(
                        cuff(u, 0.119 + 0.736 * side),
                        cuff(u, 0.119 + 0.736 * side + (1 - 2 * side) * height),
                        0.00167,
                        chalk,
                    )
            for t in (0.412, 0.583):
                line(lambda u: cuff(u, t), 0.0035, navy, axis, 42)
            for j in range(8):
                p.bead(cuff(j / 8, 0.496), 0.0043, gold)
        finish()
bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/perrin-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
