"""Run Blender -b -t 1 -P this_file -- brant-glasswick.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("7fc75e93fda5b6651819298091e954757b53b87044c29a50f2337fac7852eca6")
blue = material("Summer grey", (0.193, 0.221, 0.237))
felt = material("Slate felt", (0.086, 0.107, 0.128))
coal = material("Black tear", (0.018, 0.016, 0.022))
lead = material("Cutter’s lead", (0.139, 0.141, 0.157), 0.627, 0.33)
silver = material("Silver teeth", (0.431, 0.469, 0.506), 0.713, 0.237)
ice = material("Cold glass", (0.134, 0.297, 0.338), 0.311, 0.123)
light = material("Glass facets", (0.507, 0.658, 0.691), 0.351, 0.141)
brass = material("Case latches", (0.481, 0.216, 0.051), 0.728, 0.279)
hide = material("Plaited strap", (0.176, 0.059, 0.023))


def wheel(p, c, x, y, z, r):
    p.gem(c, x * r * 0.911, y * r * 0.911, z * 0.142 * r, lead, 26)
    p.ring(c, x * r * 0.863, y * r * 0.863, 0.104 * r, silver, 31)
    for j in range(19):
        t = tau * j / 19
        d = x * cos(t) + y * sin(t)
        p.gem(
            c + d * r * 0.924,
            d * r * 0.132,
            z.cross(d) * r * 0.149,
            z * r * 0.079,
            light if j % 2 else ice,
            4,
        )
    p.ring(c + z * 0.129 * r, x * 0.548 * r, y * 0.549 * r, 0.071 * r, brass, 23)
    p.rivets(c + z * 0.146 * r, x * r * 0.368, y * r * 0.368, 0.081 * r, 8, coal)
    p.gem(c + z * 0.161 * r, x * r * 0.209, y * r * 0.209, z * r * 0.14, silver, 6)


def drop(p, c, x, y, z, r):
    shape = p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.017, -0.821),
            (0.402, -0.731),
            (0.548, -0.489),
            (0.51, -0.116),
            (0.292, 0.174),
            (0.108, 0.61),
            (0.107, 0.842),
            (0.011, 0.972),
        ],
        ice,
        9,
    )
    p.line(lambda t: shape(0.31, 0.119 + 0.54 * t), r * 0.047, light, 17, x)
    p.ring(c + y * r * 0.69, x * r * 0.196, z * r * 0.19, 0.067 * r, brass, 11)


def case(p, c, x, y, z, r, filled):
    p.tile(c, x * 0.691 * r, y * r, z * r * 0.311, hide)
    p.tile(c + z * 0.164 * r, x * 0.659 * r, y * 0.922 * r, z * 0.221 * r, blue)
    for j in (-1, 1):
        p.tile(
            c + x * j * 0.611 * r + z * 0.286 * r,
            x * 0.068 * r,
            y * 0.984 * r,
            z * 0.123 * r,
            felt,
        )
        p.bead(c + x * j * 0.591 * r + z * 0.384 * r, 0.079 * r, brass)
    if filled:
        at = c + z * r * 0.456
        body = p.lathe(
            at,
            x,
            y,
            z,
            r,
            [
                (0.021, -0.837),
                (0.311, -0.769),
                (0.327, 0.216),
                (0.149, 0.367),
                (0.117, 0.644),
                (0.181, 0.693),
                (0.155, 0.746),
                (0.018, 0.731),
            ],
            ice,
            14,
        )
        p.line(lambda t: body(0.306, 0.152 + t * 0.159), r * 0.029, light, 13, x)
        p.gem(at + y * 0.782 * r, x * 0.141 * r, z * 0.141 * r, y * 0.084 * r, hide, 7)
        p.bead(at + z * 0.309 * r - y * 0.196 * r, 0.114 * r, light)
    else:
        p.tile(c + z * 0.344 * r, x * 0.634 * r, y * 0.873 * r, z * 0.162 * r, felt)
        p.tile(c + z * 0.481 * r, x * 0.136 * r, y * 0.942 * r, z * 0.033 * r, hide)
        p.tile(c + z * 0.514 * r, x * 0.207 * r, y * 0.187 * r, z * 0.061 * r, brass)


q = Z * 2.022 + F * 0.028
for heavy in (False, True):
    p = Piece("cut" if heavy else "drop", "Head")
    band = p.crown(
        q,
        X * 0.147,
        F * 0.155,
        0.037,
        felt,
        silver,
        lambda u, v: (1 - 0.122 * v, v - 0.537 + 0.117 * cos(5 * tau * u)),
    )
    if heavy:
        wheel(p, band(0, 0.879) + F * 0.011 + Z * 0.014, X, Z, F, 0.066)
        for j in (-1, 1):
            wheel(
                p,
                band(j * 0.104, 0.771) + F * 0.009,
                (X - F * j * 0.57).normalized(),
                Z,
                (F + X * j * 0.57).normalized(),
                0.039,
            )
    else:
        for i in range(7):
            t = 0.184 + 0.101 * i
            x = X * cos(t * tau) - F * sin(t * tau)
            z = F * cos(t * tau) + X * sin(t * tau)
            at = band(t, 0.396)
            p.ring(at, x * 0.011, Z * 0.016, 0.0031, brass, 14)
            drop(p, at + z * 0.017 - Z * 0.037, x, Z, z, 0.036)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "dozen" if heavy else "wool",
            -0.023,
            0.129,
            X * s * 0.042 + Z * 0.032,
            blue,
            brass,
        )
        for i in range(6):
            t = i / 6
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = Z.cross(z)
            at = cap(t, 0.638)
            case(p, at - Z * 0.046, x, Z, z, 0.082, heavy)
            p.ring(at, x * 0.012, Z * 0.017, 0.005, lead, 14)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "wheel" if heavy else "felt",
            0.103,
            0.097 if heavy else 0.071,
            0.683,
            felt,
            silver,
        )
        if heavy:
            wheel(p, c + z * 0.014, x, y, z, 0.061)
        else:
            for j in (-1, 0, 1):
                p.tile(
                    c + x * j * 0.024 + z * 0.009,
                    x * 0.013,
                    y * 0.028,
                    z * 0.009,
                    blue if j else felt,
                )
            p.cord(
                lambda t: c + x * 0.087 * (t - 0.5) + z * 0.017,
                0.0044,
                hide,
                brass,
                9,
                y,
            )
        p.done()
finish("brant-gear.glb")
