"""Fit Halric Penn's wardrobe. Run blender -b -t 1 --python-exit-code 1
-P tools/gallery/halric-gear.py -- /path/to/reviewed/halric-penn.glb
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
    == "cast/halric_penn"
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


navy = material("Postal blue", (0.014, 0.061, 0.097), 0.07, 0.614)
storm = material("Waxed canvas", (0.309, 0.127, 0.023), 0.066, 0.582)
hem = material("Burnt orange", (0.157, 0.046, 0.017), 0.037, 0.693)
paper = material("Vellum", (0.668, 0.514, 0.294), 0.023, 0.794)
flax = material("Flax", (0.706, 0.436, 0.161), 0.024, 0.617)
slate = material("Blue enamel", (0.022, 0.099, 0.143), 0.681, 0.28)
tin = material("Tin", (0.212, 0.291, 0.293), 0.792, 0.351)
pewter = material("Burnished rim", (0.544, 0.572, 0.483), 0.726, 0.283)
leather = material("Binding", (0.106, 0.036, 0.021))
seal = material("Sealing wax", (0.391, 0.019, 0.011), 0.154, 0.279)
shadow = material("Impression", (0.141, 0.007, 0.009), 0.07, 0.452)
jade = material("Kingfisher", (0.024, 0.222, 0.205), 0.377, 0.421)


def envelope(c, up, out, r, plate=False):
    # Emboss a sealed flap on both the soft letters and their tin cases.
    side = up.cross(out).normalized()
    tablet(c, r * side, r * 0.649 * up, out * 0.061 * r, tin if plate else paper)
    face = c + out * 0.074 * r
    for j in (-1, 1):
        bar(
            face + j * side * r + up * 0.622 * r,
            face - up * 0.136 * r,
            0.042 * r,
            gold if plate else leather,
        )
        bar(
            face + j * side * r - up * 0.614 * r,
            face + j * side * r * 0.199,
            0.031 * r,
            iron if plate else hem,
        )
    c = face + out * 0.064 * r - up * 0.075 * r
    disc(c, side * 0.196 * r, up * 0.197 * r, 0.062 * r, seal)
    tablet(c, side * 0.138 * r, up * 0.14 * r, out * 0.043 * r, shadow)
    p.bead(c + out * 0.051 * r, 0.088 * r, gold)


def plume(c, up, out, h):
    side = up.cross(out).normalized()

    def stalk(v):
        return c + h * (up * v + side * 0.143 * sin(pi * v) + out * 0.149 * v * v)

    def vane(u, v):
        w = (2 * u - 1) * h * (0.137 + 0.029 * sin(61 * v)) * (sin(pi * v) ** 0.631)
        return stalk(v) + side * w - up * (0.637 * abs(w)) + out * (0.144 * abs(w))

    p.grid(vane, 8, 33, lambda u, v: navy if u < 0.489 else jade, False)
    line(stalk, h * 0.018, gold, out, 17)
    for i in range(8):
        for end in (0, 1):
            line(
                lambda u: vane(0.5 + (end - 0.5) * u, 0.144 + i * 0.103 - 0.017 * u),
                h * 0.0063,
                pewter if end else tin,
                out,
                4,
            )


# The tilted crown clears the spectacle frame and the raised fingers.
base = V((0.303, -0.153, 1.649))


def ring(u, v):
    a = u * tau
    return base + V(
        (
            (0.126 + 0.005 * v) * sin(a),
            -(0.144 + 0.008 * v) * cos(a),
            0.046 * v + 0.022 * cos(a) - 0.009 * sin(a),
        )
    )


p = Piece("courier", "Head")


def cap(u, v):
    a = tau * u
    edge = ring(u, 1)
    brim = edge.lerp(V((0.269, -0.154, 1.804)), 1 - cos(v * pi * 0.49))
    bulge = (0.034 + 0.004 * sin(a * 12 + v)) * sin(v * pi)
    return brim + roundel(u, bulge, bulge) + Z * (0.045 * sin(v * pi))


p.grid(cap, 80, 25, storm)
p.grid(ring, 60, 9, navy)
for v in (0.059, 0.927):
    p.rim(lambda u: ring(u, v), 0.0035, flax, 64)
for k in range(8):
    line(lambda t: cap(k / 8, t), 0.0028, hem, V((1, 0.17, 0.386)), 20)
p.bead(V((0.269, -0.154, 1.806)), 0.0154, navy)


def peak(u, v):
    a = (u - 0.5) * 2.43
    x = base.x + (0.121 + 0.012 * v) * sin(a)
    return V(
        (
            x,
            base.y - 0.142 * cos(a) - 0.061 * v * sin(pi * u),
            1.67 - 0.012 * sin(a) - 0.012 * v + 0.018 * sin(pi * u),
        )
    )


p.grid(peak, 36, 8, leather, False)
line(lambda t: peak(t, 1), 0.0047, gold, Z, 38)
line(lambda t: peak(t, 0.85), 0.0014, flax, Z, 33)
for a in (-0.91, 0.91):
    c = ring(a / tau, 0.489)
    p.bead(c, 0.009, gold)
envelope(
    ring(-0.044, 0.53) + V((-0.002, -0.006, 0.008)), Z, V((-0.22, -0.976, 0)), 0.029
)
for k in [-1, 1]:
    plume(
        cap(-0.19, 0.296) + V((-0.018, 0.006 * k, 0)),
        V((-0.379, 0.246 * k, 0.892)).normalized(),
        V((-0.823, -0.551, 0)),
        0.127 if k == 1 else 0.089,
    )
finish()

# Hammered blue tin and brass braces recall Penn's travelling case.
p = Piece("lockbox", "Head")


def helm(u, v):
    a = tau * u
    h = (1 - v**2.8) ** 0.446
    r = roundel(u, 0.133 * h, 0.153 * h)
    return V((0.302, -0.147, 1.706 + 0.116 * v)) + r + Z * (0.019 * cos(a) * (1 - v))


p.grid(helm, 72, 23, slate)


def band(u, v):
    a = tau * u
    return helm(u, 0) + roundel(u, 0.004 * v, 0.004 * v) - Z * 0.064 * (1 - v)


p.grid(band, 64, 6, tin)
for v in (0.028, 0.899):
    p.rim(lambda u: band(u, v), 0.004, gold)
for k in range(8):
    p.grid(
        lambda u, v: helm((k + 0.21 * u - 0.105) / 8, v) + Z * 0.003,
        7,
        20,
        copper,
        False,
    )
    for edge in (-0.014, 0.014):
        line(
            lambda v: helm(k / 8 + edge, v) + Z * 0.003,
            0.0028,
            gold,
            V((0.235, 0.476, 0.237)),
            18,
        )
    for v in (0.113, 0.523, 0.822):
        p.bead(helm(k / 8, v) + Z * 0.004, 0.0051, pewter)
for i in range(24):
    p.bead(band(i / 24, 0.413), 0.0041, pewter)
for j in [-1, 1]:
    # The right temple is abbreviated for the hand at his spectacles.
    def temple(u, v):
        start = band(j * (0.198 + 0.201 * u), 0.213)
        return (
            start
            + Z * (-0.143 + 0.057 * (j > 0)) * (sin(u * pi) ** 0.742) * v
            + roundel(j * (0.198 + 0.201 * u), 0.011, 0.012) * v
        )

    p.grid(temple, 26, 13, slate, False)
    line(lambda t: temple(t, 1), 0.0038, gold, Z, 31)
    for k in range(4):
        p.bead(temple(0.198 + 0.201 * k, 0.75), 0.0057, pewter)
    envelope(temple(0.484, 0.46) + X * 0.006 * j, Z, X * j, 0.029, True)
envelope(band(0, 0.549) - Y * 0.019, Z, -Y, 0.046, True)
p.bead(V((0.302, -0.147, 1.821)), 0.024, gold)
disc(V((0.302, -0.147, 1.874)), X * 0.042, Z * 0.049, 0.0078, gold)
disc(V((0.302, -0.147, 1.874)), X * 0.031, Z * 0.038, 0.0039, pewter)
p.bead(V((0.302, -0.147, 1.922)), 0.009, seal)
finish()
# The sleeve on the raised side leaves the front of that shoulder open.
for s in (-1, 1):
    root = V((0.048, -0.018, 1.502)) if s < 0 else V((0.413, 0.085, 1.529))

    def shoulder(u, v, lip=0):
        a = (u - 0.5) * pi
        reach = (
            0.131 + 0.161 * v
            if s < 0
            else (0.069 + 0.105 * v if a < 0 else 0.157 + 0.105 * v)
        )
        fold = 0.009 * cos(11 * a) * v**1.5 if not lip else 0
        x = (0.132 + 0.038 * v + fold + lip) * sin(0.16 + 1.394 * v) * cos(
            a
        ) - 0.021 * (1 - v)
        return root + V(
            (s * x, reach * sin(a), -0.056 * sin(a) ** 2 - 0.172 * v**1.49 + fold + lip)
        )

    def lining(edge):
        # Close the open ends with the turned-under fabric.
        for j in (0, 1):

            def seam(u, v):
                a = edge(j, u)
                return a.lerp(root + V((-s * 0.055, (2 * j - 1) * 0.043, -0.14)), v)

            p.grid(seam, 21, 6, navy, False)
            line(lambda t: seam(t, 0), 0.003, leather, Y, 21)
        p.grid(
            lambda u, v: edge(u, 0).lerp(root + V((-s * 0.074, 0, -0.03)), v),
            32,
            4,
            navy,
            False,
        )

    mount = "Arm." + str(s)
    p = Piece("waxcloth", mount)
    lining(shoulder)
    p.grid(shoulder, 60, 24, lambda u, v: navy if v > 0.825 else storm, False)
    for v in (0.814, 0.894, 0.973):
        line(lambda u: shoulder(u, v), 0.0035, flax if v != 0.894 else hem, Z, 60)
    for k in range(7):
        u = (1 + k) / 8
        line(lambda t: shoulder(u, t), 0.0028, hem, Y, 19)
        c = shoulder(u, 0.889)
        p.bead(c, 0.0063, gold)
        for d in (-1, 1):
            line(
                lambda t: shoulder(u + d * t * 0.0625, 0.935 - 0.074 * t),
                0.0019,
                flax,
                Z,
                5,
            )
    for j in [-1, 1]:
        line(
            lambda t: shoulder(0.5 + j * (t - 0.5) * 0.336, 0.119 + 0.571 * t),
            0.006,
            flax,
            Y,
            24,
        )
    envelope(
        shoulder(0.5, 0.461) + s * X * 0.009,
        (Z - Y * 0.19 - s * X * 0.66).normalized(),
        (X * s + Z * 0.66).normalized(),
        0.043,
    )
    finish()
    p = Piece("letterplate", mount)
    lining(lambda u, v: shoulder(u, v, 0.02))
    for i in range(3):

        def segment(u, v):
            return shoulder(
                u, (i + 0.0) * 0.306 + v * 0.391, 0.003 + 0.018 * v + 0.009 * (2 - i)
            )

        p.grid(segment, 48, 12, slate, False)
        for v in (0.029, 0.886, 0.975):
            line(
                lambda u: segment(u, v),
                0.005 if v > 0.91 else 0.0029,
                gold if v > 0.91 else pewter,
                Z,
                48,
            )
        for k in range(10):
            p.bead(segment(0.05 + k / 10, 0.75), 0.0054, gold)
        for k in (0.223, 0.777):
            p.grid(
                lambda u, v: segment(k + 0.068 * (u - 0.5), v)
                + X * 0.003 * s
                + Z * 0.003,
                6,
                10,
                tin,
                False,
            )
            for d in (-1, 1):
                line(
                    lambda v: segment(k + d * 0.034, v) + X * 0.003 * s + Z * 0.003,
                    0.0029,
                    copper,
                    Y,
                    11,
                )
        if i == 1:
            out = (X * s + Z * 0.542).normalized()
            envelope(
                segment(0.5, 0.442) + out * 0.008,
                (Z - X * s * 0.542).normalized(),
                out,
                0.047,
                True,
            )
    finish()
# Measure both forearms in mesh space. Their bones turn through very
# different angles, one towards the spectacles, the other across the letter.
for s in (-1, 1):
    a, b = (
        (V((0.009, -0.226, 1.133)), V((0.096, -0.313, 1.118)))
        if s < 0
        else (V((0.522, -0.148, 1.403)), V((0.487, -0.217, 1.503)))
    )
    axis = (b - a).normalized()
    front = (-Y + axis * axis.y).normalized()
    side = axis.cross(front).normalized()

    def sleeve(u, v, pad=0):
        r = (0.079 - 0.025 * v if s < 0 else 0.073 - 0.011 * v) + pad
        return a.lerp(b, v) + r * (cos(tau * u) * front + sin(tau * u) * side)

    mount = "Forearm." + str(s)
    p = Piece("dispatch", mount)
    p.grid(sleeve, 42, 16, lambda u, v: leather if 0.149 < v < 0.789 else navy)
    for v in (0.05, 0.17, 0.85, 0.96):
        line(lambda t: sleeve(t, v), 0.0031, flax, axis, 42)
    for k in (-1, 1):
        line(
            lambda t: sleeve(t, 0.511 + 0.26 * k * cos(3 * tau * t), 0.002),
            0.0041,
            flax,
            axis,
            65,
        )
    envelope(sleeve(0, 0.49, 0.009), axis if s > 0 else -side, front, 0.033)
    finish()
    p = Piece("sealpress", mount)
    p.grid(lambda u, v: sleeve(u, v, 0.002), 44, 16, slate)
    for v in (0.044, 0.155, 0.821, 0.953):
        line(
            lambda t: sleeve(t, v, 0.005),
            0.0053,
            gold if 0.1 < v < 0.9 else pewter,
            axis,
            44,
        )
    for j in range(10):
        line(lambda v: sleeve(j / 10, 0.164 + 0.65 * v, 0.005), 0.0035, tin, side, 6)
        p.bead(sleeve(j / 10, 0.5, 0.005), 0.006, gold)
    c = sleeve(0, 0.5, 0.014)
    up = axis if s > 0 else -side
    right = up.cross(front)
    disc(c, right * 0.034, up * 0.034, 0.008, gold)
    for j in range(8):
        p.bead(
            c
            + 0.034 * (right * cos(j * pi / 4) + up * sin(j * pi / 4))
            + front * 0.006,
            0.0046,
            pewter,
        )
    p.bead(c - front * 0.011, 0.034, seal, 24)
    bar(
        c + 0.023 * front - 0.008 * right - 0.016 * up,
        c + 0.023 * front - 0.008 * right + 0.016 * up,
        0.0037,
        gold,
    )
    disc(c + 0.023 * front + up * 0.008, right * 0.01, up * 0.008, 0.0035, gold)
    finish()
bpy.ops.export_scene.gltf(
    filepath=str(yard / "assets/halric-gear.glb"),
    use_selection=True,
    export_extras=True,
    export_animations=False,
)
