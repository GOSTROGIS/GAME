"""Fit Alma Tern's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/alma-gear.py -- /path/to/reviewed/alma-tern.glb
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
    == "cast/alma_tern"
)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
rig = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")

# The baker's two sets echo her iron peel and hearth. The alternating bonded
# courses on the headband and caps follow the brickwork of the oven arch.
iron = material("Black stove iron", (0.036, 0.03, 0.031), 0.61, 0.48)
copper = material("Red copper", (0.4, 0.115, 0.044), 0.72, 0.42)
brass = material("Brazed edge", (0.59, 0.32, 0.116), 0.76, 0.34)
umber = material("Brown hide", (0.102, 0.032, 0.016))
clay = material("Glazed ochre", (0.27, 0.08, 0.021), 0.09, 0.34)
coal = material("Blue firebrick", (0.03, 0.065, 0.072), 0.26, 0.37)
flax = material("Handspun flax", (0.61, 0.43, 0.235))
dyed = material("Woad linen", (0.024, 0.092, 0.118))
twill = material("Worn folds", (0.047, 0.141, 0.161))


def finish(p):
    piece = p.emit(rig)
    piece["fit"] = digest


def crown(u, v):
    a = tau * u
    center = V((0.050 - 0.006 * v, 0.014, 1.625 + 0.037 * v + 0.014 * cos(a)))
    return center + roundel(u, 0.104 + 0.003 * v, 0.106 + 0.004 * v)


p = Piece("lintel", "Head")
p.grid(crown, 96, 8, iron)
for course in range(2):
    for i in range(12):

        def brick(u, v):
            t = (i + course * 0.5 + (u - 0.5) * 0.93) / 12
            return crown(t, (course + 0.05 + 0.91 * v) / 2) + roundel(t, 0.003, 0.003)

        p.grid(brick, 6, 2, brass if i % 3 == 0 else copper, False)
for end in (0, 1):
    p.rim(lambda u: crown(u, end), 0.004, brass, 60)
    p.grid(lambda u, v: crown(u, end) - v * roundel(u, 0.046, 0.05), 60, 3, umber)
# Keystone and a central enamel lozenge over the forehead
for i in range(3):

    def keystone(u, v):
        a = (u - 0.5) * (0.042 - 0.009 * i) * (1 - abs(2 * v - 1) * 0.94)
        return (
            crown(a, 0.5)
            - (0.006 + 0.004 * i) * Y
            + Z * (v - 0.5) * (0.078 - 0.023 * i)
        )

    p.grid(keystone, 12, 12, [iron, brass, coal][i], False)
finish(p)

p = Piece("prove", "Head")


def cap(u, v):
    a = tau * u
    t = pi * 0.5 * v
    r = (0.113 + (0.035 + 0.007 * cos(16 * a + v)) * sin(pi * v) ** 0.65) * cos(t)
    return (
        crown(u, 0)
        - roundel(u, 0.104, 0.106)
        + roundel(u, r, r * 0.98)
        + V((-0.034 * v, 0.019 * v, 0.124 * sin(t) - 0.014 * cos(a) * v))
    )


p.grid(cap, 128, 24, lambda u, v: twill if round(128 * u) % 8 in (0, 1) else dyed)
for end in (0, 0.14):
    p.rim(lambda u: cap(u, end), 0.004, flax, 96)
for i in range(32):
    p.bead(cap(i / 32, 0.067), 0.0032, flax)
p.grid(lambda u, v: cap(u, 0) - roundel(u, 0.032, 0.044) * v, 64, 2, dyed)
finish(p)

for sign in (-1, 1):
    # Each shoulder has its own slope and forward offset, measured on the GLB.
    base = V((-0.139, 0.011, 1.351) if sign < 0 else (0.289, 0.021, 1.36))
    for heavy in [True, False]:
        p = Piece("kiln" if heavy else "quilt", f"Arm.{sign}")

        def shell(u, v):
            t = 1.52 * v
            a = tau * u
            r = sin(t) * (0.125 if heavy else 0.122)
            return (
                base
                + roundel(u, r * 1.14, r * 0.92)
                + V(
                    (
                        sign * 0.028 * v,
                        -0.022 * v,
                        0.119 * cos(t) - 0.021 * v - 0.017 * sign * sin(a) * v,
                    )
                )
            )

        if heavy:
            for course in range(3):

                def tile(u, v):
                    t = course * 0.31 + 0.39 * v
                    return shell(u, t) + roundel(u, 0.009, 0.009) * (v + 0.03)

                p.grid(
                    tile,
                    80,
                    10,
                    lambda u, v: iron if round(80 * u) % 10 == 0 or v > 0.84 else coal,
                )
                p.rim(lambda u: tile(u, 1), 0.0045, brass, 64)
                p.grid(
                    lambda u, v: tile(u, 1)
                    - roundel(u, 0.042, 0.042) * v
                    - Z * 0.006 * v,
                    64,
                    2,
                    iron,
                )
                for i in range(8):
                    p.bead(tile((i + 0.56) / 8, 0.66), 0.006, copper)
        else:

            def puff(u, v):
                a = tau * u
                wave = abs(sin(5 * a + 5 * v) * sin(5 * a - 5 * v))
                r = 0.008 * wave
                return (
                    shell(u, v)
                    - Z
                    * (
                        0.056 * v * v * (0.5 + sign * 0.5 * sin(a))
                        + 0.008 * v * cos(10 * a)
                    )
                    + (roundel(u, 1, 1) * v + Z * (1 - v)) * r
                )

            p.grid(puff, 100, 20, lambda u, v: umber if v >= 0.8 else clay)
            for direction in (-1, 1):
                for i in range(10):

                    def quilting(u, v):
                        t = v * 0.82
                        a = (i + direction * t / pi + 0.052 * (u - 0.5)) / 10
                        return puff(a, t) + 0.002 * (roundel(a, 1, 1) * t + Z * (1 - t))

                    p.grid(quilting, 2, 16, flax, False)
            for end in (0.84, 1):
                p.rim(lambda u: puff(u, end), 0.0038, flax, 72)
            for i in range(24):
                p.bead(puff((i + 0.5) / 24, 0.923), 0.004, brass)
            p.grid(lambda u, v: puff(u, 1) - roundel(u, 0.041, 0.041) * v, 72, 2, dyed)
        finish(p)

    # Her peel hand is raised and heavily gloved. The other wrist slopes
    # across her apron, down towards the hip. Taper both towards the hands.
    if sign < 0:
        wrist, elbow = V((-0.272, -0.213, 1.344)), V((-0.274, -0.142, 1.265))
        start, end = 0.062, 0.078
    else:
        wrist, elbow = V((0.261, -0.069, 1.105)), V((0.343, -0.011, 1.185))
        start, end = 0.039, 0.063
    axis = (elbow - wrist).normalized()
    across = axis.cross(Y).normalized()
    along = axis.cross(across)

    def radial(u):
        return across * sin(tau * u) - along * cos(tau * u)

    for hard in (True, False):
        p = Piece("stoke" if hard else "sift", f"Forearm.{sign}")

        def cuff(u, v):
            return wrist.lerp(elbow, v) + radial(u) * (
                start + (end - start) * v + 0.002 * hard
            )

        for e in (0, 1):
            p.grid(lambda u, v: cuff(u, e) - radial(u) * 0.022 * v, 48, 3, umber)
        if hard:
            p.grid(
                cuff,
                64,
                12,
                lambda u, v: (
                    iron
                    if round(64 * u) % 8 == 0
                    else copper if v < 0.3 or v > 0.69 else coal
                ),
            )
            for e in (0, 0.28, 0.72, 1):
                p.rim(lambda u: cuff(u, e), 0.003, brass, 48)
            for j in range(8):
                p.bead(cuff((j + 0.56) / 8, 0.5), 0.0055, brass)
        else:
            for j in range(5):

                def band(u, v):
                    return cuff(u, (j + v + 0.39 * sin(tau * u)) / 5) + radial(u) * (
                        0.004 * v
                    )

                p.grid(band, 48, 5, dyed if j % 2 else twill)
                p.rim(lambda u: band(u, 1), 0.002, flax, 48)
        finish(p)

bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/alma-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
