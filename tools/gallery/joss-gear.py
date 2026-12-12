"""Fit Joss Ell's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/alma-gear.py -- /path/to/reviewed/joss-ell.glb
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
    == "cast/joss_ell"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")

# The cool set follows the curled leads on old bull's-eye glass. The warm
# set repeats the mullions and narrow lancets of a stained-glass window.
lead = material("Blackened lead", (0.033, 0.035, 0.043), 0.59, 0.51)
silver = material("Tinned lead", (0.224, 0.267, 0.295), 0.8, 0.36)
brass = material("Gilded bar", (0.407, 0.183, 0.056), 0.74, 0.38)
cedar = material("Resin leather", (0.143, 0.044, 0.022))
teal = material("Dyed wool", (0.017, 0.108, 0.123))
sapphire = material("Bottle glass", (0.01, 0.074, 0.093), 0.21, 0.19)
aqua = material("Pale glass", (0.067, 0.242, 0.239), 0.19, 0.16)
honey = material("Amber", (0.367, 0.097, 0.014), 0.16, 0.18)
garnet = material("Ruby", (0.152, 0.019, 0.016), 0.19, 0.21)
star = material("Crown glass", (0.598, 0.755, 0.719), 0.31, 0.21)


def finish(piece):
    mount = piece.emit(rig)
    mount["fit"] = digest


def leaded(path, r, mat, n=32, reference=Z):
    # Section normal to a curved open run of came.
    def section(u, v):
        a = path(min(1, u + 0.0001))
        b = path(max(0, u - 0.0001))
        tang = (a - b).normalized()
        side = reference.cross(tang).normalized()
        return path(u) + r * (side * cos(tau * v) + tang.cross(side) * sin(tau * v))

    p.grid(lambda u, v: section(v, u), 6, n, mat)


def lens(center, x, y, outer, glass, metal):
    def disc(u, v):
        a = tau * u
        return center + (x * sin(a) + y * cos(a)) * v + outer * (1 - v * v)

    p.grid(disc, 24, 6, glass)
    leaded(lambda t: disc(t, 1), 0.0031, metal, 28, outer.normalized())
    leaded(lambda t: disc(t, 0.44), 0.00128, star, 21, outer.normalized())


for heavy in (False, True):
    trim = brass if heavy else silver
    base = cedar if heavy else teal
    glass = honey if heavy else aqua
    shade = garnet if heavy else sapphire
    p = Piece("tracery" if heavy else "oculus", "Head")

    def brow(u, v):
        a = tau * u
        h = 0.038 if heavy else 0.031
        return V((-0.053, 0.148, 1.651 + 0.021 * cos(a) + h * v)) + roundel(
            u, 0.093 - 0.004 * v, 0.101 - 0.006 * v
        )

    p.grid(brow, 80, 8, base)
    for v in (0, 1):
        p.rim(lambda u: brow(u, v), 0.0037, trim, 72)
        p.grid(lambda u, t: brow(u, v) - roundel(u, 0.036, 0.041) * t, 64, 2, lead)
    if heavy:
        for j in range(14):

            def point(u, v):
                t = j / 14 + (u - 0.5) * (0.062 - 0.055 * v)
                return (
                    brow(t, 0.4)
                    + roundel(t, 0.004 + v * 0.007, 0.004 + v * 0.007)
                    + Z * v * (0.046 + 0.027 * cos(t * tau) ** 6)
                )

            p.grid(
                point,
                8,
                10,
                lambda u, v: glass if 0.19 < u < 0.78 and v < 0.77 else shade,
                False,
            )
            for e in (0, 1):
                leaded(
                    lambda t: point(e, t),
                    0.0028,
                    brass,
                    9,
                    Y if j % 7 in (0, 1, 6) else X,
                )
            p.bead(point(0.5, 1), 0.0044, brass)
        lens(brow(0, 0.76) - Y * 0.013, 0.019 * X, 0.026 * Z, -0.008 * Y, aqua, brass)
    else:
        for j in range(18):
            p.bead(brow(j / 18, 0.5), 0.0042, silver)
        # Joined round inspection lenses, resting above the eyebrows.
        p.rim(lambda u: brow(u, 0.51), 0.0023, silver, 48)
        for side in (-1, 1):
            a = 0.062 * side
            lens(
                brow(a, 0.57) + roundel(a, 0.004, 0.004),
                V((0.033, 0.014 * side, 0)),
                Z * 0.032,
                roundel(a, 0.012, 0.012),
                aqua,
                lead,
            )
        p.bead(brow(0, 0.61) - Y * 0.002, 0.006, brass)
    finish(p)

    for sign in (-1, 1):
        # The lowered sleeve is narrow and lies under a scarf. The raised
        # sash shoulder has a longer top, reaching forward towards the grip.
        p = Piece("chapel" if heavy else "estuary", f"Arm.{sign}")
        origin = V((-0.191, -0.017, 1.365) if sign < 0 else (0.194, 0.061, 1.402))

        def dome(u, v):
            a = tau * u
            b = 1.612 * v
            radius = (0.116 if sign < 0 else 0.133) * sin(b)
            height = (
                0.119 * cos(b)
                - 0.038 * v
                - 0.035 * sign * sin(a) * v
                + 0.038 * v * max(0, cos(a)) * (sign > 0)
            )
            return (
                origin
                + roundel(u, radius, radius * (1.146 if sign < 0 else 0.92))
                + V((sign * 0.023 * v, -0.018 * v if sign < 0 else 0.003 * v, height))
            )

        p.grid(dome, 80, 18, base)
        # Scarf-side leather return beneath the overlapping lights.
        p.grid(
            lambda u, v: dome(u, 1)
            + V((-sign * 0.024 * v, 0.018 * v, -0.038 * v))
            + roundel(u, -0.031 * v, -0.032 * v),
            64,
            6,
            base,
        )
        p.rim(
            lambda u: dome(u, 1)
            + V((-sign * 0.024, 0.018, -0.038))
            + roundel(u, -0.031, -0.032),
            0.0038,
            lead,
            56,
        )
        courses = 2 if heavy else 3
        width = 10 if heavy else 12
        for row in range(courses):
            for j in range(width):

                def pane(u, v):
                    t = (j + 0.5 * row + 0.955 * (u - 0.5)) / width
                    lo = 0.267 + row * 0.693 / courses
                    if heavy:
                        lo += 0.134 * abs(2 * u - 1) ** 1.4
                    hi = 0.333 + (row + 1) * 0.693 / courses + 0.051 * sin(pi * u)
                    return (
                        dome(t, lo + (hi - lo) * v)
                        + roundel(t, 0.009, 0.009) * (0.5 + 0.69 * v)
                        + Z * 0.003
                    )

                p.grid(pane, 6, 6, shade if (j + row) % 3 else glass, False)
                leaded(lambda t: pane(t, 1), 0.003, trim, 9)
                if heavy:
                    leaded(lambda t: pane(t, 0), 0.0028, brass, 10)
                    leaded(
                        lambda t: pane(0.5, t),
                        0.0025,
                        lead,
                        6,
                        roundel(j / width, 1, 1),
                    )
                else:
                    p.bead(pane(0.5, 0.837), 0.0033, brass)
        if heavy:
            # Brass studs in the lower stained glass course.
            for number in range(width):
                t = (number + 0.5) / width
                p.bead(dome(t, 0.858) + roundel(t, 0.014, 0.014), 0.0053, brass)
        p.rim(lambda u: dome(u, 0.243), 0.0044, trim, 48)
        p.grid(lambda u, v: dome(u, 1) - roundel(u, 0.064, 0.064) * v, 64, 2, lead)
        finish(p)

        p = Piece("rosette" if heavy else "ripple", f"Forearm.{sign}")
        if sign < 0:
            wrist = V((-0.302, 0.015, 0.855))
            elbow = V((-0.28, 0.04, 0.975))
            start = (0.061, 0.106)
            end = (0.086, 0.12)
            up = Y
        else:
            wrist = V((0.316, -0.181, 1.323))
            elbow = V((0.292, -0.08, 1.346))
            start = (0.068, 0.073)
            end = (0.096, 0.104)
            up = Z
        across = X

        def radial(u, v=0):
            a = tau * u
            return across * cos(a) * (start[0] + (end[0] - start[0]) * v) + up * sin(
                a
            ) * (start[1] + (end[1] - start[1]) * v)

        def cuff(u, v):
            return wrist.lerp(elbow, v) + radial(u, v)

        p.grid(cuff, 64, 12, base)
        for edge in (0, 1):
            p.grid(lambda u, v: cuff(u, edge) - radial(u, edge) * v * 0.47, 64, 2, lead)
            p.rim(lambda u: cuff(u, edge), 0.0041, trim, 56)
        if heavy:
            for j in range(10):

                def diamond(u, v):
                    t = (j + 0.466 * (2 * u - 1) * (1 - abs(2 * v - 1))) / 10
                    return cuff(t, 0.05 + 0.9 * v) + radial(t, v).normalized() * (
                        0.004 + 0.004 * sin(pi * v) * sin(pi * u)
                    )

                p.grid(diamond, 6, 8, glass if j % 3 else shade, False)
                for endpt in (0, 1):
                    leaded(
                        lambda t: diamond(endpt, t),
                        0.0028,
                        brass,
                        10,
                        radial(j / 10).normalized(),
                    )
                p.bead(diamond(0.5, 0.5), 0.0052, brass)
        else:
            for j in range(4):

                def wave(u, v):
                    t = (j + v + 0.266 * sin(tau * u * 4) * sin(pi * (j + v) / 4)) / 4
                    return cuff(u, t) + radial(u, t).normalized() * (0.003 + 0.002 * v)

                p.grid(wave, 64, 5, shade if j % 2 else glass)
                p.rim(lambda u: wave(u, 1), 0.0024, silver, 64)
        finish(p)

bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/joss-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
