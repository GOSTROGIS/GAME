"""Netta Aster's contraband and Abbey seals. Blender -b -P this_file -- netta-aster.glb."""

from math import tau, cos, sin
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Z, F, material
from garment_gear import Piece, upper, cuff

actor("e9e8835640ccbf426fac257522dc19a3be3464f0f5a0d10f1f60b54bd78d9a23")
saffron = material("Frayed gold thread", (0.593, 0.315, 0.069), 0.456, 0.328)
felt = material("Bell felt", (0.252, 0.013, 0.012))
linen = material("Shroud strips", (0.576, 0.439, 0.302))
iron = material("Padlock", (0.076, 0.069, 0.055), 0.642, 0.361)
ivory = material("Bone china", (0.724, 0.57, 0.398), 0.082, 0.316)
brass = material("Tithe brass", (0.565, 0.263, 0.071), 0.752, 0.258)
oak = material("Crate oak", (0.142, 0.054, 0.025))
pitch = material("Hole", (0.009, 0.004, 0.003))
wax = material("Dust seal", (0.348, 0.019, 0.013), 0.04, 0.404)
leather = material("Cordovan", (0.069, 0.019, 0.014))


def bell(p, c, x, y, z, r, muffled):
    profile = [
        (0.084, 0.81),
        (0.314, 0.644),
        (0.428, 0.336),
        (0.498, -0.27),
        (0.623, -0.536),
        (0.711, -0.585),
        (0.705, -0.675),
        (0.533, -0.652),
        (0.391, -0.208),
        (0.078, -0.078),
    ]
    p.lathe(c, x, y, z, r, profile, ivory, 18)
    p.ring(c - y * 0.586 * r, x * 0.695 * r, z * 0.695 * r, 0.052 * r, brass, 17)
    p.ring(c + y * 0.69 * r, x * 0.19 * r, y * 0.224 * r, 0.067 * r, brass, 12)
    if muffled:
        p.lathe(
            c,
            x,
            y,
            z,
            r,
            [(0.499, 0.158), (0.611, -0.139), (0.617, -0.362), (0.657, -0.471)],
            felt,
            17,
        )
        p.ring(c - y * 0.172 * r, x * 0.598 * r, z * 0.598 * r, 0.052 * r, saffron, 16)
        p.tile(
            c - y * 0.144 * r + z * 0.61 * r,
            x * 0.162 * r,
            y * 0.169 * r,
            z * 0.067 * r,
            brass,
        )
    else:
        p.bar(c, c - y * 0.686 * r, 0.04 * r, iron)
        p.bead(c - y * 0.675 * r, 0.137 * r, brass)


def crate(p, c, x, y, z, r):
    p.tile(c, x * 0.534 * r, y * 0.703 * r, z * 0.29 * r, oak)
    for side in (-1, 1):
        q = c + x * side * 0.382 * r
        p.tile(q + z * 0.284 * r, x * 0.062 * r, y * 0.712 * r, z * 0.052 * r, iron)
        p.tile(
            c + y * side * 0.597 * r + z * 0.299 * r,
            x * 0.58 * r,
            y * 0.073 * r,
            z * 0.064 * r,
            brass,
        )
        for end in (-1, 1):
            p.bead(q + y * 0.59 * end * r + z * 0.354 * r, 0.055 * r, brass)
    # Two vents under the shallow roof.
    for j in (-1, 1):
        q = c + x * 0.139 * r * j + z * 0.308 * r
        p.tile(q, x * 0.069 * r, y * 0.24 * r, z * 0.018 * r, pitch)
    p.tile(
        c + y * 0.463 * r + z * 0.366 * r,
        x * 0.37 * r,
        y * 0.112 * r,
        z * 0.04 * r,
        linen,
    )
    p.gem(
        c + y * 0.413 * r + z * 0.409 * r,
        x * 0.132 * r,
        y * 0.122 * r,
        z * 0.041 * r,
        wax,
    )
    for side in (-1, 1):
        p.bar(
            c + y * r * 0.949,
            c + x * r * 0.614 * side + y * 0.686 * r,
            0.077 * r,
            brass,
        )
        p.tile(
            c + x * r * 0.264 * side + y * 0.784 * r,
            (x - y * 0.445 * side) * 0.326 * r,
            y * 0.058 * r,
            z * 0.331 * r,
            leather,
        )


