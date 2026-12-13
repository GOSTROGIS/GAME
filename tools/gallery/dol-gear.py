"""Run Blender -b -t 1 -P this_file -- dol-veyra.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("b586d75c139755c8062dd618a4a785c8981e70261ac35348da52f346c7d36b40")
brass = material("Gilt pivots", (0.453, 0.242, 0.061), 0.74, 0.267)
gold = material("Witness filigree", (0.649, 0.377, 0.077), 0.808, 0.292)
iron = material("Black horn", (0.037, 0.026, 0.034), 0.456, 0.188)
velvet = material("Drowned violet", (0.056, 0.027, 0.057))
glass = material("Well glass", (0.047, 0.139, 0.206), 0.315, 0.197)
pearl = material("Milk opal", (0.61, 0.527, 0.388), 0.378, 0.251)
oil = material("Black tears", (0.009, 0.005, 0.013), 0.223, 0.121)
silver = material("Pool mirror", (0.359, 0.448, 0.489), 0.889, 0.155)


def tear(p, c, x, y, z, r, m):
    def profile(u, v):
        w, h = section(
            v,
            [
                (0.029, 0),
                (0.124, 0.324),
                (0.337, 0.661),
                (0.315, 0.844),
                (0.196, 0.971),
                (0.012, 1),
            ],
        )
        return c + r * (y * h + w * (x * cos(u * tau) + z * sin(u * tau)))

    p.grid(profile, 12, 11, m)
    p.ring(c + y * 0.668 * r, z * 0.338 * r, x * 0.338 * r, r * 0.038, gold, 15)
    p.bead(c + y * 0.601 * r + x * r * 0.153 + z * r * 0.268, r * 0.071, pearl)


def iris(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.289 * r, brass, 15)
    p.ring(c + z * r * 0.154, x * r * 0.895, y * r * 0.895, r * 0.096, gold, 26)
    p.gem(c + z * r * 0.246, x * r * 0.788, y * r * 0.788, z * 0.141 * r, glass, 18)
    p.gem(c + z * r * 0.385, x * r * 0.441, y * r * 0.441, z * 0.094 * r, oil, 15)
    p.bead(c + z * r * 0.461 - x * r * 0.148 + y * r * 0.145, r * 0.113, pearl)
    for j in range(8):
        a = tau * j / 8
        d = x * cos(a) + y * sin(a)
        p.bar(
            c + d * r * 0.63 + z * r * 0.362,
            c + d * r * 0.886 + z * r * 0.28,
            0.034 * r,
            gold,
        )


for heavy in (False, True):
    p = Mount("pendants" if heavy else "drops", "Head")
    # Twin clips hug the outside of the horn. The midline and eyes remain clear.
    for s in (-1, 1):
        c = X * s * 0.159 + F * 0.037 + Z * 1.721
        x = X * s
        p.ring(c, Z * 0.031, F * 0.038, 0.007, gold, 27)
        p.ring(c + x * 0.023, Z * 0.032, F * 0.037, 0.005, brass, 24)
        p.bar(c - Z * 0.031, c + x * 0.023 - Z * 0.032, 0.01, gold)
        for i in (-1, 0, 1):
            root = c + F * i * 0.027 + x * 0.012 - Z * 0.022
            h = 0.036 if i == 0 else 0.019
            p.ring(root - Z * h * 0.5, x * 0.009, Z * h * 0.655, 0.0026, brass, 14)
            p.bead(root - Z * h, 0.006, gold)
            if heavy:
                at = root - Z * (h + 0.022)
                iris(p, at, X, Z, F, 0.025 if i == 0 else 0.019)
                tear(p, at - Z * 0.021, x, -Z, F, 0.045, oil)
            else:
                tear(p, root - Z * h, x, -Z, F, 0.045 if i == 0 else 0.037, glass)
    p.done()

for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    base = joint(a) + X * s * 0.016 + Z * 0.018
    for heavy in (False, True):
        p = Mount("well" if heavy else "veil", a)
        cap = p.plate(
            base, X * s * 0.128, F * 0.147, Z * 0.06, iron if heavy else velvet, 48
        )
        p.line(lambda t: cap(t, 0.721), 0.0046, gold, 42)
        p.line(lambda t: cap(t, 0.404), 0.0043, brass, 42)
        for i in range(12):
            u = i / 12
            y = F * cos(u * tau) - X * s * sin(u * tau)
            x = X * s * cos(u * tau) + F * sin(u * tau)
            q = cap(u, 0.624)
            if heavy:
                # A miniature stone arcade faces the horizon.
                p.bar(q + x * 0.006, q + x * 0.006 - Z * 0.067, 0.007, gold)
                p.line(
                    lambda t: cap(u + t / 12, 0.625)
                    + x * 0.01
                    - Z * (0.051 - 0.048 * sin(pi * t)),
                    0.006,
                    brass,
                    17,
                )
                p.gem(
                    cap(u + 0.5 / 12, 0.625) - Z * 0.049,
                    y * 0.026,
                    Z * 0.039,
                    x * 0.008,
                    silver,
                    13,
                )
                p.bead(q + x * 0.007 - Z * 0.067, 0.011, pearl)
            else:
                p.line(
                    lambda t: cap(u + t / 12, 0.688) - Z * 0.054 * sin(pi * t),
                    0.003,
                    brass,
                    17,
                )
                for j in range(4):
                    v = (i + j / 4) / 12
                    p.bead(cap(v, 0.688) - Z * 0.054 * sin(pi * j / 4), 0.0056, pearl)
                tear(p, q - Z * 0.015, y, -Z, x, 0.042, oil)
        p.done()
    for heavy in (False, True):
        p = Mount("watch" if heavy else "ripple", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.062,
            0.078 if heavy else 0.041,
            0.74,
            s,
            iron if heavy else velvet,
            gold,
        )
        if heavy:
            iris(p, c, x, y, z, 0.038)
            for j in (-1, 1):
                p.bead(c + x * j * 0.046, 0.012, oil)
        else:
            for j in (1, 2, 3):
                p.ring(
                    c + z * 0.003 * j, x * 0.011 * j, y * 0.007 * j, 0.0023, silver, 17
                )
            p.bead(c + z * 0.012, 0.01, glass)
        p.done()
finish("dol-gear.glb")
