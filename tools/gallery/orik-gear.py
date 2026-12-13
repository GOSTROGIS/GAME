"""Run Blender -b -t 1 -P this_file -- orik-senn.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("df0d5f5ea2cb779208623b1a726f7501d2bbc76c2471f633730c800be066f978")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))


def caliper(p, c, x, y, z, r):
    for h in (-1, 1):

        def tine(t):
            return c + r * (
                x * h * (0.493 * sin(pi * t) ** 0.829 + 0.098 * t)
                + y * (0.624 - 1.451 * t)
                + z * h * 0.028
            )

        p.line(tine, lambda t: r * (0.072 - 0.049 * t), steel, 18, z)
        p.bead(tine(0.542), 0.082 * r, gold)
    p.bar(
        c - x * 0.671 * r + y * 0.024 * r,
        c + x * 0.671 * r + y * 0.024 * r,
        0.036 * r,
        gold,
    )
    p.gem(c + y * 0.627 * r, x * 0.165 * r, y * 0.165 * r, z * 0.119 * r, iron)
    p.bead(c + y * 0.627 * r + z * 0.127 * r, r * 0.076, gold)


def lens(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.204 * r, glass, 17)
    for j in (-1, 1):
        p.ring(c + z * 0.09 * j * r, x * r, y * r, 0.099 * r, gold, 21)
    for j in range(5):
        a = 0.416 + j * 1.257
        p.bead(c + r * (x * cos(a) + y * sin(a) + z * 0.184), 0.081 * r, steel)


def rule(p, c, x, y, z, r):
    p.gem(
        c,
        (x * 0.72 + y * 0.157) * r,
        (x * 0.72 - y * 0.157) * r,
        z * 0.063 * r,
        gold,
        4,
    )
    for k in range(11):
        t = c + x * (k - 5) * 0.115 * r + z * 0.062 * r
        p.bar(
            t - y * r * 0.094,
            t + y * r * (0.103 if k % 5 == 0 else 0.008),
            0.014 * r,
            coal,
        )


glass = material("Smoked lens", (0.026, 0.059, 0.071), 0.614, 0.129)


q = F * 0.044 + Z * 2.049
for heavy in (False, True):
    p = Mount("loupe" if heavy else "span", "Head")
    band = p.crown(
        q,
        X * 0.124,
        F * 0.132,
        0.044 if heavy else 0.034,
        leather,
        gold,
        lambda u, v: (1 - 0.114 * v, v - 0.453 - 0.129 * cos(2 * tau * u)),
    )
    for j in range(22):
        t = j / 22
        c = band(t, 0.5)
        x = X * cos(t * tau) - F * sin(t * tau)
        z = F * cos(t * tau) + X * sin(t * tau)
        if heavy:
            p.bead(c, 0.005, steel)
        else:
            p.bar(
                c + z * 0.003 - Z * 0.009,
                c + z * 0.003 + Z * (0.014 if j % 2 else 0.005),
                0.0022,
                gold,
            )
    if heavy:
        for h in (-1, 1):
            u = 0.035 + 0.056 * h
            x = X * cos(u * tau) - F * sin(u * tau)
            z = F * cos(u * tau) + X * sin(u * tau)
            t = band(u, 0.56)
            lens(p, t + z * 0.014, x, Z, z, 0.039)
            if h == 1:
                p.bar(t + x * 0.042, t + x * 0.043 + z * 0.056, 0.005, steel)
                lens(p, t + z * 0.053 + x * 0.007, x, Z, z, 0.029)
    else:
        rule(p, band(0.023, 0.517) + F * 0.009, X, Z, F, 0.081)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.043 + Z * 0.058
    for heavy in (False, True):
        p = Mount("square" if heavy else "scale", a)
        for i in range(3):
            cap = p.plate(
                q - Z * 0.034 * i,
                X * s * (0.137 + 0.009 * i),
                F * (0.154 + 0.009 * i),
                Z * 0.09,
                iron if i % 2 == 0 else leather,
                27,
            )
            p.line(lambda u: cap(u, 0.611), 0.0033, copper, 34)
            for j in range(13):
                p.bead(cap(j / 13, 0.475), 0.0055, gold)
        for k in range(-2, 4):
            t = 0.836 + k * 0.125
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = X * s * sin(t * tau) - F * cos(t * tau)
            c = cap(t, 0.614) + z * 0.011
            if heavy:
                rule(p, c - Z * 0.026, Z, x, z, 0.087)
                d = (x + Z * 0.619).normalized()
                rule(p, c - Z * 0.04 + x * 0.03 + z * 0.009, d, d.cross(z), z, 0.085)
                p.bead(c - Z * 0.064 + z * 0.014, 0.009, steel)
            else:
                rule(p, c - Z * 0.006, x, Z, z, 0.069)
        p.done()
    for heavy in (False, True):
        p = Mount("bow" if heavy else "pins", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.083,
            0.113 if heavy else 0.063,
            0.671,
            s,
            leather,
            steel,
        )
        if heavy:
            caliper(p, c + z * 0.011, x, y, z, 0.082)
        else:
            for j in (-1, 0, 1):
                q = c + x * j * 0.026 - z * 0.004 * abs(j)
                p.gem(q, x * 0.014, y * 0.021, z * 0.01, gold, 6)
                p.bar(q + z * 0.01 - y * 0.01, q + z * 0.01 + y * 0.01, 0.0027, iron)
        p.done()

finish("orik-gear.glb")
