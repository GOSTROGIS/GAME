"""Run Blender -b -t 1 -P this_file -- iva-pell.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("2d156d8514913d1ce4edd01a8bea4becccebc6fc758e3425fac2a53b31a4b49d")
ivory = material("Oiled bone", (0.619, 0.518, 0.314))
wax = material("Council wax", (0.278, 0.016, 0.009), 0.18, 0.244)
gold = material("Petition gold", (0.534, 0.304, 0.069), 0.771, 0.282)
linen = material("Undyed linen", (0.458, 0.364, 0.265))
paper = material("Birth register", (0.609, 0.512, 0.347))
russet = material("Dyed wool", (0.149, 0.031, 0.018))
red = material("Cradle ribbon", (0.313, 0.054, 0.021))
ink = material("Gall ink", (0.031, 0.014, 0.006))


def knot(p, c, x, y, z, r):
    for s in (-1, 1):

        def loop(t):
            a = t * tau
            return c + r * (
                x * 0.593 * s * (1 - cos(a))
                + y * 0.411 * sin(a)
                + z * 0.142 * cos(2 * a)
            )

        p.line(loop, 0.103 * r, ivory, 22, z)
        p.line(
            lambda t: c
            + r
            * (
                x * s * (0.067 + 0.497 * t)
                + y * (0.267 - 0.992 * t)
                + z * (0.201 - 0.226 * t)
            ),
            0.083 * r,
            red,
            13,
            z,
        )
    p.ring(c, y * 0.291 * r, z * 0.269 * r, 0.091 * r, gold, 13)
    p.bead(c + z * r * 0.221, 0.177 * r, wax)


def seal(p, c, x, y, z, r):
    p.flare(c, x * r, y * r, z * 0.211 * r, wax, 15)
    p.ring(c + z * 0.19 * r, x * 0.713 * r, y * 0.713 * r, 0.071 * r, wax, 19)
    p.gem(c + z * 0.227 * r, x * 0.259 * r, y * 0.521 * r, z * 0.078 * r, gold, 4)
    p.bead(c + z * 0.307 * r, 0.119 * r, wax)


def letter(p, c, x, y, z, r, number):
    def page(t, v):
        return c + r * (
            x * (t - 0.5)
            + y * (v - 0.5) * 1.484
            + z * (0.079 * sin(pi * t) + 0.063 * cos(4 * v))
        )

    for j in range(3):
        p.grid(
            lambda t, v: page(t, v)
            + z * r * 0.039 * j
            - x * r * 0.023 * j
            - y * r * 0.031 * j,
            9,
            8,
            linen if j < 2 else paper,
        )
    for j in range(5):
        p.line(
            lambda t: page(0.119 + t * (0.672 - 0.067 * (j % 3)), 0.832 - j * 0.067)
            + z * r * 0.091,
            0.009 * r,
            ink,
            8,
            y,
        )
    for k in range(number):
        pos = page(0.109 + k * 0.112, 0.118) + z * r * 0.092
        p.bar(pos, pos + y * r * 0.089, 0.012 * r, gold)
    p.line(lambda t: page(0.461, t) + z * r * 0.093, 0.027 * r, red, 12, x)
    seal(p, page(0.461, 0.331) + z * r * 0.091, x, y, z, 0.222 * r)


for heavy in (False, True):
    p = Mount("seal" if heavy else "pin", "Head")
    if heavy:
        c = -X * 0.002 + F * 0.049 + Z * 2.05
        wrap = p.crown(
            c,
            X * 0.124,
            F * 0.121,
            0.041,
            russet,
            ivory,
            lambda u, v: (1 - 0.16 * v, v - 0.504 + 0.249 * cos(tau * u * 3)),
        )
        for j in range(12):
            u = j / 12
            x = X * cos(u * tau) - F * sin(u * tau)
            z = F * cos(u * tau) + X * sin(u * tau)
            q = wrap(u, 0.53)
            if j % 2:
                knot(p, q + z * 0.005, x, Z, z, 0.018)
            else:
                seal(p, q + z * 0.004, x, Z, z, 0.034 if j == 0 else 0.026)
    else:
        c = X * 0.079 + F * 0.13 + Z * 2.054
        z = (F + X).normalized()
        x = (X - F).normalized()
        for j in range(-4, 5):
            at = c + x * 0.011 * j - Z * 0.001 * j * j
            p.bar(at, at - Z * 0.039 - z * 0.037, 0.0026, ivory)
            p.bead(at, 0.005, gold)
        p.bar(c - x * 0.043, c + x * 0.043, 0.005, ivory)
        knot(p, c + z * 0.011, x, Z, z, 0.036)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = joint(a) + X * 0.047 * s + Z * 0.071
    for heavy in (False, True):
        p = Mount("names" if heavy else "lace", a)
        pad = p.plate(
            q, X * 0.161 * s, F * 0.162, Z * 0.081, russet if heavy else linen, 39
        )
        for v in (0.571, 0.674):
            p.line(lambda t: pad(t, v), 0.004, red, 41)
        for j in range(15):
            u = j / 15
            x = F * cos(u * tau) - X * s * sin(u * tau)
            z = X * s * cos(u * tau) + F * sin(u * tau)
            at = pad(u, 0.623)
            p.line(
                lambda t: pad(u + 0.039 * t, 0.094 + 0.438 * t),
                0.0022,
                gold if heavy else red,
                12,
                x,
            )
            if heavy:
                p.bead(at, 0.009, gold)
            else:
                p.ring(at - Z * 0.019, x * 0.037, Z * 0.039, 0.004, ivory, 15)
                p.ring(at - Z * 0.021, x * 0.021, Z * 0.026, 0.003, linen, 13)
                p.bead(at - Z * 0.058, 0.007, wax)
        if heavy:
            for j in range(3):
                u = (j - 0.2) / 7
                x = F * cos(u * tau) - X * s * sin(u * tau)
                z = X * s * cos(u * tau) + F * sin(u * tau)
                at = pad(u, 0.638) + z * 0.019 - Z * 0.052
                letter(p, at, x, Z, z, 0.095, j + (1 if s < 0 else 4))
                p.bar(at + Z * 0.052, at + Z * 0.061 - z * 0.043, 0.006, gold)
        else:
            knot(p, pad(0.128, 0.231), X, F, Z, 0.056)
        p.done()
    for heavy in (False, True):
        p = Mount("copy" if heavy else "knot", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.079,
            0.099 if heavy else 0.058,
            0.649,
            s,
            russet if heavy else red,
            gold,
        )
        if heavy:
            for j in (-1, 1):
                at = c + x * 0.024 * j + z * 0.012
                p.bar(at - y * 0.06, at + y * 0.06, 0.024, paper)
                for i in (-1, 1):
                    end = at + y * 0.059 * i
                    p.ring(end, x * 0.022, z * 0.022, 0.003, ivory, 13)
                    p.ring(end, x * 0.012, z * 0.012, 0.004, ink, 13)
                p.ring(at, x * 0.026, z * 0.026, 0.005, red, 15)
            seal(p, c + z * 0.039, x, y, z, 0.023)
        else:
            knot(p, c + z * 0.008, x, y, z, 0.041)
        p.done()
finish("iva-gear.glb")
