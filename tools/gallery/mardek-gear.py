"""Run Blender -b -t 1 -P this_file -- mardek-twice-paid.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("88fd4e9dffece60a7807dba03ad8d1aba0c83b386de5ebf7fece915a4bf17950")
salt = material("Bitter Road salt", (0.602, 0.692, 0.684), 0.082, 0.341)
ash = material("Packed salt", (0.239, 0.296, 0.283))
gold = material("Unclipped gold", (0.769, 0.447, 0.118), 0.734, 0.213)
brass = material("False gold", (0.356, 0.176, 0.046), 0.689, 0.312)
black = material("Rotted enamel", (0.063, 0.039, 0.021))
enamel = material("Toll ivory", (0.747, 0.601, 0.411), 0.082, 0.275)
hide = material("Bone setter’s leather", (0.127, 0.046, 0.017))
ruby = material("Last dose", (0.504, 0.023, 0.007), 0.239, 0.143)
glass = material("Blue bottle", (0.057, 0.168, 0.173), 0.406, 0.149)


def molar(p, c, x, y, z, r):
    # An old fracture runs down one of the four cusps.
    def shape(u, v):
        a = u * tau
        h, k = section(
            v,
            [
                (-0.52, 0.291),
                (-0.19, 0.717),
                (0.083, 0.842),
                (0.532, 1),
                (0.793, 0.937),
                (0.927, 0.664),
                (0.81, 0.021),
            ],
        )
        k *= 1 - 0.111 * cos(4 * a)
        h -= 0.492 * max(0, cos(a - 0.791)) ** 29 * max(0, h)
        return c + r * ((x * cos(a) + y * sin(a)) * k + z * h)

    p.grid(shape, 24, 18, enamel)
    p.line(
        lambda t: shape(0.252 + t * 0.173, 0.333 + t * 0.281), 0.018 * r, black, 11, z
    )
    p.ring(c - z * r * 0.158, x * 0.734 * r, y * 0.734 * r, r * 0.078, gold, 17)
    for i in (-1, 1):
        p.line(
            lambda t: c
            + r
            * (
                x * i * (0.398 + 0.193 * t)
                + y * 0.117 * sin(pi * t)
                - z * (0.18 + 0.887 * t)
            ),
            lambda t: r * (0.326 - 0.286 * t),
            enamel,
            11,
            x,
        )


def token(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.144 * r, brass, 16)
    p.ring(c + z * r * 0.15, x * 0.878 * r, y * 0.878 * r, 0.089 * r, gold, 19)
    p.gem(c + z * r * 0.18, x * 0.424 * r, y * 0.521 * r, z * 0.061 * r, gold, 6)
    for j in (-1, 1):
        p.bar(
            c + x * j * r * 0.325 - y * r * 0.47 + z * r * 0.193,
            c + x * j * r * 0.325 + y * r * 0.47 + z * r * 0.193,
            0.064 * r,
            gold,
        )


for heavy in (False, True):
    p = Mount("toll" if heavy else "clink", "Head")
    for s in (-1, 0, 1):
        if s:
            a = X * ((386 + 89 * s - 400) / 545) + F * 0.159 + Z * (1034 / 545)
            z = (X * s * 0.647 + Z * 0.781 + F * 0.152).normalized()
            r = 0.0355
        else:
            a = X * (-15 / 545) + F * (141 / 545) + Z * (1071 / 545)
            z = (Z + F * 0.104).normalized()
            r = 0.0268
        x = F.cross(z).normalized()
        y = z.cross(x)
        for i in (-1, 0, 1):
            k = r * (0.913 - 0.112 * i)
            p.ring(a + z * i * 0.011, x * k, y * k, 0.007, brass if i == 0 else gold)
        if heavy:
            for i in range(6):
                d = x * sin(tau * i / 6) + y * cos(tau * i / 6)
                molar(p, a + d * (r + 0.008), d.cross(z), d, z, 0.0137)
        else:
            for i in range(9):
                d = x * sin(tau * i / 9) + y * cos(tau * i / 9)
                p.gem(
                    a + d * (r + 0.005),
                    d.cross(z) * 0.006,
                    z * 0.01,
                    d * 0.009,
                    salt,
                    4,
                )
    p.done()

for s in (-1, 1):
    b = "Dish." + str(s)
    q = joint(b)
    for heavy in (False, True):
        p = Mount("tooth" if heavy else "grain", b)
        p.plate(q - Z * 0.012, X * 0.063, F * 0.063, Z * 0.019, brass if heavy else ash)
        p.ring(q - Z * 0.004, X * 0.063, F * 0.063, 0.004, gold)
        if heavy:
            molar(p, q + Z * 0.035, X, F, Z, 0.036)
            # The chain clears the taper of the tooth.
            for j in (-1, 1):
                p.line(
                    lambda t: q
                    + X * j * (0.052 - 0.022 * t)
                    + Z * 0.048 * t
                    + F * 0.008,
                    0.003,
                    gold,
                    7,
                )
        else:
            for i in range(13):
                a = i * 2.399
                d = X * cos(a) + F * sin(a)
                p.gem(
                    q + d * 0.012 * i**0.5 + Z * (0.031 - 0.0016 * i),
                    (d + Z * 0.226) * 0.021,
                    d.cross(Z) * 0.018,
                    (Z - d * 0.169) * (0.038 - 0.0016 * i),
                    salt if i % 3 else ash,
                    4,
                )
        p.done()
    b = "Forearm." + str(s)
    for heavy in (False, True):
        p = Mount("phial" if heavy else "coin", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.149,
            0.106 if heavy else 0.082,
            0.681,
            s,
            hide,
            brass,
        )
        if heavy:
            # The left bottle is empty. The right bottle still holds the last dose.
            def bottle(u, v):
                h, r = section(
                    v,
                    [
                        (-0.069, 0.001),
                        (-0.067, 0.026),
                        (-0.051, 0.033),
                        (0.014, 0.033),
                        (0.029, 0.016),
                        (0.048, 0.013),
                        (0.052, 0.019),
                        (0.058, 0.019),
                        (0.058, 0.001),
                    ],
                )
                return c + z * 0.031 + y * h + r * (x * cos(tau * u) + z * sin(tau * u))

            p.grid(bottle, 19, 24, glass if s < 0 else ruby)
            for i in (0.194, 0.337, 0.637, 0.821):
                p.line(lambda t: bottle(t, i), 0.0034, gold, 19, y)
            p.gem(c + z * 0.031 + y * 0.061, x * 0.013, z * 0.013, y * 0.014, hide, 9)
            p.bar(c - x * 0.044, c + x * 0.044, 0.008, brass)
            token(p, c + z * 0.062 - y * 0.021, x, y, z, 0.021)
        else:
            for i in (-1, 0, 1):
                v = (z + x * i * 0.421).normalized()
                token(
                    p,
                    c - z * 0.143 + v * 0.146,
                    y,
                    v.cross(y),
                    v,
                    0.026 if i else 0.033,
                )
        p.done()
finish("mardek-gear.glb")
