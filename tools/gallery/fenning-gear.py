"""Run Blender -b -t 1 -P this_file -- alma-fenning.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("20b38844af3cc55f260a8d6b65ea79f5beb301b0180126b2ac518519f4dbacc2")
velvet = material("Oxblood velvet", (0.194, 0.028, 0.02))
lining = material("Claret silk", (0.384, 0.053, 0.047), 0.193, 0.374)
brocade = material("Dues brocade", (0.362, 0.129, 0.052))
tin = material("Tarnished tin", (0.119, 0.103, 0.089), 0.692, 0.398)
gold = material("Supper money", (0.562, 0.317, 0.094), 0.749, 0.244)
cream = material("Receipt paper", (0.683, 0.492, 0.271))
iron = material("Ironstone glaze", (0.063, 0.151, 0.167), 0.136, 0.158)
silver = material("Table silver", (0.548, 0.521, 0.457), 0.873, 0.193)


def bowl(p, c, x, y, z, r):
    def edge(u, v):
        h, w = section(
            v,
            [
                (-0.738, 0.016),
                (-0.726, 0.419),
                (-0.496, 0.428),
                (-0.31, 0.784),
                (0.267, 1),
                (0.262, 0.924),
                (-0.194, 0.761),
                (-0.391, 0.37),
                (-0.426, 0.016),
            ],
        )
        return c + r * (y * h + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(edge, 25, 16, iron)
    for v in (0.253, 0.469, 0.544):
        p.line(lambda t: edge(t, v), 0.037 * r, gold, 24, y)
    for j in range(8):
        t = j / 8
        d = x * cos(t * tau) + z * sin(t * tau)
        p.flare(
            edge(t, 0.378),
            d.cross(y) * r * 0.184,
            y * 0.164 * r,
            d * 0.071 * r,
            cream,
            4,
        )
    for i in (-1, 1):
        p.ring(
            c + x * 0.198 * i * r - y * 0.393 * r,
            x * 0.222 * r,
            z * 0.223 * r,
            0.036 * r,
            gold,
            15,
        )


def spoon(p, c, x, y, z, r):
    def shape(u, v):
        w, h = section(
            v,
            [
                (0.021, -0.017),
                (0.631, 0.094),
                (1, 0.287),
                (0.961, 0.327),
                (0.633, 0.124),
                (0.016, 0.033),
            ],
        )
        return c + r * (
            x * cos(tau * u) * w * 0.274
            + y * (sin(tau * u) * w * 0.376 + 0.573)
            + z * h * 0.457
        )

    p.grid(shape, 21, 10, silver)
    p.line(
        lambda t: c + r * (y * (0.279 - 1.19 * t) + z * (0.118 - 0.091 * sin(pi * t))),
        lambda t: (0.047 + 0.031 * t * t) * r,
        silver,
        14,
        x,
    )
    p.gem(
        c - y * r * 0.801 + z * 0.129 * r,
        x * 0.071 * r,
        y * 0.103 * r,
        z * 0.026 * r,
        gold,
        7,
    )


def purse(p, c, x, y, z, r):
    shape = p.lathe(
        c,
        x,
        y,
        z * 0.577,
        r,
        [
            (0.01, -0.879),
            (0.516, -0.783),
            (0.761, -0.333),
            (0.719, 0.173),
            (0.377, 0.511),
            (0.573, 0.881),
        ],
        velvet,
    )
    p.line(lambda u: shape(u, 0.8), r * 0.081, gold, 26, y)
    p.line(lambda u: shape(u, 0.547), r * 0.037, lining, 31, y)
    for j in (-1, 1):
        spoon(p, c + z * r * (0.439 + 0.031 * j), x, y + x * 0.571 * j, z, r * 0.478)
        p.bead(c + x * 0.214 * j * r + y * 0.519 * r + z * 0.209 * r, 0.104 * r, gold)


def coin(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 0.139, gold, 17)
    p.ring(c + z * r * 0.123, x * r * 0.788, y * r * 0.788, 0.049 * r, silver, 17)
    p.flare(c + z * r * 0.161, x * r * 0.691, y * r * 0.691, z * r * 0.081, tin, 6)


# Three rooftops on each ear stand for the six streets in Alma’s ledger.
for s in (-1, 1):
    a = "Ear." + str(s)
    q = joint(a) + Z * 0.034 + X * s * 0.009 + F * 0.011
    tangent = (X - Z * 0.293 * s).normalized()
    up = (Z + X * 0.293 * s).normalized()
    for heavy in (False, True):
        p = Piece("crown" if heavy else "coin", a)
        for j in (-1, 0, 1):
            p.ring(
                q + up * 0.008 * j,
                tangent * 0.043,
                F * 0.027,
                0.0069,
                velvet if j else gold,
                29,
            )
        for j in (-1, 0, 1):
            c = q + tangent * j * 0.031 + F * (0.029 - 0.009 * j * j)
            if heavy:
                p.tile(c + up * 0.019, tangent * 0.012, up * 0.025, F * 0.007, gold)
                p.gem(
                    c + up * 0.043, tangent * 0.018, up * 0.019, F * 0.011, brocade, 4
                )
                p.bead(c + up * 0.064, 0.0052, silver)
                p.tile(
                    c + up * 0.021 + F * 0.007,
                    tangent * 0.005,
                    up * 0.011,
                    F * 0.003,
                    tin,
                )
            else:
                p.ring(c, tangent * 0.009, up * 0.013, 0.0025, gold, 13)
                coin(p, c - up * 0.024 + F * 0.005, tangent, up, F, 0.016)
        p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "bowl" if heavy else "purse",
            -0.071,
            0.129,
            X * s * 0.026 + Z * 0.021,
            brocade,
            gold,
        )
        for i in range(7):
            t = i / 7
            x = F * cos(tau * t) - X * s * sin(tau * t)
            z = F * sin(tau * t) + X * s * cos(tau * t)
            at = cap(t, 0.652)
            if heavy:
                bowl(p, at + z * 0.021, x, Z, z, 0.063)
            else:
                p.ring(at, x * 0.019, Z * 0.028, 0.0053, gold, 17)
                purse(p, at - Z * 0.061 + z * 0.006, x, Z, z, 0.068)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "spoon" if heavy else "dues",
            0.066,
            0.109 if heavy else 0.073,
            0.697,
            velvet,
            gold,
        )
        if heavy:
            for j in (-1, 1):
                spoon(
                    p,
                    c + z * (0.018 + j * 0.007),
                    x - y * 0.562 * j,
                    y + x * 0.562 * j,
                    z,
                    0.08,
                )
        else:
            for j in (-1, 1):
                at = c + y * 0.019 * j + z * 0.014
                p.gem(at, y * 0.018, z * 0.018, x * 0.044, cream, 13)
                p.ring(at, x.cross(y) * 0.018, y * 0.018, 0.0047, lining, 12)
            coin(p, c + z * 0.037, x, y, z, 0.016)
        p.done()
finish("fenning-gear.glb", 12)
