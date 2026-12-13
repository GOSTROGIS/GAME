"""Run Blender -b -t 1 -P this_file -- grave-tithe-runner.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("34e0921042edd21c7758bbc3728bc68a03e3d1f8d61cc54bcfb1729d522a4325")
red = material("Oxide", (0.328, 0.021, 0.017), 0.131, 0.28)
ochre = material("Parchment", (0.512, 0.351, 0.197))
gilt = material("Stamp brass", (0.601, 0.323, 0.094), 0.708, 0.271)
silver = material("Battered seal", (0.47, 0.46, 0.421), 0.729, 0.379)
iron = material("Pyre iron", (0.059, 0.043, 0.039), 0.595, 0.446)
black = material("Binder's hide", (0.036, 0.013, 0.008))


def stamp(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.352 * r, red, 10)
    p.ring(c + z * 0.327 * r, x * r * 0.765, y * r * 0.765, 0.077 * r, gilt, 10)
    p.flare(c + z * 0.38 * r, x * r * 0.589, y * r * 0.716, z * 0.128 * r, gilt, 5)


def letter(p, c, x, y, z, r):
    # The top fold meets the two sides under a red wax imprint.
    def sheet(t, v):
        return c + r * (x * (t - 0.5) * 1.43 + y * (v - 0.5) + z * 0.061 * sin(t * pi))

    p.grid(sheet, 6, 4, ochre, False)
    for i in (0, 1):
        for j in (0, 1):
            p.line(
                lambda t: sheet(0.5 + t * (i - 0.5), 0.5 + t * (j - 0.5)),
                0.0017,
                black,
                7,
                x,
            )
    stamp(p, sheet(0.5, 0.5) + z * 0.003, x, y, z, r * 0.216)


q = -X * 0.005 + F * 0.046 + Z * 2.036
for heavy in (False, True):
    p = Mount("writ" if heavy else "wax", "Head")
    if heavy:
        shape = p.crown(
            q,
            X * 0.119,
            F * 0.128,
            0.083,
            red,
            gilt,
            lambda u, v: (1 - 0.086 * v, v - 0.452 + 0.21 * cos(9 * tau * u) * v),
        )
        for j in range(9):
            a = j * tau / 9
            x = X * cos(a) - F * sin(a)
            y = F * cos(a) + X * sin(a)
            c = shape(j / 9, 0.558)
            p.gem(c, x * 0.031, Z * 0.051, y * 0.014, iron, 4)
            stamp(p, c + y * 0.014, x, Z, y, 0.023)
    else:
        for j in range(3):

            def rope(t):
                a = t * tau
                b = 16 * a + j * tau / 3
                return (
                    q
                    + (X * 0.115 * sin(a) + F * 0.125 * cos(a)) * (1 + 0.035 * cos(b))
                    + Z * (0.01 * sin(b) - 0.009 * cos(a))
                )

            p.line(rope, 0.0076, [red, black, gilt][j], 132)
        stamp(p, q + F * 0.128 - Z * 0.012, X, Z, F, 0.036)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * 0.038 * s + Z * (0.071 if s > 0 else 0.058)
    r = 0.157 if s > 0 else 0.137
    for heavy in (False, True):
        p = Mount("press" if heavy else "passes", a)
        shape = p.plate(q, X * r * s, F * r, Z * 0.098, iron if heavy else black)
        for v in (0.454, 0.722):
            p.line(lambda t: shape(t, v), 0.006, gilt, 36)
        for j in range(-3, 4):
            a1 = j * tau / 8
            x = X * s * cos(a1) + F * sin(a1)
            y = F * cos(a1) - X * s * sin(a1)
            at = shape(j / 8, 0.634)
            if heavy:
                p.bar(at, at + x * 0.032, 0.034, gilt)
                p.bar(at + x * 0.032, at + x * 0.066, 0.018, iron)
                p.gem(at + x * 0.067, y * 0.044, Z * 0.044, x * 0.023, silver)
                stamp(p, at + x * 0.088, y, Z, x, 0.026)
            else:
                z = at - Z * (0.084 + 0.023 * sin(j * 7)) + x * 0.019
                p.bar(at, z, 0.004, gilt)
                p.gem(z, y * 0.04, Z * 0.064, x * 0.008, ochre)
                for k in (0, 1, 2):
                    pos = z + x * 0.008 + Z * (0.021 - k * 0.009)
                    p.bar(pos - y * 0.021, pos + y * (0.021 - 0.006 * k), 0.0016, iron)
                stamp(p, z + x * 0.008 - Z * 0.02, y, Z, x, 0.013)
        p.done()
    for heavy in (False, True):
        p = Mount("urn" if heavy else "letters", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.087,
            0.11 if heavy else 0.076,
            0.674,
            s,
            iron if heavy else black,
            gilt,
        )
        if heavy:
            p.gem(at, x * 0.042, y * 0.061, z * 0.031, gilt)
            p.gem(at + z * 0.018, x * 0.034, y * 0.054, z * 0.029, red)
            p.flare(at + z * 0.046, x * 0.026, y * 0.039, z * 0.011, silver, 5)
        else:
            letter(p, at + z * 0.007, x, y, z, 0.064)
        p.done()
finish("runner-gear.glb")
