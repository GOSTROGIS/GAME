"""Run Blender -b -t 1 -P this_file -- grandmother-grell.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("56fe2773eb7c8e6de90c2063da5abad2ab56cf3db10cd96144e6808c0a4de5b4")
gold = material("Scraped plate", (0.558, 0.261, 0.068), 0.738, 0.327)
nickel = material("Fork silver", (0.546, 0.489, 0.414), 0.761, 0.343)
brass = material("Old platter", (0.212, 0.107, 0.043), 0.641, 0.399)
black = material("Burnt loaf", (0.041, 0.016, 0.008))
wheat = material("Sheaf", (0.431, 0.208, 0.043))
flax = material("Dried husk", (0.643, 0.393, 0.117))
cream = material("Wick", (0.682, 0.55, 0.367))
ember = material("Amber tear", (0.861, 0.153, 0.018), 0.161, 0.219)
wine = material("Wine stain", (0.205, 0.028, 0.012))


def ear(p, c, x, y, z, d):
    p.bar(c, c + y * d, 0.028 * d, wheat)
    for j in range(5):
        for s in (-1, 1):
            a = c + y * d * (0.271 + 0.123 * j) + x * s * d * 0.075
            p.gem(
                a,
                (x - 0.561 * y * s) * 0.078 * d,
                (y + x * 0.526 * s) * 0.137 * d,
                z * d * 0.073,
                flax,
                6,
            )
            p.bar(a, a + (x * 0.138 * s + y * 0.294) * d, d * 0.008, wheat)


# Ride on the same ring as the gnawed spoons as the crown trembles.
q = joint("Crown") + F * 0.015 + Z * 0.004
x = (X + 0.091 * Z).normalized()
p = Mount("crust", "Crown")
for i in range(3):

    def rope(t):
        a = t * tau
        return (
            q
            + (x * 0.114 * sin(a) + F * 0.122 * cos(a))
            * (1 + 0.045 * cos(15 * a + tau * i / 3))
            + Z * 0.008 * sin(15 * a + tau * i / 3)
        )

    p.line(rope, 0.0078, [wheat, flax, black][i], 111)
for i in range(10):
    a = i * tau / 10
    y = x * cos(a) - F * sin(a)
    z = F * cos(a) + x * sin(a)
    c = rope(i / 10) + z * 0.003
    p.gem(c, y * 0.027, Z * 0.013, z * 0.013, wheat)
    for j in (-1, 0, 1):
        p.bar(
            c + z * 0.011 + y * 0.011 * j - 0.006 * Z,
            c + z * 0.011 + y * (0.011 * j + 0.006) + 0.006 * Z,
            0.0014,
            cream,
        )
p.done()
p = Mount("banquet", "Crown")
band = p.crown(
    q,
    x * 0.121,
    F * 0.126,
    0.051,
    wine,
    gold,
    lambda u, v: (1 + 0.028 * cos(12 * tau * u), v - 0.341 - 0.162 * cos(12 * tau * u)),
)
for j in range(12):
    a = j * tau / 12
    y = x * cos(a) - F * sin(a)
    z = F * cos(a) + x * sin(a)
    c = band(j / 12, 0.478)
    p.gem(c, z * 0.019, y * 0.024, Z * 0.031, gold, 7)
    p.gem(c + z * 0.016, y * 0.019, Z * 0.019, z * 0.01, nickel, 9)
    p.flare(c + z * 0.025, y * 0.016, Z * 0.016, z * 0.007, wine, 6)
p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * s * 0.062 + F * 0.039 + Z * 0.029
    for heavy in (False, True):
        p = Mount("dish" if heavy else "napkin", a)
        shape = p.plate(
            q, X * s * 0.156, F * 0.164, Z * 0.132, brass if heavy else wine
        )
        p.line(lambda t: shape(t, 0.707), 0.007, gold if heavy else wine, 46)
        if not heavy:
            for v in (0.201, 0.391, 0.537):
                p.line(
                    lambda t: shape(t, v + 0.037 * sin(6 * t * tau)), 0.0032, flax, 63
                )
        for i in range(-3, 4):
            u = i / 9
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = F * cos(tau * u) - X * s * sin(tau * u)
            at = shape(u, 0.693)
            if heavy:
                mid = at - Z * 0.026 + x * 0.013
                p.gem(mid, y * 0.064, Z * 0.064, x * 0.014, nickel, 18)
                for r in (0.044, 0.061):
                    p.ring(mid + x * 0.011, y * r, Z * r, 0.004, gold)
                p.flare(mid + x * 0.016, y * 0.037, Z * 0.037, x * 0.009, brass, 8)
                p.bead(mid + x * 0.023, 0.011, gold)
            else:

                def napkin(t, v):
                    l = 0.128 + 0.059 * (1 - abs(2 * t - 1)) + 0.018 * cos(i)
                    return (
                        at
                        + y * 0.089 * (t - 0.5)
                        + x * (0.019 * v + 0.007 * sin(15 * t + 3 * v))
                        - Z * l * v
                    )

                p.grid(napkin, 11, 7, cream, False)
                for v in (0.81, 0.928):
                    p.line(lambda t: napkin(t, v), 0.0031, wine, 13, x)
                ear(p, napkin(0.5, 0.582) + x * 0.007, y, Z, x, 0.084)
        p.done()
    for heavy in (False, True):
        p = Mount("candle" if heavy else "corn", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.053,
            0.067 if heavy else 0.047,
            0.735,
            s,
            brass if heavy else wine,
            gold,
        )
        if heavy:
            p.ring(at + z * 0.009, x * 0.042, y * 0.042, 0.007, nickel)
            # Amber lights are housed in little round brass lanterns.
            p.gem(at + z * 0.036, x * 0.029, y * 0.029, z * 0.038, ember)
            for j in range(5):
                a = tau * j / 5
                axis = x * cos(a) + y * sin(a)
                p.line(
                    lambda t: at
                    + z * (0.009 + 0.071 * t)
                    + axis * (0.038 - 0.028 * t**4),
                    0.0037,
                    gold,
                    9,
                    z,
                )
            p.bead(at + z * 0.081, 0.011, brass)
            p.ring(at + z * 0.044, x * 0.038, y * 0.038, 0.0037, nickel)
        else:
            for j in (-1, 0, 1):
                ear(p, at - y * 0.048, x, y + x * j * 0.33, z, 0.087)
        p.done()
finish("grell-gear.glb")
