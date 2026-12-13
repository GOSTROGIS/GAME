"""Run Blender -b -t 1 -P this_file -- isca-peat.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("3ff8b261f52c76835ae5bd0a57d4c4e307e5de09c913baf7aab99d086e4177cb")
coat = material("Green drill", (0.047, 0.104, 0.062))
leather = material("Cordovan hide", (0.111, 0.031, 0.021))
reed = material("Rush pith", (0.452, 0.32, 0.146))
green = material("Fresh rush", (0.126, 0.163, 0.057))
brass = material("Transit brass", (0.497, 0.282, 0.063), 0.767, 0.259)
ivory = material("Summer vellum", (0.573, 0.481, 0.289))
ink = material("Chart ink", (0.036, 0.021, 0.016))
blue = material("Watercourse", (0.043, 0.141, 0.168))


def map_sheet(p, c, x, y, z, r):
    def sheet(u, v):
        return c + r * (
            x * (u - 0.5) * 1.481
            + y * (v - 0.5) * 1.077
            + z * (0.074 * cos(tau * u) + 0.031 * cos(7 * v + 9 * u))
        )

    p.grid(sheet, 24, 12, ivory, False)
    for j in range(3):
        p.line(
            lambda t: sheet(
                t,
                0.361
                + 0.129 * j
                + 0.106 * sin(9 * t + j * 0.312)
                + 0.068 * cos(t * 14.1),
            )
            + z * 0.016 * r,
            r * 0.024,
            blue if j == 1 else ink,
            23,
            z,
        )
    for u in (0, 1):
        p.bar(sheet(u, 0), sheet(u, 1), 0.093 * r, ivory)
        p.ring(sheet(u, 0.367), x * 0.097 * r, z * 0.097 * r, 0.029 * r, brass, 14)
    p.flare(
        sheet(0.841, 0.761) + z * 0.029 * r,
        x * 0.151 * r,
        y * 0.154 * r,
        z * 0.041 * r,
        leather,
        4,
    )


def reel(p, c, x, y, z, r):
    for j in (-1, 1):
        k = c + y * j * r * 0.609
        p.gem(k, x * r * 0.829, z * r * 0.827, y * r * 0.092, leather, 14)
        p.ring(k, x * r * 0.824, z * r * 0.824, 0.052 * r, brass, 19)
        p.bead(k + y * r * 0.111 * j, r * 0.163, brass)
    p.gem(c, x * r * 0.614, z * r * 0.614, y * r * 0.703, green, 15)
    p.line(
        lambda u: c
        + r
        * (
            (x * cos(7 * tau * u) + z * sin(7 * tau * u)) * 0.621
            + y * 1.069 * (u - 0.5)
        ),
        r * 0.064,
        reed,
        71,
        y,
    )
    p.bar(c + y * r * 0.757, c + y * r * 0.757 + x * 0.644 * r, 0.067 * r, brass)
    p.bead(c + y * r * 0.817 + x * 0.644 * r, 0.117 * r, leather)


def arc(p, c, x, y, z, r):
    def sweep(t):
        return c + (x * cos(pi * t) + y * sin(pi * t)) * r

    p.line(sweep, r * 0.051, brass, 31, z)
    p.bar(sweep(0), sweep(1), 0.059 * r, brass)
    for j in range(17):
        q = sweep(j / 16)
        p.bar(q, q.lerp(c, 0.203 if j % 4 == 0 else 0.103), r * 0.023, ivory)
    p.bar(c, sweep(0.671), r * 0.042, ink)
    p.gem(c + z * 0.071 * r, x * r * 0.097, y * r * 0.097, z * r * 0.094, brass, 8)


q = Z * 2.025 + F * 0.112 - X * 0.032
for heavy in (False, True):
    p = Piece("arc" if heavy else "rush", "Head")
    band = p.crown(
        q,
        X * 0.143,
        F * 0.139,
        0.034,
        coat,
        leather,
        lambda u, v: (1 - 0.114 * v, v - 0.51 + 0.209 * cos(tau * 2 * u)),
    )
    p.cord(lambda t: band(t, 0.571), 0.009, green, reed, 29, Z)
    if heavy:
        arc(p, band(0, 0.728) + Z * 0.011, X, Z, F, 0.103)
    else:
        for i in range(9):
            at = band(i / 9, 0.671)
            p.bead(at, 0.011, brass)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "bank" if heavy else "map",
            -0.041,
            0.119,
            X * s * 0.047 + Z * 0.040 + F * 0.02,
            coat,
            brass,
        )
        for j in range(7):
            t = j / 7
            z = X * s * cos(tau * t) + F * sin(tau * t)
            x = Z.cross(z)
            at = cap(t, 0.588)
            if heavy:
                p.tile(at - Z * 0.038, x * 0.051, Z * 0.065, z * 0.011, leather)
                p.tile(
                    at - Z * 0.024 + z * 0.013, x * 0.046, Z * 0.052, z * 0.009, coat
                )
                p.line(
                    lambda u: at
                    + z * 0.026
                    - Z * (0.079 * u + 0.002)
                    + x * 0.013 * sin(8 * u + j),
                    0.004,
                    ivory,
                    16,
                    z,
                )
                p.bar(
                    at + z * 0.028 - x * 0.052, at + z * 0.028 + x * 0.052, 0.006, brass
                )
                p.chain(at, cap((j + 1) / 7, 0.588), -Z * 0.116, 0.0041, brass, 11)
            else:
                map_sheet(p, at - Z * 0.026 + z * 0.009, x, Z, z, 0.069)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "line" if heavy else "knot",
            0.082,
            0.099 if heavy else 0.06,
            0.667,
            coat,
            reed,
        )
        if heavy:
            reel(p, c + z * 0.041, x, y, z, 0.061)
        else:
            p.cord(
                lambda t: c
                + x * 0.049 * sin(tau * t)
                + y * 0.024 * sin(2 * tau * t)
                + z * (0.009 + 0.007 * cos(tau * t)),
                0.0067,
                reed,
                green,
                17,
                z,
            )
            p.bead(c + z * 0.021, 0.009, brass)
        p.done()
finish("isca-gear.glb")
