"""Run Blender -b -t 1 -P this_file -- orrabas.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("2913299017a2ad0fa0134853cef646a083b3e5e76a7fd1235656083007a4bf48")
brass = material("Dead shepherds", (0.358, 0.176, 0.042), 0.746, 0.322)
ice = material("Lost in snow", (0.208, 0.371, 0.439), 0.289, 0.187)
ivory = material("Split bone", (0.563, 0.446, 0.256))
silver = material("Frost film", (0.46, 0.537, 0.558), 0.818, 0.309)
oak = material("Crooks", (0.117, 0.054, 0.019))
wool = material("Clotted fleece", (0.279, 0.194, 0.093))
pitch = material("Tallow soot", (0.023, 0.014, 0.008))
hide = material("Dried leather", (0.126, 0.021, 0.017))


def bell(p, c, x, y, z, r):
    def flare(u, v):
        w, h = section(
            v,
            [
                (0.07, 0.661),
                (0.363, 0.586),
                (0.457, 0.373),
                (0.507, -0.269),
                (0.649, -0.48),
                (0.628, -0.589),
                (0.524, -0.556),
                (0.243, 0.246),
                (0.012, 0.291),
            ],
        )
        return c + y * r * h + r * w * (x * cos(u * tau) + z * sin(u * tau))

    p.grid(flare, 17, 17, brass)
    for v in (0.261, 0.457, 0.612):
        p.line(lambda t: flare(t, v), 0.037 * r, silver, 21, y)
    p.bar(c + y * r * 0.25, c - y * r * 0.636, r * 0.055, pitch)
    p.bead(c - y * 0.67 * r, 0.164 * r, ivory)
    p.ring(c + y * r * 0.728, x * 0.156 * r, y * 0.187 * r, 0.048 * r, brass, 15)
    for j in range(7):
        p.bead(flare(j / 7, 0.378), r * 0.047, pitch)


def braid(p, c, x, y, z, r):
    for i, m in enumerate((hide, wool, ivory)):
        k = i * tau / 3

        def knot(t):
            a = t * tau
            return c + r * (
                x * 0.971 * sin(a * 2)
                + y * 0.611 * cos(a)
                + z * 0.259 * sin(a)
                + 0.12 * (x * cos(9 * a + k) + z * sin(9 * a + k))
            )

        p.line(knot, 0.097 * r, m, 72, y)
    p.bead(c + z * 0.299 * r, r * 0.241, brass)


for heavy in (False, True):
    p = Mount("crook" if heavy else "cord", "Head")
    for s in (-1, 1):
        # Half-way around the ram horn the shaft points down and forward.
        q = X * (0.028 + s * 0.536) + Z * 1.942 + F * 0.228
        d = (F * 0.106 - Z * (0.113 - s * 0.011) + X * 0.005 * s).normalized()
        y = d.cross(X).normalized()
        x = y.cross(d).normalized()
        for j in (-1, 1):
            p.ring(
                q + d * 0.048 * j,
                x * 0.089,
                y * 0.089,
                0.012,
                brass if heavy else hide,
                28,
            )
        if heavy:

            def collar(u, v):
                return (
                    q
                    + d * (v - 0.5) * 0.098
                    + (0.09 - 0.007 * v) * (x * cos(u * tau) + y * sin(u * tau))
                )

            p.grid(collar, 28, 6, oak)
            for j in range(12):
                p.bead(collar(j / 12, 0.462), 0.009, ivory)
            # Curved tips turn back around the horn, away from the eyes.
            c = q + F * 0.068 + X * s * 0.066
            p.bar(c, c + Z * 0.144, 0.013, brass)
            p.line(
                lambda t: c
                + Z * 0.144
                + X * s * 0.054 * (1 - cos(4.348 * t))
                + Z * 0.054 * sin(4.348 * t),
                0.013,
                brass,
                28,
                F,
            )
            p.bead(c + F * 0.004, 0.019, silver)
        else:
            for j in range(3):
                p.ring(
                    q + d * 0.026 * (j - 1),
                    x * 0.086,
                    y * 0.086,
                    0.013,
                    wool if j != 1 else ivory,
                    25,
                )
            braid(p, q + F * 0.065 - Z * 0.055, X, Z, F, 0.047)
    p.done()
for s in (-1, 1):
    a = "Mane." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = joint(a) + X * s * 0.139 + F * 0.309 - Z * 0.063
    outward = (F + X * s * 0.824).normalized()
    lateral = (X * s - F * 0.824).normalized()
    for heavy in (False, True):
        p = Mount("knell" if heavy else "frost", a)
        shield = p.plate(
            q, lateral * 0.165, Z * 0.115, outward * 0.075, pitch if heavy else hide, 36
        )
        for v in (0.437, 0.655):
            p.line(lambda t: shield(t, v), 0.006, brass, 38, outward)
        for j in range(7):
            pos = shield(0.5 + j / 12, 0.443)
            p.bead(pos, 0.011, silver)
            if heavy and j % 2 == 1:
                r = 0.105 if j == 3 else 0.077
                p.ring(
                    pos - Z * 0.036 + outward * 0.011,
                    lateral * 0.019,
                    Z * 0.039,
                    0.0047,
                    brass,
                    14,
                )
                bell(
                    p,
                    pos - Z * (0.061 + r * 0.861) + outward * 0.03,
                    lateral,
                    Z,
                    outward,
                    r,
                )
            elif not heavy:
                h = 0.053 + 0.019 * ((j * 5) % 4)
                p.gem(pos - Z * h, lateral * 0.017, outward * 0.022, Z * h, ice, 5)
        braid(p, q + outward * 0.078, lateral, Z, outward, 0.069)
        p.done()
    for heavy in (False, True):
        p = Mount("name" if heavy else "knot", b)
        origin = joint(b) + X * s * 0.026
        at, x, y, z = p.sleeve(
            origin,
            joint(hand) + X * s * 0.013,
            0.153,
            0.158 if heavy else 0.112,
            0.783,
            s,
            oak if heavy else hide,
            brass,
        )
        if heavy:
            for j in (-1, 0, 1):
                c = at + x * 0.065 * j - z * 0.012 * abs(j)
                p.gem(c, x * 0.039, y * 0.076, z * 0.017, brass, 6)
                p.gem(c + z * 0.018, x * 0.031, y * 0.065, z * 0.009, ivory, 6)
                # Each mark has a different number of tally cuts.
                for k in range(3 + j):
                    u = c + y * (k * 0.018 - 0.029) + z * 0.028
                    p.bar(u - x * 0.018, u + x * 0.011 + y * 0.006, 0.003, pitch)
                p.bead(c + z * 0.027 + y * 0.049, 0.006, silver)
        else:
            braid(p, at + z * 0.008, x, y, z, 0.073)
        p.done()
finish("orrabas-gear.glb")