def docket(p, c, x, y, z, r):
    p.tile(c, x * 0.332 * r, y * 0.556 * r, z * 0.056 * r, linen)
    p.ring(
        c + y * 0.402 * r + z * 0.053 * r,
        x * 0.064 * r,
        y * 0.064 * r,
        0.025 * r,
        brass,
        11,
    )
    for i in range(4):
        q = c + y * r * (0.228 - i * 0.102) + z * 0.05 * r
        p.bar(q - x * 0.208 * r, q + x * r * (0.11 + 0.066 * (i % 2)), 0.013 * r, pitch)
    p.gem(
        c - y * 0.302 * r + z * 0.064 * r,
        x * 0.163 * r,
        y * 0.143 * r,
        z * 0.071 * r,
        wax,
    )
    p.flare(
        c - y * 0.302 * r + z * 0.133 * r,
        x * 0.086 * r,
        y * 0.076 * r,
        z * 0.013 * r,
        saffron,
        5,
    )


for heavy in (False, True):
    p = Piece("chime" if heavy else "mute", "Head")
    band = p.crown(
        F * 0.038 + Z * 2.053 - X * 0.008,
        X * 0.116,
        F * 0.126,
        0.037 if heavy else 0.027,
        felt,
        brass,
        lambda u, v: (1 - 0.089 * v, v - 0.481 + 0.103 * cos(4 * tau * u)),
    )
    if heavy:
        for i in range(-3, 4):
            t = i * 0.054
            z = F * cos(t * tau) + X * sin(t * tau)
            at = band(t, 0.822) + z * 0.013 + Z * (0.009 + 0.007 * (3 - abs(i)))
            p.bar(band(t, 0.634), at + Z * 0.023, 0.0036, brass)
            bell(p, at, Z.cross(z), Z, z, 0.026 if i else 0.033, False)
    else:
        p.cord(lambda t: band(t, 0.555), 0.0082, felt, saffron, 31, Z)
        for j in range(12):
            t = j / 12
            q = band(t, 0.533)
            z = F * cos(t * tau) + X * sin(t * tau)
            p.flare(q + z * 0.009, Z.cross(z) * 0.011, Z * 0.013, z * 0.004, ivory, 5)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "ark" if heavy else "dust",
            -0.018,
            0.138,
            X * s * 0.043 + Z * 0.051,
            leather,
            brass,
            "Sleeve",
        )
        for j in range(8):
            t = j / 8
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = Z.cross(z)
            at = cap(t, 0.588) + z * 0.013 - Z * 0.029
            if heavy:
                crate(p, at, x, Z, z, 0.072)
            else:
                p.ring(at + Z * 0.042, x * 0.012, Z * 0.021, 0.0043, brass, 12)
                docket(p, at + z * 0.005, x, Z, z, 0.087)
                p.chain(
                    cap(t, 0.591), cap(t + 0.125, 0.591), -Z * 0.062, 0.004, brass, 10
                )
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "hush" if heavy else "vent",
            0.081,
            0.117 if heavy else 0.072,
            0.663,
            leather,
            saffron,
        )
        if heavy:
            p.tile(c, x * 0.044, y * 0.051, z * 0.009, felt)
            for i in (-1, 1):
                q = c + x * i * 0.022 + z * 0.026
                bell(p, q, x, y, z, 0.032, True)
                p.bar(q + y * 0.029, c + x * i * 0.033 + y * 0.038, 0.0045, brass)
        else:
            p.tile(c, x * 0.053, y * 0.032, z * 0.011, iron)
            for j in range(-3, 4):
                at = c + x * j * 0.013 + z * 0.012
                p.bar(at - y * 0.027, at + y * 0.027, 0.0036, brass)
            for sign in (-1, 1):
                p.bar(
                    c - x * 0.046 + y * 0.024 * sign + z * 0.014,
                    c + x * 0.046 + y * 0.024 * sign + z * 0.014,
                    0.0041,
                    brass,
                )
        p.done()
finish("netta-gear.glb")
