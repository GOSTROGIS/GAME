"""Run Blender -b -t 1 -P this_file -- avar-smoke.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("429cb807659d654485ff093a126287b710370ba029e59fbac4fd3f6cee24ae07")
metal = material("Soiled copper", (0.29, 0.121, 0.053), 0.731, 0.371)
gilt = material("Rent gold", (0.62, 0.341, 0.087), 0.791, 0.285)
pitch = material("Black enamel", (0.021, 0.024, 0.026), 0.342, 0.277)
sky = material("Clear air", (0.169, 0.441, 0.519), 0.243, 0.173)
pearl = material("Clouded pearl", (0.549, 0.558, 0.504), 0.254, 0.218)
coal = material("Dead ash", (0.098, 0.095, 0.099))
wine = material("Scorched silk", (0.172, 0.018, 0.013))
# A square of clear sky is the unit of trade at the sealed chimney.
for heavy in (False, True):
    p = Mount("breath" if heavy else "rent", "Lace")
    c = joint("Lace") + F * 0.018 - Z * 0.028
    r = 0.073 if heavy else 0.049
    x = (X + Z).normalized()
    y = (Z - X).normalized()
    p.gem(c, x * r, y * r, F * 0.021, gilt, 4)
    p.gem(c + F * 0.013, x * r * 0.799, y * r * 0.799, F * 0.02, pitch, 4)
    p.gem(
        c + F * 0.029,
        x * r * 0.526,
        y * r * 0.526,
        F * 0.009,
        sky if heavy else pearl,
        4,
    )
    for j in range(4):
        d = X * cos(tau * j / 4) + Z * sin(tau * j / 4)
        p.bead(c + r * 0.601 * d + F * 0.024, r * 0.074, gilt)
    if heavy:
        p.ring(c + F * 0.006, X * 0.077, Z * 0.077, 0.005, gilt)
        for i in (-1, 0, 1):
            a = c + X * 0.041 * i - Z * (0.075 - 0.013 * abs(i))
            p.ring(a - Z * 0.015, X * 0.011, Z * 0.021, 0.003, metal)
            p.gem(a - Z * 0.042, X * 0.011, Z * 0.023, F * 0.01, pearl, 8)
    p.done()


def flue(p, c, w, h, d, mat):
    def box(t, v):
        j = min(3, int(4 * t))
        k = 4 * t - j
        x, y = [(1, 2 * k - 1), (1 - 2 * k, 1), (-1, 1 - 2 * k), (2 * k - 1, -1)][j]
        r, z = section(
            v, [(0.823, -1), (1, -1), (0.927, -0.58), (0.927, 0.58), (1, 1), (0.818, 1)]
        )
        return c + r * (X * w * x + F * h * y) + Z * d * z

    p.grid(box, 16, 10, mat)
    for v in (0.26, 0.727):
        p.line(lambda t: box(t, v), 0.0043, gilt, 32)
    return box


for s in (-1, 1):
    a = "Flue." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = joint(a) + Z * 0.259 + X * ((-7 + 16 * s) / 759) - F * (16 / 759)
    for heavy in (False, True):
        p = Mount("vent" if heavy else "tile", a)
        shape = flue(
            p, q, 0.079, 0.079, 0.063 if heavy else 0.032, metal if heavy else pitch
        )
        for j in range(4):
            a1 = j * tau / 4
            x = F * cos(a1) + X * sin(a1)
            y = X * cos(a1) - F * sin(a1)
            at = q + 0.077 * x
            if heavy:
                # Louvered vents between a pair of riveted rails.
                for i in (-1, 1):
                    p.bar(
                        at + y * 0.059 * i - Z * 0.051,
                        at + y * 0.059 * i + Z * 0.051,
                        0.009,
                        gilt,
                    )
                    for sign in (-1, 1):
                        p.bead(at + y * 0.059 * i + Z * 0.044 * sign, 0.012, pitch)
                for i in range(-2, 3):
                    mid = at + Z * 0.017 * i
                    p.gem(
                        mid,
                        y * 0.063,
                        x * 0.029 - Z * 0.005,
                        Z * 0.006,
                        coal if i % 2 else gilt,
                        4,
                    )
            else:
                for k in (-1, 0, 1):
                    center = at + y * 0.041 * k
                    p.gem(
                        center,
                        y * 0.024,
                        Z * 0.027,
                        x * 0.011,
                        sky if k == 0 else gilt,
                        4,
                    )
        p.done()
    for heavy in (False, True):
        p = Mount("plumb" if heavy else "chain", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.061,
            0.087 if heavy else 0.065,
            0.651,
            s,
            metal if heavy else wine,
            gilt,
        )
        if heavy:
            p.ring(c - y * 0.013, x * 0.028, y * 0.024, 0.005, gilt)
            p.gem(c + z * 0.017 + y * 0.034, x * 0.029, z * 0.027, y * 0.045, gilt, 6)
            p.gem(c + z * 0.019 + y * 0.032, x * 0.031, z * 0.029, y * 0.021, pitch, 6)
        else:
            for j in range(-3, 4):
                p.ring(
                    c + x * 0.012 * j - z * 0.001 * j * j,
                    x * 0.011,
                    (y if j % 2 else z) * 0.009,
                    0.0027,
                    gilt,
                    12,
                )
            p.bead(c + z * 0.009, 0.013, pearl)
        p.done()
finish("avar-gear.glb")
